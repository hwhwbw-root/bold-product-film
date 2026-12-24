import pathlib, sys
from tunekit import Kit
from compare import page

out = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else "tunes-out")
TUNES = [
    dict(name="Leap", like="Steady, one leap up and back", a=[(0, 72, .7), (.75, 77, .7), (1.5, 76, .45), (2, 72, 1.4)], b=[(0, 74, .7), (.75, 79, .7), (1.5, 77, .45), (2, 74, 1.3)], end=[(0, 72, .7), (.75, 77, .7), (1.5, 76, .45), (2, 74, .95), (3, 77, .45), (3.5, 79, .45)]),
    dict(name="Doorbell", like="Two notes, short then long", a=[(0, 69, .45), (.5, 72, 1.2), (2, 69, .45), (2.5, 74, 1.2)], b=[(0, 70, .45), (.5, 74, 1.2), (2, 70, .45), (2.5, 77, 1.2)], end=[(0, 69, .45), (.5, 72, 1.2), (2, 70, .45), (2.5, 74, 1.2)]),
    dict(name="Climbing", like="Runs upward in a groove", a=[(0, 65, .3), (.75, 69, .3), (1.25, 72, .3), (1.75, 74, .5), (2.5, 72, 1)], b=[(0, 67, .3), (.75, 70, .3), (1.25, 74, .3), (1.75, 77, .5), (2.5, 74, 1)], end=[(0, 65, .3), (.75, 69, .3), (1.25, 72, .3), (1.75, 74, .5), (2.5, 74, .4), (3, 77, .4), (3.5, 79, .4)])]

done = []
for i, q in enumerate(TUNES, 1):
    s = Kit(bpm=110, seconds=15, zero=.3)
    s.comp(0, "Fmaj9")
    s.lead(0, q["a"])
    s.comp(4, "Gm9")
    s.lead(4, q["b"])
    s.beat(4, 8, "r", -3)
    s.lead(8, [(0, 69, .4), (.5, 76, 3)])
    s.chord(8.5, "C13", 3.2, .6)
    s.beat(12, 16, "rkh", -1)
    s.comp(12, "Gm9")
    s.lead(12, q["b"], .85)
    s.big(16, "F6", crash=True)
    s.lead(16, q["end"], .9)
    s.beat(16.5, 20, "h")
    s.chord(18, "Bb13", 1.6, .6)
    s.big(20, "F6", 5)
    s.lead(20, [(0, 77, 3)], .95)
    s.save(f"tune{i}", out)
    done.append((out / f"tune{i}.wav", q["name"], q["like"]))
page(done, out / "tunes.html")
