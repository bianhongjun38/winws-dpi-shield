# -*- coding: utf-8 -*-
"""
prepare_v3_audio.py -- Synthesize a 30.0s 128 BPM high-energy electronic launch track +
beat-locked SFX (drop, shatter, node-green chime, whoosh, star) and timeline.json.
"""
import json
import os
import wave
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
PROJECT_ROOT = os.path.dirname(HERE)
AUDIO_DIR = os.path.join(PROJECT_ROOT, "public", "audio")
TIMELINE_PATH = os.path.join(PROJECT_ROOT, "src", "timeline.json")

FPS = 30
BPM = 128.0
BEAT_SEC = 60.0 / BPM  # 0.46875s
TOTAL_FRAMES = 900     # 30.00s
TOTAL_SEC = TOTAL_FRAMES / FPS


def write_wav(path: str, samples: np.ndarray, sr: int = 48000):
    clipped = np.clip(samples, -0.96, 0.96)
    pcm = (clipped * 32767.0).astype(np.int16)
    with wave.open(path, "wb") as wf:
        wf.setnchannels(2 if pcm.ndim == 2 else 1)
        wf.setsampwidth(2)
        wf.framerate = sr
        wf.setframerate(sr)
        wf.writeframes(pcm.tobytes())


def generate_hype_bgm(out_path: str, sr: int = 48000):
    n = int((TOTAL_SEC + 0.5) * sr)
    t = np.arange(n, dtype=np.float64) / sr
    beat = t / BEAT_SEC  # 0..64 beats across 30s
    bar = (beat / 4.0).astype(int)
    rng = np.random.default_rng(2026)
    noise = rng.normal(0.0, 1.0, n)

    # F#m -> D -> A -> E anthem progression (bright, wide, cinematic synthwave/tech)
    chords = [
        [185.00, 220.00, 277.18, 369.99, 554.37],  # F#m7
        [146.83, 220.00, 293.66, 369.99, 587.33],  # Dmaj7
        [220.00, 277.18, 329.63, 440.00, 659.25],  # A
        [164.81, 246.94, 329.63, 415.30, 659.25],  # E
    ]
    roots = [92.50, 73.42, 110.00, 82.41]

    # Bars 0..2 = Tension intro + Riser (0.0s .. 5.625s -> frame 168)
    # Bars 3..14 = Full energy drop (5.625s .. 28.125s)
    # Bar 15 = Clean outro ring-out
    is_drop = (beat >= 12.0) & (beat < 60.0)
    is_intro = beat < 12.0

    # Sidechain pump envelope synced to quarter beats after drop
    beat_phase = beat % 1.0
    sidechain = np.where(is_drop, 0.35 + 0.65 * (1.0 - np.exp(-6.5 * beat_phase)), 0.85)

    pad = np.zeros(n, dtype=np.float64)
    bass = np.zeros(n, dtype=np.float64)
    arp = np.zeros(n, dtype=np.float64)

    sixteenth = (beat * 4.0).astype(int)
    six_phase = (beat * 4.0) % 1.0

    for c_idx in range(4):
        mask = (bar % 4) == c_idx
        ti = t[mask]

        # Supersaw-like detuned lush pad
        pw = np.zeros_like(ti)
        for f in chords[c_idx][:4]:
            pw += 0.14 * np.sin(2 * np.pi * f * ti)
            pw += 0.08 * np.sin(2 * np.pi * (f * 1.004) * ti)
            pw += 0.08 * np.sin(2 * np.pi * (f * 0.996) * ti)
        pad[mask] = pw * sidechain[mask]

        # Driving 16th-note rolling sub/mid bass during drop
        b_env = np.exp(-4.5 * six_phase[mask])
        rf = roots[c_idx]
        bw = (0.48 * np.sin(2 * np.pi * rf * ti) + 0.18 * np.sin(2 * np.pi * (rf * 2.0) * ti)) * b_env
        bass[mask] = np.where(is_drop[mask], bw, 0.25 * np.sin(2 * np.pi * rf * ti))

        # Sparkly 16th arpeggio
        s_idx = sixteenth[mask] % 5
        for note_i in range(5):
            nm = s_idx == note_i
            if np.any(nm):
                af = chords[c_idx][note_i] * 2.0
                a_env = np.exp(-9.0 * six_phase[mask][nm])
                arp[np.where(mask)[0][nm]] = 0.16 * np.sin(2 * np.pi * af * ti[nm]) * a_env

    # Drums: punchy Kick on 1,2,3,4 + crisp Clap/Snare on 2,4 + 16th hats
    kick = np.where(
        is_drop,
        0.65 * np.sin(2 * np.pi * (46.0 + 115.0 * np.exp(-32.0 * beat_phase)) * beat_phase) * np.exp(-12.0 * beat_phase),
        0.28 * np.sin(2 * np.pi * 55.0 * beat_phase) * np.exp(-10.0 * beat_phase),
    )

    snare_phase = (beat + 1.0) % 2.0
    snare = np.where(
        is_drop & (snare_phase < 0.35),
        (0.32 * noise * np.exp(-18.0 * snare_phase) + 0.20 * np.sin(2 * np.pi * 190.0 * snare_phase) * np.exp(-22.0 * snare_phase)),
        0.0,
    )

    hat_phase = (beat + 0.5) % 1.0
    hats = np.where(is_drop, 0.14 * noise * np.exp(-42.0 * hat_phase), 0.05 * noise * np.exp(-55.0 * six_phase))

    # Tension Riser leading into Beat 12 (frame 168 = 5.625s)
    riser_env = np.where(is_intro, (beat / 12.0) ** 2.2, 0.0)
    riser_freq = 160.0 + 980.0 * ((beat / 12.0) ** 2)
    riser = riser_env * (0.16 * np.sin(2 * np.pi * riser_freq * t) + 0.18 * noise * (0.4 + 0.6 * np.sin(2 * np.pi * 8.0 * t)))

    # Outro gentle ring
    outro_fade = np.minimum(1.0, np.maximum(0.0, (TOTAL_SEC + 0.3 - t) / 1.8))
    intro_fade = np.minimum(1.0, t / 0.25)

    left = (pad * 0.44 + bass * 0.58 + arp * 0.72 + kick + snare + hats + riser) * intro_fade * outro_fade
    right = (pad * 0.44 + bass * 0.58 + arp * 0.52 + kick + snare + hats * 0.85 + riser) * intro_fade * outro_fade
    # Subtle stereo delay feel on arp
    shift = int(0.012 * sr)
    right[shift:] += 0.20 * arp[:-shift] * intro_fade[shift:] * outro_fade[shift:]

    write_wav(out_path, np.stack([left, right], axis=1) * 0.72, sr=sr)


def generate_sfx(sr: int = 48000):
    rng = np.random.default_rng(99)

    # 1. Sub Drop Impact (frame 168)
    t = np.arange(int(0.9 * sr)) / sr
    drop = (0.72 * np.sin(2 * np.pi * (42.0 + 130.0 * np.exp(-16.0 * t)) * t) * np.exp(-4.2 * t)
            + 0.25 * rng.normal(0, 1, len(t)) * np.exp(-8.0 * t))
    write_wav(os.path.join(AUDIO_DIR, "sfx_drop.wav"), np.stack([drop, drop], axis=1), sr)

    # 2. Node Green Ping (ascending crystalline harmonic)
    for idx, base in enumerate([587.33, 739.99, 880.00, 1174.66]):
        t = np.arange(int(0.32 * sr)) / sr
        ping = (0.40 * np.sin(2 * np.pi * base * t) + 0.22 * np.sin(2 * np.pi * (base * 1.5) * t)) * np.exp(-14.0 * t)
        write_wav(os.path.join(AUDIO_DIR, f"sfx_green_{idx+1}.wav"), np.stack([ping, ping], axis=1), sr)

    # 3. Crystal Shatter (27KB wall break)
    t = np.arange(int(0.55 * sr)) / sr
    burst = 0.42 * rng.normal(0, 1, len(t)) * np.exp(-18.0 * t)
    shards = (0.24 * np.sin(2 * np.pi * 2349.3 * t) * np.exp(-12.0 * t)
              + 0.20 * np.sin(2 * np.pi * 3135.9 * np.maximum(0, t - 0.03)) * np.exp(-11.0 * np.maximum(0, t - 0.03)))
    shatter = burst + shards
    write_wav(os.path.join(AUDIO_DIR, "sfx_shatter.wav"), np.stack([shatter, shatter * 0.92], axis=1), sr)

    # 4. Crisp Whoosh
    t = np.arange(int(0.28 * sr)) / sr
    env = np.sin(np.pi * t / 0.28) ** 1.4
    whoosh = 0.28 * rng.normal(0, 1, len(t)) * env + 0.16 * np.sin(2 * np.pi * (220 + 680 * t) * t) * env
    write_wav(os.path.join(AUDIO_DIR, "sfx_whoosh.wav"), np.stack([whoosh, whoosh], axis=1), sr)

    # 5. Star Finale Chime
    t = np.arange(int(0.95 * sr)) / sr
    star = (0.30 * np.sin(2 * np.pi * 739.99 * t) * np.exp(-4.5 * t)
            + 0.30 * np.sin(2 * np.pi * 1108.73 * np.maximum(0, t - 0.06)) * np.exp(-4.2 * np.maximum(0, t - 0.06)) * (t >= 0.06)
            + 0.30 * np.sin(2 * np.pi * 1479.98 * np.maximum(0, t - 0.12)) * np.exp(-3.8 * np.maximum(0, t - 0.12)) * (t >= 0.12))
    write_wav(os.path.join(AUDIO_DIR, "sfx_star.wav"), np.stack([star, star * 0.96], axis=1), sr)


def main():
    os.makedirs(AUDIO_DIR, exist_ok=True)
    generate_hype_bgm(os.path.join(AUDIO_DIR, "bgm_hype_128.wav"))
    generate_sfx()

    acts = [
        {"id": "act1", "title": "校园网封锁痛点", "startFrame": 0, "durationInFrames": 168},
        {"id": "act2", "title": "棱镜破局", "startFrame": 168, "durationInFrames": 113},
        {"id": "act3", "title": "Clash 一键全绿", "startFrame": 281, "durationInFrames": 169},
        {"id": "act4", "title": "双轨绕障破壁", "startFrame": 450, "durationInFrames": 112},
        {"id": "act5", "title": "鼓点三连暴击", "startFrame": 562, "durationInFrames": 113},
        {"id": "act6", "title": "极速三步上手", "startFrame": 675, "durationInFrames": 112},
        {"id": "act7", "title": "开源 Star 收尾", "startFrame": 787, "durationInFrames": 113},
    ]

    timeline = {
        "fps": FPS,
        "bpm": BPM,
        "width": 1920,
        "height": 1080,
        "totalFrames": TOTAL_FRAMES,
        "totalDurationSec": TOTAL_SEC,
        "bgm": "audio/bgm_hype_128.wav",
        "acts": acts,
    }
    os.makedirs(os.path.dirname(TIMELINE_PATH), exist_ok=True)
    with open(TIMELINE_PATH, "w", encoding="utf-8", newline="\n") as f:
        json.dump(timeline, f, ensure_ascii=False, indent=2)
    print(f"Generated 128 BPM track + SFX + timeline ({TOTAL_FRAMES} frames / {TOTAL_SEC}s)")


if __name__ == "__main__":
    main()
