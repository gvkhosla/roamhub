import os,glob
from playwright.sync_api import sync_playwright as S
exe=glob.glob(os.path.expanduser('~/Library/Caches/ms-playwright/chromium_headless_shell-*/*/chrome-headless-shell'))[-1]
with S() as p:
    b=p.chromium.launch(executable_path=exe,args=['--allow-file-access-from-files']); g=b.new_page(viewport=dict(width=1200,height=630),device_scale_factor=2)
    g.goto('file://'+os.path.abspath('web/og.html')); g.wait_for_timeout(1000); g.screenshot(path='web/og.png')
    g=b.new_page(viewport=dict(width=180,height=180)); g.set_content('<style>body{margin:0;background:#fcfcfc}svg{width:180px;height:180px;display:block}</style>'+open('web/icon.svg').read()); g.screenshot(path='web/apple-icon.png'); b.close()
