import React from 'react';
import {Composition} from 'remotion';
import {BedahBisnes} from './Video';
import {DURATION_S, FPS} from './timing';

export const Root: React.FC = () => (
  <Composition id="BedahBisnes" component={BedahBisnes} durationInFrames={Math.round(DURATION_S * FPS)} fps={FPS} width={1080} height={1920} />
);
