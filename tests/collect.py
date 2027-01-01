"""The rules for what comes onto the map, tried on made-up projects: python3 tests/collect.py
No internet, no keys, no packages. It runs the real scripts of live/ in a temporary folder."""
import json, os, pathlib, shutil, subprocess, sys, tempfile, unittest

ROOT = pathlib.Path(__file__).resolve().parent.parent


def plugin(path="plugin.json", tests=True, **m):
    m = {"name": "ada.hats", "title": "Hats", "description": "Gives every session a little hat of its own, chosen by its mood.", **m}
    return {"path": path, "sha": "0" * 40, "m": m, "keys": ["$schema", *m], "tests": tests}


def project(name, *plugins, **more):
    return {name.lower(): {"gone": 0, "name": name, "fork": False, "lic": "MIT", "oid": "1", "plugins": list(plugins), **more}}


class Collect(unittest.TestCase):
    def setUp(self):
        self.t = tempfile.TemporaryDirectory(); self.dir = pathlib.Path(self.t.name) / "live"; self.dir.mkdir(); (self.dir.parent / "site").mkdir()
        for f in [*(ROOT / "live").glob("*.py"), *(ROOT / "live" / f for f in ("base.json", "questions.json", "ideas-question.json", "ideas-cut.json", "off.json"))]:
            shutil.copy(f, self.dir)
        self.base = json.loads((self.dir / "base.json").read_text("utf-8"))
        (self.dir.parent / "site").mkdir(exist_ok=True); shutil.copy(ROOT / "site/app.js", self.dir.parent / "site")  # merge.py reads the names of the kinds there

    def tearDown(self):
        self.t.cleanup()

    def put(self, name, what): (self.dir / name).write_text(json.dumps(what), encoding="utf-8")

    def get(self, name): return json.loads((self.dir / name).read_text("utf-8"))

    def run_(self, *a, **env):
        clean = {k: v for k, v in os.environ.items() if k not in ("RADIUS_API_KEY", "TREG_TOKEN", "NOSCAN")}
        r = subprocess.run([sys.executable, "-B", *a], cwd=self.dir, capture_output=True, text=True, encoding="utf-8", env={**clean, "PYTHONUTF8": "1", **env})
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr); return r.stdout

    def found(self, projects):
        """The names that pass the rules of prep.py."""
        self.put("repos.json", projects); self.run_("prep.py"); return set(self.get("candidates.json"))

    def live(self, **env):
        self.run_("merge.py", **env); s = (self.dir.parent / "site/live.js").read_text("utf-8"); return json.loads(s[s.index("{"):s.rindex("}") + 1])

    # what comes in
    def test_a_plugin_comes_in(self): self.assertEqual(self.found(project("ada/hats", plugin())), {"ada.hats"})

    def test_it_needs_a_name_a_title_and_a_description(self): self.assertEqual(self.found(project("ada/hats", plugin(description=" "))), set())

    def test_examples_and_tests_stay_out(self): self.assertEqual(self.found(project("ada/hats", plugin("examples/hats/plugin.json"), plugin("tests/plugin.json"))), set())

    def test_pi_roams_own_plugins_stay_out(self): self.assertEqual(self.found(project("ada/hats", plugin(name="pi.hats"))), set())

    def test_a_short_name_needs_a_sign_that_it_is_for_pi_roam(self):
        other = plugin(name="hats"); other["keys"].remove("$schema")
        self.assertEqual(self.found(project("ada/hats", other)), set())
        self.assertEqual(self.found(project("ada/hats", plugin(name="hats"))), {"hats"})

    def test_a_copy_comes_in_once(self): self.assertEqual(len(self.found({**project("ada/hats", plugin()), **project("bob/hats", plugin(name="bob.hats"))})), 1)

    def test_a_copy_of_something_on_the_map_stays_out(self):
        b = next(b for b in self.base if len(b["desc"]) > 60)
        self.assertEqual(self.found(project("bob/copy", plugin(name="bob.copy", title=b["name"], description=b["desc"]))), set())

    def test_of_a_fork_only_what_is_new(self): self.assertEqual(self.found(project("bob/hats", plugin(), plugin("new/plugin.json", name="bob.shoes", title="Shoes", description="Gives every session shoes to walk in."), fork=True, own=["new/plugin.json"])), {"bob.shoes"})

    # and onto the map
    def test_onto_the_map_and_off_again(self):
        book = {}
        for b in self.base:
            o = "/".join(b["url"].split("/")[:2]); book.setdefault(o.lower(), project(o)[o.lower()])["plugins"].append(plugin(name=b["id"]))
        self.found({**book, **project("ada/hats", plugin())}); self.run_("classify.py", "plugins")
        self.put("stars.json", {"at": "2027-01-01T12:00Z", "since": "2026-12-20", "roam": ["1.12.0", "2026-12-25"], "repos": {"ada/hats": {"name": "ada/hats", "stars": 3, "day": 2, "made": "2026-12-30T10:00:00Z", "pushed": "2027-01-01T09:00:00Z", "holds": [], "asks": "^1.10.0"}}})
        L = self.live(); new = [r for r in L["new"] if r[2] == "ada/hats"]
        self.assertEqual([r[0] for r in new], ["Hats"]); self.assertEqual(L["ready"][-1], "1"); self.assertEqual(L["tried"][-1], "1")
        self.assertEqual(L["stars"]["repos"]["ada/hats"], [3, 2, "2026-12-30T10:00:00Z", "2027-01-01", "1.10+"])
        places = [tuple(p) for p in L["pos"] if p] + [tuple(r[7:9]) for r in L["new"]]; self.assertEqual(len(places), len(set(places)), "two plugins in one place")
        # gone from GitHub: it leaves after the third look that cannot find it, and a run that does not look does not count
        self.found(book); self.put("result.json", [])
        for env, there in (({}, 1), ({"NOSCAN": "1"}, 1), ({}, 1), ({}, 0)):
            self.assertEqual(sum(r[2] == "ada/hats" for r in self.live(**env)["new"]), there)

    def test_what_the_model_finds_unfit_stays_off(self):
        self.found(project("ada/hats", plugin())); self.put("result.json", [["ada.hats", "Hats", {"t": 0, "real": 0.9, "bad": 0.8, "idea": -1, "ip": 0}]])
        self.assertEqual(self.live(NOSCAN="1")["new"], [])

    def test_what_was_taken_off_by_hand_is_gone_at_once(self):
        of_the_book = self.base[0]["id"]; self.found(project("ada/hats", plugin())); self.run_("classify.py", "plugins")
        L = self.live(NOSCAN="1"); self.assertEqual(len(L["new"]), 1); self.assertTrue(L["pos"][0])
        self.put("off.json", ["ada.hats", of_the_book.upper()])
        L = self.live(NOSCAN="1"); self.assertEqual(L["new"], []); self.assertEqual(L["pos"][0], 0)


if __name__ == "__main__":
    unittest.main()
