"""Makes the files in sample/, a small part of what the updates write: every kind of plugin with its most starred projects, the newest ones, three collections, and posts nobody wrote. For python3 run.py --sample and for the tests. Run from the base folder: python3 tools/sample.py"""
import json

EACH, NEW = 9, 60  # plugins of the book for each kind, and newer ones
text = open("site/live.js").read(); L = json.loads(text[text.index("{"):text.rindex("}") + 1])
text = open("site/data.js").read(); book = json.JSONDecoder().raw_decode(text, text.index("["))[0]
stars = lambda r: L["stars"]["repos"].get(r[2].lower(), [0])[0]
keep = set()
for kind in range(26):
    keep |= set(sorted((i for i, r in enumerate(book) if r[5] == kind and L["pos"][i]), key=lambda i: -stars(book[i]))[:EACH])
sets = json.load(open("site/collections.json"))[:3]; wanted = {p["key"].lower() for c in sets for p in c["plugins"]}; key = lambda r: r[3].replace("/tree/HEAD", "").lower()
keep |= {i for i, r in enumerate(book) if L["pos"][i] and key(r) in wanted}
late = sorted({i for i, r in enumerate(L["new"]) if key(r) in wanted} | set(sorted(range(len(L["new"])), key=lambda i: -stars(L["new"][i]))[:NEW]))
now = [book[i] for i in keep] + [L["new"][i] for i in late]
projects = {r[2].lower() for r in now}; keys = {r[3].replace("/tree/HEAD", "").lower() for r in now}
ones = lambda s: s[:len(book)] + "".join(s[len(book) + i] for i in late)
post = lambda n, name, said: dict(k="built", at=n, id=str(n), name=name, user="example", text=said, likes=n, plugin="", pic="https://pbs.twimg.com/media/example.jpg", video=False)
L.update(pos=[p if i in keep else 0 for i, p in enumerate(L["pos"])], new=[L["new"][i] for i in late], votes={}, won=[], off=[], mended={}, ready=ones(L["ready"]), tried=ones(L["tried"]),
         pics={k: v for k, v in L["pics"].items() if k in keys}, sizes={k: v for k, v in L["sizes"].items() if k in keys}, posts=[post(1, "Ada Example", "I made a plugin that waters my plants. This post is made up, for the sample."), post(5, "Grace Example", "My sessions have little hats now. Made up as well."), post(9, "Alan Example", "A plugin that asks me three questions before it answers one. Nobody wrote this."), post(20, "Joan Example", "Four sample posts are enough to see the row.")])
L["stars"]["repos"] = {k: v for k, v in L["stars"]["repos"].items() if k in projects}
open("sample/live.js", "w").write("window.LIVE=" + json.dumps(L, ensure_ascii=False, separators=(",", ":")) + ";\n")
R = json.load(open("site/reach.json")); R["plugins"] = {k: v for k, v in R["plugins"].items() if k.lower() in keys}
json.dump(R, open("sample/reach.json", "w"), ensure_ascii=False, separators=(",", ":")); json.dump(sets, open("sample/collections.json", "w"), ensure_ascii=False, indent=1)
print(len(now), "plugins,", len(R["plugins"]), "read,", len(sets), "collections")
