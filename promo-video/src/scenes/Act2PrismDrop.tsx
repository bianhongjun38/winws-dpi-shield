import React from 'react';
import { spring, useCurrentFrame, useVideoConfig } from 'remotion';
import { FONT_MONO, FONT_SANS, KineticHeadline, PrismShield, ShockwaveRing } from '../components/PrismUI';

export const Act2PrismDrop: React.FC = () => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  const shieldPop = spring({ frame, fps, config: { damping: 12, stiffness: 200 } });
  const subPop = spring({ frame: frame - 24, fps, config: { damping: 14, stiffness: 180 } });

  return (
    <div style={{ position: 'absolute', inset: 0, display: 'flex', flexDirection: 'column', alignItems: 'center', justifyContent: 'center', fontFamily: FONT_SANS }}>
      <ShockwaveRing startFrame={0} color="#00f0ff" maxScale={4.2} />
      <ShockwaveRing startFrame={6} color="#a78bfa" maxScale={3.4} />

      <div style={{ transform: `scale(${shieldPop})`, marginBottom: 14 }}>
        <PrismShield size={160} />
      </div>

      <KineticHeadline startFrame={6} fontSize={92}>
        winws-dpi-shield
      </KineticHeadline>

      <div
        style={{
          marginTop: 22,
          fontSize: 38,
          fontWeight: 800,
          color: '#e2e8f0',
          opacity: subPop,
          transform: `translateY(${(1 - subPop) * 18}px)`,
        }}
      >
        突破校园网封锁 · 让 <span style={{ color: '#34d399' }}>Clash</span> 满血起飞
      </div>

      <div
        style={{
          marginTop: 32,
          display: 'flex',
          gap: 18,
          opacity: subPop,
          transform: `translateY(${(1 - subPop) * 20}px)`,
        }}
      >
        {['MIT 开源免费', '零隐私硬编码', '原生适配 Clash / mihomo'].map((tag) => (
          <span
            key={tag}
            style={{
              fontFamily: FONT_MONO,
              fontSize: 19,
              fontWeight: 700,
              color: '#7dd3fc',
              padding: '10px 24px',
              borderRadius: 999,
              background: 'rgba(15, 23, 42, 0.72)',
              border: '1.5px solid rgba(56, 189, 248, 0.55)',
              boxShadow: '0 0 24px rgba(56, 189, 248, 0.2)',
            }}
          >
            {tag}
          </span>
        ))}
      </div>
    </div>
  );
};
