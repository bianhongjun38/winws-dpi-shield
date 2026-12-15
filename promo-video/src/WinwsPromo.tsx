import React from 'react';
import { Audio, Sequence, Series, staticFile } from 'remotion';
import timeline from './timeline.json';
import { PrismAuroraBg } from './components/PrismUI';
import { Act1CampusPain } from './scenes/Act1CampusPain';
import { Act2PrismDrop } from './scenes/Act2PrismDrop';
import { Act3ClashGreen } from './scenes/Act3ClashGreen';
import { Act4VisualMagic } from './scenes/Act4VisualMagic';
import { Act5BeatStats } from './scenes/Act5BeatStats';
import { Act6FastGuide } from './scenes/Act6FastGuide';
import { Act7StarFinale } from './scenes/Act7StarFinale';

export const WinwsPromo: React.FC = () => {
  const acts = timeline.acts;

  const renderAct = (id: string) => {
    switch (id) {
      case 'act1':
        return <Act1CampusPain />;
      case 'act2':
        return <Act2PrismDrop />;
      case 'act3':
        return <Act3ClashGreen />;
      case 'act4':
        return <Act4VisualMagic />;
      case 'act5':
        return <Act5BeatStats />;
      case 'act6':
        return <Act6FastGuide />;
      case 'act7':
      default:
        return <Act7StarFinale />;
    }
  };

  return (
    <div style={{ width: '100%', height: '100%', position: 'relative', background: '#03050c' }}>
      <PrismAuroraBg dropFrame={168} />

      {/* 128 BPM High-Energy Synth Track (Zero slow voiceover) */}
      <Audio src={staticFile(timeline.bgm)} volume={0.78} />

      {/* Beat-locked SFX */}
      <Sequence from={168}>
        <Audio src={staticFile('audio/sfx_drop.wav')} volume={0.65} />
      </Sequence>
      <Sequence from={281}>
        <Audio src={staticFile('audio/sfx_whoosh.wav')} volume={0.45} />
      </Sequence>
      {[52, 76, 100, 124].map((offset, idx) => (
        <Sequence key={offset} from={281 + offset}>
          <Audio src={staticFile(`audio/sfx_green_${idx + 1}.wav`)} volume={0.55} />
        </Sequence>
      ))}
      <Sequence from={450}>
        <Audio src={staticFile('audio/sfx_whoosh.wav')} volume={0.42} />
      </Sequence>
      <Sequence from={450 + 56}>
        <Audio src={staticFile('audio/sfx_shatter.wav')} volume={0.60} />
      </Sequence>
      {[0, 37, 75].map((offset) => (
        <Sequence key={offset} from={562 + offset}>
          <Audio src={staticFile('audio/sfx_drop.wav')} volume={0.42} />
        </Sequence>
      ))}
      <Sequence from={675}>
        <Audio src={staticFile('audio/sfx_whoosh.wav')} volume={0.42} />
      </Sequence>
      <Sequence from={787 + 52}>
        <Audio src={staticFile('audio/sfx_star.wav')} volume={0.70} />
      </Sequence>

      <Series>
        {acts.map((act) => (
          <Series.Sequence key={act.id} durationInFrames={act.durationInFrames}>
            {renderAct(act.id)}
          </Series.Sequence>
        ))}
      </Series>
    </div>
  );
};
