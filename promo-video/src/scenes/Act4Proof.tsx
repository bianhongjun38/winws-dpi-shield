import React from 'react';
import { useCurrentFrame } from 'remotion';
import { BlurReveal, FONT_SANS, GlassStage, OdometerNumber } from '../components/LuminousUI';

export const Act4Proof: React.FC<{ onlineLocalFrame: number; speedLocalFrame: number }> = ({
  onlineLocalFrame,
  speedLocalFrame,
}) => {
  const frame = useCurrentFrame();
  const beat = frame < onlineLocalFrame ? 1 : frame < speedLocalFrame ? 2 : 3;

  return (
    <GlassStage width={1440} height={700} borderRadius={44}>
      <div
        style={{
          width: '100%',
          height: '100%',
          display: 'flex',
          flexDirection: 'column',
          alignItems: 'center',
          justifyContent: 'center',
          textAlign: 'center',
          fontFamily: FONT_SANS,
          padding: '60px 100px',
        }}
      >
        {beat === 1 && (
          <BlurReveal startFrame={0} endFrame={onlineLocalFrame} dy={22}>
            <div style={{ fontSize: 24, fontWeight: 700, color: '#64748b', marginBottom: 18 }}>
              三万次真实运行记录
            </div>
            <div style={{ marginBottom: 22 }}>
              <OdometerNumber
                from={1255}
                to={0}
                startFrame={6}
                durationFrames={44}
                suffix=" 次"
                gradient="linear-gradient(135deg, #059669 0%, #10b981 55%, #38bdf8 100%)"
                fontSize={148}
              />
            </div>
            <div style={{ fontSize: 38, fontWeight: 800, color: '#0f172a' }}>
              多余的掉线切换，直接归零
            </div>
          </BlurReveal>
        )}

        {beat === 2 && (
          <BlurReveal startFrame={onlineLocalFrame} endFrame={speedLocalFrame} dy={22}>
            <div style={{ fontSize: 24, fontWeight: 700, color: '#64748b', marginBottom: 18 }}>
              连续多天实测在线率
            </div>
            <div style={{ marginBottom: 22 }}>
              <OdometerNumber
                from={87.8}
                to={99.6}
                startFrame={onlineLocalFrame + 4}
                durationFrames={34}
                decimals={1}
                suffix="%"
                gradient="linear-gradient(135deg, #0284c7 0%, #6366f1 100%)"
                fontSize={148}
              />
            </div>
            <div style={{ fontSize: 38, fontWeight: 800, color: '#0f172a' }}>
              稳稳在线，最高可达 100%
            </div>
          </BlurReveal>
        )}

        {beat === 3 && (
          <BlurReveal startFrame={speedLocalFrame} dy={22}>
            <div style={{ fontSize: 24, fontWeight: 700, color: '#64748b', marginBottom: 18 }}>
              端到端下载速率实测
            </div>
            <div style={{ marginBottom: 22 }}>
              <OdometerNumber
                from={1.0}
                to={43.4}
                startFrame={speedLocalFrame + 4}
                durationFrames={34}
                decimals={1}
                suffix=" Mbps"
                gradient="linear-gradient(135deg, #2563eb 0%, #06b6d4 50%, #10b981 100%)"
                fontSize={132}
              />
            </div>
            <div style={{ fontSize: 38, fontWeight: 800, color: '#0f172a' }}>
              告别 27K 卡顿，全程丝滑流畅
            </div>
          </BlurReveal>
        )}
      </div>
    </GlassStage>
  );
};
