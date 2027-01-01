"""Draws web/cards/<kind>.png, the picture a shared plugin page shows when the plugin has none of its own: one for each kind, its island. And isles-*.png, the archipelago at the foot of those pages; when it changes shape, its measures go into site/page.css. Run by hand from the base folder when the look or a kind changes, not with every update: uv run --with playwright --with pillow python tools/cards.py"""
import base64,glob,io,os,re,json
from PIL import Image
from playwright.sync_api import sync_playwright as S
T=json.loads(re.search(r'const TERR = (\[.*?\]);',open('site/app.js').read())[1]); os.makedirs('web/cards',exist_ok=True)
exe=glob.glob(os.path.expanduser('~/Library/Caches/ms-playwright/chromium_headless_shell-*/*/chrome-headless-shell'))[-1]
with S() as p:
    b=p.chromium.launch(executable_path=exe,args=['--allow-file-access-from-files']); g=b.new_page(viewport=dict(width=1200,height=630)); g.goto('file://'+os.path.abspath('web/card.html')); g.wait_for_timeout(800)
    for t,name in enumerate(T):
        r=g.evaluate('([t,n])=>card(t,n)',[t,name]); f='web/cards/'+'-'.join(re.findall('[a-z0-9]+',name.lower()))+'.png'
        Image.open(io.BytesIO(g.screenshot())).convert('RGB').quantize(128,dither=0).save(f,optimize=True); print(name,r,os.path.getsize(f))
    for shape,wide in (('wide',1.45),('tall',.42)):
        for night in (False,True):
            d,w,h=g.evaluate('([w,n])=>whole(w,n)',[wide,night]); f=f'web/cards/isles-{shape}-{"night" if night else "day"}.png'; i=Image.open(io.BytesIO(base64.b64decode(d.split(',')[1]))); i.quantize(160,method=2,dither=0).save(f,optimize=True); print(shape,f'--i{shape}:{w}/{h}',os.path.getsize(f))
    b.close()
