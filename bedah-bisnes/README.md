# Bedah Bisnes – template video menegak (Remotion)

Video 1080x1920, 30fps. Grafik gaya kolaj kertas, sari kata berserlah kuning, suara AI.

- `src/timing.ts` – masa setiap frasa (diselaraskan dengan jeda dalam `public/suara.mp3`), sari kata dijana dari sini.
- `src/Scenes.tsx` – 9 babak. Tukar teks/gambar di sini.
- `src/ui.tsx` – komponen: Label, Headline, Photo, Cutout, Card, Pop.
- `public/` – gambar, tekstur, fon, suara (gambar & suara tidak di-commit, ambil dari folder projek `bedah-bisnes/`).

```
npm install
npx remotion studio        # pratonton
npx remotion render BedahBisnes out/video_raw.mp4
ffmpeg -i out/video_raw.mp4 -c:v copy -af loudnorm=I=-14:TP=-1.5 -c:a aac -b:a 192k out/video.mp4
```
