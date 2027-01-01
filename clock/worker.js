// The clock: GitHub starts timed jobs hours late or not at all, so this Cloudflare Worker starts them on time, at 23 minutes past every hour.
// It holds one key (GITHUB_TOKEN) that can only start jobs of this one project, and has no public address.
export default {
  async scheduled(event, env) {
    const mode = new Date(event.scheduledTime).getUTCHours() % 4 === 1 ? "full" : "numbers"; // 1, 5, 9, 13, 17, 21: new plugins too
    for (let n = 0; ; n++) {
      const r = await fetch("https://api.github.com/repos/gvkhosla/roamhub/actions/workflows/update.yml/dispatches", {
        method: "POST", body: JSON.stringify({ ref: "main", inputs: { mode } }),
        headers: { authorization: `Bearer ${env.GITHUB_TOKEN}`, accept: "application/vnd.github+json", "x-github-api-version": "2022-11-28", "user-agent": "roamhub-clock" },
      });
      if (r.ok) return console.log("started", mode);
      if (n === 2 || r.status < 500) throw new Error(`GitHub said ${r.status} for ${mode}`);
      await new Promise((ok) => setTimeout(ok, 5000));
    }
  },
};
