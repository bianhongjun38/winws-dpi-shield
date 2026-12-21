# -*- coding: utf-8 -*-
"""
dpi_phase_monitor.py -- DPI STRICT/LOOSE phase monitor & byedpi orthogonal vector verifier.

Compares direct TLS handshake (baseline) against two independent byedpi L7 vectors:
- splitSNI (`-s 1+s`)
- tlsrec32 (`-r 32`)
Properly performs SOCKS5 handshake before wrapping TLS on the tunnel socket.
"""
import argparse
import os
import socket
import ssl
import struct
import subprocess
import time

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DEFAULT_CIADPI = os.path.join(REPO_ROOT, "bin", "byedpi", "ciadpi.exe")
DEFAULT_LOG = os.path.join(REPO_ROOT, "logs", "dpi-phase-monitor.log")


def log(log_file: str, msg: str):
    line = f'[{time.strftime("%H:%M:%S")}] {msg}'
    print(line, flush=True)
    if log_file:
        os.makedirs(os.path.dirname(os.path.abspath(log_file)), exist_ok=True)
        with open(log_file, "a", encoding="utf-8") as f:
            f.write(line + "\n")


def direct_tls_ok(ip: str, port: int, sni: str) -> bool:
    s = None
    ss = None
    try:
        s = socket.create_connection((ip, port), timeout=6)
        ctx = ssl.create_default_context()
        ctx.check_hostname = False
        ctx.verify_mode = ssl.CERT_NONE
        ss = ctx.wrap_socket(s, server_hostname=sni)
        return True
    except Exception:
        return False
    finally:
        for sock in (ss, s):
            if sock is not None:
                try:
                    sock.close()
                except Exception:
                    pass


def socks5_tls_test(ciadpi_exe: str, local_port: int, target_ip: str, target_port: int, sni: str, extra_args: list[str]):
    if not os.path.exists(ciadpi_exe):
        return "MISSING_BIN"
    creation_flags = getattr(subprocess, "CREATE_NO_WINDOW", 0)
    cmd = [ciadpi_exe, "-i", "127.0.0.1", "-p", str(local_port), "-K", "tls", "-V", str(target_port)] + extra_args
    p = subprocess.Popen(
        cmd,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
        creationflags=creation_flags,
    )
    time.sleep(2.5)
    if p.poll() is not None:
        return "PROC_EXITED"
    ok = False
    s = None
    ss = None
    try:
        s = socket.create_connection(("127.0.0.1", local_port), timeout=6)
        s.sendall(b"\x05\x01\x00")
        auth = s.recv(4)
        if len(auth) >= 2 and auth[1] == 0:
            s.sendall(b"\x05\x01\x00\x01" + socket.inet_aton(target_ip) + struct.pack("!H", target_port))
            resp = s.recv(16)
            if len(resp) >= 2 and resp[1] == 0:
                ctx = ssl.create_default_context()
                ctx.check_hostname = False
                ctx.verify_mode = ssl.CERT_NONE
                ss = ctx.wrap_socket(s, server_hostname=sni)
                ok = True
    except Exception:
        ok = False
    finally:
        for sock in (ss, s):
            if sock is not None:
                try:
                    sock.close()
                except Exception:
                    pass
        try:
            p.kill()
            p.wait(timeout=3)
        except Exception:
            pass
    time.sleep(0.4)
    return "OK" if ok else "FAIL"


def main():
    parser = argparse.ArgumentParser(description="DPI STRICT/LOOSE phase monitor")
    parser.add_argument("--host", required=True, help="Target IPv4 address")
    parser.add_argument("--port", type=int, default=443, help="Target TLS port")
    parser.add_argument("--sni", default="learn.microsoft.com", help="TLS SNI hostname")
    parser.add_argument("--ciadpi", default=DEFAULT_CIADPI, help="Path to ciadpi.exe")
    parser.add_argument("--log", default=DEFAULT_LOG, help="Log output path")
    parser.add_argument("--rounds", type=int, default=10, help="Number of probe rounds")
    parser.add_argument("--interval", type=int, default=60, help="Seconds between rounds")
    args = parser.parse_args()

    log(args.log, f"Monitor started: target={args.host}:{args.port} sni={args.sni} rounds={args.rounds}")
    for i in range(1, args.rounds + 1):
        base = direct_tls_ok(args.host, args.port, args.sni)
        b1 = socks5_tls_test(args.ciadpi, 13101, args.host, args.port, args.sni, ["-s", "1+s"])
        b2 = socks5_tls_test(args.ciadpi, 13102, args.host, args.port, args.sni, ["-r", "32"])
        phase = "LOOSE" if base else "STRICT"
        log(
            args.log,
            f"round={i}: phase={phase} | direct={'OK' if base else 'FAIL'} | "
            f"byedpi-splitSNI={b1} | byedpi-tlsrec32={b2}",
        )
        if i < args.rounds:
            time.sleep(args.interval)
    log(args.log, "Monitor finished")


if __name__ == "__main__":
    main()
