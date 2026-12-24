import sys, subprocess, numpy as np
b = subprocess.run(["ffmpeg", "-v", "error", "-i", sys.argv[1], "-vf", "fps=24,scale=160:90,format=gray", "-f", "rawvideo", "-"], capture_output=True, check=True).stdout
a = np.frombuffer(b, np.uint8).reshape(-1, 90, 160).astype(float)
m = (np.abs(np.diff(a, axis=0)) > 12).mean((1, 2)) * 100
runs, c = [], 0
for i, v in enumerate(list(m < .4) + [False]):
    if v: c += 1
    else:
        if c >= 12: runs.append((round((i - c) / 24, 1), round(c / 24, 1)))
        c = 0
print("almost still", round((m < .4).mean() * 100), "% (target 50 to 70)")
print("big movement", round((m > 8).mean() * 100), "% (target 8 or less)")
print("rests (start, length)", runs)
