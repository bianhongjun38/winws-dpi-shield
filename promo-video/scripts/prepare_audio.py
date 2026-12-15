# -*- coding: utf-8 -*-
"""
prepare_audio.py -- Generate Chinese TTS voiceover (edge-tts), procedural tech BGM,
UI SFX, and exact 30fps timeline.json for Remotion.
"""
import asyncio
import json
import math
import os
import subprocess
import wave
import numpy as np
import edge_tts

HERE = os.path.dirname(os.path.abspath(__file__))
PROJECT_ROOT = os.path.dirname(HERE)
AUDIO_DIR = os.path.join(PROJECT_ROOT, "public", "audio")
TIMELINE_PATH = os.path.join(PROJECT_ROOT, "src", "timeline.json")

FPS = 30
VOICE = "zh-CN-YunyangNeural"
RATE = "+12%"

ACTS = [
    {
        "id": "act1",
        "title": "痛点直击",
        "text": "在严苛的受限网络下，单跑一条 winws 为什么总在几小时内失效？TLS 握手被掐、下载卡死在 27KB，盲目切策略反而触发黑名单，陷入反复自毒化死循环！",
        "subtitle": "单跑 winws 为何屡屡失效？握手被掐、27KB 截断、盲切触发自毒化死循环",
        "pad_frames": 14,
    },
    {
        "id": "act2",
        "title": "项目破局",
        "text": "现在，这套难题有了工程级开源答案——winws-dpi-shield，基于 MIT 协议的 Windows 多引擎 DPI 解同步编排器。",
        "subtitle": "winws-dpi-shield：MIT 开源的 Windows 多引擎 DPI 解同步编排器",
        "pad_frames": 16,
    },
    {
        "id": "act3",
        "title": "四大核心技术",
        "text": "它融合四大核心技术：内核态 winws 叠加用户态 ByeDPI 正交冗余；RFC 7230 前导 CRLF 透明桥击破请求行锚点；内置防毒化状态机看门狗，在 SYN 冷却期自动冻结轮换，彻底终结自毒化。",
        "subtitle": "winws + ByeDPI 正交双引擎 · RFC 7230 CRLF 破锚点 · 防毒化状态机",
        "pad_frames": 15,
    },
    {
        "id": "act4",
        "title": "实测成果",
        "text": "三万行生产日志实测验证：策略误轮换从一千两百多次直接清零，连续多日可用率飙升至百分之九十九点五到百分之百，端到端吞吐达四十三点四兆，成功击碎 27KB 截断墙！",
        "subtitle": "误轮换 1,255→0 · 可用率 99.5%–100% · 吞吐 43.4 Mbps · 击穿 27KB 墙",
        "pad_frames": 16,
    },
    {
        "id": "act5",
        "title": "教程 Step 1–2",
        "text": "五分钟极速上手教程！第一步，克隆仓库，从官方发布页下载 zapret 与 byedpi 放入 bin 目录；第二步，复制配置模板，填入目标节点，运行 dry-run 一键校验命令行。",
        "subtitle": "教程 1/2：克隆仓库放入官方二进制 → 复制 watchdog.json 并 --dry-run 校验",
        "pad_frames": 15,
    },
    {
        "id": "act6",
        "title": "教程 Step 3–4",
        "text": "第三步，管理员运行安装脚本，自动完成 Defender 二进制窄排除、NTFS 防提权锁定与开机守护；如需边缘加速，再运行 CRLF 桥接自检，即可全线跑通。",
        "subtitle": "教程 3/4：运行 install-watchdog-task.ps1 加固部署 → CRLF 桥接自检跑通",
        "pad_frames": 16,
    },
    {
        "id": "act7",
        "title": "开源获取",
        "text": "完全 MIT 开源、零隐私硬编码、开箱即用。欢迎前往 GitHub 点亮 Star，立即部署 winws-dpi-shield！",
        "subtitle": "github.com/bianhongjun38/winws-dpi-shield · MIT License · 欢迎 Star",
        "pad_frames": 28,
    },
]


def probe_duration_sec(path: str) -> float:
    out = subprocess.check_output(
        [
            "ffprobe",
            "-v",
            "error",
            "-show_entries",
            "format=duration",
            "-of",
            "default=noprint_wrappers=1:nokey=1",
            path,
        ],
        text=True,
    ).strip()
    return float(out)


def write_wav(path: str, samples: np.ndarray, sr: int = 48000):
    clipped = np.clip(samples, -0.98, 0.98)
    pcm = (clipped * 32767.0).astype(np.int16)
    with wave.open(path, "wb") as wf:
        wf.setnchannels(2 if pcm.ndim == 2 else 1)
        wf.setsampwidth(2)
        wf.setframerate(sr)
        wf.writeframes(pcm.tobytes())


def generate_bgm(duration_sec: float, out_path: str, sr: int = 48000):
    """Procedural sleek dark-tech electronic underscore (120 BPM)."""
    n = int((duration_sec + 2.0) * sr)
    t = np.arange(n, dtype=np.float64) / sr
    beat = t * 2.0  # 120 BPM = 2 beats/sec
    bar_idx = (beat / 4.0).astype(int) % 4

    # Dm - Bb - F - C warm cyber pad progression
    chords = [
        [146.83, 220.00, 261.63, 349.23],
        [116.54, 174.61, 233.08, 293.66],
        [174.61, 220.00, 261.63, 349.23],
        [130.81, 196.00, 261.63, 329.63],
    ]
    roots = [73.42, 58.27, 87.31, 65.41]

    pad = np.zeros(n, dtype=np.float64)
    bass = np.zeros(n, dtype=np.float64)
    for idx in range(4):
        mask = bar_idx == idx
        ti = t[mask]
        chord_wave = np.zeros_like(ti)
        for freq in chords[idx]:
            chord_wave += 0.22 * np.sin(2 * np.pi * freq * ti)
            chord_wave += 0.08 * np.sin(2 * np.pi * (freq * 1.002) * ti)
        pad[mask] = chord_wave
        # Pulsing sub bass on eighth-note grid
        sub_env = np.exp(-5.5 * ((beat[mask] * 2.0) % 1.0))
        bass[mask] = 0.42 * np.sin(2 * np.pi * roots[idx] * ti) * (0.35 + 0.65 * sub_env)

    # Soft kick on quarter beats & crisp hi-hat on offbeats
    beat_phase = beat % 1.0
    kick = 0.55 * np.sin(2 * np.pi * (48.0 + 90.0 * np.exp(-28.0 * beat_phase)) * beat_phase) * np.exp(-14.0 * beat_phase)

    offbeat_phase = (beat + 0.5) % 1.0
    rng = np.random.default_rng(42)
    noise = rng.normal(0.0, 1.0, n)
    hihat = 0.12 * noise * np.exp(-42.0 * offbeat_phase)

    # Gentle arpeggio shimmer
    arp_step = (beat * 4.0).astype(int) % 4
    arp = np.zeros(n, dtype=np.float64)
    for idx in range(4):
        for s in range(4):
            mask = (bar_idx == idx) & (arp_step == s)
            f = chords[idx][s] * 2.0
            env = np.exp(-10.0 * ((beat[mask] * 4.0) % 1.0))
            arp[mask] = 0.14 * np.sin(2 * np.pi * f * t[mask]) * env

    mix = pad * 0.42 + bass * 0.65 + kick * 0.55 + hihat + arp * 0.7
    # Smooth fade in/out
    fade_in = np.minimum(1.0, t / 1.2)
    fade_out = np.minimum(1.0, np.maximum(0.0, (duration_sec + 1.8 - t) / 2.0))
    mix *= fade_in * fade_out

    stereo = np.stack([mix * 0.95 + arp * 0.08, mix * 0.95 - arp * 0.08], axis=1)
    write_wav(out_path, stereo, sr=sr)


def generate_sfx(sr: int = 48000):
    rng = np.random.default_rng(7)

    # 1. Alert pulse
    t = np.arange(int(0.45 * sr)) / sr
    alert = 0.55 * np.sin(2 * np.pi * (220 - 80 * t) * t) * np.exp(-6.0 * t)
    write_wav(os.path.join(AUDIO_DIR, "sfx_alert.wav"), np.stack([alert, alert], axis=1), sr)

    # 2. Whoosh transition
    t = np.arange(int(0.32 * sr)) / sr
    env = np.sin(np.pi * t / 0.32) ** 1.5
    whoosh = 0.35 * rng.normal(0, 1, len(t)) * env + 0.18 * np.sin(2 * np.pi * (140 + 420 * t) * t) * env
    write_wav(os.path.join(AUDIO_DIR, "sfx_whoosh.wav"), np.stack([whoosh, whoosh], axis=1), sr)

    # 3. Crisp UI click
    t = np.arange(int(0.08 * sr)) / sr
    click = 0.6 * np.sin(2 * np.pi * 1350 * t) * np.exp(-75.0 * t) + 0.25 * rng.normal(0, 1, len(t)) * np.exp(-90.0 * t)
    write_wav(os.path.join(AUDIO_DIR, "sfx_click.wav"), np.stack([click, click], axis=1), sr)

    # 4. Success chime
    t = np.arange(int(0.55 * sr)) / sr
    chime = (
        0.35 * np.sin(2 * np.pi * 659.25 * t) * np.exp(-7.0 * t)
        + 0.35 * np.sin(2 * np.pi * 987.77 * np.maximum(0, t - 0.08)) * np.exp(-6.0 * np.maximum(0, t - 0.08)) * (t >= 0.08)
    )
    write_wav(os.path.join(AUDIO_DIR, "sfx_chime.wav"), np.stack([chime, chime], axis=1), sr)


async def synth_voices():
    os.makedirs(AUDIO_DIR, exist_ok=True)
    timeline = []
    cursor_frame = 0
    for act in ACTS:
        mp3_path = os.path.join(AUDIO_DIR, f"{act['id']}.mp3")
        comm = edge_tts.Communicate(act["text"], VOICE, rate=RATE)
        await comm.save(mp3_path)
        dur = probe_duration_sec(mp3_path)
        frames = int(math.ceil(dur * FPS)) + act["pad_frames"]
        entry = {
            "id": act["id"],
            "title": act["title"],
            "audio": f"audio/{act['id']}.mp3",
            "audioDurationSec": round(dur, 3),
            "durationInFrames": frames,
            "startFrame": cursor_frame,
            "subtitle": act["subtitle"],
        }
        timeline.append(entry)
        cursor_frame += frames
        print(f"  {act['id']} ({act['title']}): {dur:.2f}s -> {frames} frames")

    total_sec = cursor_frame / FPS
    generate_bgm(total_sec, os.path.join(AUDIO_DIR, "bgm.wav"))
    generate_sfx()

    payload = {
        "fps": FPS,
        "width": 1920,
        "height": 1080,
        "totalFrames": cursor_frame,
        "totalDurationSec": round(total_sec, 2),
        "acts": timeline,
    }
    os.makedirs(os.path.dirname(TIMELINE_PATH), exist_ok=True)
    with open(TIMELINE_PATH, "w", encoding="utf-8", newline="\n") as f:
        json.dump(payload, f, ensure_ascii=False, indent=2)
    print(f"Timeline written: {TIMELINE_PATH} (total={cursor_frame} frames, {total_sec:.2f}s)")


if __name__ == "__main__":
    asyncio.run(synth_voices())
