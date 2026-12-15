import React from 'react';
import { interpolate, spring, useCurrentFrame, useVideoConfig } from 'remotion';
import { FONT_MONO, FONT_SANS, KineticHeadline } from '../components/PrismUI';

export const Act1CampusPain: React.FC = () => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  const cardIn = spring({ frame, fps, config: { damping: 14, stiffness: 180 } });
  const laserY = ((frame * 14) % 1080);
  const pulse = 0.75 + 0.25 * Math.sin(frame * 0.45);
  const swapBeat = frame >= 84;

  const deadNodes = [
    { name: '香港高速 · Relay-01', proto: 'AnyTLS', status: 'Timeout', sub: '握手超时' },
    { name: '东京节点 · Edge-02', proto: 'VLESS', status: '27 KB 卡死', sub: '连接中断' },
    { name: '新加坡 · Node-03', proto: 'Trojan', status: 'Timeout', sub: '反复重连' },
    { name: '自动优选 · Fallback', proto: 'Clash', status: '被拉黑', sub: '全线飘红' },
  ];

  return (
    <div style={{ position: 'absolute', inset: 0, display: 'flex', alignItems: 'center', justifyContent: 'center', fontFamily: FONT_SANS }}>
      {/* Red Campus Firewall Laser Sweep */}
      <div
        style={{
          position: 'absolute',
          left: 0,
          right: 0,
          top: laserY,
          height: 4,
          background: 'linear-gradient(90deg, transparent, #ef4444, #fb7185, transparent)',
          boxShadow: '0 0 32px #ef4444',
          opacity: 0.75,
        }}
      />

      <div style={{ width: 1520, display: 'flex', alignItems: 'center', justifyContent: 'space-between', gap: 56 }}>
        {/* Left: Bold Kinetic Headline */}
        <div style={{ flex: 1 }}>
          <div
            style={{
              display: 'inline-block',
              padding: '8px 20px',
              borderRadius: 999,
              background: 'rgba(239, 68, 68, 0.16)',
              border: '1.5px solid rgba(248, 113, 113, 0.6)',
              color: '#fda4af',
              fontSize: 20,
              fontWeight: 800,
              marginBottom: 24,
              opacity: pulse,
            }}
          >
            ⚠ 校园网封锁拦截检测
          </div>

          {!swapBeat ? (
            <KineticHeadline
              startFrame={0}
              fontSize={74}
              gradient="linear-gradient(120deg, #ffffff 15%, #fda4af 60%, #ef4444 100%)"
            >
              <div style={{ textAlign: 'left' }}>
                校园网封锁魔法？
                <br />
                Clash 节点全红超时？
              </div>
            </KineticHeadline>
          ) : (
            <KineticHeadline
              startFrame={84}
              fontSize={68}
              gradient="linear-gradient(120deg, #ffffff 10%, #fb7185 55%, #f59e0b 100%)"
            >
              <div style={{ textAlign: 'left' }}>
                27KB 断流 · 越切越黑
                <br />
                难道无解了？
              </div>
            </KineticHeadline>
          )}
        </div>

        {/* Right: 3D Tilted Red Clash Node Wall */}
        <div
          style={{
            width: 660,
            padding: '28px 30px',
            borderRadius: 28,
            background: 'rgba(24, 10, 16, 0.85)',
            backdropFilter: 'blur(24px)',
            border: '2px solid rgba(248, 113, 113, 0.48)',
            boxShadow: '0 32px 80px rgba(239, 68, 68, 0.25)',
            transform: `perspective(1200px) rotateY(-10deg) rotateX(4deg) scale(${0.9 + 0.1 * cardIn})`,
            opacity: cardIn,
          }}
        >
          <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: 20 }}>
            <span style={{ fontSize: 22, fontWeight: 800, color: '#f8fafc' }}>Clash 代理节点测速</span>
            <span style={{ fontFamily: FONT_MONO, fontSize: 16, color: '#f87171', fontWeight: 700, opacity: pulse }}>
              ● 全部不可用
            </span>
          </div>

          <div style={{ display: 'flex', flexDirection: 'column', gap: 14 }}>
            {deadNodes.map((n, i) => {
              const itemP = spring({ frame: frame - (12 + i * 10), fps, config: { damping: 16, stiffness: 190 } });
              return (
                <div
                  key={n.name}
                  style={{
                    padding: '16px 20px',
                    borderRadius: 16,
                    background: 'rgba(42, 14, 22, 0.88)',
                    border: '1px solid rgba(248, 113, 113, 0.3)',
                    display: 'flex',
                    justifyContent: 'space-between',
                    alignItems: 'center',
                    opacity: itemP,
                    transform: `translateX(${(1 - itemP) * 30}px)`,
                  }}
                >
                  <div>
                    <div style={{ fontSize: 21, fontWeight: 700, color: '#f1f5f9' }}>{n.name}</div>
                    <div style={{ fontFamily: FONT_MONO, fontSize: 14, color: '#94a3b8' }}>{n.proto} · {n.sub}</div>
                  </div>
                  <div
                    style={{
                      fontFamily: FONT_MONO,
                      fontSize: 18,
                      fontWeight: 800,
                      color: '#fb7185',
                      padding: '6px 14px',
                      borderRadius: 10,
                      background: 'rgba(239, 68, 68, 0.2)',
                    }}
                  >
                    {n.status}
                  </div>
                </div>
              );
            })}
          </div>
        </div>
      </div>
    </div>
  );
};
