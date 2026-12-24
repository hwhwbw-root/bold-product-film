import argparse, json, math, pathlib, shutil, subprocess, sys, tempfile

HOME = pathlib.Path.home()
VENV = HOME / "ai-tools/music-skill/.venv/Scripts/python.exe"
SCRIPTS = HOME / ".claude/skills/music-production/scripts"
CONFIG = HOME / "ai-tools/tune-samples/studio/config.json"
LEAD = dict(m=("marimba", "0:12", -21, .08, -16, 100), p=("piano", "0:0", -21.8, -.08, -16, 100), z=("plucked-lead", "0:45", -22, .1, -16, 100), r=("reed-piano", "0:4", -22, -.08, -16, 100))
CHORD = dict(z=("plucks", "0:45", -23, .3, -17, 80), p=("keys", "0:0", -26, -.3, -15, 80), r=("reed-chords", "0:4", -26, -.3, -15, 80), m=("marimba-chords", "0:12", -25, .3, -16, 80))
DRUM = dict(rim=(37, -42.1, -.2), kick=(36, -24.7, 0), snare=(38, -43.3, 0), hat=(42, -49.2, .25), crash=(49, -48.5, .1))

RECORDED = {"0:12": "vcsl 0:12", "0:0": "vcsl 0:0", "0:45": "vsco_strings 2:41", "0:32": "bass_sneaky 0:32"}
EVEN = dict(marimba=0, piano=-.8, plucks=-3.6, keys=-.6, bass=1.8)


def tidy(notes):
    best = {}
    for k, m, d, v in notes:
        key = (round(k, 3), m)
        if key not in best or best[key][3] < v:
            best[key] = [k, m, d, v]
    out = sorted(best.values())
    for i, a in enumerate(out):
        after = [b[0] for b in out[i + 1:] if b[1] == a[1]]
        if after:
            a[2] = min(a[2], after[0] - a[0] - .02)
    return out


def play(source, out, loud, human, recorded=False):
    sys.path.insert(0, str(SCRIPTS))
    from musiclib import blocks, expression
    from musiclib.builder import Song
    d = json.loads(pathlib.Path(source).read_text(encoding="utf-8"))
    P = 60 / d["bpm"]
    every = [q["k"] + q["d"] for q in d["notes"] + d["layers"]]
    first = min(q["k"] for q in d["notes"] + d["layers"] + d["drums"])
    k0 = 4 * math.floor(first / 4)
    bars = math.ceil((max(every) - k0) / 4)
    title = pathlib.Path(source).stem
    s = Song(title, bars=bars, tempo=d["bpm"], config=str(CONFIG))
    s.section("all", bars, "tune to picture")

    def place(k):
        return int((k - k0) // 4) + 1, round((k - k0) % 4 + 1, 4)

    def part(name, role, inst, level, pan, send, hp, notes, **kw):
        if not notes:
            return
        if recorded and inst.startswith("earshot 0:") and inst.split()[1] in RECORDED:
            inst, level = RECORDED[inst.split()[1]], round(level + EVEN.get(name, 0), 1)
        p = s.part(name, role, inst, mix=dict(level_dbfs=level, pan=pan, reverb_db=send, highpass=hp), **kw)
        for k, m, dur, v in tidy(notes):
            p.note(*place(k), m, dur, velocity=max(20, min(122, int(v * 115))))

    pick = lambda name: [(q["k"], q["m"], q["d"], q["v"]) for q in d["notes"] if q["p"] == name]
    for i, kind in enumerate(d["instruments"]):
        name, inst, *mix = LEAD[kind]
        part(name, "countermelody" if i else "melody", f"earshot {inst}", *mix, [(k, m, x, v - .1 * i) for k, m, x, v in pick("lead")])
    for kind in d["chords"]:
        name, inst, *mix = CHORD[kind]
        part(name, "harmony", f"earshot {inst}", *mix, [(k, m, min(x, 1) if kind == "z" else x, v) for k, m, x, v in pick("chords")])
    part("bass", "bass", "earshot 0:32", -21, 0, None, 30, pick("bass"))
    for name in dict.fromkeys(q["part"] for q in d["layers"]):
        mine = [q for q in d["layers"] if q["part"] == name]
        part(name, mine[0]["role"], mine[0]["sound"], mine[0]["level"], mine[0]["pan"], -13, 80, [(q["k"], q["m"], q["d"], q["v"]) for q in mine])
    for name, (key, level, pan) in DRUM.items():
        hits = [(q["k"], key, .24, max(.2, min(1, .72 * 10 ** (q["gain"] / 30)))) for q in d["drums"] if q["name"] == name]
        part(name, "drums", "earshot 128:0", level, pan, -20, 30, hits, drums=True)
    seen = set()
    for k, name in sorted(d["harmony"], key=lambda q: q[0]):
        if k not in seen:
            seen.add(k)
            s.harmony(*place(k), name)
    s.project["mix"].update(target_lufs=loud)
    s.project["performance"] = {"version": 2, "off": ["tempo"]}
    s.project["association"] = {"none": "the tune follows the film's own story"}
    if human:
        have = {t["id"] for t in s.project["tracks"]}
        expression.apply(s.project, {n: None for n in ("kick", "crash") if n in have}, seed=blocks.seed(title), drift="time")
    work = pathlib.Path(tempfile.mkdtemp(prefix="studio-"))
    s.save(str(work / "song.json"))
    r = subprocess.run([sys.executable, str(SCRIPTS / "studio.py"), "render", str(work / "song.json"), "--config", str(CONFIG), "--output", str(work / "render"), "--draft", "--jobs", "3"], capture_output=True, text=True, encoding="utf-8", errors="ignore")
    if r.returncode:
        raise SystemExit("studio render failed:\n" + (r.stderr or r.stdout)[-1500:])
    start, length = d["zero"] + k0 * P, d["seconds"]
    move = f"adelay={round(start * 1000)}:all=1" if start >= 0 else f"atrim=start={-start:.5f},asetpts=PTS-STARTPTS"
    out = pathlib.Path(out)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(work / "render/master.wav"), "-af", f"{move},apad,atrim=end={length},afade=t=out:st={length - .3}:d=0.3", "-ar", "48000", "-c:a", "pcm_s16le", str(out)], check=True)
    shutil.copy(work / "song.json", out.with_suffix(".song.json"))
    print("saved", out, "| studio:", next((x for x in r.stdout.splitlines() if x.startswith("Master")), ""))
    shutil.rmtree(work, ignore_errors=True)


if __name__ == "__main__":
    a = argparse.ArgumentParser(description="Play a tune saved by tunekit through the music-production studio")
    a.add_argument("tune", help="the .json that Kit.save wrote")
    a.add_argument("--out", help="WAV to write (default: <tune>-studio.wav)")
    a.add_argument("--loud", type=float, default=-17)
    a.add_argument("--straight", action="store_true", help="keep every note exactly on time")
    a.add_argument("--recorded", action="store_true", help="Steinway, recorded marimba, strings and upright bass instead of the earshot ones")
    o = a.parse_args()
    if pathlib.Path(sys.executable).resolve() != VENV.resolve() and "ai-tools" not in sys.prefix:
        raise SystemExit(subprocess.run([str(VENV), __file__, *sys.argv[1:]]).returncode)
    if not CONFIG.exists():
        raise SystemExit("run studio_bank.py first: it puts the earshot instruments into the studio")
    play(o.tune, o.out or str(pathlib.Path(o.tune).with_suffix("")) + "-studio.wav", o.loud, not o.straight, o.recorded)
