import React from 'react';
import { Audio, Sequence, Series, staticFile } from 'remotion';
import timeline from './timeline.json';
import { AuroraCanvas, FloatingCaption } from './components/LuminousUI';
import { Act1Hook } from './scenes/Act1Hook';
import { Act2Hero } from './scenes/Act2Hero';
import { Act3Magic } from './scenes/Act3Magic';
import { Act4Proof } from './scenes/Act4Proof';
import { Act5Guide } from './scenes/Act5Guide';
import { Act6Outro } from './scenes/Act6Outro';

export const WinwsPromo: React.FC = () => {
  const acts = timeline.acts;
  const beats = timeline.beats;
  const act1End = acts[0].durationInFrames;
  const act3Start = acts[2].startFrame;
  const act4Start = acts[3].startFrame;
  const act5Start = acts[4].startFrame;
  const act6Start = acts[5].startFrame;

  const renderAct = (id: string) => {
    switch (id) {
      case 'act1':
        return <Act1Hook />;
      case 'act2':
        return <Act2Hero />;
      case 'act3':
        return (
          <Act3Magic
            waitLocalFrame={Math.max(30, beats.act3WaitFrame - act3Start)}
            breakLocalFrame={Math.max(60, beats.act3BreakFrame - act3Start)}
          />
        );
      case 'act4':
        return (
          <Act4Proof
            onlineLocalFrame={Math.max(30, beats.act4OnlineFrame - act4Start)}
            speedLocalFrame={Math.max(60, beats.act4SpeedFrame - act4Start)}
          />
        );
      case 'act5':
        return (
          <Act5Guide
            step2LocalFrame={Math.max(30, beats.act5Step2Frame - act5Start)}
            step3LocalFrame={Math.max(60, beats.act5Step3Frame - act5Start)}
          />
        );
      case 'act6':
      default:
        return <Act6Outro />;
    }
  };

  return (
    <div style={{ width: '100%', height: '100%', position: 'relative' }}>
      <AuroraCanvas painEndFrame={act1End} />

      {/* Warm Fender Rhodes + silk pad music & Kaggle Serena voiceover */}
      <Audio src={staticFile(timeline.bgm)} volume={0.22} />
      <Audio src={staticFile(timeline.narration)} volume={1.0} />

      {/* Delicate glass SFX synced to exact transition & highlight beats */}
      <Sequence from={act1End - 4}>
        <Audio src={staticFile('audio/sfx_air.wav')} volume={0.35} />
      </Sequence>
      <Sequence from={act3Start}>
        <Audio src={staticFile('audio/sfx_air.wav')} volume={0.30} />
      </Sequence>
      <Sequence from={act4Start}>
        <Audio src={staticFile('audio/sfx_sparkle.wav')} volume={0.32} />
      </Sequence>
      <Sequence from={act5Start + 36}>
        <Audio src={staticFile('audio/sfx_tap.wav')} volume={0.35} />
      </Sequence>
      <Sequence from={beats.act5Step2Frame + 16}>
        <Audio src={staticFile('audio/sfx_tap.wav')} volume={0.35} />
      </Sequence>
      <Sequence from={beats.act5Step3Frame + 16}>
        <Audio src={staticFile('audio/sfx_tap.wav')} volume={0.35} />
      </Sequence>
      <Sequence from={act6Start + 155}>
        <Audio src={staticFile('audio/sfx_sparkle.wav')} volume={0.42} />
      </Sequence>

      <Series>
        {acts.map((act) => (
          <Series.Sequence key={act.id} durationInFrames={act.durationInFrames}>
            {renderAct(act.id)}
          </Series.Sequence>
        ))}
      </Series>

      <FloatingCaption captions={timeline.captions} />
    </div>
  );
};
