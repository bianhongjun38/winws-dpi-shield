import React from 'react';
import { interpolate, spring, useCurrentFrame, useVideoConfig } from 'remotion';
import { BlurReveal, FONT_SANS, GlassStage } from '../components/LuminousUI';

export const Act1Hook: React.FC = () => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  const stageIn = spring({ frame, fps, config: { damping: 18, stiffness: 130 } });

  // Progress bar stalls right at 27 KB (~42% width) and trembles gently
  const rawFill = interpolate(frame, [20, 90], [0, 42], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' });
  const isStalled = frame >= 92;
  const jitter = isStalled && frame < 155 ? Math.sin(frame * 1.9) * 2.5 : 0;

  return (
    <GlassStage width={1440} height={700} borderRadius={42} tint="rgba(255, 252, 252, 0.76)">
      <div
        style={{
          width: '100%',
          height: '100%',
          padding: '64px 96px',
          display: 'flex',
          flexDirection: 'column',
          alignItems: 'center',
          justifyContent: 'center',
          textAlign: 'center',
          fontFamily: FONT_SANS,
          transform: `scale(${0.94 + 0.06 * stageIn})`,
          opacity: stageIn,
        }}
      >
        <BlurReveal startFrame={6} dy={16}>
          <div
            style={{
              padding: '8px 22px',
              borderRadius: 999,
              background: isStalled ? 'rgba(244, 63, 94, 0.10)' : 'rgba(148, 163, 184, 0.14)',
              color: isStalled ? '#e11d48' : '#475569',
              fontSize: 20,
              fontWeight: 700,
              marginBottom: 28,
            }}
          >
            {isStalled ? '连接再次中断 · 已冻结等待' : '正在连接中…'}
          </div>
        </BlurReveal>

        <BlurReveal startFrame={10} dy={22}>
          <div
            style={{
              fontSize: 58,
              fontWeight: 800,
              color: '#0f172a',
              lineHeight: 1.28,
              letterSpacing: -0.5,
              maxWidth: 1080,
              marginBottom: 46,
            }}
          >
            明明装好了加速工具，
            <br />
            为什么还是<span style={{ color: '#e11d48' }}>动不动就断线</span>？
          </div>
        </BlurReveal>

        {/* Minimalist Stalled Progress Capsule */}
        <div
          style={{
            width: 720,
            padding: '18px 26px',
            borderRadius: 24,
            background: 'rgba(255, 255, 255, 0.9)',
            boxShadow: '0 14px 36px rgba(15, 23, 42, 0.06)',
            border: `1.5px solid ${isStalled ? 'rgba(244, 63, 94, 0.35)' : 'rgba(226, 232, 240, 0.9)'}`,
            transform: `translateX(${jitter}px)`,
            marginBottom: 38,
          }}
        >
          <div style={{ display: 'flex', justifyContent: 'space-between', marginBottom: 12, fontSize: 19, fontWeight: 700 }}>
            <span style={{ color: '#475569' }}>{isStalled ? '下载卡死 · 被迫断开' : '下载进行中'}</span>
            <span style={{ color: isStalled ? '#e11d48' : '#0284c7' }}>{isStalled ? '27 KB · 0 KB/s' : `${Math.round(rawFill * 0.64)} KB`}</span>
          </div>
          <div style={{ height: 14, borderRadius: 999, background: '#f1f5f9', overflow: 'hidden' }}>
            <div
              style={{
                width: `${rawFill}%`,
                height: '100%',
                borderRadius: 999,
                background: isStalled
                  ? 'linear-gradient(90deg, #fb7185, #e11d48)'
                  : 'linear-gradient(90deg, #38bdf8, #818cf8)',
              }}
            />
          </div>
        </div>

        {/* Soft Pain Pills */}
        <div style={{ display: 'flex', gap: 22 }}>
          {[
            { text: '刚过 27K 就卡死', at: 105 },
            { text: '越切换越慢', at: 132 },
            { text: '甚至被直接拉黑', at: 160 },
          ].map((item) => (
            <BlurReveal key={item.text} startFrame={item.at} dy={14}>
              <div
                style={{
                  padding: '12px 26px',
                  borderRadius: 999,
                  background: 'rgba(255, 241, 242, 0.95)',
                  border: '1px solid rgba(251, 113, 133, 0.35)',
                  color: '#be123c',
                  fontSize: 21,
                  fontWeight: 700,
                }}
              >
                {item.text}
              </div>
            </BlurReveal>
          ))}
        </div>
      </div>
    </GlassStage>
  );
};
