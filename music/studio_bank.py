import json, pathlib, shutil, subprocess, sys

HOME = pathlib.Path.home()
SRC = HOME / "ai-tools/tune-samples"
VENV = HOME / "ai-tools/music-skill/.venv/Scripts/python.exe"
WORK = SRC / "studio"
SCRIPTS = HOME / ".claude/skills/music-production/scripts"
FULL = HOME / "ai-tools/music-skill/.runtime/all-instruments.json"
CONFIG = FULL if FULL.exists() else HOME / ".music-skill/local-config.json"
NAMES = ["C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B"]
PITCHED = dict(p=("Grand Piano", 0), m=("Marimba", 12), z=("Pizzicato", 45), r=("Reed Piano", 4), b=("Upright Bass", 32))
DRUMS = dict(kick=36, rim=37, snare=38, hat=42, crash=49)

shutil.rmtree(WORK / "wav", ignore_errors=True)
(WORK / "wav").mkdir(parents=True)
for f in SRC.glob("*.wav"):
    if f.stem[1:].isdigit():
        m = int(f.stem[1:])
        shutil.copy(f, WORK / f"wav/{f.stem[0]}_{NAMES[m % 12]}{m // 12 - 1}.wav")
    else:
        shutil.copy(f, WORK / "wav")
every = dict(dir="wav", dynamics=["default"], velocity={"default": [1, 127]}, velocity_filter_cents=0)
presets = [dict(name=n, program=g, layers=[dict(every, name=n, template=f"{k}_{{note}}.wav", keys="auto", key_margin=3, pitch_check=False, max_seconds=6, envelope=dict(release=.35))]) for k, (n, g) in PITCHED.items()]
presets.append(dict(name="Electronic Kit", bank=128, program=0, layers=[dict(every, name=k, template=f"{k}_{{rr}}.wav", root=m, keys=[m, m], level="peak", match_notes=False, pitch_check=False, rr_block=1, max_seconds=5, envelope=dict(release=100)) for k, m in DRUMS.items()]))
(WORK / "spec.json").write_text(json.dumps(dict(name="earshot instruments", comment="Rendered with earshot 1.0.0", copyright="see earshot terms", target_rms=.08, presets=presets), indent=1))
for f in ("earshot.sf2", "receipt.json", "config.json"):
    (WORK / f).unlink(missing_ok=True)
run = lambda *a: subprocess.run([str(VENV), *map(str, a)], check=True)
run(SCRIPTS / "soundbank.py", "build", WORK / "spec.json", "--root", WORK, "--output", WORK / "earshot.sf2", "--receipt", WORK / "receipt.json")
run(SCRIPTS / "studio.py", "add-soundfont", "--config", CONFIG, "--path", WORK / "earshot.sf2", "--name", "earshot", "--license", "earshot output terms", "--source", "https://github.com/Leonxlnx/earshot", "--version", "1.0.0", "--output", WORK / "config.json")
run(SCRIPTS / "studio.py", "instruments", "earshot", "--config", WORK / "config.json")
