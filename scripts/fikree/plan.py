"""Build a word-level cut plan for one clip: tighten pauses, snap cuts to quiet points."""
import json, sys, wave, numpy as np
edl = json.load(open('/home/user/claude-video/edit/fikree/storyboard_edl.json'))
clip = next(c for c in edl if c['id'] == sys.argv[1])
words = []
for l in open('/home/user/media/work/transcript.jsonl'):
    d = json.loads(l)
    for w in d['words']:
        words.append(dict(s=w[0], e=w[1], w=w[2].strip()))
words.sort(key=lambda x: x['s'])
w = wave.open('/home/user/media/work/audio16k.wav'); sr = w.getframerate()
aud = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float32) / 32768
hop = 160  # 10 ms
rms = np.sqrt(np.convolve(aud[:len(aud)//hop*hop].reshape(-1, hop).__pow__(2).mean(1), np.ones(3)/3, 'same'))
def quiet(t, lo, hi):
    a, b = int(max(lo, t-0.10)*100), int(min(hi, t+0.10)*100)
    if b <= a: return t
    i = a + int(np.argmin(rms[a:b])); return i/100
GAP, PAD_IN, PAD_OUT = 0.30, 0.06, 0.10
pieces = []
for si, seg in enumerate(clip['segments']):
    ws = [x for x in words if x['s'] >= seg['src_in']-0.05 and x['e'] <= seg['src_out']+0.05]
    groups = [[ws[0]]]
    for x in ws[1:]:
        if x['s'] - groups[-1][-1]['e'] > GAP: groups.append([x])
        else: groups[-1].append(x)
    for g in groups:
        prev_e = max([x['e'] for x in words if x['e'] <= g[0]['s']] or [0])
        next_s = min([x['s'] for x in words if x['s'] >= g[-1]['e']] or [1e9])
        a = quiet(g[0]['s']-PAD_IN, prev_e, g[0]['s'])
        b = quiet(g[-1]['e']+PAD_OUT, g[-1]['e'], next_s)
        pieces.append(dict(seg=si, a=round(a, 2), b=round(b, 2), words=[(x['s'], x['e'], x['w']) for x in g]))
t = 0
for p in pieces:
    p['out'] = round(t, 2); t += p['b'] - p['a']
json.dump(pieces, open(f'/home/user/media/clips/c{sys.argv[1]}_plan.json', 'w'), ensure_ascii=False)
print(f"clip {sys.argv[1]}: {len(pieces)} pieces, {t:.1f}s (was {clip['duration']}s)")
for p in pieces:
    print(f"seg{p['seg']} {p['a']:.2f}-{p['b']:.2f} out@{p['out']:5.2f} | " + ' '.join(x[2] for x in p['words']))
