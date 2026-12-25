# 第三方依赖二进制放置说明

本仓库遵循 MIT 开源规范，**不包含**任何第三方编译二进制文件或内核驱动。部署前请从上游官方仓库下载并按以下目录结构放置：

```text
bin/
├── zapret2/              # 推荐（活跃维护，v1.3.0+ 默认优先）：zapret2 v1.0.9+
│   ├── winws2.exe
│   ├── WinDivert.dll
│   ├── WinDivert64.sys
│   ├── cygwin1.dll
│   └── lua/
│       ├── zapret-lib.lua
│       └── zapret-antidpi.lua
├── zapret/               # 备选 / 自动回退：zapret v72.13
│   ├── winws.exe
│   ├── WinDivert.dll
│   └── WinDivert64.sys
├── byedpi/               # 推荐（L7 正交备用）
│   └── ciadpi.exe
└── cfst/                 # 可选：用于自动扫描低延迟 Cloudflare 边缘 IP
    └── cfst.exe
```

## 上游官方来源

1. **zapret2 (`winws2.exe` + `lua/` + `WinDivert64.sys`) — 推荐主用**
   - 仓库：<https://github.com/bol-van/zapret2/releases>（持续活跃更新，支持出站单向拦截 `--wf-tcp-out`、默认跳过空 ACK `--wf-tcp-empty=0` 降低约 50% 下载 CPU 开销，以及 Lua 状态机解同步）
   - 下载最新的 `zapret2-v*.zip`，解压 `binaries/windows-x86_64/` 下的文件至 `bin/zapret2/`，并将 `lua/` 目录下的 `.lua` 脚本放入 `bin/zapret2/lua/`。

2. **zapret (`winws.exe` + `WinDivert64.sys`) — 稳定回退**
   - 仓库：<https://github.com/bol-van/zapret/releases>（v72.13 后进入维护态）
   - 下载 `zapret-v*.zip`，解压 `binaries/windows-x86_64/` 下的 `winws.exe`、`WinDivert.dll`、`WinDivert64.sys` 至 `bin/zapret/`。当 `engine` 为 `auto` 且检测到 `winws2` 缺失或异常退出时，看门狗会自动无缝回退至 `winws.exe`。

3. **byedpi (`ciadpi.exe`)**
   - 仓库：<https://github.com/hufrea/byedpi/releases>
   - 下载 Windows `x86_64` 版本压缩包，提取 `ciadpi.exe` 至 `bin/byedpi/`。

4. **CloudflareSpeedTest (`cfst.exe`，可选)**
   - 仓库：<https://github.com/XIU2/CloudflareSpeedTest/releases>
   - 仅使用安全 TCPing 模式（`-tp 8880 -dd`），避免触发远端下载风控或本地状态毒化。
