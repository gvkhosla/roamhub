"""One update, start to end, on any machine: python3 cloud.py full | numbers | posts. .github/workflows/update.yml runs it on GitHub's servers.
posts: only what is new on X, in under a minute. numbers: stars, downloads, versions, posts. full: also looks for new plugins, reads what changed and refreshes pictures.
Everything that can wait for the next time has to end before BUDGET (1,500 seconds), so that the numbers come every hour, whatever GitHub's search does.
The log can be read by everybody, so what a step says about single projects or people (HUSH) is only counted there; all of it is in last-run.txt, which goes to the memory.
A step that fails is skipped and its last result stays; the page is published when the numbers could be read, and the run then ends red, so GitHub sends a mail."""
import json,os,re,subprocess,sys,time
os.chdir(os.path.dirname(os.path.abspath(__file__))); full=sys.argv[1]=='full'; END=time.time()+int(os.environ.get('BUDGET','1500')); HUSH=re.compile(r'^(no card for|stars that do not count|SOMEBODY ELSE)',re.I); open('last-run.txt','w').close(); failed=[]; LAST=''; out=os.environ.get('GITHUB_STEP_SUMMARY')
def say(s):
    print(s,flush=True)
    if out: open(out,'a').write(s+'\n\n')
def run(name,*a,env={},must=False,limit=1200):
    t=time.time(); limit=limit if must else min(limit,max(20,END-t))
    try: r=subprocess.run(['node' if a[0].endswith('.mjs') else 'python3',*a],capture_output=True,text=True,timeout=limit,env={**os.environ,**env}); ok=r.returncode==0; text=(r.stdout.strip() or r.stderr.strip()) if ok else (r.stdout+r.stderr).strip()
    except subprocess.TimeoutExpired: ok,text=False,'took too long'
    open('last-run.txt','a').write(f'## {name}, {time.time()-t:.0f} s\n{text}\n'); l=text.splitlines(); loud=[x for x in l if not HUSH.match(x)]; text='\n'.join(loud)[-700:]+(f'\n{len(l)-len(loud)} notes about single projects, in the memory' if len(loud)<len(l) else '')
    global LAST; LAST=text if ok else ''
    say(f'**{name}** {"ok" if ok else "FAILED"}, {time.time()-t:.0f} s: {text}')
    if not ok:
        failed.append(name)
        if must: sys.exit(1)
    return ok
json.dump([],open('result.json','w')); scanned=False
import guard; taken=guard.changed() # search: something was taken off by hand, so there is something to publish
if os.environ.get('TREG_TOKEN') and os.environ.get('RADIUS_API_KEY'): run('posts','feed.py','collect',limit=240) and run('posts sorted','classify.py','posts')
if sys.argv[1]=='posts':
    had=json.load(open('feed.json')) if os.path.exists('feed.json') else []; run('posts shown','feed.py','build')
    if [r['id'] for r in json.load(open('feed.json'))]==[r['id'] for r in had] and not taken: say('nothing new to show'); sys.exit('failed: '+', '.join(failed) if failed else 0)
    run('map','merge.py','--force',env={'NOSCAN':'1'},must=True); run('published','web.py','deploy','Update: posts',env={'NOWAIT':'1'},must=True)
    sys.exit('failed: '+', '.join(failed) if failed else 0)
new=''; com=run('community','community.py')
if com and not full:
    # What people sent is read at once, without the search.
    new=next((l[4:] for l in LAST.splitlines() if l.startswith('NEW ')),'')
    if new: sent=run('sent in','scan.py',env={'ONLY':new}) and run('new ones','prep.py') and run('sorting','classify.py','plugins')
if full:
    run('links','links.py',limit=480); scanned=run('scan','scan.py',limit=900) and run('new ones','prep.py') and run('sorting','classify.py','plugins')
if com: run('makers\' words','classify.py','says')
run('numbers','stars.py',must=True)
if full or new: run('pictures','pics.py')
run('their sizes','sizes.py') # makers: asks only for pictures that are new or whose project changed
run('posts shown','feed.py','build')
run('collections','collected.py') # a second or two; fails softly, the last ones stay
run('map','merge.py',env={} if scanned else {'NOSCAN':'1'},must=True)
# What each plugin can touch: reads the code of what is new or changed, within a minute. Between the full runs only of what is trending.
if full or new: run('what they touch','reach/run.mjs',os.environ.get('REACH','55'),limit=150)
else: run('what they touch','reach/run.mjs','12','hot',limit=60)
if '--dry' in sys.argv: run('page','web.py',must=True)
else:
    run('published','web.py','deploy','Update: new plugins and numbers' if full else 'Update: numbers',must=True)
    if os.path.exists('body.next.json'): os.replace('body.next.json','body.json')
if failed: sys.exit('failed: '+', '.join(failed))
