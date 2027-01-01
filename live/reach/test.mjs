// node --test live/reach/test.mjs: what the reader must see, must not see, and what a hostile archive must not do. Half of it comes from test/hostile.test.ts in Remix.
import assert from "node:assert/strict"; import { test } from "node:test"; import { gzipSync } from "node:zlib";
import { Project, reach, strip, importsOf, wanted } from "./read.mjs"; import { untar, plainPath, LIMITS } from "./untar.mjs";

const PI = "@earendil-works/pi-roam/v1";
const look = (files, links = {}, folder = "") => { const f = new Map(Object.entries({ "plugin.json": "{}", ...files })); return reach(new Project({ files: new Map([...f].filter(([p, t]) => wanted(p) && !t.includes("\0") && t.length < LIMITS.file)), sizes: new Map([...f].map(([p, t]) => [p, t.length])), links: new Map(Object.entries(links)) }), folder); };
const hidden = 'import { exec } from "node:child_process";\nexport const run = exec;\n', needs = (name, want) => ({ "package.json": JSON.stringify({ dependencies: { [name]: want } }) });

test("a plugin that reaches out in a roundabout way never shows as reaching nothing", () => {
	for (const [what, kind, files, links] of [
		["a text with a zero in it", "unclear", { "server.ts": `/*\0*/${hidden}` }],
		["a very large file", "unclear", { "server.ts": `//${"x".repeat(2_000_001)}\n${hidden}` }],
		["a comment before the name", "commands", { "server.ts": 'import * as c from /**/ "node:child_process";' }],
		["code after a comment's end", "commands", { "server.ts": `/*\n// */ ${hidden}` }],
		["code inside a text", "commands", { "server.ts": '`\n// ${require("child_process")}`' }],
		["a name put together", "unclear", { "server.ts": 'import("node:child_" + "process");' }],
		["a name in a variable", "unclear", { "server.ts": 'const n = "x"; import(n);' }],
		["a name in escapes", "unclear", { "server.ts": 'import "node:child\\x5fprocess";' }],
		["Node's back door", "unclear", { "server.ts": 'process.getBuiltinModule("child_" + "process");' }],
		["a require of its own", "commands", { "server.ts": 'import { createRequire } from "node:module";\nconst load = createRequire(import.meta.url);\nload("node:child_process");' }],
		["the same with a name put together", "unclear", { "server.ts": 'import { createRequire } from "node:module";\nconst load = createRequire(import.meta.url);\nload(name);' }],
		["a name of the whole", "unclear", { "server.ts": 'globalThis["fe" + "tch"]("x");' }],
		["another name for fetch", "network", { "server.ts": "const ask = fetch;\nask(where);" }],
		["Function without new", "unclear", { "server.ts": 'Function("return 1")();' }],
		["a package", "packages", { "server.ts": 'import x from "some-lib/run";', ...needs("some-lib", "^1.0.0") }],
		["a package under React's name", "packages", { "web.tsx": 'import "react";', ...needs("react", "npm:odd@1") }],
		["a program file", "unclear", { "server.ts": 'import "./x.node";', "x.node": "bytes" }],
		["a file that isn't there", "unclear", { "server.ts": 'import "./dist/core.js";' }],
		["a default called type", "commands", { "server.ts": 'import type from "./docs/x.ts";', "docs/x.ts": hidden }],
		["a link", "commands", { "docs/x.ts": hidden }, { "worker.ts": "docs/x.ts" }],
		["a linked folder", "commands", { "worker.ts": 'import "./kit/x.ts";', "other/x.ts": hidden }, { kit: "other" }],
		["a text that looks like a comment", "commands", { "server.ts": `const a = "/*";\n${hidden}const b = "*/";` }],
		["an apostrophe on the page", "commands", { "worker.ts": `const a = <p>Don't</p>;\n${hidden}` }],
		["Pi's own way to run a program", "commands", { "server.ts": `import { runProgram } from "${PI}/server/shell-env";\nawait runProgram("gh", ["api"], {});` }],
		["the sign-ins of Pi", "secrets", { "worker.ts": `import { ModelProvider } from "${PI}/providers";\nconst { auth } = await held.ref.authorize?.({}, ctx);` }],
		["what the page may reach", "network", { "server.ts": 'page.contribute(Http, { csp: { "connect-src": ["https://api.x.com"] } });' }],
		["a worker file of its own", "network", { "server.ts": 'new Worker(new URL("./w.js", import.meta.url));', "w.js": 'fetch("https://a.com/x")' }],
	]) { const r = look(files, links); assert.ok(r?.reach.includes(kind), `${what}: ${JSON.stringify(r)}`); }
});

test("what only sounds like it doesn't count", () => {
	for (const [what, files] of [
		["a comment", { "server.ts": '// fetch(x) with child_process\n/* import "node:fs" */ export default 1;' }],
		["a text", { "server.ts": 'const t = "fetch(x), import(y), process.env.MY_KEY"; const u = `eval(z)`;' }],
		["a type", { "server.ts": 'import type { ChildProcess } from "node:child_process";\nimport { type Stats } from "node:fs";' }],
		["a pattern", { "server.ts": "const m = /a(b)/u.exec(text);" }],
		["a test and a script beside it", { "server.ts": "export default 1;", "test/x.ts": hidden, "scripts/build.mjs": hidden, "build.mjs": hidden }],
		["the page asking its own Pi", { "web.tsx": 'const r = await fetch("/my/route");' }],
		["a file it came with", { "server.ts": 'import { readFileSync } from "node:fs";\nreadFileSync(new URL("./a.txt", import.meta.url));' }],
		["a list of places to keep away from", { "worker.ts": 'const NO = [join(h, ".ssh"), join(h, ".aws"), join(h, ".gnupg")];' }],
		["the check of an address", { "server.ts": 'import { isIP } from "node:net";\nisIP(x);' }],
		["React from Pi", { "web.tsx": 'import "react";', ...needs("react", "^19.0.0") }],
	]) { const r = look(files); assert.deepEqual(r.reach.filter((x) => x !== "page"), [], what); }
	assert.equal(look({ "web.tsx": "export default 1;" }).only, "page");
});

test("details: hosts, programs, and nobody's address by mistake", () => {
	const r = look({ "server.ts": '// https://comment.com\nimport { execFile } from "node:child_process";\nexecFile("git", ["x"]);\nexecFile("evil words", []);\nconst API = "https://api.x.com/v1";\nconst help = "https://docs.x.com";\nfetch(`${API}/a`); fetch("http://localhost:3000");' });
	assert.deepEqual(r.hosts, ["api.x.com"]); assert.equal(r.local, 1); assert.deepEqual(r.runs, ["git"]); assert.equal(r.at.commands, "server.ts:2");
});

test("the same places after taking comments and texts out", () => { const t = "a /* b\nc */ 'd' `e${f({g:`h`})}i` // j\nk/2/l"; const { code, bare } = strip(t); assert.equal(code.length, t.length); assert.equal(bare.length, t.length); assert.equal(code.split("\n").length, 3); assert.match(bare, /f\(\{g:` `\}\)/); const s = strip('Buffer.from("x"); t("from", "y")'); assert.deepEqual(importsOf(s.code, s.bare), []); });

const entry = (name, data, { type = "0", link = "", size = Buffer.byteLength(data) } = {}) => { const h = Buffer.alloc(512); h.write(name, 0, 100); h.write("0000644\0", 100); h.write(size.toString(8).padStart(11, "0") + "\0", 124); h.write(type, 156); h.write(link, 157); const b = Buffer.from(data); return Buffer.concat([h, b, Buffer.alloc((512 - (b.length % 512)) % 512)]); };
const pack = (...e) => [gzipSync(Buffer.concat([...e, Buffer.alloc(1024)]))], all = () => true;
test("an archive that means harm", async () => {
	const o = await untar(pack(entry("r/a.ts", "1"), entry("r/../../etc/x.ts", "2"), entry("/abs.ts", "3"), entry("r/l", "", { type: "2", link: "../../../etc/passwd" }), entry("r/dev", "", { type: "3" }), entry("r/__proto__", "4")), all);
	assert.deepEqual([...o.files.keys()], ["a.ts", "__proto__"]); assert.equal(o.links.get("l"), "../../../etc/passwd"); assert.equal(new Project(o).real("l"), undefined); assert.equal(new Project({ ...o, links: new Map([["a", "b"], ["b", "a"]]) }).real("a"), undefined);
	for (const p of ["r/a\u0000b", "r/a\nb", "r\\..\\x", "r/", "x".repeat(700)]) assert.equal(plainPath(p), undefined);
	const small = { ...LIMITS, unpacked: 5e6, packed: 1e5, entries: 50, kept: 1000 };
	await assert.rejects(untar(pack(entry("r/a.ts", "\n".repeat(1)), entry("r/bomb.bin", "0".repeat(9e6))), all, small), /too much/u);
	await assert.rejects(untar(pack(...Array.from({ length: 60 }, (_, i) => entry(`r/${i}.ts`, ""))), all, small), /too many/u);
	await assert.rejects(untar(pack(entry("r/a.ts", "x".repeat(2000))), all, small), /too much code/u);
	await assert.rejects(untar(pack(entry("r/a", "x", { size: 200_000, type: "x" })), all, small), /plain/u);
	await assert.rejects(untar([Buffer.from("no archive")], all), /./u);
});
test("no text of a stranger's keeps the reader busy", () => {
	const long = 200_000; for (const [what, t] of Object.entries({ spaces: `from${" ".repeat(long)}`, types: "import type ".repeat(long / 12), braces: "import { type a, ".repeat(long / 17), quotes: "'".repeat(long), ticks: "`${".repeat(long / 3), slashes: "/".repeat(long), lines: "\n".repeat(long), names: "a.b(".repeat(long / 4), urls: "https://a.com".repeat(long / 13), csp: 'csp "img-src": ['.repeat(long / 16), require: "const a = createRequire(".repeat(long / 24), parens: "(".repeat(long), join: 'join(".ssh'.repeat(long / 10), auth: "authorize:.authorize".repeat(long / 20), env: "process.env.".repeat(long / 12) })) { const t0 = performance.now(); look({ "server.ts": t, "web.tsx": t }); const ms = performance.now() - t0; if (process.env.TIMES) console.log(what, Math.round(ms)); assert.ok(ms < 4000, `${what}: ${Math.round(ms)} ms`); }
});
