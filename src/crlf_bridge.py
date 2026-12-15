# -*- coding: utf-8 -*-
"""
crlf_bridge.py -- Transparent local RFC 7230 CRLF-prefix bridge for restricted HTTP/XHTTP edges.

Features:
1. Listens on 127.0.0.1:18880 for plaintext HTTP/1.1 or XHTTP (packet-up) TCP streams.
2. Reads low-latency edge IP pool JSON (with 60s mtime hot-reload).
3. Rotates across Cloudflare alternate HTTP ports [8880, 2052, 2082, 2086, 2095].
4. Injects a leading b"\\r\\n" (RFC 7230 section 3.5) on the first chunk to break DPI start-of-stream anchors,
   then runs zero-buffer full-duplex asyncio relaying with TCP_NODELAY.
5. Uses 15s sticky endpoints for XHTTP GET/POST POP affinity and 30-min cooldown on failures.
"""
import argparse
import asyncio
import json
import os
import random
import socket
import sys
import time

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DEFAULT_POOL_FILE = os.path.join(REPO_ROOT, "config", "cf-pool.json")
DEFAULT_LISTEN_HOST = "127.0.0.1"
DEFAULT_LISTEN_PORT = 18880
CF_PORTS = [8880, 2052, 2082, 2086, 2095]
CONNECT_TIMEOUT = 1.2
IDLE_TIMEOUT = 600.0
COOLDOWN_SECONDS = 1800.0
MAX_FAILS_BEFORE_COOLDOWN = 2
RELOAD_INTERVAL = 60.0
STICKY_SECONDS = 15.0


class PoolManager:
    def __init__(self, pool_path: str):
        self.pool_path = pool_path
        self.ips: list[str] = []
        self._last_check = 0.0
        self._last_mtime = 0.0
        self._fail_counts: dict[tuple[str, int], int] = {}
        self._cooldown_until: dict[tuple[str, int], float] = {}
        self._rr_port_idx = 0
        self._sticky_ep: tuple[str, int] | None = None
        self._sticky_until = 0.0
        self.reload(force=True)

    def reload(self, force: bool = False):
        now = time.monotonic()
        if not force and (now - self._last_check) < RELOAD_INTERVAL:
            return
        self._last_check = now
        try:
            st = os.stat(self.pool_path)
            if not force and st.st_mtime == self._last_mtime:
                return
            with open(self.pool_path, "r", encoding="utf-8") as f:
                data = json.load(f)
            asia = [x for x in data.get("asia_ips", []) if isinstance(x, str)]
            all_ips = [x for x in data.get("all_ips", []) if isinstance(x, str)]
            merged = []
            seen = set()
            for ip in asia + all_ips:
                if ip and ip not in seen:
                    seen.add(ip)
                    merged.append(ip)
            self.ips = merged
            self._last_mtime = st.st_mtime
        except FileNotFoundError:
            pass
        except Exception:
            pass

    def pick_candidates(self, count: int = 4) -> list[tuple[str, int]]:
        self.reload()
        if not self.ips:
            return []

        now = time.monotonic()
        top_ips = self.ips[:8] if len(self.ips) > 8 else list(self.ips)
        rest_ips = self.ips[8:]

        healthy_top = []
        for ip in top_ips:
            ports = list(CF_PORTS)
            start_idx = self._rr_port_idx % len(ports)
            self._rr_port_idx += 1
            ordered_ports = ports[start_idx:] + ports[:start_idx]
            for port in ordered_ports:
                if self._cooldown_until.get((ip, port), 0.0) <= now:
                    healthy_top.append((ip, port))
                    break

        if not healthy_top:
            for ip in rest_ips:
                for port in CF_PORTS:
                    if self._cooldown_until.get((ip, port), 0.0) <= now:
                        healthy_top.append((ip, port))
                        break

        if not healthy_top:
            self._cooldown_until.clear()
            self._fail_counts.clear()
            healthy_top = [(ip, 8880) for ip in top_ips]

        if (
            self._sticky_ep is not None
            and now < self._sticky_until
            and self._cooldown_until.get(self._sticky_ep, 0.0) <= now
        ):
            others = [ep for ep in healthy_top if ep != self._sticky_ep]
            random.shuffle(others)
            return ([self._sticky_ep] + others)[:count]

        head = healthy_top[:6]
        tail = healthy_top[6:]
        random.shuffle(head)
        random.shuffle(tail)
        ordered = (head + tail)[:count]
        if ordered:
            self._sticky_ep = ordered[0]
            self._sticky_until = now + STICKY_SECONDS
        return ordered

    def mark_success(self, ip: str, port: int):
        self._fail_counts.pop((ip, port), None)
        self._cooldown_until.pop((ip, port), None)

    def mark_failure(self, ip: str, port: int):
        key = (ip, port)
        if self._sticky_ep == key:
            self._sticky_ep = None
            self._sticky_until = 0.0
        cnt = self._fail_counts.get(key, 0) + 1
        self._fail_counts[key] = cnt
        if cnt >= MAX_FAILS_BEFORE_COOLDOWN:
            self._cooldown_until[key] = time.monotonic() + COOLDOWN_SECONDS
            self._fail_counts[key] = 0


def set_nodelay(writer: asyncio.StreamWriter):
    sock = writer.get_extra_info("socket")
    if sock is not None:
        try:
            sock.setsockopt(socket.IPPROTO_TCP, socket.TCP_NODELAY, 1)
        except Exception:
            pass


async def pipe_stream(
    reader: asyncio.StreamReader,
    writer: asyncio.StreamWriter,
    idle_timeout: float,
    on_first_data=None,
):
    first = True
    try:
        while True:
            data = await asyncio.wait_for(reader.read(65536), timeout=idle_timeout)
            if not data:
                break
            if first and on_first_data is not None:
                first = False
                on_first_data(data)
            writer.write(data)
            await writer.drain()
        try:
            if writer.can_write_eof():
                writer.write_eof()
        except Exception:
            pass
    except Exception:
        pass


async def handle_client(
    local_reader: asyncio.StreamReader,
    local_writer: asyncio.StreamWriter,
    pool: PoolManager,
    verbose: bool = False,
):
    set_nodelay(local_writer)
    remote_reader = None
    remote_writer = None
    chosen = None

    try:
        try:
            first_chunk = await asyncio.wait_for(local_reader.read(65536), timeout=15.0)
        except Exception:
            return
        if not first_chunk:
            return

        payload = first_chunk if first_chunk.startswith(b"\r\n") else (b"\r\n" + first_chunk)

        candidates = pool.pick_candidates(count=4)
        if not candidates:
            if verbose:
                print(f"[bridge] empty IP pool ({pool.pool_path}); run src/update_cf_pool.py first", flush=True)
            return

        last_err = None
        for ip, port in candidates:
            try:
                remote_reader, remote_writer = await asyncio.wait_for(
                    asyncio.open_connection(ip, port),
                    timeout=CONNECT_TIMEOUT,
                )
                chosen = (ip, port)
                break
            except Exception as e:
                last_err = e
                pool.mark_failure(ip, port)
                remote_reader = None
                remote_writer = None

        if remote_writer is None or chosen is None:
            if verbose:
                print(f"[bridge] all candidates failed: {last_err}", flush=True)
            return

        set_nodelay(remote_writer)
        remote_writer.write(payload)
        await remote_writer.drain()

        ip, port = chosen
        got_down = {"ok": False}
        start_ts = time.monotonic()

        def on_down(first_bytes: bytes):
            if not got_down["ok"]:
                got_down["ok"] = True
                head = first_bytes[:32]
                if head.startswith((b"HTTP/1.1 5", b"HTTP/1.1 400", b"HTTP/1.1 403", b"HTTP/1.1 301")):
                    pool.mark_failure(ip, port)
                else:
                    pool.mark_success(ip, port)

        up_task = asyncio.create_task(pipe_stream(local_reader, remote_writer, IDLE_TIMEOUT))
        down_task = asyncio.create_task(
            pipe_stream(remote_reader, local_writer, IDLE_TIMEOUT, on_first_data=on_down)
        )
        await asyncio.gather(up_task, down_task)

        if not got_down["ok"] and (time.monotonic() - start_ts) < 5.0:
            pool.mark_failure(ip, port)
    finally:
        for w in (remote_writer, local_writer):
            if w is not None:
                try:
                    w.close()
                except Exception:
                    pass


async def run_server(host: str, port: int, pool_path: str, verbose: bool = False):
    pool = PoolManager(pool_path)
    if not pool.ips:
        print(
            f"[warn] pool is empty at {pool_path}. Run `python src/update_cf_pool.py` to populate edge IPs.",
            flush=True,
        )
    server = await asyncio.start_server(
        lambda r, w: handle_client(r, w, pool, verbose=verbose),
        host,
        port,
        backlog=256,
    )
    print(
        f"crlf-bridge listening on {host}:{port} (pool={len(pool.ips)} IPs, ports={CF_PORTS})",
        flush=True,
    )
    async with server:
        await server.serve_forever()


async def run_selftest(host: str, port: int, pool_path: str):
    pool = PoolManager(pool_path)
    if not pool.ips:
        print(f"SELFTEST-SKIP: IP pool is empty at {pool_path}. Run `python src/update_cf_pool.py` first.")
        return 2

    ephemeral_server = None
    target_port = port

    probe_sock = socket.socket()
    probe_sock.settimeout(0.4)
    already_up = probe_sock.connect_ex((host, port)) == 0
    probe_sock.close()

    if not already_up:
        ephemeral_server = await asyncio.start_server(
            lambda r, w: handle_client(r, w, pool, verbose=True),
            host,
            0,
        )
        target_port = ephemeral_server.sockets[0].getsockname()[1]

    try:
        t0 = time.perf_counter()
        rd, wr = await asyncio.wait_for(asyncio.open_connection(host, target_port), timeout=3.0)
        wr.write(
            b"GET /cdn-cgi/trace HTTP/1.1\r\n"
            b"Host: www.cloudflare.com\r\n"
            b"User-Agent: Mozilla/5.0\r\n"
            b"Connection: close\r\n\r\n"
        )
        await wr.drain()
        resp = b""
        while len(resp) < 4096:
            chunk = await asyncio.wait_for(rd.read(2048), timeout=5.0)
            if not chunk:
                break
            resp += chunk
        dt_ms = round((time.perf_counter() - t0) * 1000, 1)
        wr.close()
        txt = resp.decode("latin1", "replace")
        if "200 OK" in txt and "colo=" in txt:
            colo = [line for line in txt.splitlines() if line.startswith("colo=")]
            ray = [line for line in txt.splitlines() if line.lower().startswith("cf-ray:")]
            print(
                f"SELFTEST-OK ({dt_ms}ms, port={target_port}, reused_daemon={already_up}) "
                f"{colo[0] if colo else ''} {ray[0] if ray else ''}",
                flush=True,
            )
            return 0
        print(f"SELFTEST-FAIL ({dt_ms}ms): {txt[:300]}", flush=True)
        return 1
    finally:
        if ephemeral_server is not None:
            ephemeral_server.close()
            await ephemeral_server.wait_closed()


def main():
    parser = argparse.ArgumentParser(description="Local RFC 7230 CRLF-prefix transparent bridge")
    parser.add_argument("--host", default=DEFAULT_LISTEN_HOST, help="Listen host (default: 127.0.0.1)")
    parser.add_argument("--port", type=int, default=DEFAULT_LISTEN_PORT, help="Listen port (default: 18880)")
    parser.add_argument("--pool", default=DEFAULT_POOL_FILE, help="Path to cf-pool.json")
    parser.add_argument("--test", action="store_true", help="Run CRLF injection self-test against /cdn-cgi/trace")
    parser.add_argument("--verbose", action="store_true", help="Verbose error output")
    args = parser.parse_args()

    if args.test:
        rc = asyncio.run(run_selftest(args.host, args.port, args.pool))
        sys.exit(rc)

    try:
        asyncio.run(run_server(args.host, args.port, args.pool, verbose=args.verbose))
    except KeyboardInterrupt:
        pass


if __name__ == "__main__":
    main()
