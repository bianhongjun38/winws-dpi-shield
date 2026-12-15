import React from 'react';
import { interpolate, spring, useCurrentFrame, useVideoConfig } from 'remotion';
import { FONT_MONO, FONT_SANS, KineticHeadline, ShockwaveRing } from '../components/PrismUI';

const SHARDS = Array.from({ length: 16 }).map((_, i) => ({
  angle: (i / 16) * Math.PI * 2,
  dist: 120 + (i % 4) * 55,
  size: 10 + (i % 3) * 7,
  rot: (i % 2 === 0 ? 1 : -1) * (120 + i * 25),
}));

export const Act4VisualMagic: React.FC = () => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  const shatterFrame = 56;
  const phase2 = frame >= shatterFrame;
  const beamProgress = interpolate(frame, [6, 50], [0, 1], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' });
  const blast = spring({ frame: frame - shatterFrame, fps, config: { damping: 13, stiffness: 190 } });

  return (
    <div style={{ position: 'absolute', inset: 0, display: 'flex', flexDirection: 'column', alignItems: 'center', justifyContent: 'center', fontFamily: FONT_SANS }}>
      {!phase2 ? (
        <>
          <KineticHeadline startFrame={0} fontSize={62}>
            双引擎无缝绕障 · 遇阻冷静不拉黑
          </KineticHeadline>
          <div style={{ fontSize: 26, color: '#cbd5e1', marginTop: 14, marginBottom: 40 }}>
            一条受阻，另一条流光接管；遇限流冻结等待，告别恶性循环
          </div>

          <div
            style={{
              width: 1240,
              height: 330,
              borderRadius: 28,
              background: 'rgba(10, 18, 34, 0.8)',
              border: '1.5px solid rgba(56, 189, 248, 0.4)',
              display: 'flex',
              alignItems: 'center',
              justifyContent: 'center',
            }}
          >
            <svg width="1100" height="240" viewBox="0 0 1100 240">
              <defs>
                <linearGradient id="neonFlow" x1="0%" y1="0%" x2="100%" y2="0%">
                  <stop offset="0%" stopColor="#8b5cf6" />
                  <stop offset="50%" stopColor="#00f0ff" />
                  <stop offset="100%" stopColor="#34d399" />
                </linearGradient>
              </defs>
              {/* Blocked main line */}
              <path d="M 60 70 L 520 70" stroke="#475569" strokeWidth="8" strokeLinecap="round" strokeDasharray="12 10" />
              <circle cx="535" cy="70" r="26" fill="rgba(239, 68, 68, 0.22)" stroke="#f87171" strokeWidth="3" />
              <text x="535" y="28" textAnchor="middle" fontFamily={FONT_SANS} fontSize="18" fontWeight="700" fill="#fda4af">
                校园网干扰点
              </text>

              {/* Glowing curved bypass beam */}
              <path
                d="M 60 175 C 280 175, 360 175, 535 175 C 720 175, 810 110, 1020 110"
                fill="none"
                stroke="url(#neonFlow)"
                strokeWidth="12"
                strokeLinecap="round"
                strokeDasharray="1100"
                strokeDashoffset={1100 * (1 - beamProgress)}
                style={{ filter: 'drop-shadow(0 0 14px #00f0ff)' }}
              />
              <circle cx="1025" cy="110" r="20" fill="#34d399" opacity={beamProgress} />
              <text x="1020" y="160" textAnchor="middle" fontFamily={FONT_SANS} fontSize="20" fontWeight="800" fill="#6ee7b7">
                Clash 满速直达
              </text>
            </svg>
          </div>
        </>
      ) : (
        <>
          <ShockwaveRing startFrame={shatterFrame} color="#00f0ff" maxScale={4.0} />
          <KineticHeadline
            startFrame={shatterFrame}
            fontSize={66}
            gradient="linear-gradient(120deg, #ffffff 10%, #00f0ff 55%, #34d399 100%)"
          >
            能量光束击碎 27KB 限速壁垒
          </KineticHeadline>
          <div style={{ fontFamily: FONT_MONO, fontSize: 25, color: '#7dd3fc', marginTop: 14, marginBottom: 42 }}>
            27,740 B 截断墙 ──▶ 501,320 B / 0.56s 满速下载
          </div>

          <div style={{ position: 'relative', width: 1180, height: 280, display: 'flex', alignItems: 'center', justifyContent: 'center' }}>
            {/* Piercing Laser Beam */}
            <div
              style={{
                position: 'absolute',
                left: 60,
                height: 22,
                width: `${blast * 1060}px`,
                borderRadius: 999,
                background: 'linear-gradient(90deg, #8b5cf6, #00f0ff, #34d399)',
                boxShadow: '0 0 38px #00f0ff',
              }}
            />
            {/* Shattering Crystal Shards at x=540 */}
            {SHARDS.map((s, idx) => {
              const dx = Math.cos(s.angle) * s.dist * blast;
              const dy = Math.sin(s.angle) * s.dist * blast;
              return (
                <div
                  key={idx}
                  style={{
                    position: 'absolute',
                    left: 540 + dx,
                    top: 140 + dy,
                    width: s.size,
                    height: s.size * 1.6,
                    background: idx % 2 === 0 ? '#7dd3fc' : '#f472b6',
                    borderRadius: 3,
                    opacity: 1 - blast * 0.85,
                    transform: `rotate(${s.rot * blast}deg)`,
                    boxShadow: '0 0 14px rgba(125, 211, 252, 0.8)',
                  }}
                />
              );
            })}
          </div>
        </>
      )}
    </div>
  );
};
