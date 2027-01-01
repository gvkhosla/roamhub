# How it is kept running

This is for whoever looks after roamhub.dev. To work on the page you need none of it: `python3 run.py` is enough.

## The parts

| Part | Where | What for |
| --- | --- | --- |
| Updates | GitHub Actions, `.github/workflows/update.yml` | Runs `live/cloud.py` |
| Clock | Cloudflare Worker, `clock/` | Starts the updates on time |
| Memory | A private project, `roamhub-memory`, written by `live/remember.sh` | What the updates know from one run to the next |
| Site | The branch `live`: one commit with the built site, replaced each time | What is published |
| Publishing | Vercel, folder `web/` of the branch `live` | Puts it online. Other branches are not published (`web/vercel.json`) |
| Address | roamhub.dev, at Vercel | khosla.dev/pi-roam-plugins, where it began, forwards to it |

## Keys

They are secrets of the project. Only people who may write to it can start something that sees them, and a pull request never does.

- `MEMORY_KEY`: opens the private project with the memory, and nothing else. It does not run out.
- `RADIUS_API_KEY`: the model that sorts. About 10 cents a day.
- `TREG_TOKEN`: the search on X. 200 free calls a day, of which an update takes about four.
- `HIDE_X`: see [below](#leaving-a-person-out).

All but the first are optional: without one, its step waits and the rest goes on.

The clock has one of its own, `GITHUB_TOKEN` at Cloudflare. It may start the updates of this one project and lasts a year. To renew it, make a new one with "Actions: read and write" for this project only, and run `clock/setup.sh`.

## By hand

```sh
gh workflow run Update -f mode=full        # or numbers, or posts
python3 live/web.py deploy "What changed"  # builds, saves the change to main, publishes, and waits until it is there
```

To try the programs on your own machine, get the memory (`gh repo clone gvkhosla/roamhub-memory memory && cp -R memory/live memory/site .`), and run `python3 live/cloud.py numbers --dry`. It needs [gh](https://cli.github.com), signed in. Put `state.json` back afterwards if you go on using that copy: a run of `merge.py` counts as a look, and three without a plugin take it off the map.

Starting from nothing works too, but the first `full` takes long, because GitHub allows only so many questions in an hour. What could not be read is read by the next run.

## When something is wrong

- **A red run** means that a step failed. The page keeps the last good result. The summary of the run names the step.
- **"over 1,000 results"** in the log: GitHub shows no more than that, so the search has to be split further in `wide()` in `scan.py`.
- **"GitHub's hourly limit reached":** harmless. Projects not read yet keep what was known.
- **"no card for"** in `live/last-run.txt` in the memory: why a project that gained stars has no Trending card. **"SOMEBODY ELSE HAS THIS NAME NOW"**: a project was deleted and its name taken by another person. Look at it, and take it off if it is not harmless.
- **The numbers are old:** look at the clock first (Cloudflare, Workers, pi-roam-plugins-clock, Logs).

## How often, and what limits it

Every hour at 23 minutes past, and every fourth time with a look for new plugins. That is 24 updates a day.

| Limit | Allowed | Used |
| --- | --- | --- |
| Vercel, free plan | 100 publications a day | 24, and each change by hand |
| The search on X | 200 free calls a day | about 100 |
| GitHub, for one project | 1,000 questions an hour | about 150 for the numbers, several hundred for a full look |
| The model | money | about 10 cents a day, because it is asked only about what is new |

More often than every half hour is not possible with these, and nobody would notice.

A look for new plugins takes 6 to 12 minutes, because GitHub's search is slow and often asks to wait. So that it never holds up the numbers, `update.yml` sets limits in seconds: `SCAN` for all of `scan.py`, `WIDE` for its slower searches, and `BUDGET`, after which an update only begins what it must. What was not looked at is first in line the next time.

## When an update writes something new

- A file in `live/` that ends in `.json` goes to the memory by itself.
- A file in `site/` needs a line in `.gitignore`. That line also makes `web.py` and `run.py` fetch it from the published site, so it has to be published under the same name, and `tools/sample.py` has to put a small one into `sample/`.
- What a program says about single projects or people does not belong into the log, because everybody can read that. `HUSH` in `cloud.py` keeps such lines in `live/last-run.txt`, in the memory.

## Your own copy

The updates only run in this project. To run your own, for another platform perhaps: make an empty private project for the memory, put the files `live/*.json` of a first run there (`python3 live/cloud.py full --dry` with `gh` signed in), give it a deploy key that may write, save the other half as the secret `MEMORY_KEY`, and change the two names in `update.yml` and the addresses in `live/web.py` and `live/pages.py`. Please use a name and a mark of your own.

## Taking something off

- **A plugin:** add a line to `live/off.json` and push it to `main`. On a phone: open the file on GitHub, the pencil, Commit.

  ```json
  [
    {"what": "owner/project", "why": "a copy of somebody else's plugin", "on": "2 January 2027"}
  ]
  ```

  `what` can also be `owner/project/folder` for one plugin, `owner/*` for everything of one maker, or the id from a `plugin.json`. It is gone with the next update, within an hour, or at once with `gh workflow run Update -f mode=numbers`. Take the line out to bring it back: its place on the map is kept. `why` can be read by everybody, in `taken-off.json` and by whoever follows an old link, so write only what you can show. A slip in the file stops the update, and nothing comes back by mistake.
- **A plugin that was sent in:** the label `hide` on its post in pi-roam-plugins-community.

### Leaving a person out

Somebody asks not to be shown with their posts: add their name on X to the secret `HIDE_X` (names with commas between them). It is a secret so that the list of people who asked is not public. The post is gone with the next update.

## Pictures made by hand

They need [uv](https://docs.astral.sh/uv/) and change seldom: `tools/cards.py` draws the cards of the kinds, `tools/sets.py` the share pictures of the collections, `tools/fonts.py` the small cuts of the fonts. Look at each one before it goes online. After adding a picture to `site/img`, run `python3 tools/pictures.py`: it lists whose it is, and says so when its project has no licence.

## The share picture

`tools/og.py` draws `web/og.png`. X and others keep the old one for its address, so give it a new number in `web/head.html`, `live/pages.py` and `live/web.py` when it changes.
