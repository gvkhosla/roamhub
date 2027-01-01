// The plugins as the page knows them, for node: from the built pack.js and text.js.
import { readFileSync } from "node:fs"; const out = new URL("../../web/public/", import.meta.url), site = new URL("../../site/", import.meta.url);
let w; export function world() { if (w) return w; globalThis.window = globalThis; globalThis.Event ||= class {}; globalThis.dispatchEvent = () => {};
  for (const f of ["pack.js", "text.js"]) (0, eval)(readFileSync(new URL(f, out), "utf8")); const K = window.PACK, app = readFileSync(new URL("app.js", site), "utf8"), TERR = JSON.parse(app.match(/const TERR = (\[.*?\]);/)[1]);
  const P = K.n.map((name, i) => { const [repo, love, gain] = K.repos[K.r[i]], u = K.u[i], url = u.startsWith("https:") ? u : u[0] === "=" ? "https://github.com/" + u.slice(1) : `https://github.com/${repo}${u ? "/tree/HEAD/" + u : ""}`; return { i, name, desc: window.TEXT.d[i], repo, url, key: url.replace(/^https:\/\/[^/]+\//, "").replace("/tree/HEAD", ""), maker: repo.split("/")[0], t: K.t[i], g: K.groups[K.t[i]], idea: K.i[i], love, gain, found: K.found[K.f[i]] }; });
  return w = { P, TERR, IDEAS: K.ideas }; }
