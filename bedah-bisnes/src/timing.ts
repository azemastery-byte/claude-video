// Masa setiap frasa (saat) diselaraskan dengan jeda dalam suara.mp3 (ffmpeg silencedetect).
// Masa perkataan dalam frasa dianggar ikut panjang huruf, jadi sari kata lebih kurang tepat.
export const FPS = 30;
export const DURATION_S = 83.6;

type Phrase = [number, number, string];

export const PHRASES: Phrase[] = [
  [0.0, 1.18, 'Lima puluh juta ringgit.'],
  [1.61, 2.91, 'Dalam dua puluh lapan jam.'],
  [3.2, 4.96, 'Tiga ratus ribu helai baju raya.'],
  [5.5, 6.99, 'Bukan jenama besar KL.'],
  [7.18, 9.22, 'Ini tauke bengkel motor dari Perlis,'],
  [9.42, 10.12, 'Adib ESR.'],
  [10.53, 13.82, 'Pemain baru yang tiba-tiba goncang pasaran baju Melayu Malaysia.'],
  [14.29, 16.93, 'Sampai El Azman, founder Elrah Exclusive,'],
  [17.25, 18.0, 'terus bersuara:'],
  [18.42, 20.24, 'Sabar jap, abang dah on the way balik.'],
  [20.51, 21.98, 'Masuk kerja, kasi gegar!'],
  [22.51, 24.1, 'El Azman bukan calang-calang.'],
  [24.47, 29.5, 'Sejak 2014 dia kuasai pasaran dengan branding kelas atasan:'],
  [29.5, 35.66, 'duta selebriti, billboard gergasi kat TRX, puluhan butik fizikal dan ejen sampai Indonesia dan Thailand.'],
  [36.47, 37.88, 'Tapi tengok strategi Adib.'],
  [38.32, 39.07, 'Kosong ejen.'],
  [39.46, 42.72, 'Jual terus kat website sendiri sampai sistem pembayaran jammed.'],
  [42.95, 44.52, 'Dua puluh empat jam pertama,'],
  [44.77, 45.63, 'empat puluh juta.'],
  [45.81, 46.97, 'Dua puluh lapan jam,'],
  [47.19, 48.32, 'lima puluh juta ringgit.'],
  [48.76, 49.33, 'Rahsianya?'],
  [49.7, 50.34, 'Komuniti.'],
  [50.65, 56.6, 'Bertahun-tahun peminat ESR Motor percaya dia, sampai dia bayar zakat perniagaan empat juta ringgit.'],
  [57.32, 60.76, 'Rahsia kedua: cabutan bertuah khas untuk pembeli website.'],
  [61.13, 68.55, 'Dua Civic Type R, empat X-ADV, empat Bezza, lima RXZ, sepuluh pakej umrah dan duit raya seribu ringgit.'],
  [69.22, 71.38, 'Kita owner bisnes boleh belajar dua benda.'],
  [71.81, 73.68, 'El Azman menang sebab branding.'],
  [74.09, 76.13, 'Adib menang sebab jaga loyalty.'],
  [76.36, 79.9, 'Bila pelanggan dah setia, jual apa pun orang sanggup beratur.'],
  [79.9, 82.48, 'Kau team branding atau team komuniti?'],
  [82.68, 83.4, 'Komen kat bawah.'],
];

export type Word = {text: string; start: number; end: number};
export type Group = {words: Word[]; start: number; end: number};

export const WORDS: Word[] = PHRASES.flatMap(([s, e, t]) => {
  const ws = t.split(/\s+/);
  const total = ws.reduce((a, w) => a + w.length + 1, 0);
  let acc = s;
  return ws.map((w) => {
    const d = ((w.length + 1) / total) * (e - s);
    const word = {text: w, start: acc, end: acc + d};
    acc += d;
    return word;
  });
});

// Kumpulan 3 perkataan setiap baris sari kata, tak melangkau frasa.
export const GROUPS: Group[] = (() => {
  const out: Group[] = [];
  let i = 0;
  for (const [s, e] of PHRASES) {
    const inPhrase: Word[] = [];
    while (i < WORDS.length && WORDS[i].start < e - 1e-6 && WORDS[i].start >= s - 1e-6) {
      inPhrase.push(WORDS[i]);
      i++;
    }
    for (let k = 0; k < inPhrase.length; k += 3) {
      const ws = inPhrase.slice(k, k + 3);
      out.push({words: ws, start: ws[0].start, end: ws[ws.length - 1].end});
    }
  }
  return out;
})();

export const f = (s: number) => Math.round(s * FPS);
