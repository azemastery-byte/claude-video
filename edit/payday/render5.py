"""Render a highlight clip from a few long chronological blocks.
Each block: static crop or a slow continuous push-in (no jump zooms). Captions timed from large-v3 words."""
import json, sys, subprocess, os, wave, numpy as np
from faster_whisper import WhisperModel
cid, outname = sys.argv[1], sys.argv[2]; D = os.environ.get('CLIPS', '/home/user/media/clips')
spec = json.load(open(f'{D}/c{cid}_spec.json'))
SRC = os.environ.get('SRC', '/home/user/media/src/fikree.mp4'); FONTS = '/home/user/media/fonts'
blocks = spec['blocks']
# ---- word timings with large-v3 (cached)
wf = f'{D}/c{cid}_words.json'
if os.path.exists(wf): WB = json.load(open(wf))
else:
    w = wave.open(os.environ.get('AUD', '/home/user/media/work/audio16k.wav')); sr = w.getframerate()
    aud = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float32)/32768
    m = WhisperModel('large-v3', device='cpu', compute_type='int8', cpu_threads=4)
    prompt = os.environ.get("PROMPT", "Zafesha Simply, Chef Fikri, KS, foundation, postbiotik, jeragat, panau, Mat Salleh.")
    WB = []
    for b in blocks:
        segs, _ = m.transcribe(aud[int(b['in']*sr):int(b['out']*sr)], language='ms', beam_size=5, word_timestamps=True, initial_prompt=prompt)
        WB.append([(x.start, x.end, x.word.strip()) for s in segs for x in s.words])
    json.dump(WB, open(wf, 'w'), ensure_ascii=False)
# ---- ASS captions
YEL = r'{\c&H00E1FF&}'; WHT = r'{\c&HFFFFFF&}'
def fmt(t): return f"{int(t//3600)}:{int(t%3600//60):02d}:{t%60:05.2f}"
def styl(txt):
    out, on = '', False
    for ch in txt:
        if ch == '*': out += (WHT if on else YEL); on = not on
        else: out += ch
    return out
XF = spec.get('xfade', 0.0)
XFS = [0.0] + [b.get('xf', XF) for b in blocks[1:]] + [0.0]   # XFS[i] = transition INTO block i
ev = []; off = 0
for bi, (b, ws) in enumerate(zip(blocks, WB)):
    caps = b['captions']; n = sum(c[1] for c in caps)
    assert n == len(ws), (b['in'], n, len(ws), [x[2] for x in ws])
    i = 0; ch = []
    for txt, k in caps:
        ch.append([txt, ws[i][0] + off, ws[i+k-1][1] + off]); i += k
    ch[0][1] = off
    dur = b['out'] - b['in']
    for j, (txt, s, e) in enumerate(ch):
        end = ch[j+1][1] if j+1 < len(ch) else off + dur - XFS[bi+1]
        ev.append((s, end, txt))
    off += dur - XFS[bi+1]
if spec.get('outro_hold') and ev:
    ev[-1] = (ev[-1][0], ev[-1][1] + spec['outro_hold'], ev[-1][2])
hl = spec.get('headline')
ass = """[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
WrapStyle: 0
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Cap,Poppins,82,&H00FFFFFF,&H00FFFFFF,&H00000000,&H78000000,1,0,0,0,100,100,0,0,1,3.6,1.4,2,40,40,CAPMV,1
Style: Head,Poppins,84,&H00FFFFFF,&H00FFFFFF,&H00000000,&H78000000,1,0,0,0,100,100,0,0,1,4.2,1.6,8,60,60,150,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
""".replace('CAPMV', str(spec.get('cap_mv', 500)))
if hl:
    ass += f"Dialogue: 1,{fmt(hl['start'])},{fmt(hl['end'])},Head,,0,0,0,,{{\\fad(150,300)}}{styl(hl['text'])}\n"
for s, e, txt in ev:
    ass += f"Dialogue: 0,{fmt(s)},{fmt(e)},Cap,,0,0,0,,{styl(txt)}\n"
open(f'{D}/c{cid}.ass', 'w').write(ass)
# ---- graph
args = ['ffmpeg', '-v', 'error', '-y']; fc = []
for i, b in enumerate(blocks):
    d = b['out'] - b['in']; fr = b['frame']; w, h, x, y = fr['crop']
    args += ['-ss', f"{b['in']:.3f}", '-t', f'{d:.3f}', '-i', SRC]
    if fr['mode'] == 'static':
        v = f"crop={w}:{h}:{x}:{y},scale=1080:1920:flags=lanczos"
    else:  # smooth push-in: supersample 2x then zoompan, linear zoom over the block
        N = int(round(d*30)); z1 = fr['zoom_to']
        v = (f"crop={w}:{h}:{x}:{y},scale=2160:3840:flags=lanczos,"
             f"zoompan=z='1+{z1-1}*on/{N}':x='(iw-iw/zoom)*{fr['ax']}':y='(ih-ih/zoom)*{fr['ay']}':d=1:s=1080x1920:fps=30")
    fc.append(f"[{i}:v]fps=30,{v},unsharp=5:5:0.5,setsar=1,trim=duration={d:.3f},setpts=PTS-STARTPTS[v{i}]")
    fc.append(f"[{i}:a]aresample=48000,aformat=channel_layouts=stereo,atrim=duration={d:.3f},asetpts=PTS-STARTPTS,"
              f"afade=t=in:d=0.03,afade=t=out:st={d-0.04:.3f}:d=0.04[a{i}]")
n = len(blocks)
durs = [b['out'] - b['in'] for b in blocks]; vp, ap, acc = 'v0', 'a0', durs[0]
for i in range(1, n):
    vo, ao = ('vc', 'ac') if i == n-1 else (f'vx{i}', f'ax{i}'); x = XFS[i]
    if x > 0:
        fc.append(f"[{vp}][v{i}]xfade=transition=fade:duration={x}:offset={acc-x:.3f}[{vo}]")
        fc.append(f"[{ap}][a{i}]acrossfade=d={x}:c1=tri:c2=tri[{ao}]")
    else:
        fc.append(f"[{vp}][{ap}][v{i}][a{i}]concat=n=2:v=1:a=1[{vo}t][{ao}]"); fc.append(f"[{vo}t]settb=1/30[{vo}]")
    vp, ap, acc = vo, ao, acc + durs[i] - x
if n == 1: fc.append("[v0]null[vc]"); fc.append("[a0]anull[ac]")
OV = spec.get('overlay')
if OV:
    args += ['-loop', '1', '-i', OV]
    fc.append(f"[{n}:v]format=rgba[ovl]"); fc.append("[vc][ovl]overlay=0:0:shortest=1:format=auto[vco]")
    fc.append("[vco]setsar=1[vc2]")
else:
    fc.append("[vc]null[vc2]")
HOLD = spec.get('outro_hold', 0.0)
if HOLD > 0:
    T = acc + HOLD
    fc.append(f"[vc2]tpad=stop_mode=clone:stop_duration={HOLD},fade=t=out:st={T-HOLD*0.8:.3f}:d={HOLD*0.8:.3f}[vh]")
    fc.append(f"[ac]apad=pad_dur={HOLD}[ah]")
    vsrc, asrc = 'vh', 'ah'
else:
    vsrc, asrc = 'vc2', 'ac'
fc.append(f"[{vsrc}]ass={D}/c{cid}.ass:fontsdir={FONTS},format=yuv420p[vo]")
fc.append(f"[{asrc}]highpass=f=75,afftdn=nf=-28:nr=8,acompressor=threshold=-20dB:ratio=2.5:attack=8:release=120:makeup=2[ao]")
tmp = f'{D}/c{cid}_tmp.mov'
subprocess.run(args + ['-filter_complex', ';'.join(fc), '-map', '[vo]', '-map', '[ao]', '-c:v', 'libx264', '-preset', 'slow', '-crf', '17',
               '-profile:v', 'high', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-colorspace', 'bt709', '-c:a', 'pcm_s16le', tmp], check=True)
r = subprocess.run(['ffmpeg', '-hide_banner', '-i', tmp, '-af', 'loudnorm=I=-14:TP=-1.5:LRA=9:print_format=json', '-f', 'null', '-'], capture_output=True, text=True).stderr
m = json.loads(r[r.rindex('{'):r.rindex('}')+1])
ln = (f"loudnorm=I=-14:TP=-1.5:LRA=9:measured_I={m['input_i']}:measured_TP={m['input_tp']}:measured_LRA={m['input_lra']}"
      f":measured_thresh={m['input_thresh']}:offset={m['target_offset']}:linear=true")
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', tmp, '-af', ln + ',aresample=48000', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '256k',
                '-movflags', '+faststart', f'{D}/{outname}'], check=True)
os.remove(tmp)
print('OK', outname, f'{acc:.2f}s', len(ev), 'captions')
