"""Opens the page in a browser at three sizes, light and dark, and uses it the way a person does.

  uv run --with playwright==1.66.1 python tests/page.py            (once before: uv run --with playwright==1.66.1 playwright install chromium)
  python tests/page.py --pictures shots                            also saves what it saw in the folder shots

It uses the sample, so it gives the same answer everywhere, and asks nothing of other websites."""
import pathlib, sys, tempfile

sys.dont_write_bytecode = True
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import run
from playwright.sync_api import sync_playwright

shots = pathlib.Path(sys.argv[sys.argv.index("--pictures") + 1]) if "--pictures" in sys.argv else None
wrong = []


def check(what, ok):
    print("ok  " if ok else "BAD ", what)
    if not ok:
        wrong.append(what)


def look(browser, url, wide, high, scheme):
    name = f"{wide} {scheme}"
    context = browser.new_context(viewport=dict(width=wide, height=high), color_scheme=scheme, is_mobile=wide < 860, has_touch=wide < 860, reduced_motion="reduce")
    page = context.new_page(); errors = []
    page.on("pageerror", lambda e: errors.append(str(e)))
    page.on("console", lambda m: errors.append(m.text) if m.type == "error" and "ERR_FAILED" not in m.text else None)
    page.route("**/*", lambda r: r.continue_() if r.request.url.startswith(url.rsplit("/", 1)[0]) else r.abort())
    picture = lambda part: shots and page.screenshot(path=shots / f"{wide}-{scheme}-{part}.png")
    flat = lambda: page.evaluate("document.documentElement.scrollWidth <= innerWidth")

    page.goto(url); page.wait_for_selector("#results li"); page.wait_for_timeout(400); picture("top")
    check(f"{name}: nothing sticks out at the side", flat())
    page.fill("#q", "voice"); page.wait_for_timeout(400); picture("search")
    check(f"{name}: a search finds something", page.locator("#hits button").count() > 1)
    page.fill("#q", ""); page.wait_for_timeout(300)

    page.locator("#all").scroll_into_view_if_needed(); first = page.locator("#results li button").nth(2); first.scroll_into_view_if_needed(); page.wait_for_timeout(300)
    before = page.evaluate("scrollY"); first.click(); page.wait_for_timeout(400); picture("plugin")
    check(f"{name}: a plugin opens in the window", page.locator("#sheet[open] h2").count() == 1)
    check(f"{name}: and fits in it", page.evaluate("(()=>{const b=document.querySelector('#sheetbody');return b.scrollWidth<=b.clientWidth})()"))
    page.keyboard.press("Escape"); page.wait_for_timeout(300)
    check(f"{name}: Escape closes it and the page has not moved", page.locator("#sheet[open]").count() == 0 and page.evaluate("scrollY") == before)

    page.goto(url + "voice-media"); page.wait_for_timeout(200); picture("kind")
    check(f"{name}: the page of a kind opens and fits", page.locator("h1").count() == 1 and flat())
    for part in ("collections", "p/badlogic/pi-roam-voice", "by/badlogic"):
        page.goto(url + part); page.wait_for_timeout(200); picture(part.split("/")[0])
        check(f"{name}: /{part} opens and fits", page.locator("h1").count() == 1 and flat())
    check(f"{name}: no errors" + "".join(f"\n       {e}" for e in errors[:5]), not errors)
    context.close()


def main():
    run.node_is_there()
    if shots:
        shots.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory() as t, sync_playwright() as p:
        server = run.serve(run.build(pathlib.Path(t), run.data(sample=True)), 0)
        url = f"http://localhost:{server.server_address[1]}{run.BASE}"; browser = p.chromium.launch()
        for wide, high in ((1440, 900), (402, 874), (320, 568)):
            for scheme in ("light", "dark"):
                look(browser, url, wide, high, scheme)
        browser.close(); server.shutdown()
    sys.exit(f"\n{len(wrong)} things are wrong" if wrong else print("\nAll is well"))


main()
