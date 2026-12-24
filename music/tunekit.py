import json, pathlib, subprocess, wave
import numpy as np
from scipy.signal import butter, sosfilt

SR = 48000
HOME = pathlib.Path.home() / "ai-tools/tune-samples"
RANGE = dict(p=(48, 90), m=(48, 90), z=(48, 84), r=(48, 90), b=(33, 54))
CHORDS = {
    "Fmaj9": ((52, 55, 57, 60), 41), "F6": ((53, 57, 62, 67), 41), "G13": ((53, 57, 59, 64), 43), "Gm9": ((53, 57, 58, 62), 43),
    "C13": ((52, 57, 58, 62), 48), "Am7": ((52, 55, 60, 64), 45), "Dm9": ((53, 57, 60, 64), 38), "Bbmaj9": ((53, 57, 60, 62), 34),
    "Bb13": ((56, 60, 62, 67), 34), "Fm": ((53, 56, 60, 63), 41), "A7": ((55, 61, 64, 67), 45)}
DRUM = dict(rim=(-19, -.25), kick=(-13, 0), hat=(-25, .25), snare=(-24, 0), crash=(-20, 0))
LAYERS = dict(r=("rim", "x..x..x...x..x.."), k=("kick", "x...x...x...x..."), h=("hat", "..x...x...x...x."), s=("snare", "....x.......x..."))


def load(p):
    r = subprocess.run(["ffmpeg", "-v", "error", "-i", str(p), "-f", "f32le", "-ac", "2", "-ar", str(SR), "-"], check=True, capture_output=True)
    return np.frombuffer(r.stdout, np.float32).reshape(-1, 2).astype(float)


def lufs(x):
    r = subprocess.run(["ffmpeg", "-hide_banner", "-f", "f32le", "-ac", "2", "-ar", str(SR), "-i", "-", "-af", "ebur128", "-f", "null", "-"], input=x.astype(np.float32).tobytes(), capture_output=True)
    return float(r.stderr.decode(errors="ignore").split("Summary:")[1].split("I:")[1].split()[0])


BANK = {}


def pitched(kind, m):
    if (kind, m) not in BANK:
        lo, hi = RANGE[kind]
        near = int(np.clip(lo + 3 * round((m - lo) / 3), lo, hi))
        x = load(HOME / f"{kind}{near}.wav")
        a = np.abs(x).max(1)
        x = x[max(0, int(np.argmax(a > .08 * a.max())) - 48):]
        step = 2 ** ((m - near) / 12)
        i = np.arange(int((len(x) - 2) / step)) * step
        y = np.stack([np.interp(i, np.arange(len(x)), x[:, c]) for c in (0, 1)], 1)
        BANK[kind, m] = y / np.sqrt((y[:SR // 2] ** 2).mean())
    return BANK[kind, m]


def drums(name):
    if name not in BANK:
        found = [load(f) for f in sorted(HOME.glob(f"{name}*.wav"))]
        assert found, f"no sample for {name}: run samples.py"
        BANK[name] = [x / np.abs(x).max() for x in found]
    return BANK[name]


class Kit:
    def __init__(self, bpm=110, seconds=20, zero=0, instruments="mp", chords="zp", seed=22):
        self.P, self.zero, self.seconds, self.bpm = 60 / bpm, zero, seconds, bpm
        self.instruments, self.chords = instruments, chords
        self.rng = np.random.default_rng(seed)
        self.out = np.zeros((int(seconds * SR), 2))
        self.log, self.hits, self.layers, self.drumlog, self.harmony = [], [], [], [], []

    def at(self, k):
        return self.zero + k * self.P

    def put(self, x, k, gain, pan=0, loose=False):
        i = int((self.at(k) + (self.rng.normal(0, .005) if loose else 0)) * SR)
        if 0 <= i < len(self.out):
            x = x[:len(self.out) - i] * 10 ** (gain / 20) * np.array([1 - max(0, pan), 1 + min(0, pan)])
            self.out[i:i + len(x)] += x

    def note(self, kind, k, m, d, v=.7, loose=False):
        tail = int(.12 * SR)
        y = pitched(kind, m)[:int((d * self.P + .05) * SR) + tail].copy()
        e = min(tail, len(y))
        y[-e:] *= np.linspace(1, 0, e)[:, None] ** 2
        if v < .85 and kind in "pr":
            y = sosfilt(butter(1, 1400 + 7500 * v, "low", fs=SR, output="sos"), y, axis=0)
        self.put(y, k, -23 + 14 * (v - .6) + (3 if kind == "b" else 0), 0 if kind == "b" else (m - 66) / 110, loose)

    def lead(self, k, tune, v=.8, up=0):
        for off, m, d in tune:
            w = v + (.05 if off % 4 == 0 else 0)
            self.log.append(dict(p="lead", k=k + off, m=m + up, d=d, v=w))
            for i, kind in enumerate(self.instruments):
                self.note(kind, k + off, m + up, d, w - .1 * i)

    def bass(self, k, m, d, v=.7):
        self.log.append(dict(p="bass", k=k, m=m, d=d, v=v))
        self.note("b", k, m, d, v)

    def chord(self, k, name, d=1.8, v=.55, bass=True):
        notes, root = CHORDS[name]
        self.harmony.append((k, name))
        for m in notes:
            self.log.append(dict(p="chords", k=k, m=m, d=d, v=v))
        for kind in self.chords:
            for i, m in enumerate(notes):
                self.note(kind, k + i * .008, m, min(d, 1) if kind == "z" else d, v)
        if bass:
            self.bass(k, root, min(d, 2), v + .15)

    def comp(self, k, name, v=.5):
        self.chord(k, name, 1.8, v)
        root = CHORDS[name][1]
        fifth = root + (7 if root + 7 <= 57 else 0)
        for q in (1.5, 2.75):
            self.chord(k + q, name, .3, v - .04, bass=False)
        for q, m in ((1.5, root), (2, fifth), (3.5, fifth)):
            self.bass(k + q, m, .45, v + .1)

    def drum(self, k, name, gain=0):
        x = drums(name)
        self.drumlog.append(dict(name=name, k=float(k), gain=float(gain)))
        base, pan = DRUM.get(name, (-20, 0))
        self.put(x[self.rng.integers(len(x))], k, base + gain + self.rng.uniform(-1.2, .4), pan, True)

    def beat(self, k0, k1, layers="rkhs", gain=0):
        for q in layers:
            name, pat = LAYERS[q]
            for i in range(int(round((k1 - k0) * 4))):
                if pat[i % 16] == "x":
                    self.drum(k0 + i / 4, name, gain)

    def big(self, k, chord, d=1.9, v=.85, crash=False):
        self.hits.append(k)
        self.chord(k, chord, d, v)
        self.drum(k, "kick", 4)
        if crash:
            self.drum(k, "crash")

    def layer(self, part, sound, k, notes, d, v=.6, role="texture", level=-31, pan=0):
        for m in [notes] if isinstance(notes, int) else notes:
            self.layers.append(dict(part=part, sound=sound, k=k, m=m, d=d, v=v, role=role, level=level, pan=pan))

    def rubs(self):
        out = set()
        for a in self.log:
            if a["p"] != "lead" or a["d"] < .9:
                continue
            for b in self.log:
                both = min(a["k"] + a["d"], b["k"] + b["d"]) - max(a["k"], b["k"])
                if b["p"] != "lead" and both > .4 and (a["m"] - b["m"]) % 12 in (1, 11) and abs(a["m"] - b["m"]) < 14:
                    out.add((a["k"], a["m"], b["m"]))
        return sorted(out)

    def save(self, name, folder=".", loud=-17, effects=None):
        r = np.random.default_rng(4).normal(size=(int(.9 * SR), 2)) * np.exp(-np.arange(int(.9 * SR)) / SR * 7)[:, None]
        r = sosfilt(butter(1, 4500, "low", fs=SR, output="sos"), r, axis=0)
        r /= np.sqrt((r ** 2).sum(0))
        n, N = len(self.out), len(self.out) + len(r)
        y = self.out + .17 * np.fft.irfft(np.fft.rfft(self.out, N, axis=0) * np.fft.rfft(r, N, axis=0), N, axis=0)[:n]
        fade = int(.3 * SR)
        y[-fade:] *= np.linspace(1, 0, fade)[:, None]
        y *= 10 ** ((loud - lufs(y)) / 20)
        if effects:
            x = load(effects)[:n]
            y[:len(x)] += x
        y = np.tanh(y * 1.05) / 1.05
        for _ in range(3):
            y *= 10 ** (min(loud - lufs(y), 20 * np.log10(.84 / np.abs(y).max())) / 20)
        folder = pathlib.Path(folder)
        folder.mkdir(parents=True, exist_ok=True)
        with wave.open(str(folder / f"{name}.wav"), "wb") as h:
            h.setnchannels(2), h.setsampwidth(2), h.setframerate(SR)
            h.writeframes((y * 32767).astype("<i2").tobytes())
        (folder / f"{name}.json").write_text(json.dumps(dict(bpm=self.bpm, zero=self.zero, seconds=self.seconds, instruments=self.instruments, chords=self.chords, hits=self.hits, harmony=self.harmony, notes=self.log, layers=self.layers, drums=self.drumlog), indent=1))
        print(name, "LUFS", lufs(y), "peak", round(20 * np.log10(np.abs(y).max()), 1), "big hits", len(self.hits), "rubs", self.rubs() or "none")
