import React from 'react';
import {AbsoluteFill, Img, interpolate, staticFile, useCurrentFrame, useVideoConfig} from 'remotion';
import {ANTON, Bg, C, Card, Cutout, Headline, Label, OSWALD, Photo, Pop, Small, sec} from './ui';

// Semua masa "at" dalam saat, relatif kepada mula babak.

export const S1Hook: React.FC = () => (
  <AbsoluteFill>
    <Bg dark />
    <AbsoluteFill style={{opacity: 0.28}}>
      <Img src={staticFile('B7_model_baju_esr_raya.jpg')} style={{width: '100%', height: '100%', objectFit: 'cover', filter: 'grayscale(1)'}} />
    </AbsoluteFill>
    <Label text="Bedah Bisnes Malaysia" dark />
    <Pop at={0} from="scale" style={{top: 170, left: 0, right: 0}}>
      <Headline lines={[{t: 'RM50 JUTA'}, {t: 'DALAM 28 JAM?', color: C.black, bg: C.cream}]} size={150} />
    </Pop>
    <Pop at={0.3} from="left" style={{left: 30, top: 640}}>
      <Cutout src="P1_adib_esr.png" h={760} name="Adib ESR" />
    </Pop>
    <Pop at={1.6} from="right" style={{right: 20, top: 700}}>
      <Cutout src="P2_el_azman.png" h={720} name="El Azman" nameSide="right" />
    </Pop>
    <Pop at={3.2} from="up" style={{left: 140, right: 140, top: 520}}>
      <div style={{fontFamily: ANTON, fontSize: 64, color: C.white, textAlign: 'center', textShadow: '4px 4px 0 #000'}}>
        ±300,000 HELAI BAJU RAYA
      </div>
    </Pop>
  </AbsoluteFill>
);

export const S2Fakta: React.FC = () => (
  <AbsoluteFill>
    <Bg dark />
    <Label text="Fakta sebenar · Perlis" dark />
    <Pop at={0} from="up" style={{left: 70, top: 170}}>
      <Photo src="B5_adib_tunjuk_jualan_rm40juta.jpg" w={940} h={640} caption="Adib ESR (kanan) tunjuk dashboard jualan · Foto: mStar / TMU" />
    </Pop>
    <Pop at={1.7} from="left" style={{left: 70, top: 930}}>
      <Card w={940} rotate={-1}>
        <Small>Bukan jenama besar KL</Small>
        <div style={{fontFamily: ANTON, fontSize: 84, lineHeight: 1.05}}>TAUKE BENGKEL MOTOR</div>
        <div style={{fontFamily: OSWALD, fontWeight: 700, fontSize: 34}}>ESR MOTOR · PERLIS</div>
      </Card>
    </Pop>
    <Pop at={5.0} from="scale" style={{left: 120, top: 1270}}>
      <div style={{background: C.yellow, fontFamily: ANTON, fontSize: 54, padding: '6px 26px', transform: 'rotate(-2deg)'}}>GONCANG PASARAN BAJU MELAYU</div>
    </Pop>
  </AbsoluteFill>
);

export const S3Respon: React.FC = () => (
  <AbsoluteFill>
    <Bg lined />
    <Label text="Respon El Azman" />
    <Pop at={0} from="up" style={{left: 70, top: 170}}>
      <Photo src="B4_billboard_trx_1.jpg" w={940} h={560} rotate={1} />
    </Pop>
    <Pop at={0.4} from="right" style={{right: 40, top: 300}}>
      <Cutout src="P2_el_azman_alt.png" h={560} />
    </Pop>
    <Pop at={0.8} from="left" style={{left: 70, top: 790}}>
      <Small>Founder Elrah Exclusive</Small>
    </Pop>
    <Pop at={4.1} from="left" style={{left: 70, top: 850}}>
      <Card dark w={940} rotate={-1}>
        <div style={{fontFamily: ANTON, fontSize: 64, lineHeight: 1.15}}>"SABAR JAP, ABANG DAH ON THE WAY BALIK…"</div>
        <Pop at={6.2} from="up" style={{position: 'relative'}}>
          <div style={{fontFamily: ANTON, fontSize: 76, color: C.yellow, lineHeight: 1.15}}>"MASUK KERJA, KASI GEGAR!"</div>
        </Pop>
      </Card>
    </Pop>
  </AbsoluteFill>
);

const Timeline: React.FC = () => {
  const frame = useCurrentFrame();
  const w = interpolate(frame, [sec(0.3), sec(2.5)], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});
  return (
    <div style={{position: 'absolute', top: 150, left: 60, right: 60}}>
      <div style={{display: 'flex', justifyContent: 'space-between', fontFamily: ANTON, fontSize: 56}}>
        <span>2014</span><span>2020</span><span>2026</span>
      </div>
      <div style={{height: 8, background: '#cfc7b4', marginTop: 8}}>
        <div style={{height: 8, width: `${w * 100}%`, background: C.yellow, borderRight: `14px solid ${C.red}`}} />
      </div>
      <Small color={C.black}>12 tahun · pencetus baju Melayu slim-fit Malaysia</Small>
    </div>
  );
};

export const S4Elrah: React.FC = () => (
  <AbsoluteFill>
    <Bg lined />
    <Label text="Kem Elrah Exclusive" />
    <Timeline />
    <Pop at={1.2} from="scale" style={{right: 60, top: 330}}>
      <Card dark w={520} rotate={1}>
        <Small color={C.yellow}>Strategi El Azman</Small>
        <div style={{fontFamily: ANTON, fontSize: 64, lineHeight: 1.05}}>BRAND PRESTIGE<br /><span style={{color: C.yellow}}>TAHAP A-LIST</span></div>
      </Card>
    </Pop>
    <Pop at={0.5} from="left" style={{left: 40, top: 330}}>
      <Cutout src="P2_el_azman.png" h={600} />
    </Pop>
    <Pop at={8.4} from="up" style={{left: 70, top: 960}}>
      <Photo src="B4_billboard_trx_2.jpg" w={560} h={420} rotate={-2} caption="Billboard gergasi · TRX KL" />
    </Pop>
    <Pop at={7.0} from="right" style={{right: 50, top: 700}}>
      <Photo src="P3_rodtang_baju_elrah.jpg" w={440} h={300} rotate={2} caption="Rodtang berbaju Elrah" />
    </Pop>
    <Pop at={10.3} from="right" style={{right: 50, top: 1130}}>
      <Card w={420} rotate={1}>
        <div style={{fontFamily: ANTON, fontSize: 40}}>PULUHAN BUTIK + EJEN</div>
        <div style={{fontFamily: ANTON, fontSize: 52, color: C.red}}>MY · ID · TH</div>
      </Card>
    </Pop>
  </AbsoluteFill>
);

const Counter: React.FC<{steps: [number, number, number, number][]}> = ({steps}) => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const t = frame / fps;
  let v = 0;
  for (const [s, e, a, b] of steps) {
    if (t >= s) v = interpolate(t, [s, e], [a, b], {extrapolateRight: 'clamp'});
  }
  return <span>RM {Math.round(v).toLocaleString('en-US')}</span>;
};

const Bar: React.FC<{at: number; h: number; color: string; label: string; top: string}> = ({at, h, color, label, top}) => {
  const frame = useCurrentFrame();
  const p = interpolate(frame, [sec(at), sec(at + 1.2)], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});
  return (
    <div style={{display: 'flex', flexDirection: 'column', alignItems: 'center', justifyContent: 'flex-end', height: 520, width: 300}}>
      <div style={{fontFamily: ANTON, fontSize: 44, color: color === C.yellow ? C.red : C.black, opacity: p}}>{top}</div>
      <div style={{width: 230, height: h * p, background: color, border: '4px solid #000'}} />
      <div style={{fontFamily: OSWALD, fontWeight: 700, fontSize: 26, marginTop: 10}}>{label}</div>
    </div>
  );
};

export const S5Strategi: React.FC = () => (
  <AbsoluteFill>
    <Bg dark />
    <Label text="Strategi Adib ESR" dark />
    <Pop at={1.85} from="left" style={{left: 60, top: 160}}>
      <div style={{display: 'flex', alignItems: 'center', gap: 30}}>
        <div style={{background: C.cream, fontFamily: ANTON, fontSize: 58, padding: '8px 30px', textDecoration: 'line-through', textDecorationColor: C.red, textDecorationThickness: 8}}>0 EJEN</div>
        <div style={{fontFamily: ANTON, fontSize: 70, color: C.white}}>→</div>
        <div style={{background: C.yellow, fontFamily: ANTON, fontSize: 58, padding: '8px 30px'}}>WEBSITE ESR</div>
      </div>
    </Pop>
    <Pop at={3.0} from="scale" style={{left: 60, top: 320}}>
      <div style={{background: C.red, color: C.white, fontFamily: OSWALD, fontWeight: 700, fontSize: 34, padding: '8px 22px'}}>SISTEM PEMBAYARAN JAMMED · VIRTUAL QUEUE</div>
    </Pop>
    <Pop at={0} from="up" style={{left: 60, top: 430}}>
      <Card w={960}>
        <Small>Laporan media · mStar (RM40 juta) & laporan lain (RM50 juta)</Small>
        <div style={{fontFamily: ANTON, fontSize: 110, lineHeight: 1.05}}>
          <Counter steps={[[6.5, 9.2, 0, 40000000], [9.35, 11.8, 40000000, 50013853]]} />
        </div>
        <div style={{display: 'flex', justifyContent: 'space-around', marginTop: 20}}>
          <Bar at={6.5} h={360} color={C.black} label="< 24 JAM" top="RM40 JUTA+" />
          <Bar at={9.35} h={450} color={C.yellow} label="28 JAM" top="RM50 JUTA" />
        </div>
      </Card>
    </Pop>
  </AbsoluteFill>
);

export const S6Komuniti: React.FC = () => (
  <AbsoluteFill>
    <Bg lined />
    <Label text="Rahsia #1 · Komuniti setia" />
    <Pop at={0.9} from="scale" style={{left: 0, right: 0, top: 160}}>
      <Headline lines={[{t: 'KOMUNITI', color: C.black, bg: C.yellow}]} size={140} />
    </Pop>
    <Pop at={1.9} from="left" style={{left: 70, top: 400}}>
      <Photo src="B7_model_baju_esr_raya.jpg" w={520} h={600} rotate={-2} caption="Koleksi ESR Raya" />
    </Pop>
    <Pop at={2.3} from="right" style={{right: 40, top: 420}}>
      <Cutout src="P1_adib_esr.png" h={560} />
    </Pop>
    <Pop at={5.7} from="up" style={{left: 70, top: 1120}}>
      <Card dark w={940} rotate={1}>
        <Small color={C.yellow}>Bukti trust · mStar</Small>
        <div style={{fontFamily: ANTON, fontSize: 92, lineHeight: 1.05}}>ZAKAT <span style={{color: C.yellow}}>RM4 JUTA</span> · PERLIS</div>
      </Card>
    </Pop>
  </AbsoluteFill>
);

const PRIZES: [string, string, number][] = [
  ['2×', 'Honda Civic Type R', 0.0],
  ['4×', 'Honda X-ADV 750', 1.3],
  ['4×', 'Perodua Bezza', 2.4],
  ['5×', 'Yamaha RXZ', 3.3],
  ['10×', 'Pakej Umrah', 4.4],
  ['RM1,000', 'Duit Raya', 6.0],
];

export const S7Cabutan: React.FC = () => (
  <AbsoluteFill>
    <Bg dark />
    <Label text="Rahsia #2 · Cabutan bertuah" dark />
    <Pop at={0} from="scale" style={{left: 0, right: 0, top: 170}}>
      <Headline lines={[{t: 'CABUTAN BERTUAH'}, {t: 'KHAS PEMBELI WEBSITE', color: C.black, bg: C.cream}]} size={104} />
    </Pop>
    <div style={{position: 'absolute', top: 520, left: 60, right: 60, display: 'grid', gridTemplateColumns: '1fr 1fr', gap: 24}}>
      {PRIZES.map(([n, name, at], i) => (
        <Pop key={i} at={3.8 + at} from="up" style={{position: 'relative'}}>
          <div style={{background: i === 0 || i === 5 ? C.yellow : C.cream, padding: '18px 22px', boxShadow: '6px 8px 0 rgba(0,0,0,0.5)'}}>
            <div style={{fontFamily: ANTON, fontSize: 70, color: C.red, lineHeight: 1}}>{n}</div>
            <div style={{fontFamily: OSWALD, fontWeight: 700, fontSize: 32, textTransform: 'uppercase'}}>{name}</div>
          </div>
        </Pop>
      ))}
    </div>
  </AbsoluteFill>
);

const Panel: React.FC<{src: string; who: string; win: string; dim: boolean}> = ({src, who, win, dim}) => (
  <div style={{width: 450, background: '#fbf8f0', boxShadow: '8px 10px 0 rgba(0,0,0,0.35)', opacity: dim ? 0.35 : 1, filter: dim ? 'grayscale(1)' : 'none'}}>
    <div style={{height: 560, background: C.black, display: 'flex', alignItems: 'flex-end', justifyContent: 'center', overflow: 'hidden'}}>
      <Img src={staticFile(src)} style={{height: 540}} />
    </div>
    <div style={{padding: 18}}>
      <Small>{who}</Small>
      <div style={{fontFamily: ANTON, fontSize: 54, lineHeight: 1.05}}>{win}</div>
    </div>
  </div>
);

export const S8Moral: React.FC = () => {
  const frame = useCurrentFrame();
  const t = frame / 30;
  // babak mula 68.94s: El Azman 71.81 → 2.87, Adib 74.09 → 5.15, beratur 76.36 → 7.42
  const focus = t < 2.87 ? 'both' : t < 5.15 ? 'el' : t < 7.42 ? 'adib' : 'both';
  return (
    <AbsoluteFill>
      <Bg lined />
      <Label text="Moral owner bisnes" />
      <Pop at={0} from="scale" style={{left: 0, right: 0, top: 160}}>
        <Headline lines={[{t: '2 KUASA BESAR DALAM BISNES', color: C.black}]} size={78} />
      </Pop>
      <Pop at={0.4} from="up" style={{left: 60, top: 320}}>
        <div style={{display: 'flex', gap: 60}}>
          <Panel src="P2_el_azman.png" who="El Azman · Elrah" win="MENANG SEBAB BRANDING" dim={focus === 'adib'} />
          <Panel src="P1_adib_esr.png" who="Adib ESR · ESR Raya" win="JAGA LOYALTY" dim={focus === 'el'} />
        </div>
      </Pop>
      <Pop at={7.6} from="scale" style={{left: 80, top: 1240}}>
        <div style={{background: C.yellow, fontFamily: ANTON, fontSize: 60, padding: '8px 28px', transform: 'rotate(-2deg)'}}>JUAL APA PUN, ORANG SANGGUP BERATUR!</div>
      </Pop>
    </AbsoluteFill>
  );
};

export const S9CTA: React.FC = () => (
  <AbsoluteFill>
    <Bg lined />
    <Label text="Soalan owner bisnes" />
    <Pop at={0} from="scale" style={{left: 0, right: 0, top: 170}}>
      <Headline lines={[{t: 'PILIH TEAM MANA?', color: C.black}]} size={130} />
    </Pop>
    <Pop at={0.2} from="left" style={{left: 30, top: 420}}>
      <Cutout src="P2_el_azman.png" h={700} />
    </Pop>
    <Pop at={0.4} from="right" style={{right: 30, top: 460}}>
      <Cutout src="P1_adib_esr.png" h={660} />
    </Pop>
    <Pop at={0.6} from="up" style={{left: 60, top: 1140}}>
      <div style={{display: 'flex', gap: 40}}>
        <div style={{width: 460, background: C.black, color: C.white, fontFamily: ANTON, fontSize: 54, textAlign: 'center', padding: 14}}>TEAM BRANDING</div>
        <div style={{width: 460, background: C.yellow, fontFamily: ANTON, fontSize: 54, textAlign: 'center', padding: 14}}>TEAM KOMUNITI</div>
      </div>
    </Pop>
    <Pop at={2.8} from="scale" style={{left: 0, right: 0, top: 1300}}>
      <div style={{fontFamily: ANTON, fontStyle: 'italic', fontSize: 58, textAlign: 'center'}}>KOMEN PILIHAN KAU KAT BAWAH!</div>
    </Pop>
  </AbsoluteFill>
);
