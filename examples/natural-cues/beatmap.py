import json, pathlib, sys
import numpy as np
here = pathlib.Path(__file__).resolve().parent; root = here.parent.parent; sys.path.insert(0, str(root / "film"))
from beat5 import HITS, FR, off, TOTAL, P, HIT
beat = lambda k: HIT + np.asarray(k) * P
runs = []
for t, k, see, w in HITS:
    if runs and see == runs[-1][-1][2] and t - runs[-1][-1][0] < .92: runs[-1].append((t, k, see, w))
    else: runs.append([(t, k, see, w)])
START = [-138, -136, -134, -130, -126, -120, (-116, 1), -110, -108, -106, -102, -100, -98, -94, -90, -88, -86, -84, -82, -80, -77, -76, -74, -68, -66, -62, -58, -50, -49.5, -48.5, -45, (-42, .5), (-40, 1), -30, -26, -24, -22, -18, -16, -8, -6, -2, 0, 4, 6, 10, 11, 11.5, 18, 19, 20, 25, 26, (28, 1), 34, 38, 42, 44, 47, 49, 53, 54, 58, 60, 64, (66, 2), 78, 82, 82.5, 88, 92, 98, 99, (100, 2), 112, 114, (126, 1), 130, 136, 140, (142, 1), 146, 150, 160, 164, 166, 170, 171, 174, 176, 178, 179, 184, 185, (186, 1), 198, 199, 199.5, 202, 204, 206]
moments = []; bad = []
names = [r[0][2] for r in runs]
if len(START) != len(runs):
    for i, r in enumerate(runs): print(i, round(r[0][0], 2), r[0][2], len(r))
    raise SystemExit(f"{len(START)} starts for {len(runs)} runs")
for s, r in zip(START, runs):
    k0, st = s if isinstance(s, tuple) else (s, None)
    for i, (t, k, see, w) in enumerate(r): moments.append([t, k0 + (i * st if st else k - r[0][1]), see, w])
D = np.load(here / "diff.npy")[:, 1]; D = np.append(D, D[-1])
FPS = 30; n = len(D); extra = np.zeros(n); src = np.array([0.] + [m[0] for m in moments] + [TOTAL]); dst = np.array([0.] + [float(beat(m[1])) for m in moments]); dst = np.append(dst, dst[-1] + TOTAL - moments[-1][0])
assert (np.diff(dst) > 0).all()
soft = np.array([D[max(0, i - 1):i + 2].max() for i in range(n)])
TIER = [60, 250, 900, 2500, 1e9]
knots = [(0., 0.)]; rep = []
for a, z, A, Z in zip(src, src[1:], dst, dst[1:]):
    grid = np.unique(np.concatenate([[a, z], np.arange(np.ceil(a * FPS + 1e-6), z * FPS - 1e-6) / FPS])); L = np.diff(grid); mid = (grid[1:] + grid[:-1]) / 2; m = soft[np.minimum(n - 1, (mid * FPS).astype(int))]; add = (Z - A) - (z - a); g = np.zeros(len(L)); left = add
    for T in TIER:
        s = (m < T) & (g == 0)
        if not s.any() or abs(left) < 1e-9: continue
        if add >= 0:
            if L[s].sum() < .06 and T < 1e8: continue
            g[s] += left * L[s] / L[s].sum(); left = 0
        else:
            take = max(left, -.7 * L[s].sum() if T < 1000 else -.3 * L[s].sum()); g[s] += take * L[s] / L[s].sum(); left -= take
    if left < -1e-6: g += left * L / L.sum()
    G = A + np.concatenate([[0], np.cumsum(L + g)]); knots += list(zip(grid[1:], G[1:]))
    mv = m > 900; rep.append((a, z, add, float((g[mv]).sum())))
if __name__ == "__main__":
    K = np.array(knots); K = K[np.concatenate([[True], (np.diff(K[:, 0]) > 1e-7) & (np.diff(K[:, 1]) > 1e-7)])]
    print("length", dst[-1], "beats on whole", sum(m[1] % 1 == 0 for m in moments), "of", len(moments))
    for a, z, add, mv in rep:
        if abs(mv) > .12: print(f"  {a:6.2f}-{z:6.2f} change {add:+.2f}s of which in motion {mv:+.2f}s  {[m[2] for m in moments if abs(m[0]-z)<.01]}")
    json.dump(dict(knots=[[round(float(a), 5), round(float(b), 5)] for a, b in K], off={k: v for k, v in off.items()}, fr=FR, total=float(dst[-1])), open(here / "time.json", "w")); json.dump(moments, open(here / "beats.json", "w"), indent=0)
