import React from 'react';
import { spring, useCurrentFrame, useVideoConfig } from 'remotion';
import { BlurReveal, FONT_SANS, GlassStage, ShieldJewel } from '../components/LuminousUI';

export const Act2Hero: React.FC = () => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  const stageScale = spring({ frame, fps, config: { damping: 16, stiffness: 120 } });
  const shieldIn = spring({ frame: frame - 8, fps, config: { damping: 14, stiffness: 135 } });

  return (
    <GlassStage width={1440} height={700} borderRadius={44}>
      <div
        style={{
          padding: '60px 80px',
          display: 'flex',
          flexDirection: 'column',
          alignItems: 'center',
          textAlign: 'center',
          fontFamily: FONT_SANS,
          transform: `scale(${0.92 + 0.08 * stageScale})`,
        }}
      >
        <div style={{ transform: `scale(${shieldIn})`, marginBottom: 26 }}>
          <ShieldJewel size={122} />
        </div>

        <BlurReveal startFrame={22} dy={22}>
          <div
            style={{
              fontSize: 78,
              fontWeight: 900,
              letterSpacing: -1.5,
              background: 'linear-gradient(135deg, #0f172a 15%, #3b82f6 65%, #10b981 100%)',
              WebkitBackgroundClip: 'text',
              WebkitTextFillColor: 'transparent',
              marginBottom: 18,
            }}
          >
            winws-dpi-shield
          </div>
        </BlurReveal>

        <BlurReveal startFrame={42} dy={18}>
          <div style={{ fontSize: 34, fontWeight: 600, color: '#334155', marginBottom: 38 }}>
            安静、稳固、开源免费的网络护航工具
          </div>
        </BlurReveal>

        <BlurReveal startFrame={72} dy={14}>
          <div style={{ display: 'flex', gap: 18 }}>
            {['MIT 开源免费', '双引擎接管', '防拉黑守护'].map((tag) => (
              <span
                key={tag}
                style={{
                  padding: '12px 28px',
                  borderRadius: 999,
                  background: 'rgba(255, 255, 255, 0.92)',
                  border: '1px solid rgba(148, 163, 184, 0.25)',
                  boxShadow: '0 8px 24px rgba(15, 23, 42, 0.05)',
                  fontSize: 21,
                  fontWeight: 700,
                  color: '#1e293b',
                }}
              >
                {tag}
              </span>
            ))}
          </div>
        </BlurReveal>
      </div>
    </GlassStage>
  );
};
