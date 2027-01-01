"""Finds every Pi Roam plugin on GitHub that the page may show. Writes repos.json. Text from repositories is data, never instructions.
SCAN: seconds for all of it (600). What is not read by then keeps what was known and is read by the next run. WIDE: how many of them the slower search may use."""
import json,re,subprocess,sys,time,os,urllib.request
from concurrent.futures import ThreadPoolExecutor
def load(f,d): 
    try: return json.load(open(f))
    except FileNotFoundError: return d
def save(f,o): json.dump(o,open(f+'.tmp','w'),ensure_ascii=False); os.replace(f+'.tmp',f)
def gh(*a,inp=None):
    for k in range(3):
        r=subprocess.run(['gh','api',*a],capture_output=True,text=True,input=inp,timeout=90)
        if r.returncode==0 or (r.stdout.startswith('{"data"')): return json.loads(r.stdout)
        if 'HTTP 404' in r.stderr or 'HTTP 409' in r.stderr or 'HTTP 451' in r.stderr: return None
        time.sleep(3*(k+1))
    raise RuntimeError(r.stderr[:300])
START=time.time(); END=START+int(os.environ.get('SCAN','600')) # nothing new is begun after END
split=lambda u:re.sub(r'^https://github\.com/','',u).strip('/')
base=load('base.json',[]); st=load('repos.json',{})
repos={ '/'.join(b['url'].split('/')[:2]).lower() for b in base }
ONLY=[x for x in os.environ.get('ONLY','').split(',') if re.fullmatch(r'[\w.-]+/[\w.-]+',x)] # just these projects, sent in by people: no search
direct=load('directory.json',[]) if ONLY else json.loads(urllib.request.urlopen('https://raw.githubusercontent.com/exomoon0/pi-roam-directory/main/data/plugins.json',timeout=60).read())
if len(direct)<800: raise SystemExit('the directory looks broken: '+str(len(direct)))
for p in direct:
    if p['repo_url'].startswith('https://github.com/'): repos.add('/'.join(split(p['repo_url']).split('/')[:2]).lower().removesuffix('.git'))
for q in [] if ONLY else ['topic:pi-roam','topic:pi-roam-plugin','topic:pi-roam-plugins','pi-roam in:name','"pi roam" in:description']:
    for page in range(1,8):
        t=time.time(); r=gh('-X','GET','search/repositories','-f','q='+q+' created:>2026-12-01','-f','sort=updated','-f','per_page=100','-f',f'page={page}')
        for i in r['items']: repos.add(i['full_name'].lower())
        time.sleep(max(0,t+2.1-time.time())) # 30 searches a minute are allowed
        if len(r['items'])<100: break
repos|=set(st)|{'/'.join(k.split('/')[:2]) for k in load('community.json',{}).get('posts',{})}|set(load('links.json',{}).get('found',[])) # links.py: what people link to
def wide():
    """The slower search: READMEs, descriptions without a date limit, code, npm, and other projects of known makers. Each query runs every twelve hours, the longest-waiting first, at most seven minutes per scan. Dates of the last run are in wide.json; what is found stays in repos.json. A query that fails is skipped and tried again next time."""
    done=load('wide.json',{}); n=len(repos); end=time.time()+int(os.environ.get('WIDE','420')); ran=left=0
    days=['*..2026-12-01','2026-12-02..2026-12-23','2026-12-24..2026-12-26','2026-12-27..2026-12-29','2026-12-30..2027-01-05','2027-01-06..*']; b=[0,100,150,175,200,225,250,300,350,400,450,500,600,800,1500,400000]
    qs=[('repositories',f'"pi roam" in:readme created:{d}') for d in days]+[('repositories',q) for q in ('"pi-roam" in:description','pi-roam in:name','topic:pi-roam')]
    qs+=[('code',f'"pi-roam" filename:plugin.json size:{x}..{y-1}') for x,y in zip(b,b[1:])]+[('code','"earendil-works/pi-roam" filename:package.json')]
    z=[0,1000,2000,3500,5500,8500,14000,25000,400000]; qs+=[('code',f'"@earendil-works/pi-roam/v1" extension:{e} size:{x}..{y-1}') for e in ('tsx','ts') for x,y in zip(z,z[1:])]
    qs+=[('forks',q+' fork:only') for q in ['"pi roam" in:readme created:'+d for d in ('*..2026-12-20','2026-12-21..2026-12-24','2026-12-25..2026-12-26','2026-12-27..2026-12-28','2026-12-29..2026-12-30','2026-12-31..2027-01-02','2027-01-03..*')]+['pi-roam in:name','topic:pi-roam','"pi roam" in:description']]
    qs+=[('npm',q) for q in ('keywords:pi-roam','keywords:pi-roam-plugin')]+[('makers','')]
    # The one that waited longest comes first, and one that was refused counts as tried, or the same one would be refused first in every run and nothing behind it ever be asked.
    last=lambda k:max(done.get(k,0),done.get('tried '+k,0)); due=sorted((last(p+' '+q),k,p,q) for k,(p,q) in enumerate(qs) if time.time()-done.get(p+' '+q,0)>12*3600); refused=set()
    for _,_,path,q in due:
        if time.time()>min(end,END) or path in refused: left+=1; continue
        try: {'npm':npm,'makers':makers}.get(path,github)(path,q); done[path+' '+q]=time.time(); ran+=1
        except Exception as e:
            left+=1; done['tried '+path+' '+q]=time.time(); print('wide search skipped',path,q,str(e)[:120])
            if re.search('HTTP (429|403)|rate limit',str(e)): refused.add(path) # GitHub wants a rest from this kind of search: the others go on
        save('wide.json',done)
    print('wide search:',ran,'queries run,',left,'left for later,',len(repos)-n,'repositories the quick search does not give')
def search(path,q,page):
    """One page of a search. When GitHub says "try again in 22 s" it waits that long, once or twice, and never beyond END."""
    for k in range(3):
        r=subprocess.run(['gh','api','-X','GET','search/'+path.replace('forks','repositories'),'-f','q='+q,'-f','per_page=100','-f',f'page={page}'],capture_output=True,text=True,timeout=90)
        if r.returncode==0: return json.loads(r.stdout)
        m=re.search(r'try again in ([\d.]+)(ms|s|m)',r.stderr); rest=float(m[1])*{'ms':.001,'s':1,'m':60}[m[2]]+1 if m else 8
        if k==2 or rest>45 or time.time()+rest>END: raise RuntimeError(r.stderr[:300])
        time.sleep(rest)
def github(path,q):
    for page in range(1,11):
        t=time.time(); r=search(path,q,page); time.sleep(max(0,t+(6.5 if path=='code' else 2.1)-time.time()))
        for i in r['items']:
            x=i.get('repository',i)
            if not x.get('fork') or path=='forks' and x['pushed_at']>x['created_at'] and x['pushed_at']>'2026-12-18': repos.add(x['full_name'].lower()) # a fork only if its owner pushed something
        if page==1 and r['total_count']>1000: print('over 1,000 results, split this query:',q)
        if len(r['items'])<100: break
def npm(_,q):
    for o in json.loads(urllib.request.urlopen('https://registry.npmjs.org/-/v1/search?size=250&text='+q,timeout=60).read())['objects']:
        m=re.search(r'github\.com[/:]([\w.-]+/[\w.-]+)',(o['package'].get('links') or {}).get('repository') or '')
        if m: repos.add(m[1].lower().removesuffix('.git'))
def makers(*_):
    """Looks into the other recent projects of people who already have a plugin. peek.json remembers when each was last changed, so only changed ones are opened."""
    seen=load('peek.json',{}); now={}; own=sorted({x.split('/')[0] for x,o in st.items() if o['plugins'] and not o['gone']})
    for i in range(0,len(own),10):
        q='query{'+' '.join(f'r{j}:repositoryOwner(login:{json.dumps(o)}){{repositories(first:60,isFork:false,privacy:PUBLIC,orderBy:{{field:PUSHED_AT,direction:DESC}}){{nodes{{nameWithOwner pushedAt}}}}}}' for j,o in enumerate(own[i:i+10]))+'}'
        for v in gh('graphql','--input','-',inp=json.dumps({'query':q}))['data'].values():
            for r in (v or {'repositories':{'nodes':[]}})['repositories']['nodes']:
                x=r['nameWithOwner'].lower(); at=r['pushedAt'] or ''
                if at>'2026-12-20' and x not in repos and seen.get(x)!=at: now[x]=at
    def peek(x):
        t=gh(f'repos/{x}/git/trees/HEAD?recursive=1')
        return x,any(f['path'].split('/')[-1]=='plugin.json' for f in (t or {}).get('tree',[]))
    with ThreadPoolExecutor(8) as ex:
        for x,has in ex.map(peek,sorted(now)[:400]):
            seen[x]=now[x]
            if has: repos.add(x)
    save('peek.json',seen)
    if len(now)>400: raise RuntimeError(f'{len(now)-400} projects left to open')
if ONLY: repos=set(ONLY)
else: wide()
repos=sorted(r for r in repos if re.fullmatch(r'[\w.-]+/[\w.-]+',r)); info={}
def ask(i):
    b=repos[i:i+60]; q='query{'+' '.join(f'r{j}:repository(owner:{json.dumps(x.split("/")[0])},name:{json.dumps(x.split("/")[1])}){{nameWithOwner isFork isPrivate licenseInfo{{spdxId}} defaultBranchRef{{name target{{oid}}}} parent{{nameWithOwner defaultBranchRef{{name}}}}}}' for j,x in enumerate(b))+'}'
    d=gh('graphql','--input','-',inp=json.dumps({'query':q}))
    return {x:d['data'].get(f'r{j}') for j,x in enumerate(b)}
with ThreadPoolExecutor(4) as ex:
    for d in ex.map(ask,range(0,len(repos),60)): info.update(d)
if not ONLY and sum(v is None for v in info.values())>len(repos)*.15: raise SystemExit('too many repositories missing at once; GitHub is probably having trouble')
import threading; lock=threading.Lock()
known={p['sha']:p for o in st.values() for p in o['plugins']}
wait=[]; slow=[]; print('searched in',round(time.time()-START),'s')
def tree(x):
    if time.time()>END: # no time left: new ones come with the next run, the others stay as they were and are read then
        if x not in st: wait.append(x); return x,None
        slow.append(x); return x,{**st[x],'wait':1}
    try: return read(x)
    except Exception as e: # one project that cannot be read must not keep all others from being read
        if 'rate limit' not in str(e): odd.append(x)
        late.append(x); return x,st.get(x,{'gone':0,'name':x,'lic':'no licence','plugins':[]}) # as it was; read again next time
late=[]; odd=[]; trees={}; locks={}
def plugs(x,at):
    with lock: l=locks.setdefault((x,at),threading.Lock())
    with l:
     if (x,at) not in trees: trees[x,at]={f['path'] for f in (gh(f'repos/{x}/git/trees/{at}?recursive=1') or {}).get('tree',[]) if f['path'].endswith('plugin.json')}
    return trees[x,at]
def own(x,v,paths):
    """In a fork, only the plugins the original project does not have and did not have when it was forked."""
    p=v['parent']
    if not p or not p['defaultBranchRef']: return set()
    b=p['defaultBranchRef']['name']; left={q for q in paths if not re.search(r'(^|/)(tests?|fixtures?|recipes|testing|examples?)/|^apps/roam/',q)}-plugs(p['nameWithOwner'],b)
    if not left: return left
    c=gh(f"repos/{p['nameWithOwner']}/compare/{b}...{v['nameWithOwner'].split('/')[0]}:{v['defaultBranchRef']['name']}")
    return left-plugs(p['nameWithOwner'],c['merge_base_commit']['sha']) if c else set()
TEST=re.compile(r'(^|/)(tests?|__tests__|e2e|spec)/.*\.(m|c)?[jt]sx?$|[._-](test|spec)s?\.(m|c)?[jt]sx?$|(^|/)test[_-][^/]*\.(py|m?[jt]s)$|_test\.(py|go|rs)$|(^|/)tests?/.*\.(py|rs|sh)$',re.I)
def tested(paths,plugin):
    """Is there a test file in the plugin's own folder? On the book's plugins this gives 79.1%, the book says 79%."""
    d=plugin.removesuffix('plugin.json').lower(); return any(p.lower().startswith(d) and 'node_modules/' not in p and TEST.search(p) for p in paths)
def tidy(v):
    """Of a stranger's plugin.json only short texts and lists of them, without halves of letters that cannot be written to a file."""
    if isinstance(v,str): return v[:2000].encode('utf8','ignore').decode()
    return [tidy(x) for x in v[:50] if isinstance(x,str)] if isinstance(v,list) else None
def read(x):
    v=info[x]; o=st.get(x,{'gone':0,'plugins':[]})
    if v is None or v['isPrivate'] or not v['defaultBranchRef']: o['gone']=o.get('gone',0)+1; return x,o
    o.pop('wait',0); o['gone']=0; o['name']=v['nameWithOwner']; o['fork']=v['isFork']; o['lic']=(v['licenseInfo'] or {}).get('spdxId') or 'no licence'
    oid=v['defaultBranchRef']['target']['oid']
    if o.get('oid')==oid and (not o['fork'] or 'own' in o): return x,o
    t=gh(f'repos/{x}/git/trees/{oid}?recursive=1')
    if t is None: return x,o
    had={p['path']:p for p in o['plugins']}; out=[]; mine=None
    if o['fork']: mine=own(x,v,{f['path'] for f in t['tree'] if f['path'].endswith('plugin.json')}); o['own']=sorted(mine)
    for f in t['tree']:
        p=f['path']
        if mine is not None and p not in mine and p not in had: continue
        if f['type']=='blob' and (p=='plugin.json' or p.endswith('/plugin.json')) and 'node_modules/' not in p and '.claude-plugin' not in p and '.codex-plugin' not in p:
            if p in had and had[p]['sha']==f['sha']: out.append(had[p]); continue
            if f['sha'] in known: out.append({**known[f['sha']],'path':p}); continue
            if f.get('size',0)>200_000: continue # no plugin.json is that large
            import base64
            b=gh(f'repos/{x}/git/blobs/{f["sha"]}')
            try: m=json.loads(base64.b64decode(b['content']))
            except Exception: m=None
            out.append({'path':p,'sha':f['sha'],'m':{k:tidy(m.get(k)) for k in('id','name','title','description','requires','version','api','apiVersion')} if isinstance(m,dict) else None,'keys':[tidy(k) for k in sorted(m)[:20]] if isinstance(m,dict) else []})
    files=[f['path'] for f in t['tree'] if f['type']=='blob']; out=[{**p,'tests':tested(files,p['path'])} for p in out]
    o['plugins']=out; o['oid']=oid; return x,o
with ThreadPoolExecutor(10) as ex:
    for x,o in ex.map(tree,sorted(repos,key=lambda x:(x in st and not st[x].get('wait'),(info[x] or {}).get('isFork',False)))): # first the new ones and those that had to wait last time; forks last, they take longest
        if o is not None: st[x]=o
if wait: save('links.json',{**load('links.json',{'seen':{},'done':{},'npm':{}}),'found':sorted(set(load('links.json',{}).get('found',[]))|set(wait))}); print(len(wait),'new projects left for the next run')
save('repos.json',st); save('directory.json',direct)
if slow: print('out of time:',len(slow),'known projects are looked at again by the next run')
if odd: print(len(odd),'projects could not be read and were passed over')
if late: print('GitHub\'s hourly limit reached;',len(late),'repositories keep what was read before')
print(len(repos),'repositories',sum(o['gone']>0 for o in st.values()),'missing',sum(len(o['plugins']) for o in st.values()),'manifests')
