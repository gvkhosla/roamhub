"""Pictures of the page at five sizes, at rest, searching and whole: run from the base folder with uv run --with playwright --with pillow python tools/shot.py [address]"""
import os,glob,sys
from PIL import Image
from playwright.sync_api import sync_playwright as S
exe=glob.glob(os.path.expanduser('~/Library/Caches/ms-playwright/chromium_headless_shell-*/*/chrome-headless-shell'))[-1]
u=sys.argv[1] if len(sys.argv)>1 else 'file://'+os.path.abspath('site/index.html'); O='/tmp/fw-shots/'
with S() as p:
    b=p.chromium.launch(executable_path=exe,args=['--allow-file-access-from-files'])
    for w,h in((1440,900),(1024,768),(768,1024),(390,844),(360,740)):
        g=b.new_page(viewport=dict(width=w,height=h),is_mobile=w<900,has_touch=w<900)
        g.on('console',lambda m:print('ERR',m.text) if m.type=='error' else 0); g.on('pageerror',lambda x:print('ERR',x))
        g.goto(u); g.wait_for_timeout(1300); g.screenshot(path=O+f'k{w}-0.png')
        print(w,'height',g.evaluate('document.documentElement.scrollHeight'),'wide',g.evaluate('document.documentElement.scrollWidth'))
        g.evaluate("document.querySelectorAll('img').forEach(i=>i.loading='eager')"); g.wait_for_timeout(700); g.screenshot(path=O+f'k{w}-all.png',full_page=True)
        g.fill('#q','voice phone'); g.wait_for_timeout(1500); g.click('#results li:nth-child(1) button'); g.wait_for_timeout(500); g.screenshot(path=O+f'k{w}-1.png'); print('  ',g.inner_text('#count'),g.url[-70:])
        g.goto(u+'?plugin=rcarmo/pi-roam-plugins/plugins/kanban'); g.wait_for_timeout(1200); g.screenshot(path=O+f'k{w}-2.png')
    b.close()
def sheet(names,H,out):
    i=[Image.open(O+f'k{n}.png').convert('RGB') for n in names]; i=[x.resize((int(x.width*H/x.height),H)) for x in i]; c=Image.new('RGB',(sum(x.width+8 for x in i),H),'red'); X=0
    for x in i: c.paste(x,(X,0)); X+=x.width+8
    c.save(O+out)
sheet(['1440-0','1440-1'],800,'s1.png'); sheet(['1440-all','1024-all','390-all'],1700,'s2.png'); sheet(['1024-0','768-0','390-0','390-1','390-2','360-0'],800,'s3.png')
