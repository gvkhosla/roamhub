#!/bin/bash
# Puts the clock on Cloudflare. Asks for the GitHub key (typed unseen, never written down) and looks at it first: it must start updates of this one project, and see no other private one. Then it signs in to Cloudflare and hands the key over there.
set -euo pipefail; cd "$(dirname "$0")"; export WRANGLER_HIDE_BANNER=true; R=gvkhosla/roamhub
ask() { printf 'header = "Authorization: Bearer %s"\n' "$KEY" | curl -sS -K - -H "Accept: application/vnd.github+json" "$@"; } # the key goes in by stdin, so no other program sees it
check() {
  [ "$(ask -o /dev/null -w '%{http_code}' "https://api.github.com/repos/$R/actions/workflows/update.yml")" = 200 ] || { echo "This key does not open $R. Choose that project, and Actions: Read and write."; return 1; }
  others=$(ask "https://api.github.com/user/repos?visibility=private&per_page=100" | python3 -c "import json,sys; d=json.load(sys.stdin); print(sum(r['full_name'].lower()!='$R' for r in d) if isinstance(d,list) else 0)")
  [ "$others" = 0 ] || { echo "This key also opens $others other private projects. Delete it on GitHub and make one with 'Only select repositories'."; return 1; }
}
if [ "${1:-}" = check ]; then IFS= read -r KEY; check && echo "The key is right."; exit; fi
echo "Step 1 of 2. Paste the GitHub key (it stays invisible) and press Enter."
while :; do IFS= read -rs KEY; echo; check && break; echo; echo "Nothing was sent. Paste another key and press Enter, or close this window."; done
echo "The key is right: this one project only."; echo
echo "Step 2 of 2. Cloudflare. If your browser opens, press Allow."
npx --yes wrangler@4 whoami 2>&1 | grep -qi "not logged in\|expired\|not authenticated" && npx --yes wrangler@4 login
npx --yes wrangler@4 deploy --config wrangler.toml
printf '%s' "$KEY" | npx --yes wrangler@4 secret put GITHUB_TOKEN --config wrangler.toml; unset KEY
echo; echo "Done. You can close this window."
