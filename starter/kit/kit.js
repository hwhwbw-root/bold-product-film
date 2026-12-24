export const C = { paper: "#faf7f2", ink: "#1c1a17", accent: "#b4441f", muted: "#5f5a52", cream: "#ffe4d7" };
export function el(html, parent, css = "") {
  const t = document.createElement("template");
  t.innerHTML = html.trim();
  const n = t.content.firstElementChild;
  if (css) n.style.cssText += ";" + css;
  parent?.append(n);
  return n;
}
export function rng(seed) {
  return () => { seed = (seed + 0x6d2b79f5) | 0; let t = Math.imul(seed ^ (seed >>> 15), 1 | seed); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; };
}
export const clamp = (v, a = 0, b = 1) => Math.max(a, Math.min(b, v));
export const ramp = (t, a, b, ease = (p) => p) => ease(clamp((t - a) / (b - a)));
export const kick = (t, at, amount, hz = 3, decay = 7) => (t < at ? 0 : amount * Math.sin((t - at) * hz * 2 * Math.PI) * Math.exp(-(t - at) * decay));
export function expose(duration, draw) {
  window.duration = duration;
  window.seek = (t) => draw(Math.min(t, duration));
  window.seek(0);
  window.ready = true;
}
