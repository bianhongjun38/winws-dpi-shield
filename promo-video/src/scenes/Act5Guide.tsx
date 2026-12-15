import React from 'react';
import { spring, useCurrentFrame, useVideoConfig } from 'remotion';
import { BlurReveal, FONT_MONO, FONT_SANS, GlassStage, SilkCursor } from '../components/LuminousUI';

export const Act5Guide: React.FC<{ step2LocalFrame: number; step3LocalFrame: number }> = ({
  step2LocalFrame,
  step3LocalFrame,
}) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  const steps = [
    {
      num: '01',
      title: '下载项目与核心组件',
      desc: '克隆仓库后，按指南放入官方核心文件到 bin 目录',
      cmd: 'git clone github.com/bianhongjun38/winws-dpi-shield',
      at: 10,
      color: '#0284c7',
    },
    {
      num: '02',
      title: '填好你的节点地址',
      desc: '复制配置模板为 watchdog.json，填入服务器地址与端口',
      cmd: 'Copy-Item config\\watchdog.example.json config\\watchdog.json',
      at: step2LocalFrame,
      color: '#6366f1',
    },
    {
      num: '03',
      title: '运行一键安装脚本',
      desc: '自动完成宿主机安全锁定、放行配置与开机安静守护',
      cmd: '.\\scripts\\install-watchdog-task.ps1',
      at: step3LocalFrame,
      color: '#059669',
    },
  ];

  const activeIdx = frame < step2LocalFrame ? 0 : frame < step3LocalFrame ? 1 : 2;

  return (
    <GlassStage width={1460} height={720} borderRadius={44}>
      <div style={{ width: '100%', height: '100%', padding: '48px 80px', display: 'flex', flexDirection: 'column', justifyContent: 'center', fontFamily: FONT_SANS }}>
        <BlurReveal startFrame={0} dy={14}>
          <div style={{ textAlign: 'center', marginBottom: 34 }}>
            <span style={{ fontSize: 21, fontWeight: 700, color: '#6366f1' }}>三步极简教程 · 五分钟上手</span>
            <div style={{ fontSize: 44, fontWeight: 900, color: '#0f172a', marginTop: 6 }}>
              配置清晰简单，装好即用
            </div>
          </div>
        </BlurReveal>

        <div style={{ display: 'flex', flexDirection: 'column', gap: 20 }}>
          {steps.map((s, idx) => {
            const p = spring({ frame: frame - s.at, fps, config: { damping: 16, stiffness: 145 } });
            const unlocked = frame >= s.at;
            const focused = idx === activeIdx;
            return (
              <div
                key={s.num}
                style={{
                  padding: '22px 32px',
                  borderRadius: 24,
                  background: focused ? 'rgba(255, 255, 255, 0.96)' : 'rgba(255, 255, 255, 0.62)',
                  border: `2px solid ${focused ? s.color : 'rgba(255, 255, 255, 0.85)'}`,
                  boxShadow: focused ? `0 16px 40px ${s.color}1e` : '0 6px 18px rgba(15, 23, 42, 0.04)',
                  display: 'flex',
                  alignItems: 'center',
                  justifyContent: 'space-between',
                  gap: 28,
                  opacity: unlocked ? 0.35 + 0.65 * p : 0.35,
                  transform: unlocked ? `scale(${focused ? 1.015 : 0.99})` : 'scale(0.98)',
                }}
              >
                <div style={{ display: 'flex', alignItems: 'center', gap: 22 }}>
                  <div
                    style={{
                      width: 56,
                      height: 56,
                      borderRadius: 18,
                      background: unlocked ? s.color : '#cbd5e1',
                      color: '#ffffff',
                      fontFamily: FONT_MONO,
                      fontSize: 24,
                      fontWeight: 800,
                      display: 'flex',
                      alignItems: 'center',
                      justifyContent: 'center',
                      flexShrink: 0,
                    }}
                  >
                    {s.num}
                  </div>
                  <div>
                    <div style={{ fontSize: 27, fontWeight: 800, color: '#0f172a', marginBottom: 4 }}>{s.title}</div>
                    <div style={{ fontSize: 19, color: '#475569' }}>{s.desc}</div>
                  </div>
                </div>

                <div
                  style={{
                    fontFamily: FONT_MONO,
                    fontSize: 17,
                    fontWeight: 600,
                    color: focused ? s.color : '#64748b',
                    background: 'rgba(241, 245, 249, 0.9)',
                    padding: '12px 20px',
                    borderRadius: 14,
                    whiteSpace: 'nowrap',
                  }}
                >
                  {s.cmd}
                </div>
              </div>
            );
          })}
        </div>
      </div>

      <SilkCursor
        points={[
          { frame: 0, x: 1120, y: 580 },
          { frame: 36, x: 1080, y: 292, click: true },
          { frame: step2LocalFrame + 16, x: 1080, y: 424, click: true },
          { frame: step3LocalFrame + 16, x: 1080, y: 556, click: true },
        ]}
      />
    </GlassStage>
  );
};
