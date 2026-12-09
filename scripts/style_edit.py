#!/usr/bin/env python3
"""Short-form style editor.

Renders raw footage into one of the five reference editing styles defined in
styles/styleN.json (see STYLES.md for the analysis behind each preset).

  # 1. talking-head styles (1, 3, 4): transcribe first, review/fix words
  python scripts/style_edit.py analyze --input raw/clip.mp4
  # 2. render
  python scripts/style_edit.py render --job jobs/my_job.json
  python scripts/style_edit.py render --style 1 --input raw/clip.mp4

Pipeline: plan shots (from transcript cuts or B-roll beats) -> decode each shot
with ffmpeg (scaled/cropped to 1080x1920@30) -> per-frame compositing in numpy
(transitions, punch-in/ken-burns, animated text sprites rendered with Pillow)
-> x264 encode; audio is cut on the same frame-quantised segment list,
cleaned, mixed with music and loudness-normalised, then muxed.
"""
import argparse, json, math, os, random, subprocess, sys, wave
from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = Path(__file__).resolve().parent.parent
W, H, FPS = 1080, 1920, 30
SR = 48000
FONT_DIR = ROOT / "assets" / "fonts"
EMOJI_FONT = "/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf"
WORK = ROOT / "work"
OUT = ROOT / "output"


# ----------------------------------------------------------------- utilities
def run(cmd, **kw):
    r = subprocess.run(cmd, capture_output=True, text=True, **kw)
    if r.returncode:
        sys.stderr.write(r.stderr[-3000:])
        raise SystemExit(f"command failed: {' '.join(map(str, cmd[:6]))} ...")
    return r.stdout


def probe_duration(path):
    return float(run(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                      "-of", "csv=p=0", str(path)]).strip())


def has_audio(path):
    return bool(run(["ffprobe", "-v", "error", "-select_streams", "a", "-show_entries",
                     "stream=index", "-of", "csv=p=0", str(path)]).strip())


def hex2rgb(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def q(t):
    """Quantise a time to the frame grid."""
    return round(t * FPS) / FPS


def ease_out(p):
    p = min(max(p, 0.0), 1.0)
    return 1 - (1 - p) ** 3


def pop_scale(p):
    """0 -> 1.15 -> 1 overshoot over p in [0,1]."""
    p = min(max(p, 0.0), 1.0)
    if p < 0.6:
        return 1.15 * ease_out(p / 0.6)
    return 1.15 - 0.15 * ease_out((p - 0.6) / 0.4)


def load_preset(style):
    return json.load(open(ROOT / "styles" / f"style{int(style)}.json"))


def deep_merge(a, b):
    out = dict(a)
    for k, v in (b or {}).items():
        out[k] = deep_merge(out[k], v) if isinstance(v, dict) and isinstance(out.get(k), dict) else v
    return out


# ------------------------------------------------------------ audio helpers
def read_audio(path, sr=SR):
    """Whole audio track as float32 stereo array (n, 2)."""
    if not has_audio(path):
        return np.zeros((int(probe_duration(path) * sr), 2), np.float32)
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(path), "-vn", "-ac", "2", "-ar", str(sr),
                          "-f", "f32le", "-"], capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32).reshape(-1, 2).copy()


def write_wav(path, a, sr=SR):
    a = np.clip(a, -1, 1)
    with wave.open(str(path), "wb") as w:
        w.setnchannels(a.shape[1]); w.setsampwidth(2); w.setframerate(sr)
        w.writeframes((a * 32767).astype(np.int16).tobytes())


def cut_audio(src_audio, segments, sr=SR, fade=0.008):
    """Concatenate [a,b) slices with tiny fades to avoid clicks at cuts."""
    parts, nf = [], int(fade * sr)
    for a, n in segments:  # a = start seconds, n = frames
        s = int(round(a * sr)); e = s + int(round(n / FPS * sr))
        seg = src_audio[s:e]
        if len(seg) < e - s:
            seg = np.concatenate([seg, np.zeros((e - s - len(seg), 2), np.float32)])
        seg = seg.copy()
        if len(seg) > 2 * nf:
            ramp = np.linspace(0, 1, nf, dtype=np.float32)[:, None]
            seg[:nf] *= ramp; seg[-nf:] *= ramp[::-1]
        parts.append(seg)
    return np.concatenate(parts) if parts else np.zeros((0, 2), np.float32)


COMP = {
    "light": "acompressor=threshold=-20dB:ratio=2:attack=15:release=200:makeup=1",
    "medium": "acompressor=threshold=-22dB:ratio=3:attack=10:release=180:makeup=2",
    "heavy": "acompressor=threshold=-26dB:ratio=5:attack=5:release=120:makeup=4",
}


def music_bed(music, dur, out_wav):
    """Loop/trim the music file to exactly `dur` seconds."""
    m = read_audio(music)
    n = int(round(dur * SR)) + SR
    if len(m) == 0:
        m = np.zeros((n, 2), np.float32)
    m = np.tile(m, (n // len(m) + 1, 1))[:n]
    write_wav(out_wav, m)
    return out_wav


def master_audio(voice_wav, out_wav, dur, acfg, music=None):
    """Clean voice, optionally lay a music bed under it, loudness-normalise."""
    lufs = acfg.get("lufs", -14)
    vchain = ["highpass=f=80"]
    if acfg.get("denoise"):
        vchain.append("afftdn=nf=-28")
    if acfg.get("comp"):
        vchain.append(COMP[acfg["comp"]])
    vchain.append("loudnorm=I=-16:TP=-2:LRA=9,aresample=48000")
    inputs = ["-i", str(voice_wav)]
    if music and acfg.get("music_db") is not None:
        inputs += ["-i", str(music_bed(music, dur, Path(out_wav).with_name("music_bed.wav")))]
        mdb = -16 + float(acfg["music_db"])
        fc = (f"[0:a]{','.join(vchain)}[v];"
              f"[1:a]atrim=0:{dur:.3f},asetpts=PTS-STARTPTS,loudnorm=I={mdb}:TP=-3,aresample=48000,"
              f"afade=t=in:d=0.3,afade=t=out:st={max(dur - 0.8, 0):.3f}:d=0.8[m];"
              f"[v][m]amix=inputs=2:normalize=0:duration=first[x];"
              f"[x]loudnorm=I={lufs}:TP=-1:LRA=9,aresample=48000,alimiter=limit=0.95[out]")
    else:
        fc = f"[0:a]{','.join(vchain)},loudnorm=I={lufs}:TP=-1:LRA=9,aresample=48000,alimiter=limit=0.95[out]"
    run(["ffmpeg", "-y", "-v", "error", *inputs, "-filter_complex", fc, "-map", "[out]",
         "-t", f"{dur:.3f}", "-ar", str(SR), "-ac", "2", str(out_wav)])


def music_only(out_wav, dur, acfg, music=None, fallback_wav=None):
    lufs = acfg.get("lufs", -14)
    if music:
        fc = (f"[0:a]atrim=0:{dur:.3f},asetpts=PTS-STARTPTS,afade=t=in:d=0.15,"
              f"afade=t=out:st={max(dur - 0.7, 0):.3f}:d=0.7,loudnorm=I={lufs}:TP=-1,aresample=48000,alimiter=limit=0.95[out]")
        bed = music_bed(music, dur, Path(out_wav).with_name("music_bed.wav"))
        run(["ffmpeg", "-y", "-v", "error", "-i", str(bed), "-filter_complex", fc,
             "-map", "[out]", "-t", f"{dur:.3f}", "-ar", str(SR), "-ac", "2", str(out_wav)])
    else:  # no music supplied: keep the clips' own sound, quietly
        db = acfg.get("orig_db", -18)
        run(["ffmpeg", "-y", "-v", "error", "-i", str(fallback_wav), "-af",
             f"loudnorm=I={db}:TP=-2,aresample=48000,afade=t=out:st={max(dur - 0.7, 0):.3f}:d=0.7",
             "-t", f"{dur:.3f}", "-ar", str(SR), "-ac", "2", str(out_wav)])


# ------------------------------------------------------------- transcription
def transcribe(path, model="small", lang="ms"):
    WORK.mkdir(exist_ok=True)
    cache = WORK / f"{Path(path).stem}.words.json"
    if cache.exists():
        return json.load(open(cache)), cache
    from faster_whisper import WhisperModel
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(path), "-vn", "-ac", "1", "-ar", "16000",
                          "-f", "s16le", "-"], capture_output=True, check=True).stdout
    audio = np.frombuffer(raw, np.int16).astype(np.float32) / 32768
    m = WhisperModel(model, device="cpu", compute_type="int8", cpu_threads=os.cpu_count() or 4)
    segs, _ = m.transcribe(audio, language=lang, word_timestamps=True, beam_size=5,
                           vad_filter=True, vad_parameters=dict(min_silence_duration_ms=300))
    words = []
    for s in segs:
        for w in s.words:
            if w.word.strip():
                words.append({"s": round(w.start, 3), "e": round(w.end, 3), "w": w.word.strip()})
    json.dump(words, open(cache, "w"), ensure_ascii=False, indent=0)
    return words, cache


def print_transcript(words, per_line=12):
    for i in range(0, len(words), per_line):
        chunk = words[i:i + per_line]
        print(f"[{chunk[0]['s']:7.2f}] " + " ".join(w["w"] for w in chunk))


# -------------------------------------------------------------- cut planning
def plan_talking_cuts(words, dur, cuts, remove=()):
    """Return [(src_start, n_frames)] keeping speech, tightening pauses and
    dropping any word inside a `remove` range (retakes, bloopers)."""
    def removed(w):
        return any(a <= (w["s"] + w["e"]) / 2 <= b for a, b in remove)

    def gap_has_removal(e, s):
        return any(a < s and b > e for a, b in remove)

    kept = [w for w in words if not removed(w)]
    if not kept:
        raise SystemExit("no words left to keep")
    pre, post = cuts["pad_pre"], cuts["pad_post"]
    maxgap, keep = cuts["max_pause"], cuts["keep_pause"]
    segs = []
    a = max(0.0, kept[0]["s"] - pre)
    for prev, nxt in zip(kept, kept[1:]):
        gap = nxt["s"] - prev["e"]
        if gap > maxgap or gap_has_removal(prev["e"], nxt["s"]):
            half = min(keep / 2 + 0.03, gap / 2) if gap > 0 else 0
            segs.append((a, prev["e"] + max(half, min(post, gap / 2))))
            a = nxt["s"] - max(half, min(pre, gap / 2))
    segs.append((a, min(dur, kept[-1]["e"] + post)))
    out = []
    for a, b in segs:
        a, b = q(max(0, a)), q(min(dur, b))
        n = int(round((b - a) * FPS))
        if n >= 3:
            out.append((a, n))
    return out, kept


def merge_fragments(words):
    """Join Whisper pieces like 'besar' + '-besar' or '12' + '.12' into one caption word."""
    out = []
    for w in words:
        t = w["w"]
        if out and (t.startswith("-") or (t.startswith(".") and t[1:2].isdigit())):
            out[-1] = dict(out[-1], e=w["e"], w=out[-1]["w"].rstrip(",.") + t)
        else:
            out.append(dict(w))
    return out


def snap_quiet(audio, t, win=0.09, sr=SR):
    """Move a cut point to the quietest 10 ms within +/- win seconds."""
    a0 = max(0, int((t - win) * sr)); a1 = min(len(audio), int((t + win) * sr))
    if a1 - a0 < int(0.02 * sr):
        return t
    x = audio[a0:a1].mean(1) ** 2
    n = int(0.01 * sr)
    e = np.convolve(x, np.ones(n) / n, mode="same")
    return (a0 + int(np.argmin(e))) / sr


def plan_explicit(words, segments, audio, dur):
    """Job-defined source ranges [[a, b], ...] (in order) -> segs + the words inside them."""
    segs, kept = [], []
    for a, b in segments:
        a = q(max(0.0, snap_quiet(audio, a))); b = q(min(dur, snap_quiet(audio, b)))
        n = int(round((b - a) * FPS))
        if n >= 3:
            segs.append((a, n))
            kept += [w for w in words if a <= (w["s"] + w["e"]) / 2 <= b]
    return segs, kept


def map_words(kept, segs):
    """Map source word times onto the output timeline."""
    out, t0 = [], 0.0
    bounds = []
    for a, n in segs:
        bounds.append((a, a + n / FPS, t0)); t0 += n / FPS
    last_seg = None
    for w in kept:
        mid = (w["s"] + w["e"]) / 2
        for k, (a, b, o) in enumerate(bounds):
            if a - 0.05 <= mid <= b + 0.05:
                s = o + max(0.0, w["s"] - a); e = o + min(b - a, w["e"] - a)
                # a caption page never spans a cut: flag the first word after one
                out.append({"s": s, "e": max(e, s + 0.05), "w": w["w"], "brk": last_seg is not None and k != last_seg})
                last_seg = k
                break
    return out


# ---------------------------------------------------------- text rendering
_font_cache, _emoji_cache = {}, {}


def font(name, size):
    key = (name, size)
    if key not in _font_cache:
        p = FONT_DIR / name
        _font_cache[key] = ImageFont.truetype(str(p if p.exists() else name), size)
    return _font_cache[key]


def is_emoji(ch):
    cp = ord(ch)
    return cp >= 0x1F000 or 0x2600 <= cp <= 0x27BF or 0x2B00 <= cp <= 0x2BFF


def emoji_img(ch, size):
    key = (ch, size)
    if key not in _emoji_cache:
        ef = ImageFont.truetype(EMOJI_FONT, 109)
        im = Image.new("RGBA", (160, 160), (0, 0, 0, 0))
        ImageDraw.Draw(im).text((10, 10), ch, font=ef, embedded_color=True)
        im = im.crop(im.getbbox())
        s = size / im.height
        _emoji_cache[key] = im.resize((max(1, int(im.width * s)), size), Image.LANCZOS)
    return _emoji_cache[key]


def split_runs(text):
    """Split text into (chunk, is_emoji) pieces; drop variation selectors."""
    out = []
    for ch in text:
        if ch in "️‍":
            continue
        e = is_emoji(ch)
        if out and out[-1][1] == e and not e:
            out[-1][0] += ch
        else:
            out.append([ch, e])
    return out


def render_block(lines, stroke=0, stroke_color="#000000", shadow=None, shadow_color="#000000",
                 line_gap=0.05, align="center", reveal=None):
    """Render lines of styled runs into an RGBA numpy sprite.

    lines: [[{"text", "font", "size", "color" | "gradient"}...], ...]
    reveal: draw only the first N characters (typewriter), layout stays fixed.
    """
    pad = stroke + 30
    metrics = []
    for line in lines:
        x, items, size_max = 0, [], 0
        for run_ in line:
            f = font(run_["font"], run_["size"]); size_max = max(size_max, run_["size"])
            for chunk, emo in split_runs(run_["text"]):
                if emo:
                    esz = int(run_["size"] * 0.92)
                    w_ = emoji_img(chunk, esz).width
                    items.append((x, chunk, True, run_, w_)); x += w_ + int(run_["size"] * 0.06)
                else:
                    w_ = f.getlength(chunk)
                    items.append((x, chunk, False, run_, w_)); x += w_
        metrics.append((x, size_max, items))
    lw = max(m[0] for m in metrics) if metrics else 1
    heights = [int(m[1] * (1.25 + line_gap)) for m in metrics]
    cw, ch = int(lw + 2 * pad), int(sum(heights) + 2 * pad)
    fill = Image.new("RGBA", (cw, ch), (0, 0, 0, 0))
    strk = Image.new("RGBA", (cw, ch), (0, 0, 0, 0))
    df, ds = ImageDraw.Draw(fill), ImageDraw.Draw(strk)
    y, shown = pad, 0
    for (lwid, size_max, items), lh in zip(metrics, heights):
        x0 = pad + {"center": (lw - lwid) / 2, "left": 0, "right": lw - lwid}[align]
        for x, chunk, emo, run_, w_ in items:
            if reveal is not None:
                left = reveal - shown
                if left <= 0:
                    break
                if not emo and len(chunk) > left:
                    chunk = chunk[:left]
                shown += 1 if emo else len(chunk)
            f = font(run_["font"], run_["size"])
            base_y = y + (size_max - run_["size"]) * 0.9
            if emo:
                em = emoji_img(chunk, int(run_["size"] * 0.92))
                fill.alpha_composite(em, (int(x0 + x), int(base_y + run_["size"] * 0.22)))
                continue
            if stroke:
                ds.text((x0 + x, base_y), chunk, font=f, fill=hex2rgb(stroke_color) + (255,),
                        stroke_width=stroke, stroke_fill=hex2rgb(stroke_color) + (255,))
            if "gradient" in run_:
                mask = Image.new("L", (cw, ch), 0)
                ImageDraw.Draw(mask).text((x0 + x, base_y), chunk, font=f, fill=255)
                bb = mask.getbbox() or (0, 0, cw, ch)
                c1, c2 = (np.array(hex2rgb(c), np.float32) for c in run_["gradient"])
                t = np.clip((np.arange(ch) - bb[1]) / max(1, bb[3] - bb[1]), 0, 1)[:, None, None]
                grad = (c1 * (1 - t) + c2 * t).repeat(cw, 1).astype(np.uint8)
                g = Image.fromarray(np.dstack([grad, np.array(mask)]), "RGBA")
                fill.alpha_composite(g)
            else:
                df.text((x0 + x, base_y), chunk, font=f, fill=hex2rgb(run_["color"]) + (255,))
        y += lh
    img = Image.alpha_composite(strk, fill)
    if shadow:
        dx, dy, blur, op = shadow
        a = img.getchannel("A").filter(ImageFilter.GaussianBlur(blur)) if blur else img.getchannel("A")
        a = a.point(lambda v: int(min(255, v * op * (1.6 if blur else 1))))
        sh = Image.new("RGBA", (cw, ch), hex2rgb(shadow_color) + (0,))
        sh.putalpha(a)
        base = Image.new("RGBA", (cw, ch), (0, 0, 0, 0))
        base.alpha_composite(sh, (int(dx), int(dy)))
        img = Image.alpha_composite(base, img)
    return np.array(img)


def blend(frame, spr, cx, cy, alpha=1.0, scale=1.0, angle=0.0, mask=None):
    """Alpha-composite sprite (RGBA uint8) centred at (cx, cy) onto frame (RGB uint8) in place."""
    if alpha <= 0.003 or scale <= 0.01:
        return
    if scale != 1.0 or angle:
        h, w = spr.shape[:2]
        M = cv2.getRotationMatrix2D((w / 2, h / 2), angle, scale)
        nw, nh = int(w * scale * 1.5) + 4, int(h * scale * 1.5) + 4
        M[0, 2] += nw / 2 - w / 2; M[1, 2] += nh / 2 - h / 2
        spr = cv2.warpAffine(spr, M, (nw, nh), flags=cv2.INTER_LINEAR, borderValue=(0, 0, 0, 0))
        if mask is not None:
            mask = cv2.warpAffine(mask, M, (nw, nh), flags=cv2.INTER_LINEAR, borderValue=0)
    h, w = spr.shape[:2]
    x0, y0 = int(round(cx - w / 2)), int(round(cy - h / 2))
    fx0, fy0, fx1, fy1 = max(0, x0), max(0, y0), min(W, x0 + w), min(H, y0 + h)
    if fx1 <= fx0 or fy1 <= fy0:
        return
    s = spr[fy0 - y0:fy1 - y0, fx0 - x0:fx1 - x0]
    a = s[..., 3:4].astype(np.float32) * (alpha / 255.0)
    if mask is not None:
        a *= mask[fy0 - y0:fy1 - y0, fx0 - x0:fx1 - x0, None]
    roi = frame[fy0:fy1, fx0:fx1]
    roi[:] = (roi * (1 - a) + s[..., :3] * a).astype(np.uint8)


# ------------------------------------------------------------ text elements
class Element:
    """A timed overlay. Subclasses draw themselves onto a frame at time t."""
    t0 = 0.0; t1 = 1e9

    def draw(self, frame, t):
        raise NotImplementedError


def block_from_cfg(cfg, texts, upper=None):
    """Build `lines` for render_block from a style cfg and list of strings."""
    upper = cfg.get("upper", False) if upper is None else upper
    line_cfgs = cfg.get("lines")
    lines = []
    for i, t in enumerate(texts):
        lc = line_cfgs[min(i, len(line_cfgs) - 1)] if line_cfgs else cfg
        run_ = {"text": t.upper() if upper else t, "font": lc["font"], "size": lc["size"]}
        if "gradient" in lc:
            run_["gradient"] = lc["gradient"]
        else:
            run_["color"] = lc.get("color", "#FFFFFF")
        lines.append([run_])
    return lines


def render_cfg(cfg, lines, reveal=None, align="center"):
    return render_block(lines, stroke=cfg.get("stroke", 0), stroke_color=cfg.get("stroke_color", "#000000"),
                        shadow=cfg.get("shadow"), shadow_color=cfg.get("shadow_color", "#000000"),
                        line_gap=cfg.get("line_gap", 0.05), align=align, reveal=reveal)


class TextElement(Element):
    def __init__(self, cfg, texts, t0, t1, x=None, y=None, anim=None, out=None, align="center"):
        self.cfg, self.t0, self.t1 = cfg, t0, t1
        self.lines = block_from_cfg(cfg, texts)
        self.align = cfg.get("align", align)
        self.x = W * (x if x is not None else cfg.get("x", 0.5))
        self.y = H * (y if y is not None else cfg.get("y", 0.5))
        self.anim = anim or cfg.get("anim", "cut")
        self.out = out or cfg.get("out")
        self.spr = render_cfg(cfg, self.lines, align=self.align)
        self.nchars = sum(1 if emo else len(c) for l in self.lines for r in l for c, emo in split_runs(r["text"]))
        self._type_cache = {}
        self._noise = None
        if self.anim == "fly":
            self._prep_fly()
        # left-anchored text (x given) is positioned by its left edge
        if self.align == "left":
            self.x += self.spr.shape[1] / 2 - (self.cfg.get("stroke", 0) + 30)

    # -- per-letter "fly in" (style 2 CTA)
    def _prep_fly(self):
        rng = random.Random(7)
        full_w, full_h = self.spr.shape[1], self.spr.shape[0]
        pad = self.cfg.get("stroke", 0) + 30
        self.letters = []
        heights = [int(max(r["size"] for r in l) * (1.25 + self.cfg.get("line_gap", 0.05))) for l in self.lines]
        y = pad
        for line, lh in zip(self.lines, heights):
            r = line[0]; f = font(r["font"], r["size"])
            txt = "".join(c for c, _ in split_runs(r["text"]))
            widths = []
            for ch in txt:
                widths.append(emoji_img(ch, int(r["size"] * 0.92)).width + int(r["size"] * 0.06) if is_emoji(ch) else f.getlength(ch))
            lw = sum(widths); x = pad + (full_w - 2 * pad - lw) / 2
            for ch, wd in zip(txt, widths):
                if ch.strip():
                    spr = render_cfg(self.cfg, [[dict(r, text=ch)]])
                    cx = x + wd / 2 - full_w / 2; cy = y + lh / 2 - full_h / 2
                    self.letters.append((spr, cx, cy, rng.uniform(-420, 420), rng.uniform(-380, 380), rng.uniform(-70, 70)))
                x += wd
            y += lh

    def _brush_mask(self, p):
        h, w = self.spr.shape[:2]
        if self._noise is None:
            rng = np.random.default_rng(3)
            n = cv2.resize(rng.random((8, 6)).astype(np.float32), (w, h), interpolation=cv2.INTER_CUBIC)
            fine = cv2.resize(rng.random((h // 6 + 1, w // 6 + 1)).astype(np.float32), (w, h))
            self._noise = 0.7 * n + 0.3 * fine
        xs = np.linspace(0, 1, w, dtype=np.float32)[None, :]
        v = xs * 0.7 + self._noise * 0.3
        return np.clip((v - p * 1.25 + 0.15) / 0.15, 0, 1).astype(np.float32)

    def draw(self, frame, t):
        if not (self.t0 <= t < self.t1):
            return
        lt = t - self.t0
        alpha, scale, mask, spr = 1.0, 1.0, None, self.spr
        if self.anim == "pop":
            scale = pop_scale(lt / 0.28); alpha = min(1, lt / 0.1)
        elif self.anim == "fade":
            alpha = min(1, lt / 0.25)
        elif self.anim == "type":
            d = self.cfg.get("type_dur", 0.8)
            n = self.nchars if lt >= d else int(self.nchars * lt / d) + 1
            if n not in self._type_cache:
                self._type_cache[n] = render_cfg(self.cfg, self.lines, reveal=n, align=self.align)
            spr = self._type_cache[n]
        elif self.anim == "fly":
            for i, (lspr, cx, cy, ox, oy, ang) in enumerate(self.letters):
                p = ease_out((lt - i * 0.035) / 0.38)
                if p <= 0:
                    continue
                blend(frame, lspr, self.x + cx + ox * (1 - p), self.y + cy + oy * (1 - p),
                      alpha=min(1, p * 1.5), angle=ang * (1 - p))
            return
        if self.out == "brush":
            d = 0.45
            if t > self.t1 - d:
                mask = self._brush_mask((t - (self.t1 - d)) / d)
        elif self.out == "fade" and t > self.t1 - 0.2:
            alpha *= (self.t1 - t) / 0.2
        blend(frame, spr, self.x, self.y, alpha=alpha, scale=scale, mask=mask)


def clean_word(w):
    return w.strip().strip(".,!?;:\"'()[]").replace("…", "")


class Karaoke(Element):
    """Word-by-word captions: pages of 1-2 lines, active word coloured."""

    def __init__(self, cfg, words):
        self.cfg = cfg
        self.y = H * cfg["y"]
        self.pages = self._paginate(words)
        self.t0 = self.pages[0]["t0"] if self.pages else 0
        self.t1 = self.pages[-1]["t1"] if self.pages else 0
        self.cache = {}

    def _paginate(self, words):
        c = self.cfg
        words = [dict(w, w=clean_word(w["w"]), end=w["w"].rstrip().endswith((".", "?", "!")))
                 for w in words if clean_word(w["w"])]
        pages, cur = [], []

        def lines_of(ws):
            lines, line = [], []
            for w in ws:
                cand = " ".join(x["w"] for x in line + [w])
                if line and len(cand) > c["max_chars"]:
                    lines.append(line); line = []
                line.append(w)
            if line:
                lines.append(line)
            return lines

        for w in words:
            if cur:
                brk = (len(cur) >= c["max_words"] or w["s"] - cur[-1]["e"] > 0.45
                       or w.get("brk") or cur[-1].get("end")
                       or len(lines_of(cur + [w])) > c["max_lines"])
                if brk:
                    pages.append(cur); cur = []
            cur.append(w)
        if cur:
            pages.append(cur)
        out = []
        for i, p in enumerate(pages):
            t0 = p[0]["s"]
            nxt = pages[i + 1][0]["s"] if i + 1 < len(pages) else p[-1]["e"] + 0.4
            t1 = nxt if nxt - p[-1]["e"] < 0.7 else p[-1]["e"] + 0.3
            if i + 1 < len(pages) and pages[i + 1][0].get("brk"):
                t1 = min(nxt, max(p[-1]["e"] + 0.05, nxt - 0.0))
            out.append({"t0": t0, "t1": t1, "words": p, "lines": lines_of(p)})
        return out

    def _sprite(self, pi, active):
        key = (pi, active)
        if key not in self.cache:
            c, page = self.cfg, self.pages[pi]
            lines, k = [], 0
            for line in page["lines"]:
                runs = []
                for j, w in enumerate(line):
                    txt = (w["w"].upper() if c.get("upper") else w["w"]) + (" " if j < len(line) - 1 else "")
                    runs.append({"text": txt, "font": c["font"], "size": c["size"],
                                 "color": c["active"] if k == active else c["color"]})
                    k += 1
                lines.append(runs)
            self.cache[key] = render_cfg(c, lines)
        return self.cache[key]

    def draw(self, frame, t):
        for pi, p in enumerate(self.pages):
            if p["t0"] <= t < p["t1"]:
                active = 0
                for j, w in enumerate(p["words"]):
                    if t >= w["s"] - 0.02:
                        active = j
                blend(frame, self._sprite(pi, active), W / 2, self.y)
                return


# -------------------------------------------------------------- video decode
class Shot:
    def __init__(self, src, t_in, n, kenburns=(1.0, 1.0), trans=None, crop_x=0.5):
        self.src, self.t_in, self.n = src, t_in, n
        self.kb, self.trans, self.crop_x = kenburns, trans, crop_x


def grade_filter(g):
    f = [f"eq=contrast={g.get('contrast', 1)}:saturation={g.get('saturation', 1)}:brightness={g.get('brightness', 0)}"]
    if g.get("sharpen"):
        f.append(f"unsharp=5:5:{g['sharpen']}:5:5:0")
    return ",".join(f)


def decode_shot(shot, grade):
    """Yield exactly shot.n RGB frames (1080x1920) starting at shot.t_in."""
    vf = (f"fps={FPS},scale={W}:{H}:force_original_aspect_ratio=increase:flags=lanczos,"
          f"crop={W}:{H}:(iw-{W})*{shot.crop_x}:(ih-{H})/2,{grade},format=rgb24")
    dur = shot.n / FPS + 0.5
    p = subprocess.Popen(["ffmpeg", "-v", "fatal", "-ss", f"{shot.t_in:.3f}", "-i", str(shot.src),
                          "-t", f"{dur:.3f}", "-an", "-vf", vf, "-f", "rawvideo", "-"],
                         stdout=subprocess.PIPE)
    fs, last = W * H * 3, None
    z0, z1 = shot.kb
    for i in range(shot.n):
        buf = p.stdout.read(fs)
        if len(buf) == fs:
            last = np.frombuffer(buf, np.uint8).reshape(H, W, 3)
        elif last is None:
            last = np.zeros((H, W, 3), np.uint8)
        fr = last
        z = z0 + (z1 - z0) * (i / max(1, shot.n - 1))
        if abs(z - 1.0) > 1e-3:
            fr = zoom(fr, z)
        yield fr
    p.stdout.close(); p.kill(); p.wait()


def zoom(fr, z, cx=0.5, cy=0.45):
    if z >= 1:
        cw, ch = W / z, H / z
        x0 = min(max(0, W * cx - cw / 2), W - cw); y0 = min(max(0, H * cy - ch / 2), H - ch)
        M = np.float32([[z, 0, -x0 * z], [0, z, -y0 * z]])
        return cv2.warpAffine(fr, M, (W, H), flags=cv2.INTER_LINEAR)
    sm = cv2.resize(fr, (int(W * z), int(H * z)))  # zoom out: mirror-fill borders
    py, px = (H - sm.shape[0]) // 2, (W - sm.shape[1]) // 2
    return cv2.copyMakeBorder(sm, py, H - sm.shape[0] - py, px, W - sm.shape[1] - px, cv2.BORDER_REFLECT)


# --------------------------------------------------------------- transitions
TK = {"whip": 5, "zoom_mirror": 6, "circle": 9, "flash": 7}


def light_leak():
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    d = np.sqrt(((xx - W * 0.35) / W) ** 2 + ((yy - H * 0.25) / H) ** 2)
    g = np.clip(1.2 - d * 1.6, 0, 1)[..., None]
    warm = np.array([255, 236, 214], np.float32)
    return (warm * (0.55 + 0.45 * g)).astype(np.float32), g


_LEAK = None


def apply_transition(kind, fr, side, k, i, prev_last=None):
    """side='out' for the last k frames of a shot, 'in' for the first k of the next.
    p goes 0..1 towards the cut point on both sides."""
    global _LEAK
    p = (i + 1) / k if side == "out" else 1 - i / k
    if kind == "whip":
        L = int(2 + 160 * p ** 1.5)
        sh = int((-1 if side == "out" else 1) * 260 * p ** 2)
        fr = np.roll(cv2.blur(fr, (1, L)), sh, axis=0)
        return fr
    if kind == "zoom_mirror":
        z = 1 - 0.45 * p
        out = zoom(fr, z)
        acc = out.astype(np.float32)
        for s in (1.04, 1.08):
            acc += zoom(out, s)
        return cv2.GaussianBlur((acc / 3).astype(np.uint8), (0, 0), 1 + 10 * p)
    if kind == "flash":
        if _LEAK is None:
            _LEAK = light_leak()
        leak, g = _LEAK
        a = np.clip(p * (0.6 + 0.6 * g), 0, 1)
        return (fr * (1 - a) + leak * a).astype(np.uint8)
    if kind == "circle" and side == "in" and prev_last is not None:
        r = (1 - p) * math.hypot(W, H) / 2
        m = np.zeros((H, W), np.uint8)
        cv2.circle(m, (W // 2, H // 2), int(r), 255, -1, cv2.LINE_AA)
        a = cv2.GaussianBlur(m, (0, 0), 6).astype(np.float32)[..., None] / 255
        return (fr * a + prev_last * (1 - a)).astype(np.uint8)
    return fr


# ---------------------------------------------------------------- renderer
def render_video(shots, elements, grade, out_path):
    gf = grade_filter(grade)
    enc = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
                            "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "medium",
                            "-crf", "18", "-pix_fmt", "yuv420p", "-colorspace", "bt709", "-color_primaries", "bt709",
                            "-color_trc", "bt709", "-movflags", "+faststart", str(out_path)], stdin=subprocess.PIPE)
    fidx, prev_last = 0, None
    total = sum(s.n for s in shots)
    for si, shot in enumerate(shots):
        nxt = shots[si + 1].trans if si + 1 < len(shots) else None
        kin = TK.get(shot.trans, 0); kout = TK.get(nxt, 0) if nxt != "circle" else 0
        last = None
        for i, fr in enumerate(decode_shot(shot, gf)):
            fr = np.ascontiguousarray(fr)
            if kin and i < kin:
                fr = apply_transition(shot.trans, fr, "in", kin, i, prev_last)
            if kout and i >= shot.n - kout:
                fr = apply_transition(nxt, fr, "out", kout, i - (shot.n - kout))
            last = fr
            t = fidx / FPS
            fr = fr.copy()
            for el in elements:
                el.draw(fr, t)
            enc.stdin.write(fr.tobytes())
            fidx += 1
            if fidx % 150 == 0:
                print(f"  frame {fidx}/{total}", flush=True)
        prev_last = last
    enc.stdin.close(); enc.wait()
    return fidx / FPS


def mux(video, audio, out):
    run(["ffmpeg", "-y", "-v", "error", "-i", str(video), "-i", str(audio), "-map", "0:v", "-map", "1:a",
         "-c:v", "copy", "-af", "apad", "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", str(out)])


# ------------------------------------------------------------ style builders
def build_talking(preset, job, tmp):
    src = Path(job["inputs"][0])
    dur = probe_duration(src)
    words, cache = transcribe(src, job.get("whisper_model", "small"), job.get("language", "ms"))
    if job.get("words"):
        words = json.load(open(job["words"]))
    fixes = job.get("fix", {})
    for w in words:
        w["w"] = fixes.get(clean_word(w["w"]).lower(), w["w"])
    src_audio = read_audio(src)
    if job.get("segments"):
        segs, kept = plan_explicit(words, job["segments"], src_audio, dur)
    else:
        segs, kept = plan_talking_cuts(words, dur, preset["cuts"], job.get("remove", []))
    out_words = merge_fragments(map_words(kept, segs))
    crop_x = job.get("crop_x", 0.5)

    # video shots: one per segment, alternate punch-in on jump cuts
    punch = preset.get("punch", [1.0])
    shots = []
    for k, (a, n) in enumerate(segs):
        z = punch[k % len(punch)]
        shots.append(Shot(src, a, n, (z, z), None, crop_x))

    # style 4: one zoom-mirror transition at the cut nearest the middle
    tr = preset.get("transition")
    if tr and len(shots) > 1:
        total = sum(s.n for s in shots); acc, best = 0, None
        for k, s in enumerate(shots[:-1]):
            acc += s.n
            if best is None or abs(acc - total / 2) < abs(best[1] - total / 2):
                best = (k + 1, acc)
        shots[best[0]].trans = tr["type"]

    # style 3: B-roll cutaways (video replaced, voice continues)
    broll = job.get("broll", [])
    if broll and preset.get("broll"):
        shots = insert_cutaways(shots, broll, preset["broll"], job.get("broll_at"))

    elements = []
    if preset.get("headline") and job.get("headline"):
        elements.append(TextElement(preset["headline"], [job["headline"]], 0, 1e9, anim="cut"))
    if preset.get("hook"):
        hook = job.get("hook")
        if hook:
            elements.append(TextElement(preset["hook"], hook if isinstance(hook, list) else [hook], 0, 1e9, anim="cut"))
    if preset.get("captions") and job.get("captions", True):
        elements.append(Karaoke(preset["captions"], out_words))

    # audio: same frame-quantised segments
    voice = cut_audio(src_audio, segs)
    vw = tmp / "voice.wav"; write_wav(vw, voice)
    out_dur = sum(n for _, n in segs) / FPS
    aw = tmp / "audio.wav"
    master_audio(vw, aw, out_dur, preset["audio"], job.get("music"))
    return shots, elements, aw, out_words


def insert_cutaways(shots, broll, bcfg, at=None):
    """Replace output-time windows with B-roll shots."""
    total = sum(s.n for s in shots) / FPS
    if at is None:  # auto: a run of cutaways starting at start_frac, covering `coverage`
        span = total * bcfg["coverage"]; t = total * bcfg["start_frac"]; at = []
        k = 0
        while span > 0.5:
            d = min(bcfg["shot"], span)
            at.append({"t": t, "dur": d, "src": broll[k % len(broll)]["src"] if isinstance(broll[k % len(broll)], dict) else broll[k % len(broll)],
                       "in": broll[k % len(broll)].get("in", 0.5) if isinstance(broll[k % len(broll)], dict) else 0.5})
            t += d; span -= d; k += 1
    # flatten shots to frame map then splice
    out, cursor = [], 0
    windows = sorted([(int(round(c["t"] * FPS)), int(round(c["dur"] * FPS)), c) for c in at], key=lambda x: x[0])
    queue = list(shots)
    def take(n):
        nonlocal queue
        got = []
        while n > 0 and queue:
            s = queue[0]
            if s.n <= n:
                got.append(s); n -= s.n; queue.pop(0)
            else:
                got.append(Shot(s.src, s.t_in, n, s.kb, s.trans, s.crop_x))
                queue[0] = Shot(s.src, s.t_in + n / FPS, s.n - n, s.kb, None, s.crop_x)
                n = 0
        return got
    for f0, n, c in windows:
        if f0 > cursor:
            out += take(f0 - cursor); cursor = f0
        take(n)  # discard A-roll frames under the cutaway
        out.append(Shot(Path(c["src"]), c.get("in", 0.5), n, tuple(bcfg.get("kenburns", (1, 1))), None, 0.5))
        cursor += n
    out += queue
    return out


def build_broll(preset, job, tmp):
    clips = [Path(p) for p in job["inputs"]]
    durs = {c: probe_duration(c) for c in clips}
    beats = []
    for b in preset["beats"]:
        if b["kind"] == "labels":
            for lab in job.get("labels", []):
                beats.append(dict(b, kind="label", dur=b["dur_each"], text=lab))
        elif b["kind"] == "feature" and not job.get("feature"):
            continue
        elif b["kind"] == "title" and not job.get("title"):
            continue
        else:
            beats.append(dict(b))
    # assign footage: explicit job["shots"][i] = {"src": idx|path, "in": sec}; otherwise
    # one clip -> play through it continuously, several clips -> one clip per beat
    shots, clip_t, t = [], 0.3, 0.0
    explicit = job.get("shots", [])
    for i, b in enumerate(beats):
        n = int(round(b["dur"] * FPS))
        if i < len(explicit):
            e = explicit[i]
            src = clips[e["src"]] if isinstance(e.get("src"), int) else Path(e.get("src", clips[0]))
            tin = e.get("in", 0.3)
        elif len(clips) == 1:
            src = clips[0]
            if clip_t + b["dur"] > durs[src]:
                clip_t = 0.0
            tin = clip_t; clip_t += b["dur"]
        else:
            src = clips[i % len(clips)]
            tin = 0.3 if durs[src] >= b["dur"] + 0.3 else 0.0
        shots.append(Shot(src, tin, n, tuple(b.get("kenburns", (1, 1))), b.get("transition") if i else None,
                          job.get("crop_x", 0.5)))
        b["t0"] = t; b["t1"] = t + n / FPS; t += n / FPS

    els = []
    for b in beats:
        k = b["kind"]
        if k == "title":
            els.append(TextElement(preset["title"], [job["title"]], b["t0"], b["t1"]))
            if job.get("subtitle") and preset.get("subtitle"):
                sc = preset["subtitle"]
                els.append(TextElement(sc, [job["subtitle"]], b["t0"] + sc.get("delay", 1.0), b["t1"]))
        elif k == "checklist":
            items = job.get("checklist", [])
            cc = preset["checklist"]
            if "slots" in cc:  # style 2: items pop one by one at staggered spots
                for j, it in enumerate(items[:len(cc["slots"])]):
                    x, y = cc["slots"][j]
                    els.append(TextElement(cc, [it + cc.get("suffix", "")], b["t0"] + cc["first_delay"] + j * cc["step"],
                                           b["t1"], x=x, y=y))
            else:  # style 5: whole block, brushed out at the end
                els.append(TextElement(cc, [cc.get("prefix", "") + it for it in items], b["t0"], b["t1"]))
        elif k == "label":
            txt = b["text"]
            els.append(TextElement(preset["labels"], txt if isinstance(txt, list) else txt.split("\n"), b["t0"], b["t1"]))
        elif k == "feature":
            fc = preset["feature"]; ft = job["feature"]
            ft = ft if isinstance(ft, list) else ft.split("\n")
            ft = [fc.get("prefix", "") + ft[0]] + ["  " + x for x in ft[1:]]
            els.append(TextElement(fc, ft, b["t0"], b["t1"], align="left"))
        elif k == "cta" and job.get("cta"):
            cc = preset["cta"]; ct = job["cta"]
            els.append(TextElement(cc, ct if isinstance(ct, list) else ct.split("\n"), b["t0"] + cc.get("delay", 0), b["t1"]))

    out_dur = t
    aw = tmp / "audio.wav"
    fallback = None
    if not job.get("music"):
        parts = [cut_audio(read_audio(s.src), [(s.t_in, s.n)]) for s in shots]
        fallback = tmp / "orig.wav"; write_wav(fallback, np.concatenate(parts))
    music_only(aw, out_dur, preset["audio"], job.get("music"), fallback)
    return shots, els, aw, None


# ---------------------------------------------------------------------- main
def cmd_render(args):
    job = json.load(open(args.job)) if args.job else {}
    if args.style:
        job["style"] = args.style
    if args.input:
        job["inputs"] = args.input
    if args.music:
        job["music"] = args.music
    preset = deep_merge(load_preset(job["style"]), job.get("override", {}))
    stem = Path(job["inputs"][0]).stem
    OUT.mkdir(exist_ok=True); tmp = WORK / f"{stem}_s{preset['id']}"; tmp.mkdir(parents=True, exist_ok=True)
    out = Path(job.get("output") or args.output or OUT / f"{stem} - Style {preset['id']}.mp4")
    print(f"Style {preset['id']} ({preset['name']}) -> {out}")
    build = build_talking if preset["type"] == "talking" else build_broll
    shots, elements, audio, words = build(preset, job, tmp)
    print(f"  {len(shots)} shots, {sum(s.n for s in shots) / FPS:.2f}s")
    vid = tmp / "video.mp4"
    render_video(shots, elements, preset["grade"], vid)
    mux(vid, audio, out)
    if words is not None:
        json.dump(words, open(tmp / "captions.json", "w"), ensure_ascii=False, indent=0)
    print("done:", out)


def cmd_analyze(args):
    for p in args.input:
        words, cache = transcribe(p, args.model, args.language)
        print(f"== {p}  ({len(words)} words, cached at {cache})")
        print_transcript(words)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    a = sub.add_parser("analyze", help="transcribe raw clips (word timestamps)")
    a.add_argument("--input", nargs="+", required=True)
    a.add_argument("--model", default="small"); a.add_argument("--language", default="ms")
    r = sub.add_parser("render", help="render a style")
    r.add_argument("--job"); r.add_argument("--style", type=int)
    r.add_argument("--input", nargs="+"); r.add_argument("--music"); r.add_argument("--output")
    args = ap.parse_args()
    {"analyze": cmd_analyze, "render": cmd_render}[args.cmd](args)


if __name__ == "__main__":
    main()
