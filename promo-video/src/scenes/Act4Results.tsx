import React from 'react';
import { interpolate, spring, useCurrentFrame, useVideoConfig } from 'remotion';
import { ActIndicator, Backdrop, FONT_MONO, FONT_SANS, Odometer, PALETTE, SubtitleBar } from '../components/SharedUI';

export const Act4Results: React.FC<{ subtitle: string }> = ({ subtitle }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  const cards = [
    {
      label: 'Watchdog v3 策略误轮换',
      before: 'Pre-v3: 1,255 次',
      to: 0,
      decimals: 0,
      suffix: ' 次',
      sub: '连续 6 日 6,374 行日志零误切',
      color: PALETTE.green,
      at: 18,
    },
    {
      label: '连续多日主链路可用率',
      before: 'Pre-v3: 87.8%',
      to: 100.0,
      decimals: 1,
      suffix: '%',
      sub: 'Day 3–6 稳定 99.53%–100.0%',
      color: PALETTE.cyan,
      at: 52,
    },
    {
      label: '端到端穿透实测吞吐',
      before: 'P5 syndata,fake+badseq',
      to: 43.4,
      decimals: 1,
      suffix: ' Mbps',
      sub: '50 MB / 9.217s · TLS 0.18–0.20s',
      color: PALETTE.teal,
      at: 96,
    },
    {
      label: 'CF :8880 单流下载突破',
      before: '打破 27,740 B 截断墙',
      to: 501,
      decimals: 0,
      suffix: ' KB',
      sub: '0.56s 完成 · HTTP/1.1 200 OK',
      color: PALETTE.purple,
      at: 138,
    },
  ];

  const days = [
    { d: 'Day 1', rate: 98.1, ok: 405 },
    { d: 'Day 2', rate: 85.5, ok: 1052 },
    { d: 'Day 3', rate: 99.65, ok: 1420 },
    { d: 'Day 4', rate: 100.0, ok: 1432 },
    { d: 'Day 5', rate: 99.65, ok: 1427 },
    { d: 'Day 6', rate: 99.53, ok: 427 },
  ];

  return (
    <div style={{ position: 'relative', width: '100%', height: '100%', fontFamily: FONT_SANS }}>
      <Backdrop accentColor={PALETTE.green} />
      <ActIndicator index={3} total={7} label="04 · 硬核实测成果" color={PALETTE.green} />

      <div style={{ position: 'absolute', top: 108, left: 76, right: 76, bottom: 112, display: 'flex', flexDirection: 'column', gap: 26 }}>
        {/* Top 4 Metric Cards */}
        <div style={{ display: 'grid', gridTemplateColumns: 'repeat(4, 1fr)', gap: 22 }}>
          {cards.map((c, i) => {
            const p = spring({ frame: frame - c.at, fps, config: { damping: 14, stiffness: 165 } });
            return (
              <div
                key={i}
                style={{
                  borderRadius: 20,
                  background: 'rgba(13, 21, 38, 0.92)',
                  border: `1.5px solid ${c.color}77`,
                  padding: '24px 24px',
                  boxShadow: `0 16px 36px ${c.color}1a`,
                  opacity: p,
                  transform: `translateY(${(1 - p) * 24}px)`,
                }}
              >
                <div style={{ color: '#cbd5e1', fontSize: 19, fontWeight: 700, marginBottom: 8 }}>{c.label}</div>
                <div style={{ fontFamily: FONT_MONO, fontSize: 15, color: '#94a3b8', marginBottom: 10 }}>{c.before}</div>
                <div style={{ marginBottom: 10 }}>
                  <Odometer
                    from={i === 0 ? 1255 : 0}
                    to={c.to}
                    startFrame={c.at + 4}
                    durationFrames={46}
                    decimals={c.decimals}
                    suffix={c.suffix}
                    color={c.color}
                    fontSize={50}
                  />
                </div>
                <div style={{ color: '#94a3b8', fontSize: 16 }}>{c.sub}</div>
              </div>
            );
          })}
        </div>

        {/* Bottom Charts Row */}
        <div style={{ flex: 1, display: 'grid', gridTemplateColumns: '1.15fr 0.85fr', gap: 24 }}>
          {/* Left: 6-day Availability Bar Chart */}
          <div
            style={{
              borderRadius: 22,
              background: 'rgba(13, 21, 38, 0.92)',
              border: '1px solid rgba(56, 189, 248, 0.3)',
              padding: '26px 32px',
              display: 'flex',
              flexDirection: 'column',
            }}
          >
            <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: 20 }}>
              <div style={{ fontSize: 24, fontWeight: 800, color: '#f8fafc' }}>Watchdog v3 连续 6 日探活可用率实测</div>
              <span style={{ fontFamily: FONT_MONO, fontSize: 16, color: PALETTE.green }}>30,586 行日志核验</span>
            </div>
            <div style={{ flex: 1, display: 'flex', alignItems: 'flex-end', gap: 26, paddingTop: 20, paddingBottom: 8 }}>
              {days.map((item, idx) => {
                const grow = interpolate(frame, [60 + idx * 12, 100 + idx * 12], [0, 1], {
                  extrapolateLeft: 'clamp',
                  extrapolateRight: 'clamp',
                });
                const h = (item.rate / 100) * 210 * grow;
                const barColor = item.rate >= 99 ? PALETTE.green : PALETTE.amber;
                return (
                  <div key={item.d} style={{ flex: 1, display: 'flex', flexDirection: 'column', alignItems: 'center', gap: 8 }}>
                    <div style={{ fontFamily: FONT_MONO, fontSize: 16, fontWeight: 700, color: barColor }}>
                      {item.rate.toFixed(item.rate === 100 ? 1 : 2)}%
                    </div>
                    <div
                      style={{
                        width: '100%',
                        height: 215,
                        background: 'rgba(30, 41, 59, 0.45)',
                        borderRadius: 10,
                        display: 'flex',
                        alignItems: 'flex-end',
                        overflow: 'hidden',
                      }}
                    >
                      <div
                        style={{
                          width: '100%',
                          height: h,
                          background: `linear-gradient(180deg, ${barColor}, ${barColor}88)`,
                          borderRadius: 10,
                        }}
                      />
                    </div>
                    <div style={{ fontSize: 16, fontWeight: 700, color: '#cbd5e1' }}>{item.d}</div>
                  </div>
                );
              })}
            </div>
          </div>

          {/* Right: 27.7KB Wall Shatter Comparison */}
          <div
            style={{
              borderRadius: 22,
              background: 'rgba(13, 21, 38, 0.92)',
              border: '1px solid rgba(167, 139, 250, 0.35)',
              padding: '26px 32px',
              display: 'flex',
              flexDirection: 'column',
              justifyContent: 'space-between',
            }}
          >
            <div>
              <div style={{ fontSize: 24, fontWeight: 800, color: '#f8fafc', marginBottom: 6 }}>
                Cloudflare :8880 截断墙突破对比
              </div>
              <div style={{ fontSize: 17, color: '#94a3b8' }}>CRLF 破锚点 + winws P5 击碎 27,740 B 下行截断</div>
            </div>

            {[
              { name: '裸 HTTP 请求（无防护）', val: '0 B（首包击杀 + 毒化）', pct: 2, color: PALETTE.red, at: 120 },
              { name: '仅前导 CRLF（无 winws）', val: '27,740 B（固定截断）', pct: 12, color: PALETTE.amber, at: 150 },
              { name: 'CRLF + winws P5 联合穿透', val: '501,320 B / 0.56s (HTTP 200)', pct: 100, color: PALETTE.teal, at: 185 },
            ].map((row) => {
              const w = interpolate(frame, [row.at, row.at + 36], [0, row.pct], {
                extrapolateLeft: 'clamp',
                extrapolateRight: 'clamp',
              });
              return (
                <div key={row.name}>
                  <div style={{ display: 'flex', justifyContent: 'space-between', marginBottom: 8, fontSize: 18 }}>
                    <span style={{ color: '#e2e8f0', fontWeight: 700 }}>{row.name}</span>
                    <span style={{ fontFamily: FONT_MONO, color: row.color, fontWeight: 700 }}>{row.val}</span>
                  </div>
                  <div style={{ height: 22, borderRadius: 999, background: 'rgba(30, 41, 59, 0.7)', overflow: 'hidden' }}>
                    <div style={{ width: `${w}%`, height: '100%', background: row.color, borderRadius: 999 }} />
                  </div>
                </div>
              );
            })}
          </div>
        </div>
      </div>

      <SubtitleBar text={subtitle} accentColor={PALETTE.green} />
    </div>
  );
};
