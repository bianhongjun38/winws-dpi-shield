<div align="center">

<img src="docs/assets/hero-banner.svg" alt="winws-dpi-shield Hero Banner" width="100%" />

<p>
  <a href="LICENSE"><img src="https://img.shields.io/badge/License-MIT-34d399.svg?style=flat-square" alt="MIT License" /></a>
  <img src="https://img.shields.io/badge/Platform-Windows%2010%2F11-0ea5e9.svg?style=flat-square" alt="Windows" />
  <img src="https://img.shields.io/badge/Python-3.10%2B-3b82f6.svg?style=flat-square" alt="Python" />
  <img src="https://img.shields.io/badge/Clash%20%2F%20mihomo-Ready-10b981.svg?style=flat-square" alt="Clash mihomo Ready" />
  <a href="CHANGELOG.md"><img src="https://img.shields.io/badge/Release-v1.1.0-a78bfa.svg?style=flat-square" alt="Release v1.1.0" /></a>
</p>

**突破校园网代理封锁 · 让 Clash / mihomo 一键全绿、满速稳连**  
*Windows 后台双引擎透明突破 × 智能防拉黑自愈守护 × 一条命令完成初始化、自检与开机自启*

[30 秒宣传片](#-30-秒高燃宣传片) · [效果对比](#-效果对比) · [3 步上手](#-3-步极速上手) · [常用命令](#-日常管理命令) · [架构与文档](#-深度技术文档)

</div>

---

## 🎬 30 秒高燃宣传片

> 1080p Full HD · 128 BPM 纯音乐卡点：**校园网封锁 Clash 全红超时 → 一键转绿满速 `43.4 Mbps` → 破 27KB 断流墙 → 3 步极速部署**

<div align="center">
  <a href="https://github.com/bianhongjun38/winws-dpi-shield/releases/download/v1.0.0/winws-dpi-shield-promo-1080p.mp4">
    <img src="docs/assets/promo-thumbnail.png" alt="点击下载观看 winws-dpi-shield 30秒高燃宣传片" width="88%" />
  </a>
  <br />
  <sub>▶ 点击封面下载观看：<b><a href="https://github.com/bianhongjun38/winws-dpi-shield/releases/download/v1.0.0/winws-dpi-shield-promo-1080p.mp4">winws-dpi-shield-promo-1080p.mp4 (1080p · 30fps)</a></b> · <a href="https://github.com/bianhongjun38/winws-dpi-shield/releases/tag/v1.0.0">Release v1.0.0</a> · <a href="https://github.com/bianhongjun38/winws-dpi-shield/releases/tag/v1.1.0">更新日志 v1.1.0</a></sub>
</div>

---

## 🎯 解决什么痛点？

| 校园网常见痛点 | 开启 `winws-dpi-shield` 后 |
|---|---|
| **Clash / mihomo 节点全红 `Timeout`** | 底层自动拆包与伪装，**不改日常使用习惯，节点恢复全绿可用** |
| **连上后反复被拉黑、掉线死循环** | 后台看门狗识别黑名单冷却期并冻结误切换，**30,000+ 行日志实测 `0` 次误轮换** |
| **下载刚过 `27 KB` 就被卡死断流** | 联合突破限速截断墙，**单流与端到端实测 `43.4 Mbps` 流畅满速** |

- **双引擎无感接管**：内核态 `winws`（仅作用于指定端口与 IP，不干扰日常网页浏览）+ 用户态 `byedpi` 备援链路，组成稳定多级 Fallback。
- **防毒化后台自愈**：遇到临时抖动自动容忍，遇到冷却期自动保持最优主策略等待解封；改完配置支持热重载生效。
- **安全且极简运维**：自带统一管理脚本 [`scripts/shield.ps1`](scripts/shield.ps1)，自动完成二进制级杀软窄排除与权限锁定，卸载时一键还原。

---

## 📊 效果对比

> 连续多日生产遥测（对比传统盲轮换 Pre-v3 与防毒化状态机 Watchdog v3，共 **30,586 行日志**）：

<div align="center">
  <img src="docs/assets/watchdog-telemetry.png" alt="Watchdog Telemetry Benchmark" width="96%" />
</div>

| 核心指标 | 优化前基线 | `winws-dpi-shield` 实测 |
|---|---|---|
| **策略误轮换次数** | `1,255 次`（不断自毒化） | **`0 次`** |
| **稳态连续可用率** | `~87.8%` | **`99.53% – 100.0%`**（Day 4 全天 `1,432 / 1,432` 在线） |
| **中转 TLS 握手 & 速率** | `ClientHello` 被掐断 | **`0.18–0.20s` 握手 / `43.4 Mbps` 实测**（`50 MB / 9.217s`） |
| **备用端口单流下行** | `0 B` 或卡死于 `27,740 B` | **`501,320 B / 0.56s`** 完整突破 |

<div align="center">
  <img src="docs/assets/strategy-benchmark.png" alt="Strategy Matrix and CF Wall Shatter" width="96%" />
</div>

---

## 🚀 3 步极速上手

### 第 1 步：克隆仓库 & 初始化配置

```powershell
git clone https://github.com/bianhongjun38/winws-dpi-shield.git
cd winws-dpi-shield
powershell -ExecutionPolicy Bypass -File .\scripts\shield.ps1 init
```

按 [`bin/README.md`](bin/README.md) 从官方 Release 下载第三方组件（本仓库不包含闭源二进制）：
- `bol-van/zapret` → `winws.exe`、`WinDivert.dll`、`WinDivert64.sys` 放入 `bin/zapret/`
- `hufrea/byedpi` → `ciadpi.exe` 放入 `bin/byedpi/`（可选，推荐）

### 第 2 步：填入节点信息并自检

编辑生成的 `config\watchdog.json`，将 `primary_target.host` / `port` / `sni` 改成你的实际中转服务器（勿保留示例占位符 `203.0.113.10`），然后运行自检：

```powershell
powershell -ExecutionPolicy Bypass -File .\scripts\shield.ps1 test
```

### 第 3 步：一键安装开机守护

在 **管理员 PowerShell** 中运行：

```powershell
# 基础安装：SYSTEM 级防毒化看门狗 + 杀软窄排除 + NTFS 权限锁定
powershell -ExecutionPolicy Bypass -File .\scripts\shield.ps1 install

# 如需同时启用 Cloudflare 本地透明桥与 Windows 11 系统级 DoH：
powershell -ExecutionPolicy Bypass -File .\scripts\shield.ps1 install -WithBridge -WithDoH
```

---

## 🛠 日常管理命令

```powershell
# 查看计划任务、winws/ciadpi 进程、WinDivert 驱动与最近 10 行日志
.\scripts\shield.ps1 status

# 验证配置与命令行，并对真实目标做一次快速探活
.\scripts\shield.ps1 test

# 管理员运行：停止并移除任务/驱动，自动还原 NTFS 目录权限
.\scripts\shield.ps1 uninstall

# （可选，使用 Cloudflare 方案 2A 时）更新亚太边缘 IP 池并自检 CRLF 桥接
python src\update_cf_pool.py
python src\crlf_bridge.py --test
```

---

## 🏗 系统架构全景

<div align="center">
  <img src="docs/assets/architecture-overview.svg" alt="System Architecture Overview" width="98%" />
</div>

---

## 📚 深度技术文档

<details>
<summary><b>展开查看四大核心引擎与防毒化状态机细节</b></summary>

<br />

- **L3/L4 内核态引擎 (`winws.exe`)**：基于 `--wf-tcp` 与 `--ipset-ip` / `--ipset` 做最小作用域拦截，单进程内用 `--new` 管理多组 Profile，核心策略采用 `syndata,fake` + `badseq`。
- **L7 用户态备援 (`ciadpi.exe`)**：监听 `127.0.0.1:13100` SOCKS5，提供 TLS Record 层切分（`-r 1+s`）正交向量，可通过 `dialer-proxy` 接入 Clash / mihomo（参考 [`config/mihomo-dual-engine.example.yaml`](config/mihomo-dual-engine.example.yaml)）。
- **RFC 7230 前导 CRLF 透明桥 (`src/crlf_bridge.py`)**：针对备用 HTTP 端口在首包前注入 `b"\r\n"` 打破流起始锚点，支持 15s Sticky POP 亲和与 30 分钟熔断冷却。
- **Watchdog v3 (`src/watchdog.py`)**：区分 `SYN_TIMEOUT`（冻结轮换、120s 探活、主动回切 `#0`）与 `TLS_FAIL`（连续 3 次才切换）；v1.1.0 起支持 **配置变更自动热重启**、**5 MB 日志轮转**、`winws-stderr.log` 独立落盘及 `--probe-once` 快速探活。

<div align="center">
  <img src="docs/assets/state-machine.svg" alt="Watchdog v3 Anti-Poisoning State Machine" width="94%" />
</div>

</details>

<details>
<summary><b>展开查看宿主机安全加固与已知限制</b></summary>

<br />

| 加固项 | 说明 |
|---|---|
| **NTFS ACL 锁定** | `SYSTEM` 与 `Administrators` 完全控制，普通用户仅只读执行（`RX`），防本地提权；`shield.ps1 uninstall` 自动 `/reset` 还原 |
| **Defender 窄排除** | 仅排除 `winws.exe` 与 `*.sys` 驱动文件，避免扩大整个目录的免检范围 |
| **TLS 证书指纹钉扎** | 支持 `expected_cert_sha256` 校验，发现异常指纹立即告警并返回 `FP_MISMATCH` |
| **UTF-8 with BOM** | 所有 `.ps1` 脚本均保存为 UTF-8 BOM，兼容 Windows PowerShell 5.1 |

**已知技术边界**（详见 [`docs/ARCHITECTURE.md`](docs/ARCHITECTURE.md)）：
- 无法绕过目的 IP 整段路由层丢包（SYN-drop）；
- 在封禁非 53 UDP 且支持分片重组的网络中，QUIC / Hysteria2 / 小 MTU 分片结构性失效；
- Cloudflare `443/8443` 与 WebSocket 仍会被拦截，方案 2A 需使用备用 HTTP 端口明文外层 + `VLESS XHTTP (packet-up)` 内层加密。

</details>

<details>
<summary><b>展开查看目录结构</b></summary>

<br />

```text
winws-dpi-shield/
├── bin/                                  # 上游二进制放置目录（见 bin/README.md）
├── config/
│   ├── cf-official-ranges.txt            # Cloudflare 官方 15 条 IPv4 CIDR
│   ├── cf-pool.example.json              # 亚太边缘池模板
│   ├── mihomo-dual-engine.example.yaml   # Clash / mihomo 双引擎参考配置
│   └── watchdog.example.json             # 看门狗主配置模板
├── docs/
│   ├── assets/                           # 封面图、SVG 架构/状态机图与遥测图表
│   ├── ARCHITECTURE.md                   # 四层封控模型与遥测白皮书
│   └── CLOUDFLARE_SETUP.md               # Cloudflare 方案 2A 配置手册
├── scripts/
│   ├── shield.ps1                        # 统一管理 CLI (init/test/status/install/uninstall)
│   ├── install-watchdog-task.ps1         # SYSTEM 看门狗 + ACL 加固安装
│   ├── install-bridge-task.ps1           # CRLF 桥接自启任务安装
│   ├── configure-doh.ps1                 # Windows 11 系统级 DoH 配置
│   └── generate_charts.py                # 遥测图表生成脚本
├── src/
│   ├── watchdog.py                       # Watchdog v3 核心（热重载/日志轮转/--probe-once）
│   ├── crlf_bridge.py                    # RFC 7230 前导 CRLF 透明桥
│   ├── update_cf_pool.py                 # 亚太边缘池更新器
│   └── dpi_phase_monitor.py              # 相位监测与 ByeDPI 验活工具
├── promo-video/                          # 30 秒 1080p Remotion 宣传片源码
├── CHANGELOG.md                          # 版本变更记录
├── LICENSE                               # MIT License
└── README.md
```

</details>

- 完整技术白皮书：[`docs/ARCHITECTURE.md`](docs/ARCHITECTURE.md)
- Cloudflare 方案 2A 配置：[`docs/CLOUDFLARE_SETUP.md`](docs/CLOUDFLARE_SETUP.md)
- 版本更新日志：[`CHANGELOG.md`](CHANGELOG.md)

---

## 📄 开源协议与免责声明

- 本项目基于 [**MIT License**](LICENSE) 开源。
- **合规声明**：本项目仅用于网络协议研究、DPI 边界兼容性测试与个人自有服务器链路诊断，请严格遵守所在地区法律法规及校园网管理规定，勿用于任何未经授权的网络行为。
