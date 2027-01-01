// What the page loads instead of data.js and live.js (those stay published: the Remix plugin reads them): only what it shows, in columns, with the places of the islands worked out. Also draws the archipelago lying flat, which is there before any script runs. node live/pack.mjs <folder to write to>
import { existsSync, readFileSync, writeFileSync } from "node:fs"; import { deflateSync, crc32 } from "node:zlib";
const out = process.argv[2], site = new URL("../site/", import.meta.url), read = (f) => readFileSync(new URL(f, site), "utf8");
globalThis.window = globalThis; globalThis.ImageData = class { constructor(w, h) { this.data = new Uint8ClampedArray(w * h * 4); } };
for (const f of ["data.js", "island.js"]) (0, eval)(read(f));
window.LIVE = (s => JSON.parse(s.slice(s.indexOf("{"), s.lastIndexOf("}") + 1)))(read("live.js")); // run.py fetches this one from the site: it is read, never run
const app = read("app.js"), COLORS = JSON.parse(app.match(/const COLORS = (\[.*?\]);/)[1].replaceAll("'", '"')), L = window.LIVE, S = L.stars.repos;
// makers: what they mended themselves, their line and the kind (merge.py)
const group = new Map(window.PLUGINS.map((r) => [r[5], r[6]])); for (const r of [...window.PLUGINS, ...L.new]) { const m = L.mended?.[r[3].replace(/^https:\/\/[^/]+\//, "").replace("/tree/HEAD", "").toLowerCase()]; if (m) { r[1] = m.about ?? r[1]; if (m.t !== undefined) { r[5] = m.t; r[6] = group.get(m.t); } } }
const rows = [...window.PLUGINS.map((r, i) => L.pos[i] && { r, at: L.pos[i], f: "", w: i }), ...L.new.map((r, n) => ({ r: [r[0], r[1], r[2], r[3], r[4], r[5], r[6], 0, 0, 0, 0, 0, r[10] ?? -1], at: [r[7], r[8]], f: r[9], w: window.PLUGINS.length + n }))].filter((x) => x && x.r);
const table = () => { const m = new Map(), l = []; return { l, add: (k, v = k) => { if (!m.has(k)) { m.set(k, l.length); l.push(v); } return m.get(k); } }; }, repos = table(), lic = table(), days = table(), many = new Map(), groups = [];
for (const { r } of rows) { many.set(r[2].toLowerCase(), (many.get(r[2].toLowerCase()) || 0) + 1); groups[r[5]] = r[6]; }
const K = { at: L.updated, roam: L.roam, days: L.days, npm: L.npm, posts: L.posts, ideas: window.IDEAS, groups, n: [], d: [], r: [], u: [], l: [], t: [], i: [], f: [], pic: [], ready: "", tried: "" };
rows.forEach(({ r, f, w }) => { const s = S[r[2].toLowerCase()] || [0, 0, "", "", ""], love = s[2] >= L.stars.since ? s[0] : 0, base = r[3].startsWith("https:") ? "" : r[2], key = r[3].replace(/^https:\/\/[^/]+\//, "").replace("/tree/HEAD", "").toLowerCase(), pic = L.pics?.[key] || "";
  K.n.push(r[0]); K.d.push(r[1]); K.r.push(repos.add(r[2], [r[2], love, love ? s[1] : 0, s[3] || "", s[4] || ""])); K.u.push(!base ? r[3] : r[3].startsWith(r[2] + "/tree/HEAD/") ? r[3].slice(r[2].length + 11) : r[3] === r[2] ? "" : "=" + r[3]);
  K.l.push(lic.add(r[4])); K.t.push(r[5]); K.i.push(r[12]); K.f.push(days.add(f)); const raw = `https://raw.githubusercontent.com/${r[2]}/HEAD/`; K.pic.push(pic.startsWith(raw) ? "~" + pic.slice(raw.length) : pic); K.ready += L.ready[w] || "0"; K.tried += L.tried[w] || "-"; });
K.votes = []; const place = new Map();
rows.forEach(({ r }, i) => { const key = r[3].replace(/^https:\/\/[^/]+\//, "").replace("/tree/HEAD", "").toLowerCase(), v = L.votes?.[key]; place.set(key, i); if (v) K.votes.push([i, ...v]); });
K.won = (L.won || []).filter((w) => place.has(w[1])).map((w) => [w[0], place.get(w[1]), w[2]]).reverse();
// search: projects that may have a Trending card, and what was taken off the list (live/guard.py).
const at = new Map(repos.l.map((r, i) => [r[0].toLowerCase(), i])); K.cards = L.cards?.map((r) => at.get(r)).filter((i) => i !== undefined); K.off = L.off?.length ? L.off : undefined;
K.repos = repos.l; K.lic = lic.l; K.found = days.l;
const made = (x) => S[x.r[2].toLowerCase()]?.[2] || ""; K.new = rows.map((x, i) => [x, i]).filter(([x]) => x.f).sort(([a], [b]) => b.f.localeCompare(a.f) || made(b).localeCompare(made(a))).map((x) => x[1]);
// search: Newest stays newest, but within a day those somebody can judge and install come first: a picture, a licence and an install line, and one of each maker before anybody's second.
{ const seen = new Set(), rank = new Map(K.new.map((i) => { const whole = K.pic[i] && lic.l[K.l[i]] !== "no licence" && K.ready[i] === "1", who = days.l[K.f[i]] + repos.l[K.r[i]][0].split("/")[0].toLowerCase(), first = whole && !seen.has(who); if (first) seen.add(who); return [i, first ? 0 : whole ? 1 : 2]; })); K.new.sort((a, b) => days.l[K.f[b]].localeCompare(days.l[K.f[a]]) || rank.get(a) - rank.get(b)); }
// What a plugin can touch (live/reach), one sign each: i stays inside Pi, o does not, large when its project has changed since its code was read, - not read.
const TOUCH = existsSync(new URL("reach.json", site)) ? JSON.parse(read("reach.json")).plugins : {}; K.touch = rows.map(({ r }) => { const p = TOUCH[r[3].replace(/^https:\/\/[^/]+\//, "").replace("/tree/HEAD", "")], c = !p ? "-" : p.says.some((l) => l[0] === "inside") ? "i" : "o"; return p?.older ? c.toUpperCase() : c; }).join("");
const list = rows.map(({ r, at }, i) => { const s = repos.l[K.r[i]]; return { i, t: r[5], g: r[6], lx: at[0], ly: at[1], tall: s[1] / many.get(r[2].toLowerCase()) }; });
// a PNG with few colours
const png = (w, h, px, step = 1) => { const near = (c) => step === 1 || c >>> 24 === 0 ? c : ((255 << 24) | [16, 8, 0].reduce((v, b) => v | (Math.min(255, Math.round(((c >> b) & 255) / step) * step) << b), 0)) >>> 0, pal = new Map(), idx = Buffer.alloc((w + 1) * h); for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) { const c = near(px[y * w + x]); if (!pal.has(c)) pal.set(c, pal.size); idx[y * (w + 1) + 1 + x] = pal.get(c); } if (pal.size > 256) return png(w, h, px, step + 1);
  const chunk = (t, d) => { const b = Buffer.concat([Buffer.from(t), d]), o = Buffer.alloc(b.length + 8); o.writeUInt32BE(d.length); b.copy(o, 4); o.writeUInt32BE(crc32(b), b.length + 4); return o; }, head = Buffer.alloc(13); head.writeUInt32BE(w); head.writeUInt32BE(h, 4); head.set([8, 3, 0, 0, 0], 8); const c = [...pal.keys()];
  return Buffer.concat([Buffer.from([137, 80, 78, 71, 13, 10, 26, 10]), chunk("IHDR", head), chunk("PLTE", Buffer.from(c.flatMap((v) => [v & 255, (v >> 8) & 255, (v >> 16) & 255]))), chunk("tRNS", Buffer.from(c.map((v) => v >>> 24))), chunk("IDAT", deflateSync(idx, { level: 9 })), chunk("IEND", Buffer.alloc(0))]); };
K.isles = {}; const ratio = {};
for (const [name, wide] of [["wide", 1.45], ["tall", 0.42]]) { const I = window.Island(list, COLORS); I.plain = true; I.layout(wide); K.isles[name] = Object.fromEntries(I.kinds.map((k) => [k.t, [k.X, k.Y]])); ratio[name] = [I.w, I.h]; for (const night of [false, true]) { I.tones(night); I.step(new Set(), 1e9); I.draw(); writeFileSync(`${out}/flat-${name}-${night ? "night" : "day"}.png`, png(I.w, I.h, I.buf)); } }
const { d, posts, ...core } = K; writeFileSync(`${out}/pack.js`, "window.PACK=" + JSON.stringify(core) + ";\n");
// The descriptions are two thirds of all: they come second, the islands do not wait for them.
writeFileSync(`${out}/text.js`, "window.TEXT=" + JSON.stringify({ d, posts }) + ";dispatchEvent(new Event(\"text\"));\n"); console.log(JSON.stringify({ n: rows.length, ratio }));
