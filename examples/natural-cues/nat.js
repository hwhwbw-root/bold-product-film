const PLAN = await (await fetch("/film/v7/time.json")).json(), K = PLAN.knots;
const look = (v, i, o) => { let a = 0, b = K.length - 1; while (b - a > 1) { const m = (a + b) >> 1; K[m][i] <= v ? (a = m) : (b = m); } return K[a][o] + ((v - K[a][i]) * (K[b][o] - K[a][o])) / (K[b][i] - K[a][i]); };
export const toSrc = (G) => look(G, 1, 0), toNew = (s) => look(s, 0, 1);
let spaces = [], now = [], G = 0, off = 0, len = 0;
const STEP = 1 / 240;
export function setup(part, list) {
  off = PLAN.off[part]; len = PLAN.fr[part] / 30;
  spaces = list.map((X) => { const v = []; for (let T = -1; T <= len + 1; T += STEP) v.push(X(T)); return { X, v, hit: new Map() }; });
}
function inverse(s, a, last) {
  const key = a + (last ? "L" : "F"); if (s.hit.has(key)) return s.hit.get(key);
  const v = s.v; let r = null;
  if (a > v[0] && a < v[v.length - 1]) {
    let lo = 0, hi = v.length - 1;
    while (hi - lo > 1) { const m = (lo + hi) >> 1; (last ? v[m] <= a + 1e-9 : v[m] < a - 1e-9) ? (lo = m) : (hi = m); }
    const d = v[hi] - v[lo]; r = -1 + STEP * (lo + (d > 1e-9 ? Math.max(0, Math.min(1, (a - v[lo]) / d)) : last ? 1 : 0));
  }
  s.hit.set(key, r); return r;
}
export function nat(x, a, last = true) {
  for (let i = 0; i < now.length; i++) if (now[i] === x) {
    const s = spaces[i], t = inverse(s, a, last); if (t === null) return x;
    return s.X(t + G - toNew(t + off));
  }
  return x;
}
const landing = (e) => typeof e === "string" && (/\.in(\(|$)/.test(e) || /inOut/.test(e));
export const natRamp = (t, a, b, e, hit) => (hit !== undefined ? nat(t, hit, false) : e === "land" || landing(e) ? nat(t, b, false) : nat(t, a));
export function drive(after) {
  window.seekNew = (g) => { G = g; const T = Math.max(0, Math.min(len, toSrc(g) - off)); now = spaces.map((s) => s.X(T)); after(T); };
  window.plain = (T) => { now = []; after(T); };
}
