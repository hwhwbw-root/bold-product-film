import json, subprocess, sys, numpy as np
SR = 48000; f, c = sys.argv[1:3]
load = lambda p: np.frombuffer(subprocess.run(["ffmpeg","-v","error","-i",p,"-vn","-f","f32le","-ac","1","-ar",str(SR),"-"],capture_output=True).stdout, np.float32)
mix, sfx = load(f), load(sys.argv[3]); n = min(len(mix), len(sfx)); bed = mix[:n] - sfx[:n]
def bands(x):
    F = np.abs(np.fft.rfft(x * np.hanning(len(x)))) ** 2; q = np.fft.rfftfreq(len(x), 1 / SR)
    return np.array([F[(q >= a) & (q < a * 1.26)].sum() for a in 100 * 1.26 ** np.arange(20)]) + 1e-9
rows = []
for q in json.load(open(c))["cues"]:
    a = int((q["t"] - .03) * SR); s, b = sfx[a:a + 5760], bed[a:a + 5760]
    snr = 10 * np.log10(bands(s) / bands(b)); rows.append((float(np.sort(snr)[-4:].mean()), 20 * np.log10(np.abs(s).max() + 1e-9), q["t"], q.get("label") or q.get("name") or q.get("see") or "", q.get("unit"), q.get("gain_db")))
print("hidden (best bands under +6 dB):"); [print("%.1f dB  peak %.1f  %.2fs %s %s %s" % r) for r in sorted(rows) if r[0] < 6]
print("loudest:"); [print("%.1f dB  peak %.1f  %.2fs %s %s %s" % r) for r in sorted(rows, key=lambda r: -r[1])[:28]]
