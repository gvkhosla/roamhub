// One small island for each collection: a block for each of its plugins in the colour of its kind, on a bit of green land. By day and by night. node live/islets.mjs <folder with collections/> < [{slug, n, blocks:[[seed, colour, height]]}]
// Heights come in three steps, so that the pictures change only when a plugin has really grown.
import { readFileSync, writeFileSync } from "node:fs"; import { deflateSync, crc32 } from "node:zlib";
globalThis.window = globalThis; globalThis.ImageData = class { constructor(w, h) { this.data = new Uint8ClampedArray(w * h * 4); } };
const site = new URL("../site/", import.meta.url); (0, eval)(readFileSync(new URL("island.js", site), "utf8"));
const COLORS = [...JSON.parse(readFileSync(new URL("app.js", site), "utf8").match(/const COLORS = (\[.*?\]);/)[1].replaceAll("'", '"')), "#9ccfae"], LAND = COLORS.length - 1, out = process.argv[2], sizes = {};
const png = (w, h, x0, y0, px, W) => { const pal = new Map(), idx = Buffer.alloc((w + 1) * h); for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) { let c = px[(y + y0) * W + x + x0]; if (!pal.has(c)) { if (pal.size > 255) c = pal.keys().next().value; else pal.set(c, pal.size); } idx[y * (w + 1) + 1 + x] = pal.get(c); }
  const chunk = (t, d) => { const b = Buffer.concat([Buffer.from(t), d]), o = Buffer.alloc(b.length + 8); o.writeUInt32BE(d.length); b.copy(o, 4); o.writeUInt32BE(crc32(b), b.length + 4); return o; }, head = Buffer.alloc(13); head.writeUInt32BE(w); head.writeUInt32BE(h, 4); head.set([8, 3, 0, 0, 0], 8); const c = [...pal.keys()];
  return Buffer.concat([Buffer.from([137, 80, 78, 71, 13, 10, 26, 10]), chunk("IHDR", head), chunk("PLTE", Buffer.from(c.flatMap((v) => [v & 255, (v >> 8) & 255, (v >> 16) & 255]))), chunk("tRNS", Buffer.from(c.map((v) => v >>> 24))), chunk("IDAT", deflateSync(idx, { level: 9 })), chunk("IEND", Buffer.alloc(0))]); };
for (const { slug, n, blocks } of JSON.parse(readFileSync(0, "utf8"))) {
  const list = [...blocks.map(([i, g, tall]) => ({ i, g, tall })), ...Array.from({ length: 13 + (n % 4) }, (_, k) => ({ i: n * 7 + k, g: LAND, tall: 0 }))].map((p) => ({ ...p, t: n % 26, lx: 0, ly: 0 }));
  const I = window.Island(list, COLORS); I.plain = true; I.layout(1); I.boats = []; let box;
  for (const night of [false, true]) { I.tones(night); I.step(null, Infinity, 1); I.draw();
    if (!box) { let a = I.w, b = I.h, c = 0, d = 0; I.buf.forEach((v, k) => { if (v) { const x = k % I.w, y = (k / I.w) | 0; a = Math.min(a, x); b = Math.min(b, y); c = Math.max(c, x); d = Math.max(d, y); } }); box = [c - a + 1, d - b + 1, a, b]; sizes[slug] = box.slice(0, 2); }
    writeFileSync(`${out}/collections/${slug}-${night ? "night" : "day"}.png`, png(...box, I.buf, I.w)); } }
console.log(JSON.stringify(sizes));
