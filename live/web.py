"""Builds ../web/public from ../site. With "deploy" it puts that on the branch "live" on GitHub, from where Vercel puts it on roamhub.dev, and checks that it is there.
The branch is always one single commit with nothing but the built site, and main holds only what people wrote. GitHub may still keep older versions of the branch and show them to whoever knows their address: so publish from a private project (where roamhub.dev comes from today), never from a public one."""
import base64,hashlib,html,json,os,pathlib,re,shutil,subprocess,sys,tempfile,time,urllib.request,urllib.parse
root=pathlib.Path(__file__).resolve().parent.parent; site,web=root/'site',root/'web'; base='/'; out=web/'public'
def git(*a,may_fail=False,**env):
    r=subprocess.run(['git',*a],cwd=root,capture_output=True,text=True,timeout=300,env={**os.environ,**env})
    if r.returncode and not may_fail: print(r.stderr[-400:]); sys.exit(1)
    return '' if r.returncode else r.stdout.strip()
DEPLOY='deploy' in sys.argv; SAY=sys.argv[2] if DEPLOY and len(sys.argv)>2 else 'Update'; AUTO=bool(os.environ.get('GITHUB_ACTIONS')); LIVE='refs/remotes/origin/live'
if DEPLOY:
    git('fetch','-q','origin','main'); git('fetch','-q','origin','+refs/heads/live:'+LIVE,may_fail=True) # live is not there before the very first time
    if AUTO and git('rev-parse','HEAD')!=git('rev-parse','origin/main'): # somebody changed the site while this update ran: build the newest
        git('reset','-q','--hard','origin/main'); sys.exit(subprocess.run([sys.executable,*sys.argv]).returncode)
    if not AUTO: # by hand: with the newest of what the updates write, as it is published
        for f in re.findall(r'^/site/(\S+)$',(root/'.gitignore').read_text(),re.M):
            if now:=git('show',f'{LIVE}:web/public/{f}',may_fail=True): (site/f).write_text(now+'\n')
shutil.rmtree(web/'public',ignore_errors=True); shutil.copytree(site,out)
def swap(f,pat,new,least):
    s,n=re.subn(pat,new,(out/f).read_text()); assert n>=least,(f,pat,n); (out/f).write_text(s)
# The page's address has no slash at the end, so its files need whole paths.
swap('index.html',r'\b(href|src)="(?!https?:|#|/)',r'\1="'+base,6)
swap('index.html',r'(<link rel="preload" href="/niphra-serif)',lambda m:(web/'head.html').read_text()+m[1],1)
swap('app.js',r'`img/',f'`{base}img/',1)
swap('app.js',r"src:'badge\.svg'",f"src:'{base}badge.svg'",1)
sys.path.insert(0,str(root/'live')); import pages
made=pages.build(site,out)
import collected; sets,tiles=collected.build(site,out,pages.rows(site)[2]) # collections: a page each and the list on the front page
pack=json.loads(subprocess.run(['node',str(root/'live/pack.mjs'),str(out)],capture_output=True,text=True,check=True,timeout=120).stdout)
subprocess.run(['node',str(root/'live/reach/page.mjs'),str(out)],capture_output=True,check=True,timeout=60) # touch.js: what each plugin can touch
swap('index.html','<!--kinds-->',lambda m:''.join(f'<li><a href="{base}{s}">{html.escape(t)}</a> {n:,}</li>' for t,s,n in made['kinds']),1)
swap('index.html',r'(data-total>)[\d,]+',lambda m:f"{m[1]}{made['n']:,}",1) # the right number before any script runs
swap('index.html','<!--collections-->',lambda m:tiles,1)
swap('index.html','<!--count-->',f"{made['n']:,}",1)
# Fonts are kept for a year by browsers, so a changed font needs a new address too.
mark=lambda f:f+'?v='+hashlib.sha256((out/f).read_bytes()).hexdigest()[:10]
swap('style.css',r'url\(((?:[Nn]iphra|flat)[\w-]+\.(?:woff2|png))\)',lambda m:f'url({mark(m[1])})',11)
swap('index.html',r'(/)(niphra[\w-]+\.woff2)',lambda m:m[1]+mark(m[2]),2)
# The front page carries its style and the theme's line itself: one trip less before anything shows.
css=re.sub(r'/\*.*?\*/|\n\s*','',(out/'style.css').read_text(),flags=re.S).replace('url(','url('+base).replace('url('+base+'"','url("'); theme=(out/'theme.js').read_text().strip()
swap('index.html',r'<link rel="stylesheet" href="[^"]+">',lambda m:f"<style>:root{{--wide:{pack['ratio']['wide'][0]}/{pack['ratio']['wide'][1]};--tall:{pack['ratio']['tall'][0]}/{pack['ratio']['tall'][1]}}}{css}</style>",1)
swap('index.html',r'<script src="[^"]*theme\.js"></script>',lambda m:f'<script>{theme}</script>',1)
swap('index.html',"script-src 'self'",lambda m:"script-src 'self' 'sha256-"+base64.b64encode(hashlib.sha256(theme.encode()).digest()).decode()+"'",1)
assert base64.b64encode(hashlib.sha256(theme.encode()).digest()).decode() in (web/'vercel.json').read_text(),'theme.js changed: put its new sha256 into the Content-Security-Policy of web/vercel.json'
# Each file's address carries its fingerprint, so browsers keep it for good and still get a change at once.
for t,s,n in made['kinds']: swap(s+'.html',r'/style\.css"',f'/style.css?v={hashlib.sha256((out/"style.css").read_bytes()).hexdigest()[:10]}"',1)
for s in sets: swap(s+'.html',r'/(style\.css|collections\.css|collections\.js)"',lambda m:f'/{m[1]}?v={hashlib.sha256((out/m[1]).read_bytes()).hexdigest()[:10]}"',3)
swap('index.html',r'"(/([\w.-]+\.(?:js|css|bin)))"',lambda m:f'"{m[1]}?v={hashlib.sha256((out/m[2]).read_bytes()).hexdigest()[:10]}"',4)
for f,to in (('icon.svg','icon.svg'),('og.png','share-12.png'),('og.png','share-11.png'),('og.png','share-10.png'),('og.png','share-9.png'),('og.png','share-8.png'),('og.png','share-7.png'),('og.png','share-6.png'),('apple-icon.png','apple-icon.png')): shutil.copy(web/f,out/to)
shutil.copytree(web/'cards',out/'cards')
# makers: a page for each plugin and each maker (homes.py). Their style has one address for good, so that a change of it does not change 3,000 pages.
import homes
(out/'page.css').write_text(f":root{{--wide:{pack['ratio']['wide'][0]}/{pack['ratio']['wide'][1]};--tall:{pack['ratio']['tall'][0]}/{pack['ratio']['tall'][1]}}}"+re.sub(r'/\*.*?\*/|\n\s*','',(out/'style.css').read_text()+(site/'page.css').read_text(),flags=re.S))
print('pages',homes.build(site,out,theme,mark))
# No link may lead back to the page it stands on, or to a page that is not there.
for f in [*out.glob('*.html'),*out.glob('collections/*.html'),*list(out.glob('by/*.html'))[:40]]:
    if f.name=='index.html': continue
    for h in set(re.findall(r'<a [^>]*?href="([^"#]*)"',f.read_text())):
        to=html.unescape(h).split('?')[0]; fine=h.startswith(('http','mailto:')) or to.startswith('/') and (to=='/' or (out/urllib.parse.unquote(to[1:])).exists() or (out/(urllib.parse.unquote(to[1:])+'.html')).exists())
        if h and not fine: sys.exit(f'a link that leads nowhere, in {f.relative_to(out)}: {h}')
if not DEPLOY: sys.exit()
if not AUTO: # by hand: what was written goes to main first
    git('add','-A')
    if git('status','--porcelain'): git('commit','-q','-m',SAY)
    if subprocess.run(['git','push','-q','origin','HEAD:main'],cwd=root,capture_output=True,timeout=120).returncode: sys.exit('not pushed: GitHub has newer work, git pull --rebase first')
with tempfile.TemporaryDirectory() as t: # the built site and Vercel's settings, as one commit without a past
    own=dict(GIT_INDEX_FILE=t+'/index'); git('add','-f','web/public','web/vercel.json',**own); tree=git('write-tree',**own)
push=lambda: git('push','-q','--force','origin',git('commit-tree',tree,'-m',SAY)+':refs/heads/live')
if tree==git('rev-parse',LIVE+'^{tree}',may_fail=True): print('nothing changed')
else: push()
if os.environ.get('NOWAIT'): print('pushed'); sys.exit()
for k in range(40): # done only when the public address serves exactly these files
    bad=[]
    for path,f in (('',out/'index.html'),('/app.js',out/'app.js'),('/style.css',out/'style.css'),('/pack.js',out/'pack.js'),('/text.js',out/'text.js'),('/live.js',out/'live.js')):
        try: ok=urllib.request.urlopen(urllib.request.Request('https://roamhub.dev'+path,headers={'User-Agent':'Mozilla/5.0'}),timeout=20).read()==f.read_bytes()
        except Exception as e: ok=False
        if not ok: bad.append(path or 'page')
    if not bad: print('LIVE'); sys.exit()
    if k==15: # Vercel sometimes misses a push: the same files once more
        SAY+=' (again, Vercel missed the last one)'; push()
    time.sleep(5)
print('NOT LIVE:',bad); sys.exit(1)
