# -*- coding: utf-8 -*-
"""
watchdog.py -- Dual-engine anti-poisoning multi-target DPI desync watchdog (v4 / v1.3.0).

Key capabilities:
1. Dual-engine support: actively maintained zapret2 (winws2.exe + Lua syndata/fake/tcp_seq,
   outbound-only --wf-tcp-out & default --wf-tcp-empty=0 for ~50% lower download CPU overhead)
   with seamless automatic fallback to legacy zapret (winws.exe).
2. Separates SYN_TIMEOUT (IP-level cooldown/blacklist) from TLS_FAIL (DPI signature mismatch):
   never rotates strategies during SYN cooldown, preventing self-poisoning on unban.
3. Physical NIC source-IP binding for probes (avoids Mihomo/Clash TUN double-hop false positives).
4. Co-supervises user-mode byedpi (ciadpi.exe) SOCKS5 L7 engine with optional cert pinning.
5. Supports JSON hot-reload for primary/secondary/extra_ipset/Cloudflare profiles and writes
   an atomic watchdog-status.json health snapshot every round.
"""
import argparse
import hashlib
import json
import os
import socket
import ssl
import struct
import subprocess
import sys
import time

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DEFAULT_CONFIG_PATH = os.path.join(REPO_ROOT, "config", "watchdog.json")
FALLBACK_CONFIG_PATH = os.path.join(REPO_ROOT, "config", "watchdog.example.json")

MAX_LOG_BYTES = 5 * 1024 * 1024

DEFAULT_STRATEGIES = [
    "--dpi-desync=syndata,fake --dpi-desync-fooling=badseq",
    "--dpi-desync=syndata,fake --dpi-desync-fooling=badseq --dpi-desync-repeats=3",
    "--dpi-desync=syndata,fake,multisplit --dpi-desync-split-pos=1,midsld --dpi-desync-fooling=badseq",
    "--dpi-desync=syndata,fake --dpi-desync-fooling=badseq --dpi-desync-fake-tls-mod=rnd,rndsni,dupsid",
]

DEFAULT_STRATEGIES_V2 = [
    "--out-range=-d10 --lua-desync=syndata --lua-desync=fake:blob={blob}:tcp_seq=-10000",
    "--out-range=-d10 --lua-desync=syndata --lua-desync=fake:blob={blob}:tcp_seq=-10000:repeats=3",
    "--out-range=-d10 --lua-desync=syndata --lua-desync=fake:blob={blob}:tcp_seq=-10000 --lua-desync=multisplit:pos=1,midsld",
    "--out-range=-d10 --lua-desync=syndata --lua-desync=fake:blob={blob}:tcp_seq=-10000:tls_mod=rnd,rndsni,dupsid",
]

DEFAULT_CF_STRATEGY_V2 = (
    "--out-range=-d10 --lua-desync=syndata --lua-desync=fake:blob=fake_default_http:tcp_seq=-10000"
)


def resolve_path(base_dir: str, raw_path: str) -> str:
    if not raw_path:
        return ""
    if os.path.isabs(raw_path):
        return os.path.normpath(raw_path)
    return os.path.normpath(os.path.join(base_dir, raw_path))


def load_config(config_path: str) -> dict:
    with open(config_path, "r", encoding="utf-8-sig") as f:
        raw = json.load(f)

    cfg_dir = os.path.dirname(os.path.abspath(config_path))
    paths_raw = raw.get("paths", {})
    timing_raw = raw.get("timing", {})
    cf_raw = raw.get("cloudflare", {})
    bd_raw = raw.get("byedpi", {})
    extra_raw = raw.get("extra_ipset", {})

    strategies = [str(s).strip() for s in raw.get("strategies", []) if str(s).strip()]
    if not strategies:
        strategies = list(DEFAULT_STRATEGIES)

    strategies_v2 = [str(s).strip() for s in raw.get("strategies_v2", []) if str(s).strip()]
    if not strategies_v2:
        strategies_v2 = list(DEFAULT_STRATEGIES_V2)

    engine = str(raw.get("engine", "auto")).strip().lower()
    if engine not in ("auto", "winws", "winws2"):
        engine = "auto"

    return {
        "config_path": config_path,
        "engine": engine,
        "winws2_fallback": bool(raw.get("winws2_fallback", True)),
        "wf_priority": int(raw.get("wf_priority", 1000)),
        "paths": {
            "winws_exe": resolve_path(cfg_dir, paths_raw.get("winws_exe", "../bin/zapret/winws.exe")),
            "winws2_exe": resolve_path(cfg_dir, paths_raw.get("winws2_exe", "../bin/zapret2/winws2.exe")),
            "winws2_lua_dir": resolve_path(cfg_dir, paths_raw.get("winws2_lua_dir", "../bin/zapret2/lua")),
            "ciadpi_exe": resolve_path(cfg_dir, paths_raw.get("ciadpi_exe", "../bin/byedpi/ciadpi.exe")),
            "log_file": resolve_path(cfg_dir, paths_raw.get("log_file", "../logs/watchdog.log")),
            "cf_ranges_file": resolve_path(cfg_dir, paths_raw.get("cf_ranges_file", "./cf-official-ranges.txt")),
            "extra_ipset_file": resolve_path(cfg_dir, extra_raw.get("ips_file", "./airport-ips.txt")),
        },
        "primary_target": {
            "name": str(raw.get("primary_target", {}).get("name", "PRIMARY")),
            "host": str(raw.get("primary_target", {}).get("host", "")).strip(),
            "port": int(raw.get("primary_target", {}).get("port", 443)),
            "sni": str(raw.get("primary_target", {}).get("sni", "learn.microsoft.com")).strip(),
            "expected_cert_sha256": str(raw.get("primary_target", {}).get("expected_cert_sha256", "")).strip().lower(),
        },
        "secondary_target": {
            "enabled": bool(raw.get("secondary_target", {}).get("enabled", False)),
            "name": str(raw.get("secondary_target", {}).get("name", "SECONDARY")),
            "host": str(raw.get("secondary_target", {}).get("host", "")).strip(),
            "port": int(raw.get("secondary_target", {}).get("port", 8880)),
            "sni": str(raw.get("secondary_target", {}).get("sni", "www.bing.com")).strip(),
            "expected_cert_sha256": str(raw.get("secondary_target", {}).get("expected_cert_sha256", "")).strip().lower(),
        },
        "extra_ipset": {
            "enabled": bool(extra_raw.get("enabled", False)),
            "ports": [str(int(p)) for p in extra_raw.get("ports", [])],
            "strategy": str(extra_raw.get("strategy", "")).strip(),
            "strategy_v2": str(extra_raw.get("strategy_v2", "")).strip(),
        },
        "cloudflare": {
            "enabled": bool(cf_raw.get("enabled", True)),
            "ports": [str(int(p)) for p in cf_raw.get("ports", [8880, 2052, 2082, 2086, 2095])],
            "strategy": str(cf_raw.get("strategy", DEFAULT_STRATEGIES[0])).strip() or DEFAULT_STRATEGIES[0],
            "strategy_v2": str(cf_raw.get("strategy_v2", DEFAULT_CF_STRATEGY_V2)).strip() or DEFAULT_CF_STRATEGY_V2,
        },
        "byedpi": {
            "enabled": bool(bd_raw.get("enabled", True)),
            "listen_host": str(bd_raw.get("listen_host", "127.0.0.1")).strip(),
            "listen_port": int(bd_raw.get("listen_port", 13100)),
            "args": [str(a) for a in bd_raw.get("args", ["-K", "tls", "-r", "1+s"])],
        },
        "timing": {
            "check_every_sec": int(timing_raw.get("check_every_sec", 60)),
            "cooldown_check_every_sec": int(timing_raw.get("cooldown_check_every_sec", 120)),
            "tls_fails_needed": int(timing_raw.get("tls_fails_needed", 3)),
            "primary_retry_rounds": int(timing_raw.get("primary_retry_rounds", 20)),
        },
        "strategies": strategies,
        "strategies_v2": strategies_v2,
    }


def _is_readable_file(path: str) -> bool:
    try:
        with open(path, "rb") as f:
            f.read(1)
        return True
    except OSError:
        return False


def winws2_available(cfg: dict) -> bool:
    exe = cfg["paths"]["winws2_exe"]
    lua_dir = cfg["paths"]["winws2_lua_dir"]
    return all(
        _is_readable_file(p)
        for p in (
            exe,
            os.path.join(lua_dir, "zapret-lib.lua"),
            os.path.join(lua_dir, "zapret-antidpi.lua"),
        )
    )


def resolve_engine(cfg: dict) -> str:
    pref = cfg["engine"]
    has_v2 = winws2_available(cfg)
    has_v1 = _is_readable_file(cfg["paths"]["winws_exe"])
    if pref == "winws2":
        if has_v2:
            return "winws2"
        if cfg["winws2_fallback"] and has_v1:
            return "winws"
        return "winws2"
    if pref == "auto":
        return "winws2" if has_v2 else "winws"
    return "winws"


def log(log_file: str, msg: str):
    line = f'[{time.strftime("%Y-%m-%d %H:%M:%S")}] {msg}'
    print(line, flush=True)
    if log_file:
        try:
            os.makedirs(os.path.dirname(log_file), exist_ok=True)
            if os.path.exists(log_file) and os.path.getsize(log_file) > MAX_LOG_BYTES:
                os.replace(log_file, f"{log_file}.1")
            with open(log_file, "a", encoding="utf-8") as f:
                f.write(line + "\n")
        except Exception:
            pass


def write_status_snapshot(cfg: dict, payload: dict):
    log_file = cfg["paths"].get("log_file", "")
    if not log_file:
        return
    status_path = os.path.join(os.path.dirname(log_file), "watchdog-status.json")
    try:
        os.makedirs(os.path.dirname(status_path), exist_ok=True)
        tmp = status_path + ".tmp"
        with open(tmp, "w", encoding="utf-8", newline="\n") as f:
            json.dump(payload, f, ensure_ascii=False, indent=2)
        os.replace(tmp, status_path)
    except Exception:
        pass


def stderr_log_path(cfg: dict) -> str:
    log_file = cfg["paths"].get("log_file", "")
    if not log_file:
        return os.devnull
    return os.path.join(os.path.dirname(log_file), "winws-stderr.log")


def read_stderr_tail(cfg: dict, limit: int = 200) -> str:
    err_path = stderr_log_path(cfg)
    if not err_path or err_path == os.devnull or not os.path.exists(err_path):
        return ""
    try:
        with open(err_path, "r", encoding="utf-8", errors="replace") as f:
            data = f.read().strip()
        return data[-limit:] if len(data) > limit else data
    except Exception:
        return ""


def detect_physical_source_ip(target_host: str = "") -> str | None:
    """Detect local physical IPv4 (skipping 198.18.x.x TUN fake-ip adapters) for direct probes."""
    probes = [p for p in (target_host, "172.16.0.1", "192.168.1.1", "223.5.5.5") if p]
    for probe_ip in probes:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        try:
            s.connect((probe_ip, 80))
            ip = s.getsockname()[0]
            if ip and not ip.startswith(("127.", "198.18.", "169.254.")):
                return ip
        except Exception:
            pass
        finally:
            try:
                s.close()
            except Exception:
                pass
    return None


def verify_tls_socket(sock: socket.socket, sni: str, expected_fp: str = "", log_file: str = ""):
    ctx = ssl.create_default_context()
    ctx.check_hostname = False
    ctx.verify_mode = ssl.CERT_NONE
    ss = ctx.wrap_socket(sock, server_hostname=sni)
    try:
        der = ss.getpeercert(binary_form=True)
        if not der:
            return False, "NO_CERT"
        fp = hashlib.sha256(der).hexdigest().lower()
        if expected_fp and fp != expected_fp:
            log(log_file, f"ALERT: {sni} unexpected cert SHA-256 {fp}")
            return False, "FP_MISMATCH"
        return True, "OK"
    finally:
        try:
            ss.close()
        except Exception:
            pass


def probe_target(host: str, port: int, sni: str, expected_fp: str = "", log_file: str = "", src_ip: str | None = None):
    s = None
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        s.settimeout(5)
        if src_ip:
            try:
                s.bind((src_ip, 0))
            except Exception:
                pass
        s.connect((host, port))
    except Exception as exc:
        if s is not None:
            try:
                s.close()
            except Exception:
                pass
        return "SYN_TIMEOUT", type(exc).__name__

    try:
        ok, detail = verify_tls_socket(s, sni, expected_fp=expected_fp, log_file=log_file)
        return ("OK", detail) if ok else ("TLS_FAIL", detail)
    except Exception as exc:
        return "TLS_FAIL", type(exc).__name__
    finally:
        if s is not None:
            try:
                s.close()
            except Exception:
                pass


def probe_byedpi(cfg: dict):
    bd = cfg["byedpi"]
    tgt = cfg["primary_target"]
    sb = None
    try:
        sb = socket.create_connection((bd["listen_host"], bd["listen_port"]), timeout=4)
        sb.sendall(b"\x05\x01\x00")
        auth = sb.recv(4)
        if len(auth) < 2 or auth[1] != 0:
            return False, "BYEDPI_AUTH_ERR"
        host_bytes = tgt["host"].encode("ascii")
        try:
            addr_part = b"\x01" + socket.inet_aton(tgt["host"])
        except OSError:
            addr_part = b"\x03" + bytes([len(host_bytes)]) + host_bytes
        sb.sendall(b"\x05\x01\x00" + addr_part + struct.pack("!H", tgt["port"]))
        conn = sb.recv(32)
        if len(conn) < 2 or conn[1] != 0:
            return False, "BYEDPI_CONNECT_FAIL"
        ok, detail = verify_tls_socket(
            sb, tgt["sni"], expected_fp=tgt["expected_cert_sha256"], log_file=cfg["paths"]["log_file"]
        )
        return (True, "OK+ByeDPI") if ok else (False, f"BYEDPI_{detail}")
    except Exception as exc:
        return False, f"BYEDPI_{type(exc).__name__}"
    finally:
        if sb is not None:
            try:
                sb.close()
            except Exception:
                pass


def stop_proc(image_name: str):
    if os.name == "nt":
        subprocess.run(["taskkill", "/F", "/IM", image_name], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)


def stop_all_engines():
    stop_proc("winws.exe")
    stop_proc("winws2.exe")


def has_ipset_entries(path: str) -> bool:
    if not path or not os.path.exists(path):
        return False
    try:
        with open(path, "r", encoding="utf-8-sig", errors="ignore") as f:
            for line in f:
                s = line.strip()
                if s and not s.startswith("#"):
                    return True
    except Exception:
        return False
    return False


def collect_wf_ports(cfg: dict) -> tuple[list[str], bool, bool]:
    primary = cfg["primary_target"]
    secondary = cfg["secondary_target"]
    extra = cfg["extra_ipset"]
    extra_file = cfg["paths"]["extra_ipset_file"]
    cf = cfg["cloudflare"]
    cf_ranges = cfg["paths"]["cf_ranges_file"]

    wf_ports = []
    if primary["host"]:
        wf_ports.append(str(primary["port"]))
    if secondary["enabled"] and secondary["host"] and str(secondary["port"]) not in wf_ports:
        wf_ports.append(str(secondary["port"]))
    extra_enabled = extra["enabled"] and bool(extra["ports"]) and has_ipset_entries(extra_file)
    if extra_enabled:
        for p in extra["ports"]:
            if p not in wf_ports:
                wf_ports.append(p)
    cf_enabled = cf["enabled"] and os.path.exists(cf_ranges) and bool(cf["ports"])
    if cf_enabled:
        for p in cf["ports"]:
            if p not in wf_ports:
                wf_ports.append(p)
    return wf_ports, extra_enabled, cf_enabled


def build_winws_args(strategy: str, cfg: dict) -> list[str]:
    winws_exe = cfg["paths"]["winws_exe"]
    primary = cfg["primary_target"]
    secondary = cfg["secondary_target"]
    extra = cfg["extra_ipset"]
    extra_file = cfg["paths"]["extra_ipset_file"]
    cf = cfg["cloudflare"]
    cf_ranges = cfg["paths"]["cf_ranges_file"]

    wf_ports, extra_enabled, cf_enabled = collect_wf_ports(cfg)
    args = [winws_exe, "--wf-l3=ipv4", f'--wf-tcp={",".join(wf_ports)}']
    has_profile = False

    if primary["host"]:
        args += [f'--filter-tcp={primary["port"]}', f'--ipset-ip={primary["host"]}'] + strategy.split()
        has_profile = True

    if secondary["enabled"] and secondary["host"]:
        if has_profile:
            args.append("--new")
        args += [f'--filter-tcp={secondary["port"]}', f'--ipset-ip={secondary["host"]}'] + strategy.split()
        has_profile = True

    if extra_enabled:
        if has_profile:
            args.append("--new")
        extra_strat = extra["strategy"] or strategy
        args += [f'--filter-tcp={",".join(extra["ports"])}', f"--ipset={extra_file}"] + extra_strat.split()
        has_profile = True

    if cf_enabled:
        if has_profile:
            args.append("--new")
        args += [f'--filter-tcp={",".join(cf["ports"])}', f"--ipset={cf_ranges}"] + cf["strategy"].split()

    return args


def build_winws2_args(strategy_tpl: str, cfg: dict) -> list[str]:
    winws2_exe = cfg["paths"]["winws2_exe"]
    lua_dir = cfg["paths"]["winws2_lua_dir"]
    primary = cfg["primary_target"]
    secondary = cfg["secondary_target"]
    extra = cfg["extra_ipset"]
    extra_file = cfg["paths"]["extra_ipset_file"]
    cf = cfg["cloudflare"]
    cf_ranges = cfg["paths"]["cf_ranges_file"]

    wf_ports, extra_enabled, cf_enabled = collect_wf_ports(cfg)
    tls_strat = strategy_tpl.format(blob="fake_default_tls")
    args = [
        winws2_exe,
        "--wf-l3=ipv4",
        f'--wf-tcp-out={",".join(wf_ports)}',
        f'--wf-priority={cfg["wf_priority"]}',
        f'--lua-init=@{os.path.join(lua_dir, "zapret-lib.lua")}',
        f'--lua-init=@{os.path.join(lua_dir, "zapret-antidpi.lua")}',
    ]
    has_profile = False

    if primary["host"]:
        args += [f'--filter-tcp={primary["port"]}', f'--ipset-ip={primary["host"]}'] + tls_strat.split()
        has_profile = True

    if secondary["enabled"] and secondary["host"]:
        if has_profile:
            args.append("--new")
        args += [f'--filter-tcp={secondary["port"]}', f'--ipset-ip={secondary["host"]}'] + tls_strat.split()
        has_profile = True

    if extra_enabled:
        if has_profile:
            args.append("--new")
        extra_strat = extra["strategy_v2"] or tls_strat
        args += [f'--filter-tcp={",".join(extra["ports"])}', f"--ipset={extra_file}"] + extra_strat.split()
        has_profile = True

    if cf_enabled:
        if has_profile:
            args.append("--new")
        args += [f'--filter-tcp={",".join(cf["ports"])}', f"--ipset={cf_ranges}"] + cf["strategy_v2"].split()

    return args


def build_engine_args(engine: str, idx: int, cfg: dict) -> list[str]:
    if engine == "winws2":
        st = cfg["strategies_v2"][idx % len(cfg["strategies_v2"])]
        return build_winws2_args(st, cfg)
    st = cfg["strategies"][idx % len(cfg["strategies"])]
    return build_winws_args(st, cfg)


def build_byedpi_args(cfg: dict) -> list[str]:
    bd = cfg["byedpi"]
    return [cfg["paths"]["ciadpi_exe"], "-i", bd["listen_host"], "-p", str(bd["listen_port"])] + bd["args"]


def start_engine(engine: str, idx: int, cfg: dict):
    args = build_engine_args(engine, idx, cfg)
    work_dir = os.path.dirname(args[0])
    creation_flags = getattr(subprocess, "CREATE_NO_WINDOW", 0)
    err_path = stderr_log_path(cfg)
    if err_path != os.devnull:
        os.makedirs(os.path.dirname(err_path), exist_ok=True)
    err_fh = open(err_path, "wb")
    try:
        proc = subprocess.Popen(
            args,
            cwd=work_dir,
            stdout=subprocess.DEVNULL,
            stderr=err_fh,
            creationflags=creation_flags,
        )
    except OSError as exc:
        log(cfg["paths"]["log_file"], f"ERROR: failed to launch {engine} ({type(exc).__name__}: {exc})")
        return None, args
    finally:
        try:
            err_fh.close()
        except Exception:
            pass
    log(cfg["paths"]["log_file"], f'{engine} started (pid={proc.pid}, strategy#{idx}): {" ".join(args[1:])}')
    return proc, args


def start_ciadpi(cfg: dict):
    if not cfg["byedpi"]["enabled"]:
        return None
    ciadpi_exe = cfg["paths"]["ciadpi_exe"]
    if not _is_readable_file(ciadpi_exe):
        log(cfg["paths"]["log_file"], f"WARN: ciadpi not found or unreadable at {ciadpi_exe}, skipping L7 backup engine")
        return None
    args = build_byedpi_args(cfg)
    creation_flags = getattr(subprocess, "CREATE_NO_WINDOW", 0)
    try:
        proc = subprocess.Popen(
            args,
            cwd=os.path.dirname(ciadpi_exe),
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            creationflags=creation_flags,
        )
        log(cfg["paths"]["log_file"], f'ciadpi L7 started (pid={proc.pid}): {" ".join(args[1:])}')
        return proc
    except OSError as exc:
        log(cfg["paths"]["log_file"], f"WARN: failed to launch ciadpi ({type(exc).__name__}: {exc}), continuing with primary engine")
        return None


def run_loop(config_path: str):
    idx = 0
    tls_fails = 0
    secondary_rounds = 0
    rotations = 0
    cfg = load_config(config_path)
    log_file = cfg["paths"]["log_file"]

    if not cfg["primary_target"]["host"]:
        raise RuntimeError("primary_target.host is empty; please configure config/watchdog.json")

    engine = resolve_engine(cfg)
    bin_path = cfg["paths"]["winws2_exe"] if engine == "winws2" else cfg["paths"]["winws_exe"]
    if not os.path.exists(bin_path):
        raise FileNotFoundError(f"{engine} binary not found at {bin_path}")

    log(
        log_file,
        f'Watchdog v4 started | engine={engine} primary={cfg["primary_target"]["name"]} '
        f'secondary_enabled={cfg["secondary_target"]["enabled"]} cf_enabled={cfg["cloudflare"]["enabled"]}',
    )
    stop_all_engines()
    stop_proc("ciadpi.exe")
    time.sleep(0.5)

    byedpi_proc = start_ciadpi(cfg)
    active_byedpi_args = build_byedpi_args(cfg) if byedpi_proc is not None else None
    engine_proc, active_engine_args = start_engine(engine, idx, cfg)
    time.sleep(2.5)

    if (
        engine == "winws2"
        and (engine_proc is None or engine_proc.poll() is not None)
        and cfg["winws2_fallback"]
        and os.path.exists(cfg["paths"]["winws_exe"])
    ):
        rc = None if engine_proc is None else engine_proc.returncode
        err_txt = read_stderr_tail(cfg, limit=200)
        log(log_file, f"WARN: winws2 failed to stay up (rc={rc} err={err_txt!r}), falling back to winws")
        engine = "winws"
        engine_proc, active_engine_args = start_engine(engine, idx, cfg)
        time.sleep(2.0)

    try:
        while True:
            try:
                try:
                    cfg = load_config(config_path)
                except Exception as exc:
                    log(log_file, f"WARN: failed to reload config, keeping previous: {exc}")

                log_file = cfg["paths"]["log_file"]
                strat_count = len(cfg["strategies_v2"] if engine == "winws2" else cfg["strategies"])
                idx = idx % strat_count
                timing = cfg["timing"]

                desired_byedpi_args = build_byedpi_args(cfg) if cfg["byedpi"]["enabled"] else None
                if desired_byedpi_args != active_byedpi_args:
                    if byedpi_proc is not None or active_byedpi_args is not None:
                        stop_proc("ciadpi.exe")
                    if desired_byedpi_args is not None:
                        byedpi_proc = start_ciadpi(cfg)
                        active_byedpi_args = desired_byedpi_args if byedpi_proc is not None else None
                        log(log_file, "config changed, reloaded ciadpi")
                    else:
                        byedpi_proc = None
                        active_byedpi_args = None
                        log(log_file, "config changed, reloaded ciadpi (disabled)")
                    time.sleep(1)
                elif cfg["byedpi"]["enabled"] and (byedpi_proc is None or byedpi_proc.poll() is not None):
                    if byedpi_proc is not None:
                        log(log_file, f"WARN: ciadpi exited (rc={byedpi_proc.returncode}), restarting...")
                    byedpi_proc = start_ciadpi(cfg)
                    active_byedpi_args = build_byedpi_args(cfg) if byedpi_proc is not None else None
                    time.sleep(1)

                desired_engine_args = build_engine_args(engine, idx, cfg)
                if desired_engine_args != active_engine_args:
                    stop_all_engines()
                    engine_proc, active_engine_args = start_engine(engine, idx, cfg)
                    log(log_file, f"config changed, reloaded {engine} (strategy#{idx})")
                    time.sleep(2)
                elif engine_proc is None or engine_proc.poll() is not None:
                    rc = None if engine_proc is None else engine_proc.returncode
                    err_txt = read_stderr_tail(cfg, limit=200)
                    log(log_file, f"WARN: {engine} exited (rc={rc} err={err_txt!r}), restarting strategy#{idx}...")
                    if engine == "winws2" and cfg["winws2_fallback"] and _is_readable_file(cfg["paths"]["winws_exe"]):
                        log(log_file, "WARN: falling back from winws2 to winws for stability")
                        engine = "winws"
                    engine_proc, active_engine_args = start_engine(engine, idx, cfg)
                    time.sleep(2)

                p = cfg["primary_target"]
                src_ip = detect_physical_source_ip(p["host"])
                p_state, p_detail = probe_target(
                    p["host"], p["port"], p["sni"], expected_fp=p["expected_cert_sha256"], log_file=log_file, src_ip=src_ip
                )
                if p_state == "OK":
                    if cfg["byedpi"]["enabled"]:
                        _, bd_detail = probe_byedpi(cfg)
                        p_summary = f'{p["name"]}=OK({bd_detail})'
                    else:
                        p_summary = f'{p["name"]}=OK'
                elif p_state == "SYN_TIMEOUT":
                    p_summary = f'{p["name"]}=SYN_TIMEOUT(cooldown, rotation frozen)'
                else:
                    p_summary = f'{p["name"]}=TLS_FAIL({p_detail})'

                states = [p_state]
                parts = [p_summary]

                sec = cfg["secondary_target"]
                if sec["enabled"] and sec["host"]:
                    s_state, s_detail = probe_target(
                        sec["host"], sec["port"], sec["sni"], expected_fp=sec["expected_cert_sha256"], log_file=log_file, src_ip=src_ip
                    )
                    states.append(s_state)
                    if s_state == "SYN_TIMEOUT":
                        parts.append(f'{sec["name"]}=SYN_TIMEOUT(cooldown)')
                    else:
                        parts.append(f'{sec["name"]}={s_state}({s_detail})')

                any_ok = any(st == "OK" for st in states)
                all_syn_timeout = all(st == "SYN_TIMEOUT" for st in states)
                any_tls_fail = any(st == "TLS_FAIL" for st in states)
                sleep_sec = timing["check_every_sec"]

                if all_syn_timeout:
                    tls_fails = 0
                    sleep_sec = timing["cooldown_check_every_sec"]
                    if idx != 0:
                        log(log_file, f'[{engine}] strategy#{idx} {" | ".join(parts)} -> SYN cooldown, reverting to #0')
                        stop_all_engines()
                        idx = 0
                        secondary_rounds = 0
                        engine_proc, active_engine_args = start_engine(engine, idx, cfg)
                        time.sleep(2)
                    else:
                        log(log_file, f'[{engine}] strategy#{idx} {" | ".join(parts)} -> holding #0 for {sleep_sec}s')
                elif any_ok:
                    tls_fails = 0
                    log(log_file, f'[{engine}] strategy#{idx} {" | ".join(parts)} tls_fails=0')
                    if idx != 0:
                        secondary_rounds += 1
                        if secondary_rounds >= timing["primary_retry_rounds"]:
                            log(log_file, f'[{engine}] secondary#{idx} stable for {timing["primary_retry_rounds"]} rounds, reverting to #0...')
                            stop_all_engines()
                            idx = 0
                            secondary_rounds = 0
                            engine_proc, active_engine_args = start_engine(engine, idx, cfg)
                            time.sleep(2)
                    else:
                        secondary_rounds = 0
                elif any_tls_fail:
                    tls_fails += 1
                    log(log_file, f'[{engine}] strategy#{idx} {" | ".join(parts)} tls_fails={tls_fails}/{timing["tls_fails_needed"]}')
                    if tls_fails >= timing["tls_fails_needed"]:
                        stop_all_engines()
                        idx = (idx + 1) % strat_count
                        secondary_rounds = 0
                        tls_fails = 0
                        rotations += 1
                        if idx == 0 and engine == "winws2" and cfg["winws2_fallback"] and _is_readable_file(cfg["paths"]["winws_exe"]):
                            log(log_file, "winws2 exhausted strategy pool, falling back to winws")
                            engine = "winws"
                        log(log_file, f"[{engine}] consecutive TLS failures, rotating to strategy#{idx}")
                        engine_proc, active_engine_args = start_engine(engine, idx, cfg)
                        time.sleep(2)
                else:
                    log(log_file, f'[{engine}] strategy#{idx} {" | ".join(parts)}')

                write_status_snapshot(
                    cfg,
                    {
                        "updated_at": time.strftime("%Y-%m-%d %H:%M:%S"),
                        "engine": engine,
                        "strategy_idx": idx,
                        "rotations": rotations,
                        "tls_fails": tls_fails,
                        "direct_src_ip": src_ip,
                        "summary": " | ".join(parts),
                    },
                )
                time.sleep(sleep_sec)
            except Exception as loop_exc:
                log(log_file, f"WARN: watchdog loop caught {type(loop_exc).__name__}: {loop_exc}; retrying in 10s")
                time.sleep(10)
    finally:
        for proc in (engine_proc, byedpi_proc):
            if proc is not None and proc.poll() is None:
                try:
                    proc.terminate()
                except Exception:
                    pass


def probe_once(cfg: dict) -> int:
    states = []
    p = cfg["primary_target"]
    if not p["host"]:
        print("PRIMARY: ERROR (primary_target.host is empty)")
        return 1
    src_ip = detect_physical_source_ip(p["host"])
    p_state, p_detail = probe_target(
        p["host"], p["port"], p["sni"], expected_fp=p["expected_cert_sha256"], log_file="", src_ip=src_ip
    )
    states.append(p_state)
    print(f'{p["name"]} ({p["host"]}:{p["port"]} via {src_ip or "default"}): {p_state} ({p_detail})')

    if cfg["byedpi"]["enabled"]:
        bd_ok, bd_detail = probe_byedpi(cfg)
        print(f'BYEDPI ({cfg["byedpi"]["listen_host"]}:{cfg["byedpi"]["listen_port"]}): {"OK" if bd_ok else "FAIL"} ({bd_detail})')

    sec = cfg["secondary_target"]
    if sec["enabled"] and sec["host"]:
        s_state, s_detail = probe_target(
            sec["host"], sec["port"], sec["sni"], expected_fp=sec["expected_cert_sha256"], log_file="", src_ip=src_ip
        )
        states.append(s_state)
        print(f'{sec["name"]} ({sec["host"]}:{sec["port"]}): {s_state} ({s_detail})')

    return 0 if any(st == "OK" for st in states) else 1


def main():
    default_cfg = DEFAULT_CONFIG_PATH if os.path.exists(DEFAULT_CONFIG_PATH) else FALLBACK_CONFIG_PATH
    parser = argparse.ArgumentParser(description="Dual-engine anti-poisoning DPI desync watchdog (v4)")
    parser.add_argument("--config", default=default_cfg, help="Path to watchdog JSON config")
    parser.add_argument("--dry-run", action="store_true", help="Validate config and print resolved command lines")
    parser.add_argument("--probe-once", action="store_true", help="Probe configured targets once and exit")
    args = parser.parse_args()

    cfg = load_config(args.config)
    if args.dry_run:
        eng = resolve_engine(cfg)
        print("Config loaded   :", cfg["config_path"])
        print(f"Resolved engine : {eng} (pref={cfg['engine']}, winws2_avail={winws2_available(cfg)})")
        print("winws2 cmd      :", " ".join(build_engine_args("winws2", 0, cfg)))
        print("winws  cmd      :", " ".join(build_engine_args("winws", 0, cfg)))
        if cfg["byedpi"]["enabled"]:
            print("ciadpi cmd      :", " ".join(build_byedpi_args(cfg)))
        sys.exit(0)

    if args.probe_once:
        sys.exit(probe_once(cfg))

    try:
        run_loop(args.config)
    except KeyboardInterrupt:
        pass


if __name__ == "__main__":
    main()
