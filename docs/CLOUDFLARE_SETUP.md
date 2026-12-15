# Cloudflare 边缘方案 2A 接线手册（CRLF + VLESS XHTTP）

> 本方案专为“443/8443 TLS 封杀 + 备用 HTTP 五端口放行 + WebSocket 升级特判击杀”的严格边界网络设计。外层走纯明文 HTTP（前导 `\r\n` + `winws` P5 护航），内层由 `VLESS Encryption (mlkem768x25519plus)` 提供端到端后量子加密。

---

## 链路工作原理

```text
代理客户端 (VLESS + XHTTP packet-up, tls: false, alpn: [http/1.1])
  └─> 127.0.0.1:18880 (src/crlf_bridge.py)
        │  1. 首包前置注入 b"\r\n" (RFC 7230 §3.5 破 DPI 请求行锚点)
        │  2. 15s Sticky 挑选亚太低延迟 IP + 轮换 [8880, 2052, 2082, 2086, 2095]
        ▼
      winws.exe (Profile: --filter-tcp=8880,2052,2082,2086,2095 --ipset=cf-official-ranges.txt)
        │  3. syndata,fake+badseq 击碎 27,740 B DPI 下行截断墙
        ▼
      Cloudflare 边缘节点 (橙云代理 · SSL=Flexible · Always Use HTTPS=Off)
        │  4. Origin Rules 定向回源到后端非 80/443 放行端口
        ▼
      远端 Xray/sing-box 服务端 (VLESS XHTTP 入站)
```

---

## 第一步：Cloudflare Dashboard 配置

### 1. DNS 记录（区分灰云与橙云）

在您的自有域名（避免使用含代理圈敏感词根的域名）**DNS → Records** 中添加：

| 类型 | 名称 | 内容 | Proxy status | 用途 |
|---|---|---|---|---|
| `A` | `edge-a` | `<SERVER_A_IP>` | **Proxied（橙云）** | 走 CF 8880 明文 + XHTTP 隧道 |
| `A` | `direct` | `<SERVER_A_IP>` | **DNS Only（灰云）** | 可选保留的直连备用子域 |

### 2. Origin Rules（绕开后端 80 端口限制）

若后端 VPS 防火墙未开放 80 端口，进入 **Rules → Origin Rules → Create rule**：
- **Incoming requests match**：`Hostname equals edge-a.example.com`
- **Destination Port**：Override to `<BACKEND_HTTP_PORT>`（例如 `20000` 或 `44336`，与后端 Xray XHTTP 明文入站端口一致）
- 点击 **Deploy**。

### 3. SSL/TLS 关键防跳转设置（极重要）

1. **SSL/TLS → Overview**：
   - 将对应子域的加密模式设为 **Flexible**（因为本地桥接到 CF 与 CF 回源均为内层加密后的 HTTP 明文）。
   - 若全站其它域名需保持 Full，可在 **Rules → Configuration Rules** 中仅针对 `(http.host eq "edge-a.example.com")` 单独覆盖 SSL = `Flexible`，并关闭 `Automatic HTTPS Rewrites` 与 `Opportistic Encryption`。
2. **SSL/TLS → Edge Certificates**：
   - **Always Use HTTPS** 必须设置为 **Off（关闭）**。
   - *原因*：若开启此项，CF 边缘收到 `:8880` 明文请求后会直接返回 `301 https://...`，触发 `crlf_bridge.py` 熔断冷却并导致 XHTTP 握手失败。

---

## 第二步：本地端初始化与自检

```powershell
# 1. 生成亚太低延迟 CF 8880 IP 池（基于前导 CRLF /cdn-cgi/trace 探测）
python src\update_cf_pool.py --output config\cf-pool.json

# 2. 验证本地桥接器 CRLF 注入与边缘连通性（若看到 SELFTEST-OK colo=HKG/NRT... 即成功）
python src\crlf_bridge.py --pool config\cf-pool.json --test

# 3. 常驻启动（或运行 scripts\install-bridge-task.ps1 注册登录自启）
python src\crlf_bridge.py --pool config\cf-pool.json
```

---

## 第三步：代理客户端接入

参考 [`config/mihomo-dual-engine.example.yaml`](../config/mihomo-dual-engine.example.yaml) 中的 `CF-XHTTP-CRLF` 节点段：
- `server: 127.0.0.1`，`port: 18880`
- `network: xhttp`，`tls: false`，`alpn: [http/1.1]`
- `xhttp-opts.mode: packet-up`，`xhttp-opts.host: edge-a.example.com`
- 确保 `config/watchdog.json` 中 `"cloudflare": { "enabled": true }` 已启用，由 `winws` 为五端口流量护航破除 `27,740 B` 下行截断墙。
