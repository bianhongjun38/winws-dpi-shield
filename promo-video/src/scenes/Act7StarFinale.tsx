import React from 'react';
import { spring, useCurrentFrame, useVideoConfig } from 'remotion';
import { FONT_MONO, FONT_SANS, KineticHeadline, PrismShield, ShockwaveRing, TrailCursor } from '../components/PrismUI';

const BURST = Array.from({ length: 14 }).map((_, i) => ({
  angle: (i / 14) * Math.PI * 2,
  dist: 70 + (i % 3) * 35,
}));

export const Act7StarFinale: React.FC = () => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  const cardIn = spring({ frame, fps, config: { damping: 14, stiffness: 180 } });
  const starClickFrame = 52;
  const starred = frame >= starClickFrame;
  const starPop = spring({ frame: frame - starClickFrame, fps, config: { damping: 11, stiffness: 220 } });

  return (
    <div style={{ position: 'absolute', inset: 0, display: 'flex', alignItems: 'center', justifyContent: 'center', fontFamily: FONT_SANS }}>
      <ShockwaveRing startFrame={starClickFrame} color="#fbbf24" maxScale={3.5} />

      <div
        style={{
          width: 1320,
          padding: '54px 72px',
          borderRadius: 36,
          background: 'rgba(10, 18, 34, 0.88)',
          backdropFilter: 'blur(28px)',
          border: '2px solid rgba(56, 189, 248, 0.55)',
          boxShadow: '0 34px 100px rgba(56, 189, 248, 0.28)',
          display: 'flex',
          flexDirection: 'column',
          alignItems: 'center',
          textAlign: 'center',
          transform: `scale(${0.9 + 0.1 * cardIn})`,
          opacity: cardIn,
        }}
      >
        <PrismShield size={118} />

        <div style={{ marginTop: 10 }}>
          <KineticHeadline startFrame={4} fontSize={72}>
            winws-dpi-shield
          </KineticHeadline>
        </div>

        <div style={{ fontSize: 28, fontWeight: 700, color: '#cbd5e1', marginTop: 12, marginBottom: 34 }}>
          突破校园网封锁 · 开源自由 · <span style={{ color: '#34d399' }}>MIT License</span>
        </div>

        <div
          style={{
            position: 'relative',
            display: 'flex',
            alignItems: 'center',
            gap: 36,
            padding: '22px 36px',
            borderRadius: 24,
            background: 'rgba(3, 7, 18, 0.88)',
            border: '1.5px solid rgba(56, 189, 248, 0.45)',
          }}
        >
          <div style={{ textAlign: 'left' }}>
            <div style={{ fontSize: 16, color: '#94a3b8', marginBottom: 4 }}>GitHub Repository</div>
            <div style={{ fontFamily: FONT_MONO, fontSize: 27, fontWeight: 700, color: '#38bdf8' }}>
              github.com/bianhongjun38/winws-dpi-shield
            </div>
          </div>

          <div
            style={{
              position: 'relative',
              padding: '16px 34px',
              borderRadius: 16,
              background: starred ? 'linear-gradient(135deg, #f59e0b, #fde047)' : 'rgba(30, 41, 59, 0.95)',
              border: `2px solid ${starred ? '#fef08a' : '#64748b'}`,
              color: starred ? '#0f172a' : '#ffffff',
              fontSize: 25,
              fontWeight: 900,
              boxShadow: starred ? '0 0 42px rgba(251, 191, 36, 0.7)' : 'none',
              transform: starred ? `scale(${1 + 0.12 * Math.sin(starPop * Math.PI)})` : 'scale(1)',
              whiteSpace: 'nowrap',
            }}
          >
            {starred ? '★ Starred!' : '☆ Star on GitHub'}

            {starred &&
              BURST.map((b, i) => (
                <div
                  key={i}
                  style={{
                    position: 'absolute',
                    left: '50%',
                    top: '50%',
                    width: 8,
                    height: 8,
                    borderRadius: '50%',
                    background: i % 2 === 0 ? '#fde047' : '#38bdf8',
                    transform: `translate(${Math.cos(b.angle) * b.dist * starPop}px, ${Math.sin(b.angle) * b.dist * starPop}px)`,
                    opacity: 1 - starPop,
                  }}
                />
              ))}
          </div>
        </div>
      </div>

      <TrailCursor
        points={[
          { frame: 10, x: 520, y: 760 },
          { frame: starClickFrame - 5, x: 1315, y: 724, click: true },
          { frame: starClickFrame, x: 1315, y: 724, click: true },
        ]}
      />
    </div>
  );
};
