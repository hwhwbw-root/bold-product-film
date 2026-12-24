import json, math, pathlib, subprocess, sys, tempfile
import numpy as np
from tunekit import load, lufs

SKILL = pathlib.Path.home() / ".claude/skills/music-production/scripts"
PYTHON = pathlib.Path.home() / "ai-tools/music-skill/.venv/Scripts/python.exe"
CONFIG = pathlib.Path.home() / ".music-skill/local-config.json"

BUILD = """
import json, sys
sys.path.insert(0, sys.argv[1])
from musiclib.builder import Song
d = json.load(open(sys.argv[2])); N = d["notes"]; bars = int(sys.argv[5]); k0 = float(sys.argv[6])
s = Song("tune check", bars=bars, tempo=d["bpm"], config=sys.argv[3])
s.section("all", bars, "short tune")
P = dict(lead=s.part("lead", "melody", "default 0:12"), chords=s.part("chords", "harmony", "default 0:45"), bass=s.part("bass", "bass", "default 0:32"))
for q in N:
    o = q["k"] - k0
    P[q["p"]].note(int(o // 4) + 1, round(o % 4 + 1, 3), q["m"], q["d"], velocity=max(20, min(120, int(q["v"] * 110))))
s.project["association"] = {"none": "the tune follows the film's own story"}
s.save(sys.argv[4])
"""


def review(notes):
    if not (SKILL.exists() and PYTHON.exists() and CONFIG.exists()):
        return print("note review skipped: the music-production skill is not set up on this computer")
    d = json.loads(pathlib.Path(notes).read_text())
    k0 = 4 * math.floor(min(q["k"] for q in d["notes"]) / 4)
    bars = math.ceil((max(q["k"] + q["d"] for q in d["notes"]) - k0) / 4)
    out = pathlib.Path(tempfile.mkdtemp(prefix="tune-review-"))
    for cmd in ([PYTHON, "-c", BUILD, SKILL, notes, CONFIG, out / "song.json", bars, k0], [PYTHON, SKILL / "studio.py", "review", out / "song.json", "--output", out / "review", "--config", CONFIG]):
        r = subprocess.run([str(c) for c in cmd], capture_output=True, text=True, encoding="utf-8", errors="ignore")
        if r.returncode:
            return print("note review failed:", (r.stderr or r.stdout)[-800:])
    print("note review saved in", out / "review")
    print((out / "review/arrangement.md").read_text(encoding="utf-8")[:3000])


for f in sys.argv[1:]:
    if f.endswith(".json"):
        review(f)
    else:
        x = load(f)
        loud, peak = lufs(x), 20 * np.log10(np.abs(x).max())
        print(f, "LUFS", loud, "peak dB", round(peak, 1), "OK" if -18.5 <= loud <= -15.5 and peak < -1 else "CHECK LEVEL")
