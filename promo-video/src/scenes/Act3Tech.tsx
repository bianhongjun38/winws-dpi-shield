import React from 'react';
import { interpolate, spring, useCurrentFrame, useVideoConfig } from 'remotion';
import { ActIndicator, Backdrop, FONT_MONO, FONT_SANS, PALETTE, SubtitleBar } from '../components/SharedUI';

export const Act3Tech: React.FC<{ subtitle: string }> = ({ subtitle }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  const modules = [
    {
      num: '01',
      title: '内核态 L3/L4 解同步',
      sub: 'winws.exe + WinDivert64.sys',
      badge: 'syndata,fake + badseq',
      desc: '仅拦截指定端口与 --ipset，不影响正常 80/443 浏览；SYN 携带载荷扰乱状态机，SNI 无关穿透。',
      color: PALETTE.cyan,
      at: 12,
    },
    {
      num: '02',
      title: '用户态 L7 正交双引擎',
      sub: 'byedpi (ciadpi.exe :13100)',
      badge: '-K tls -r 1+s',
      desc: '免驱动 SOCKS5 代理，提供 winws 不具备的 TLS Record 层切分向量，组成三级 Fallback 冗余。',
      color: PALETTE.purple,
      at: 78,
    },
    {
      num: '03',
      title: 'RFC 7230 CRLF 透明桥',
      sub: 'src/crlf_bridge.py (:18880)',
      badge: '前导 \\r\\n 破锚点',
      desc: '依据 RFC 7230 §3.5 首包注入 \\r\\n 跳过 HTTP 请求行锚点，15s Sticky POP + 30 分钟失败熔断。',
      color: PALETTE.green,
      at: 168,
    },
    {
      num: '04',
      title: '防毒化状态机看门狗 v3',
      sub: 'src/watchdog.py (SYSTEM)',
      badge: 'SYN 冷却冻结轮换',
      desc: '精确区分 SYN_TIMEOUT 与 TLS_FAIL；冷却期冻结轮换并回切 #0 P5，备选稳定 20 轮自动回切。',
      color: PALETTE.amber,
      at: 268,
    },
  ];

  // Animated flow particle progress across top pipeline bar
  const pulseX = interpolate(frame % 150, [0, 150], [0, 100]);

  return (
    <div style={{ position: 'relative', width: '100%', height: '100%', fontFamily: FONT_SANS }}>
      <Backdrop accentColor={PALETTE.teal} />
      <ActIndicator index={2} total={7} label="03 · 四大核心技术" color={PALETTE.teal} />

      <div style={{ position: 'absolute', top: 108, left: 76, right: 76, bottom: 112, display: 'flex', flexDirection: 'column', gap: 24 }}>
        {/* Top Pipeline Strip */}
        <div
          style={{
            position: 'relative',
            height: 76,
            borderRadius: 16,
            background: 'rgba(15, 23, 42, 0.88)',
            border: '1px solid rgba(56, 189, 248, 0.35)',
            display: 'flex',
            alignItems: 'center',
            justifyContent: 'space-between',
            padding: '0 40px',
            overflow: 'hidden',
          }}
        >
          <div
            style={{
              position: 'absolute',
              left: `${pulseX}%`,
              top: 0,
              bottom: 0,
              width: 140,
              background: 'linear-gradient(90deg, transparent, rgba(56,189,248,0.24), transparent)',
              transform: 'translateX(-50%)',
            }}
          />
          {['Proxy Client (mihomo)', 'L7 ByeDPI / CRLF Bridge', 'L4 winws (WinDivert)', 'DPI Boundary', 'Relay / CF Edge'].map((node, i) => (
            <React.Fragment key={node}>
              <div style={{ fontSize: 19, fontWeight: 700, color: i === 4 ? PALETTE.green : '#e2e8f0', zIndex: 1 }}>{node}</div>
              {i < 4 && <div style={{ color: PALETTE.cyan, fontSize: 22, fontWeight: 900, zIndex: 1 }}>→</div>}
            </React.Fragment>
          ))}
        </div>

        {/* 2x2 Tech Matrix */}
        <div style={{ flex: 1, display: 'grid', gridTemplateColumns: '1fr 1fr', gap: 24 }}>
          {modules.map((m) => {
            const p = spring({ frame: frame - m.at, fps, config: { damping: 15, stiffness: 155 } });
            return (
              <div
                key={m.num}
                style={{
                  borderRadius: 22,
                  background: 'rgba(13, 21, 38, 0.92)',
                  border: `1.5px solid ${m.color}66`,
                  boxShadow: `0 16px 40px ${m.color}16`,
                  padding: '28px 32px',
                  display: 'flex',
                  flexDirection: 'column',
                  justifyContent: 'space-between',
                  opacity: p,
                  transform: `translateY(${(1 - p) * 26}px) scale(${0.95 + 0.05 * p})`,
                }}
              >
                <div>
                  <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: 14 }}>
                    <div style={{ display: 'flex', alignItems: 'center', gap: 14 }}>
                      <span
                        style={{
                          fontFamily: FONT_MONO,
                          fontSize: 22,
                          fontWeight: 800,
                          color: m.color,
                          background: `${m.color}1f`,
                          padding: '6px 12px',
                          borderRadius: 10,
                        }}
                      >
                        {m.num}
                      </span>
                      <div>
                        <div style={{ fontSize: 28, fontWeight: 800, color: '#f8fafc' }}>{m.title}</div>
                        <div style={{ fontFamily: FONT_MONO, fontSize: 16, color: '#94a3b8', marginTop: 2 }}>{m.sub}</div>
                      </div>
                    </div>
                  </div>
                  <div style={{ fontSize: 21, color: '#cbd5e1', lineHeight: 1.55, marginTop: 10 }}>{m.desc}</div>
                </div>

                <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginTop: 14 }}>
                  <span
                    style={{
                      fontFamily: FONT_MONO,
                      fontSize: 16,
                      fontWeight: 700,
                      color: m.color,
                      padding: '6px 14px',
                      borderRadius: 999,
                      background: `${m.color}18`,
                      border: `1px solid ${m.color}55`,
                    }}
                  >
                    {m.badge}
                  </span>
                  <span style={{ color: PALETTE.green, fontSize: 16, fontWeight: 700 }}>● 生产级内置</span>
                </div>
              </div>
            );
          })}
        </div>
      </div>

      <SubtitleBar text={subtitle} accentColor={PALETTE.teal} />
    </div>
  );
};
