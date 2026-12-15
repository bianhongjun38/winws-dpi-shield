import React from 'react';
import { Composition } from 'remotion';
import { WinwsPromo } from './WinwsPromo';
import timeline from './timeline.json';

export const RemotionRoot: React.FC = () => {
  return (
    <Composition
      id="WinwsPromo"
      component={WinwsPromo}
      durationInFrames={timeline.totalFrames}
      fps={timeline.fps}
      width={timeline.width}
      height={timeline.height}
    />
  );
};
