import React from 'react';
import { spring, useCurrentFrame, useVideoConfig } from 'remotion';
import { BlurReveal, FONT_MONO, FONT_SANS, GlassStage, ShieldJewel, SilkCursor } from '../components/LuminousUI';

export const Act6Outro: React.FC = () => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  const cardIn = spring({ frame, fps, config: { damping: 16, stiffness: 130 } });
  const starFrame = 155;
  const starred = frame >= starFrame;
  const starBump = spring({ frame: frame - starFrame, fps, config: { damping: 12, stiffness: 200 } });

  return (
    <GlassStage width={1360} height={680} borderRadius={46}>
      <div
        style={{
          padding: '54px 80px',
          display: 'flex',
          flexDirection: 'column',
          alignItems: 'center',
          textAlign: 'center',
          fontFamily: FONT_SANS,
          transform: `scale(${0.92 + 0.08 * cardIn})`,
          opacity: cardIn,
        }}
      >
        <div style={{ marginBottom: 20 }}>
          <ShieldJewel size={104} glowColor="#10b981" />
        </div>

        <BlurReveal startFrame={10} dy={18}>
          <div style={{ fontSize: 64, fontWeight: 900, color: '#0f172a', letterSpacing: -1, marginBottom: 10 }}>
            winws-dpi-shield
          </div>
          <div style={{ fontSize: 27, fontWeight: 600, color: '#475569', marginBottom: 36 }}>
            完全 MIT 开源 · 零隐私硬编码 · 温柔稳固的守护
          </div>
        </BlurReveal>

        <BlurReveal startFrame={38} dy={16}>
          <div
            style={{
              display: 'flex',
              alignItems: 'center',
              gap: 34,
              padding: '22px 34px',
              borderRadius: 26,
              background: 'rgba(255, 255, 255, 0.94)',
              border: '1.5px solid rgba(203, 213, 225, 0.85)',
              boxShadow: '0 16px 40px rgba(15, 23, 42, 0.07)',
            }}
          >
            <div style={{ textAlign: 'left' }}>
              <div style={{ fontSize: 17, fontWeight: 700, color: '#64748b', marginBottom: 4 }}>GitHub 开源项目地址</div>
              <div style={{ fontFamily: FONT_MONO, fontSize: 25, fontWeight: 700, color: '#0284c7' }}>
                github.com/bianhongjun38/winws-dpi-shield
              </div>
            </div>

            <div
              style={{
                padding: '15px 32px',
                borderRadius: 16,
                background: starred
                  ? 'linear-gradient(135deg, #f59e0b 0%, #fbbf24 100%)'
                  : '#0f172a',
                color: starred ? '#0f172a' : '#ffffff',
                fontSize: 23,
                fontWeight: 800,
                boxShadow: starred ? '0 10px 30px rgba(245, 158, 11, 0.45)' : '0 8px 20px rgba(15, 23, 42, 0.16)',
                transform: starred ? `scale(${1 + 0.1 * Math.sin(starBump * Math.PI)})` : 'scale(1)',
                whiteSpace: 'nowrap',
              }}
            >
              {starred ? '★ Starred!' : '☆ 点亮 Star'}
            </div>
          </div>
        </BlurReveal>
      </div>

      <SilkCursor
        points={[
          { frame: 55, x: 460, y: 640 },
          { frame: starFrame - 6, x: 1085, y: 492, click: true },
          { frame: starFrame, x: 1085, y: 492, click: true },
        ]}
      />
    </GlassStage>
  );
};
