# What belongs to whom

The [MIT licence](LICENSE) is for what was written for this project: the code, its documentation, the islands, and the mark (the plug made of ten squares). You may use, change and share it. Please give a copy a name and a mark of its own, so that nobody takes it for RoamHub.

These parts belong to others, and the MIT licence does not cover them:

| What | Where | Whose, and on what terms |
| --- | --- | --- |
| Names and descriptions of plugins | `site/data.js`, `live/base.json`, `sample/` and what is built from them | Their makers'. They are quoted from public projects, so that people can find those. |
| The first 1,320 plugins: which there were, their 26 kinds, 17 common ideas, and places on the first map | `site/data.js`, `live/base.json`, the wording in `live/questions.json` and `live/ideas-question.json` | From [The First Week, second edition](https://radius.earendil.com/artifact/01may2700te9m90v7zpj690f72), put together by Armin Ronacher. |
| Pictures of plugins | `site/img`, and inside the share pictures in `web/collections` | Their makers'. [docs/pictures.md](docs/pictures.md) names each maker and licence. |
| The Niphra typefaces | `site/Niphra*.woff2`, and smaller cuts of them in `site/niphra-*.woff2` | The Niphra Project Authors, SIL Open Font License 1.1. The texts are `site/niphra-serif.txt`, `site/niphra-sans.txt` and `site/niphra-mono.txt`. The cuts keep that licence. |
| Part of what is found | `directory.json`, fetched when the programs run, not kept here | [pi-roam-directory](https://github.com/exomoon0/pi-roam-directory) by exomoon0, MIT. |
| The vectors for everyday words in the search | `site/words.bin`, trained with `tools/search/train.py` | Ours, started from [potion-base-32M](https://huggingface.co/minishlab/potion-base-32M) (MIT) and trained to agree with [bge-base-en-v1.5](https://huggingface.co/BAAI/bge-base-en-v1.5) (MIT) on sentences from [Tatoeba](https://tatoeba.org) (CC BY 2.0 FR). None of those sentences are kept here. |
| The way posts from X are read (`live/feed.py`, `live/feed-question.json`) | written anew after the idea and some wording of it | [pi-roam-feedback](https://github.com/badlogic/pi-roam-feedback), Copyright (c) 2026 Mario Zechner, MIT: the same terms as in [LICENSE](LICENSE). |

Posts shown on the page belong to the people who wrote them.

Pi is a trademark of Earendil Inc. This project is not affiliated with, endorsed by, or sponsored by Earendil Inc. Its logo is not used here, and a copy of this project should not use it either.

Something of yours is here and should not be, or is credited wrongly? [Say so](https://github.com/gvkhosla/roamhub/issues/new?template=plugin.yml), or write to [@geetkhosla](https://x.com/geetkhosla) on X.
