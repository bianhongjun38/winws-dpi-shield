import React from 'react';
import { spring, useCurrentFrame, useVideoConfig } from 'remotion';
import { ActIndicator, AnimatedCursor, Backdrop, FONT_MONO, FONT_SANS, PALETTE, SubtitleBar, TerminalLine } from '../components/SharedUI';

export const Act5Tutorial1: React.FC<{ subtitle: string }> = ({ subtitle }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  const cardIn = spring({ frame, fps, config: { damping: 16, stiffness: 150 } });

  return (
    <div style={{ position: 'relative', width: '100%', height: '100%', fontFamily: FONT_SANS }}>
      <Backdrop accentColor={PALETTE.cyan} />
      <ActIndicator index={4} total={7} label="05 · 实战教程 Step 1–2" color={PALETTE.cyan} />

      <div
        style={{
          position: 'absolute',
          top: 108,
          left: 76,
          right: 76,
          bottom: 112,
          display: 'grid',
          gridTemplateColumns: '0.82fr 1.18fr',
          gap: 28,
          opacity: cardIn,
          transform: `scale(${0.96 + 0.04 * cardIn})`,
        }}
      >
        {/* Left: Step Cards + Directory Tree */}
        <div style={{ display: 'flex', flexDirection: 'column', gap: 20 }}>
          <div
            style={{
              borderRadius: 20,
              background: 'rgba(13, 21, 38, 0.92)',
              border: '1.5px solid rgba(56, 189, 248, 0.45)',
              padding: '24px 28px',
            }}
          >
            <div style={{ color: PALETTE.cyan, fontFamily: FONT_MONO, fontSize: 16, fontWeight: 700, marginBottom: 6 }}>
              STEP 01 · 获取源码与上游二进制
            </div>
            <div style={{ color: '#f8fafc', fontSize: 25, fontWeight: 800, marginBottom: 10 }}>克隆仓库并放入 bin/ 目录</div>
            <div
              style={{
                fontFamily: FONT_MONO,
                fontSize: 17,
                lineHeight: 1.55,
                color: '#cbd5e1',
                background: 'rgba(7, 11, 20, 0.78)',
                padding: '14px 18px',
                borderRadius: 12,
              }}
            >
              bin/zapret/winws.exe + WinDivert64.sys
              <br />
              bin/byedpi/ciadpi.exe
            </div>
          </div>

          <div
            style={{
              flex: 1,
              borderRadius: 20,
              background: 'rgba(13, 21, 38, 0.92)',
              border: '1.5px solid rgba(52, 211, 153, 0.4)',
              padding: '24px 28px',
              display: 'flex',
              flexDirection: 'column',
              justifyContent: 'space-between',
            }}
          >
            <div>
              <div style={{ color: PALETTE.green, fontFamily: FONT_MONO, fontSize: 16, fontWeight: 700, marginBottom: 6 }}>
                STEP 02 · 复制模板并 --dry-run 校验
              </div>
              <div style={{ color: '#f8fafc', fontSize: 25, fontWeight: 800, marginBottom: 10 }}>
                填入目标 IP/端口，零提权预检
              </div>
              <div style={{ color: '#94a3b8', fontSize: 19, lineHeight: 1.5 }}>
                所有配置集中于 <span style={{ fontFamily: FONT_MONO, color: '#e2e8f0' }}>config/watchdog.json</span>，不修改任何源码即可适配自有节点。
              </div>
            </div>
            <div
              style={{
                padding: '12px 18px',
                borderRadius: 12,
                background: 'rgba(16, 185, 129, 0.14)',
                border: '1px solid rgba(52, 211, 153, 0.45)',
                color: '#6ee7b7',
                fontSize: 18,
                fontWeight: 700,
              }}
            >
              ✓ --dry-run 模式不加载驱动，安全校验多 Profile 命令拼装
            </div>
          </div>
        </div>

        {/* Right: Interactive Terminal */}
        <div
          style={{
            borderRadius: 24,
            background: 'rgba(8, 13, 24, 0.96)',
            border: '2px solid rgba(56, 189, 248, 0.4)',
            boxShadow: '0 24px 60px rgba(0, 0, 0, 0.5)',
            padding: '26px 32px',
            display: 'flex',
            flexDirection: 'column',
          }}
        >
          <div style={{ display: 'flex', alignItems: 'center', gap: 10, marginBottom: 24, paddingBottom: 14, borderBottom: '1px solid rgba(148,163,184,0.18)' }}>
            <div style={{ width: 13, height: 13, borderRadius: '50%', background: '#ef4444' }} />
            <div style={{ width: 13, height: 13, borderRadius: '50%', background: '#f59e0b' }} />
            <div style={{ width: 13, height: 13, borderRadius: '50%', background: '#10b981' }} />
            <span style={{ marginLeft: 12, fontFamily: FONT_MONO, fontSize: 17, color: '#94a3b8' }}>
              Windows PowerShell — Quickstart (1/2)
            </span>
          </div>

          <TerminalLine
            command="git clone https://github.com/bianhongjun38/winws-dpi-shield.git"
            output="Cloning into 'winws-dpi-shield'... done."
            startFrame={18}
            typeFrames={42}
          />
          <TerminalLine
            command="cd winws-dpi-shield"
            startFrame={95}
            typeFrames={20}
          />
          <TerminalLine
            command="Copy-Item config\watchdog.example.json config\watchdog.json"
            output="-> 编辑 primary_target.host / port / sni"
            outputColor="#93c5fd"
            startFrame={140}
            typeFrames={42}
          />
          <TerminalLine
            command="python src\watchdog.py --config config\watchdog.json --dry-run"
            output="Config loaded: OK | winws cmd: --wf-tcp=38443,8880,... --dpi-desync=syndata,fake --dpi-desync-fooling=badseq"
            outputColor={PALETTE.green}
            startFrame={220}
            typeFrames={48}
          />
        </div>
      </div>

      <AnimatedCursor
        points={[
          { frame: 0, x: 1450, y: 760 },
          { frame: 45, x: 1180, y: 265, click: true },
          { frame: 180, x: 1220, y: 425, click: true },
          { frame: 295, x: 1360, y: 540, click: true },
        ]}
      />

      <SubtitleBar text={subtitle} accentColor={PALETTE.cyan} />
    </div>
  );
};
