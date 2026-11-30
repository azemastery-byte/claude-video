"""Refine cut list: snap each cut to the quietest 10ms frame between the kept word and its neighbour."""
import json, sys, wave, numpy as np
cuts = json.load(open(sys.argv[1]))
W = []
for l in open('/home/user/media/work/transcript.jsonl'):
    W += [dict(s=x[0], e=x[1], w=x[2].strip()) for x in json.loads(l)['words']]
W.sort(key=lambda x: x['s'])
w = wave.open('/home/user/media/work/audio16k.wav'); sr = w.getframerate()
aud = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float32)/32768
rms = np.sqrt((aud[:len(aud)//160*160].reshape(-1, 160)**2).mean(1))
def q(lo, hi):
    a, b = int(lo*100), int(hi*100)
    if b <= a: return (lo+hi)/2
    return (a+int(np.argmin(rms[a:b])))/100
out = []
for a, b in cuts:
    inside = [x for x in W if x['s'] >= a-0.02 and x['e'] <= b+0.02 and (x['e']-x['s']) > 0] or [x for x in W if x['s'] < b and x['e'] > a]
    # drop leaked edge words: a word counts as kept only if most of it lies inside [a,b]
    kept = [x for x in W if min(x['e'], b) - max(x['s'], a) > 0.6*(x['e']-x['s'])]
    f, l = kept[0], kept[-1]
    prev_e = max([x['e'] for x in W if x['e'] <= f['s']+0.01 and x is not f] or [f['s']-0.3])
    next_s = min([x['s'] for x in W if x['s'] >= l['e']-0.01 and x is not l] or [l['e']+0.3])
    na = q(max(prev_e, f['s']-0.25), f['s']+0.03)
    nb = q(l['e']-0.03, min(next_s, l['e']+0.30))
    out.append([round(na, 2), round(nb, 2)])
    print(f"{a:.2f}-{b:.2f} -> {na:.2f}-{nb:.2f} | {' '.join(x['w'] for x in kept)}")
json.dump(out, open(sys.argv[2], 'w'))
