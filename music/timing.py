import argparse, json, pathlib, subprocess
import numpy as np


def cost(k, size):
    f = round((k % 1) * 4) % 4
    return {0: 0, 2: .35, 1: .8, 3: .8}[f] * (5 if size == "big" else .7)


def fit(moments, bpm, zero, reach=.3):
    P = 60 / bpm
    prev = {None: (0, [])}
    for q in moments:
        cur = {}
        c0 = (q["t"] - zero) / P
        for k in np.arange(np.floor((c0 - reach / P) * 4) / 4, c0 + reach / P + .01, .25):
            move = zero + k * P - q["t"]
            if abs(move) > reach:
                continue
            options = [(c, path) for last, (c, path) in prev.items() if last is None or k > last + .01]
            if options:
                c, path = min(options, key=lambda o: o[0])
                last = path[-1] if path else None
                gap = 0
                if last:
                    before = q["t"] - moments[len(path) - 1]["t"]
                    gap = 4 * np.log(max(.02, before) / ((k - last) * P)) ** 2
                cur[float(k)] = (c + (move / .13) ** 2 + cost(k, q.get("size", "small")) + gap, path + [float(k)])
        if not cur:
            raise SystemExit(f"no free beat near {q}: moments are closer than a quarter beat, or raise --reach")
        prev = cur
    return min(prev.values(), key=lambda o: o[0])[1]


def probe(video):
    r = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height,r_frame_rate,pix_fmt,color_range,color_space,color_primaries,color_transfer:format=duration", "-of", "json", str(video)], check=True, capture_output=True, text=True)
    d = json.loads(r.stdout)
    return d["streams"][0], float(d["format"]["duration"])


def retime(video, out, src, dst):
    s, length = probe(video)
    assert s["pix_fmt"] in ("yuv420p", "yuvj420p"), "convert the video to yuv420p first"
    a, b = map(int, s["r_frame_rate"].split("/"))
    fps, w, h = a / b, s["width"], s["height"]
    size = w * h * 3 // 2
    tags = []
    for flag, key in (("-color_range", "color_range"), ("-colorspace", "color_space"), ("-color_primaries", "color_primaries"), ("-color_trc", "color_transfer")):
        if s.get(key) not in (None, "unknown"):
            tags += [flag, s[key]]
    src, dst = [0] + src + [length], [0] + dst + [length]
    want = np.maximum.accumulate(np.round(np.interp(np.arange(round(length * fps)) / fps, dst, src) * fps).astype(int))
    read = subprocess.Popen(["ffmpeg", "-v", "error", "-i", str(video), "-f", "rawvideo", "-pix_fmt", s["pix_fmt"], "-"], stdout=subprocess.PIPE)
    write = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", s["pix_fmt"], "-s", f"{w}x{h}", "-r", s["r_frame_rate"], *tags, "-i", "-", "-c:v", "libx264", "-crf", "16", "-pix_fmt", s["pix_fmt"], *tags, "-movflags", "+faststart", str(out)], stdin=subprocess.PIPE)
    have, frame = -1, None
    for i in want:
        while have < i:
            x = read.stdout.read(size)
            if len(x) < size:
                break
            frame, have = x, have + 1
        write.stdin.write(frame)
    write.stdin.close()
    read.stdout.close()
    read.wait()
    if write.wait():
        raise SystemExit("could not write the video")


if __name__ == "__main__":
    a = argparse.ArgumentParser(description="Put picture moments on the beat")
    a.add_argument("moments", help='JSON list like [{"t": 2.0, "name": "logo lands", "size": "big"}]')
    a.add_argument("--bpm", type=float, default=110)
    a.add_argument("--zero", type=float, help="second of the most important moment; it does not move (default: first big one)")
    a.add_argument("--reach", type=float, default=.3)
    a.add_argument("--video")
    a.add_argument("--out", default="retimed.mp4")
    o = a.parse_args()
    M = sorted(json.loads(pathlib.Path(o.moments).read_text(encoding="utf-8")), key=lambda q: q["t"])
    zero = o.zero if o.zero is not None else next((q["t"] for q in M if q.get("size") == "big"), M[0]["t"])
    ks = fit(M, o.bpm, zero, o.reach)
    new = [zero + k * 60 / o.bpm for k in ks]
    for q, k, t in zip(M, ks, new):
        print(f"{q['t']:7.2f}s  beat {k:7.2f}  moved {1000 * (t - q['t']):5.0f} ms  {q.get('size', 'small'):5}  {q['name']}")
    out = pathlib.Path(o.moments).with_suffix(".beats.json")
    out.write_text(json.dumps(dict(bpm=o.bpm, zero=zero, moments=[dict(q, beat=k, new=round(t, 4)) for q, k, t in zip(M, ks, new)]), indent=1))
    print("saved", out)
    if o.video:
        retime(o.video, o.out, [q["t"] for q in M], new)
        print("saved", o.out)
