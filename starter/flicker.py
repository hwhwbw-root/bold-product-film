import subprocess, sys
import numpy as np
W, H = 1920, 1080
def frames(p, n=810):
    q = subprocess.Popen(["ffmpeg", "-v", "error", "-i", p, "-frames:v", str(n), "-vf", f"scale={W}:{H},format=gray", "-f", "rawvideo", "-"], stdout=subprocess.PIPE)
    while len(b := q.stdout.read(W * H)) == W * H: yield np.frombuffer(b, np.uint8).reshape(H, W)[::2].astype(np.int16)
p = sys.argv[1]; bad = []; hist = []
for i, f in enumerate(frames(p)):
    hist = (hist + [f])[-5:]
    if len(hist) < 3: continue
    now = np.abs(hist[-1] - hist[-2]) > 40; m = now.sum()
    if m < 300: continue
    if min((np.abs(hist[-1] - o) > 40).sum() for o in hist[:-2]) < .25 * m: bad.append(round(i / 30, 2))
print(p.split("/")[-1], "| flicks back to an earlier picture:", len(bad), bad[:45])
