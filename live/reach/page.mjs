// The part the page loads when it is needed: touch.js, what each plugin can touch in the order of pack.js, with the code that shows it (site/touch.js).
// node live/reach/page.mjs <folder with pack.js and reach.json>
import { existsSync, readFileSync, writeFileSync } from "node:fs";
const out = process.argv[2]; globalThis.window = globalThis; (0, eval)(readFileSync(`${out}/pack.js`, "utf8"));
const K = window.PACK, P = existsSync(`${out}/reach.json`) ? JSON.parse(readFileSync(`${out}/reach.json`, "utf8")).plugins : {};
const table = () => { const m = new Map(), l = []; return { l, add: (k) => { const s = JSON.stringify(k); if (!m.has(s)) { m.set(s, l.length); l.push(k); } return m.get(s); } }; }, said = table(), gap = table(), day = table();
const list = K.n.map((_, i) => { const u = K.u[i], repo = K.repos[K.r[i]][0], url = u.startsWith("https:") ? u : u[0] === "=" ? `https://github.com/${u.slice(1)}` : `https://github.com/${repo}${u ? `/tree/HEAD/${u}` : ""}`, p = P[url.replace(/^https:\/\/[^/]+\//, "").replace("/tree/HEAD", "")];
	return p ? [day.add(p.read), p.older ? 1 : 0, p.gap ? gap.add(p.gap) + 1 : 0, ...p.says.flatMap(([sign, what, more]) => [said.add([sign, what]), more ?? 0])] : 0; });
writeFileSync(`${out}/touch.js`, `window.TOUCH=${JSON.stringify({ said: said.l, gap: gap.l, day: day.l, list })};\n${readFileSync(new URL("../../site/touch.js", import.meta.url), "utf8")}`);
console.log(`touch.js: ${list.filter(Boolean).length} of ${list.length} plugins`);
