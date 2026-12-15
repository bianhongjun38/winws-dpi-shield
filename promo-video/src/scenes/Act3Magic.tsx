import React from 'react';
import { interpolate, spring, useCurrentFrame, useVideoConfig } from 'remotion';
import { BlurReveal, FONT_SANS, GlassStage } from '../components/LuminousUI';

export const Act3Magic: React.FC<{ waitLocalFrame: number; breakLocalFrame: number }> = ({
  waitLocalFrame,
  breakLocalFrame,
}) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  const phase = frame < waitLocalFrame ? 1 : frame < breakLocalFrame ? 2 : 3;

  // Beat 1: Dual silk ribbons (primary meets obstacle, backup ribbon illuminates seamlessly)
  const beam1 = interpolate(frame, [0, 80], [0, 1], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' });

  // Beat 2: Calm breathing halo
  const breath = 1 + 0.08 * Math.sin((frame - waitLocalFrame) * 0.09);

  // Beat 3: Light beam piercing 27K glass wall
  const pierce = spring({ frame: frame - breakLocalFrame - 12, fps, config: { damping: 15, stiffness: 120 } });

  return (
    <GlassStage width={1440} height={700} borderRadius={44}>
      <div style={{ width: '100%', height: '100%', padding: '56px 90px', display: 'flex', flexDirection: 'column', alignItems: 'center', justifyContent: 'center', fontFamily: FONT_SANS }}>
        {phase === 1 && (
          <BlurReveal startFrame={0} endFrame={waitLocalFrame} dy={20} style={{ width: '100%', textAlign: 'center' }}>
            <div style={{ fontSize: 22, fontWeight: 700, color: '#6366f1', marginBottom: 14 }}>01 · 双引擎默契配合</div>
            <div style={{ fontSize: 54, fontWeight: 900, color: '#0f172a', marginBottom: 46 }}>
              一条线路受阻，另一条<span style={{ color: '#0284c7' }}>无缝接管</span>
            </div>

            <svg width="1040" height="240" viewBox="0 0 1040 240" style={{ overflow: 'visible' }}>
              <defs>
                <linearGradient id="silkA" x1="0%" y1="0%" x2="100%" y2="0%">
                  <stop offset="0%" stopColor="#38bdf8" />
                  <stop offset="100%" stopColor="#94a3b8" />
                </linearGradient>
                <linearGradient id="silkB" x1="0%" y1="0%" x2="100%" y2="0%">
                  <stop offset="0%" stopColor="#818cf8" />
                  <stop offset="55%" stopColor="#38bdf8" />
                  <stop offset="100%" stopColor="#34d399" />
                </linearGradient>
              </defs>
              {/* Primary lane hits soft fog at x=520 */}
              <path d="M 60 72 C 260 72, 340 72, 510 72" fill="none" stroke="url(#silkA)" strokeWidth="10" strokeLinecap="round" opacity="0.55" />
              <circle cx="520" cy="72" r="24" fill="rgba(244, 63, 94, 0.16)" stroke="#fb7185" strokeWidth="3" />
              <text x="520" y="34" textAnchor="middle" fontFamily={FONT_SANS} fontSize="18" fontWeight="700" fill="#e11d48">
                主线遇到干扰
              </text>

              {/* Backup silk lane effortlessly flows around and reaches destination */}
              <path
                d="M 60 164 C 240 164, 340 164, 520 164 C 700 164, 790 112, 970 112"
                fill="none"
                stroke="url(#silkB)"
                strokeWidth="12"
                strokeLinecap="round"
                strokeDasharray="1000"
                strokeDashoffset={1000 * (1 - beam1)}
              />
              <circle cx="975" cy="112" r="18" fill="#10b981" opacity={beam1} />
              <text x="975" y="160" textAnchor="middle" fontFamily={FONT_SANS} fontSize="19" fontWeight="700" fill="#059669">
                顺畅送达
              </text>
            </svg>
          </BlurReveal>
        )}

        {phase === 2 && (
          <BlurReveal startFrame={waitLocalFrame} endFrame={breakLocalFrame} dy={20} style={{ width: '100%', textAlign: 'center', display: 'flex', flexDirection: 'column', alignItems: 'center' }}>
            <div style={{ fontSize: 22, fontWeight: 700, color: '#d97706', marginBottom: 14 }}>02 · 聪明避坑</div>
            <div style={{ fontSize: 54, fontWeight: 900, color: '#0f172a', marginBottom: 44 }}>
              遇到临时限流，<span style={{ color: '#d97706' }}>安静等待</span>不乱切
            </div>

            <div style={{ position: 'relative', width: 220, height: 220, display: 'flex', alignItems: 'center', justifyContent: 'center' }}>
              <div
                style={{
                  position: 'absolute',
                  inset: 0,
                  borderRadius: '50%',
                  background: 'radial-gradient(circle, rgba(251, 191, 36, 0.35) 0%, rgba(251, 191, 36, 0) 70%)',
                  transform: `scale(${breath * 1.25})`,
                }}
              />
              <div
                style={{
                  width: 148,
                  height: 148,
                  borderRadius: '50%',
                  background: 'rgba(255, 255, 255, 0.92)',
                  border: '3px solid #fbbf24',
                  boxShadow: '0 16px 40px rgba(245, 158, 11, 0.22)',
                  transform: `scale(${breath})`,
                  display: 'flex',
                  flexDirection: 'column',
                  alignItems: 'center',
                  justifyContent: 'center',
                }}
              >
                <div style={{ fontSize: 26, fontWeight: 800, color: '#b45309' }}>安静守候</div>
                <div style={{ fontSize: 17, color: '#78716c', marginTop: 4 }}>避免反复拉黑</div>
              </div>
            </div>
          </BlurReveal>
        )}

        {phase === 3 && (
          <BlurReveal startFrame={breakLocalFrame} dy={20} style={{ width: '100%', textAlign: 'center', display: 'flex', flexDirection: 'column', alignItems: 'center' }}>
            <div style={{ fontSize: 22, fontWeight: 700, color: '#059669', marginBottom: 14 }}>03 · 突破限速</div>
            <div style={{ fontSize: 54, fontWeight: 900, color: '#0f172a', marginBottom: 42 }}>
              27K 下载限速，<span style={{ color: '#059669' }}>一穿而过</span>
            </div>

            <div style={{ position: 'relative', width: 920, height: 180, display: 'flex', alignItems: 'center', justifyContent: 'center' }}>
              {/* Glass barrier */}
              <div
                style={{
                  position: 'absolute',
                  left: 340,
                  width: 16,
                  height: 150,
                  borderRadius: 999,
                  background: 'rgba(251, 113, 133, 0.45)',
                  border: '2px solid rgba(225, 29, 72, 0.4)',
                  opacity: 1 - pierce * 0.65,
                }}
              />
              <div style={{ position: 'absolute', left: 308, top: -12, fontSize: 18, fontWeight: 700, color: '#e11d48', opacity: 1 - pierce * 0.65 }}>
                27 KB 阻挡
              </div>

              {/* Piercing luminous beam */}
              <div
                style={{
                  position: 'absolute',
                  left: 40,
                  height: 18,
                  width: `${pierce * 840}px`,
                  borderRadius: 999,
                  background: 'linear-gradient(90deg, #38bdf8, #6366f1, #34d399)',
                  boxShadow: '0 0 28px rgba(56, 189, 248, 0.55)',
                }}
              />
              <div
                style={{
                  position: 'absolute',
                  right: 10,
                  opacity: pierce,
                  fontSize: 26,
                  fontWeight: 800,
                  color: '#059669',
                }}
              >
                全速畅通 ✓
              </div>
            </div>
          </BlurReveal>
        )}
      </div>
    </GlassStage>
  );
};
