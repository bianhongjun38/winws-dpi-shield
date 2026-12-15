# -*- coding: utf-8 -*-
"""
update_cf_pool.py -- Anti-poisoning APAC Cloudflare edge IP pool updater.

Workflow:
1. Collects candidate IPv4 addresses from:
   - User-supplied seed IP file / CLI args
   - Optional DoH domain sources (via domestic DoH resolver)
   - Optional safe TCPing scan via CloudflareSpeedTest (`cfst.exe -tp 8880 -dd`, no download test)
2. Probes each unique IP on :8880 with an RFC 7230 leading-CRLF `/cdn-cgi/trace` canary
   (passing requests do not trigger DPI poisoning).
3. Ranks APAC POPs (HKG/NRT/KIX/SIN/TPE/ICN...) first by HTTP latency and atomically writes `cf-pool.json`.
"""
import argparse
import concurrent.futures
import csv
import ipaddress
import json
import os
import re
import socket
import subprocess
import time
import urllib.request

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DEFAULT_OUT_JSON = os.path.join(REPO_ROOT, "config", "cf-pool.json")
DEFAULT_RANGES = os.path.join(REPO_ROOT, "config", "cf-official-ranges.txt")
DEFAULT_CFST_EXE = os.path.join(REPO_ROOT, "bin", "cfst", "cfst.exe")

APAC_COLOS = {"HKG", "NRT", "KIX", "OKA", "FUK", "SIN", "TPE", "KHH", "ICN", "MFM", "MNL", "BKK", "KUL", "CGK"}


def fetch_doh_a(domain: str, doh_endpoint: str, timeout: float = 4.0) -> list[str]:
    url = f"{doh_endpoint}?name={domain}&type=A"
    req = urllib.request.Request(url, headers={"Accept": "application/dns-json", "User-Agent": "winws-dpi-shield/1.0"})
    ips = []
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            data = json.loads(resp.read().decode("utf-8", "replace"))
            for ans in data.get("Answer", []):
                val = str(ans.get("data", "")).strip()
                try:
                    ip_obj = ipaddress.ip_address(val)
                    if ip_obj.version == 4:
                        ips.append(val)
                except ValueError:
                    pass
    except Exception:
        pass
    return ips


def run_cfst(cfst_exe: str, ranges_file: str, csv_out: str) -> list[str]:
    if not os.path.exists(cfst_exe) or not os.path.exists(ranges_file):
        print(f"[warn] cfst or ranges missing: exe={cfst_exe}, ranges={ranges_file}")
        return []
    cmd = [
        cfst_exe,
        "-f",
        ranges_file,
        "-tp",
        "8880",
        "-dd",
        "-n",
        "120",
        "-t",
        "2",
        "-tl",
        "130",
        "-tlr",
        "0",
        "-p",
        "0",
        "-o",
        csv_out,
    ]
    print("[cfst] running safe TCPing scan (-tp 8880 -dd)...", flush=True)
    subprocess.run(cmd, cwd=os.path.dirname(cfst_exe), stdin=subprocess.DEVNULL, check=False, timeout=90)
    ips = []
    if os.path.exists(csv_out):
        with open(csv_out, encoding="utf-8", errors="replace") as f:
            for row in csv.reader(f):
                if not row:
                    continue
                val = row[0].strip().strip('"')
                try:
                    if ipaddress.ip_address(val).version == 4:
                        ips.append(val)
                except ValueError:
                    pass
    print(f"[cfst] collected {len(ips)} candidate IPs", flush=True)
    return ips[:60]


def sample_cidr_candidates(ranges_file: str, per_cidr: int = 2) -> list[str]:
    """Fallback deterministic sampler from official CIDRs when neither cfst nor seed list is provided."""
    if not os.path.exists(ranges_file):
        return []
    sampled = []
    with open(ranges_file, encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line or line.startswith("#"):
                continue
            try:
                net = ipaddress.ip_network(line, strict=False)
                if net.version != 4 or net.num_addresses < 16:
                    continue
                step = max(1, (net.num_addresses - 2) // (per_cidr + 1))
                for i in range(1, per_cidr + 1):
                    addr = net.network_address + (i * step)
                    if addr in net:
                        sampled.append(str(addr))
            except ValueError:
                pass
    return sampled


def probe_ip_crlf(ip: str, port: int = 8880, timeout: float = 2.5) -> dict | None:
    s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    s.settimeout(timeout)
    t0 = time.perf_counter()
    try:
        s.connect((ip, port))
        syn_ms = round((time.perf_counter() - t0) * 1000, 1)
        req = (
            b"\r\nGET /cdn-cgi/trace HTTP/1.1\r\n"
            b"Host: www.cloudflare.com\r\n"
            b"User-Agent: Mozilla/5.0\r\n"
            b"Connection: close\r\n\r\n"
        )
        s.sendall(req)
        buf = b""
        while len(buf) < 4096:
            chunk = s.recv(2048)
            if not chunk:
                break
            buf += chunk
            if b"kex=" in buf:
                break
        tot_ms = round((time.perf_counter() - t0) * 1000, 1)
        txt = buf.decode("latin1", "replace")
        m_st = re.search(r"^HTTP/1\.[01]\s+(\d+)", txt)
        m_colo = re.search(r"colo=([A-Z0-9]+)", txt)
        if m_st and m_st.group(1) == "200" and m_colo:
            colo = m_colo.group(1)
            return {
                "ip": ip,
                "port": port,
                "syn_ms": syn_ms,
                "http_ms": tot_ms,
                "colo": colo,
                "apac": colo in APAC_COLOS,
            }
    except Exception:
        return None
    finally:
        try:
            s.close()
        except Exception:
            pass
    return None


def main():
    parser = argparse.ArgumentParser(description="Update APAC Cloudflare :8880 IP pool (CRLF safe)")
    parser.add_argument("--output", default=DEFAULT_OUT_JSON, help="Output cf-pool.json path")
    parser.add_argument("--ranges", default=DEFAULT_RANGES, help="Official Cloudflare IPv4 CIDR list")
    parser.add_argument("--cfst", action="store_true", help="Run cfst.exe -tp 8880 -dd for candidate discovery")
    parser.add_argument("--cfst-exe", default=DEFAULT_CFST_EXE, help="Path to cfst.exe")
    parser.add_argument("--seeds-file", default="", help="Optional text file with candidate IPs (one per line)")
    parser.add_argument("--doh-source", action="append", default=[], help="Optional preferred-IP domain resolved via DoH")
    parser.add_argument("--doh-endpoint", default="https://120.53.53.53/dns-query", help="JSON DoH endpoint")
    parser.add_argument("--port", type=int, default=8880, help="Target probe port (default: 8880)")
    args = parser.parse_args()

    candidates: list[str] = []

    if args.seeds_file and os.path.exists(args.seeds_file):
        with open(args.seeds_file, encoding="utf-8") as f:
            for line in f:
                ip = line.strip()
                if ip and not ip.startswith("#"):
                    candidates.append(ip)

    if args.doh_source:
        with concurrent.futures.ThreadPoolExecutor(max_workers=6) as ex:
            for res in ex.map(lambda d: fetch_doh_a(d, args.doh_endpoint), args.doh_source):
                candidates.extend(res)

    if args.cfst:
        csv_out = os.path.join(os.path.dirname(os.path.abspath(args.output)), "cfst-8880.csv")
        candidates.extend(run_cfst(args.cfst_exe, args.ranges, csv_out))

    if not candidates:
        print("[info] no --seeds-file/--doh-source/--cfst supplied, sampling from official CIDR ranges...")
        candidates.extend(sample_cidr_candidates(args.ranges, per_cidr=3))

    uniq = []
    seen = set()
    for ip in candidates:
        try:
            if ipaddress.ip_address(ip).version == 4 and ip not in seen:
                seen.add(ip)
                uniq.append(ip)
        except ValueError:
            pass

    print(f"[probe] checking {len(uniq)} unique IPs with CRLF canary on :{args.port}...", flush=True)
    ok = []
    with concurrent.futures.ThreadPoolExecutor(max_workers=16) as ex:
        for item in ex.map(lambda ip: probe_ip_crlf(ip, port=args.port), uniq):
            if item:
                ok.append(item)

    apac = sorted([x for x in ok if x["apac"]], key=lambda x: (x["http_ms"], x["syn_ms"]))
    other = sorted([x for x in ok if not x["apac"]], key=lambda x: (x["http_ms"], x["syn_ms"]))
    ordered = apac + other

    payload = {
        "updated_at": time.strftime("%Y-%m-%d %H:%M:%S"),
        "updated_ts": int(time.time()),
        "total_probed": len(uniq),
        "total_ok": len(ordered),
        "apac_count": len(apac),
        "asia_ips": [x["ip"] for x in apac],
        "all_ips": [x["ip"] for x in ordered],
        "details": ordered,
    }
    os.makedirs(os.path.dirname(os.path.abspath(args.output)), exist_ok=True)
    tmp = args.output + ".tmp"
    with open(tmp, "w", encoding="utf-8", newline="\n") as f:
        json.dump(payload, f, ensure_ascii=False, indent=2)
    os.replace(tmp, args.output)

    print(f"[done] OK={len(ordered)}/{len(uniq)}, APAC={len(apac)} -> {args.output}", flush=True)
    for row in ordered[:15]:
        tag = "APAC" if row["apac"] else "INTL"
        print(f"  [{tag}] {row['ip']:<16} syn={row['syn_ms']:>5}ms  http={row['http_ms']:>5}ms  colo={row['colo']}")


if __name__ == "__main__":
    main()
