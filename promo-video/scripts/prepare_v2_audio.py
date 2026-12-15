# -*- coding: utf-8 -*-
"""
prepare_v2_audio.py -- Align Kaggle Qwen3-TTS (Serena) WAV with local faster-whisper-small,
compose a warm Apple Keynote Fender Rhodes BGM + delicate glass SFX, and emit timeline.json.
"""
import json
import math
import os
import re
import shutil
import wave
import numpy as np
import soundfile as sf
from faster_whisper import WhisperModel

HERE = os.path.dirname(os.path.abspath(__file__))
PROJECT_ROOT = os.path.dirname(HERE)
RAW_WAV = os.path.join(PROJECT_ROOT, "voice", "voice_out", "tts_out", "narration-raw.wav")
AUDIO_DIR = os.path.join(PROJECT_ROOT, "public", "audio")
NARRATION_WAV = os.path.join(AUDIO_DIR, "narration_serena.wav")
BGM_WAV = os.path.join(AUDIO_DIR, "bgm_lush.wav")
TIMELINE_PATH = os.path.join(PROJECT_ROOT, "src", "timeline.json")

FPS = 30
LEAD_IN_SEC = 0.35
TAIL_OUT_SEC = 1.40


def write_wav(path: str, samples: np.ndarray, sr: int = 48000):
    clipped = np.clip(samples, -0.96, 0.96)
    pcm = (clipped * 32767.0).astype(np.int16)
    with wave.open(path, "wb") as wf:
        wf.setnchannels(2 if pcm.ndim == 2 else 1)
        wf.setsampwidth(2)
        wf.setframerate(sr)
        wf.writeframes(pcm.tobytes())


def generate_lush_bgm(duration_sec: float, out_path: str, sr: int = 48000):
    """Warm Apple-Keynote style electric piano (Rhodes-like) + airy silk pad at 84 BPM."""
    n = int((duration_sec + 1.5) * sr)
    t = np.arange(n, dtype=np.float64) / sr
    beat = t * (84.0 / 60.0)  # 84 BPM = 1.4 beats/sec
    bar_idx = (beat / 4.0).astype(int) % 4

    # Warm Cmaj9 -> Am9 -> Fmaj9 -> G6 progression (gentle, uplifting, zero harsh bass/kick)
    chords = [
        [261.63, 329.63, 392.00, 493.88, 587.33],  # Cmaj9
        [220.00, 261.63, 329.63, 392.00, 493.88],  # Am9
        [174.61, 220.00, 261.63, 329.63, 392.00],  # Fmaj9
        [196.00, 246.94, 293.66, 329.63, 440.00],  # G6
    ]
    roots = [130.81, 110.00, 87.31, 98.00]

    pad = np.zeros(n, dtype=np.float64)
    ep = np.zeros(n, dtype=np.float64)
    shimmer = np.zeros(n, dtype=np.float64)

    bar_phase = (beat % 4.0) / 4.0  # 0..1 within each 4-beat bar
    for idx in range(4):
        mask = bar_idx == idx
        ti = t[mask]
        bp = bar_phase[mask]

        # Silk pad with gentle swell
        swell = np.sin(np.pi * bp) ** 0.65
        p_wave = np.zeros_like(ti)
        for f in chords[idx][:4]:
            p_wave += 0.16 * np.sin(2 * np.pi * f * ti) + 0.05 * np.sin(2 * np.pi * (f * 1.0015) * ti)
        p_wave += 0.22 * np.sin(2 * np.pi * roots[idx] * ti)
        pad[mask] = p_wave * (0.45 + 0.55 * swell)

        # Delicate Rhodes bell-tine strike every 2 beats
        half_bar = (beat[mask] % 2.0) / 2.0
        ep_env = np.exp(-2.8 * half_bar)
        tine_env = np.exp(-16.0 * half_bar)
        e_wave = np.zeros_like(ti)
        for k, f in enumerate(chords[idx]):
            e_wave += (0.14 - k * 0.015) * np.sin(2 * np.pi * f * ti) * ep_env
            e_wave += 0.03 * np.sin(2 * np.pi * (f * 3.0) * ti) * tine_env
        ep[mask] = e_wave

        # Gentle high octave sparkle arpeggio on eighth notes
        step = (beat[mask] * 2.0).astype(int) % 4
        sub_p = (beat[mask] * 2.0) % 1.0
        for s_i in range(4):
            sm = step == s_i
            if np.any(sm):
                f_hi = chords[idx][s_i + 1] * 2.0
                shimmer_env = np.exp(-6.5 * sub_p[sm])
                shimmer[np.where(mask)[0][sm]] = 0.065 * np.sin(2 * np.pi * f_hi * ti[sm]) * shimmer_env

    mix = pad * 0.42 + ep * 0.62 + shimmer * 0.75
    fade_in = np.minimum(1.0, t / 1.4)
    fade_out = np.minimum(1.0, np.maximum(0.0, (duration_sec + 1.2 - t) / 2.2))
    mix *= fade_in * fade_out

    stereo = np.stack([mix * 0.94 + shimmer * 0.12, mix * 0.94 - shimmer * 0.12], axis=1)
    write_wav(out_path, stereo, sr=sr)


def generate_delicate_sfx(sr: int = 48000):
    rng = np.random.default_rng(108)

    # Soft glass tap
    t = np.arange(int(0.22 * sr)) / sr
    tap = (0.35 * np.sin(2 * np.pi * 1174.66 * t) + 0.22 * np.sin(2 * np.pi * 1760.0 * t)) * np.exp(-22.0 * t)
    write_wav(os.path.join(AUDIO_DIR, "sfx_tap.wav"), np.stack([tap, tap], axis=1), sr)

    # Airy transition swoosh
    t = np.arange(int(0.45 * sr)) / sr
    env = np.sin(np.pi * t / 0.45) ** 1.8
    air = 0.18 * rng.normal(0, 1, len(t)) * env + 0.14 * np.sin(2 * np.pi * (261.63 + 220 * t) * t) * env
    write_wav(os.path.join(AUDIO_DIR, "sfx_air.wav"), np.stack([air, air], axis=1), sr)

    # Warm crystal chime (for metrics & Star CTA)
    t = np.arange(int(0.75 * sr)) / sr
    c1 = 0.28 * np.sin(2 * np.pi * 783.99 * t) * np.exp(-5.5 * t)
    c2 = 0.28 * np.sin(2 * np.pi * 1046.50 * np.maximum(0, t - 0.09)) * np.exp(-5.0 * np.maximum(0, t - 0.09)) * (t >= 0.09)
    c3 = 0.22 * np.sin(2 * np.pi * 1567.98 * np.maximum(0, t - 0.18)) * np.exp(-4.5 * np.maximum(0, t - 0.18)) * (t >= 0.18)
    chime = c1 + c2 + c3
    write_wav(os.path.join(AUDIO_DIR, "sfx_sparkle.wav"), np.stack([chime * 0.96, chime], axis=1), sr)


def main():
    os.makedirs(AUDIO_DIR, exist_ok=True)
    pcm, sr = sf.read(RAW_WAV, dtype="float32")
    if pcm.ndim > 1:
        pcm = pcm.mean(axis=1)
    # Trim leading/trailing near-silence > 0.08s cleanly and pad with LEAD_IN_SEC
    abs_pcm = np.abs(pcm)
    nz = np.where(abs_pcm > 0.008)[0]
    if len(nz) > 0:
        i0 = max(0, int(nz[0] - 0.04 * sr))
        i1 = min(len(pcm), int(nz[-1] + 0.08 * sr))
        pcm = pcm[i0:i1]
    lead_samples = int(LEAD_IN_SEC * sr)
    tail_samples = int(0.2 * sr)
    final_pcm = np.concatenate([np.zeros(lead_samples, dtype=np.float32), pcm, np.zeros(tail_samples, dtype=np.float32)])
    sf.write(NARRATION_WAV, final_pcm, sr, subtype="PCM_16")
    dur = len(final_pcm) / sr
    print(f"Prepared narration: {NARRATION_WAV} ({dur:.2f}s, sr={sr})")

    # Whisper alignment using locally cached faster-whisper-small
    print("Aligning narration with local faster-whisper-small...", flush=True)
    model = WhisperModel("small", device="cpu", compute_type="int8", local_files_only=True)
    segs, _ = model.transcribe(NARRATION_WAV, language="zh", word_timestamps=True, vad_filter=False)
    words = []
    for seg in segs:
        if seg.words:
            for w in seg.words:
                txt = (w.word or "").strip()
                if txt:
                    words.append({"text": txt, "start": round(w.start, 3), "end": round(w.end, 3)})
        else:
            words.append({"text": seg.text.strip(), "start": round(seg.start, 3), "end": round(seg.end, 3)})
    print(f"Aligned {len(words)} word tokens")

    # Find boundaries for our 6 acts by matching anchor keywords in the aligned stream
    def find_time(sub: str, min_t: float = 0.0, fallback: float = 0.0) -> float:
        # Concatenate sliding window of words to locate substring
        for i in range(len(words)):
            if words[i]["start"] < min_t:
                continue
            buf = ""
            for j in range(i, min(len(words), i + 10)):
                buf += re.sub(r"[\s，。？！、,.?!\-]", "", words[j]["text"]).lower()
                if sub.lower() in buf:
                    return words[i]["start"]
        return fallback

    t_act1 = 0.0
    t_act2 = max(0.0, find_time("试试", 5.0, 9.5) - 0.25)
    t_act3 = max(t_act2 + 2.0, find_time("双引擎", t_act2 + 1.0, 17.5) - 0.25)
    t_act4 = max(t_act3 + 2.0, find_time("三万", t_act3 + 1.0, 29.0) - 0.25)
    t_act5 = max(t_act4 + 2.0, find_time("只需三步", t_act4 + 1.0, 39.0) - 0.25)
    t_act6 = max(t_act5 + 2.0, find_time("完全开源", t_act5 + 1.0, 50.0) - 0.25)

    # Also find sub-beats inside Act 3 and Act 4
    t_act3_wait = max(t_act3 + 1.0, find_time("临时限流", t_act3 + 0.5, t_act3 + 4.0) - 0.20)
    t_act3_break = max(t_act3_wait + 1.0, find_time("下载限速", t_act3_wait + 0.5, t_act3_wait + 4.0) - 0.20)
    t_act4_online = max(t_act4 + 1.0, find_time("连续", t_act4 + 0.5, t_act4 + 3.5) - 0.15)
    t_act4_speed = max(t_act4_online + 1.0, find_time("丝滑", t_act4_online + 0.5, t_act4_online + 2.5) - 0.45)

    t_act5_step2 = max(t_act5 + 1.0, find_time("第二步", t_act5 + 0.5, t_act5 + 3.8) - 0.15)
    t_act5_step3 = max(t_act5_step2 + 1.0, find_time("第三步", t_act5_step2 + 0.5, t_act5_step2 + 3.5) - 0.15)

    total_sec = dur + TAIL_OUT_SEC
    total_frames = int(math.ceil(total_sec * FPS))

    act_starts_sec = [t_act1, t_act2, t_act3, t_act4, t_act5, t_act6]
    act_frames = [int(round(s * FPS)) for s in act_starts_sec]
    act_ends = act_frames[1:] + [total_frames]

    acts_meta = [
        {"id": "act1", "title": "痛点开场"},
        {"id": "act2", "title": "温柔破局"},
        {"id": "act3", "title": "隐喻与原理"},
        {"id": "act4", "title": "实测成果"},
        {"id": "act5", "title": "三步上手"},
        {"id": "act6", "title": "开源获取"},
    ]
    acts = []
    for i, m in enumerate(acts_meta):
        acts.append({
            "id": m["id"],
            "title": m["title"],
            "startFrame": act_frames[i],
            "durationInFrames": max(30, act_ends[i] - act_frames[i]),
        })

    # Clean short subtitles (max ~18-22 chars) synced to exact seconds
    raw_caps = [
        (0.25, find_time("下载", 1.5, 4.2) - 0.1, "明明装好了工具，为什么还是动不动就断线？"),
        (find_time("下载", 1.5, 4.2) - 0.1, t_act2, "下载刚过 27K 就卡死，越切越慢甚至被拉黑"),
        (t_act2, t_act3, "winws-dpi-shield · 安静稳固的开源护航工具"),
        (t_act3, t_act3_wait, "双引擎默契配合 · 一条受阻另一条无缝接管"),
        (t_act3_wait, t_act3_break, "遇到限流安静等待 · 不再盲目乱切"),
        (t_act3_break, t_act4, "下载限速轻松打通 · 丝滑直达"),
        (t_act4, t_act4_online, "三万次实测 · 多余掉线切换直接归零"),
        (t_act4_online, t_act5, "连续多天近 100% 稳稳在线 · 丝滑流畅"),
        (t_act5, t_act5_step2, "三步上手 ① 下载项目与官方核心组件"),
        (t_act5_step2, t_act5_step3, "三步上手 ② 填入你的节点地址"),
        (t_act5_step3, t_act6, "三步上手 ③ 运行一键安装，安全加固开机守护"),
        (t_act6, total_sec - 0.2, "完全 MIT 开源 · 搜 winws-dpi-shield 点亮 Star"),
    ]
    captions = [
        {"startFrame": int(round(s * FPS)), "endFrame": int(round(e * FPS)), "text": txt}
        for s, e, txt in raw_caps
        if e > s
    ]

    generate_lush_bgm(total_sec, BGM_WAV)
    generate_delicate_sfx()

    timeline = {
        "fps": FPS,
        "width": 1920,
        "height": 1080,
        "totalFrames": total_frames,
        "totalDurationSec": round(total_sec, 2),
        "narration": "audio/narration_serena.wav",
        "bgm": "audio/bgm_lush.wav",
        "acts": acts,
        "beats": {
            "act3WaitFrame": int(round(t_act3_wait * FPS)),
            "act3BreakFrame": int(round(t_act3_break * FPS)),
            "act4OnlineFrame": int(round(t_act4_online * FPS)),
            "act4SpeedFrame": int(round(t_act4_speed * FPS)),
            "act5Step2Frame": int(round(t_act5_step2 * FPS)),
            "act5Step3Frame": int(round(t_act5_step3 * FPS)),
        },
        "captions": captions,
    }
    with open(TIMELINE_PATH, "w", encoding="utf-8", newline="\n") as f:
        json.dump(timeline, f, ensure_ascii=False, indent=2)

    print("Acts:", json.dumps(acts, ensure_ascii=False))
    print("Beats:", json.dumps(timeline["beats"], ensure_ascii=False))
    print("Total frames:", total_frames, f"({total_sec:.2f}s)")


if __name__ == "__main__":
    main()
