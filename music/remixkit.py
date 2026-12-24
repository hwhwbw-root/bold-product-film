import subprocess
import sys

import numpy as np
from scipy.signal import butter, istft, sosfiltfilt, stft

SR = 48000
NAMES = "C C# D Eb E F F# G Ab A Bb B".split()


def name(q):
    return f"{NAMES[int(q) % 12]}{int(q) // 12 - 1}"


def hz(q):
    return 440 * 2 ** ((q - 69) / 12)


def read(path):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(path), "-vn", "-ar", str(SR), "-ac", "2", "-f", "f32le", "-"], capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32).reshape(-1, 2).astype(float)


def attacks(x):
    out = []
    for lo, hi in ((35, 120), (150, 3000), (4000, 14000)):
        y = sosfiltfilt(butter(3, [lo, hi], "band", fs=SR, output="sos"), x.mean(1))
        e = np.sqrt(np.convolve(y ** 2, np.ones(240) / 240, "same"))[::240]
        out.append(np.maximum(0, np.diff(np.log(e + 3e-3))))
    return out


def beat(song, a=0.0, b=60.0):
    o = attacks(song[int(a * SR):int(b * SR)])
    s = np.convolve(sum(v / max(np.percentile(v, 99.5), 1e-6) for v in o), np.ones(3) / 3, "same")
    g, end, res = np.arange(len(s)), len(s) / 200, []
    for bpm in np.arange(70, 180, 0.05):
        p = 60 / bpm
        first = np.arange(0, p, 0.01)
        v = [np.interp((f + np.arange(0, end - p, p)) * 200, g, s).mean() for f in first]
        i = int(np.argmax(v))
        res.append((float(v[i] - np.mean(v)), round(float(bpm), 2), round(float(a + first[i]), 3)))
    res.sort(reverse=True)
    best = []
    for r in res:
        if all(abs(r[1] - q[1]) > 1 for q in best):
            best.append(r)
    return best[:5]


def drops(song, count=6):
    level = []
    for lo, hi in ((35, 120), (150, 3000), (4000, 14000)):
        y = sosfiltfilt(butter(3, [lo, hi], "band", fs=SR, output="sos"), song.mean(1))
        level.append(np.log(np.sqrt(np.convolve(y ** 2, np.ones(240) / 240, "same"))[::240] + 3e-3))
    e, w = sum(level), 300
    c = np.concatenate([[0], np.cumsum(e)])
    jump = [((c[i + w] - 2 * c[i] + c[i - w]) / w, i / 200) for i in range(w, len(e) - w)]
    best = []
    for v, t in sorted(jump, reverse=True):
        if all(abs(t - q) > 4 for _, q in best):
            best.append((round(float(v), 2), round(t, 2)))
        if len(best) == count:
            break
    return best


def notes(song, a, b):
    m = song[int(a * SR):int(b * SR)].mean(1)
    x = sosfiltfilt(butter(2, [200, 9000], "band", fs=SR, output="sos"), m)
    e = np.log(np.sqrt(np.convolve(x ** 2, np.ones(480) / 480, "same"))[::240] + 1e-4)
    rise = np.array([e[i:i + 6].mean() - e[i - 6:i].mean() if i > 5 else 0 for i in range(len(e) - 6)])
    on = [i for i in range(6, len(rise) - 8) if rise[i] > 0.22 and rise[i] == rise[max(0, i - 14):i + 15].max()]
    f, _, z = stft(m, SR, nperseg=8192, noverlap=8192 - 240)
    z, out = np.abs(z), []
    for i, j in zip(on, on[1:] + [len(e) - 1]):
        s = z[:, i + 14:i + 24].mean(1)
        k = [q for q in range(3, 600) if s[q] == s[q - 3:q + 4].max() and s[q] > 0.12 * s[3:600].max()]
        k.sort(key=lambda q: -s[q])
        out.append((round(a + i / 200, 2), round((j - i) / 200, 2), [f"{name(round(69 + 12 * np.log2(f[q] / 440)))}:{s[q] / s[k[0]]:.2f}" for q in k[:6]]))
    return out


def chords(song, a, b, step):
    f, t, z = stft(song[int(a * SR):int(b * SR)].mean(1), SR, nperseg=8192, noverlap=6144)
    use = (f > 130) & (f < 2000)
    pc = np.round(69 + 12 * np.log2(np.maximum(f, 1) / 440)).astype(int) % 12
    c, out = np.array([np.sqrt(np.abs(z[use & (pc == i)])).sum(0) for i in range(12)]), []
    for k in range(int((b - a) / step + 1e-6)):
        q = c[:, (t >= k * step) & (t < (k + 1) * step)].sum(1)
        fit = sorted(((sum(q[(r + i) % 12] for i in iv), NAMES[r] + s) for r in range(12) for iv, s in (((0, 4, 7), ""), ((0, 3, 7), "m"))), reverse=True)
        out.append((round(a + k * step, 2), [n for _, n in fit[:3]]))
    return out


def off_pitch(x, q):
    size = 262144
    z = np.abs(np.fft.rfft(x[:16384].mean(1) * np.hanning(min(16384, len(x))), size))
    lo, hi = (int(hz(q) * v * size / SR) for v in (0.96, 1.04))
    return 12 * np.log2((lo + np.argmax(z[lo:hi])) * SR / size / hz(q))


class Sampler:
    def __init__(self, song, found):
        self.base = {q: self.cut(song, t, q, d) for q, (t, d) in found.items()}
        self.fine = {q: off_pitch(x, q) for q, x in self.base.items()}
        self.made = {}

    @staticmethod
    def cut(song, t, q, d):
        x = song[int(max(0, t - 0.02) * SR):int((t + d) * SR)].T
        f, _, z = stft(x, SR, nperseg=2048, noverlap=1536)
        keep = np.zeros(len(f))
        for i in range(1, 24):
            keep = np.maximum(keep, np.exp(-((f - hz(q) * i) / 26) ** 2))
        x = istft(z * np.where(f < hz(q) * 0.8, 0, keep)[None, :, None], SR, nperseg=2048, noverlap=1536)[1].T
        e = np.sqrt(np.convolve((x ** 2).sum(1), np.ones(240) / 240, "same"))
        x = x[max(0, int(np.argmax(e > 0.35 * e[:int(0.2 * SR)].max())) - 192):].copy()
        x[:192] *= np.linspace(0, 1, 192)[:, None]
        return x / e.max()

    def tone(self, q):
        if q not in self.made:
            b = min(self.base, key=lambda v: abs(v - q))
            x, r = self.base[b], 2 ** ((q - b - self.fine[b]) / 12)
            p = np.arange(0, len(x) - 1, r)
            self.made[q] = np.stack([np.interp(p, np.arange(len(x)), x[:, c]) for c in (0, 1)], 1)
        return self.made[q]

    def play(self, out, second, q, length, gain=1.0):
        x = self.tone(q)[:int((length + 0.12) * SR)]
        x = x * np.exp(-np.arange(len(x)) / (0.5 * SR))[:, None]
        r = min(len(x), int(0.09 * SR))
        x[-r:] *= np.linspace(1, 0, r)[:, None] ** 1.5
        j = int(round(second * SR))
        if j < 0 or j >= len(out):
            return
        x = x[:len(out) - j]
        out[j:j + len(x)] += x * gain


def hiss(x):
    f, t, z = stft(x.mean(1), SR, nperseg=2048, noverlap=1024)
    p = np.abs(z[(f > 2500) & (f < 14000)]) ** 2 + 1e-14
    db, flat = 10 * np.log10(p.sum(0)), np.exp(np.log(p).mean(0)) / p.mean(0)
    return [(i, round(float(np.median(db[(t >= i) & (t < i + 1)]))), round(float(np.median(flat[(t >= i) & (t < i + 1)])), 2)) for i in range(int(t[-1]))]


if __name__ == "__main__":
    if len(sys.argv) < 3 or sys.argv[1] not in ("beat", "drops", "notes", "chords", "hiss"):
        raise SystemExit("remixkit.py beat|drops|notes|chords|hiss song.mp3 [from] [to] [step]")
    job, song, rest = sys.argv[1], read(sys.argv[2]), [float(v) for v in sys.argv[3:]]
    if job in ("notes", "chords") and len(rest) < (2 if job == "notes" else 3):
        raise SystemExit("notes needs: from to. chords needs: from to step")
    for row in {"beat": beat, "drops": drops, "notes": notes, "chords": chords, "hiss": hiss}[job](song, *rest):
        print(*row)
