import { chromium } from "playwright";
import http from "node:http";
import { spawn } from "node:child_process";
import { readFile, writeFile, unlink, mkdir } from "node:fs/promises";
import path from "node:path";
const [page = "parts/a.html", mode = "video", arg = ""] = process.argv.slice(2);
const name = path.basename(page, ".html"), FPS = 30, root = process.cwd();
const types = { ".html": "text/html", ".js": "text/javascript", ".mjs": "text/javascript", ".css": "text/css", ".svg": "image/svg+xml", ".woff2": "font/woff2", ".png": "image/png" };
const srv = http.createServer(async (q, s) => {
  const f = path.join(root, decodeURIComponent(new URL(q.url, "http://x").pathname));
  if (!f.startsWith(root)) return s.writeHead(403).end();
  try { const b = await readFile(f); s.writeHead(200, { "content-type": types[path.extname(f)] ?? "application/octet-stream" }).end(b); } catch { s.writeHead(404).end(); }
}).listen(0, "127.0.0.1");
await new Promise((r) => srv.once("listening", r));
const url = `http://127.0.0.1:${srv.address().port}/${page}`;
await mkdir("out", { recursive: true });
const b = await chromium.launch({ args: [...(process.platform === "win32" ? ["--use-angle=d3d11"] : []), "--enable-gpu", "--ignore-gpu-blocklist", "--disable-gpu-compositing"] });
async function open() {
  const p = await b.newPage({ viewport: { width: 1920, height: 1080 } });
  p.on("pageerror", (e) => console.error("PAGE ERROR", e.message));
  p.on("console", (m) => m.type() === "error" && console.error("CONSOLE", m.text()));
  await p.goto(url);
  await p.waitForFunction(() => window.ready === true, null, { timeout: 30000 });
  return p;
}
const shot = async (p, t, o) => { await p.evaluate((t) => window.seek(t), t); return p.screenshot(o); };
const run = (a) => new Promise((r, j) => spawn("ffmpeg", ["-v", "error", "-y", ...a], { stdio: "inherit" }).on("close", (c) => (c ? j(new Error("ffmpeg")) : r())));
if (mode === "stills") {
  const p = await open();
  for (const t of arg.split(",").map(Number)) await shot(p, t, { path: `out/${name}_${t.toFixed(2)}.png` });
} else {
  const probe = await open(), dur = await probe.evaluate(() => window.duration), n = Math.round(dur * FPS), W = 4;
  const beats = mode === "beats" ? JSON.parse(await readFile(arg, "utf8")).moments : [];
  const src = [0, ...beats.map((q) => q.t), dur], dst = [0, ...beats.map((q) => q.new), dur];
  const at = (x) => { const i = Math.max(1, dst.findIndex((d) => d >= x - 1e-9)); return src[i - 1] + ((x - dst[i - 1]) / (dst[i] - dst[i - 1])) * (src[i] - src[i - 1]); };
  const [from, to] = arg && mode === "video" ? arg.split("-").map((x) => Math.round(Number(x) * FPS)) : [0, n];
  const pages = [probe, ...(await Promise.all(Array.from({ length: W - 1 }, open)))];
  const near = (x) => dst.slice(1, -1).map((d) => Math.round(d * FPS)).sort((l, r) => Math.abs(l - x) - Math.abs(r - x))[0] ?? x;
  const cuts = [...new Set([from, ...Array.from({ length: W - 1 }, (_, i) => near(Math.round(from + ((to - from) * (i + 1)) / W))).filter((c) => c > from && c < to), to])].sort((l, r) => l - r);
  const RUNUP = 45, parts = cuts.slice(1).map((_, w) => `out/${name}.part${w}.mp4`);
  await Promise.all(parts.map(async (part, w) => {
    const f = spawn("ffmpeg", ["-v", "error", "-y", "-f", "image2pipe", "-framerate", String(FPS), "-c:v", "mjpeg", "-i", "-", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "14", part], { stdio: ["pipe", "inherit", "inherit"] });
    for (let i = Math.max(0, cuts[w] - RUNUP); i < cuts[w + 1]; i++) {
      const b2 = await shot(pages[w], at(i / FPS), { type: "jpeg", quality: 100 });
      if (i >= cuts[w] && !f.stdin.write(b2)) await new Promise((r) => f.stdin.once("drain", r));
    }
    f.stdin.end(); await new Promise((r, j) => f.on("close", (c) => (c ? j(new Error("ffmpeg")) : r())));
  }));
  await writeFile(`out/${name}.parts.txt`, parts.map((q) => `file '${path.basename(q)}'`).join("\n"));
  await run(["-f", "concat", "-safe", "0", "-i", `out/${name}.parts.txt`, "-c", "copy", `out/${name}.mp4`]);
  await Promise.all([...parts, `out/${name}.parts.txt`].map((q) => unlink(q)));
  await run(["-i", `out/${name}.mp4`, "-vf", "fps=2,scale=480:-1,tile=6x5", "-frames:v", "1", `out/${name}_sheet.jpg`]);
}
await b.close(); srv.close();
