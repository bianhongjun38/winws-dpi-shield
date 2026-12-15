# -*- coding: utf-8 -*-
"""
generate_charts.py -- Generate high-DPI telemetry and strategy benchmark charts for README/docs.
"""
import os
import warnings
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ASSETS_DIR = os.path.join(REPO_ROOT, "docs", "assets")

plt.rcParams["font.sans-serif"] = ["Microsoft YaHei", "SimHei", "DejaVu Sans"]
plt.rcParams["axes.unicode_minus"] = False


def make_watchdog_telemetry_chart():
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(13.5, 5.2), dpi=220)
    fig.patch.set_facecolor("#0b1120")

    for ax in (ax1, ax2):
        ax.set_facecolor("#0f172a")
        ax.tick_params(colors="#cbd5e1", labelsize=10)
        for sp in ("top", "right"):
            ax.spines[sp].set_visible(False)
        for sp in ("bottom", "left"):
            ax.spines[sp].set_color("#334155")

    # Left subplot: Pre-v3 vs Watchdog v3
    categories = ["可用率 (%)", "策略误轮换次数\n(对数缩放展示)"]
    x = np.arange(len(categories))
    width = 0.32

    # Subplot 1 using twin axis for clear dual-unit visual
    ax1_r = ax1.twinx()
    ax1_r.spines["top"].set_visible(False)
    ax1_r.spines["left"].set_visible(False)
    ax1_r.spines["bottom"].set_color("#334155")
    ax1_r.spines["right"].set_color("#334155")
    ax1_r.tick_params(colors="#cbd5e1", labelsize=10)

    b1 = ax1.bar([0 - width / 2], [87.8], width, color="#ef4444", alpha=0.88, label="Pre-v3 (24,212 轮)")
    b2 = ax1.bar([0 + width / 2], [99.6], width, color="#10b981", alpha=0.92, label="Watchdog v3 稳态 (Day 3–6)")
    b3 = ax1_r.bar([1 - width / 2], [1255], width, color="#f97316", alpha=0.85, label="Pre-v3 盲轮换次数")
    b4 = ax1_r.bar([1 + width / 2], [0], width, color="#38bdf8", alpha=0.92, label="v3 误轮换次数")

    ax1.set_xticks([0, 1])
    ax1.set_xticklabels(["平均探活可用率", "累计策略轮换次数"], fontsize=11, color="#e2e8f0", fontweight="bold")
    ax1.set_ylabel("可用率 (%)", color="#34d399", fontsize=11, fontweight="bold")
    ax1_r.set_ylabel("策略轮换次数 (次)", color="#fb923c", fontsize=11, fontweight="bold")
    ax1.set_ylim(0, 115)
    ax1_r.set_ylim(0, 1450)
    ax1.grid(axis="y", color="#1e293b", linestyle="--", alpha=0.7)
    ax1.set_title("(a) Watchdog 演进前后稳定性与防毒化对比", color="#f8fafc", fontsize=13, fontweight="bold", pad=12)

    ax1.text(0 - width / 2, 87.8 + 2.5, "87.8%", ha="center", color="#fca5a5", fontweight="bold", fontsize=10.5)
    ax1.text(0 + width / 2, 99.6 + 2.5, "99.6%", ha="center", color="#6ee7b7", fontweight="bold", fontsize=10.5)
    ax1_r.text(1 - width / 2, 1255 + 35, "1,255 次", ha="center", color="#fdba74", fontweight="bold", fontsize=10.5)
    ax1_r.text(1 + width / 2, 45, "0 次", ha="center", color="#7dd3fc", fontweight="bold", fontsize=11)

    handles1, labels1 = ax1.get_legend_handles_labels()
    handles2, labels2 = ax1_r.get_legend_handles_labels()
    ax1.legend(handles1 + handles2, labels1 + labels2, loc="upper left", fontsize=8.5, facecolor="#0b1120", edgecolor="#334155", labelcolor="#e2e8f0")

    # Right subplot: 6-day telemetry in Watchdog v3
    days = ["Day 1\n(局部时段)", "Day 2", "Day 3", "Day 4", "Day 5", "Day 6\n(局部时段)"]
    ok_counts = [405, 1052, 1420, 1432, 1427, 427]
    syn_to = [8, 178, 5, 0, 1, 1]
    tls_fail = [0, 1, 0, 0, 4, 1]
    totals = [o + s + t for o, s, t in zip(ok_counts, syn_to, tls_fail)]
    rates = [o / tot * 100 for o, tot in zip(ok_counts, totals)]

    xi = np.arange(len(days))
    ax2.bar(xi, ok_counts, width=0.52, color="#10b981", alpha=0.88, label="探活通过 (OK / OK+ByeDPI)")
    ax2.bar(xi, syn_to, bottom=ok_counts, width=0.52, color="#f59e0b", alpha=0.9, label="SYN 冷却等待 (冻结轮换)")
    ax2.bar(xi, tls_fail, bottom=np.array(ok_counts) + np.array(syn_to), width=0.52, color="#ef4444", alpha=0.9, label="TLS 单次失败 (<3 未轮换)")

    ax2_r = ax2.twinx()
    ax2_r.spines["top"].set_visible(False)
    ax2_r.spines["left"].set_visible(False)
    ax2_r.spines["bottom"].set_color("#334155")
    ax2_r.spines["right"].set_color("#334155")
    ax2_r.tick_params(colors="#38bdf8", labelsize=10)
    ax2_r.plot(xi, rates, color="#38bdf8", marker="o", linewidth=2.4, markersize=6, label="日可用率 (%)")
    ax2_r.set_ylim(75, 104)
    ax2_r.set_ylabel("主链路可用率 (%)", color="#38bdf8", fontsize=11, fontweight="bold")

    for i, r in enumerate(rates):
        ax2_r.text(i, r + 1.1, f"{r:.2f}%", ha="center", color="#7dd3fc", fontsize=9.2, fontweight="bold")

    ax2.set_xticks(xi)
    ax2.set_xticklabels(days, fontsize=9.8, color="#e2e8f0")
    ax2.set_ylabel("探活采样次数 (每 60s/120s)", color="#cbd5e1", fontsize=11, fontweight="bold")
    ax2.set_ylim(0, 1750)
    ax2.grid(axis="y", color="#1e293b", linestyle="--", alpha=0.7)
    ax2.set_title("(b) Watchdog v3 连续 6 日遥测 (6,374 行日志 · 0 轮换)", color="#f8fafc", fontsize=13, fontweight="bold", pad=12)

    h1, l1 = ax2.get_legend_handles_labels()
    h2, l2 = ax2_r.get_legend_handles_labels()
    ax2.legend(h1 + h2, l1 + l2, loc="upper right", fontsize=8.3, facecolor="#0b1120", edgecolor="#334155", labelcolor="#e2e8f0")

    plt.tight_layout(pad=2.0)
    out = os.path.join(ASSETS_DIR, "watchdog-telemetry.png")
    plt.savefig(out, dpi=220, facecolor=fig.get_facecolor())
    plt.close(fig)
    print("Saved:", out)


def make_strategy_benchmark_chart():
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(13.5, 5.2), dpi=220)
    fig.patch.set_facecolor("#0b1120")

    for ax in (ax1, ax2):
        ax.set_facecolor("#0f172a")
        ax.tick_params(colors="#cbd5e1", labelsize=10)
        for sp in ("top", "right"):
            ax.spines[sp].set_visible(False)
        for sp in ("bottom", "left"):
            ax.spines[sp].set_color("#334155")

    # Left: Strategy matrix & P5 SNI invariance
    labels = [
        "P3 multidisorder",
        "P4 fake ttl=4",
        "Candidate-A\n(新连接失败)",
        "P1 multisplit\n(8min 被学死)",
        "P2 fake+multisplit\n(8min 被学死)",
        "P5 (www.baidu.com SNI)",
        "P5 (无 SNI 直连)",
        "P5 (learn.microsoft.com)",
        "P5 (www.bing.com SNI)",
    ]
    # Use 0 for failed strategies, actual ms for passing P5 variants
    latencies = [0, 0, 0, 225, 226, 198, 190, 182, 178]
    colors = ["#ef4444", "#ef4444", "#ef4444", "#f59e0b", "#f59e0b", "#10b981", "#10b981", "#10b981", "#34d399"]
    notes = ["FAIL", "FAIL", "撤回", "初通→失效", "初通→失效", "198 ms (长期稳态)", "190 ms (SNI无关)", "182 ms (生产默认)", "178 ms (5/5 稳定)"]

    y = np.arange(len(labels))
    ax1.barh(y, latencies, height=0.58, color=colors, alpha=0.9)
    for i, (val, note) in enumerate(zip(latencies, notes)):
        ax1.text(val + 6, i, note, va="center", color="#e2e8f0", fontsize=9.2, fontweight="bold")

    ax1.set_yticks(y)
    ax1.set_yticklabels(labels, fontsize=9.5, color="#e2e8f0")
    ax1.set_xlim(0, 325)
    ax1.set_xlabel("TLS 握手耗时 appconnect (ms，0 表示失败)", color="#cbd5e1", fontsize=10.5, fontweight="bold")
    ax1.grid(axis="x", color="#1e293b", linestyle="--", alpha=0.7)
    ax1.set_title("(a) winws 策略矩阵淘汰与 P5 SNI 无关性实测", color="#f8fafc", fontsize=12.5, fontweight="bold", pad=12)

    # Right: CF :8880 27,740B wall shatter
    stages = ["裸 HTTP 请求\n(无桥接/无 winws)", "仅前导 CRLF\n(遭遇 DPI 截断墙)", "CRLF + winws P5\n(击碎截断墙)"]
    bytes_kb = [0.0, 27.74, 501.32]
    bar_colors = ["#ef4444", "#f59e0b", "#22d3ee"]
    bars = ax2.bar(stages, bytes_kb, width=0.48, color=bar_colors, alpha=0.92)
    ax2.axhline(27.74, color="#f59e0b", linestyle="--", linewidth=1.4, alpha=0.8)
    ax2.text(0.45, 42, "DPI 下行截断阈值 ≈ 27.74 KB", color="#fbbf24", fontsize=9.5, fontweight="bold")

    annots = ["0 B\n(首包即杀 + 毒化)", "27,740 B\n(固定截断)", "501,320 B\n(0.56s · HTTP 200 OK)"]
    for bar, val, txt in zip(bars, bytes_kb, annots):
        ax2.text(bar.get_x() + bar.get_width() / 2, val + 15, txt, ha="center", va="bottom", color="#f8fafc", fontsize=9.8, fontweight="bold")

    ax2.set_ylim(0, 610)
    ax2.set_ylabel("单条 TCP 流成功接收字节数 (KB)", color="#cbd5e1", fontsize=10.5, fontweight="bold")
    ax2.grid(axis="y", color="#1e293b", linestyle="--", alpha=0.7)
    ax2.set_title("(b) Cloudflare :8880 27,740 B 下行截断墙突破实测", color="#f8fafc", fontsize=12.5, fontweight="bold", pad=12)

    plt.tight_layout(pad=2.0)
    out = os.path.join(ASSETS_DIR, "strategy-benchmark.png")
    plt.savefig(out, dpi=220, facecolor=fig.get_facecolor())
    plt.close(fig)
    print("Saved:", out)


if __name__ == "__main__":
    os.makedirs(ASSETS_DIR, exist_ok=True)
    with warnings.catch_warnings(record=True) as w:
        warnings.simplefilter("always")
        make_watchdog_telemetry_chart()
        make_strategy_benchmark_chart()
        for item in w:
            print("WARN:", item.message)
