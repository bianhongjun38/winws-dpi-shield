import React from 'react';
import { interpolate, spring, useCurrentFrame, useVideoConfig } from 'remotion';

export const FONT_SANS = "'Microsoft YaHei', 'PingFang SC', 'Segoe UI', sans-serif";
export const FONT_MONO = "'Cascadia Code', 'Consolas', 'Courier New', monospace";

export const PALETTE = {
  bg: '#070b14',
  panel: 'rgba(15, 23, 42, 0.86)',
  panelStrong: 'rgba(13, 21, 38, 0.94)',
  border: 'rgba(56, 189, 248, 0.25)',
  cyan: '#38bdf8',
  teal: '#22d3ee',
  green: '#34d399',
  amber: '#fbbf24',
  red: '#f87171',
  purple: '#a78bfa',
  text: '#f8fafc',
  muted: '#94a3b8',
};

export const clamp01 = (v: number) => Math.max(0, Math.min(1, v));

export const Backdrop: React.FC<{ accentColor?: string; pulseRed?: boolean }> = ({
  accentColor = PALETTE.cyan,
  pulseRed = false,
}) => {
  const frame = useCurrentFrame();
  const drift = (frame * 0.45) % 48;
  const pulse = pulseRed ? 0.14 + 0.08 * Math.sin(frame * 0.25) : 0.1;

  return (
    <div
      style={{
        position: 'absolute',
        inset: 0,
        background: `radial-gradient(circle at 20% 20%, ${accentColor}22 0%, transparent 45%), radial-gradient(circle at 82% 78%, #0ea5e918 0%, transparent 50%), linear-gradient(145deg, #060913 0%, #0b1222 55%, #081526 100%)`,
        overflow: 'hidden',
      }}
    >
      <div
        style={{
          position: 'absolute',
          inset: -60,
          backgroundImage: `linear-gradient(to right, rgba(148,163,184,0.06) 1px, transparent 1px), linear-gradient(to bottom, rgba(148,163,184,0.06) 1px, transparent 1px)`,
          backgroundSize: '48px 48px',
          transform: `translate(${drift}px, ${drift * 0.5}px)`,
        }}
      />
      <div
        style={{
          position: 'absolute',
          inset: 0,
          background: pulseRed
            ? `radial-gradient(circle at 50% 45%, rgba(239, 68, 68, ${pulse}) 0%, transparent 65%)`
            : `radial-gradient(circle at 50% 45%, ${accentColor}14 0%, transparent 65%)`,
        }}
      />
    </div>
  );
};

export const ActIndicator: React.FC<{ index: number; total: number; label: string; color?: string }> = ({
  index,
  total,
  label,
  color = PALETTE.cyan,
}) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const pop = spring({ frame, fps, config: { damping: 18, stiffness: 180 } });

  return (
    <div
      style={{
        position: 'absolute',
        top: 34,
        left: 64,
        right: 64,
        display: 'flex',
        justifyContent: 'space-between',
        alignItems: 'center',
        fontFamily: FONT_SANS,
        opacity: clamp01(pop * 1.2),
        transform: `translateY(${(1 - pop) * -12}px)`,
      }}
    >
      <div
        style={{
          display: 'flex',
          alignItems: 'center',
          gap: 12,
          padding: '8px 18px',
          borderRadius: 999,
          background: 'rgba(15, 23, 42, 0.78)',
          border: `1px solid ${color}55`,
          boxShadow: `0 6px 24px rgba(0,0,0,0.35)`,
        }}
      >
        <div
          style={{
            width: 10,
            height: 10,
            borderRadius: '50%',
            background: color,
            boxShadow: `0 0 12px ${color}`,
          }}
        />
        <span style={{ color: '#e2e8f0', fontSize: 18, fontWeight: 700, letterSpacing: 0.5 }}>
          winws-dpi-shield
        </span>
        <span style={{ color: '#475569', fontSize: 18 }}>|</span>
        <span style={{ color, fontSize: 17, fontWeight: 700 }}>{label}</span>
      </div>

      <div style={{ display: 'flex', gap: 8, alignItems: 'center' }}>
        {Array.from({ length: total }).map((_, i) => {
          const active = i === index;
          return (
            <div
              key={i}
              style={{
                width: active ? 32 : 10,
                height: 8,
                borderRadius: 999,
                background: active ? color : 'rgba(148, 163, 184, 0.28)',
                boxShadow: active ? `0 0 12px ${color}` : 'none',
              }}
            />
          );
        })}
      </div>
    </div>
  );
};

export const SubtitleBar: React.FC<{ text: string; accentColor?: string }> = ({
  text,
  accentColor = PALETTE.cyan,
}) => {
  const frame = useCurrentFrame();
  const { durationInFrames } = useVideoConfig();
  const fadeIn = interpolate(frame, [0, 10], [0, 1], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' });
  const fadeOut = interpolate(frame, [durationInFrames - 10, durationInFrames], [1, 0], {
    extrapolateLeft: 'clamp',
    extrapolateRight: 'clamp',
  });
  const opacity = fadeIn * fadeOut;

  return (
    <div
      style={{
        position: 'absolute',
        bottom: 34,
        left: 120,
        right: 120,
        display: 'flex',
        justifyContent: 'center',
        opacity,
      }}
    >
      <div
        style={{
          padding: '13px 30px',
          borderRadius: 14,
          background: 'rgba(7, 11, 20, 0.86)',
          border: `1px solid ${accentColor}44`,
          boxShadow: '0 10px 30px rgba(0, 0, 0, 0.55)',
          fontFamily: FONT_SANS,
          fontSize: 25,
          fontWeight: 600,
          color: '#f1f5f9',
          textAlign: 'center',
          letterSpacing: 0.4,
        }}
      >
        {text}
      </div>
    </div>
  );
};

export const Odometer: React.FC<{
  from?: number;
  to: number;
  startFrame: number;
  durationFrames?: number;
  decimals?: number;
  suffix?: string;
  prefix?: string;
  color?: string;
  fontSize?: number;
}> = ({
  from = 0,
  to,
  startFrame,
  durationFrames = 36,
  decimals = 0,
  suffix = '',
  prefix = '',
  color = PALETTE.cyan,
  fontSize = 54,
}) => {
  const frame = useCurrentFrame();
  const raw = interpolate(frame, [startFrame, startFrame + durationFrames], [0, 1], {
    extrapolateLeft: 'clamp',
    extrapolateRight: 'clamp',
  });
  const eased = 1 - Math.pow(1 - raw, 3);
  const val = from + (to - from) * eased;
  const formatted =
    decimals > 0
      ? val.toFixed(decimals)
      : Math.round(val).toLocaleString('en-US');

  return (
    <span
      style={{
        fontFamily: FONT_SANS,
        fontSize,
        fontWeight: 800,
        color,
        fontVariantNumeric: 'tabular-nums',
      }}
    >
      {prefix}
      {formatted}
      {suffix}
    </span>
  );
};

export const AnimatedCursor: React.FC<{
  points: { frame: number; x: number; y: number; click?: boolean }[];
}> = ({ points }) => {
  const frame = useCurrentFrame();
  if (points.length === 0) return null;

  const first = points[0];
  const last = points[points.length - 1];
  let x = first.x;
  let y = first.y;

  if (frame >= last.frame) {
    x = last.x;
    y = last.y;
  } else {
    for (let i = 0; i < points.length - 1; i++) {
      const a = points[i];
      const b = points[i + 1];
      if (frame >= a.frame && frame <= b.frame) {
        const t = (frame - a.frame) / Math.max(1, b.frame - a.frame);
        const smooth = t * t * (3 - 2 * t);
        x = a.x + (b.x - a.x) * smooth;
        y = a.y + (b.y - a.y) * smooth;
        break;
      }
    }
  }

  let clickScale = 1;
  let ripple = 0;
  for (const pt of points) {
    if (pt.click && frame >= pt.frame && frame <= pt.frame + 18) {
      const d = frame - pt.frame;
      clickScale = d < 5 ? 0.82 : 1;
      ripple = d / 18;
      break;
    }
  }

  return (
    <div
      style={{
        position: 'absolute',
        left: x,
        top: y,
        pointerEvents: 'none',
        transform: `translate(-4px, -4px) scale(${clickScale})`,
        zIndex: 50,
      }}
    >
      {ripple > 0 && (
        <div
          style={{
            position: 'absolute',
            left: -18,
            top: -18,
            width: 44,
            height: 44,
            borderRadius: '50%',
            border: '2.5px solid #38bdf8',
            transform: `scale(${0.6 + ripple * 1.9})`,
            opacity: 1 - ripple,
          }}
        />
      )}
      <svg width="34" height="38" viewBox="0 0 28 32" style={{ filter: 'drop-shadow(0 4px 10px rgba(56,189,248,0.55))' }}>
        <path
          d="M3 2 L24 14 L14 17 L18 27 L14 29 L10 19 L3 24 Z"
          fill="#f8fafc"
          stroke="#0284c7"
          strokeWidth="2"
          strokeLinejoin="round"
        />
      </svg>
    </div>
  );
};

export const TerminalLine: React.FC<{
  prompt?: string;
  command: string;
  output?: string;
  outputColor?: string;
  startFrame: number;
  typeFrames?: number;
}> = ({
  prompt = 'PS>',
  command,
  output,
  outputColor = PALETTE.green,
  startFrame,
  typeFrames = 32,
}) => {
  const frame = useCurrentFrame();
  if (frame < startFrame) return null;

  const progress = clamp01((frame - startFrame) / Math.max(1, typeFrames));
  const chars = Math.floor(command.length * progress);
  const shown = command.slice(0, chars);
  const done = chars >= command.length;
  const cursorBlink = !done && Math.floor(frame / 8) % 2 === 0;
  const outOpacity = done
    ? interpolate(frame, [startFrame + typeFrames, startFrame + typeFrames + 8], [0, 1], {
        extrapolateLeft: 'clamp',
        extrapolateRight: 'clamp',
      })
    : 0;

  return (
    <div style={{ marginBottom: 14, fontFamily: FONT_MONO, fontSize: 21, lineHeight: 1.5 }}>
      <div>
        <span style={{ color: PALETTE.cyan, fontWeight: 700, marginRight: 10 }}>{prompt}</span>
        <span style={{ color: '#f8fafc' }}>{shown}</span>
        {cursorBlink && <span style={{ color: PALETTE.cyan }}>▌</span>}
      </div>
      {output && outOpacity > 0 && (
        <div style={{ color: outputColor, opacity: outOpacity, paddingLeft: 44, fontSize: 19, marginTop: 4 }}>
          {output}
        </div>
      )}
    </div>
  );
};
