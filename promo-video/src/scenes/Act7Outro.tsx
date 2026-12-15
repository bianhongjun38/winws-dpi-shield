import React from 'react';
import { spring, useCurrentFrame, useVideoConfig } from 'remotion';
import { ActIndicator, AnimatedCursor, Backdrop, FONT_MONO, FONT_SANS, PALETTE, SubtitleBar } from '../components/SharedUI';

export const Act7Outro: React.FC<{ subtitle: string }> = ({ subtitle }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  const cardIn = spring({ frame, fps, config: { damping: 14, stiffness: 140 } });
  const starClicked = frame >= 125;
  const starPop = spring({ frame: frame - 125, fps, config: { damping: 12, stiffness: 200 } });

  return (
    <div style={{ position: 'relative', width: '100%', height: '100%', fontFamily: FONT_SANS }}>
      <Backdrop accentColor={PALETTE.green} />
      <ActIndicator index={6} total={7} label="07 · MIT 开源发布" color={PALETTE.green} />

      <div style={{ position: 'absolute', inset: 0, display: 'flex', alignItems: 'center', justifyContent: 'center', paddingBottom: 38 }}>
        <div
          style={{
            width: 1320,
            padding: '58px 72px',
            borderRadius: 32,
            background: 'rgba(13, 21, 38, 0.94)',
            border: '2px solid rgba(52, 211, 153, 0.5)',
            boxShadow: '0 32px 96px rgba(16, 185, 129, 0.2)',
            transform: `scale(${0.88 + 0.12 * cardIn})`,
            opacity: cardIn,
            display: 'flex',
            flexDirection: 'column',
            alignItems: 'center',
            textAlign: 'center',
          }}
        >
          <div style={{ fontSize: 66, fontWeight: 900, color: '#f8fafc', marginBottom: 14 }}>
            winws-dpi-shield
          </div>
          <div style={{ fontSize: 28, color: '#cbd5e1', marginBottom: 34 }}>
            <span style={{ color: PALETTE.green, fontWeight: 700 }}>MIT 开源</span> · 零隐私硬编码 · 开箱即用
          </div>

          {/* GitHub Repo Card + Star CTA */}
          <div
            style={{
              display: 'flex',
              alignItems: 'center',
              justifyContent: 'space-between',
              gap: 36,
              padding: '24px 36px',
              borderRadius: 20,
              background: 'rgba(7, 11, 20, 0.9)',
              border: '1.5px solid rgba(56, 189, 248, 0.45)',
              marginBottom: 36,
              width: '100%',
              maxWidth: 1080,
            }}
          >
            <div style={{ textAlign: 'left' }}>
              <div style={{ color: '#94a3b8', fontSize: 17, marginBottom: 6 }}>GitHub Open Source Repository</div>
              <div style={{ fontFamily: FONT_MONO, fontSize: 27, fontWeight: 700, color: PALETTE.cyan }}>
                github.com/bianhongjun38/winws-dpi-shield
              </div>
            </div>

            <div
              style={{
                padding: '16px 32px',
                borderRadius: 14,
                background: starClicked
                  ? 'linear-gradient(135deg, #f59e0b, #fbbf24)'
                  : 'rgba(30, 41, 59, 0.9)',
                border: `2px solid ${starClicked ? '#fde68a' : '#475569'}`,
                color: starClicked ? '#0f172a' : '#f8fafc',
                fontSize: 24,
                fontWeight: 900,
                transform: starClicked ? `scale(${1 + 0.08 * Math.sin(starPop * Math.PI)})` : 'scale(1)',
                boxShadow: starClicked ? '0 0 36px rgba(251, 191, 36, 0.55)' : 'none',
                whiteSpace: 'nowrap',
              }}
            >
              {starClicked ? '★ Starred!' : '☆ Star on GitHub'}
            </div>
          </div>

          <div style={{ display: 'flex', gap: 18 }}>
            {['winws + WinDivert', 'ByeDPI L7', 'CRLF Bridge', 'Watchdog v3', 'SYSTEM ACL 加固'].map((tag) => (
              <span
                key={tag}
                style={{
                  padding: '9px 18px',
                  borderRadius: 999,
                  background: 'rgba(15, 23, 42, 0.85)',
                  border: '1px solid rgba(148, 163, 184, 0.25)',
                  color: '#cbd5e1',
                  fontSize: 18,
                  fontWeight: 600,
                }}
              >
                {tag}
              </span>
            ))}
          </div>
        </div>
      </div>

      <AnimatedCursor
        points={[
          { frame: 40, x: 520, y: 780 },
          { frame: 118, x: 1330, y: 542, click: true },
          { frame: 125, x: 1330, y: 542, click: true },
        ]}
      />

      <SubtitleBar text={subtitle} accentColor={PALETTE.green} />
    </div>
  );
};
