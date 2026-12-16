import React from 'react';
import {AbsoluteFill, Img, interpolate, spring, staticFile, useCurrentFrame, useVideoConfig} from 'remotion';
import {loadFont} from '@remotion/fonts';

// Fon disimpan dalam public/fonts (Anton, Oswald Bold, Google Fonts, lesen OFL).
export const ANTON = 'Anton';
export const OSWALD = 'Oswald';
loadFont({family: ANTON, url: staticFile('fonts/Anton.ttf')});
loadFont({family: OSWALD, url: staticFile('fonts/Oswald-Bold.ttf'), weight: '700'});

export const C = {
  yellow: '#FFD60A',
  red: '#C8102E',
  cream: '#EFE8D8',
  black: '#141414',
  white: '#FFFFFF',
};

export const sec = (s: number, fps = 30) => Math.round(s * fps);

export const Bg: React.FC<{dark?: boolean; lined?: boolean}> = ({dark, lined}) => (
  <AbsoluteFill>
    <Img
      src={staticFile(dark ? 'G2_kertas_hitam.jpg' : lined ? 'G1_kertas_krim_bergaris.jpg' : 'G1_kertas_krim.jpg')}
      style={{width: '100%', height: '100%', objectFit: 'cover'}}
    />
  </AbsoluteFill>
);

// Muncul dengan spring. at = saat relatif kepada babak.
export const Pop: React.FC<{
  at?: number;
  from?: 'up' | 'down' | 'left' | 'right' | 'scale';
  style?: React.CSSProperties;
  children: React.ReactNode;
}> = ({at = 0, from = 'up', style, children}) => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const p = spring({frame: frame - sec(at, fps), fps, config: {damping: 14, stiffness: 160, mass: 0.8}});
  const d = (1 - p) * 140;
  const t =
    from === 'up' ? `translateY(${d}px)` :
    from === 'down' ? `translateY(${-d}px)` :
    from === 'left' ? `translateX(${-d * 4}px)` :
    from === 'right' ? `translateX(${d * 4}px)` :
    `scale(${0.4 + 0.6 * p})`;
  return (
    <div style={{position: 'absolute', opacity: Math.min(1, p * 1.6), transform: t, ...style}}>{children}</div>
  );
};

export const Label: React.FC<{text: string; dark?: boolean}> = ({text, dark}) => (
  <div style={{position: 'absolute', top: 60, left: 0, right: 0, display: 'flex', alignItems: 'center', gap: 24, padding: '0 40px'}}>
    <div style={{flex: 1, height: 2, background: dark ? '#555' : '#9a9384'}} />
    <div
      style={{
        background: C.red, color: C.white, fontFamily: OSWALD, fontWeight: 700, fontStyle: 'italic',
        fontSize: 30, letterSpacing: 2, padding: '6px 22px', transform: 'rotate(-2deg)', textTransform: 'uppercase',
      }}
    >
      {text}
    </div>
    <div style={{flex: 1, height: 2, background: dark ? '#555' : '#9a9384'}} />
  </div>
);

export const Headline: React.FC<{lines: {t: string; color?: string; bg?: string}[]; size?: number}> = ({lines, size = 120}) => (
  <div style={{display: 'flex', flexDirection: 'column', alignItems: 'center', gap: 6}}>
    {lines.map((l, i) => (
      <div
        key={i}
        style={{
          fontFamily: ANTON, fontSize: size, lineHeight: 1.05, color: l.color ?? C.yellow, background: l.bg,
          padding: l.bg ? '4px 26px' : 0, textTransform: 'uppercase', textShadow: l.bg ? 'none' : '5px 5px 0 #000',
          transform: `rotate(${i % 2 ? 1.2 : -1.2}deg)`,
        }}
      >
        {l.t}
      </div>
    ))}
  </div>
);

// Foto dalam bingkai kertas, zoom perlahan.
export const Photo: React.FC<{src: string; w: number; h: number; rotate?: number; caption?: string}> = ({src, w, h, rotate = -1.5, caption}) => {
  const frame = useCurrentFrame();
  const z = interpolate(frame, [0, 300], [1.0, 1.12], {extrapolateRight: 'clamp'});
  return (
    <div style={{width: w, background: '#fbf8f0', padding: 14, transform: `rotate(${rotate}deg)`, boxShadow: '10px 14px 0 rgba(0,0,0,0.35)'}}>
      <div style={{width: w - 28, height: h, overflow: 'hidden', background: '#000'}}>
        <Img src={staticFile(src)} style={{width: '100%', height: '100%', objectFit: 'cover', transform: `scale(${z})`}} />
      </div>
      {caption ? (
        <div style={{fontFamily: OSWALD, fontWeight: 700, fontSize: 26, color: C.black, padding: '10px 4px 0', textTransform: 'uppercase'}}>{caption}</div>
      ) : null}
    </div>
  );
};

export const Cutout: React.FC<{src: string; h: number; name?: string; nameSide?: 'left' | 'right'}> = ({src, h, name, nameSide = 'left'}) => (
  <div style={{position: 'relative', height: h}}>
    <Img src={staticFile(src)} style={{height: h, filter: 'drop-shadow(10px 12px 0 rgba(0,0,0,0.35))'}} />
    {name ? (
      <div
        style={{
          position: 'absolute', bottom: 40, [nameSide]: -20, background: C.yellow, color: C.black, fontFamily: ANTON,
          fontSize: 40, padding: '4px 18px', transform: 'rotate(-3deg)', textTransform: 'uppercase', whiteSpace: 'nowrap',
        }}
      >
        {name}
      </div>
    ) : null}
  </div>
);

export const Card: React.FC<{dark?: boolean; w: number; children: React.ReactNode; rotate?: number}> = ({dark, w, children, rotate = 0}) => (
  <div
    style={{
      width: w, background: dark ? C.black : '#fbf8f0', color: dark ? C.white : C.black, padding: '22px 28px',
      transform: `rotate(${rotate}deg)`, boxShadow: '8px 10px 0 rgba(0,0,0,0.35)',
    }}
  >
    {children}
  </div>
);

export const Small: React.FC<{children: React.ReactNode; color?: string}> = ({children, color = C.red}) => (
  <div style={{fontFamily: OSWALD, fontWeight: 700, fontSize: 24, color, letterSpacing: 1, textTransform: 'uppercase'}}>{children}</div>
);
