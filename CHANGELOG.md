# Changelog

All notable changes to `winws-dpi-shield` are documented in this file.

## [v1.2.0] - 2026-12-21

### Added
- **Zero-dependency airport node extractor (`src/extract_nodes.py`)**: scans common Windows Clash/mihomo profile directories (`--scan`), parses block & inline-flow Clash YAML as well as share-link lists / base64 bundles (`vless://`, `trojan://`, `vmess://`, `ss://`, `anytls://`, `hysteria2://`, `tuic://`), skips UDP-only protocols, resolves domains to IPv4 via anti-poisoning DoH (with system DNS fallback), and supports standalone `--resolve <domain>`.
- **`shield.ps1 import` command**: one-command workflow (supports `-ProfilePath` and `-Auto`) that updates `primary_target` and writes all resolved airport TCP node IPs to `config/airport-ips.txt`.
- **Multi-node `extra_ipset` support in `src/watchdog.py` and `config/watchdog.example.json`**: protects all imported airport TCP node IPs & ports simultaneously via a dedicated `winws` `--new` profile.
- **Nanny-level airport setup guide in `README.md`**: added step-by-step automated import + manual Clash/v2rayN lookup instructions and UDP-only protocol FAQ (homepage contains zero promo video links).

### Changed
- Added `config/airport-ips.txt` and `config/*.local.txt` to `.gitignore` to keep local user node IPs out of Git.

## [v1.1.0] - 2026-12-21

### Added
- **Unified PowerShell CLI (`scripts/shield.ps1`)**: single entry point for `init`, `test`, `status`, `install` (with `-WithBridge` / `-WithDoH`), and `uninstall` (stops tasks/processes/WinDivert and restores NTFS ACLs).
- **`--probe-once` flag in `src/watchdog.py`**: runs a quick single-round connectivity probe against configured primary, secondary, and ByeDPI targets and exits with status `0`/`1`.
- **Automatic log rotation & stderr file capture in `src/watchdog.py`**: rotates `watchdog.log` at 5 MB (`watchdog.log.1`) and redirects `winws` stderr to `winws-stderr.log` to prevent pipe buffer stalls.
- **2K promo cover artwork** generated with Nano Banana 3 (`docs/assets/promo-thumbnail.png`, 1920×1080 in repo; full 2720×1530 PNG attached to Release `v1.1.0`).

### Changed
- **Simplified, Clash-first `README.md`**: plain-language pain-point comparison, 3-step `shield.ps1` onboarding, and collapsible `<details>` sections for deep technical reference.
- **Config placeholder guard in `scripts/install-watchdog-task.ps1`**: prevents accidental installation while `primary_target.host` is empty or still set to `203.0.113.10` (override with `-AllowPlaceholder`); ensures `logs/` exists before task registration.
- **GitHub repo maintenance**: updated description and added `clash` / `mihomo` topics; ignored `logs/` and fixed `.gitignore` audio script comment (`prepare_v3_audio.py`).

### Fixed
- **Live config hot-reload in `src/watchdog.py`**: editing target/strategy/engine settings now restarts `winws` and `ciadpi` when resolved command arguments change, and terminates child processes cleanly on exit.
- **Socket and subprocess cleanup in `src/dpi_phase_monitor.py`**: guaranteed socket closure in `finally` blocks and explicit `p.wait(timeout=3)` after `p.kill()`.

## [v1.0.0] - 2026-12-15

### Added
- Initial MIT open-source release of `winws-dpi-shield`.
- `src/watchdog.py` (Watchdog v3 anti-poisoning state machine with `SYN_TIMEOUT` freeze, cert pinning, and dual-engine `winws` + `ciadpi` supervision).
- `src/crlf_bridge.py` (RFC 7230 §3.5 leading-CRLF transparent bridge with sticky POP affinity and circuit breaker).
- `src/update_cf_pool.py` & `src/dpi_phase_monitor.py`.
- Hardening scripts (`install-watchdog-task.ps1`, `install-bridge-task.ps1`, `configure-doh.ps1`) with NTFS ACL locking and binary-only Defender exclusions.
- Architecture whitepaper (`docs/ARCHITECTURE.md`), Cloudflare setup guide (`docs/CLOUDFLARE_SETUP.md`), SVG/PNG telemetry visuals, and 30s 1080p Remotion promo video (`promo-video/` + Release `v1.0.0` MP4 asset).
