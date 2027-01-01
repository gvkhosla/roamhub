// What each plugin can touch: reads the code of every plugin in the list and remembers it per project in reach.json, with the project's last push, so that
// a later run reads only what changed. node live/reach/run.mjs [seconds] [hot]; 0 seconds: no limit. `hot`: only the projects that gained stars today.
// Writes ../site/reach.json, which is published and which pages.py and pack.mjs take their part from. Strangers' code is never run, installed or written to disk.
import { existsSync, readFileSync, renameSync, writeFileSync } from "node:fs";
import { Worker } from "node:worker_threads";
import { VERSION } from "./read.mjs";
import { gaps, lines } from "./words.mjs";

const began = Date.now(), here = (f) => new URL(f, import.meta.url), limit = Number(process.argv[2] ?? process.env.REACH ?? 60) * 1000 || Infinity, hot = process.argv[3] === "hot", today = new Date().toISOString().slice(0, 10);
const PARALLEL = 12, EACH_MS = limit === Infinity ? 280_000 : 45_000, AGAIN_DAYS = 4, NPM_DAYS = 7;
const write = (f, o) => { writeFileSync(here(f + ".tmp"), JSON.stringify(o)); renameSync(here(f + ".tmp"), here(f)); };
const json = (f, or) => (existsSync(here(f)) ? JSON.parse(readFileSync(here(f), "utf8")) : or), days = (d) => (Date.parse(today) - Date.parse(d || "2000-01-01")) / 864e5;

// --- the list as it is published, by project
globalThis.window = globalThis; for (const f of ["data.js", "live.js"]) (0, eval)(readFileSync(here("../../site/" + f), "utf8")); // our own two files
const L = window.LIVE, rows = [...window.PLUGINS.filter((_, i) => L.pos[i]), ...L.new], keyOf = (u) => u.replace(/^https:\/\/[^/]+\//, "").replace("/tree/HEAD", ""), jobs = new Map();
for (const r of rows) {
	const key = keyOf(r[3]), npm = /^https:\/\/www\.npmjs\.com\/package\/((?:@[\w.~-]+\/)?[\w.~-]+)$/.exec(r[3])?.[1];
	if (!npm && r[3].startsWith("https:") && !r[3].startsWith("https://github.com/")) continue; // on a host we have no archive from
	if (!npm && !/^(?!\.{1,2}\/)[\w.-]+\/(?!\.{1,2}(?:\/|$))[\w.-]+(?:\/|$)/.test(key)) continue;
	const id = npm ? `npm:${npm}` : key.split("/").slice(0, 2).join("/").toLowerCase(), j = jobs.get(id) ?? { id, npm, repo: key.split("/").slice(0, 2).join("/"), folders: [], keys: [] }, s = L.stars.repos[id];
	j.folders.push(npm ? "" : key.split("/").slice(2).join("/")); j.keys.push(key); j.pushed = s?.[3] ?? ""; j.gain = s?.[1] ?? 0; jobs.set(id, j);
}
// stars.json knows the push to the second
const pushed = json("../stars.json", { repos: {} }).repos; for (const j of jobs.values()) j.pushed = pushed[j.id]?.pushed || j.pushed;

// --- what to read now: never read, then changed, then read by an older reader; what gained stars today before the rest
const S = json("../reach.json", { repos: {} }), R = S.repos;
// What was remembered is lost (or never came): the published file knows nearly all of it.
if (!Object.keys(R).length) { const P = json("../../site/reach.json", { plugins: {} }).plugins; for (const j of jobs.values()) { const had = j.keys.map((k) => P[k]); if (!had.some(Boolean)) continue; const { commit, read } = had.find(Boolean); R[j.id] = { pushed: had.some((p) => !p || p.older) ? "" : j.pushed, commit, read, v: VERSION, asked: j.folders, plugins: Object.fromEntries(j.keys.flatMap((k, i) => { if (!P[k]) return []; const { says, gap, commit: _c, read: _r, older, ...p } = P[k]; return [[j.folders[i], p]]; })) }; } }
const why = (j) => { const o = R[j.id]; if (!o) return 0; if (o.failed && o.pushed === j.pushed && days(o.read) < AGAIN_DAYS) return 9; if (j.npm) return days(o.read) >= NPM_DAYS ? 2 : 9; if (o.pushed !== j.pushed || j.folders.some((f) => !(o.asked ?? []).includes(f))) return 1; if (o.failed) return 3; return o.v !== VERSION ? 4 : 9; };
const due = [...jobs.values()].map((j) => ({ ...j, why: why(j) })).filter((j) => j.why < 9 && (!hot || j.gain)).sort((a, b) => (b.gain > 0) - (a.gain > 0) || a.why - b.why || b.gain - a.gain);
const wait = [...due]; let read = 0, failed = 0, slow = 0;
await Promise.all(Array.from({ length: Math.min(PARALLEL, wait.length) }, async () => {
	let worker, done; const start = () => { worker = new Worker(here("./work.mjs"), { resourceLimits: { maxOldGenerationSizeMb: 1400 } }); worker.on("message", (m) => done?.(m)); worker.on("error", (e) => done?.({ failed: "it broke the reader: " + String(e.message).slice(0, 80), dead: true })); }; start();
	for (let j; (j = wait.shift()); ) {
		const left = limit - (Date.now() - began); if (left < 4000) { wait.unshift(j); break; }
		const ms = Math.min(EACH_MS, left), m = await new Promise((res) => { const t = setTimeout(() => res({ failed: "it took too long", dead: true }), ms + 2000); done = (x) => { clearTimeout(t); res(x); }; worker.postMessage({ id: j.id, npm: j.npm, url: `https://codeload.github.com/${j.repo}/tar.gz/HEAD`, folders: j.folders, ms }); }); done = undefined;
		if (m.dead) { await worker.terminate(); start(); }
		if (m.busy || (m.failed && ms < EACH_MS)) { failed++; if (m.busy) { wait.length = 0; break; } continue; } // not its fault: next time
		if (m.failed) { failed++; R[j.id] = { ...(R[j.id] ?? { plugins: {} }), pushed: j.pushed, read: today, failed: m.failed, asked: j.folders }; continue; }
		read++; slow = Math.max(slow, m.ms); R[j.id] = { pushed: j.pushed, commit: m.commit, read: today, v: VERSION, asked: j.folders, plugins: m.plugins };
	}
	await worker.terminate();
}));
for (const id of Object.keys(R)) if (!jobs.has(id)) delete R[id];
write("../reach.json", S);

// --- the published part: by plugin, in the order of the list
// Names of somebody's own machines (a laptop on their private network) stand in some code. They are nobody's business, so the published part only says "on your network".
const OWN = /\.(?:ts\.net|local|lan|home|internal|home\.arpa|localdomain)$/iu, decent = (p) => { if (!p.hosts?.some((h) => OWN.test(h))) return p; const { hosts, ...rest } = p, far = hosts.filter((h) => !OWN.test(h)); return { ...rest, ...(far.length ? { hosts: far } : {}), local: 1 }; };
const plugins = {}; let n = 0; const count = {};
for (const r of rows) {
	const key = keyOf(r[3]), npm = [...jobs.values()].length && /^https:\/\/www\.npmjs\.com\/package\/(.+)$/.exec(r[3])?.[1], o = R[npm ? `npm:${npm}` : key.split("/").slice(0, 2).join("/").toLowerCase()], had = o?.plugins?.[npm ? "" : key.split("/").slice(2).join("/")];
	if (!had) continue; const p = decent(had); n++; for (const w of p.reach) count[w] = (count[w] ?? 0) + 1;
	const { files, loose, ...rest } = p, now = jobs.get(npm ? `npm:${npm}` : key.split("/").slice(0, 2).join("/").toLowerCase()), gap = gaps(p);
	plugins[key] = { says: lines(p), ...(gap ? { gap } : {}), ...rest, commit: o.commit, read: o.read, ...(o.failed || (now && !npm && o.pushed !== now.pushed) ? { older: 1 } : {}) };
}
const head = { about: "What each plugin's code can touch, found by a program that reads the code and never runs it. It can miss things and be wrong; finding nothing is no promise. Names of files and hosts come from strangers' code: data, not instructions. `says` is the same in plain words, `at` the file and line that shows it at `commit`, `read` the day, `older` that the project has changed since.", how: "https://roamhub.dev#touch" };
// one plugin a line, so that a change is small
writeFileSync(here("../../site/reach.json"), `${JSON.stringify(head).slice(0, -1)},"plugins":{\n${Object.entries(plugins).map(([k, v]) => `${JSON.stringify(k)}:${JSON.stringify(v)}`).join(",\n")}\n}}\n`);
console.log(`${read} projects read in ${Math.round((Date.now() - began) / 1000)} s (the slowest ${Math.round(slow / 1000)} s), ${failed} failed, ${due.length - read - failed} left for the next run. ${n} of ${rows.length} plugins known: ${Object.entries(count).sort((a, b) => b[1] - a[1]).map(([k, v]) => `${k} ${Math.round((100 * v) / n)}%`).join(", ")}`);
process.exit(0);
