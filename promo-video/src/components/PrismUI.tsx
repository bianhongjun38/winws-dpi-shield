import React from 'react';
import { interpolate, spring, useCurrentFrame, useVideoConfig } from 'remotion';

export const FONT_SANS = "'Microsoft YaHei', 'PingFang SC', 'Segoe UI', sans-serif";
export const FONT_MONO = "'Cascadia Code', 'Consolas', monospace";

export const clamp01 = (v: number) => Math.max(0, Math.min(1, v));

const PARTICLES = Array.from({ length: 36 }).map((_, i) => ({
  id: i,
  x: ((i * 197 + 53) % 1920),
  y: ((i * 313 + 97) % 1080),
  size: 2 + (i % 4) * 1.4,
  speedY: 0.45 + (i % 5) * 0.28,
  speedX: ((i % 3) - 1) * 0.25,
  phase: i * 0.7,
}));

/**
 * Velvet dark cosmic backdrop with 3D aurora ribbons, floating stardust, and beat pulse.
 * Shifts seamlessly from crimson campus-lockdown tension (frames 0..168) to vibrant cyan/violet/emerald prism.
 */
export const PrismAuroraBg: React.FC<{ dropFrame?: number }> = ({ dropFrame = 168 }) => {
  const frame = useCurrentFrame();
  const beatPhase = (frame / 14.0625) % 1; // 128 BPM @ 30fps
  const beatKick = Math.exp(-5.5 * beatPhase);

  const dropMix = interpolate(frame, [dropFrame - 6, dropFrame + 14], [0, 1], {
    extrapolateLeft: 'clamp',
    extrapolateRight: 'clamp',
  });

  const rot1 = frame * 0.22;
  const rot2 = -frame * 0.16;

  return (
    <div
      style={{
        position: 'absolute',
        inset: 0,
        background: 'radial-gradient(ellipse at 50% 45%, #0b1124 0%, #03050c 78%)',
        overflow: 'hidden',
      }}
    >
      {/* Dynamic Aurora Ribbon 1 */}
      <div
        style={{
          position: 'absolute',
          left: -260,
          top: -220,
          width: 1400,
          height: 900,
          borderRadius: '44% 56% 62% 38%',
          background:
            dropMix < 0.5
              ? 'radial-gradient(circle, rgba(244, 63, 94, 0.36) 0%, rgba(225, 29, 72, 0) 68%)'
              : 'radial-gradient(circle, rgba(139, 92, 246, 0.42) 0%, rgba(56, 189, 248, 0.16) 45%, rgba(0,0,0,0) 72%)',
          filter: 'blur(75px)',
          transform: `rotate(${rot1}deg) scale(${1 + 0.08 * beatKick})`,
        }}
      />

      {/* Dynamic Aurora Ribbon 2 */}
      <div
        style={{
          position: 'absolute',
          right: -240,
          bottom: -240,
          width: 1350,
          height: 920,
          borderRadius: '58% 42% 38% 62%',
          background:
            dropMix < 0.5
              ? 'radial-gradient(circle, rgba(249, 115, 22, 0.24) 0%, rgba(0, 0, 0, 0) 68%)'
              : 'radial-gradient(circle, rgba(16, 185, 129, 0.36) 0%, rgba(0, 240, 255, 0.22) 45%, rgba(0,0,0,0) 72%)',
          filter: 'blur(80px)',
          transform: `rotate(${rot2}deg) scale(${1 + 0.1 * beatKick})`,
        }}
      />

      {/* Subtle horizon sheen */}
      <div
        style={{
          position: 'absolute',
          inset: 0,
          background:
            dropMix > 0.3
              ? `radial-gradient(circle at 50% 50%, rgba(56, 189, 248, ${0.08 + 0.08 * beatKick}) 0%, transparent 62%)`
              : `radial-gradient(circle at 50% 50%, rgba(239, 68, 68, ${0.08 + 0.1 * beatKick}) 0%, transparent 62%)`,
        }}
      />

      {/* Floating Luminous Stardust */}
      {PARTICLES.map((p) => {
        const y = (p.y - frame * p.speedY + 1080) % 1080;
        const x = (p.x + Math.sin(frame * 0.03 + p.phase) * 28 + 1920) % 1920;
        const alpha = (0.3 + 0.5 * Math.sin(frame * 0.08 + p.phase)) * (0.45 + 0.55 * dropMix);
        const color = p.id % 3 === 0 ? '#38bdf8' : p.id % 3 === 1 ? '#a78bfa' : '#34d399';
        return (
          <div
            key={p.id}
            style={{
              position: 'absolute',
              left: x,
              top: y,
              width: p.size,
              height: p.size,
              borderRadius: '50%',
              background: dropMix < 0.3 ? '#fb7185' : color,
              opacity: clamp01(alpha),
              boxShadow: `0 0 ${p.size * 3}px ${dropMix < 0.3 ? '#fb7185' : color}`,
            }}
          />
        );
      })}
    </div>
  );
};

export const ShockwaveRing: React.FC<{ startFrame: number; color?: string; maxScale?: number }> = ({
  startFrame,
  color = '#38bdf8',
  maxScale = 3.2,
}) => {
  const frame = useCurrentFrame();
  if (frame < startFrame || frame > startFrame + 28) return null;
  const p = (frame - startFrame) / 28;
  return (
    <div
      style={{
        position: 'absolute',
        left: '50%',
        top: '50%',
        width: 360,
        height: 360,
        borderRadius: '50%',
        border: `3px solid ${color}`,
        boxShadow: `0 0 40px ${color}`,
        transform: `translate(-50%, -50%) scale(${0.3 + p * maxScale})`,
        opacity: (1 - p) * 0.85,
        pointerEvents: 'none',
      }}
    />
  );
};

/**
 * Metallic swept gradient headline with crisp pop.
 */
export const KineticHeadline: React.FC<{
  children: React.ReactNode;
  startFrame?: number;
  fontSize?: number;
  gradient?: string;
}> = ({
  children,
  startFrame = 0,
  fontSize = 72,
  gradient = 'linear-gradient(120deg, #ffffff 10%, #7dd3fc 42%, #c4b5fd 68%, #6ee7b7 95%)',
}) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const pop = spring({ frame: frame - startFrame, fps, config: { damping: 14, stiffness: 210 } });
  const blur = (1 - clamp01(pop)) * 12;

  return (
    <div
      style={{
        fontFamily: FONT_SANS,
        fontSize,
        fontWeight: 900,
        letterSpacing: -1,
        lineHeight: 1.15,
        background: gradient,
        WebkitBackgroundClip: 'text',
        WebkitTextFillColor: 'transparent',
        opacity: clamp01(pop),
        filter: `blur(${blur.toFixed(1)}px) drop-shadow(0 10px 30px rgba(56, 189, 248, 0.25))`,
        transform: `scale(${0.86 + 0.14 * pop}) translateY(${(1 - pop) * 20}px)`,
        textAlign: 'center',
      }}
    >
      {children}
    </div>
  );
};

export const PrismShield: React.FC<{ size?: number }> = ({ size = 156 }) => {
  const frame = useCurrentFrame();
  const sweep = ((frame * 6) % 260) - 80;
  const ringRot = frame * 1.4;

  return (
    <div style={{ position: 'relative', width: size * 1.5, height: size * 1.5, display: 'flex', alignItems: 'center', justifyContent: 'center' }}>
      {/* Rotating orbital prism ring */}
      <div
        style={{
          position: 'absolute',
          inset: 0,
          borderRadius: '50%',
          border: '2px dashed rgba(56, 189, 248, 0.45)',
          transform: `rotate(${ringRot}deg)`,
        }}
      />
      <div
        style={{
          position: 'absolute',
          inset: 16,
          borderRadius: '50%',
          border: '1.5px solid rgba(167, 139, 250, 0.35)',
          transform: `rotate(${-ringRot * 1.3}deg)`,
        }}
      />
      <div
        style={{
          position: 'absolute',
          width: size * 1.15,
          height: size * 1.15,
          borderRadius: '50%',
          background: 'radial-gradient(circle, rgba(56, 189, 248, 0.45) 0%, transparent 70%)',
          filter: 'blur(20px)',
        }}
      />
      <svg width={size} height={size * 1.12} viewBox="0 0 100 112" style={{ filter: 'drop-shadow(0 0 26px rgba(56,189,248,0.55))' }}>
        <defs>
          <linearGradient id="prismFill" x1="0%" y1="0%" x2="100%" y2="100%">
            <stop offset="0%" stopColor="#00f0ff" />
            <stop offset="50%" stopColor="#8b5cf6" />
            <stop offset="100%" stopColor="#10b981" />
          </linearGradient>
          <linearGradient id="prismSweep" x1="0%" y1="0%" x2="100%" y2="0%">
            <stop offset="0%" stopColor="rgba(255,255,255,0)" />
            <stop offset="50%" stopColor="rgba(255,255,255,0.72)" />
            <stop offset="100%" stopColor="rgba(255,255,255,0)" />
          </linearGradient>
          <clipPath id="prismClip">
            <path d="M50 4 L92 22 V52 C92 79 73 100 50 108 C27 100 8 79 8 52 V22 Z" />
          </clipPath>
        </defs>
        <path
          d="M50 4 L92 22 V52 C92 79 73 100 50 108 C27 100 8 79 8 52 V22 Z"
          fill="url(#prismFill)"
          stroke="rgba(255,255,255,0.92)"
          strokeWidth="2.8"
        />
        <g clipPath="url(#prismClip)">
          <rect x={sweep} y="-10" width="40" height="130" fill="url(#prismSweep)" transform="rotate(24 50 56)" />
        </g>
        <path
          d="M31 56 L45 70 L70 42"
          fill="none"
          stroke="#ffffff"
          strokeWidth="7"
          strokeLinecap="round"
          strokeLinejoin="round"
        />
      </svg>
    </div>
  );
};

export const TrailCursor: React.FC<{
  points: { frame: number; x: number; y: number; click?: boolean }[];
}> = ({ points }) => {
  const frame = useCurrentFrame();
  if (points.length === 0) return null;

  const getPos = (f: number) => {
    if (f <= points[0].frame) return { x: points[0].x, y: points[0].y };
    const last = points[points.length - 1];
    if (f >= last.frame) return { x: last.x, y: last.y };
    for (let i = 0; i < points.length - 1; i++) {
      const a = points[i];
      const b = points[i + 1];
      if (f >= a.frame && f <= b.frame) {
        const t = (f - a.frame) / Math.max(1, b.frame - a.frame);
        const s = t * t * (3 - 2 * t);
        return { x: a.x + (b.x - a.x) * s, y: a.y + (b.y - a.y) * s };
      }
    }
    return { x: last.x, y: last.y };
  };

  const cur = getPos(frame);
  let clickScale = 1;
  let ripple = 0;
  for (const pt of points) {
    if (pt.click && frame >= pt.frame && frame <= pt.frame + 18) {
      const d = frame - pt.frame;
      clickScale = d < 5 ? 0.8 : 1;
      ripple = d / 18;
      break;
    }
  }

  return (
    <>
      {[6, 4, 2].map((lag, idx) => {
        const p = getPos(frame - lag * 0.7);
        return (
          <div
            key={lag}
            style={{
              position: 'absolute',
              left: p.x,
              top: p.y,
              width: 14 - idx * 2,
              height: 14 - idx * 2,
              borderRadius: '50%',
              background: '#38bdf8',
              opacity: 0.16 * (idx + 1),
              filter: 'blur(4px)',
              pointerEvents: 'none',
              zIndex: 58,
            }}
          />
        );
      })}
      <div
        style={{
          position: 'absolute',
          left: cur.x,
          top: cur.y,
          transform: `translate(-4px, -4px) scale(${clickScale})`,
          pointerEvents: 'none',
          zIndex: 60,
        }}
      >
        {ripple > 0 && (
          <div
            style={{
              position: 'absolute',
              left: -22,
              top: -22,
              width: 52,
              height: 52,
              borderRadius: '50%',
              border: '3px solid #34d399',
              boxShadow: '0 0 20px #34d399',
              transform: `scale(${0.4 + ripple * 2.1})`,
              opacity: 1 - ripple,
            }}
          />
        )}
        <svg width="36" height="40" viewBox="0 0 28 32" style={{ filter: 'drop-shadow(0 0 12px rgba(56,189,248,0.85))' }}>
          <path
            d="M3 2 L24 14 L14 17 L18 27 L14 29 L10 19 L3 24 Z"
            fill="#ffffff"
            stroke="#0284c7"
            strokeWidth="2"
            strokeLinejoin="round"
          />
        </svg>
      </div>
    </>
  );
};
