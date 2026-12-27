<div align="center">

<img src="docs/assets/hero-banner.svg" alt="winws-dpi-shield Hero Banner" width="100%" />

<p>
  <a href="LICENSE"><img src="https://img.shields.io/badge/License-MIT-34d399.svg?style=flat-square" alt="MIT License" /></a>
  <img src="https://img.shields.io/badge/Platform-Windows%2010%2F11-0ea5e9.svg?style=flat-square" alt="Windows" />
  <img src="https://img.shields.io/badge/Engine-winws2%20%2B%20winws%20%2B%20ByeDPI-6366f1.svg?style=flat-square" alt="Dual Engine" />
  <img src="https://img.shields.io/badge/Clash%20%2F%20mihomo-Ready-10b981.svg?style=flat-square" alt="Clash mihomo Ready" />
  <a href="CHANGELOG.md"><img src="https://img.shields.io/badge/Release-v1.4.0-a78bfa.svg?style=flat-square" alt="Release v1.4.0" /></a>
  <a href="https://github.com/bianhongjun38/zapret-forge"><img src="https://img.shields.io/badge/Companion-zapret--forge%20v3.0.0-0088ff.svg?style=flat-square" alt="zapret-forge Companion" /></a>
</p>

**轻量、无界面、开机静默护航的 Windows 双引擎抗 DPI 看门狗 —— 让 Clash / mihomo 节点一键全绿、连续多日零掉线**

[项目简介与实测效果](#-一项目简介与实测效果) · [5 步保姆级安装](#-二保姆级-5-步安装教程) · [与 zapret-forge 配合教程](#-三与-zapret-forge-配合使用教程) · [日常管理与卸载](#-四日常管理与彻底卸载) · [常见排错](#-五常见问题排错faq)

</div>

---

## 一、项目简介与实测效果

> **先说清楚**：本项目**不提供任何节点或订阅**。它是一个运行在 Windows 本机后台的透明抗 DPI 守护系统，用来解决你已有 Clash / mihomo / v2rayN 节点在校园网或严格 DPI 网络下出现的 **全红 `Timeout`、刚连上 27 KB 就断流、反复被拉黑掉线** 等问题。

### 核心特性一览
- **双内核自动容错 (`winws2` + `winws`)**：优先驱动活跃维护的 `bol-van/zapret2` (`winws2.exe`)，遇到驱动、ACL 或环境异常时自动无缝回退到经典的 `winws.exe`（v72.13），配合 `ByeDPI (ciadpi.exe)` 正交 L7 逃生层，**永不因单引擎故障导致全盘断网**。
- **防毒化自愈状态机 (Watchdog v4)**：精确区分 `SYN_TIMEOUT`（IP 冷却期 → **冻结策略切换**，防止反复换策略触发更严拉黑）与 `TLS_FAIL` / `CERT_MISMATCH`（确认 L7 DPI 干扰 → 受控轮换策略），并支持配置修改自动热重载。
- **零依赖机场多节点自动提取 (`shield.ps1 import`)**：自动扫描本机 Clash Verge Rev / Mihomo Party / FlClash 等订阅，经 DoH 防污染解析全部 TCP 节点 IP 并自动写入本地 `extra_ipset`。
- **Cloudflare 多子网优选 + RFC 7230 CRLF 透明桥**：物理网卡直出测速 + 可选真实 WebSocket Upgrade 校验 + `/16 & /24` 子网去重排名，彻底击碎明文备用端口 27 KB 截断墙。
- **Windows 安全加固**：仅针对二进制与 `.sys` 驱动添加窄 Defender 排除，采用父目录 `(OI)(CI)` + 子项 `/reset` 安全 NTFS ACL 锁定，杜绝空 DACL 启动崩溃。

### 生产环境多日实测效果

> 以下数据来自连续多日生产环境日志（共 **30,586 行**），对比传统盲轮换（Pre-v3）与本项目防毒化状态机（Watchdog v3/v4）：

| 核心指标 | 优化前基线（盲轮换） | `winws-dpi-shield` 实测效果 |
| :--- | :--- | :--- |
| **策略误轮换次数** | `1,255 次`（反复触发冷却黑名单） | **`0 次`** |
| **稳态连续可用率** | `~87.8%` | **`99.53% – 100.0%`**（单日全天 `1,432 / 1,432` 在线） |
| **中转 TLS 握手 & 实测吞吐** | 握手超时 / 重置 | **`0.18–0.20s` / `43.4 Mbps`**（`50 MB / 9.217s`） |
| **Cloudflare 备用端口单流下行** | `0 B` 或卡死于 `27,740 B` | **`501,320 B / 0.56s`**（27 KB 墙彻底击碎） |
| **后台进程资源占用** | 多窗口常驻易误关 | SYSTEM 计划任务静默无窗，引擎常驻共约 **`~10 MB` 内存** |

### 姐妹项目选型：`winws-dpi-shield` vs [`zapret-forge`](https://github.com/bianhongjun38/zapret-forge)

| 维度 | `winws-dpi-shield`（本仓库 · 轻量稳连底座） | [`zapret-forge`](https://github.com/bianhongjun38/zapret-forge)（新一代融合旗舰） |
| :--- | :--- | :--- |
| **适合谁** | 追求**极简无界面、装完即忘**的纯后台 SYSTEM 服务用户 | 想要 **3.99 MB 原生 Win11 独立桌面客户端（无边框窗口 + 系统托盘，不弹浏览器）+ 全协议穿透** 的用户 |
| **特色能力** | 5 步快速安装、`shield.ps1` 一键管到底、成熟稳定的 SYSTEM 看门狗 | **免 Python 原生桌面窗口（`tao + wry` WebView2）**、实时延迟波形与多引擎状态看板、策略动态演示、网络边界雷达、`Ctrl+K` 快捷指令面板、默认隐私打码 |
| **配合关系** | 可作为底层稳连服务持续护航，同时让 `zapret-forge` 接入读取其状态快照做可视化体检与压测（详见[第三节](#-三与-zapret-forge-配合使用教程)） | 支持 `forge.py integrate` 一条命令自动同步本项目的二进制、节点配置与 CF 优选池，零断网平滑升级 |

---

## 二、保姆级 5 步安装教程

### 使用前准备清单（1 分钟）
- [ ] **系统要求**：Windows 10 / Windows 11（64 位），具备管理员权限。
- [ ] **Python 3.10+**：在 PowerShell 运行 `python --version` 可输出版本号（安装时务必勾选 `Add python.exe to PATH`）。
- [ ] **已有节点或订阅**：Clash Verge Rev / Clash Party / Mihomo Party / FlClash / v2rayN 等均可，第 3 步支持自动提取。
- [ ] **纯英文目录**：建议放到无中文和空格路径，例如 `C:\tools\winws-dpi-shield`。

### 第 1 步：下载项目并初始化配置

```powershell
mkdir C:\tools -Force
cd C:\tools
git clone https://github.com/bianhongjun38/winws-dpi-shield.git
cd winws-dpi-shield
powershell -ExecutionPolicy Bypass -File .\scripts\shield.ps1 init
```

（未安装 Git 可点右上角 `Code → Download ZIP` 解压至 `C:\tools\winws-dpi-shield`。）初始化会生成本地 `.gitignore` 忽略的 `config\watchdog.json` 与 `config\cf-pool.json`（不会泄露节点信息），并检查缺失的底层组件。

### 第 2 步：下载官方底层组件放入 `bin\`

遵循 MIT 规范，本仓库不内置第三方编译程序，请从上游官方 Releases 下载并放置如下：

| 组件 | 是否必需 | 官方下载地址 | 需要提取的文件 | 放置位置 |
| :--- | :--- | :--- | :--- | :--- |
| **zapret2 (`winws2`)** | **推荐（新一代主力内核）** | [bol-van/zapret2 Releases](https://github.com/bol-van/zapret2/releases) | `winws2.exe`、`WinDivert.dll`、`WinDivert64.sys`、`cygwin1.dll` 及 `lua\zapret-lib.lua`、`zapret-antidpi.lua`（配合 `zapret-forge` 建议同时保留 `zapret-auto.lua`） | `bin\zapret2\` 与 `bin\zapret2\lua\` |
| **zapret (`winws`)** | **推荐（稳定回退内核）** | [bol-van/zapret Releases](https://github.com/bol-van/zapret/releases) | `winws.exe`、`WinDivert.dll`、`WinDivert64.sys` | `bin\zapret\` |
| **byedpi (`ciadpi`)** | 推荐（L7 正交双引擎） | [hufrea/byedpi Releases](https://github.com/hufrea/byedpi/releases) | `ciadpi.exe` | `bin\byedpi\` |
| **CloudflareSpeedTest** | 可选（CF 方案用） | [XIU2/CloudflareSpeedTest Releases](https://github.com/XIU2/CloudflareSpeedTest/releases) | `cfst.exe` | `bin\cfst\` |

> **Defender 误报提示**：`winws.exe` / `WinDivert64.sys` 可能被 Windows Defender 隔离。若文件消失，请到 **Windows 安全中心 → 保护历史记录** 恢复，并尽快执行第 4 步安装脚本（仅针对二进制与 `*.sys` 添加窄排除）。

### 第 3 步：自动导入订阅节点（或手动填写）

**方式 A（推荐，机场订阅一键自动提取全部 TCP 节点）**：

```powershell
# 自动扫描本机 Clash / Mihomo / FlClash 订阅
powershell -ExecutionPolicy Bypass -File .\scripts\shield.ps1 import

# 或指定本地订阅/分享链接文件（支持 -Auto 免交互）
powershell -ExecutionPolicy Bypass -File .\scripts\shield.ps1 import -ProfilePath "C:\path\to\profile.yaml"
```

工具会自动经 DoH 解析全部 TCP 节点域名为 IPv4，写入主探活目标与本地 `config\airport-ips.txt`，并开启 `extra_ipset` 保护全部节点。

**方式 B（手动填写单个节点）**：编辑 `config\watchdog.json`，把 `primary_target.host` 从占位符 `203.0.113.10` 改为你节点的真实 IPv4 地址，并填好 `port` 与 `sni`（若 `server` 是域名可先运行 `python src\extract_nodes.py --resolve 你的节点域名` 解析）。

### 第 4 步：自检并一键安装开机静默守护

```powershell
# 1. 普通 PowerShell 自检配置与路径
powershell -ExecutionPolicy Bypass -File .\scripts\shield.ps1 test

# 2. 管理员 PowerShell 一键安装（注册 SYSTEM 计划任务 + Defender 窄排除 + 安全 ACL 加固）
powershell -ExecutionPolicy Bypass -File .\scripts\shield.ps1 install
# 进阶：按需附加 -WithBridge（启用本地 CRLF 桥 127.0.0.1:18880）或 -WithDoH（启用 Win11 加密 DNS）

# 3. 确认全部就绪
powershell -ExecutionPolicy Bypass -File .\scripts\shield.ps1 status
```

看到 `WinwsDpiShield-Watchdog : Running`、`winws2/winws : running`、`WinDivert Driver : RUNNING` 且日志出现 `OK` 即表示部署成功。

### 第 5 步：在 Clash / mihomo 中使用

- **绝大多数用户无需修改 Clash 配置**：直接测速主节点即可恢复绿色稳连。
- **推荐开启双引擎正交兜底**：参考 [`config/mihomo-dual-engine.example.yaml`](config/mihomo-dual-engine.example.yaml) 在代理配置中增加本地 `BYEDPI-SOCKS`（`127.0.0.1:13100`），通过 `dialer-proxy` 与直出主链组成自动故障转移。

---

## 三、与 `zapret-forge` 配合使用教程

[`zapret-forge`](https://github.com/bianhongjun38/zapret-forge)（现已推出 **3.99 MB 原生 Windows 11 独立桌面客户端 `v3.0.0`**，`zapret-forge-windows-x86_64.exe`）与本项目原生互通。双击直接弹出清爽的桌面管理窗口（不再打开浏览器），关闭窗口自动缩入系统托盘保持后台运行。

### 实机界面预览（`zapret-forge v3.0` 原生桌面端 × 联动共存实拍）

> 以下均为开启「隐私打码」后的真实运行截图（本机 IP 自动脱敏为 `172.22.*.*`，不含任何真实节点地址或本地路径）。

<div align="center">
  <img src="docs/assets/forge-dashboard-light.png" alt="zapret-forge v3.0 浅色瓷白主界面与实时联动状态" width="96%" />
  <br />
  <sub><b>总览监控（浅色瓷白）</b>：实时识别并零冲突联动后台 <code>winws-dpi-shield</code>，状态、探针延迟波形、引擎进程与自检结果一眼看清。</sub>
  <br /><br />
  <img src="docs/assets/forge-dashboard-dark.png" alt="zapret-forge v3.0 炭黑深色模式主界面" width="96%" />
  <br />
  <sub><b>深色护眼模式</b>：点击右上角太阳/月亮按钮即可圆形扩散切换明暗主题，并同步适配 Windows 11 窗口边框。</sub>
  <br /><br />
  <img src="docs/assets/forge-strategy-lab.png" alt="zapret-forge v3.0 策略实验室动态报文演示" width="96%" />
  <br />
  <sub><b>策略实验室</b>：把抽象的网络策略变成直白易懂的三泳道动态演示，点击任意策略即可看懂它是如何绕过拦截的。</sub>
  <br /><br />
  <img src="docs/assets/forge-boundary-radar.png" alt="zapret-forge v3.0 网络边界雷达" width="48%" />
  <img src="docs/assets/forge-command-palette.png" alt="zapret-forge v3.0 Ctrl+K 快捷指令面板" width="48%" />
  <br />
  <sub>左：<b>网络边界雷达</b>（几秒判断当前网络限制与安全跳数）　·　右：<b><code>Ctrl+K</code> 快捷指令面板</b>（输入关键字直达页面、策略或一键自检）</sub>
</div>

你可以按需采用以下 **3 种黄金配合模式**：

### 场景 1：零断网共存联动（`winws-dpi-shield` 护航 + `zapret-forge` 实时体检与隔离寻优）

保留本项目的 SYSTEM 计划任务不动，同时使用 `zapret-forge` 的桌面端为当前网络体检、压测和调优：

1. 从 [`zapret-forge` Releases](https://github.com/bianhongjun38/zapret-forge/releases/tag/v3.0.0) 下载 3.99 MB 的 `zapret-forge-windows-x86_64.exe`（或克隆其仓库），放到独立目录例如 `C:\tools\zapret-forge`。
2. 在 `zapret-forge` 的 `config\forge.json` 中关联本项目的实时遥测快照：
   ```json
   "legacy_winws": {
     "status_file": "C:\\tools\\winws-dpi-shield\\logs\\watchdog-status.json"
   }
   ```
3. 双击运行 `zapret-forge-windows-x86_64.exe`（弹出独立桌面窗口，绝不抢占正在运行的 `winws2` / `ciadpi`）：
   - **总览监控**自动进入 **`COEXIST` 共存监控模式**，实时同步显示 `winws-dpi-shield` 的运行状态、节点延迟波形与自检结果（默认开启 **隐私打码**，截屏不露 IP）；
   - **网络边界雷达**几秒内帮你看清当前网络究竟允许哪些通道、建议设置多少安全跳数；
   - **策略实验室 & 智能寻优**可在不打断当前上网的前提下对比测试多套策略，挑出最稳的一组。

### 场景 2：一键同步二进制与配置，平滑升级至 `zapret-forge` 托管

如果你希望进一步获得 **非 TLS TCP 全协议支持（SS / SS-2022 / VMess / Mieru-TCP）**、**`winws2` 内核级 `circular` 毫秒轮换** 以及 **托盘实时切策略**，无需重新下载组件或重写节点：

```powershell
cd C:\tools\zapret-forge

# 1. 一键同步本项目的 winws2/winws/ciadpi 二进制、watchdog.json 节点与 CF 优选池
#    （私有配置与真实 IPSet 会自动写入 .gitignore 忽略的 config\forge.json 与 state\lists\）
python forge.py integrate `
  --winws2-dir C:\tools\winws-dpi-shield\bin\zapret2 `
  --winws1-dir C:\tools\winws-dpi-shield\bin\zapret `
  --byedpi-dir C:\tools\winws-dpi-shield\bin\byedpi `
  --legacy-config C:\tools\winws-dpi-shield\config\watchdog.json `
  --cf-pool C:\tools\winws-dpi-shield\config\cf-pool.json

# 2. 先做 6 阶段全链路自检，确认 overall_ok=true
python forge.py selfcheck --save
```

自检全绿后，两种无缝接管方式任选其一：
- **切换为桌面客户端常驻管理**：在管理员 PowerShell 运行 `.\scripts\shield.ps1 uninstall` 停用旧任务，随后以管理员身份运行 `zapret-forge-windows-x86_64.exe`（可在托盘菜单开启「开机静默自启」）。
- **切换为新一代 SYSTEM 计划任务**：在管理员 PowerShell 运行 `zapret-forge` 的安装脚本并指定 `-StopLegacyTask WinwsDpiShield-Watchdog`，自动完成停旧启新与安全 ACL 收口。

### 场景 3：Cloudflare 多子网优选池互通 + 三层正交抗断流

两套项目的 RFC 7230 CRLF 透明桥接（默认 `127.0.0.1:18880`）均使用物理网卡直出并**双向兼容 `cf-pool.json` 与 `pool-asia.json` 格式**。在 Clash / Mihomo 中将三路出站编入 `fallback` 策略组即可实现校园网全天候不掉线：
1. **主链**：`winws2` 内核层透明直出（零额外代理开销、最低延迟）
2. **正交备链**：经 `127.0.0.1:13100` (`ByeDPI`) `dialer-proxy` 转发（零驱动、不依赖 WinDivert）
3. **边缘逃生链**：经 `127.0.0.1:18880` (`CRLF Bridge`) 连接 Cloudflare 多子网 WS 优选池（专克 443 封锁与 27 KB 截断）

---

## 四、日常管理与彻底卸载

```powershell
# 1. 更新机场订阅节点（自动热重载，无需重装）
powershell -ExecutionPolicy Bypass -File .\scripts\shield.ps1 import

# 2. 查看状态（任务 / 进程 / WinDivert 驱动 / 最新日志与遥测快照）
powershell -ExecutionPolicy Bypass -File .\scripts\shield.ps1 status

# 3. 手动自检并立即探活
powershell -ExecutionPolicy Bypass -File .\scripts\shield.ps1 test

# 4. 实时查看日志（Ctrl+C 退出）
Get-Content .\logs\watchdog.log -Tail 30 -Wait

# 5. 彻底卸载（管理员运行：停任务、停驱动、自动 /reset 还原 bin\ 目录权限）
powershell -ExecutionPolicy Bypass -File .\scripts\shield.ps1 uninstall
```

---

## 五、常见问题排错（FAQ）

<details>
<summary><b>1. 安装时提示 <code>still uses example placeholder (203.0.113.10)</code>？</b></summary>
<p>说明尚未把 <code>config\watchdog.json</code> 里的示例占位 IP 改成你的真实节点 IPv4。请按第 3 步运行 <code>shield.ps1 import</code> 自动导入，或手动修改 <code>primary_target.host</code> 后再安装。</p>
</details>

<details>
<summary><b>2. 运行 <code>shield.ps1 test</code> 提示 <code>winws.exe : MISSING</code> 或文件自动消失？</b></summary>
<p>确认解压路径准确（<code>bin\zapret2\winws2.exe</code> 或 <code>bin\zapret\winws.exe</code>，不要多套一层目录）。若被 Windows Defender 隔离，请到保护历史记录恢复并立刻用管理员权限运行 <code>.\scripts\shield.ps1 install</code> 添加窄排除。</p>
</details>

<details>
<summary><b>3. 日志显示 <code>SYN_TIMEOUT(cooldown, rotation frozen)</code> 怎么办？</b></summary>
<p>这是正常的防毒化保护机制，说明目标 IP 暂时处于上游冷却期。看门狗会冻结策略切换并降频低打扰探活，避免疯狂切换再次触发拉黑。切勿频繁测速或重启，等待冷却结束即可自动恢复。</p>
</details>

<details>
<summary><b>4. 机场里的 Hysteria2 / TUIC 等 UDP 节点或 SS / Mieru 等非 TLS 节点怎么办？</b></summary>
<p>纯 UDP 协议在 L4 丢弃非 53 UDP 的校园网中无法靠 TCP 工具解封；若需要使用 <b>SS / SS-2022 / VMess / Mieru-TCP</b> 等非 TLS TCP 节点，或者想一键测绘当前网络究竟是 L4 丢包还是 L7 UDP-DPI，推荐按<a href="#-三与-zapret-forge-配合使用教程">第三节</a>搭配使用 <a href="https://github.com/bianhongjun38/zapret-forge"><code>zapret-forge</code></a>。</p>
</details>

<details>
<summary><b>5. 安装后无法修改或删除 <code>bin\</code> 里的文件，提示拒绝访问？</b></summary>
<p>这是正常的安全 ACL 加固效果（防止普通权限篡改 SYSTEM 运行的程序）。如需更新二进制或删除目录，请先在管理员 PowerShell 运行 <code>.\scripts\shield.ps1 uninstall</code> 自动还原目录权限。</p>
</details>

<details>
<summary><b>6. 直连 443 被掐断，或备用 HTTP 端口下载卡死在 27 KB？</b></summary>
<p>请参考 <a href="docs/CLOUDFLARE_SETUP.md"><code>docs/CLOUDFLARE_SETUP.md</code></a> 配置 Cloudflare 方案 2A，运行 <code>python src\update_cf_pool.py</code> 与 <code>python src\crlf_bridge.py --test</code> 验证通过后，执行 <code>.\scripts\shield.ps1 install -WithBridge</code> 启动透明桥。</p>
</details>

---

## 六、架构图表、目录结构与合规声明

<details>
<summary><b>展开查看实测遥测图表、系统架构图与状态机图</b></summary>

<br />

<div align="center">
  <img src="docs/assets/watchdog-telemetry.png" alt="Watchdog Telemetry Benchmark" width="96%" />
  <br /><br />
  <img src="docs/assets/strategy-benchmark.png" alt="Strategy Matrix and CF Wall Shatter" width="96%" />
  <br /><br />
  <img src="docs/assets/architecture-overview.svg" alt="System Architecture Overview" width="96%" />
  <br /><br />
  <img src="docs/assets/state-machine.svg" alt="Watchdog v3 Anti-Poisoning State Machine" width="94%" />
</div>

</details>

<details>
<summary><b>展开查看核心目录结构</b></summary>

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
│   ├── assets/                           # 架构图、状态机图与实测遥测图表
│   ├── ARCHITECTURE.md                   # 四层封控模型与遥测白皮书
│   └── CLOUDFLARE_SETUP.md               # Cloudflare 方案 2A 配置手册
├── scripts/
│   ├── shield.ps1                        # 统一管理 CLI (init/import/test/status/install/uninstall)
│   ├── install-watchdog-task.ps1         # SYSTEM 看门狗 + 安全 ACL 安装
│   ├── install-bridge-task.ps1           # CRLF 桥接自启任务安装
│   ├── configure-doh.ps1                 # Windows 11 系统级 DoH 配置
│   └── generate_charts.py                # 遥测图表生成脚本
├── src/
│   ├── extract_nodes.py                  # 零依赖机场订阅/Clash 节点提取与 DoH 解析工具
│   ├── watchdog.py                       # Watchdog v4 双引擎核心（winws2+winws 自动回退/热重载/状态快照）
│   ├── crlf_bridge.py                    # RFC 7230 前导 CRLF 透明桥
│   ├── update_cf_pool.py                 # 跨网段亚太边缘池更新器（物理网卡探测 + 可选 WS 实测）
│   └── dpi_phase_monitor.py              # 相位监测与 ByeDPI 验活工具
├── CHANGELOG.md                          # 版本更新记录
├── LICENSE                               # MIT License
└── README.md
```

</details>

- 深度技术原理白皮书：[`docs/ARCHITECTURE.md`](docs/ARCHITECTURE.md)
- Cloudflare 方案 2A 接线手册：[`docs/CLOUDFLARE_SETUP.md`](docs/CLOUDFLARE_SETUP.md)
- 第三方组件官方下载指引：[`bin/README.md`](bin/README.md)
- 新一代 Rust 托盘 + 可视化旗舰版：[`bianhongjun38/zapret-forge`](https://github.com/bianhongjun38/zapret-forge)

### 开源协议与合规声明
- 本项目基于 [**MIT License**](LICENSE) 开源。
- 本项目仅用于网络协议研究、DPI 边界兼容性测试与个人自有服务器链路诊断，请严格遵守所在地区法律法规及所在网络管理规定。
