# 系统技术白皮书：四层混合封控对抗、状态毒化模型与多引擎突破设计

> 本文档完整沉淀 `winws-dpi-shield` 背后的网络对抗逆向测绘方法、多引擎协同设计原理、6 日生产遥测复盘以及工程踩坑清单。所有实例 IP、域名及凭据均已作标准化脱敏处理。

---

## 1. 对抗环境模型：四层混合封控与动态毒化

经过跨时段单点对照、全量 ASN 段抽样与对端反向连通性（Vantage）验证，典型严格受限网络出口（IPv4-only，无全局 IPv6 `::/0` 路由）呈现出四层联动封控特征：

| 层级 | 封控行为 | 观测判据 | 应对组件 |
|---|---|---|---|
| **① DNS 层** | UDP/53 网关劫持；封杀外网明文 DNS 与 TCP/53；污染域返回跨域串号伪池 IP | 不存在子域亦返回伪池 A 记录；阿里/114/百度可达 UDP DNS 返回同池假地址 | Windows 11 系统级 DoH（`configure-doh.ps1`）+ 代理端 `fake-ip` DoH |
| **② IP / ASN 层** | L3/L4 边界按目的 IP、`/24` 或威胁情报 ASN 表静默丢弃 SYN（无 RST / 无 ICMP） | `tracert` 止于网关后第一跳，对端服务器从第三方网络探测全端口 `TCP_OPEN` | 迁移至未被整段拉黑的边缘（如 Cloudflare 备用端口 / 动态轮换入口） |
| **③ TLS 信誉层** | 对共享 NAT/代理 IP 实施 TCP 放行但掐死 `ClientHello`，且存在 `STRICT` ↔ `LOOSE` 分钟~小时级两态翻转 | `curl` 完成三次握手后在 TLS 握手阶段 6s 超时；不同时段裸连结果截然不同 | `winws` P5（`syndata,fake+badseq`）+ `byedpi`（`-r 1+s`）+ `dpi_phase_monitor.py` |
| **④ 协议与传输层** | 非 53 UDP 大面积丢弃；ICMP 海外全丢；边界具备 **IP 分片重组能力** | `MTU 576/100` 强制 IP 分片全败；QUIC/Hysteria2 及国内 DoQ `:853` 均无回包 | 放弃 UDP/分片路线，全面收敛至 TCP 多引擎解同步与 HTTP/XHTTP 隧道 |

### 1.1 Cloudflare 数据面精准机制地图

通过剥离标准 HTTP 请求头与 TLS ClientHello 的载荷对照实验，确认边界设备对 Cloudflare 流量并非“内容盲流杀”，而是高度精确的签名状态机：

1. **SYN 端口面**：`443/2053/2083/2087/2096/80/8080` 全死；**官方段 HTTP 备用五端口（`2052/2082/2086/8880/2095`）大面积放行**（~0.2s 握手）。
2. **双签名击杀**：仅精确击杀流起始处的**标准 HTTP 请求行**（如 `GET /`）与 **TLS `ClientHello`**；向 `:8880` 发送垃圾字节可直达 CF（返回 `HTTP 400`），`POST` 二进制 Body 全程放行。
3. **Host 情报黑名单**：提取 `Host` 头比对代理情报库（公开优选域名被杀，未入库自持域名与常规无辜域名放行）。
4. **WebSocket 特判**：仅豁免 `Host: cloudflare.com` 的 `Upgrade: websocket`，其余全部击杀——因此放弃 WS，改用 `VLESS + XHTTP (mode: packet-up)`。
5. **下行截断墙**：即使绕过流起始请求行，明文 HTTP 大文件下行仍会在 **27,740 B** 处被截断，需叠加 `winws`（`syndata,fake+badseq`）破坏流中后段 DPI 状态追踪。

### 1.2 核心机制：状态毒化反馈环（Poisoning Loop）

- **触发条件**：仅当一条连接发送了**被 DPI 击杀的载荷**时，中间盒将 `(源IP, 目的IP)` 升级为 **≥25 分钟的 SYN 黑名单**。
- **豁免条件**：纯 TCP 三次握手探测（SYN → SYN-ACK → FIN/RST，无应用数据）以及被成功放行的流量**均不触发毒化**。
- **工程启示**：看门狗绝对不能在 `SYN_TIMEOUT` 期间盲目轮换策略，也不能在策略池中保留无 `syndata` 的高毒化风险策略。

---

## 2. 多引擎策略设计与矩阵淘汰复盘

### 2.1 `winws` 策略矩阵对照实测

对受 TLS 信誉拦截的 38443 端口中转节点进行多组对比实测：

| 策略编号 | `winws` 核心参数 | 握手结果 | 复盘结论 |
|---|---|---|---|
| **P1** | `--dpi-desync=multisplit --dpi-desync-split-pos=1,midsld` | 初测 `0.225s` 通过，8 分钟后失效 | DPI 特征库快速学会，且无 `syndata` 易触发毒化 → **淘汰** |
| **P2** | `--dpi-desync=fake,multisplit --dpi-desync-split-pos=1,midsld --dpi-desync-fooling=badseq,md5sig` | 初测 `0.226s` 通过，复测 `appconnect=0` | 同 P1，被动态学习失效 → **淘汰** |
| **P3** | `--dpi-desync=fake,multidisorder --dpi-desync-split-pos=1,midsld --dpi-desync-fooling=badseq` | 全程失败 | 对该类型 DPI 无效 → **淘汰** |
| **P4** | `--dpi-desync=fake --dpi-desync-ttl=4 --dpi-desync-repeats=3` | 全程失败 | TTL 诱饵跳数不适配或被边界重组 → **淘汰** |
| **Candidate-A** | `syndata,fake,multisplit` + `rnd,rndsni,dupsid,padencap` | 对新连接失败率显著升高 | 过度复杂的 TLS 修饰反而引发新连接异常 → **撤回** |
| **P5（生产主力）** | `--dpi-desync=syndata,fake --dpi-desync-fooling=badseq` | **连续 5/5 稳定通过（0.18–0.20s）；端到端 43.4 Mbps** | 握手阶段 `syndata` 扰乱状态机 + `badseq` 诱饵，**SNI 无关**（4 种 SNI 测得 `178–198 ms`） |

### 2.2 `byedpi` 正交向量补充

- `winws` 无法在 TLS Record 内部切分载荷；`ciadpi.exe`（`byedpi v0.17.3`）以用户态 SOCKS5 代理形式提供 `-r / --tlsrec`（TLS Record 层切分）与 `-s 1+s`（SNI 偏移切分），作为**免内核驱动**的正交冗余通道。
- `GoodbyeDPI 0.2.2` 因端口硬编码锁定 `80/443`，无法覆盖 `38443`/`8880` 等端口，已明确排除。

---

## 3. Watchdog v3 生产遥测复盘

基于连续运行跨度 22 天（`30,586` 行记录）的生产看门狗日志统计：

- **Pre-v3（24,212 行）**：10 策略循环池且无 `SYN_TIMEOUT` 感知。统计得 `OK=18,691`、`FAIL=2,595`，策略轮换高达 **1,255 次**——大量轮换发生在目标 IP 处于黑名单冷却期时，引发反复二次自毒化。
- **Watchdog v3（6,374 行，连续 6 日观测）**：
  - Day 1（局部时段）：HK+ByeDPI `404` / HK_OK `1` / SYN_TO `8` / TLS_FAIL `0` / **ROTATE `0`**
  - Day 2：HK+ByeDPI `1,044` / HK_OK `8` / SYN_TO `178` / TLS_FAIL `1` / **ROTATE `0`**
  - Day 3：HK+ByeDPI `1,414` / HK_OK `6` / SYN_TO `5` / TLS_FAIL `0` / **ROTATE `0`**（可用率 **99.65%**）
  - Day 4：HK+ByeDPI `1,426` / HK_OK `6` / SYN_TO `0` / TLS_FAIL `0` / **ROTATE `0`**（可用率 **100.00%**）
  - Day 5：HK+ByeDPI `1,426` / HK_OK `1` / SYN_TO `1` / TLS_FAIL `4` / **ROTATE `0`**（可用率 **99.65%**）
  - Day 6（局部时段）：HK+ByeDPI `424` / HK_OK `3` / SYN_TO `1` / TLS_FAIL `1` / **ROTATE `0`**（可用率 **99.53%**）

**核心工程结论**：将“IP 冷却”与“策略失效”解耦后，连续 6 天累计 **0 次策略误轮换**，单次偶发 `TLS_FAIL` 或短时 `SYN_TIMEOUT` 均在 60s–120s 内自动愈合。

---

## 4. 工程踩坑与测试纪律清单

1. **一 IP 一发防毒化纪律**：探测 Cloudflare 边缘的数据面时，纯 SYN 握手可重复，但一旦发送会被击杀的数据载荷便会毒化 `(src, dst)` ≥25 分钟；必须使用带熔断的池化轮换器（`crlf_bridge.py` / `update_cf_pool.py`）。
2. **`curl --noproxy '*'` 与 `-x` 互斥陷阱**：两者同用会导致 `--noproxy '*'` 覆盖代理设置直接裸连，造成假阳性/假阴性误判；测代理链时应清空 `HTTP_PROXY`/`HTTPS_PROXY`/`ALL_PROXY` 并仅保留 `-x`。
3. **PowerShell 5.1 编码与 BOM**：PS 5.1 读取无 BOM 的 UTF-8 `.ps1` 会将中文字符解析损坏；本仓库所有 `.ps1` 均强制以 **UTF-8 with BOM** 保存。
4. **Windows `\r\n` 换行符污染**：Python 默认按系统换行写文本列表，若被 Bash `while read` 读取喂给 `--resolve` 等参数会触发 `curl rc=49` 格式错误；落盘必须显式指定 `newline='\n'`。
5. **SOCKS5 协议探活前提**：对 `ciadpi.exe` 探活时必须先完成 `\x05\x01\x00` + `CONNECT` 握手再发起 TLS 包装，直接向 SOCKS5 端口发送 raw `ClientHello` 会 100% 假阴性。
6. **`CloudflareST` 禁止 `-httping`**：优选测试务必使用纯 TCPing（`-tp 8880 -dd`），避免触发 Cloudflare 边缘风控封禁探测 IP。
