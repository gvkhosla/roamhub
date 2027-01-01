#!/bin/bash
# Puts what the updates know into the private project that update.yml has checked out as memory/: every file under live/ and site/ that git leaves out here.
# One commit, replaced each time, so nothing old is kept: posts of people who asked not to be shown are really gone.
set -euo pipefail; cd "$(dirname "$0")/.."
python3 -c "import json;assert len(json.load(open('live/state.json'))['cells'])>1200 and len(json.load(open('live/repos.json')))>900"
find memory -mindepth 1 -maxdepth 1 -not -name .git -exec rm -r {} +
git ls-files --others --ignored --exclude-standard live site | grep -vE '__pycache__|\.tmp$|/(pending|result|feed-pending|feed-answers|body\.next)\.json$|\.DS_Store' | while read -r f; do mkdir -p "memory/$(dirname "$f")"; cp "$f" "memory/$f"; done
cd memory; git add -A; git diff --cached --quiet && exit 0
git -c user.name="RoamHub" -c user.email="noreply@github.com" commit -q --amend --reset-author -m "What the updates know, $(date -u +'%Y-%m-%d %H:%M')"
git push -q --force origin HEAD
