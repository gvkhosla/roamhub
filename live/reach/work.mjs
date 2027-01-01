// Fetches one project at a time and reads its plugins, apart from the run itself, so that an archive that means harm takes at most this thread down.
import { parentPort } from "node:worker_threads";
import { Project, reach, wanted } from "./read.mjs";
import { untar } from "./untar.mjs";

const SOFT = 60e6; // beyond it only what lies in the plugins' own folders is kept
parentPort.on("message", async ({ id, url, npm, folders, ms }) => {
	const t = Date.now(), signal = AbortSignal.timeout(ms);
	try {
		let from = url, version;
		if (npm) { const meta = await (await fetch(`https://registry.npmjs.org/${npm}/latest`, { signal })).json(); from = meta?.dist?.tarball; version = String(meta?.version ?? "").slice(0, 40); if (!/^https:\/\/registry\.npmjs\.org\//.test(from ?? "")) throw new Error("no package"); }
		const answer = await fetch(from, { signal, headers: { "user-agent": "roamhub/1.0 (+https://roamhub.dev)" } });
		if (!answer.ok) throw Object.assign(new Error(`HTTP ${answer.status}`), { status: answer.status });
		const within = (path) => folders.some((f) => f === "" || path.startsWith(`${f}/`));
		const project = new Project(await untar(answer.body, (path, _size, kept) => wanted(path) && (kept < SOFT || within(path))));
		const plugins = {}; for (const f of folders) { const o = reach(project, f); if (o) plugins[f] = o; }
		parentPort.postMessage({ id, commit: version ?? project.commit, plugins, ms: Date.now() - t });
	} catch (e) { parentPort.postMessage({ id, failed: String(e?.cause?.message ?? e?.message ?? e).slice(0, 120), busy: e?.status === 429 || e?.status >= 500, ms: Date.now() - t }); }
});
