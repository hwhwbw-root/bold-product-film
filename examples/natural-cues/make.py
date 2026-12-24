import pathlib, re
here = pathlib.Path(__file__).resolve().parent; F = here.parent
def load(n): return (F / n).read_bytes().decode("utf-8", "replace").replace("\r\n", "\n")
def sub(s, *prs):
    for a, b in prs:
        if s.count(a) != 1: raise SystemExit(f"{s.count(a)} x {a[:70]}")
        s = s.replace(a, b)
    return s
IMP = 'import { nat, natRamp, setup, drive } from "/film/v7/nat.js";\n'
fx = load("fx3.js")
fx = IMP + sub(fx, ('export const ramp = (t, a, b, ease = "none") => E', 'export const ramp = (t0, a, b, ease = "none", hit) => { const t = natRamp(t0, a, b, ease, hit); return E'), ("(ease)(clamp((t - a) / (b - a)));", "(ease === \"land\" ? \"none\" : ease)(clamp((t - a) / (b - a))); };"),
    ("export const kick = (t, at, amp, freq = 9, decay = 7) => (t < at", "export const kick = (t0, at, amp, freq = 9, decay = 7, t = nat(t0, at)) => (t < at"))
(here / "fx7.js").write_text(fx, encoding="utf-8")
R = ('const ramp = (t, a, b, ease = "none") => E(ease)(clamp((t - a) / (b - a)));', 'const ramp = (t0, a, b, ease = "none", hit) => { const t = natRamp(t0, a, b, ease, hit); return E(ease === "land" ? "none" : ease)(clamp((t - a) / (b - a))); };')
KI = ("const kick = (t, at, amp, freq = 9, decay = 7) => (t < at", "const kick = (t0, at, amp, freq = 9, decay = 7, t = nat(t0, at)) => (t < at")
HOP = re.compile(r"Math\.PI \* ramp\((?:[^()]|\([^()]*\))*\)")
LATE = dict(c=[('ramp(TT, 3.05, 3.8, "power2.inOut")', 'ramp(TT, 3.05, 3.8, "power2.inOut", 3.55)')])
def page(name, src, spaces, after, *prs):
    s = sub(load(src), ('import gsap from "/node_modules/gsap/index.js";\n', 'import gsap from "/node_modules/gsap/index.js";\n' + IMP), *prs).replace("/film/fx3.js", "/film/v7/fx7.js")
    s, hops = HOP.subn(lambda m: m.group(0)[:-1] + ', "land")', s); print(name, "hops", hops)
    for x, y in LATE.get(name, []):
        assert s.count(x) == 1, x
        s = s.replace(x, y)
    i = s.rindex("</script>"); s = s[:i] + f"setup({name!r}, [{', '.join(spaces)}]);\ndrive({after});\n" + s[i:]
    (here / f"{name}.html").write_text(s, encoding="utf-8")
page("a", "v4-a.html", ["(T) => T", "clock", "(T) => T - SHARE", "(T) => T - at(10.25)", "(T) => T - at(10.36)", "(T) => T - at(11.22)", "(T) => T - 0.85"], "after", R, KI,
    ("const wob = (t, a, amp, d = 0.45, f = 24) => ", "const wob = (t0, a, amp, d = 0.45, f = 24, t = nat(t0, a)) => "), ("const bump = (t, a, amp, d = 0.22) => ", "const bump = (t0, a, amp, d = 0.22, t = nat(t0, a)) => "))
page("b", "v3-b.html", ["(T) => T", "clock", "(T) => oldTime(clock(T))", "(T) => T - FIX", "(T) => { const f = T - FIX; return f < 1.3 ? f : Math.max(1.3, f - WAIT); }"], "after", R, KI)
s = load("v4-c.html"); m = s.index("expose(tl, TOTAL, (T) => {")
page("c", "v4-c.html", ["(T) => T", "clock", "(T) => T - 14.9"], "film", ("expose(tl, TOTAL, (T) => {", "const film = (T) => {"), ('0);\n});\n</script>', '0);\n};\nexpose(tl, TOTAL, film);\n</script>'),
    ("y = p.y - (1 - f) * 900 - hop;", "y = p.y - (1 - f) * Math.max(900, p.y + 60) - hop, on = f > 0 && p.name !== \"basikal\";"), ("show(p.n, t > p.at - d); show(p.sh, t > p.at - d);", "show(p.n, on); show(p.sh, on);"),
    ("show(q.n, p > 0 && o < 1);", "show(q.n, p > 0 && o < 1); q.n.style.zIndex = 60;"))
page("d", "v3-d.html", ["(T) => T", "clock", "(T) => oldTime(clock(T))"], "film", ("const k = (t, a, b, e = io) => e(clamp((t - a) / (b - a)));", "const LAND = new Set(), k = (t0, a, b, e = io) => { const t = LAND.has(e) || e.lands ? nat(t0, b, false) : nat(t0, a); return e(clamp((t - a) / (b - a))); };"),
    ("const L = (a, b, p) =>", "[io, inn, sine].forEach((e) => LAND.add(e));\nconst L = (a, b, p) =>"), ("const bump = (t, at, d) =>", "const bump = (t0, at, d, t = nat(t0, at)) =>"),
    ('const E = (n) => gsap.parseEase(n);', 'const E = (n) => { const e = gsap.parseEase(n); if (/\\.in(\\(|$)|inOut/.test(n)) e.lands = true; return e; };'))
page("e", "v4-e.html", ["(T) => T", "(T) => T - 7.0"], "film", ("expose(tl, TOTAL, (T) => {", "const film = (T) => {"), ('"power2.in"));\n});\n</script>', '"power2.in"));\n};\nexpose(tl, TOTAL, film);\n</script>'))
page("f", "v4-f.html", ["(T) => T", "(T) => ((T - S) * 1000) / SLOW"], "film", ("expose(tl, 9.4, (T) => {", "const film = (T) => {"), ("const ms = Math.max(0, (T - S) * 1000 / SLOW), r = (d, a) => (ms - a) / d;", "const ms = ((T - S) * 1000) / SLOW, r = (d, a) => (nat(ms, a) - a) / d, up1 = (a) => (nat(T, a) - a) / 0.7;"),
    ("IO((T - UP) / .7)", "IO(up1(UP))"), ("OUT((T - UP - .45) / .7)", "OUT(up1(UP + .45))"), ("OUT((T - UP - .75) / .7)", "OUT(up1(UP + .75))"), ("OUT((T - UP - 1.6) / .7), 60);\n});\n</script>", "OUT(up1(UP + 1.6)), 60);\n};\nexpose(tl, 9.4, film);\n</script>"))
print("pages made")
