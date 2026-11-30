import json, sys, wave, numpy as np
from faster_whisper import WhisperModel
cuts = json.load(open(sys.argv[1]))
w = wave.open('/home/user/media/work/audio16k.wav'); sr = w.getframerate()
aud = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float32)/32768
m = WhisperModel('large-v3', device='cpu', compute_type='int8', cpu_threads=4)
prompt = "Zafesha Simply, Chef Fikri, KS, foundation, postbiotik, jeragat, panau, Mat Salleh, Segamat, Payday Sale."
out = []
for a, b in cuts:
    seg = aud[int((a-0.3)*sr):int((b+0.3)*sr)]
    segs, _ = m.transcribe(seg, language='ms', beam_size=5, word_timestamps=True, initial_prompt=prompt, vad_filter=False)
    ws = [(round(x.start+a-0.3, 2), round(x.end+a-0.3, 2), x.word.strip()) for s in segs for x in s.words]
    out.append(ws); print(f"{a:.2f}-{b:.2f}: " + ' '.join(x[2] for x in ws), flush=True)
json.dump(out, open(sys.argv[2], 'w'), ensure_ascii=False)
