#!/usr/bin/env python3
"""The whole site on your own machine: python3 run.py

Needs Python 3.9 or newer and Node 22.2 or newer. No packages, no keys, no accounts.
It copies the project into a temporary folder, builds it there, and shows it at
http://localhost:4173. Change something in site/ or live/, save, and
reload the page. Nothing it makes ends up in your project, so there is nothing to clean up.

  python3 run.py --sample      a small part of the plugins with made-up posts, also without internet
  python3 run.py --port 5000   another port
  python3 run.py --quiet       do not open a browser
  python3 run.py --fetch       only get the newest numbers into site/, for the programs in tools/ (git leaves them out)
"""
import argparse, http.server, os, pathlib, re, shutil, subprocess, sys, tempfile, threading, time, urllib.parse, urllib.request, webbrowser

ROOT = pathlib.Path(__file__).resolve().parent
BASE = "/"


def node_is_there():
    try:
        v = subprocess.run(["node", "--version"], capture_output=True, text=True).stdout.strip()
    except FileNotFoundError:
        sys.exit("Node is missing. Get version 22.2 or newer from https://nodejs.org")
    n = [int(x) for x in re.findall(r"\d+", v)[:2]]
    if n < [22, 2]:
        sys.exit(f"Node {v} is too old: version 22.2 or newer is needed, from https://nodejs.org")


def data(sample=False, newest=False):
    """What the updates write, {name: bytes}: from this project, else from the live page, else a small sample. The lines /site/... in .gitignore say what there is."""
    names = re.findall(r"^/site/(\S+)$", (ROOT / ".gitignore").read_text("utf-8"), re.M)
    if not sample and not newest and all((ROOT / "site" / n).exists() for n in names):
        return {n: (ROOT / "site" / n).read_bytes() for n in names}
    if not sample:
        try:
            ask = lambda n: urllib.request.urlopen(urllib.request.Request(f"https://roamhub.dev/{n}", headers={"User-Agent": "roamhub run.py"}), timeout=20).read()
            return {n: ask(n) for n in names}
        except OSError:
            print("The live numbers could not be fetched, so this is the sample.")
    made_up = {n: (ROOT / "sample" / n).read_bytes() for n in names}
    made_up["live.js"] = re.sub(rb'"at":(\d\d?),', lambda m: b'"at":%d,' % (int(time.time()) - 3600 * int(m[1])), made_up["live.js"])  # its posts are so many hours old
    return made_up


def build(to, files):
    """Builds the site in `to`/work and, only when that went well, puts it into the folder that is served."""
    work, page = to / "work", to / "page"
    for part in ("site", "live", "web"):
        shutil.copytree(ROOT / part, work / part, dirs_exist_ok=True, ignore=shutil.ignore_patterns("public", "__pycache__", "node_modules", ".vercel"))
    for name, text in files.items():
        (work / "site" / name).write_bytes(text)
    r = subprocess.run([sys.executable, "-B", str(work / "live/web.py")], capture_output=True, text=True, encoding="utf-8", env={**os.environ, "PYTHONUTF8": "1"})  # Windows reads files differently without it
    if r.returncode:
        raise RuntimeError((r.stdout + r.stderr).strip()[-1500:])
    shutil.copytree(work / "web/public", page, dirs_exist_ok=True)
    return page


class Page(http.server.SimpleHTTPRequestHandler):
    """Addresses without .html, as on the real site."""

    def translate_path(self, path):
        path = urllib.parse.unquote(path.split("?")[0].split("#")[0]).rstrip("/") or "/"
        file = pathlib.Path(super().translate_path(path))
        if path == BASE:
            return str(file / "index.html")
        page = file.with_name(file.name + ".html")
        return str(page if not file.is_file() and page.is_file() else file)

    def do_GET(self):
        super().do_GET()

    def list_directory(self, path):
        self.send_error(404)

    def end_headers(self):
        self.send_header("Cache-Control", "no-store")
        super().end_headers()

    def log_message(self, *a):
        pass


def serve(folder, port):
    handler = lambda *a, **k: Page(*a, directory=str(folder), **k)
    server = http.server.ThreadingHTTPServer(("127.0.0.1", port), handler)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    return server


def saved():
    """When the files of the site were last saved."""
    return max(f.stat().st_mtime for part in ("site", "live", "web") for f in (ROOT / part).rglob("*") if f.is_file() and "public" not in f.parts and f.suffix != ".json")


def main():
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("--sample", action="store_true"); a.add_argument("--quiet", action="store_true"); a.add_argument("--fetch", action="store_true"); a.add_argument("--port", type=int, default=4173)
    a = a.parse_args()
    if a.fetch:
        for name, text in data(newest=True).items():
            (ROOT / "site" / name).write_bytes(text); print(f"site/{name}, {len(text) // 1000} KB")
        return
    node_is_there()
    with tempfile.TemporaryDirectory(prefix="roamhub-") as t:
        t = pathlib.Path(t); live = data(a.sample); last = saved()
        try:
            folder = build(t, live)
        except RuntimeError as e:
            sys.exit(f"The site could not be built:\n{e}")
        try:
            serve(folder, a.port)
        except OSError:
            sys.exit(f"Port {a.port} is taken. Try: python3 run.py --port {a.port + 1}")
        url = f"http://localhost:{a.port}{BASE}"
        print(f"Here it is: {url}\nSave a file and reload the page to see it. Ctrl+C ends this.")
        if not a.quiet:
            webbrowser.open(url)
        try:
            while True:
                time.sleep(0.5); now = saved()
                if now > last:
                    last = now
                    try:
                        build(t, live); print(time.strftime("%H:%M:%S"), "built again")
                    except RuntimeError as e:
                        print(time.strftime("%H:%M:%S"), f"not built, the page stays as it was:\n{e}")
        except KeyboardInterrupt:
            print()


if __name__ == "__main__":
    main()
