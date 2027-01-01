// Opens a stranger's archive in memory and keeps only the text files somebody asks for. Nothing of it is ever written to disk, so links, paths
// that lead out of the folder and odd names have nowhere to go; an archive that unpacks to far more than it should is dropped halfway.
import { createGunzip } from "node:zlib";
import { Readable } from "node:stream";

export const LIMITS = { packed: 320e6, unpacked: 900e6, entries: 120_000, file: 2e6, kept: 160e6, ms: 60_000 };
export class TooMuch extends Error {}

const text = (b) => { const end = b.indexOf(0); return b.toString("utf8", 0, end < 0 ? b.length : end); };
/** A tar header's number: octal, or binary for large ones. */
const number = (b) => b[0] & 0x80 ? Number(BigInt.asUintN(63, b.subarray(1).reduce((n, x) => (n << 8n) | BigInt(x), 0n))) : Number.parseInt(text(b).trim() || "0", 8);
/** The path below the archive's own top folder; undefined for one that isn't plain. */
export function plainPath(name) {
	const parts = name.split("/").slice(1).filter((p) => p !== "" && p !== ".");
	return !parts.length || name.startsWith("/") || name.length > 600 || parts.includes("..") || /[\p{Cc}\\]/u.test(name) ? undefined : parts.join("/");
}
/** pax: what stands before an entry when its name is long or not plain ASCII. */
function pax(b) { const o = {}; for (let at = 0; at < b.length; ) { const sp = b.indexOf(32, at), n = Number(b.toString("latin1", at, sp)); if (!(n > sp - at) || at + n > b.length) break; const s = b.toString("utf8", sp + 1, at + n - 1), eq = s.indexOf("="); if (["path", "linkpath", "size", "comment"].includes(s.slice(0, eq))) o[s.slice(0, eq)] = s.slice(eq + 1); at += n; } return o; }

/** body: a web stream or iterable of chunks. wants(path, size, kept): keep its text, when so much is kept already? Answers {files: path to text, sizes: path to bytes, links: path to target, commit}. */
export async function untar(body, wants, limits = LIMITS) {
	const files = new Map(), sizes = new Map(), links = new Map(), until = Date.now() + limits.ms, out = { files, sizes, links, commit: "" };
	let packed = 0, unpacked = 0, entries = 0, kept = 0;
	const source = Readable.from((async function* () { for await (const c of body) { packed += c.length; if (packed > limits.packed) throw new TooMuch("the archive is too large"); yield c; } })());
	const gunzip = createGunzip(); source.on("error", (e) => gunzip.destroy(e)); source.pipe(gunzip);
	let have = Buffer.alloc(0), entry, extra = {}, global = {}, long;
	try {
		for await (const chunk of gunzip) {
			unpacked += chunk.length; if (unpacked > limits.unpacked || Date.now() > until) throw new TooMuch("it unpacks to too much");
			let b = have.length ? Buffer.concat([have, chunk]) : chunk, at = 0;
			for (;;) {
				if (entry) { // the inside of a file
					const take = Math.min(entry.left, b.length - at); if (entry.parts && take) entry.parts.push(Buffer.from(b.subarray(at, at + take))); entry.left -= take; at += take;
					if (entry.left) break;
					const data = entry.parts && Buffer.concat(entry.parts).subarray(0, entry.size);
					if (entry.type === "x") extra = pax(data); else if (entry.type === "g") { global = pax(data); out.commit = /^[\da-f]{40}$/.test(global.comment ?? "") ? global.comment : ""; } else if (entry.type === "L") long = text(data);
					else if (data) { const s = data.toString("utf8"); if (!s.includes("\0")) files.set(entry.path, s); }
					entry = undefined; continue;
				}
				if (b.length - at < 512) break;
				const h = b.subarray(at, at + 512); at += 512; if (h[0] === 0) continue;
				if (++entries > limits.entries) throw new TooMuch("it has too many files");
				const type = String.fromCharCode(h[156] || 48), meta = "xgL".includes(type), prefix = text(h.subarray(345, 500)), size = meta ? number(h.subarray(124, 136)) : Number(extra.size ?? number(h.subarray(124, 136)));
				if (!Number.isSafeInteger(size) || size < 0) throw new TooMuch("it isn't a plain archive");
				const path = plainPath(extra.path ?? long ?? (prefix ? prefix + "/" : "") + text(h.subarray(0, 100)));
				entry = { type, path, size, left: Math.ceil(size / 512) * 512 };
				if (meta) { if (size > 65_536) throw new TooMuch("it isn't a plain archive"); entry.parts = []; }
				else {
					if (path !== undefined && (type === "0" || type === "7")) { sizes.set(path, size); if (size <= limits.file && wants(path, size, kept)) { kept += size; if (kept > limits.kept) throw new TooMuch("it holds too much code"); entry.parts = []; } }
					if (path !== undefined && type === "2") links.set(path, extra.linkpath ?? text(h.subarray(157, 257)));
					extra = {}; long = undefined;
				}
			}
			have = at < b.length ? Buffer.from(b.subarray(at)) : Buffer.alloc(0);
		}
	} finally { source.destroy(); gunzip.destroy(); }
	return out;
}
