# -*- coding: utf-8 -*-
"""
extract_nodes.py -- Zero-dependency Clash / airport-node extractor for winws-dpi-shield.

Supports:
- Scanning common Windows Clash/mihomo profile directories (--scan)
- Parsing Clash/mihomo YAML (both block style and inline flow style)
- Parsing share-link lists / base64 bundles (vless://, trojan://, vmess://, ss://, anytls://, hysteria2://, tuic://)
- Resolving node domains to IPv4 via domestic DoH (anti-poisoning) with system DNS fallback
- Updating config/watchdog.json (primary_target + extra_ipset) and writing config/airport-ips.txt
"""
import argparse
import base64
import concurrent.futures
import ipaddress
import json
import os
import re
import shutil
import socket
import sys
import urllib.parse
import urllib.request

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DEFAULT_CONFIG_PATH = os.path.join(REPO_ROOT, "config", "watchdog.json")
FALLBACK_CONFIG_PATH = os.path.join(REPO_ROOT, "config", "watchdog.example.json")
DEFAULT_IPSET_PATH = os.path.join(REPO_ROOT, "config", "airport-ips.txt")
DEFAULT_DOH_ENDPOINT = "https://120.53.53.53/dns-query"

UDP_ONLY_TYPES = {"hysteria2", "hy2", "hysteria", "tuic", "wireguard"}
IGNORED_TYPES = {"direct", "reject", "reject-drop", "compatible", "pass", "dns"}
LOOPBACK_HOSTS = {"127.0.0.1", "localhost", "::1", "0.0.0.0"}
SHARE_SCHEMES = ("vless://", "trojan://", "vmess://", "ss://", "anytls://", "hysteria2://", "hy2://", "tuic://")


def strip_quotes(val: str) -> str:
    val = val.strip()
    if len(val) >= 2 and val[0] == val[-1] and val[0] in ("'", '"'):
        return val[1:-1]
    return val


def strip_inline_comment(line: str) -> str:
    in_s = False
    in_d = False
    for i, ch in enumerate(line):
        if ch == "'" and not in_d:
            in_s = not in_s
        elif ch == '"' and not in_s:
            in_d = not in_d
        elif ch == "#" and not in_s and not in_d:
            if i == 0 or line[i - 1].isspace():
                return line[:i].rstrip()
    return line.rstrip()


def split_top_level(text: str, sep: str = ",") -> list[str]:
    parts = []
    buf = []
    in_s = False
    in_d = False
    depth = 0
    escaped = False
    for ch in text:
        if escaped:
            buf.append(ch)
            escaped = False
            continue
        if ch == "\\" and in_d:
            buf.append(ch)
            escaped = True
            continue
        if ch == "'" and not in_d:
            in_s = not in_s
        elif ch == '"' and not in_s:
            in_d = not in_d
        elif not in_s and not in_d:
            if ch in "{[":
                depth += 1
            elif ch in "}]":
                depth = max(0, depth - 1)
            elif ch == sep and depth == 0:
                parts.append("".join(buf).strip())
                buf = []
                continue
        buf.append(ch)
    if buf:
        parts.append("".join(buf).strip())
    return [p for p in parts if p]


def parse_kv_line(text: str) -> tuple[str, str] | None:
    in_s = False
    in_d = False
    for i, ch in enumerate(text):
        if ch == "'" and not in_d:
            in_s = not in_s
        elif ch == '"' and not in_s:
            in_d = not in_d
        elif ch == ":" and not in_s and not in_d:
            if i + 1 == len(text) or text[i + 1].isspace():
                key = text[:i].strip()
                val = text[i + 1 :].strip()
                return key, val
    return None


def parse_flow_mapping(text: str) -> dict:
    inner = text.strip()
    if inner.startswith("{") and inner.endswith("}"):
        inner = inner[1:-1].strip()
    data: dict = {}
    for pair in split_top_level(inner, ","):
        kv = parse_kv_line(pair)
        if not kv:
            continue
        k, v = kv
        k_low = strip_quotes(k).lower()
        v_str = v.strip()
        if v_str.startswith("{") and v_str.endswith("}"):
            data[k_low] = parse_flow_mapping(v_str)
        else:
            data[k_low] = strip_quotes(v_str)
    return data


def normalize_node(raw: dict) -> dict | None:
    ntype = str(raw.get("type", "")).strip().lower()
    if not ntype or ntype in IGNORED_TYPES:
        return None

    server = str(raw.get("server", "")).strip().strip("[]")
    if not server or server.lower() in LOOPBACK_HOSTS:
        return None
    if ntype in {"socks5", "http"} and server.lower() in LOOPBACK_HOSTS:
        return None

    try:
        port = int(str(raw.get("port", "")).strip())
        if not (1 <= port <= 65535):
            return None
    except ValueError:
        return None

    name = str(raw.get("name", f"{ntype}-{server}:{port}")).strip()
    sni = (
        str(raw.get("sni", "")).strip()
        or str(raw.get("servername", "")).strip()
        or str(raw.get("peer", "")).strip()
        or str(raw.get("ws_host", "")).strip()
        or str(raw.get("host_header", "")).strip()
    )
    if not sni:
        for opt_key in ("ws-opts", "http-opts", "h2-opts", "xhttp-opts"):
            opt = raw.get(opt_key)
            if isinstance(opt, dict):
                if opt.get("host"):
                    sni = str(opt["host"]).strip()
                    break
                headers = opt.get("headers")
                if isinstance(headers, dict):
                    for hk, hv in headers.items():
                        if str(hk).lower() == "host" and hv:
                            sni = str(hv).strip()
                            break
            if sni:
                break

    tls_val = str(raw.get("tls", "")).strip().lower()
    has_reality = bool(raw.get("reality-opts")) or str(raw.get("security", "")).strip().lower() == "reality"
    has_tls = (
        ntype in {"anytls", "trojan"}
        or tls_val in {"true", "1", "yes", "tls", "reality"}
        or has_reality
    )
    udp_only = ntype in UDP_ONLY_TYPES

    return {
        "name": name,
        "type": ntype,
        "server": server,
        "port": port,
        "sni": sni,
        "has_tls": has_tls,
        "udp_only": udp_only,
    }


def parse_clash_yaml(text: str) -> list[dict]:
    nodes: list[dict] = []
    lines = text.splitlines()
    in_proxies = False
    proxies_indent = 0
    current: dict | None = None
    item_indent: int | None = None
    nested_section = ""

    def flush():
        nonlocal current
        if current:
            norm = normalize_node(current)
            if norm:
                nodes.append(norm)
        current = None

    for raw_line in lines:
        cleaned = strip_inline_comment(raw_line)
        if not cleaned.strip():
            continue
        indent = len(cleaned) - len(cleaned.lstrip(" "))
        stripped = cleaned.strip()

        if not in_proxies:
            if stripped == "proxies:" or stripped.startswith("proxies:"):
                in_proxies = True
                proxies_indent = indent
                if stripped != "proxies:":
                    rest = stripped[len("proxies:") :].strip()
                    if rest == "[]":
                        in_proxies = False
            continue

        # Left proxies block
        if indent <= proxies_indent and not stripped.startswith("-"):
            flush()
            in_proxies = False
            continue

        # New list item under proxies
        if stripped.startswith("-") and (item_indent is None or indent <= item_indent):
            flush()
            item_indent = indent
            nested_section = ""
            rest = stripped[1:].strip()
            if rest.startswith("{") and rest.endswith("}"):
                norm = normalize_node(parse_flow_mapping(rest))
                if norm:
                    nodes.append(norm)
                current = None
            else:
                current = {}
                kv = parse_kv_line(rest)
                if kv:
                    k, v = kv
                    current[strip_quotes(k).lower()] = strip_quotes(v)
            continue

        if current is None:
            continue

        kv = parse_kv_line(stripped)
        if not kv:
            continue
        k, v = kv
        k_low = strip_quotes(k).lower()
        v_raw = v.strip()

        if item_indent is not None and indent <= item_indent + 4:
            if v_raw == "":
                nested_section = k_low
                if k_low == "reality-opts":
                    current["reality-opts"] = True
            elif v_raw.startswith("{") and v_raw.endswith("}"):
                nested_section = ""
                current[k_low] = parse_flow_mapping(v_raw)
            else:
                nested_section = ""
                current[k_low] = strip_quotes(v_raw)
        else:
            if nested_section in {"ws-opts", "http-opts", "h2-opts", "xhttp-opts"} and k_low == "host":
                current["ws_host"] = strip_quotes(v_raw)
            elif nested_section == "reality-opts":
                current["reality-opts"] = True
            elif k_low == "host" and nested_section != "":
                current["host_header"] = strip_quotes(v_raw)

    flush()
    return nodes


def safe_b64decode(s: str) -> str:
    s = s.strip().replace("-", "+").replace("_", "/")
    pad = (-len(s)) % 4
    if pad:
        s += "=" * pad
    return base64.b64decode(s).decode("utf-8", errors="ignore")


def parse_share_link(line: str) -> dict | None:
    line = line.strip()
    if not line:
        return None
    low = line.lower()

    if low.startswith("vmess://"):
        try:
            obj = json.loads(safe_b64decode(line[8:]))
            return normalize_node(
                {
                    "name": obj.get("ps", "vmess"),
                    "type": "vmess",
                    "server": obj.get("add", ""),
                    "port": obj.get("port", 0),
                    "sni": obj.get("sni") or obj.get("host", ""),
                    "tls": obj.get("tls", ""),
                }
            )
        except Exception:
            return None

    if low.startswith("ss://"):
        try:
            body = line[5:]
            frag = ""
            if "#" in body:
                body, frag = body.split("#", 1)
                frag = urllib.parse.unquote(frag)
            if "@" in body:
                _, hostport = body.rsplit("@", 1)
            else:
                decoded = safe_b64decode(body)
                if "@" not in decoded:
                    return None
                _, hostport = decoded.rsplit("@", 1)
            hostport = hostport.split("?", 1)[0].split("/", 1)[0]
            host, port_s = hostport.rsplit(":", 1)
            return normalize_node(
                {
                    "name": frag or f"ss-{host}",
                    "type": "ss",
                    "server": host,
                    "port": int(port_s),
                    "tls": "false",
                }
            )
        except Exception:
            return None

    if low.startswith(SHARE_SCHEMES):
        try:
            u = urllib.parse.urlsplit(line)
            scheme = u.scheme.lower()
            host = u.hostname or ""
            port = u.port or 443
            q = urllib.parse.parse_qs(u.query)
            sni = (
                (q.get("sni") or [""])[0]
                or (q.get("peer") or [""])[0]
                or (q.get("host") or [""])[0]
            )
            security = (q.get("security") or [""])[0]
            name = urllib.parse.unquote(u.fragment) if u.fragment else f"{scheme}-{host}"
            return normalize_node(
                {
                    "name": name,
                    "type": scheme,
                    "server": host,
                    "port": port,
                    "sni": sni,
                    "security": security,
                    "tls": "true" if (security in {"tls", "reality"} or scheme in {"trojan", "anytls"}) else "",
                }
            )
        except Exception:
            return None
    return None


def parse_input_text(text: str) -> list[dict]:
    if re.search(r"^\s*proxies\s*:", text, re.MULTILINE):
        return parse_clash_yaml(text)

    lines = [ln.strip() for ln in text.splitlines() if ln.strip()]
    nodes = [n for ln in lines if (n := parse_share_link(ln)) is not None]
    if nodes:
        return nodes

    # Attempt base64-encoded subscription bundle
    compact = "".join(lines)
    if len(compact) >= 16 and re.fullmatch(r"[A-Za-z0-9+/=_-]+", compact):
        try:
            decoded = safe_b64decode(compact)
            return [n for ln in decoded.splitlines() if (n := parse_share_link(ln)) is not None]
        except Exception:
            pass
    return []


def find_clash_profiles() -> list[tuple[float, str]]:
    appdata = os.environ.get("APPDATA", "")
    userprofile = os.environ.get("USERPROFILE", "")
    candidates = [
        os.path.join(appdata, "io.github.clash-verge-rev.clash-verge-rev", "profiles"),
        os.path.join(appdata, "clash-verge", "profiles"),
        os.path.join(appdata, "mihomo-party", "profiles"),
        os.path.join(appdata, "clash-party", "profiles"),
        os.path.join(appdata, "com.follow.clash", "profiles"),
        os.path.join(appdata, "clash-nyanpasu", "profiles"),
        os.path.join(userprofile, ".config", "clash", "profiles"),
    ]
    found: list[tuple[float, str]] = []
    seen = set()
    for folder in candidates:
        if not folder or not os.path.isdir(folder):
            continue
        for entry in os.scandir(folder):
            if not entry.is_file() or not entry.name.lower().endswith((".yaml", ".yml")):
                continue
            full = os.path.normpath(entry.path)
            if full in seen:
                continue
            try:
                st = entry.stat()
                if st.st_size < 120:
                    continue
                with open(full, "r", encoding="utf-8-sig", errors="ignore") as f:
                    head = f.read(65536)
                if not re.search(r"^\s*proxies\s*:", head, re.MULTILINE):
                    continue
                seen.add(full)
                found.append((st.st_mtime, full))
            except Exception:
                continue
    found.sort(key=lambda x: x[0], reverse=True)
    return found


def is_ipv4(host: str) -> bool:
    try:
        return ipaddress.ip_address(host).version == 4
    except ValueError:
        return False


def resolve_domain_ipv4(domain: str, doh_endpoint: str = DEFAULT_DOH_ENDPOINT, use_doh: bool = True) -> list[str]:
    if is_ipv4(domain):
        return [domain]
    ips: list[str] = []
    if use_doh and doh_endpoint:
        url = f"{doh_endpoint}?name={urllib.parse.quote(domain)}&type=A"
        req = urllib.request.Request(
            url,
            headers={"Accept": "application/dns-json", "User-Agent": "winws-dpi-shield/1.2"},
        )
        try:
            with urllib.request.urlopen(req, timeout=4.0) as resp:
                data = json.loads(resp.read().decode("utf-8", "replace"))
            for ans in data.get("Answer", []):
                val = str(ans.get("data", "")).strip()
                if is_ipv4(val) and val not in ips:
                    ips.append(val)
        except Exception:
            pass
    if not ips:
        try:
            for info in socket.getaddrinfo(domain, None, socket.AF_INET):
                addr = info[4][0]
                if is_ipv4(addr) and addr not in ips:
                    ips.append(addr)
        except Exception:
            pass
    return ips


def enrich_and_dedupe(nodes: list[dict], doh_endpoint: str, use_doh: bool) -> tuple[list[dict], list[dict]]:
    domains = sorted({n["server"] for n in nodes if not n["udp_only"] and not is_ipv4(n["server"])})
    resolved_map: dict[str, list[str]] = {}
    if domains:
        with concurrent.futures.ThreadPoolExecutor(max_workers=8) as ex:
            future_map = {
                ex.submit(resolve_domain_ipv4, d, doh_endpoint, use_doh): d for d in domains
            }
            for fut in concurrent.futures.as_completed(future_map):
                dom = future_map[fut]
                try:
                    resolved_map[dom] = fut.result()
                except Exception:
                    resolved_map[dom] = []

    tcp_nodes: list[dict] = []
    udp_nodes: list[dict] = []
    seen_ep: set[tuple[str, int]] = set()

    for n in nodes:
        if n["udp_only"]:
            udp_nodes.append(n)
            continue
        ips = [n["server"]] if is_ipv4(n["server"]) else resolved_map.get(n["server"], [])
        if not ips:
            item = dict(n)
            item["resolved_ip"] = ""
            item["all_ips"] = []
            tcp_nodes.append(item)
            continue
        primary_ip = ips[0]
        ep = (primary_ip, n["port"])
        if ep in seen_ep:
            continue
        seen_ep.add(ep)
        item = dict(n)
        item["resolved_ip"] = primary_ip
        item["all_ips"] = ips
        tcp_nodes.append(item)

    # Prefer TLS-capable TCP nodes with resolved IPv4 as top candidates
    tcp_nodes.sort(key=lambda x: (0 if x["resolved_ip"] else 1, 0 if x["has_tls"] else 1))
    return tcp_nodes, udp_nodes


def relative_to_dir(base_dir: str, target_path: str) -> str:
    rel = os.path.relpath(os.path.abspath(target_path), os.path.abspath(base_dir)).replace("\\", "/")
    if not rel.startswith(".") and not os.path.isabs(rel):
        rel = "./" + rel
    return rel


def apply_to_config(
    config_path: str,
    ipset_out: str,
    primary: dict,
    tcp_nodes: list[dict],
):
    if not os.path.exists(config_path):
        os.makedirs(os.path.dirname(os.path.abspath(config_path)), exist_ok=True)
        shutil.copyfile(FALLBACK_CONFIG_PATH, config_path)

    with open(config_path, "r", encoding="utf-8-sig") as f:
        cfg = json.load(f)

    # Write all unique resolved TCP node IPv4s into airport-ips.txt
    unique_ips = []
    unique_ports = []
    seen_ips = set()
    seen_ports = set()
    for n in tcp_nodes:
        for ip in n.get("all_ips") or ([n["resolved_ip"]] if n.get("resolved_ip") else []):
            if is_ipv4(ip) and ip not in seen_ips:
                seen_ips.add(ip)
                unique_ips.append(ip)
        if n.get("resolved_ip") and n["port"] not in seen_ports:
            seen_ports.add(n["port"])
            unique_ports.append(int(n["port"]))

    os.makedirs(os.path.dirname(os.path.abspath(ipset_out)), exist_ok=True)
    with open(ipset_out, "w", encoding="utf-8", newline="\n") as f:
        f.write("# Auto-generated by src/extract_nodes.py (TCP airport node IPv4 list)\n")
        for ip in unique_ips:
            f.write(ip + "\n")

    sni = primary.get("sni") or ("" if is_ipv4(primary["server"]) else primary["server"]) or "learn.microsoft.com"
    clean_name = re.sub(r"[\r\n\t]+", " ", str(primary.get("name", "AIRPORT"))).strip()[:28] or "AIRPORT"

    cfg.setdefault("primary_target", {})
    cfg["primary_target"]["name"] = clean_name
    cfg["primary_target"]["host"] = primary["resolved_ip"]
    cfg["primary_target"]["port"] = int(primary["port"])
    cfg["primary_target"]["sni"] = sni
    cfg["primary_target"]["expected_cert_sha256"] = ""

    cfg_dir = os.path.dirname(os.path.abspath(config_path))
    sorted_ports = sorted(unique_ports)[:32]
    enable_extra = len([n for n in tcp_nodes if n.get("resolved_ip")]) >= 2 and bool(unique_ips) and bool(sorted_ports)
    cfg["extra_ipset"] = {
        "enabled": enable_extra,
        "ports": sorted_ports,
        "ips_file": relative_to_dir(cfg_dir, ipset_out),
        "strategy": "",
    }

    tmp = config_path + ".tmp"
    with open(tmp, "w", encoding="utf-8", newline="\n") as f:
        json.dump(cfg, f, ensure_ascii=False, indent=2)
    os.replace(tmp, config_path)
    return unique_ips, sorted_ports, enable_extra


def main():
    parser = argparse.ArgumentParser(description="Extract Clash / airport node info for winws-dpi-shield")
    parser.add_argument("--scan", action="store_true", help="Scan common Windows Clash/mihomo profile directories")
    parser.add_argument("--file", default="", help="Path to Clash YAML or share-links text file")
    parser.add_argument("--resolve", default="", help="Resolve a single domain to IPv4 via DoH (with DNS fallback)")
    parser.add_argument("--apply", action="store_true", help="Write primary_target + extra_ipset to watchdog config")
    parser.add_argument("--auto", action="store_true", help="Auto-pick newest profile and highest-ranked TLS node")
    parser.add_argument("--pick", type=int, default=0, help="1-based TCP node index to use as primary_target")
    parser.add_argument("--config", default=DEFAULT_CONFIG_PATH, help="Target watchdog.json path")
    parser.add_argument("--ipset-out", default=DEFAULT_IPSET_PATH, help="Output IPv4 list file for extra_ipset")
    parser.add_argument("--doh-endpoint", default=DEFAULT_DOH_ENDPOINT, help="JSON DoH endpoint")
    parser.add_argument("--no-doh", action="store_true", help="Disable DoH and use system DNS only")
    parser.add_argument("--json", action="store_true", help="Print parsed result as JSON")
    args = parser.parse_args()

    use_doh = not args.no_doh

    if args.resolve:
        ips = resolve_domain_ipv4(args.resolve.strip(), args.doh_endpoint, use_doh=use_doh)
        if args.json:
            print(json.dumps({"domain": args.resolve.strip(), "ipv4": ips}, ensure_ascii=False, indent=2))
        elif ips:
            print(f"{args.resolve.strip()} -> {', '.join(ips)}")
        else:
            print(f"ERROR: failed to resolve {args.resolve.strip()} to IPv4")
            sys.exit(1)
        return

    input_file = args.file.strip()
    if not input_file:
        profiles = find_clash_profiles()
        if not profiles:
            print("No Clash/mihomo profile files found automatically.")
            print("Pass a file explicitly: python src\\extract_nodes.py --file <path-to-profile.yaml> --apply")
            sys.exit(1)
        if args.auto or len(profiles) == 1 or not sys.stdin.isatty():
            input_file = profiles[0][1]
        else:
            print("Detected Clash/mihomo profiles (newest first):")
            for i, (_, p) in enumerate(profiles, 1):
                print(f"  [{i}] {p}")
            ans = input("Select profile number [1]: ").strip()
            idx = int(ans) - 1 if ans.isdigit() and 1 <= int(ans) <= len(profiles) else 0
            input_file = profiles[idx][1]

    if not os.path.exists(input_file):
        print(f"ERROR: file not found: {input_file}")
        sys.exit(1)

    with open(input_file, "r", encoding="utf-8-sig", errors="replace") as f:
        text = f.read()

    raw_nodes = parse_input_text(text)
    if not raw_nodes:
        print(f"ERROR: no proxy nodes found in {input_file}")
        sys.exit(1)

    tcp_nodes, udp_nodes = enrich_and_dedupe(raw_nodes, args.doh_endpoint, use_doh=use_doh)
    resolved_tcp = [n for n in tcp_nodes if n.get("resolved_ip")]

    if args.json:
        print(
            json.dumps(
                {
                    "source": input_file,
                    "tcp_nodes": tcp_nodes,
                    "udp_skipped": udp_nodes,
                },
                ensure_ascii=False,
                indent=2,
            )
        )
        return

    print(f"Source: {input_file}")
    print(f"Found {len(tcp_nodes)} unique TCP node(s) ({len(resolved_tcp)} resolved), {len(udp_nodes)} UDP-only skipped.\n")

    for i, n in enumerate(tcp_nodes, 1):
        tls_tag = "TLS" if n["has_tls"] else "non-TLS"
        ip_txt = n["resolved_ip"] or "UNRESOLVED"
        sni_txt = n["sni"] or "-"
        print(f"  [{i:>2}] {n['name']} | {n['type']} ({tls_tag}) | {ip_txt}:{n['port']} | sni={sni_txt}")

    for n in udp_nodes[:10]:
        print(f"  [--] {n['name']} | {n['type']} [UDP-only, skipped for TCP winws]")
    if len(udp_nodes) > 10:
        print(f"  ... and {len(udp_nodes) - 10} more UDP-only node(s) skipped")

    if not args.apply:
        print("\nTip: re-run with --apply to write primary_target and config\\airport-ips.txt.")
        return

    if not resolved_tcp:
        print("\nERROR: none of the TCP nodes resolved to an IPv4 address; cannot apply.")
        sys.exit(1)

    if args.pick > 0:
        if 1 <= args.pick <= len(tcp_nodes) and tcp_nodes[args.pick - 1].get("resolved_ip"):
            chosen = tcp_nodes[args.pick - 1]
        else:
            print(f"ERROR: invalid --pick {args.pick} (node missing or unresolved)")
            sys.exit(1)
    elif args.auto or not sys.stdin.isatty():
        chosen = resolved_tcp[0]
    else:
        ans = input("\nSelect primary probe node number [1]: ").strip()
        pick_idx = int(ans) - 1 if ans.isdigit() and 1 <= int(ans) <= len(tcp_nodes) else 0
        chosen = tcp_nodes[pick_idx] if tcp_nodes[pick_idx].get("resolved_ip") else resolved_tcp[0]

    if not chosen["has_tls"]:
        print("\nWARN: selected primary node is non-TLS; watchdog TLS probe may report TLS_FAIL. Pick a TLS node (Trojan/VLESS-TLS/AnyTLS) if available.")

    unique_ips, sorted_ports, extra_on = apply_to_config(args.config, args.ipset_out, chosen, tcp_nodes)
    print(f"\nUpdated config : {args.config}")
    print(f"  primary_target: {chosen['name']} -> {chosen['resolved_ip']}:{chosen['port']} (sni={chosen['sni'] or 'default'})")
    print(f"  extra_ipset   : {'enabled' if extra_on else 'disabled'} ({len(unique_ips)} IPs, ports={sorted_ports})")
    print(f"  ipset file    : {args.ipset_out}")
    print("\nNext steps:")
    print("  1. powershell -ExecutionPolicy Bypass -File .\\scripts\\shield.ps1 test")
    print("  2. (Admin) powershell -ExecutionPolicy Bypass -File .\\scripts\\shield.ps1 install")


if __name__ == "__main__":
    main()
