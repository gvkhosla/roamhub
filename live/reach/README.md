# What each plugin can touch

`node live/reach/run.mjs [seconds] [hot]` reads the code of every plugin in the list without running it. 0 seconds: no limit. `hot`: only projects that gained stars today. `node --test live/reach/test.mjs` tests it. Plain Node 20 or newer, no packages.

- `read.mjs` is the reader. It grew out of the one in Remix, a Pi Roam plugin by Geet Khosla (MIT). It starts at the files Pi Roam loads (`server`, `worker`, `web`) and follows what they import instead of taking the whole folder. It tells code from comments and texts; it knows that Pi's page lets a plugin reach another address only when its server part lists it (`csp`); it knows Pi's own ways to run a program, open files, read and write chats, and use the AI accounts signed in to in Pi. **Raise `VERSION` when the signs change**: everything is then read again, a part with every run.
- `untar.mjs` opens the archive in memory and keeps only code and package files. Nothing of a stranger's is written to disk, run or installed. Limits: 320 MB packed, 900 MB unpacked, 120,000 entries, 2 MB a file, 160 MB of code, time. `work.mjs` does one project in a thread that is stopped when it takes too long.
- `words.mjs` turns the findings into the lines people read: the only place for these words.
- `page.mjs` writes `touch.js` for the page (facts plus `site/touch.js`), called by `web.py`.

## Files
- `live/reach.json` (state, not in git): by project `pushed` (the push it was read at, as in stars.json), `commit`, `read` (day), `v`, `plugins` by folder, and `failed` with the reason. A project's present code was read when `v` is there, `failed` is not, and `pushed` equals `stars.json`'s. Lost? It is rebuilt from the published file.
- `site/reach.json` (published): by plugin `says` (ready lines: sign, words, more), `gap`, `reach`, `at` (file:line), `hosts`, `runs`, `uses`, `keys`, `more`, `commit`, `read`, `older` (1: the project changed since).
- `plugins.json`: `reach` (the list), `touches` (the lines as a sentence), `read`. No `reach`: not read.
- `pack.js`: `touch`, a letter a plugin: `i` stays inside Pi, `o` not, large letters when older, `-` not read.

## Signs
`commands` starts programs. `files` opens files (`more: changes`: writes too). `network` goes online (`local`, `socket`: only to this computer or its network, as far as we see). `secrets`: `found` keys in settings or other programs' files, `accounts` the AI accounts in Pi, `kept` a key you give it. `agents`: `tools`, `reads`, `writes`, `steers`. `page` has a part on Pi's page. `packages` has code of others built in that was not read. `unclear` has code that is missing from the project (`absent`), too large, or that loads things by names made up as it runs.
"Stays inside Pi" is the quiet case: none of the first four, no orders to agents, no microphone, and nothing unread.
Never say safe, checked or passed, and no green tick.

## How true it is (1 January 2027)
122 plugins by as many makers in three rounds, each label compared with the code around it and with a wide search for what it might have missed. The first 41 were used to mend it. The other 81 were new to it each time (before the mending that followed):

| | shown | false alarms | missed |
|---|---|---|---|
| runs programs | 28 | 0 | 0 |
| files | 34 | 2 (only its own files) | 2 |
| goes online | 26 | 0 | 3 (by packages, or by what its server allows the page) |
| keys | 15 | 0 | 5 (4: AI accounts asked for with `?.(`) |
| agents | 58 | 0 | 1 |
| parts not readable | 8 | 0 | 0 |

The slips are mended, but for a `files` trick (a plugin that makes Pi's `Files` under a name of its own) and prompts read from its own folder. What it cannot see: a package's own code, what a program it starts does, and somebody who hides on purpose.
Two labels say little by themselves, `page` (89%) and `agents` (65%): the first is not shown, the second only as what it does (reads your chats 18%, writes to agents 19%, gives tools).
