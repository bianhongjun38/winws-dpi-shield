import React from 'react';
import { interpolate, spring, useCurrentFrame, useVideoConfig } from 'remotion';

export const FONT_SANS = "'Microsoft YaHei', 'PingFang SC', 'Segoe UI', sans-serif";
export const FONT_MONO = "'Cascadia Code', 'Consolas', monospace";

export const clamp01 = (v: number) => Math.max(0, Math.min(1, v));

/**
 * Warm pearl-white canvas with organic floating aurora spheres.
 * Smoothly shifts from soft coral-rose (pain hook) to luminous lilac/sky/mint (solution).
 */
export const AuroraCanvas: React.FC<{ painEndFrame: number }> = ({ painEndFrame }) => {
  const frame = useCurrentFrame();
  const calmMix = interpolate(frame, [painEndFrame - 12, painEndFrame + 24], [0, 1], {
    extrapolateLeft: 'clamp',
    extrapolateRight: 'clamp',
  });

  const drift1X = Math.sin(frame * 0.012) * 90;
  const drift1Y = Math.cos(frame * 0.01) * 60;
  const drift2X = Math.cos(frame * 0.009) * 110;
  const drift2Y = Math.sin(frame * 0.013) * 70;
  const drift3X = Math.sin(frame * 0.015 + 1.4) * 80;
  const drift3Y = Math.cos(frame * 0.011 + 0.8) * 65;

  // Pain blush fades out smoothly into serene sky/lilac/peach aurora
  const roseOpacity = 0.55 * (1 - calmMix) + 0.24 * calmMix;
  const skyOpacity = 0.22 * (1 - calmMix) + 0.62 * calmMix;

  return (
    <div
      style={{
        position: 'absolute',
        inset: 0,
        background: 'linear-gradient(155deg, #fbfcff 0%, #f3f6fd 52%, #eef4ff 100%)',
        overflow: 'hidden',
      }}
    >
      {/* Blob 1: Lilac / Coral */}
      <div
        style={{
          position: 'absolute',
          left: 140 + drift1X,
          top: -120 + drift1Y,
          width: 780,
          height: 780,
          borderRadius: '50%',
          background:
            calmMix < 0.5
              ? 'radial-gradient(circle, rgba(251, 113, 133, 0.42) 0%, rgba(251, 113, 133, 0) 70%)'
              : 'radial-gradient(circle, rgba(167, 139, 250, 0.40) 0%, rgba(167, 139, 250, 0) 70%)',
          filter: 'blur(70px)',
          opacity: 0.72,
        }}
      />
      {/* Blob 2: Glacier Sky */}
      <div
        style={{
          position: 'absolute',
          right: -120 + drift2X,
          top: 60 + drift2Y,
          width: 860,
          height: 860,
          borderRadius: '50%',
          background: 'radial-gradient(circle, rgba(56, 189, 248, 0.42) 0%, rgba(56, 189, 248, 0) 72%)',
          filter: 'blur(80px)',
          opacity: skyOpacity,
        }}
      />
      {/* Blob 3: Soft Rose / Peach */}
      <div
        style={{
          position: 'absolute',
          left: 420 + drift3X,
          bottom: -240 + drift3Y,
          width: 820,
          height: 820,
          borderRadius: '50%',
          background: 'radial-gradient(circle, rgba(251, 191, 36, 0.25) 0%, rgba(244, 114, 182, 0.22) 45%, rgba(244, 114, 182, 0) 74%)',
          filter: 'blur(75px)',
          opacity: roseOpacity + 0.25,
        }}
      />
      {/* Blob 4: Fresh Mint */}
      <div
        style={{
          position: 'absolute',
          right: 260 - drift1X * 0.7,
          bottom: -180 - drift2Y * 0.5,
          width: 680,
          height: 680,
          borderRadius: '50%',
          background: 'radial-gradient(circle, rgba(52, 211, 153, 0.34) 0%, rgba(52, 211, 153, 0) 70%)',
          filter: 'blur(72px)',
          opacity: calmMix * 0.65,
        }}
      />
    </div>
  );
};

/**
 * Single centered liquid-frosted glass stage with specular highlight border.
 */
export const GlassStage: React.FC<{
  width?: number;
  height?: number;
  borderRadius?: number;
  tint?: string;
  children: React.ReactNode;
}> = ({
  width = 1480,
  height = 740,
  borderRadius = 40,
  tint = 'rgba(255, 255, 255, 0.72)',
  children,
}) => {
  return (
    <div
      style={{
        position: 'absolute',
        inset: 0,
        display: 'flex',
        alignItems: 'center',
        justifyContent: 'center',
        paddingBottom: 38,
      }}
    >
      <div
        style={{
          width,
          height,
          borderRadius,
          background: tint,
          backdropFilter: 'blur(32px)',
          WebkitBackdropFilter: 'blur(32px)',
          border: '1.5px solid rgba(255, 255, 255, 0.92)',
          boxShadow:
            '0 32px 90px rgba(15, 23, 42, 0.08), 0 8px 24px rgba(59, 130, 246, 0.06), inset 0 1px 0 rgba(255, 255, 255, 0.95)',
          position: 'relative',
          overflow: 'hidden',
          display: 'flex',
          flexDirection: 'column',
          alignItems: 'center',
          justifyContent: 'center',
        }}
      >
        {children}
      </div>
    </div>
  );
};

/**
 * Apple/Linear style content swap with gentle spring + blur clearance.
 */
export const BlurReveal: React.FC<{
  startFrame: number;
  endFrame?: number;
  dy?: number;
  children: React.ReactNode;
  style?: React.CSSProperties;
}> = ({ startFrame, endFrame, dy = 24, children, style }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  const enter = spring({
    frame: frame - startFrame,
    fps,
    config: { damping: 18, stiffness: 140 },
  });
  const exit =
    endFrame !== undefined
      ? interpolate(frame, [endFrame - 10, endFrame], [0, 1], {
          extrapolateLeft: 'clamp',
          extrapolateRight: 'clamp',
        })
      : 0;

  if (frame < startFrame || (endFrame !== undefined && frame > endFrame + 2)) {
    return null;
  }

  const opacity = clamp01(enter) * (1 - exit);
  const blur = (1 - clamp01(enter)) * 10 + exit * 12;
  const translateY = (1 - clamp01(enter)) * dy - exit * 14;

  return (
    <div
      style={{
        opacity,
        filter: `blur(${blur.toFixed(2)}px)`,
        transform: `translateY(${translateY.toFixed(2)}px)`,
        ...style,
      }}
    >
      {children}
    </div>
  );
};

export const ShieldJewel: React.FC<{ size?: number; glowColor?: string }> = ({
  size = 128,
  glowColor = '#38bdf8',
}) => {
  const frame = useCurrentFrame();
  const shimmerX = ((frame * 3) % 220) - 60;

  return (
    <div style={{ position: 'relative', width: size, height: size * 1.12, display: 'inline-flex', alignItems: 'center', justifyContent: 'center' }}>
      <div
        style={{
          position: 'absolute',
          inset: -18,
          borderRadius: '50%',
          background: `radial-gradient(circle, ${glowColor}44 0%, transparent 70%)`,
          filter: 'blur(16px)',
        }}
      />
      <svg width={size} height={size * 1.12} viewBox="0 0 100 112" style={{ filter: 'drop-shadow(0 16px 28px rgba(14, 165, 233, 0.22))' }}>
        <defs>
          <linearGradient id="jewelBody" x1="0%" y1="0%" x2="100%" y2="100%">
            <stop offset="0%" stopColor="#38bdf8" />
            <stop offset="50%" stopColor="#6366f1" />
            <stop offset="100%" stopColor="#34d399" />
          </linearGradient>
          <linearGradient id="jewelHighlight" x1="0%" y1="0%" x2="100%" y2="0%">
            <stop offset="0%" stopColor="rgba(255,255,255,0)" />
            <stop offset="50%" stopColor="rgba(255,255,255,0.55)" />
            <stop offset="100%" stopColor="rgba(255,255,255,0)" />
          </linearGradient>
          <clipPath id="shieldClip">
            <path d="M50 5 L90 22 V52 C90 79 72 99 50 107 C28 99 10 79 10 52 V22 Z" />
          </clipPath>
        </defs>
        <path
          d="M50 5 L90 22 V52 C90 79 72 99 50 107 C28 99 10 79 10 52 V22 Z"
          fill="url(#jewelBody)"
          stroke="rgba(255,255,255,0.9)"
          strokeWidth="3"
        />
        <g clipPath="url(#shieldClip)">
          <rect x={shimmerX} y="0" width="38" height="120" fill="url(#jewelHighlight)" transform="rotate(22 50 56)" />
        </g>
        <path
          d="M32 56 L45 69 L69 42"
          fill="none"
          stroke="#ffffff"
          strokeWidth="6.5"
          strokeLinecap="round"
          strokeLinejoin="round"
        />
      </svg>
    </div>
  );
};

export const OdometerNumber: React.FC<{
  from?: number;
  to: number;
  startFrame: number;
  durationFrames?: number;
  decimals?: number;
  suffix?: string;
  gradient?: string;
  fontSize?: number;
}> = ({
  from = 0,
  to,
  startFrame,
  durationFrames = 34,
  decimals = 0,
  suffix = '',
  gradient = 'linear-gradient(135deg, #0284c7 0%, #6366f1 55%, #10b981 100%)',
  fontSize = 144,
}) => {
  const frame = useCurrentFrame();
  const raw = interpolate(frame, [startFrame, startFrame + durationFrames], [0, 1], {
    extrapolateLeft: 'clamp',
    extrapolateRight: 'clamp',
  });
  const eased = 1 - Math.pow(1 - raw, 3.2);
  const val = from + (to - from) * eased;
  const formatted = decimals > 0 ? val.toFixed(decimals) : Math.round(val).toLocaleString('en-US');

  return (
    <span
      style={{
        fontFamily: FONT_SANS,
        fontSize,
        fontWeight: 900,
        letterSpacing: -2,
        background: gradient,
        WebkitBackgroundClip: 'text',
        WebkitTextFillColor: 'transparent',
        fontVariantNumeric: 'tabular-nums',
        lineHeight: 1.08,
      }}
    >
      {formatted}
      {suffix}
    </span>
  );
};

export const SilkCursor: React.FC<{
  points: { frame: number; x: number; y: number; click?: boolean }[];
}> = ({ points }) => {
  const frame = useCurrentFrame();
  if (points.length === 0) return null;

  let x = points[0].x;
  let y = points[0].y;
  let vx = 0;

  if (frame >= points[points.length - 1].frame) {
    x = points[points.length - 1].x;
    y = points[points.length - 1].y;
  } else {
    for (let i = 0; i < points.length - 1; i++) {
      const a = points[i];
      const b = points[i + 1];
      if (frame >= a.frame && frame <= b.frame) {
        const dt = Math.max(1, b.frame - a.frame);
        const t = (frame - a.frame) / dt;
        const smooth = t * t * (3 - 2 * t);
        x = a.x + (b.x - a.x) * smooth;
        y = a.y + (b.y - a.y) * smooth;
        vx = ((b.x - a.x) / dt) * 6 * t * (1 - t);
        break;
      }
    }
  }

  let scale = 1;
  let ripple = 0;
  for (const pt of points) {
    if (pt.click && frame >= pt.frame && frame <= pt.frame + 20) {
      const d = frame - pt.frame;
      scale = d < 6 ? 0.84 : 1;
      ripple = d / 20;
      break;
    }
  }

  const lean = Math.max(-12, Math.min(12, vx * 0.45));

  return (
    <div
      style={{
        position: 'absolute',
        left: x,
        top: y,
        pointerEvents: 'none',
        transform: `translate(-5px, -4px) rotate(${lean.toFixed(1)}deg) scale(${scale})`,
        zIndex: 60,
      }}
    >
      {ripple > 0 && (
        <div
          style={{
            position: 'absolute',
            left: -20,
            top: -20,
            width: 48,
            height: 48,
            borderRadius: '50%',
            border: '2.5px solid rgba(99, 102, 241, 0.75)',
            transform: `scale(${0.5 + ripple * 2.1})`,
            opacity: 1 - ripple,
          }}
        />
      )}
      <svg width="34" height="38" viewBox="0 0 28 32" style={{ filter: 'drop-shadow(0 6px 12px rgba(15, 23, 42, 0.22))' }}>
        <path
          d="M3 2 L24 14 L14 17 L18 27 L14 29 L10 19 L3 24 Z"
          fill="#0f172a"
          stroke="#ffffff"
          strokeWidth="2.2"
          strokeLinejoin="round"
        />
      </svg>
    </div>
  );
};

export const FloatingCaption: React.FC<{
  captions: { startFrame: number; endFrame: number; text: string }[];
}> = ({ captions }) => {
  const frame = useCurrentFrame();
  const active = captions.find((c) => frame >= c.startFrame && frame <= c.endFrame);
  if (!active) return null;

  const fadeIn = interpolate(frame, [active.startFrame, active.startFrame + 8], [0, 1], {
    extrapolateLeft: 'clamp',
    extrapolateRight: 'clamp',
  });
  const fadeOut = interpolate(frame, [active.endFrame - 8, active.endFrame], [1, 0], {
    extrapolateLeft: 'clamp',
    extrapolateRight: 'clamp',
  });

  return (
    <div
      style={{
        position: 'absolute',
        bottom: 34,
        left: 160,
        right: 160,
        display: 'flex',
        justifyContent: 'center',
        opacity: fadeIn * fadeOut,
        zIndex: 50,
      }}
    >
      <div
        style={{
          padding: '12px 32px',
          borderRadius: 999,
          background: 'rgba(255, 255, 255, 0.84)',
          backdropFilter: 'blur(20px)',
          WebkitBackdropFilter: 'blur(20px)',
          border: '1px solid rgba(255, 255, 255, 0.95)',
          boxShadow: '0 10px 30px rgba(15, 23, 42, 0.08)',
          fontFamily: FONT_SANS,
          fontSize: 24,
          fontWeight: 600,
          color: '#1e293b',
          letterSpacing: 0.4,
        }}
      >
        {active.text}
      </div>
    </div>
  );
};
