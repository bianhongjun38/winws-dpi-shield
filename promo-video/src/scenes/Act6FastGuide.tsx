import React from 'react';
import { spring, useCurrentFrame, useVideoConfig } from 'remotion';
import { FONT_MONO, FONT_SANS, KineticHeadline } from '../components/PrismUI';

export const Act6FastGuide: React.FC = () => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  const cards = [
    {
      step: 'STEP 01',
      title: '克隆项目并放核心',
      desc: '拉取仓库，按指南放入 winws 与 byedpi',
      cmd: 'git clone .../winws-dpi-shield',
      color: '#38bdf8',
      at: 0,
    },
    {
      step: 'STEP 02',
      title: '填节点 · 一键安装',
      desc: '填入节点地址，自动 ACL 防提权守护',
      cmd: '.\\scripts\\install-watchdog-task.ps1',
      color: '#a78bfa',
      at: 28,
    },
    {
      step: 'STEP 03',
      title: '打开 Clash 全绿畅游',
      desc: '导入参考配置，丝滑起飞告别卡顿',
      cmd: 'config/mihomo-dual-engine.example.yaml',
      color: '#34d399',
      at: 56,
    },
  ];

  return (
    <div style={{ position: 'absolute', inset: 0, display: 'flex', flexDirection: 'column', alignItems: 'center', justifyContent: 'center', fontFamily: FONT_SANS, padding: '0 80px' }}>
      <KineticHeadline startFrame={0} fontSize={58}>
        三步极速部署 · 五分钟让 Clash 起飞
      </KineticHeadline>

      <div style={{ display: 'grid', gridTemplateColumns: 'repeat(3, 1fr)', gap: 28, width: '100%', maxWidth: 1580, marginTop: 48 }}>
        {cards.map((c, idx) => {
          const p = spring({ frame: frame - c.at, fps, config: { damping: 13, stiffness: 190 } });
          return (
            <div
              key={c.step}
              style={{
                padding: '34px 30px',
                borderRadius: 28,
                background: 'rgba(12, 20, 38, 0.88)',
                backdropFilter: 'blur(24px)',
                border: `2px solid ${c.color}88`,
                boxShadow: `0 24px 60px ${c.color}24`,
                transform: `perspective(1200px) rotateY(${(idx - 1) * -4}deg) translateY(${(1 - p) * 42}px) scale(${0.9 + 0.1 * p})`,
                opacity: p,
                display: 'flex',
                flexDirection: 'column',
                justifyContent: 'space-between',
                minHeight: 330,
              }}
            >
              <div>
                <div
                  style={{
                    display: 'inline-block',
                    fontFamily: FONT_MONO,
                    fontSize: 16,
                    fontWeight: 800,
                    color: c.color,
                    padding: '6px 14px',
                    borderRadius: 999,
                    background: `${c.color}22`,
                    marginBottom: 18,
                  }}
                >
                  {c.step}
                </div>
                <div style={{ fontSize: 32, fontWeight: 900, color: '#f8fafc', marginBottom: 12 }}>{c.title}</div>
                <div style={{ fontSize: 21, color: '#cbd5e1', lineHeight: 1.45 }}>{c.desc}</div>
              </div>

              <div
                style={{
                  marginTop: 24,
                  fontFamily: FONT_MONO,
                  fontSize: 16,
                  fontWeight: 700,
                  color: c.color,
                  background: 'rgba(3, 7, 18, 0.85)',
                  padding: '14px 16px',
                  borderRadius: 14,
                  border: `1px solid ${c.color}44`,
                  wordBreak: 'break-all',
                }}
              >
                {c.cmd}
              </div>
            </div>
          );
        })}
      </div>
    </div>
  );
};
