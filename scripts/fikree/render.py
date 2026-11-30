"""Render one highlight clip: multi-cut, banner crop, punch-in zooms, Poppins captions, cleaned audio."""
import json, sys, subprocess, os
cid = sys.argv[1]; D = '/home/user/media/clips'
cuts = json.load(open(f'{D}/c{cid}_final_cuts.json')); spec = json.load(open(f'{D}/c{cid}_spec.json'))
SRC = '/home/user/media/src/fikree.mp4'; FONTS = '/home/user/media/fonts'
CROP = {'W': (572, 1018, 40, 262), 'Z': (498, 886, 50, 262), 'Z2': (440, 782, 70, 266)}
# ---- words (first-pass whisper) for caption timing
W = []
for l in open('/home/user/media/work/transcript.jsonl'):
    W += [x for x in json.loads(l)['words']]
W.sort()
def kept(a, b): return [x for x in W if min(x[1], b) - max(x[0], a) > 0.6*(x[1]-x[0])]
# ---- captions (ASS)
YEL = r'{\c&H00E1FF&}'; WHT = r'{\c&HFFFFFF&}'
def fmt(t):
    h = int(t//3600); m = int(t % 3600//60); s = t % 60; return f"{h}:{m:02d}:{s:05.2f}"
def styl(txt):
    out, on = '', False
    for ch in txt:
        if ch == '*': out += (WHT if on else YEL); on = not on
        else: out += ch
    return out
events = []; off = 0
for (a, b), caps in zip(cuts, spec['captions']):
    ws = kept(a, b); n = sum(c[1] for c in caps)
    assert n == len(ws), (a, b, n, len(ws), [x[2] for x in ws])
    i = 0; starts = []
    for txt, k in caps:
        starts.append((txt, max(a, ws[i][0]) - a + off, ws[i+k-1][1] - a + off)); i += k
    starts[0] = (starts[0][0], off, starts[0][2])
    for j, (txt, s, e) in enumerate(starts):
        nxt = starts[j+1][1] if j+1 < len(starts) else off + (b - a)
        events.append((s, min(nxt, max(e + 0.35, s + 0.5)) if j+1 < len(starts) else nxt, txt))
    off += b - a
ass = f"""[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
WrapStyle: 0
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Cap,Poppins,92,&H00FFFFFF,&H00FFFFFF,&H00000000,&H78000000,1,0,0,0,100,100,0,0,1,4,1.5,2,50,50,500,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
for s, e, txt in events:
    ass += f"Dialogue: 0,{fmt(s)},{fmt(e)},Cap,,0,0,0,,{{\\fad(40,0)}}{styl(txt)}\n"
open(f'{D}/c{cid}.ass', 'w').write(ass)
# ---- video + audio graph
args = ['ffmpeg', '-v', 'error', '-y']
fc = []
for i, (a, b) in enumerate(cuts):
    args += ['-ss', f'{a:.3f}', '-t', f'{b-a:.3f}', '-i', SRC]
    w, h, x, y = CROP[spec['zoom'][i]]; d = b - a
    fc.append(f"[{i}:v]crop={w}:{h}:{x}:{y},scale=1080:1920:flags=lanczos,unsharp=5:5:0.5,setsar=1,fps=30,trim=duration={d:.3f},setpts=PTS-STARTPTS[v{i}]")
    fc.append(f"[{i}:a]aresample=48000,aformat=channel_layouts=stereo,atrim=duration={d:.3f},asetpts=PTS-STARTPTS,afade=t=in:d=0.02,afade=t=out:st={d-0.03:.3f}:d=0.03[a{i}]")
n = len(cuts)
fc.append(''.join(f'[v{i}][a{i}]' for i in range(n)) + f'concat=n={n}:v=1:a=1[vc][ac]')
fc.append(f"[vc]ass={D}/c{cid}.ass:fontsdir={FONTS},format=yuv420p[vo]")
fc.append("[ac]highpass=f=75,afftdn=nf=-28:nr=8,acompressor=threshold=-20dB:ratio=2.5:attack=8:release=120:makeup=2[ao]")
tmp = f'{D}/c{cid}_tmp.mp4'
subprocess.run(args + ['-filter_complex', ';'.join(fc), '-map', '[vo]', '-map', '[ao]', '-c:v', 'libx264', '-preset', 'slow', '-crf', '17',
               '-profile:v', 'high', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-colorspace', 'bt709',
               '-c:a', 'pcm_s16le', tmp], check=True)
# ---- two-pass loudnorm to -14 LUFS
r = subprocess.run(['ffmpeg', '-hide_banner', '-i', tmp, '-af', 'loudnorm=I=-14:TP=-1.5:LRA=9:print_format=json', '-f', 'null', '-'], capture_output=True, text=True).stderr
m = json.loads(r[r.rindex('{'):r.rindex('}')+1])
ln = f"loudnorm=I=-14:TP=-1.5:LRA=9:measured_I={m['input_i']}:measured_TP={m['input_tp']}:measured_LRA={m['input_lra']}:measured_thresh={m['input_thresh']}:offset={m['target_offset']}:linear=true"
out = f'{D}/{sys.argv[2]}'
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', tmp, '-af', ln + ',aresample=48000', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '256k', '-movflags', '+faststart', out], check=True)
os.remove(tmp)
print('OK', out, f'{off:.2f}s', len(events), 'captions')
