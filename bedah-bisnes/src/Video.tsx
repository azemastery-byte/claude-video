import React from 'react';
import {AbsoluteFill, Audio, Sequence, interpolate, staticFile, useCurrentFrame, useVideoConfig} from 'remotion';
import {GROUPS, f} from './timing';
import {ANTON, C} from './ui';
import {S1Hook, S2Fakta, S3Respon, S4Elrah, S5Strategi, S6Komuniti, S7Cabutan, S8Moral, S9CTA} from './Scenes';

const SCENES: [number, number, React.FC][] = [
  [0, 5.5, S1Hook],
  [5.5, 14.29, S2Fakta],
  [14.29, 22.51, S3Respon],
  [22.51, 36.47, S4Elrah],
  [36.47, 48.76, S5Strategi],
  [48.76, 57.32, S6Komuniti],
  [57.32, 68.94, S7Cabutan],
  [68.94, 79.9, S8Moral],
  [79.9, 83.6, S9CTA],
];

// Kelip putih ringkas setiap tukar babak.
const Flash: React.FC = () => {
  const frame = useCurrentFrame();
  const o = interpolate(frame, [0, 4], [0.6, 0], {extrapolateRight: 'clamp'});
  return <AbsoluteFill style={{background: '#fff', opacity: o}} />;
};

const Captions: React.FC = () => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const t = frame / fps;
  const g = GROUPS.find((x, i) => t >= x.start && t < (GROUPS[i + 1]?.start ?? x.end + 0.3));
  if (!g) return null;
  return (
    <div style={{position: 'absolute', left: 0, right: 0, top: 1580, display: 'flex', justifyContent: 'center'}}>
      <div style={{background: C.black, padding: '10px 26px', display: 'flex', gap: 18, boxShadow: '5px 6px 0 rgba(0,0,0,0.4)'}}>
        {g.words.map((w, i) => {
          const on = t >= w.start && t < w.end;
          return (
            <span key={i} style={{fontFamily: ANTON, fontSize: 58, color: on ? C.yellow : C.white, textTransform: 'uppercase'}}>
              {w.text.replace(/[":]/g, '')}
            </span>
          );
        })}
      </div>
    </div>
  );
};

export const BedahBisnes: React.FC = () => (
  <AbsoluteFill style={{background: '#000'}}>
    {SCENES.map(([s, e, Scene], i) => (
      <Sequence key={i} from={f(s)} durationInFrames={f(e) - f(s)}>
        <Scene />
        {i > 0 ? <Flash /> : null}
      </Sequence>
    ))}
    <Captions />
    <Audio src={staticFile('suara.mp3')} />
  </AbsoluteFill>
);
