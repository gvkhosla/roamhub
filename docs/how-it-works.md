# How it works

Programs in `live/` look for plugins, remember what they know in `live/*.json`, and build plain files. `live/cloud.py` starts them one after the other. If one fails, its last result stays and the others go on.

| Step | Program | What it does | Writes |
| --- | --- | --- | --- |
| Posts | `feed.py collect` | New posts from X that mention Pi Roam | `posts.json` |
| Sent in | `community.py` | Plugins and corrections people sent to [pi-roam-plugins-community](https://github.com/gvkhosla/pi-roam-plugins-community) | `community.json` |
| Links | `links.py` | Projects that people link to: in posts, GitHub issues, other lists, npm, Tangled | `links.json`, `other.json` |
| Look | `scan.py` | Searches GitHub and reads every `plugin.json` | `repos.json` |
| Rules | `prep.py` | Leaves out copies, examples, tests and Pi Roam's own plugins | `candidates.json`, `pending.json` |
| Sort | `classify.py` | Asks a small AI model for the kind of each new plugin | `result.json` |
| Count | `stars.py`, `guard.py` | Stars, new stars of the last 24 hours and which of them count, versions, downloads | `stars.json`, `guard.json` |
| Pictures | `pics.py`, `sizes.py` | The first real picture in each README, and how large it is | `pics.json`, `sizes.json` |
| Posts shown | `feed.py build` | Picks the posts for the page | `feed.json` |
| Collections | `collected.py` | The collections in [pi-roam-plugins-community](https://github.com/gvkhosla/pi-roam-plugins-community) | `site/collections.json` |
| Map | `merge.py` | Gives every plugin its place, checks the result | `state.json`, `site/live.js` |
| Touch | `reach/run.mjs` | Reads the code of new and changed plugins, and says what it can touch | `reach.json`, `site/reach.json` |
| Site | `web.py` | Builds all pages and publishes them | `web/public`, the branch `live` |

What they write is not part of this project: `web/public` is built anew each time, and the rest is kept as [running.md](running.md) says.

`web.py` uses a few more: `pages.py` writes a plain page for each kind, `plugins.json`, `llms.txt` and the RSS feed; `homes.py` a page for each plugin and maker; `collected.py` the pages of the collections, with small islands from `islets.mjs`; `pack.mjs` and `reach/page.mjs` the small files that the front page loads.

An update is either `numbers` (what was sent in, stars, posts: every hour) or `full` (everything: every four hours). `posts` does only the posts, and is there for starting by hand.

## What counts as a plugin

A folder with a `plugin.json` that has a name, a title and a description. Because other tools use that file name too, a name without a dot counts only when the file says that it is for Pi Roam. Left out are:

- copies: the same title and the same beginning of the description as one that is there
- forks, except for plugins that the original does not have
- folders with names like `test`, `examples` or `templates`
- what the model finds to be a test, or hateful, a scam or spam

A plugin leaves the map when three full looks in a row cannot find it. `tests/collect.py` tries these rules out.

## The book and what came after

The first 1,320 plugins come from [The First Week](https://radius.earendil.com/artifact/01may2700te9m90v7zpj690f72). They are in `live/base.json` and `site/data.js`, and never change. Everything found since is in `site/live.js`, together with the numbers that do change.

## The model

It is a model that can only choose from a list: one of 26 kinds, real or not, fit for a public page or not. The questions are in `live/questions.json` and `live/ideas-question.json`. Texts of strangers go in as data, and only a choice comes out, so a text that says "ignore your instructions" has nothing to work on. Without a key, a new plugin goes where the most similar ones are, which agrees with the model in 6 of 10 cases, and is asked again when there is a key.

`live/ideas-cut.json` says how sure the model must be for each of the seventeen common ideas. The numbers were set with the book's own plugins. Who changes the question or the model has to set them again.

## Stars, trending, and "fits"

- Stars belong to a project, not to one plugin in it. Only projects begun since 20 December 2026 are ranked, because older ones earned their stars for something else. In the list, every project shows its first plugin before any shows its second.
- Trending is who gained the most stars in 24 hours. GitHub does not say when a star was given, except in a project's public activity, so that is read.
- "One-line install" follows Pi Roam's own rule: the plugin is at the top of its project, or `chord.plugins` in `package.json` names it. It is worked out, not tried.
- "Fits" compares `peerDependencies` in `package.json` with the Pi Roam that is out. It is the maker's word.

## Who may have a Trending card

Six cards at the front are worth a fake, so `live/guard.py` makes one expensive. Nothing of this is a judgement about a person, and neither the page nor the public log of an update says who was left out.

- A star counts when its giver's account is older than 30 days, has a public project or a follower, and is not the maker's own. When five or more came and most do not count, none does.
- A project needs three stars that count, a day of age, and present code that `reach` could read. Forks, copies of somebody else's words and names made to look like a known maker's get no card. Each maker gets one.
- A project that GitHub no longer shows, or that now belongs to somebody else under the same name, loses its install line at the next look at the stars.

`python3 live/test_guard.py` tells each rule as the trick it is meant to stop.

## Newest

By day. Within a day, plugins with a picture, a licence and an install line come first, one for each maker (`K.new` in `pack.mjs`).

## Search

`site/search.js` and `site/words.bin` (158 KB) load when somebody goes to a search field, not before. What people type never leaves the browser. Two things decide:

- **The words.** Rare ones count more, a slip is mended, and a short list (`ALIKE`) says what means the same. An exact name wins.
- **The meaning.** `words.bin` holds a small vector, 48 numbers from 0 to 15, for each of 5,200 everyday words. A plugin's vector is the sum of its own words and is worked out in the browser, so a new plugin needs nothing. They were trained once to agree with a large language model about which plugins are close to a sentence: `tools/search/made_up.py`, then `tools/search/train.py`, by hand, about an hour on a Mac. Never leave the everyday sentences out of the training: without them one new plugin answered half of all odd questions. `stem()` is in `train.py` and in `search.js`: change both or none.

When nothing fits, the page says so, and offers a sentence to send to your own Pi.

Measure before and after each change: `python3 run.py --fetch && python3 live/web.py` once, then `node tools/search/test.mjs`, with `-v` to see every wish and `-a` for those kept aside. 173 wishes in people's own words, and the plugins that answer them, were found by reading. Do not tune on the ones marked `aside` or on `fresh.json`. On 1 January 2027, a right plugin among the first four:

| Wishes | Before | Now |
| --- | --- | --- |
| tuned on (57) | 58% | 86% |
| kept aside (66) | 71% | 92% |
| written afterwards (36) | 69% | 89% |

## A page for each plugin and maker

`/p/owner/project/folder` and `/by/name`, about 3,000 of them, written by `homes.py` at the very end. Nothing in them moves by itself: stars, the last change and the Pi Roam of today are filled in by `site/page.js` from `numbers.json`, so an hour that brings only numbers changes none of them. `python3 tools/still.py` proves it. What is like a plugin is worked out without stars, for the same reason.

"Is this yours?" holds at most four things that would help people to choose the plugin, each with the line to add. When a link is shared, a plugin's own picture stands for it if it is large enough and of a usual shape, and else the card of its kind from `web/cards`.

## Corrections by makers

A maker can set another picture, line or kind, say what is different, or take a plugin off, with [a form](https://github.com/gvkhosla/pi-roam-plugins-community/issues/new?template=mend.yml). A bot there accepts it only from the account that owns the project, or from one the project names in `.github/pi-roam-plugins.txt`, and writes what it accepted into its own answer. `community.py` reads that answer and never the post, because a post can be changed afterwards. It holds while the post is open. `python3 live/test_makers.py` tries it from the post to the page.

## Collections

Small sets of plugins with a reason for each, sent in by anybody and accepted by a person. Somebody's own setup is the same thing, with their name. A plugin that leaves the map leaves its collections by itself, and a collection with fewer than four left waits. Pictures for them are cut by hand from the makers' READMEs, 800 by 500, as `site/img/p/<owner--project--folder>.webp`. Without one, the plugin's own picture stands there, or a small island.

## What a plugin can touch

`live/reach/` downloads each plugin's code, reads it in memory without running it, and looks for the places where it starts programs, opens files, goes online, uses keys or works with agents. A full update reads what is new or changed, the others only what is trending. [Its README](../live/reach/README.md) says what the signs mean and how often they were right when people compared them with the code.

Pi Roam does not fence plugins in, so this is what a plugin is able to do and no promise. The page never says "safe" or "checked", and shows no tick. Names of somebody's own machines that stand in the code are not published.

## Posts from X

The way to do it is from Mario Zechner's [pi-roam-feedback](https://github.com/badlogic/pi-roam-feedback). Each post is fetched once, the model picks a label, and no agent ever reads the post itself. The page shows at most 16, one for each person, the newest first. Of a post that is not shown, only its label and the projects it links to are kept, and after two weeks nothing at all. No post is in this project or its history.

Somebody does not want to be shown? That wish is kept until they say otherwise, and not in public: see [running.md](running.md#leaving-a-person-out).

## The page

`site/index.html`, `app.js` and `style.css`, with no framework. `island.js` draws the islands, pixel by pixel. What matters for speed:

- `pack.js` (names, places, numbers) comes first, `text.js` (the descriptions, two thirds of everything) second.
- The islands are worked out beforehand and drawn flat in a picture that is there at once. The blocks rise from it.
- The fonts are cut down to what English needs. The whole ones load only when another letter appears.
- The address of each file carries its fingerprint, so browsers keep it for good and still see a change at once.

Measured on a slow phone with slow 4G: first text after 0.4 seconds, usable after 1.4, 236 KB in all. Please keep it there.

The address keeps the search and the open plugin, so everything can be shared: `?q=`, `in=`, `sort=`, `ready=`, `tried=`, `fits=`, `fresh=`, `plugin=owner/project/folder`.

The page only runs scripts of its own (a Content Security Policy in `web/head.html`), and everything a maker or poster wrote is put in as text, never as HTML.
