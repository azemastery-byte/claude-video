# Editing Style Framework (5 Style)

Framework ni dibina daripada 5 video rujukan dalam Google Drive:
`Claude Video (Editing Framework) / Editing Style Framework Reference / Style 1–5.mp4`.

Semua rujukan adalah **video pendek menegak 9:16** (Reels/TikTok/Shorts), 12–40 saat, untuk jualan produk
skincare. Output framework: **1080×1920, 30 fps, H.264 (CRF 18), AAC 192 kbps**.

| Style | Jenis | Durasi rujukan | Suara | Muzik | Ringkasan |
|---|---|---|---|---|---|
| 1 | Talking-head | 25.7 s | Ya | Ya, perlahan | Satu take, kapsyen karaoke besar UPPERCASE, perkataan aktif cyan |
| 2 | B-roll produk | 13.5 s | Tiada | Ya | Tajuk sticker pop, checklist ✅ muncul satu-satu, CTA huruf terbang, whip + circle |
| 3 | Talking-head + B-roll | 40.0 s | Ya | Ya | Headline tetap atas, subtitle kecil (aktif kuning), jump cut rapat, cutaway produk |
| 4 | UGC natural | 29.2 s | Ya | Tiada | Hampir tanpa edit, teks hook statik 2 baris, satu transisi zoom-blur cermin |
| 5 | B-roll produk | 12.0 s | Tiada | Ya | Blok checklist ✅ hilang dengan sapuan berus, label per shot, teks taip ✨, light-leak ke CTA |

Preset penuh (nilai tepat) ada dalam `styles/styleN.json`. Enjin render: `scripts/style_edit.py`.

---

## Style 1: Karaoke Bold

**Rujukan:** host bertudung bercakap terus ke kamera sambil memegang produk, 25.7 s, satu take (tiada scene cut
dikesan), ~2.6 perkataan/saat.

- **Potongan:** tiada jump cut yang ketara. Hanya buang hujung depan/belakang dan jeda > 0.6 s
  (tinggal ~0.25 s).
- **Kapsyen (identiti utama style ni):**
  - Fon tebal sans-serif UPPERCASE (Poppins ExtraBold, ~78 px pada lebar 1080).
  - 2–4 perkataan setiap "page", maksimum 2 baris, ±14 aksara sebaris.
  - Putih, outline hitam tebal (~7 px) + bayang lembut.
  - **Perkataan yang sedang disebut bertukar cyan `#1AE7EA`** (karaoke).
  - Di tengah, pada ~74% ketinggian (bawah dagu, atas produk di meja).
- **Visual:** framing medium close-up statik, sedikit naik contrast/saturation dan sharpen.
- **Audio:** suara jelas dengan muzik latar perlahan (lebih kurang −9 dB di bawah suara). Rujukan −16.7 LUFS;
  framework menghantar output pada −14 LUFS.

## Style 2: Product Promo Pop

**Rujukan:** B-roll tangan memegang produk, 13.5 s, **tiada suara, muzik sahaja**.

- **Struktur beat (ikut masa rujukan):**
  1. 0.0–1.0 s: intro shot (kotak + jar), zoom-out cepat, tiada teks.
  2. 1.0–4.0 s: close-up produk. **Tajuk pop-in** (`POSTBIOTIC`): Poppins Black UPPERCASE, isian gradient
     pink→putih, outline hitam tebal, scale 0→115%→100%. **Tagline skrip** (`By Zafesha`, fon Pacifico, cyan
     dengan outline putih) pop selepas ~1 s.
  3. 4.0–9.0 s: jar dibuka. **Checklist** muncul satu demi satu (~1.25 s sekali) di kedudukan berselang-seli
     menuruni produk: `12g ✅`, `Skin Repair ✅`, `Hydrating ✅`, `SPF50+ ✅` (putih tebal + bayang + emoji ✅).
  4. 9.0–13.5 s: shot packshot. **CTA** `KLIK BEG / KUNING SEKARANG 🛎️`: setiap huruf terbang masuk dari arah
     rawak sambil berputar, kemudian kekal.
- **Transisi:** whip (motion-blur menegak + anjakan) antara shot, **circle reveal** ke shot terakhir.
- **Gerakan:** setiap shot ada ken-burns perlahan.

## Style 3: Headline + Subtitle + B-roll

**Rujukan:** talking-head bertenaga tinggi, 40 s, ~3.6 perkataan/saat (paling laju), produk dipegang ke kamera.

- **Potongan:** jump cut rapat. Jeda > 0.3 s dipotong (tinggal ~0.12 s). Setiap jump cut berselang
  **punch-in 100% ↔ 112%** untuk menyembunyikan lompatan.
- **Headline tetap** di atas (~8.5% ketinggian) sepanjang video: UPPERCASE putih tebal (Poppins Black ~60 px)
  dengan bayang gelap, contohnya `POSTBIOTIC HARGA KAW KAW`.
- **Subtitle** kecil (Poppins Bold ~42 px) UPPERCASE, 1 baris, 2–3 perkataan, perkataan aktif **kuning
  `#F2CF4A`**, pada ~72% ketinggian.
- **Cutaway B-roll** di bahagian tengah (rujukan 17.4–27.2 s, kira-kira 25% durasi): shot produk ~2–3 s
  setiap satu, suara berterusan. Headline dan subtitle kekal atas B-roll.
- **Audio:** sangat kuat dan padat (rujukan −7.6 LUFS) dengan muzik ~−10 dB bawah suara. Framework guna
  kompresi berat dan target −9 LUFS.

## Style 4: Natural UGC Hook

**Rujukan:** gaya review/UGC, 29 s, bercakap santai sambil calit produk.

- **Potongan:** minimum. Buang jeda > 0.7 s sahaja (natural, tak "over-edit").
- **Teks hook statik** sepanjang video, 2 baris di tengah (~71% ketinggian), huruf kecil:
  baris 1 putih (`foundation`, Poppins SemiBold), baris 2 **kuning `#EBC94B`** lebih besar
  (`rawat jeragat`, Poppins Bold). Tiada subtitle perkataan.
- **Satu transisi zoom-blur cermin** (frame mengecil, tepi dicerminkan, blur) pada jump cut berhampiran
  tengah video.
- **Audio:** suara asli, tiada muzik. Rujukan agak perlahan (−28.9 LUFS); framework hanya membersihkan
  sedikit dan menormalkan ke −14 LUFS.

## Style 5: Feature Checklist + Light Leak

**Rujukan:** B-roll jar foundation dipegang atas latar biru, 12 s, **muzik sahaja**.

- **Struktur beat:**
  1. 0–3.3 s: **blok checklist** di atas (`✅ jeragat pudar / ✅ cerahkan kulit / ✅ kecutkan jerawat /
     ✅ spf 25`), huruf kecil putih tebal + bayang. Blok ni hilang dengan **sapuan berus/percikan** (~0.45 s).
  2. ~1.7 s setiap satu: **label shot** 2 baris (`KOD 01 / cerah / kuning langsat`, `KOD 02 / sawo matang /
     tan skin`).
  3. ~1.7 s: **teks taip** dengan ✨ (`✨ tekstur ringan / & tak bercapuk`), rata kiri.
  4. **Light-leak / flash putih hangat**, kemudian shot CTA (~3.2 s) dengan teks taip UPPERCASE
     `DAPATKAN DALAM / BEG KUNING`.
- **Gerakan:** handheld + ken-burns perlahan.

---

## Corak bersama (semua style)

- Format menegak 9:16, produk sentiasa nampak dalam frame.
- **CTA "beg kuning"** (troli TikTok Shop) di hujung setiap video.
- Teks putih tebal sans-serif dengan bayang atau outline, emoji ✅ ✨ 🛎️ sebagai penanda.
- Warna aksen satu sahaja setiap video (cyan, kuning atau pink).
- Sasaran durasi: B-roll 12–15 s, talking-head 25–45 s.

---

## Cara guna (workflow)

1. Upload rakaman mentah ke Drive `Claude Video (Editing Framework)/Raw Video`
   (dan muzik, jika ada. Style 1, 2, 3 dan 5 dalam rujukan menggunakan muzik).
2. Beritahu Claude: **"Edit [nama fail] guna Style N"**, dengan teks yang diperlukan (jika ada):

   | Style | Input yang diperlukan | Teks / pilihan (job.json) |
   |---|---|---|
   | 1 | 1 klip bercakap | muzik (pilihan) |
   | 2 | 1 atau lebih klip B-roll | `title`, `subtitle`, `checklist[]`, `cta`, muzik |
   | 3 | 1 klip bercakap + klip B-roll | `headline`, `broll[]`, muzik |
   | 4 | 1 klip bercakap | `hook` (2 baris) |
   | 5 | 1 atau lebih klip B-roll | `checklist[]`, `labels[]`, `feature`, `cta`, muzik |

   Kalau teks tak diberi, Claude akan cadangkan berdasarkan isi video.
3. Claude akan:
   - muat turun klip, `analyze` (transkrip Whisper bahasa Melayu dengan cap masa setiap perkataan);
   - semak transkrip: betulkan ejaan kapsyen (`fix`), tandakan retake/blooper untuk dibuang (`remove`);
   - tulis `jobs/<nama>.json` dan `render`;
   - semak frame output, kemudian upload ke `Output`.

### Arahan (untuk Claude)

```bash
pip install faster-whisper opencv-python-headless   # sekali setiap sesi
```

```bash
python scripts/style_edit.py analyze --input work/raw/klip.mp4
```

```bash
python scripts/style_edit.py render --job jobs/contoh_style3.json
```

```bash
python scripts/style_edit.py render --style 1 --input work/raw/klip.mp4 --music work/raw/lagu.mp3
```

Contoh job untuk setiap style: `jobs/contoh_style{1..5}.json`. Medan job:

| Medan | Maksud |
|---|---|
| `style` | 1–5 |
| `inputs` | senarai fail. Talking: klip utama `[0]`. B-roll: semua klip |
| `music` | fail muzik (di-loop/potong ikut durasi) |
| `fix` | `{"salah": "betul"}`, pembetulan perkataan kapsyen |
| `remove` | `[[mula, tamat], ...]` saat sumber yang dibuang (retake, blooper) |
| `words` | fail transkrip yang telah disunting (ganti cache Whisper) |
| `crop_x` | 0–1, kedudukan crop mendatar untuk sumber landskap (0.5 = tengah) |
| `headline` / `hook` | teks Style 3 / Style 4 |
| `broll` | Style 3: `[{"src": fail, "in": saat}]`; `broll_at` (pilihan) = `[{"t", "dur", "src", "in"}]` masa output |
| `title`, `subtitle`, `checklist`, `labels`, `feature`, `cta` | teks Style 2 / 5 (`\n` = baris baru) |
| `shots` | Style 2/5: `[{"src": indeks_input, "in": saat}]` footage untuk setiap beat |
| `override` | tukar mana-mana nilai preset untuk satu video, contohnya `{"captions": {"active": "#FF4FA3"}}` |
| `captions` | `false` untuk tutup subtitle |
