# Helping

Good that you are here. Everything on the page can be better, and much of it does not need code.

## Without code

- **Add a plugin** that is missing: [paste its link](https://github.com/gvkhosla/pi-roam-plugins-community/issues/new?template=submit.yml).
- **Something is wrong** about a plugin, like its kind: [tell us](https://github.com/gvkhosla/roamhub/issues/new?template=plugin.yml).
- **The page does something odd:** [tell us](https://github.com/gvkhosla/roamhub/issues/new?template=page.yml), with a picture if you can.

## With code

```sh
python3 run.py            # the whole page on your machine
python3 tests/collect.py  # the rules for what comes onto the map, one second
python3 live/test_makers.py && (cd live && python3 test_guard.py && node --test reach/test.mjs)  # the other rules
```

The page itself is tried out in a browser. This needs [uv](https://docs.astral.sh/uv/), and the first line only once:

```sh
uv run --with playwright==1.66.1 playwright install chromium
uv run --with playwright==1.66.1 python tests/page.py --pictures shots
```

Open a pull request when it does what you want. The same tests run there by themselves, and for your first one somebody has to press a button first, so give it a day. If you plan something large, open an issue before you start: a lot was tried already, and [docs/decisions.md](docs/decisions.md) says what was dropped and why.

## Five good first things

1. **Words the search does not know.** "Flowchart" finds nothing, although there are plugins for diagrams. "German" and "VPN" find nothing either, and "excel" finds one plugin where "spreadsheet" finds 21. The list of words that mean the same is `ALIKE` in `site/search.js`. Try ten words you would type, and add what is missing. `docs/how-it-works.md` says how to measure that nothing else got worse.
2. **Short words that find too much.** "Car" finds 75 plugins, because "card" begins with it, and "cars" finds none. Look at `site/search.js`.
3. **Pictures on Linux and Windows.** `tools/shot.py`, `tools/og.py` and `tools/cards.py` look for the browser where only a Mac has it, and `shot.py` needs a folder that is not there. Playwright can find its browser by itself.
4. **Codeberg and GitLab.** Plugins there are found only when somebody sends them in. `hosts` in `live/links.py` shows how it is done for Tangled.
5. **Safari.** `tests/page.py` only opens Chromium. Let it open WebKit as well, which is what iPhones use, and mend what that shows.

## What fits

- **Simple beats complete.** Every added thing makes the rest harder to see. Say what somebody can do with it that they could not do before.
- **The look** is described in [docs/design.md](docs/design.md): few colours, short plain words, right at every width from 320 pixels on.
- **No packages.** The programs use what comes with Python and Node, and the page has no framework. This keeps it quick, and leaves nothing to keep up to date.
- **Strangers' text is data.** Descriptions, READMEs and posts are never run, never followed, and always put on the page as plain text.
- **An agent helped?** Fine, most of this was made that way. Look at the result yourself before you send it.

What you send in is shared under the [MIT licence](LICENSE), and the [code of conduct](.github/CODE_OF_CONDUCT.md) applies.
