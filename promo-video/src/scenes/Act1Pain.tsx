import React from 'react';
import { interpolate, spring, useCurrentFrame, useVideoConfig } from 'remotion';
import { ActIndicator, Backdrop, FONT_MONO, FONT_SANS, Odometer, PALETTE, SubtitleBar } from '../components/SharedUI';

export const Act1Pain: React.FC<{ subtitle: string }> = ({ subtitle }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  const cardIn = spring({ frame, fps, config: { damping: 16, stiffness: 160 } });
  const shakeX = frame > 45 && frame < 140 ? Math.sin(frame * 1.4) * 3 : 0;

  const errors = [
    { at: 28, tag: 'ERR_TLS_TIMEOUT', title: 'TLS ClientHello 被边界静默掐断', detail: 'appconnect=0.000s (exit=28) · DPI 特征快速学习' },
    { at: 96, tag: 'ERR_DPI_CUTOFF', title: 'Cloudflare 明文下行固定截断', detail: 'stream reset at exactly 27,740 Bytes' },
    { at: 168, tag: 'ERR_SELF_POISON', title: '误轮换导致状态毒化死循环', detail: '(src, dst) 升级 SYN 黑名单冷却 ≥ 25 分钟' },
  ];

  return (
    <div style={{ position: 'relative', width: '100%', height: '100%', fontFamily: FONT_SANS }}>
      <Backdrop accentColor="#ef4444" pulseRed />
      <ActIndicator index={0} total={7} label="01 · 痛点直击" color={PALETTE.red} />

      <div
        style={{
          position: 'absolute',
          top: 112,
          left: 88,
          right: 88,
          bottom: 118,
          display: 'flex',
          gap: 36,
          alignItems: 'center',
          transform: `translateX(${shakeX}px) scale(${0.92 + 0.08 * cardIn})`,
          opacity: cardIn,
        }}
      >
        {/* Left: Alert Terminal */}
        <div
          style={{
            flex: 1.35,
            height: 670,
            borderRadius: 24,
            background: 'rgba(20, 12, 18, 0.92)',
            border: '2px solid rgba(248, 113, 113, 0.45)',
            boxShadow: '0 24px 64px rgba(239, 68, 68, 0.18)',
            padding: '32px 36px',
            display: 'flex',
            flexDirection: 'column',
          }}
        >
          <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginBottom: 24 }}>
            <div style={{ display: 'flex', alignItems: 'center', gap: 10 }}>
              <div style={{ width: 14, height: 14, borderRadius: '50%', background: '#ef4444' }} />
              <div style={{ width: 14, height: 14, borderRadius: '50%', background: '#f59e0b' }} />
              <div style={{ width: 14, height: 14, borderRadius: '50%', background: '#475569' }} />
              <span style={{ marginLeft: 14, color: '#fca5a5', fontFamily: FONT_MONO, fontSize: 18, fontWeight: 700 }}>
                legacy-static-winws.log — ALERT
              </span>
            </div>
            <span
              style={{
                padding: '6px 14px',
                borderRadius: 999,
                background: 'rgba(239, 68, 68, 0.2)',
                border: '1px solid #ef4444',
                color: '#fecaca',
                fontSize: 15,
                fontWeight: 700,
              }}
            >
              受限网络实测告警
            </span>
          </div>

          <div style={{ fontSize: 38, fontWeight: 800, color: '#f8fafc', marginBottom: 26, lineHeight: 1.25 }}>
            为什么单跑一条 <span style={{ color: '#f87171', fontFamily: FONT_MONO }}>winws</span> 总是几小时就失效？
          </div>

          <div style={{ display: 'flex', flexDirection: 'column', gap: 20 }}>
            {errors.map((err, i) => {
              const p = spring({ frame: frame - err.at, fps, config: { damping: 14, stiffness: 170 } });
              if (frame < err.at) return null;
              return (
                <div
                  key={i}
                  style={{
                    padding: '20px 24px',
                    borderRadius: 16,
                    background: 'rgba(42, 16, 20, 0.85)',
                    borderLeft: '6px solid #ef4444',
                    transform: `translateY(${(1 - p) * 26}px)`,
                    opacity: p,
                  }}
                >
                  <div style={{ display: 'flex', alignItems: 'center', gap: 12, marginBottom: 6 }}>
                    <span
                      style={{
                        fontFamily: FONT_MONO,
                        fontSize: 15,
                        fontWeight: 700,
                        color: '#fecaca',
                        background: 'rgba(239, 68, 68, 0.25)',
                        padding: '3px 10px',
                        borderRadius: 6,
                      }}
                    >
                      {err.tag}
                    </span>
                    <span style={{ fontSize: 24, fontWeight: 700, color: '#f8fafc' }}>{err.title}</span>
                  </div>
                  <div style={{ fontFamily: FONT_MONO, fontSize: 18, color: '#fda4af' }}>{err.detail}</div>
                </div>
              );
            })}
          </div>
        </div>

        {/* Right: Runaway Counter */}
        <div
          style={{
            flex: 0.72,
            height: 670,
            borderRadius: 24,
            background: 'rgba(15, 23, 42, 0.9)',
            border: '2px solid rgba(245, 158, 11, 0.4)',
            padding: '36px 32px',
            display: 'flex',
            flexDirection: 'column',
            justifyContent: 'space-between',
          }}
        >
          <div>
            <div style={{ color: '#fbbf24', fontSize: 18, fontWeight: 700, marginBottom: 12 }}>
              传统盲轮换看门狗后果
            </div>
            <div style={{ color: '#e2e8f0', fontSize: 28, fontWeight: 700, lineHeight: 1.35 }}>
              IP 在黑名单冷却期时<br />继续切策略 = <span style={{ color: '#f87171' }}>反复自毒化</span>
            </div>
          </div>

          <div
            style={{
              padding: '28px 24px',
              borderRadius: 18,
              background: 'rgba(43, 18, 21, 0.85)',
              border: '1px solid rgba(248, 113, 113, 0.4)',
              textAlign: 'center',
            }}
          >
            <div style={{ color: '#fda4af', fontSize: 18, marginBottom: 8 }}>Pre-v3 日志累计盲轮换</div>
            <Odometer from={0} to={1255} startFrame={55} durationFrames={110} suffix=" 次" color="#f87171" fontSize={64} />
            <div style={{ color: '#94a3b8', fontSize: 16, marginTop: 8 }}>可用率仅 87.8% · 频繁掉线空转</div>
          </div>

          <div
            style={{
              padding: '18px 20px',
              borderRadius: 14,
              background: 'rgba(30, 41, 59, 0.7)',
              border: '1px solid rgba(148, 163, 184, 0.2)',
              color: '#cbd5e1',
              fontSize: 19,
              lineHeight: 1.5,
            }}
          >
            需要一套<strong>跨层协同</strong>且<strong>感知冷却期</strong>的工程级编排方案。
          </div>
        </div>
      </div>

      <SubtitleBar text={subtitle} accentColor={PALETTE.red} />
    </div>
  );
};
