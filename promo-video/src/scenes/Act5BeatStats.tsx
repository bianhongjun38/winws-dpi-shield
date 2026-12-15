import React from 'react';
import { interpolate, spring, useCurrentFrame, useVideoConfig } from 'remotion';
import { FONT_MONO, FONT_SANS, ShockwaveRing } from '../components/PrismUI';

export const Act5BeatStats: React.FC = () => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  const beatIdx = frame < 37 ? 0 : frame < 75 ? 1 : 2;
  const localStart = beatIdx === 0 ? 0 : beatIdx === 1 ? 37 : 75;
  const pop = spring({ frame: frame - localStart, fps, config: { damping: 12, stiffness: 230 } });

  const stats = [
    {
      num: '0 次',
      title: '多余策略误轮换',
      sub: 'Pre-v3: 1,255 次盲切  →  彻底终结自毒化',
      c1: '#34d399',
      c2: '#00f0ff',
      ring: '#34d399',
    },
    {
      num: '99.6%',
      title: '连续多日稳态在线',
      sub: '三万行生产日志实测 · 最高全天 100% 在线',
      c1: '#38bdf8',
      c2: '#8b5cf6',
      ring: '#38bdf8',
    },
    {
      num: '43.4 Mbps',
      title: 'Clash 满速流畅体验',
      sub: 'TLS 握手 0.18s · 50MB 下载仅需 9.2 秒',
      c1: '#00f0ff',
      c2: '#10b981',
      ring: '#00f0ff',
    },
  ];

  const cur = stats[beatIdx];

  return (
    <div style={{ position: 'absolute', inset: 0, display: 'flex', flexDirection: 'column', alignItems: 'center', justifyContent: 'center', fontFamily: FONT_SANS, textAlign: 'center' }}>
      <ShockwaveRing startFrame={localStart} color={cur.ring} maxScale={3.8} />

      <div
        style={{
          transform: `scale(${0.78 + 0.22 * pop})`,
          opacity: Math.min(1, pop),
        }}
      >
        <svg width="1200" height="210" viewBox="0 0 1200 210" style={{ overflow: 'visible' }}>
          <defs>
            <linearGradient id={`statGrad${beatIdx}`} x1="0%" y1="0%" x2="100%" y2="100%">
              <stop offset="0%" stopColor={cur.c1} />
              <stop offset="100%" stopColor={cur.c2} />
            </linearGradient>
          </defs>
          <text
            x="600"
            y="160"
            textAnchor="middle"
            fontFamily={FONT_SANS}
            fontSize="164"
            fontWeight="900"
            letterSpacing="-3"
            fill={`url(#statGrad${beatIdx})`}
            style={{ filter: `drop-shadow(0 0 28px ${cur.ring}66)` }}
          >
            {cur.num}
          </text>
        </svg>
        <div style={{ fontSize: 48, fontWeight: 800, color: '#f8fafc', marginTop: 18 }}>
          {cur.title}
        </div>
        <div style={{ fontFamily: FONT_MONO, fontSize: 22, color: '#94a3b8', marginTop: 14 }}>
          {cur.sub}
        </div>
      </div>

      {/* Beat dots */}
      <div style={{ position: 'absolute', bottom: 84, display: 'flex', gap: 14 }}>
        {[0, 1, 2].map((i) => (
          <div
            key={i}
            style={{
              width: i === beatIdx ? 42 : 12,
              height: 10,
              borderRadius: 999,
              background: i === beatIdx ? cur.ring : 'rgba(148,163,184,0.3)',
              boxShadow: i === beatIdx ? `0 0 14px ${cur.ring}` : 'none',
            }}
          />
        ))}
      </div>
    </div>
  );
};
