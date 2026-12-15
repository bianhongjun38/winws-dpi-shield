<div align="center">

<img src="docs/assets/hero-banner.svg" alt="winws-dpi-shield Hero Banner" width="100%" />

<p>
  <a href="LICENSE"><img src="https://img.shields.io/badge/License-MIT-34d399.svg?style=flat-square" alt="MIT License" /></a>
  <img src="https://img.shields.io/badge/Platform-Windows%2010%2F11-0ea5e9.svg?style=flat-square" alt="Windows" />
  <img src="https://img.shields.io/badge/Python-3.10%2B-3b82f6.svg?style=flat-square" alt="Python" />
  <img src="https://img.shields.io/badge/L4%20Engine-zapret%20%2F%20WinDivert-22d3ee.svg?style=flat-square" alt="zapret" />
  <img src="https://img.shields.io/badge/L7%20Engine-byedpi%20%2B%20CRLF%20Bridge-a78bfa.svg?style=flat-square" alt="byedpi" />
</p>

**面向受限网络四层混合封控环境的 Windows 多引擎 DPI 解同步编排器**  
*L3/L4 内核态 `winws` (`syndata,fake+badseq`) × L7 用户态 `byedpi` (`TLS Record` 切分) × RFC 7230 前导 CRLF 透明桥 × 防毒化状态机看门狗*

[效果与遥测](#-效果与核心成果) · [宣传与教程视频](#-宣传与教程视频) · [架构全景](#-系统架构全景) · [四大核心技术](#-四大核心技术详解) · [快速上手](#-5-分钟快速上手) · [安全加固](#-宿主机纵深安全加固) · [深度白皮书](docs/ARCHITECTURE.md)

</div>

---

## 🎬 宣传与教程视频

> **61 秒 1080p Full HD 官方宣传与实战教程片**（基于 [`promo-video/`](promo-video/) Remotion 极简极光工程生成，搭配 **Kaggle Cloud GPU `Qwen3-TTS` 温柔女声 `Serena` 配音** + 温暖电钢氛围配乐）：  
> **开头直击断线痛点 → 项目华丽亮相 → 视觉隐喻讲透原理 → 巨字实测成果 → 极简三步上手教程 → MIT 开源 Star**

<div align="center">
  <a href="https://github.com/bianhongjun38/winws-dpi-shield/releases/download/v1.0.0/winws-dpi-shield-promo-1080p.mp4">
    <img src="docs/assets/promo-thumbnail.png" alt="点击下载观看 winws-dpi-shield 1080p 宣传与教程视频" width="88%" />
  </a>
  <br />
  <sub>▶ 点击封面下载观看：<b><a href="https://github.com/bianhongjun38/winws-dpi-shield/releases/download/v1.0.0/winws-dpi-shield-promo-1080p.mp4">winws-dpi-shield-promo-1080p.mp4 (1080p · 30fps · 温柔女声配音与同步字幕)</a></b> · <a href="https://github.com/bianhongjun38/winws-dpi-shield/releases/tag/v1.0.0">Release v1.0.0</a></sub>
</div>

---

## 🎯 为什么需要 `winws-dpi-shield`？

在深度包检测（DPI）与动态信誉封控并存的严格网络出口环境中，**单纯运行一条静态 `winws` 命令往往会在数小时内彻底失效**，原因在于三大现实对抗难点：

1. **动态特征学习与相位翻转**：仅依赖 `ClientHello` 分片的旧策略（如 `multisplit`）会在数分钟内被中间盒状态机学会；同一目的 IP 还会在 `STRICT`（严管）与 `LOOSE`（宽松）相位之间无规律翻转。
2. **状态毒化反馈环（Self-Poisoning Loop）**：一旦连接发送了被 DPI 击杀的载荷，边界设备会将 `(src, dst)` 升级为 **≥25 分钟的 SYN 黑名单**。传统看门狗在 `SYN_TIMEOUT` 冷却期继续盲目轮换策略，会在解封瞬间用坏策略反复自毒化，陷入无限死循环。
3. **明文 HTTP 备用端口的 27.7 KB 下行截断墙**：即使通过 RFC 7230 前导 `\r\n` 绕过了 Cloudflare 备用 HTTP 端口（`8880/2052/2082/2086/2095`）的流起始请求行锚点，大文件下行仍会在 **27,740 B** 处被 DPI 固定截断。

`winws-dpi-shield` 通过**跨协议栈协同 + 防毒化状态机**一次性根治上述三类问题，已在长期生产日志（**30,586 行**）中得到充分验证。

---

## 📊 效果与核心成果

### 1. Watchdog v3 演进与 6 日连续生产遥测

> 对比传统盲轮换看门狗（Pre-v3，24,212 行日志）与防毒化状态机版（Watchdog v3，6,374 行日志）：

<div align="center">
  <img src="docs/assets/watchdog-telemetry.png" alt="Watchdog Telemetry Benchmark" width="96%" />
</div>

| 指标维度 | Pre-v3（传统盲轮换） | Watchdog v3（防毒化状态机） | 工程收益 |
|---|---|---|---|
| **统计样本** | 24,212 行日志 | 6,374 行日志（连续 6 日观测） | 覆盖长期生产严管与波动窗口 |
| **策略误轮换次数** | **1,255 次** | **0 次** | 彻底消除冷却期自毒化空转 |
| **主链路可用率** | ~87.8%（18,691 OK / 2,595 FAIL） | 稳态连续 4 日 **99.53% – 100.0%** | Day 4 实现全天 `1,432 / 1,432` **100% 在线** |
| **核心机制差异** | 任意失败即切策略 | `SYN_TIMEOUT` 冻结轮换 + 120s 探活 + 回切 `#0` | 锁死在最优主策略 P5 |

### 2. 策略矩阵淘汰与 CF `27,740 B` 截断墙突破

<div align="center">
  <img src="docs/assets/strategy-benchmark.png" alt="Strategy Matrix and CF Wall Shatter" width="96%" />
</div>

| 核心实测项 | 对照基线 | 本系统方案与实测结果 |
|---|---|---|
| **中转 TLS 穿透（AnyTLS）** | 无 `winws` 时 `ClientHello` 静默掐死 | **P5 (`syndata,fake+badseq`)**：TLS 握手 **0.18–0.20s**（5/5 稳定），端到端实测 **43.4 Mbps**（`50 MB / 9.217s`，`delay204=0.400s`） |
| **SNI 无关性验证** | 依赖特定域名伪装易被情报库拦截 | 无 SNI / `learn.microsoft.com` / `www.bing.com` / `www.baidu.com` 均 **178–198 ms** 通过 |
| **CF `:8880` 单流下行** | 裸 HTTP `0 B` 击杀；仅 CRLF 受阻于 **27,740 B** | **CRLF + `winws` P5** 击碎截断墙：单流下载 **`501,320 B / 0.56s`**（`≈ 0.85 MB/s`，`HTTP/1.1 200 OK`） |

---

## 🏗 系统架构全景

<div align="center">
  <img src="docs/assets/architecture-overview.svg" alt="System Architecture Overview" width="98%" />
</div>

---

## ⚙ 四大核心技术详解

### 1. 内核态 L3/L4 解同步引擎 (`winws` + `WinDivert64.sys`)

采用 `zapret` 的 `winws.exe` 在 Windows WFP 内核层执行**最小作用域拦截**（仅匹配配置中指定的端口与 `--ipset-ip` / `--ipset`，完全不干扰日常 `80/443` 网页浏览），并通过 `--new` 参数在单进程内维护多个独立 Profile：

```text
winws.exe --wf-l3=ipv4 --wf-tcp=38443,8880,2052,2082,2086,2095 ^
  --filter-tcp=38443 --ipset-ip=<RELAY_IP> --dpi-desync=syndata,fake --dpi-desync-fooling=badseq ^
  --new --filter-tcp=8880,2052,2082,2086,2095 --ipset=config/cf-official-ranges.txt --dpi-desync=syndata,fake --dpi-desync-fooling=badseq
```

- **`syndata`**：在 TCP `SYN` 握手包附加伪造载荷，使旁路/轻量 DPI 在握手阶段即发生流偏移误判并跳过后续 L7 特征检测。
- **`fake` + `badseq`**：发送序列号故意偏移的诱饵 `ClientHello`/HTTP 包误导 DPI 状态机，同时远端正常协议栈因序号不在接收窗口内而静默丢弃诱饵包。

### 2. 用户态 L7 正交双引擎 (`byedpi / ciadpi.exe`)

- 启动为本地 SOCKS5 代理（`127.0.0.1:13100`）：`ciadpi.exe -i 127.0.0.1 -p 13100 -K tls -r 1+s`。
- 提供 `winws` 不具备的 **TLS Record 层切分（`-r 1+s`）** 独立向量，通过代理内核 `dialer-proxy` 与主链路组成多级 Fallback（见 [`config/mihomo-dual-engine.example.yaml`](config/mihomo-dual-engine.example.yaml)）。
- 配套提供 [`src/dpi_phase_monitor.py`](src/dpi_phase_monitor.py)，可定时对比裸连、`splitSNI (-s 1+s)` 与 `tlsrec32 (-r 32)` 在 `STRICT`/`LOOSE` 相位窗口中的真实通过率。

### 3. RFC 7230 前导 CRLF 透明桥接 (`src/crlf_bridge.py`)

针对“仅拦截流起始 HTTP 请求行与 TLS ClientHello、但放行备用 HTTP 五端口且回程不杀”的边界设备：

- **破锚点注入**：依据 **RFC 7230 §3.5**，HTTP/1.1 边缘节点（如 Cloudflare/nginx）会合法忽略请求行之前的前导空行；[`src/crlf_bridge.py`](src/crlf_bridge.py) 在首包前注入 `b"\r\n"` 令 DPI 锚点失配，随后全双工零缓冲透传（启用 `TCP_NODELAY`）。
- **XHTTP POP 亲和与防毒化熔断**：15 秒 Sticky 复用同一 `(ip, port)` 保障 `VLESS + XHTTP (packet-up)` 上下行同 POP；一旦发生 2 次建连失败、5s 内 0 字节秒断或 `5xx/400/403/301` 异常响应，自动对该端点触发 **30 分钟（1800s）熔断冷却**。
- **亚太边缘池更新器**：[`src/update_cf_pool.py`](src/update_cf_pool.py) 使用带前导 `\r\n` 的 `/cdn-cgi/trace` 金丝雀筛选（可结合安全的 `cfst -tp 8880 -dd` 纯 TCPing 模式），将亚太节点置顶并热写入 `config/cf-pool.json`。

### 4. 防毒化多目标看门狗 (`src/watchdog.py`)

<div align="center">
  <img src="docs/assets/state-machine.svg" alt="Watchdog v3 Anti-Poisoning State Machine" width="94%" />
</div>

- **`SYN_TIMEOUT` 冻结保护**：当全部目标出现 TCP 连接超时，判定进入 IP 黑名单冷却期，立即停止策略轮换并将探活间隔拉长至 120s；若当前处于备选策略，主动回切至最优主策略 `#0`（P5）等待解封。
- **抖动容忍与自动回切**：`TLS_FAIL` 需连续 3 次才触发轮换（仅在 4 组纯 `syndata` 策略池内流转）；备选策略稳定运行 20 轮后自动回切 `#0`。
- **双通道联合验活 + 证书钉扎**：同时校验直连路径与 `ciadpi` SOCKS5 路径（先执行 `\x05\x01\x00` CONNECT 握手再包 TLS），支持可选 DER 证书 SHA-256 指纹核验以防御中间人劫持。

---

## 🚀 5 分钟快速上手

### 第一步：克隆仓库与准备上游二进制

```powershell
git clone https://github.com/bianhongjun38/winws-dpi-shield.git
cd winws-dpi-shield
```

按 [`bin/README.md`](bin/README.md) 从官方 Release 下载二进制文件（本仓库不包含闭源/第三方编译产物）：
- `bol-van/zapret` → 将 `winws.exe`、`WinDivert.dll`、`WinDivert64.sys` 放入 `bin/zapret/`
- `hufrea/byedpi` → 将 `ciadpi.exe` 放入 `bin/byedpi/`

### 第二步：初始化配置与本地自检

```powershell
# 1. 复制配置模板并填入你的中转目标 IP/端口/SNI
Copy-Item config\watchdog.example.json config\watchdog.json
Copy-Item config\cf-pool.example.json config\cf-pool.json

# 2. 干跑校验配置与即将生成的 winws/ciadpi 命令行（无需管理员）
python src\watchdog.py --config config\watchdog.json --dry-run

# 3. （如启用 Cloudflare 方案 2A）安全构建亚太边缘 IP 池并自检 CRLF 桥接
python src\update_cf_pool.py
python src\crlf_bridge.py --test
```

### 第三步：注册开机守护与安全加固（Windows）

```powershell
# 在管理员 PowerShell 中安装 SYSTEM 级防毒化看门狗（自动完成 Defender 窄排除与 NTFS ACL 锁定）
powershell -ExecutionPolicy Bypass -File .\scripts\install-watchdog-task.ps1

# （可选）在普通用户 PowerShell 中注册 CRLF 本地桥接自启任务（监听 127.0.0.1:18880）
powershell -ExecutionPolicy Bypass -File .\scripts\install-bridge-task.ps1

# （可选，管理员）开启 Windows 11 系统级 DoH 防御 UDP/53 劫持
powershell -ExecutionPolicy Bypass -File .\scripts\configure-doh.ps1
```

Cloudflare 方案 2A 的 DNS 灰/橙云区分、Origin Rules 与 `Always Use HTTPS = Off` 配置细则请见 [`docs/CLOUDFLARE_SETUP.md`](docs/CLOUDFLARE_SETUP.md)。

---

## 🔒 宿主机纵深安全加固

| 加固项 | 风险背景 | 本项目采取的工程措施 |
|---|---|---|
| **NTFS ACL 锁定（防 SYSTEM LPE）** | `winws` 驱动要求计划任务以 `NT AUTHORITY\SYSTEM` 运行，若脚本/二进制目录对普通用户可写将产生本地提权漏洞 | `install-watchdog-task.ps1` 自动执行 `icacls /inheritance:r`，仅授予 `SYSTEM` 与 `Administrators` 完全控制，日常用户仅保留 `RX`（只读执行）权限 |
| **Defender 二进制级窄排除** | 排除整个工作目录会扩大恶意文件逃逸面 | 仅将 `winws.exe` 与 `*.sys` 内核驱动加入排除列表，兼顾防误杀与宿主机安全基线 |
| **TLS 证书 SHA-256 指纹钉扎** | 防止网关异常或 TLS 劫持导致明文探测误判 | 在 `config/watchdog.json` 中配置 `expected_cert_sha256`，一旦指纹失配立即记录 `ALERT` 并返回 `FP_MISMATCH` |
| **纯 ASCII 路径与 UTF-8 BOM** | Windows PowerShell 5.1 读取无 BOM 的 UTF-8 脚本会损坏非 ASCII 路径 | 所有 `.ps1` 脚本强制采用 UTF-8 with BOM；路径全部基于 `$PSScriptRoot` 与相对配置解析 |

---

## 📁 目录结构

```text
winws-dpi-shield/
├── bin/
│   └── README.md                         # 上游二进制 (zapret / byedpi / cfst) 获取指南
├── config/
│   ├── cf-official-ranges.txt            # Cloudflare 官方 15 条 IPv4 CIDR 列表
│   ├── cf-pool.example.json              # 亚太边缘优选池模板
│   ├── mihomo-dual-engine.example.yaml   # 双引擎三层 Fallback 客户端参考配置
│   └── watchdog.example.json             # 看门狗主配置模板
├── docs/
│   ├── assets/                           # SVG 矢量架构/状态机图 & 220 DPI 遥测图表
│   ├── ARCHITECTURE.md                   # 四层封控模型、策略矩阵与遥测复盘白皮书
│   └── CLOUDFLARE_SETUP.md               # Cloudflare 方案 2A 接线配置手册
├── scripts/
│   ├── configure-doh.ps1                 # Windows 11 系统级 DoH 启停脚本 (UTF-8 BOM)
│   ├── generate_charts.py                # 遥测与对比图表生成脚本
│   ├── install-bridge-task.ps1           # CRLF 桥接器登录自启任务安装脚本 (UTF-8 BOM)
│   └── install-watchdog-task.ps1         # SYSTEM 看门狗 + ACL 加固安装脚本 (UTF-8 BOM)
├── src/
│   ├── crlf_bridge.py                    # RFC 7230 前导 CRLF 透明桥接与熔断器
│   ├── dpi_phase_monitor.py              # STRICT/LOOSE 相位监测与 ByeDPI 验活工具
│   ├── update_cf_pool.py                 # 防毒化亚太 Cloudflare 边缘池更新器
│   └── watchdog.py                       # Watchdog v3 防毒化多目标看门狗核心
├── .gitignore
├── LICENSE                               # MIT License
└── README.md
```

---

## 🧭 技术边界与已知限制

以下技术路径经矩阵实测已明确证伪，文档中保留复盘记录以避免重复试错（详见 [`docs/ARCHITECTURE.md`](docs/ARCHITECTURE.md)）：
- **L3 目的 IP/整段 SYN-drop**：`winws` 仅作用于报文载荷与 TCP 标志层，无法改写目的 IP，对路由层丢包无解。
- **UDP / QUIC / 分片绕过**：在禁用非 53 UDP 出海且具备 IP 分片重组能力的边界网络中，QUIC、Hysteria2 混淆及强制小 MTU 分片均结构性失效。
- **Cloudflare `443/8443` 与 WebSocket**：TLS `ClientHello` 与非豁免域名的 `Upgrade: websocket` 仍会被 DPI 拦截；方案 2A 必须走 `HTTP` 备用五端口明文外层 + `VLESS XHTTP (packet-up)` 后量子端到端加密内层。

---

## 📄 开源协议与免责声明

- 本项目基于 [**MIT License**](LICENSE) 开源。
- **合规声明**：本项目仅用于网络协议研究、DPI 边界兼容性测试与个人自有服务器链路诊断，请严格遵守所在地区法律法规及网络接入管理规定，勿用于任何未经授权的网络行为。
