"""Share pictures of the collections, 1200 by 630, into web/collections/<slug>.jpg: build the site (python3 live/web.py), serve web/public, then
uv run --with playwright --with pillow python tools/sets.py http://localhost:8741 [slug ...]   (run it from the project's top folder; without slugs it makes the missing ones)
Look at each picture before it goes online. A collection without one is shared with the picture of the front page."""
import sys
import io,json,pathlib,urllib.request
from PIL import Image
from playwright.sync_api import sync_playwright as S
at=sys.argv[1].rstrip('/')+'/'; out=pathlib.Path('web/collections'); out.mkdir(exist_ok=True); want=sys.argv[2:] or [c['slug'] for c in json.loads(urllib.request.urlopen(at+'collections.json').read()) if not (out/f"{c['slug']}.jpg").exists()]
with S() as p:
    b=p.chromium.launch(); g=b.new_page(viewport=dict(width=1200,height=630),device_scale_factor=1,color_scheme='light')
    for s in want:
        g.goto(at+'collections.html'); ok=g.evaluate('''s=>{ const a=document.querySelector(`#sets a[href$="/collections/${s}"]`); if(!a) return 0; for(const i of a.querySelectorAll('img')) if(i.dataset.src) i.src=i.dataset.src; const mark=document.querySelector('.mark svg').cloneNode(true); mark.setAttribute('width',34); mark.setAttribute('height',34);
          const [t,line,look]=a.children, box=document.createElement('div'), say=document.createElement('div'), foot=document.createElement('p'), word=document.createElement('span'); word.append(...document.querySelector('.mark b').cloneNode(true).childNodes); word.style.cssText='font:400 30px/1 var(--serif);color:var(--ink)'; foot.append(mark,word); say.append(t,line,foot); box.append(say,look); box.id='sets'; box.className='grid'; say.id='say'; document.body.replaceChildren(box);
          const css=document.createElement('style'); css.textContent=`body{width:1200px;height:630px;overflow:hidden}*{animation:none!important}#sets{display:grid!important;margin:0!important;width:1200px;grid-template-columns:430px 1fr;gap:44px;padding:60px 56px 56px 64px;height:630px;box-sizing:border-box}#say{display:flex;flex-direction:column;order:-2}#sets b{font:400 60px/1.08 var(--serif);text-wrap:balance;display:block}#sets b small{display:block;margin:14px 0 0;font-size:24px}#sets .line{font-size:27px;line-height:37px;margin-top:20px!important;color:var(--soft);text-wrap:pretty}#sets p{margin-top:auto;display:flex;align-items:center;gap:13px;font-size:25px}#sets .look{aspect-ratio:auto;margin:0;height:514px;order:0}#sets .look img:nth-of-type(1){width:92%}#sets .look img:nth-of-type(2){width:54%}#sets .islet{width:calc(var(--w)*1)!important;height:calc(var(--h)*1)!important}`; document.head.append(css); return 1; }''',s)
        if not ok: print('no such collection:',s); continue
        g.wait_for_timeout(900); Image.open(io.BytesIO(g.screenshot())).convert('RGB').save(out/f'{s}.jpg',quality=84,optimize=True,progressive=True); print(s,(out/f'{s}.jpg').stat().st_size//1000,'KB')
    b.close()
