import subprocess, numpy as np, sys
def scan(a, b, step=0.5):
    out = subprocess.run(['ffmpeg','-v','error','-ss',str(a),'-t',str(b-a),'-i','/home/user/media/src/fikree.mp4','-vf',f'fps={1/step},crop=520:120:100:200',
                          '-f','rawvideo','-pix_fmt','rgb24','-'], capture_output=True).stdout
    fr = np.frombuffer(out, np.uint8).reshape(-1, 120, 520, 3).astype(int)
    pink = ((fr[..., 0] > 200) & (fr[..., 2] > 170) & (fr[..., 1] < 215)).mean(2)  # per row fraction
    bottoms = [200 + (np.where(p > 0.2)[0].max() if (p > 0.2).any() else -1) for p in pink]
    return bottoms
for a, b in [tuple(map(float, x.split('-'))) for x in sys.argv[1:]]:
    bt = scan(a, b); print(f"{a}-{b}: max bottom row {max(bt)}  distribution {sorted(set(bt))}")
