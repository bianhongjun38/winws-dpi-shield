import React from 'react';
import { spring, useCurrentFrame, useVideoConfig } from 'remotion';
import { FONT_MONO, FONT_SANS, KineticHeadline, ShockwaveRing, TrailCursor } from '../components/PrismUI';

export const Act3ClashGreen: React.FC = () => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  const toggleFrame = 34;
  const isOn = frame >= toggleFrame;
  const knobPos = spring({ frame: frame - toggleFrame, fps, config: { damping: 14, stiffness: 220 } });
  const panelZoom = spring({ frame, fps, config: { damping: 15, stiffness: 150 } });

  const nodes = [
    { name: '香港高速 · Relay-01', proto: 'AnyTLS + winws', latency: '182 ms', greenAt: 52 },
    { name: '备用正交 · ByeDPI-02', proto: 'L7 SOCKS5 双引擎', latency: '195 ms', greenAt: 76 },
    { name: 'Edge 加速 · CRLF-03', proto: 'CF XHTTP 破限速', latency: '43.4 Mbps', greenAt: 100 },
    { name: '自动最优 · Fallback', proto: 'Watchdog v3 守护', latency: '畅通 100%', greenAt: 124 },
  ];

  const greenCount = nodes.filter((n) => frame >= n.greenAt).length;

  return (
    <div style={{ position: 'absolute', inset: 0, display: 'flex', flexDirection: 'column', alignItems: 'center', justifyContent: 'center', fontFamily: FONT_SANS }}>
      <ShockwaveRing startFrame={toggleFrame} color="#34d399" maxScale={3.8} />

      <div style={{ marginBottom: 28 }}>
        <KineticHeadline
          startFrame={0}
          fontSize={56}
          gradient="linear-gradient(120deg, #ffffff 15%, #38bdf8 55%, #34d399 100%)"
        >
          一键开启，Clash 节点瞬间全绿
        </KineticHeadline>
      </div>

      {/* 3D Floating Clash Verge / mihomo Glass Panel */}
      <div
        style={{
          width: 1180,
          padding: '32px 38px',
          borderRadius: 30,
          background: 'rgba(10, 18, 34, 0.86)',
          backdropFilter: 'blur(28px)',
          border: `2px solid ${isOn ? 'rgba(52, 211, 153, 0.65)' : 'rgba(248, 113, 113, 0.45)'}`,
          boxShadow: isOn
            ? '0 32px 96px rgba(16, 185, 129, 0.25), 0 0 48px rgba(56, 189, 248, 0.16)'
            : '0 32px 80px rgba(239, 68, 68, 0.2)',
          transform: `perspective(1500px) rotateX(${isOn ? 2 : 5}deg) rotateY(${isOn ? -2 : -5}deg) scale(${0.92 + 0.08 * panelZoom})`,
        }}
      >
        {/* Top Bar with Master Toggle */}
        <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', paddingBottom: 24, marginBottom: 24, borderBottom: '1px solid rgba(148,163,184,0.18)' }}>
          <div style={{ display: 'flex', alignItems: 'center', gap: 16 }}>
            <div style={{ width: 16, height: 16, borderRadius: '50%', background: greenCount === 4 ? '#34d399' : '#f87171', boxShadow: `0 0 16px ${greenCount === 4 ? '#34d399' : '#f87171'}` }} />
            <span style={{ fontSize: 28, fontWeight: 800, color: '#f8fafc' }}>Clash / mihomo 代理面板</span>
            <span style={{ fontFamily: FONT_MONO, fontSize: 17, color: greenCount === 4 ? '#6ee7b7' : '#94a3b8' }}>
              ({greenCount}/4 在线)
            </span>
          </div>

          <div style={{ display: 'flex', alignItems: 'center', gap: 16 }}>
            <span style={{ fontFamily: FONT_MONO, fontSize: 19, fontWeight: 800, color: isOn ? '#34d399' : '#94a3b8' }}>
              winws-dpi-shield {isOn ? 'ON' : 'OFF'}
            </span>
            <div
              style={{
                width: 84,
                height: 44,
                borderRadius: 999,
                background: isOn ? 'linear-gradient(135deg, #10b981, #38bdf8)' : '#334155',
                padding: 4,
                position: 'relative',
                boxShadow: isOn ? '0 0 24px rgba(52, 211, 153, 0.6)' : 'none',
              }}
            >
              <div
                style={{
                  width: 36,
                  height: 36,
                  borderRadius: '50%',
                  background: '#ffffff',
                  transform: `translateX(${knobPos * 40}px)`,
                  boxShadow: '0 4px 10px rgba(0,0,0,0.3)',
                }}
              />
            </div>
          </div>
        </div>

        {/* 2x2 Proxy Node Cards */}
        <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: 20 }}>
          {nodes.map((n) => {
            const green = frame >= n.greenAt;
            const flip = spring({ frame: frame - n.greenAt, fps, config: { damping: 12, stiffness: 220 } });
            return (
              <div
                key={n.name}
                style={{
                  padding: '24px 28px',
                  borderRadius: 20,
                  background: green ? 'rgba(6, 40, 32, 0.85)' : 'rgba(40, 14, 22, 0.78)',
                  border: `1.5px solid ${green ? 'rgba(52, 211, 153, 0.75)' : 'rgba(248, 113, 113, 0.35)'}`,
                  boxShadow: green ? '0 12px 32px rgba(16, 185, 129, 0.22)' : 'none',
                  display: 'flex',
                  justifyContent: 'space-between',
                  alignItems: 'center',
                  transform: green ? `scale(${1 + 0.04 * Math.sin(flip * Math.PI)})` : 'scale(1)',
                }}
              >
                <div>
                  <div style={{ fontSize: 25, fontWeight: 800, color: '#f8fafc', marginBottom: 6 }}>{n.name}</div>
                  <div style={{ fontFamily: FONT_MONO, fontSize: 16, color: green ? '#a7f3d0' : '#fca5a5' }}>
                    {n.proto}
                  </div>
                </div>
                <div
                  style={{
                    fontFamily: FONT_MONO,
                    fontSize: 22,
                    fontWeight: 900,
                    color: green ? '#34d399' : '#fb7185',
                    padding: '10px 18px',
                    borderRadius: 12,
                    background: green ? 'rgba(16, 185, 129, 0.18)' : 'rgba(239, 68, 68, 0.18)',
                    boxShadow: green ? '0 0 18px rgba(52, 211, 153, 0.35)' : 'none',
                  }}
                >
                  {green ? n.latency : 'Timeout'}
                </div>
              </div>
            );
          })}
        </div>
      </div>

      <TrailCursor
        points={[
          { frame: 4, x: 960, y: 760 },
          { frame: toggleFrame - 4, x: 1478, y: 405, click: true },
          { frame: toggleFrame, x: 1478, y: 405, click: true },
        ]}
      />
    </div>
  );
};
