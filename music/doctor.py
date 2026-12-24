import pathlib, shutil

H = pathlib.Path.home()
S = H / ".claude/skills"
NEED = [
    ("Node (picture)", shutil.which("node"), "install Node.js"),
    ("ffmpeg (joins picture and sound)", shutil.which("ffmpeg"), "install ffmpeg and put it on PATH"),
    ("earshot (instruments, listening checks)", (H / "AppData/Roaming/uv/tools/earshot/Scripts/earshot.exe").exists() or shutil.which("earshot"), 'uv tool install "earshot[listen,images] @ git+https://github.com/Leonxlnx/earshot"'),
    ("instrument samples", len(list((H / "ai-tools/tune-samples").glob("*.wav"))) > 60, "python samples.py"),
    ("Sound-designer (clicks and landings)", (S / "Sound-designer/SKILL.md").exists(), "git clone https://github.com/subhamde25/sound-designer-skill ~/.claude/skills/Sound-designer"),
    ("real-sfx (its engine)", (S / "real-sfx/SKILL.md").exists(), "copy the real-sfx folder from https://github.com/Clipwing/skills into ~/.claude/skills"),
    ("music-production (studio and note check)", (S / "music-production/SKILL.md").exists() and (H / ".music-skill/local-config.json").exists(), "follow the README of https://github.com/owoevan-dev/music-skill"),
    ("earshot instruments in the studio", (H / "ai-tools/tune-samples/studio/config.json").exists(), "python studio_bank.py"),
    ("better recorded instruments", (H / "ai-tools/music-skill/.runtime/all-instruments.json").exists(), "see Better recorded instruments in MUSIC.md"),
    ("music-composition (theory help)", (S / "music-composition/SKILL.md").exists(), "git clone https://github.com/SJY051/music-composition ~/.claude/skills/music-composition"),
]
for name, ok, fix in NEED:
    print("OK     " if ok else "MISSING", name, "" if ok else "->  " + fix)
