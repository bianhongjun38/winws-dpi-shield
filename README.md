<div align="center">

<img src="docs/assets/hero-banner.svg" alt="winws-dpi-shield Hero Banner" width="100%" />

<p>
  <a href="LICENSE"><img src="https://img.shields.io/badge/License-MIT-34d399.svg?style=flat-square" alt="MIT License" /></a>
  <img src="https://img.shields.io/badge/Platform-Windows%2010%2F11-0ea5e9.svg?style=flat-square" alt="Windows" />
  <img src="https://img.shields.io/badge/Python-3.10%2B-3b82f6.svg?style=flat-square" alt="Python" />
  <img src="https://img.shields.io/badge/Clash%20%2F%20mihomo-Ready-10b981.svg?style=flat-square" alt="Clash mihomo Ready" />
  <a href="CHANGELOG.md"><img src="https://img.shields.io/badge/Release-v1.4.0-a78bfa.svg?style=flat-square" alt="Release v1.4.0" /></a>
</p>

**突破校园网封锁，让 Clash / mihomo 节点一键全绿、开机静默稳连**

[准备清单](#-一使用前先看懂1-分钟准备清单) · [5 步安装教程](#-二保姆级-5-步安装教程) · [日常管理与卸载](#-三日常管理与彻底卸载) · [常见排错](#-四常见问题排错faq) · [实测与进阶](#-五实测效果与进阶资料)

</div>

> **新一代融合旗舰版已发布**：如果你希望体验 **Web 控制台 + SVG 三泳道报文可视化 + `zapret2` 内核级 `circular` 毫秒自愈 + 全协议非 TLS 穿透（SS/VMess/Mieru）+ 6 维网络边界与跳数测绘 + 隔离式智能寻优**，欢迎直接使用全新下一代项目 **[zapret-forge](https://github.com/bianhongjun38/zapret-forge)**（支持通过 `python forge.py integrate` 一键无缝迁移本项目的配置与二进制）。

---

## 一、使用前先看懂（1 分钟准备清单）

> **先说清楚**：本项目**不提供任何节点或订阅**。它是一个运行在 Windows 本机后台的透明突破与守护工具，用来解决你已有 Clash / mihomo 节点在校园网下出现的 **全红 `Timeout`、刚连上 27 KB 就断流、反复被拉黑掉线** 等问题。

开始前请确认下面 4 件事：

- [ ] **系统要求**：Windows 10 / Windows 11（64 位），且你拥有管理员权限。
- [ ] **安装 Python 3.10+**：打开 PowerShell 输入 `python --version` 能看到版本号即可。如果提示找不到命令，请到 Python 官网安装时**务必勾选 `Add python.exe to PATH`**。
- [ ] **准备你的机场订阅或节点信息**：如果你用的是机场订阅（Clash Verge Rev / Clash Party / Mihomo Party / FlClash / v2rayN 等），**不用懂 VPS 或手抄 IP**，第 3 步提供了**一条命令自动扫描提取全部节点**的工具。
- [ ] **准备纯英文目录**：建议把本项目放到**不含中文和空格**的路径，例如 `C:\tools\winws-dpi-shield`，避免部分 Windows 驱动或脚本解析路径出错。

---

## 二、保姆级 5 步安装教程

### 第 1 步：下载项目并初始化配置

**方式 A（推荐，已装 Git）：**

```powershell
mkdir C:\tools -Force
cd C:\tools
git clone https://github.com/bianhongjun38/winws-dpi-shield.git
cd winws-dpi-shield
```

**方式 B（没装 Git）：**  
点击页面右上角绿色 **`Code`** → **`Download ZIP`**，解压到 `C:\tools\winws-dpi-shield`（确保里面直接能看到 `README.md`、`src`、`scripts` 等文件夹，不要多套一层目录）。

然后在该文件夹空白处 **Shift + 右键 → 在终端中打开**，运行初始化命令：

```powershell
powershell -ExecutionPolicy Bypass -File .\scripts\shield.ps1 init
```

这会自动帮你做两件事：
1. 生成本地配置文件 `config\watchdog.json` 和 `config\cf-pool.json`（已加入 `.gitignore`，不会泄漏你的节点信息）。
2. 检查 `bin\` 目录里还缺哪些第三方底层组件。

---

### 第 2 步：下载官方底层组件并放到指定目录

遵循 MIT 开源规范，本仓库**不内置**第三方编译程序，需要你自己从上游 GitHub Releases 下载并解压到 `bin\` 目录：

| 组件 | 是否必需 | 官方下载地址 | 需要提取的文件 | 放置位置 |
|---|---|---|---|---|
| **zapret2 (`winws2`)** | **推荐（新一代活跃维护引擎）** | [bol-van/zapret2 Releases](https://github.com/bol-van/zapret2/releases) | 下载最新 `zapret2-v*.zip`，提取 `binaries\windows-x86_64\` 全部文件（`winws2.exe`、`WinDivert.dll`、`WinDivert64.sys`、`cygwin1.dll` 等）及 `lua\` 目录下 `zapret-lib.lua`、`zapret-antidpi.lua` | `bin\zapret2\` 与 `bin\zapret2\lua\` |
| **zapret (`winws`)** | **推荐（稳定回退引擎，二选一或双备）** | [bol-van/zapret Releases](https://github.com/bol-van/zapret/releases) | 下载 `zapret-v72.13.zip`，打开 `binaries\windows-x86_64\`，提取 `winws.exe`、`WinDivert.dll`、`WinDivert64.sys` | `bin\zapret\` |
| **byedpi (`ciadpi`)** | 推荐（L7 正交双引擎备援） | [hufrea/byedpi Releases](https://github.com/hufrea/byedpi/releases) | 下载 Windows `x86_64` 压缩包，提取 `ciadpi.exe` | `bin\byedpi\` |
| **CloudflareSpeedTest** | 可选（仅 CF 方案用） | [XIU2/CloudflareSpeedTest Releases](https://github.com/XIU2/CloudflareSpeedTest/releases) | `cfst.exe` | `bin\cfst\` |

放好后，目录结构应该长这样（`zapret2` 与 `zapret` 可同时放置，看门狗优先运行 `winws2`，异常时自动无缝回退 `winws`）：

```text
C:\tools\winws-dpi-shield\bin\
├── zapret2\               （推荐：活跃维护 v2 引擎）
│   ├── winws2.exe
│   ├── WinDivert.dll
│   ├── WinDivert64.sys
│   ├── cygwin1.dll
│   └── lua\
│       ├── zapret-lib.lua
│       └── zapret-antidpi.lua
├── zapret\                （经典 v1 回退引擎）
│   ├── winws.exe
│   ├── WinDivert.dll
│   └── WinDivert64.sys
├── byedpi\
│   └── ciadpi.exe
└── cfst\                  （可选）
    └── cfst.exe
```

> **Windows 安全中心提示**：`winws.exe` / `WinDivert64.sys` 可能会被 Windows Defender 误报为 `HackTool` 并自动隔离。如果解压后文件突然消失，请在 **Windows 安全中心 → 病毒和威胁防护 → 保护历史记录** 中恢复，或先放回文件并尽快执行第 4 步的安装脚本（脚本会自动仅对 `winws.exe` 和 `*.sys` 添加窄排除）。

---

### 第 3 步：获取并填入你的节点信息（机场用户推荐方式 A）

#### 方式 A（最推荐，一条命令自动提取全部机场节点）

绝大多数同学用的是**机场订阅**，往往有几十个节点而且地址经常是域名。直接运行内置提取工具即可：

```powershell
# 自动扫描本机 Clash Verge Rev / Clash Party / Mihomo Party / FlClash / Clash for Windows 订阅文件
powershell -ExecutionPolicy Bypass -File .\scripts\shield.ps1 import
```

如果你的订阅 `.yaml` 或节点分享链接 `.txt`（支持 `vless://` / `trojan://` / `vmess://` / `ss://` / `anytls://` 及 Base64）放在自定义位置：

```powershell
powershell -ExecutionPolicy Bypass -File .\scripts\shield.ps1 import -ProfilePath "C:\路径\你的订阅.yaml"
```

**它会自动帮你完成以下全部操作**：
1. 列出所有解析到的 **TCP 节点**（自动跳过 `Hysteria2` / `TUIC` 等纯 UDP 节点并给出提示）；
2. 通过加密 DoH（防校园网 DNS 污染，失败自动回退系统 DNS）把节点域名批量解析为 **IPv4 地址**；
3. 将你选定（或自动推荐最佳 TLS）的节点写入 `config\watchdog.json` 的 `primary_target` 作为健康探活目标；
4. 把订阅里的**全部 TCP 节点 IP 与端口**写入本地 `config\airport-ips.txt`（已加入 `.gitignore`），并开启 `extra_ipset`——这样你在 Clash 里随便切换香港 / 日本 / 新加坡 / 美国节点，底层 `winws` 都会同时保护！

> **进阶提示**：加 `-Auto` 参数可全程免交互，自动选择最新订阅和排名最高的 TLS 节点。

#### 方式 B（手动 30 秒查看并填写）

如果你更喜欢手动填写，或只用单个节点：

1. **去哪找自己的节点信息？**
   - **Clash Verge Rev / Clash Party / Mihomo Party**：左侧 **订阅 / 配置** → 右键你正在使用的订阅 → **编辑文件 / 打开文件** → 搜索 `proxies:`，就能看到每个节点的 `server`、`port` 和 `sni`（或 `servername`）。
   - **v2rayN**：主界面双击或选中节点按回车，弹窗里直接显示 **地址（Address）**、**端口（Port）**、**SNI**。
2. **如果 `server` 是域名不是 IP**：运行内置小工具安全解析为 IPv4（防 DNS 污染）：
   ```powershell
   python src\extract_nodes.py --resolve 你的节点域名
   ```
   （也可以用 `nslookup 你的节点域名`。）
3. **打开 `config\watchdog.json`，修改 `primary_target` 下的 3 个字段**：

```json
{
  "primary_target": {
    "name": "RELAY",
    "host": "203.0.113.10",        // ← 改成你节点的真实 IPv4 地址（不能留 203.0.113.10！）
    "port": 38443,                 // ← 改成你节点的真实端口（如 443 / 38443）
    "sni": "learn.microsoft.com",  // ← 改成你节点配置里的 sni / servername
    "expected_cert_sha256": ""     // ← 不懂就留空 ""
  },
  "secondary_target": {
    "enabled": false               // ← 只有一个主节点时保持 false
  },
  "extra_ipset": {
    "enabled": false,              // ← 用方式 A 自动导入机场多节点后会自动变为 true
    "ports": [],
    "ips_file": "./airport-ips.txt",
    "strategy": ""
  },
  "cloudflare": {
    "enabled": true                // ← 不用 Cloudflare 备用端口方案可改为 false
  },
  "byedpi": {
    "enabled": true,               // ← 没下载 ciadpi.exe 就改成 false
    "listen_host": "127.0.0.1",
    "listen_port": 13100,
    "args": ["-K", "tls", "-r", "1+s"]
  }
}
```

> **重要**：保存文件后确保 `host` **不再是**示例占位符 `203.0.113.10`，否则第 4 步安装脚本会主动拦截提醒你修改。

---

### 第 4 步：自检测试 & 一键安装开机自启

#### 4.1 先做自检（普通 PowerShell 即可）

```powershell
powershell -ExecutionPolicy Bypass -File .\scripts\shield.ps1 test
```

看到类似下面的输出就说明配置和路径都对了：
- `config file : config\watchdog.json`
- `bin\zapret\winws.exe : OK`
- `winws cmd : ...`（打印出解析好的完整命令）
- 末尾的 `[probe]` 在**安装启动前**如果显示 `SYN_TIMEOUT` 或 `TLS_FAIL` 属于正常现象，因为 `winws` 还没开始接管流量。

#### 4.2 一键安装开机自启（需要管理员 PowerShell）

右键开始菜单 → **终端(管理员) / PowerShell(管理员)**，执行：

```powershell
cd C:\tools\winws-dpi-shield
powershell -ExecutionPolicy Bypass -File .\scripts\shield.ps1 install
```

这个命令会自动完成：
1. 停止旧进程与旧任务；
2. 仅针对 `winws.exe` 和 `*.sys` 添加 Windows Defender 窄排除；
3. 锁定 `bin\` 目录和 `src\watchdog.py` 的 NTFS 权限（防止普通权限篡改提权）；
4. 注册并立刻启动开机自启计划任务 `WinwsDpiShield-Watchdog`。

**进阶可选参数**（大多数普通用户不用加）：
- `-WithBridge`：同时注册 Cloudflare 备用端口本地透明桥（监听 `127.0.0.1:18880`，需先按 [`docs/CLOUDFLARE_SETUP.md`](docs/CLOUDFLARE_SETUP.md) 配置）。
- `-WithDoH`：同时开启 Windows 11 系统级加密 DNS（防 DNS 污染；有线网卡可加 `-InterfaceAlias "以太网"`）。

#### 4.3 确认启动成功

```powershell
powershell -ExecutionPolicy Bypass -File .\scripts\shield.ps1 status
```

看到以下 4 项就代表大功告成：
1. `WinwsDpiShield-Watchdog : Running`
2. `winws : running (PID: 数字)`
3. `WinDivert Driver : STATE : 4 RUNNING`
4. `logs\watchdog.log` 最新几行出现 `OK` 或 `OK(OK+ByeDPI)`

---

### 第 5 步：在 Clash / mihomo 中使用

- **90% 的用户不需要改任何 Clash 配置**：回到 Clash Verge / mihomo 客户端，点击节点测速，原本全红 `Timeout` 的主节点应该已经恢复绿色可用。
- **以后换了节点 IP / 端口怎么办？** 直接修改 `config\watchdog.json` 并保存，看门狗会在下一轮检查（默认 60 秒内）**自动检测变化并热重启 `winws` / `ciadpi`**，不用重新安装。
- **（可选）启用双引擎自动兜底**：如果你也放了 `ciadpi.exe`，可以在 Clash / mihomo 配置里参考 [`config/mihomo-dual-engine.example.yaml`](config/mihomo-dual-engine.example.yaml) 增加一个本地 SOCKS5 节点并挂上 `dialer-proxy`：

```yaml
proxies:
  - name: "BYEDPI-SOCKS"
    type: socks5
    server: 127.0.0.1
    port: 13100

  - name: "Relay-ByeDPI"
    type: anytls # 保持和你主节点类型一致
    server: 203.0.113.10
    port: 38443
    # ... 其余密码、sni 等参数与主节点一致 ...
    dialer-proxy: "BYEDPI-SOCKS"
```

---

## 三、日常管理与彻底卸载

在项目根目录 `C:\tools\winws-dpi-shield` 打开 PowerShell 使用：

```powershell
# 1. 重新导入或更新机场订阅节点 IP（机场换 IP 后执行，看门狗会自动热重载）
powershell -ExecutionPolicy Bypass -File .\scripts\shield.ps1 import

# 2. 查看运行状态（计划任务 / 进程 / 驱动 / 最近 10 行日志）
powershell -ExecutionPolicy Bypass -File .\scripts\shield.ps1 status

# 3. 手动自检并立即对目标探活一次
powershell -ExecutionPolicy Bypass -File .\scripts\shield.ps1 test

# 4. 实时滚动查看看门狗日志（按 Ctrl+C 退出查看）
Get-Content .\logs\watchdog.log -Tail 30 -Wait

# 5. 彻底卸载（管理员运行：停任务、停驱动、并自动还原 bin\ 目录权限）
powershell -ExecutionPolicy Bypass -File .\scripts\shield.ps1 uninstall
```

> **提示**：卸载后如果想重新安装，只需重新运行 `.\scripts\shield.ps1 install` 即可。

---

## 四、常见问题排错（FAQ）

<details>
<summary><b>1. 安装时提示 <code>still uses example placeholder (203.0.113.10)</code>？</b></summary>
<p>说明你还没修改 <code>config\watchdog.json</code> 里的示例 IP。请按<a href="#第-3-步填写你的节点信息只需改-3-个字段">第 3 步</a>把 <code>primary_target.host</code> 改成你自己的服务器真实 IPv4 地址后再运行安装。</p>
</details>

<details>
<summary><b>2. 运行 <code>shield.ps1 test</code> 提示 <code>winws.exe : MISSING</code> 或文件自动消失？</b></summary>
<p>先确认文件放对了位置（<code>bin\zapret\winws.exe</code>，不要多套一层 <code>windows-x86_64</code> 目录）。如果刚解压就消失，多半被 Windows Defender 隔离了：去 <b>Windows 安全中心 → 保护历史记录</b> 恢复，并立刻在管理员终端运行 <code>.\scripts\shield.ps1 install</code> 添加窄排除。</p>
</details>

<details>
<summary><b>3. 日志里一直显示 <code>SYN_TIMEOUT(cooldown, rotation frozen)</code> 怎么办？</b></summary>
<p>这是<b>正常保护机制</b>，说明你的校园网暂时把这个服务器 IP 关进了约 25 分钟的冷却黑名单。看门狗此时会故意冻结策略切换并每 120 秒低频探活一次，防止你反复换策略再次触发拉黑。<b>不要狂点测速或频繁重启</b>，耐心等解封即可自动恢复。</p>
</details>

<details>
<summary><b>4. 我的 Clash 节点填的是域名而不是 IP，<code>host</code> 怎么填？</b></summary>
<p>推荐直接运行 <code>.\scripts\shield.ps1 import</code> 自动解析全部节点；如果只想查单个域名，运行 <code>python src\extract_nodes.py --resolve 你的节点域名</code>（优先走加密 DoH，防 DNS 污染），取返回的 IPv4 地址填入 <code>primary_target.host</code>，原域名填入 <code>primary_target.sni</code>。</p>
</details>

<details>
<summary><b>5. 机场订阅里哪些节点适合本工具？</b></summary>
<p><code>VLESS</code> / <code>Trojan</code> / <code>AnyTLS</code> / <code>VMess</code> / <code>Shadowsocks</code> 等 <b>TCP 协议节点</b>均受保护；而 <code>Hysteria2</code> / <code>TUIC</code> 属于纯 UDP 协议，在封禁非 53 UDP 的校园网中无法靠 TCP <code>winws</code> 解封，导入工具会自动跳过并提示，请在 Clash 中切换为 TCP 节点使用。</p>
</details>

<details>
<summary><b>6. 安装后无法修改或删除 <code>bin\</code> 里的文件，提示拒绝访问？</b></summary>
<p>这是正常的安全加固效果：因为看门狗以 <code>SYSTEM</code> 权限开机自启，安装脚本锁定了 NTFS 写入权限以防本地提权。需要升级二进制或删除文件夹时，请先用管理员 PowerShell 运行 <code>.\scripts\shield.ps1 uninstall</code>，脚本会自动帮你 <code>/reset</code> 恢复默认权限。</p>
</details>

<details>
<summary><b>7. 直连 443 仍被彻底掐断，或下载大文件卡死在 27 KB？</b></summary>
<p>可以启用 Cloudflare 备用 HTTP 端口透明桥接方案（方案 2A），按 <a href="docs/CLOUDFLARE_SETUP.md"><code>docs/CLOUDFLARE_SETUP.md</code></a> 配置好域名后，运行 <code>python src\update_cf_pool.py</code> 与 <code>python src\crlf_bridge.py --test</code> 自检，再用 <code>.\scripts\shield.ps1 install -WithBridge</code> 一键启动。</p>
</details>

---

## 五、实测效果与进阶资料

> 以下数据来自连续多日生产环境日志（共 **30,586 行**），对比传统盲轮换（Pre-v3）与本项目防毒化状态机（Watchdog v3）：

| 核心指标 | 优化前基线 | `winws-dpi-shield` 实测 |
|---|---|---|
| **策略误轮换次数** | `1,255 次` | **`0 次`** |
| **稳态连续可用率** | `~87.8%` | **`99.53% – 100.0%`**（Day 4 全天 `1,432 / 1,432` 在线） |
| **中转 TLS 握手 & 吞吐** | 握手被掐断 | **`0.18–0.20s` / `43.4 Mbps`**（`50 MB / 9.217s`） |
| **备用端口单流下行** | `0 B` 或卡死于 `27,740 B` | **`501,320 B / 0.56s`** |

<details>
<summary><b>展开查看遥测图表、系统架构图与状态机图</b></summary>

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
│   ├── install-watchdog-task.ps1         # SYSTEM 看门狗 + ACL 加固安装
│   ├── install-bridge-task.ps1           # CRLF 桥接自启任务安装
│   ├── configure-doh.ps1                 # Windows 11 系统级 DoH 配置
│   └── generate_charts.py                # 遥测图表生成脚本
├── src/
│   ├── extract_nodes.py                  # 零依赖机场订阅/Clash 节点提取与 DoH 解析工具
│   ├── watchdog.py                       # Watchdog v4 双引擎核心（winws2+winws 自动回退/可读性容错/热重载/状态快照）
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
- 版本更新日志：[`CHANGELOG.md`](CHANGELOG.md)

---

## 六、开源协议与合规声明

- 本项目基于 [**MIT License**](LICENSE) 开源。
- **合规声明**：本项目仅用于网络协议研究、DPI 边界兼容性测试与个人自有服务器链路诊断，请严格遵守所在地区法律法规及校园网管理规定，勿用于任何未经授权的网络行为。
