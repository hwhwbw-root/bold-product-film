import json, pathlib, shutil, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor

HOME = pathlib.Path.home() / "ai-tools/tune-samples"
NAMES = ["C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B"]
NOTES = dict(
    p=("a grand piano note", "note/grand_piano", 48, 90),
    m=("a marimba note", "note/marimba", 48, 90),
    z=("a pizzicato note", "note/pizzicato", 48, 84),
    r=("a reed piano note", "note/reed_piano", 48, 90),
    b=("an upright bass note", "note/upright_bass", 33, 54))
DRUMS = dict(rim=("a cross-stick click", "rim/click"), kick=("an electronic kick drum", "kick/electro"), hat=("an electronic hi-hat", "hat/electro"),
    snare=("an electronic snare", "snare/electro"), crash=("a dark crash", "crash/dark"))


def wanted():
    for k, (want, sound, lo, hi) in NOTES.items():
        for m in range(lo, hi + 1, 3):
            yield dict(name=f"{k}{m}", want=want, sound=sound, pitch=f"{NAMES[m % 12]}{m // 12 - 1}")
    for k, (want, sound) in DRUMS.items():
        yield dict(name=k, want=want, sound=sound, n=2)


def have(q):
    return any((HOME / f"{q['name']}{x}.wav").exists() for x in ("", "_1", "_2"))


def make(chunk):
    with tempfile.TemporaryDirectory() as d:
        spec = pathlib.Path(d) / "spec.json"
        spec.write_text(json.dumps(dict(format="wav", sounds=chunk)))
        exe = pathlib.Path(sys.executable).with_name("earshot.exe")
        r = subprocess.run([str(exe if exe.exists() else "earshot"), "make", "--spec", str(spec), "-o", str(pathlib.Path(d) / "out")], capture_output=True, text=True, encoding="utf-8", errors="ignore")
        got = list(pathlib.Path(d).rglob("*.wav"))
        for f in got:
            shutil.copy(f, HOME / f.name)
        return len(got), (r.stderr or r.stdout)[-600:] if not got else ""


if __name__ == "__main__":
    HOME.mkdir(parents=True, exist_ok=True)
    todo = [q for q in wanted() if not have(q)]
    if todo:
        with ThreadPoolExecutor(3) as pool:
            for n, err in pool.map(make, [todo[i:i + 8] for i in range(0, len(todo), 8)]):
                print(n, "made", err)
    missing = [q["name"] for q in wanted() if not have(q)]
    print("samples in", HOME, "missing:", missing or "none")
