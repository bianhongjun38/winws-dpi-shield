import React from 'react';
import { spring, useCurrentFrame, useVideoConfig } from 'remotion';
import { ActIndicator, Backdrop, FONT_MONO, FONT_SANS, PALETTE, SubtitleBar } from '../components/SharedUI';

export const Act2Reveal: React.FC<{ subtitle: string }> = ({ subtitle }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  const cardMorph = spring({ frame, fps, config: { damping: 15, stiffness: 130 } });
  const shieldPop = spring({ frame: frame - 10, fps, config: { damping: 14, stiffness: 150 } });
  const titleIn = spring({ frame: frame - 22, fps, config: { damping: 16, stiffness: 150 } });

  const pills = [
    { label: 'winws 内核解同步', color: PALETTE.cyan, delay: 48 },
    { label: 'ByeDPI TLS Record 切分', color: PALETTE.purple, delay: 62 },
    { label: 'RFC 7230 前导 CRLF 桥接', color: PALETTE.green, delay: 76 },
    { label: 'v3 防毒化状态机看门狗', color: PALETTE.amber, delay: 90 },
  ];

  return (
    <div style={{ position: 'relative', width: '100%', height: '100%', fontFamily: FONT_SANS }}>
      <Backdrop accentColor={PALETTE.cyan} />
      <ActIndicator index={1} total={7} label="02 · 开源破局" color={PALETTE.cyan} />

      <div
        style={{
          position: 'absolute',
          inset: 0,
          display: 'flex',
          alignItems: 'center',
          justifyContent: 'center',
          paddingBottom: 40,
        }}
      >
        <div
          style={{
            width: 1420,
            padding: '56px 68px',
            borderRadius: 32,
            background: 'rgba(13, 21, 38, 0.92)',
            border: '2px solid rgba(56, 189, 248, 0.45)',
            boxShadow: '0 30px 90px rgba(14, 165, 233, 0.22)',
            transform: `scale(${0.86 + 0.14 * cardMorph})`,
            opacity: cardMorph,
            display: 'flex',
            flexDirection: 'column',
            alignItems: 'center',
            textAlign: 'center',
          }}
        >
          {/* Shield + Badge */}
          <div
            style={{
              display: 'flex',
              alignItems: 'center',
              gap: 24,
              marginBottom: 24,
              transform: `scale(${shieldPop})`,
            }}
          >
            <svg width="96" height="104" viewBox="0 0 80 94">
              <defs>
                <linearGradient id="shg" x1="0%" y1="0%" x2="100%" y2="100%">
                  <stop offset="0%" stopColor="#38bdf8" />
                  <stop offset="100%" stopColor="#34d399" />
                </linearGradient>
              </defs>
              <path
                d="M40 4 L74 18 V44 C74 66 59 83 40 90 C21 83 6 66 6 44 V18 Z"
                fill="#0b1220"
                stroke="url(#shg)"
                strokeWidth="3.5"
              />
              <path
                d="M24 46 L35 57 L57 34"
                fill="none"
                stroke="#34d399"
                strokeWidth="5"
                strokeLinecap="round"
                strokeLinejoin="round"
              />
            </svg>
            <div style={{ textAlign: 'left' }}>
              <div
                style={{
                  display: 'inline-block',
                  padding: '6px 16px',
                  borderRadius: 999,
                  background: 'rgba(52, 211, 153, 0.15)',
                  border: '1px solid #34d399',
                  color: '#6ee7b7',
                  fontFamily: FONT_MONO,
                  fontSize: 17,
                  fontWeight: 700,
                  marginBottom: 10,
                }}
              >
                MIT License · Open Source v3.0
              </div>
              <div style={{ fontSize: 64, fontWeight: 900, color: '#f8fafc', letterSpacing: 1 }}>
                winws-dpi-shield
              </div>
            </div>
          </div>

          <div
            style={{
              fontSize: 30,
              color: '#cbd5e1',
              maxWidth: 1100,
              lineHeight: 1.45,
              marginBottom: 42,
              opacity: titleIn,
              transform: `translateY(${(1 - titleIn) * 18}px)`,
            }}
          >
            面向 Windows 受限网络出口的<span style={{ color: PALETTE.cyan, fontWeight: 700 }}>多引擎 DPI 解同步编排器</span>
            <br />
            零隐私硬编码 · 原生防提权 ACL 加固 · 实测生产级高可用
          </div>

          <div style={{ display: 'flex', flexWrap: 'wrap', justifyContent: 'center', gap: 18 }}>
            {pills.map((pill, i) => {
              const p = spring({ frame: frame - pill.delay, fps, config: { damping: 14, stiffness: 180 } });
              return (
                <div
                  key={i}
                  style={{
                    padding: '14px 26px',
                    borderRadius: 14,
                    background: 'rgba(15, 23, 42, 0.92)',
                    border: `1.5px solid ${pill.color}88`,
                    color: '#f1f5f9',
                    fontSize: 21,
                    fontWeight: 700,
                    boxShadow: `0 6px 24px ${pill.color}22`,
                    transform: `translateY(${(1 - p) * 20}px) scale(${0.9 + 0.1 * p})`,
                    opacity: p,
                  }}
                >
                  <span style={{ color: pill.color, marginRight: 10 }}>●</span>
                  {pill.label}
                </div>
              );
            })}
          </div>
        </div>
      </div>

      <SubtitleBar text={subtitle} accentColor={PALETTE.cyan} />
    </div>
  );
};
