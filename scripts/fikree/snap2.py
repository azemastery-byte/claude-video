"""snap.py t lo hi [t lo hi ...]: print quietest 30ms point in [lo,hi] and dB profile"""
import sys, wave, numpy as np
import os; w=wave.open(os.environ.get('AUD','/home/user/media/work/audio16k.wav')); sr=w.getframerate()
a=list(map(float,sys.argv[1:]))
for i in range(0,len(a),2):
    lo,hi=a[i],a[i+1]
    w.setpos(int(lo*sr)); s=np.frombuffer(w.readframes(int((hi-lo)*sr)),dtype=np.int16).astype(np.float32)/32768
    n=len(s)//160; db=20*np.log10(np.sqrt((s[:n*160].reshape(n,160)**2).mean(1)+1e-12))
    sm=np.convolve(db,np.ones(3)/3,'same'); k=int(np.argmin(sm[1:-1]))+1
    print(f"[{lo:.2f},{hi:.2f}] min {sm[k]:.0f}dB @ {lo+k*0.01:.2f} | "+" ".join(f"{db[j]:.0f}" for j in range(0,n,3)))
