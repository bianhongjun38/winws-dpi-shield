import React from 'react';
import { Audio, Sequence, Series, staticFile } from 'remotion';
import timeline from './timeline.json';
import { Act1Pain } from './scenes/Act1Pain';
import { Act2Reveal } from './scenes/Act2Reveal';
import { Act3Tech } from './scenes/Act3Tech';
import { Act4Results } from './scenes/Act4Results';
import { Act5Tutorial1 } from './scenes/Act5Tutorial1';
import { Act6Tutorial2 } from './scenes/Act6Tutorial2';
import { Act7Outro } from './scenes/Act7Outro';

export const WinwsPromo: React.FC = () => {
  const acts = timeline.acts;

  const renderScene = (id: string, subtitle: string) => {
    switch (id) {
      case 'act1':
        return <Act1Pain subtitle={subtitle} />;
      case 'act2':
        return <Act2Reveal subtitle={subtitle} />;
      case 'act3':
        return <Act3Tech subtitle={subtitle} />;
      case 'act4':
        return <Act4Results subtitle={subtitle} />;
      case 'act5':
        return <Act5Tutorial1 subtitle={subtitle} />;
      case 'act6':
        return <Act6Tutorial2 subtitle={subtitle} />;
      case 'act7':
      default:
        return <Act7Outro subtitle={subtitle} />;
    }
  };

  return (
    <div style={{ width: '100%', height: '100%', background: '#070b14', position: 'relative' }}>
      {/* Background tech music */}
      <Audio src={staticFile('audio/bgm.wav')} volume={0.14} />

      <Series>
        {acts.map((act, idx) => (
          <Series.Sequence key={act.id} durationInFrames={act.durationInFrames}>
            {renderScene(act.id, act.subtitle)}
            <Sequence from={4}>
              <Audio src={staticFile(act.audio)} volume={1.0} />
            </Sequence>
            {idx === 0 && (
              <Sequence from={26}>
                <Audio src={staticFile('audio/sfx_alert.wav')} volume={0.35} />
              </Sequence>
            )}
            {idx > 0 && (
              <Sequence from={0}>
                <Audio src={staticFile('audio/sfx_whoosh.wav')} volume={0.28} />
              </Sequence>
            )}
            {(act.id === 'act4' || act.id === 'act6') && (
              <Sequence from={145}>
                <Audio src={staticFile('audio/sfx_chime.wav')} volume={0.32} />
              </Sequence>
            )}
            {(act.id === 'act5' || act.id === 'act7') && (
              <Sequence from={120}>
                <Audio src={staticFile('audio/sfx_click.wav')} volume={0.4} />
              </Sequence>
            )}
          </Series.Sequence>
        ))}
      </Series>
    </div>
  );
};
