# 第三方依赖二进制放置说明

本仓库遵循 MIT 开源规范，**不包含**任何第三方编译二进制文件或内核驱动。部署前请从上游官方仓库下载并按以下目录结构放置：

```text
bin/
├── zapret/
│   ├── winws.exe
│   ├── WinDivert.dll
│   └── WinDivert64.sys
├── byedpi/
│   └── ciadpi.exe
└── cfst/                 # 可选：用于自动扫描低延迟 Cloudflare 边缘 IP
    └── cfst.exe
```

## 上游官方来源

1. **zapret (`winws.exe` + `WinDivert64.sys`)**
   - 仓库：<https://github.com/bol-van/zapret/releases>
   - 下载最新的 `zapret-v*.zip`，解压 `binaries/windows-x86_64/` 下的 `winws.exe`、`WinDivert.dll`、`WinDivert64.sys` 至 `bin/zapret/`。
   - 提示：Windows Defender 可能将打包文件识别为 HackTool，建议先运行 `scripts/install-watchdog-task.ps1` 自动配置二进制级窄排除。

2. **byedpi (`ciadpi.exe`)**
   - 仓库：<https://github.com/hufrea/byedpi/releases>
   - 下载 Windows `x86_64` 版本压缩包，提取 `ciadpi.exe` 至 `bin/byedpi/`。

3. **CloudflareSpeedTest (`cfst.exe`，可选)**
   - 仓库：<https://github.com/XIU2/CloudflareSpeedTest/releases>
   - 仅使用安全 TCPing 模式（`-tp 8880 -dd`），避免触发远端下载风控或本地状态毒化。
