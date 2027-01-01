"""Lists the pictures in site/img with their makers and licences: docs/pictures.md. Run from the base folder after adding one: python3 tools/pictures.py"""
import json, os, re

app = open("site/app.js").read(); at = app.index("const SHOT=") + 11
shots = json.JSONDecoder().raw_decode(app, at)[0]
text = open("site/data.js").read(); book = json.JSONDecoder().raw_decode(text, text.index("["))[0]
text = open("site/live.js").read(); new = json.JSONDecoder().raw_decode(text, text.index("{"))[0]["new"]
known = {r[3].replace("/tree/HEAD", "").lower(): r for r in book + new}
shown = [*shots.items(), *((f[:-5].replace("--", "/"), "p/" + f[:-5]) for f in sorted(os.listdir("site/img/p")))]  # p/: cut for the collections
known = {k.lower(): r for k, r in known.items()}
rows = []
for key, name in shown:
    r = known.get(key); project = "/".join((r[3] if r else key).split("/")[:2])
    rows.append((project.lower(), name, r[4] if r else "not on the map now", f"| `{name}.webp` | {r[0] if r else key} | [{project}](https://github.com/{project}) | {r[4] if r else 'not on the map now'} |"))
spare = sorted({f[:-5] for f in os.listdir("site/img") if f.endswith(".webp")} - set(shots.values()))
no = sorted({f"{p} ({n})" for p, n, lic, _ in rows if lic in ("no licence", "not on the map now")})
open("docs/pictures.md", "w").write("""# Whose pictures are here

Each picture in `site/img` is cut from what a maker shows in the README of their project, and belongs to that maker. The pictures in `web/collections`, for sharing a collection, show two of them each, on a page of ours. The licence is the one of the project. They are here so that the page is quick, and are not part of this project's MIT licence. Is one yours and should go? [Say so](https://github.com/gvkhosla/roamhub/issues/new?template=plugin.yml), and it goes.

Written by `tools/pictures.py`.

| Picture | Plugin | Project | Licence |
| --- | --- | --- | --- |
""" + "\n".join(r for *_, r in sorted(rows)) + "\n")
print(len(rows), "pictures", "| not used: " + ", ".join(spare) if spare else "", "| WITHOUT A LICENCE, ask the maker or leave it out: " + ", ".join(no) if no else "")
