import React from 'react';
import { spring, useCurrentFrame, useVideoConfig } from 'remotion';
import { ActIndicator, AnimatedCursor, Backdrop, FONT_MONO, FONT_SANS, PALETTE, SubtitleBar, TerminalLine } from '../components/SharedUI';

export const Act6Tutorial2: React.FC<{ subtitle: string }> = ({ subtitle }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  const checks = [
    { title: 'Defender 二进制级窄排除', desc: '仅排除 winws.exe 与 *.sys，不放宽目录级风险', at: 95 },
    { title: 'NTFS ACL 防 SYSTEM LPE 锁定', desc: 'icacls 禁止普通用户修改 SYSTEM 任务脚本与二进制', at: 145 },
    { title: 'SYSTEM 开机自启 + 证书钉扎', desc: 'ExecutionTimeLimit=0 无休眠守护，SHA-256 防劫持', at: 195 },
  ];

  return (
    <div style={{ position: 'relative', width: '100%', height: '100%', fontFamily: FONT_SANS }}>
      <Backdrop accentColor={PALETTE.amber} />
      <ActIndicator index={5} total={7} label="06 · 实战教程 Step 3–4" color={PALETTE.amber} />

      <div style={{ position: 'absolute', top: 108, left: 76, right: 76, bottom: 112, display: 'grid', gridTemplateColumns: '1.18fr 0.82fr', gap: 28 }}>
        {/* Left: Admin & Bridge Terminal */}
        <div
          style={{
            borderRadius: 24,
            background: 'rgba(8, 13, 24, 0.96)',
            border: '2px solid rgba(251, 191, 36, 0.42)',
            boxShadow: '0 24px 60px rgba(0, 0, 0, 0.5)',
            padding: '26px 32px',
            display: 'flex',
            flexDirection: 'column',
          }}
        >
          <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginBottom: 22, paddingBottom: 14, borderBottom: '1px solid rgba(148,163,184,0.18)' }}>
            <span style={{ fontFamily: FONT_MONO, fontSize: 17, color: '#fde68a', fontWeight: 700 }}>
              Administrator: PowerShell — Deploy &amp; Verify (2/2)
            </span>
            <span style={{ fontFamily: FONT_MONO, fontSize: 14, color: PALETTE.amber, padding: '4px 10px', borderRadius: 6, background: 'rgba(245,158,11,0.16)' }}>
              UAC Elevated
            </span>
          </div>

          <TerminalLine
            prompt="PS#"
            command=".\scripts\install-watchdog-task.ps1"
            output="Done: WinwsDpiShield-Watchdog registered and started."
            outputColor={PALETTE.green}
            startFrame={18}
            typeFrames={38}
          />
          <TerminalLine
            prompt="PS>"
            command="python src\update_cf_pool.py"
            output="[done] OK=18/24, APAC=14 -> config/cf-pool.json"
            outputColor="#7dd3fc"
            startFrame={140}
            typeFrames={30}
          />
          <TerminalLine
            prompt="PS>"
            command="python src\crlf_bridge.py --test"
            output="SELFTEST-OK (186.4ms, port=18880) colo=HKG"
            outputColor={PALETTE.green}
            startFrame={218}
            typeFrames={32}
          />
          <TerminalLine
            prompt="PS>"
            command=".\scripts\install-bridge-task.ps1"
            output="Done: WinwsDpiShield-CRLFBridge started on 127.0.0.1:18880."
            outputColor={PALETTE.green}
            startFrame={295}
            typeFrames={34}
          />
        </div>

        {/* Right: Security Hardening Checklist */}
        <div
          style={{
            borderRadius: 24,
            background: 'rgba(13, 21, 38, 0.92)',
            border: '1.5px solid rgba(52, 211, 153, 0.45)',
            padding: '28px 30px',
            display: 'flex',
            flexDirection: 'column',
            justifyContent: 'space-between',
          }}
        >
          <div>
            <div style={{ color: PALETTE.green, fontFamily: FONT_MONO, fontSize: 16, fontWeight: 700, marginBottom: 8 }}>
              SECURITY HARDENING · 自动化加固
            </div>
            <div style={{ fontSize: 30, fontWeight: 800, color: '#f8fafc', marginBottom: 22 }}>
              三道宿主机纵深防线自动落盘
            </div>

            <div style={{ display: 'flex', flexDirection: 'column', gap: 18 }}>
              {checks.map((ck, i) => {
                const active = frame >= ck.at;
                const p = spring({ frame: frame - ck.at, fps, config: { damping: 14, stiffness: 170 } });
                return (
                  <div
                    key={i}
                    style={{
                      padding: '18px 20px',
                      borderRadius: 16,
                      background: active ? 'rgba(16, 185, 129, 0.14)' : 'rgba(30, 41, 59, 0.45)',
                      border: `1.5px solid ${active ? '#34d399' : 'rgba(148,163,184,0.2)'}`,
                      transform: active ? `scale(${0.96 + 0.04 * p})` : 'scale(1)',
                    }}
                  >
                    <div style={{ display: 'flex', alignItems: 'center', gap: 12, marginBottom: 6 }}>
                      <span
                        style={{
                          width: 28,
                          height: 28,
                          borderRadius: '50%',
                          background: active ? PALETTE.green : '#334155',
                          color: active ? '#052e16' : '#94a3b8',
                          display: 'inline-flex',
                          alignItems: 'center',
                          justifyContent: 'center',
                          fontWeight: 900,
                          fontSize: 17,
                        }}
                      >
                        {active ? '✓' : i + 1}
                      </span>
                      <span style={{ fontSize: 21, fontWeight: 800, color: active ? '#ecfdf5' : '#94a3b8' }}>
                        {ck.title}
                      </span>
                    </div>
                    <div style={{ fontSize: 17, color: active ? '#a7f3d0' : '#64748b', paddingLeft: 40 }}>{ck.desc}</div>
                  </div>
                );
              })}
            </div>
          </div>

          <div style={{ fontSize: 17, color: '#94a3b8', borderTop: '1px solid rgba(148,163,184,0.2)', paddingTop: 14 }}>
            可选：管理员运行 <span style={{ fontFamily: FONT_MONO, color: '#e2e8f0' }}>configure-doh.ps1</span> 一键启用系统 DoH
          </div>
        </div>
      </div>

      <AnimatedCursor
        points={[
          { frame: 0, x: 420, y: 240 },
          { frame: 65, x: 640, y: 250, click: true },
          { frame: 250, x: 580, y: 505, click: true },
          { frame: 335, x: 1450, y: 520, click: true },
        ]}
      />

      <SubtitleBar text={subtitle} accentColor={PALETTE.amber} />
    </div>
  );
};
