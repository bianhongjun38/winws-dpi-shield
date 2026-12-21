# -*- coding: utf-8 -*-
"""
watchdog.py -- Anti-poisoning multi-target DPI desync watchdog (v3 architecture).

Key capabilities:
1. Separates SYN_TIMEOUT (IP-level cooldown/blacklist) from TLS_FAIL (DPI signature mismatch):
   never rotates strategies during SYN cooldown, preventing self-poisoning on unban.
2. Curated syndata-only strategy pool with automatic fallback to optimal primary strategy #0.
3. Co-supervises user-mode byedpi (ciadpi.exe) SOCKS5 L7 engine with optional cert pinning.
4. Supports JSON hot-reload for primary relay, optional secondary target, and Cloudflare 5-port ipset.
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

    return {
        "config_path": config_path,
        "paths": {
            "winws_exe": resolve_path(cfg_dir, paths_raw.get("winws_exe", "../bin/zapret/winws.exe")),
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
        },
        "cloudflare": {
            "enabled": bool(cf_raw.get("enabled", True)),
            "ports": [str(int(p)) for p in cf_raw.get("ports", [8880, 2052, 2082, 2086, 2095])],
            "strategy": str(cf_raw.get("strategy", DEFAULT_STRATEGIES[0])).strip() or DEFAULT_STRATEGIES[0],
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
    }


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


def probe_target(host: str, port: int, sni: str, expected_fp: str = "", log_file: str = ""):
    s = None
    try:
        s = socket.create_connection((host, port), timeout=5)
    except Exception as exc:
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


def build_winws_args(strategy: str, cfg: dict) -> list[str]:
    winws_exe = cfg["paths"]["winws_exe"]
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


def build_byedpi_args(cfg: dict) -> list[str]:
    bd = cfg["byedpi"]
    return [cfg["paths"]["ciadpi_exe"], "-i", bd["listen_host"], "-p", str(bd["listen_port"])] + bd["args"]


def start_winws(strategy: str, cfg: dict):
    args = build_winws_args(strategy, cfg)
    winws_dir = os.path.dirname(args[0])
    creation_flags = getattr(subprocess, "CREATE_NO_WINDOW", 0)
    err_path = stderr_log_path(cfg)
    if err_path != os.devnull:
        os.makedirs(os.path.dirname(err_path), exist_ok=True)
    err_fh = open(err_path, "wb")
    try:
        proc = subprocess.Popen(
            args,
            cwd=winws_dir,
            stdout=subprocess.DEVNULL,
            stderr=err_fh,
            creationflags=creation_flags,
        )
    finally:
        try:
            err_fh.close()
        except Exception:
            pass
    log(cfg["paths"]["log_file"], f'winws started (pid={proc.pid}): {" ".join(args[1:])}')
    return proc


def start_ciadpi(cfg: dict):
    if not cfg["byedpi"]["enabled"]:
        return None
    ciadpi_exe = cfg["paths"]["ciadpi_exe"]
    if not os.path.exists(ciadpi_exe):
        log(cfg["paths"]["log_file"], f"WARN: ciadpi not found at {ciadpi_exe}, skipping L7 backup engine")
        return None
    args = build_byedpi_args(cfg)
    creation_flags = getattr(subprocess, "CREATE_NO_WINDOW", 0)
    proc = subprocess.Popen(
        args,
        cwd=os.path.dirname(ciadpi_exe),
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
        creationflags=creation_flags,
    )
    log(cfg["paths"]["log_file"], f'ciadpi L7 started (pid={proc.pid}): {" ".join(args[1:])}')
    return proc


def run_loop(config_path: str):
    idx = 0
    tls_fails = 0
    secondary_rounds = 0
    cfg = load_config(config_path)
    log_file = cfg["paths"]["log_file"]

    if not cfg["primary_target"]["host"]:
        raise RuntimeError("primary_target.host is empty; please configure config/watchdog.json")
    if not os.path.exists(cfg["paths"]["winws_exe"]):
        raise FileNotFoundError(f'winws.exe not found at {cfg["paths"]["winws_exe"]}')

    log(
        log_file,
        f'Watchdog v3 started | primary={cfg["primary_target"]["name"]} '
        f'secondary_enabled={cfg["secondary_target"]["enabled"]} cf_enabled={cfg["cloudflare"]["enabled"]}',
    )
    stop_proc("winws.exe")
    stop_proc("ciadpi.exe")
    time.sleep(0.5)

    byedpi_proc = start_ciadpi(cfg)
    active_byedpi_args = build_byedpi_args(cfg) if byedpi_proc is not None else None
    active_winws_args = build_winws_args(cfg["strategies"][idx], cfg)
    winws_proc = start_winws(cfg["strategies"][idx], cfg)
    time.sleep(2)

    try:
        while True:
            try:
                cfg = load_config(config_path)
            except Exception as exc:
                log(log_file, f"WARN: failed to reload config, keeping previous: {exc}")

            log_file = cfg["paths"]["log_file"]
            strategies = cfg["strategies"]
            idx = idx % len(strategies)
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

            desired_winws_args = build_winws_args(strategies[idx], cfg)
            if desired_winws_args != active_winws_args:
                stop_proc("winws.exe")
                winws_proc = start_winws(strategies[idx], cfg)
                active_winws_args = desired_winws_args
                log(log_file, f"config changed, reloaded winws (strategy#{idx})")
                time.sleep(2)
            elif winws_proc is None or winws_proc.poll() is not None:
                rc = None if winws_proc is None else winws_proc.returncode
                err_txt = read_stderr_tail(cfg, limit=200)
                log(log_file, f"WARN: winws exited (rc={rc} err={err_txt!r}), restarting strategy#{idx}...")
                winws_proc = start_winws(strategies[idx], cfg)
                active_winws_args = desired_winws_args
                time.sleep(2)

            p = cfg["primary_target"]
            p_state, p_detail = probe_target(
                p["host"], p["port"], p["sni"], expected_fp=p["expected_cert_sha256"], log_file=log_file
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
                    sec["host"], sec["port"], sec["sni"], expected_fp=sec["expected_cert_sha256"], log_file=log_file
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
                    log(log_file, f'strategy#{idx} {" | ".join(parts)} -> all targets in SYN cooldown, reverting to #0')
                    stop_proc("winws.exe")
                    idx = 0
                    secondary_rounds = 0
                    active_winws_args = build_winws_args(strategies[idx], cfg)
                    winws_proc = start_winws(strategies[idx], cfg)
                    time.sleep(2)
                else:
                    log(log_file, f'strategy#{idx} {" | ".join(parts)} -> holding #0 for {sleep_sec}s')
            elif any_ok:
                tls_fails = 0
                log(log_file, f'strategy#{idx} {" | ".join(parts)} tls_fails=0')
                if idx != 0:
                    secondary_rounds += 1
                    if secondary_rounds >= timing["primary_retry_rounds"]:
                        log(log_file, f'secondary#{idx} stable for {timing["primary_retry_rounds"]} rounds, reverting to #0...')
                        stop_proc("winws.exe")
                        idx = 0
                        secondary_rounds = 0
                        active_winws_args = build_winws_args(strategies[idx], cfg)
                        winws_proc = start_winws(strategies[idx], cfg)
                        time.sleep(2)
                else:
                    secondary_rounds = 0
            elif any_tls_fail:
                tls_fails += 1
                log(log_file, f'strategy#{idx} {" | ".join(parts)} tls_fails={tls_fails}/{timing["tls_fails_needed"]}')
                if tls_fails >= timing["tls_fails_needed"]:
                    stop_proc("winws.exe")
                    idx = (idx + 1) % len(strategies)
                    secondary_rounds = 0
                    tls_fails = 0
                    log(log_file, f"consecutive TLS failures, rotating to strategy#{idx}: {strategies[idx]}")
                    active_winws_args = build_winws_args(strategies[idx], cfg)
                    winws_proc = start_winws(strategies[idx], cfg)
                    time.sleep(2)
            else:
                log(log_file, f'strategy#{idx} {" | ".join(parts)}')

            time.sleep(sleep_sec)
    finally:
        for proc in (winws_proc, byedpi_proc):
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
    p_state, p_detail = probe_target(
        p["host"], p["port"], p["sni"], expected_fp=p["expected_cert_sha256"], log_file=""
    )
    states.append(p_state)
    print(f'{p["name"]} ({p["host"]}:{p["port"]}): {p_state} ({p_detail})')

    if cfg["byedpi"]["enabled"]:
        bd_ok, bd_detail = probe_byedpi(cfg)
        print(f'BYEDPI ({cfg["byedpi"]["listen_host"]}:{cfg["byedpi"]["listen_port"]}): {"OK" if bd_ok else "FAIL"} ({bd_detail})')

    sec = cfg["secondary_target"]
    if sec["enabled"] and sec["host"]:
        s_state, s_detail = probe_target(
            sec["host"], sec["port"], sec["sni"], expected_fp=sec["expected_cert_sha256"], log_file=""
        )
        states.append(s_state)
        print(f'{sec["name"]} ({sec["host"]}:{sec["port"]}): {s_state} ({s_detail})')

    return 0 if any(st == "OK" for st in states) else 1


def main():
    default_cfg = DEFAULT_CONFIG_PATH if os.path.exists(DEFAULT_CONFIG_PATH) else FALLBACK_CONFIG_PATH
    parser = argparse.ArgumentParser(description="Anti-poisoning multi-target DPI desync watchdog (v3)")
    parser.add_argument("--config", default=default_cfg, help="Path to watchdog JSON config")
    parser.add_argument("--dry-run", action="store_true", help="Validate config and print resolved command lines")
    parser.add_argument("--probe-once", action="store_true", help="Probe configured targets once and exit")
    args = parser.parse_args()

    cfg = load_config(args.config)
    if args.dry_run:
        print("Config loaded:", cfg["config_path"])
        print("winws cmd   :", " ".join(build_winws_args(cfg["strategies"][0], cfg)))
        if cfg["byedpi"]["enabled"]:
            print("ciadpi cmd  :", " ".join(build_byedpi_args(cfg)))
        sys.exit(0)

    if args.probe_once:
        sys.exit(probe_once(cfg))

    try:
        run_loop(args.config)
    except KeyboardInterrupt:
        pass


if __name__ == "__main__":
    main()
