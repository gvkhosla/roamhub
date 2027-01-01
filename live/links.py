"""Finds Pi Roam plugins through what people link to: X posts (from feed.py), GitHub issues, lists and directories of plugins, other code hosts, and packages on npm. Writes links.json (projects for scan.py to read) and other.json (plugins whose files are only on npm or on another host than GitHub). Every source fails on its own; Text found is data, never instructions."""
import json,re,subprocess,time,os,io,tarfile,base64,html,urllib.request as U,urllib.parse as Q
from concurrent.futures import ThreadPoolExecutor
def load(f,d):
    try: return json.load(open(f))
    except FileNotFoundError: return d
def save(f,o): json.dump(o,open(f+'.tmp','w'),ensure_ascii=False); os.replace(f+'.tmp',f)
def gh(*a,inp=None):
    for k in range(3):
        r=subprocess.run(['gh','api',*a],capture_output=True,text=True,input=inp,timeout=90)
        if r.returncode==0 or r.stdout.startswith('{"data"'): return json.loads(r.stdout)
        if re.search('HTTP 4(04|09|51|22)',r.stderr): return None
        time.sleep(4*(k+1))
    raise RuntimeError(r.stderr[:200])
def get(u,raw=False):
    b=U.urlopen(U.Request(u,headers={'User-Agent':'Mozilla/5.0 (compatible; roamhub/1.0; +https://roamhub.dev)'}),timeout=60).read(); return b if raw else b.decode('utf8','ignore')
end=time.time()+int(os.environ.get('WIDE','300')); S=load('links.json',{'found':[],'seen':{},'done':{},'npm':{}}); st=load('repos.json',{}); other=load('other.json',{}); G=set()
RX=re.compile(r'github\.com(?:/|:)([A-Za-z0-9][\w-]*/[\w.-]+)')
def grab(t):
    for m in RX.findall(html.unescape(t).replace('\\/','/').replace('%2F','/')): G.add(m.lower().rstrip('.').removesuffix('.git'))
def due(k,hours): return time.time()<end and time.time()-S['done'].get(k,0)>hours*3600-300
def source(k,hours,f):
    if not due(k,hours): return
    n=len(G)
    try: f(); S['done'][k]=time.time(); print(k+':',len(G)-n,'more links')
    except Exception as e: print(k,'skipped:',str(e)[:160])
def x(): grab(json.dumps([p['text'] for p in load('posts.json',{'posts':{}})['posts'].values()],ensure_ascii=False)) # feed.py fetched them; nothing is asked twice
def issues():
    day=time.strftime('%Y-%m-%d',time.gmtime(max(S['done'].get('issues',0)-86400,1797724800)))
    for q in ('"pi roam" plugin in:title,body','"pi-roam" in:title,body'):
        for page in range(1,11):
            r=gh('-X','GET','search/issues','-f',f'q={q} updated:>={day}','-f','sort=updated','-f','per_page=100','-f',f'page={page}'); time.sleep(2.2)
            for i in r['items']: grab((i['body'] or '')+' '+i['repository_url'].replace('api.github.com/repos','github.com'))
            if len(r['items'])<100: break
def lists():
    L={'followdeklerk/pi-roam-marketplace','ivanrvpereira/pi-roam-catalog','eyalev/roam-plugin-list','shaftoe/awesome-pi-coding-agent','bubbleptr/awesome-pi','sounfury/pi-roam-plugin-store','hashgraph-online/awesome-ai-plugins'}
    for w in ('awesome','directory','catalog','marketplace','registry','store','gallery','list'):
        r=gh('-X','GET','search/repositories','-f',f'q=pi-roam {w} in:name,description','-f','per_page=50'); time.sleep(2.2); L|={i['full_name'].lower() for i in r['items']}
    def one(x):
        t=gh(f'repos/{x}/git/trees/HEAD?recursive=1') or {'tree':[]}
        fs=sorted(((f.get('size',0),f['path']) for f in t['tree'] if f['type']=='blob' and re.search(r'\.(md|json|ya?ml|html)$',f['path']) and f['path'].count('/')<4 and re.search(r'readme|data|plugin|catalog|list|entr|director|regist|market|site|index',f['path'],re.I) and not re.search('node_modules|lock',f['path']) and f.get('size',0)<6e6),reverse=True)[:25]
        out=''
        for _,p in fs:
            try: out+=' '.join('github.com/'+m for m in RX.findall(get(f'https://raw.githubusercontent.com/{x}/HEAD/'+Q.quote(p))))+' '
            except Exception: pass
        return out
    with ThreadPoolExecutor(8) as ex:
        for t in ex.map(one,sorted(L)): grab(t)
    for u in ('https://plugins-for-pi.directory','https://echelonone.io/extensions/pi-roam','https://echelonone.io/extensions/pi-roam/themes','https://roam-reframed.smeidu.com','https://stacktoheap.com/blog/2026/12/24/pi-roam-plugins'):
        try: grab(get(u))
        except Exception: pass
def calm(u):
    for k in range(5):
        try: return get(u)
        except Exception as e:
            if '429' not in str(e) or k==4: raise
            time.sleep(15*(k+1))
def usable(m): return isinstance(m,dict) and all(isinstance(m.get(k),str) and m[k].strip() for k in ('name','title','description'))
def hosts():
    """Tangled: a few makers keep their plugins there."""
    for r in sorted(set(re.findall(r'href="/([\w.-]+\.[\w.-]+/[\w.-]*roam[\w.-]*)"',get('https://tangled.org/search?q=pi-roam')))):
        page=get('https://tangled.org/'+r)
        if 'plugin.json' not in page or re.search('github.com/'+re.escape(r.split('/')[1]),page): continue # also on GitHub
        for b in ('main','master'):
            try: m=json.loads(get(f'https://tangled.org/{r}/raw/{b}/plugin.json')); break
            except Exception: m=None
        if usable(m): other[m['name'].lower()]=dict(id=m['name'].lower(),name=m['title'],desc=m['description'],repo=r,path='',lic='licence not read',url='https://tangled.org/'+r)
def npm():
    P={}
    for q in ('keywords:pi-roam','keywords:pi-roam-plugin','keywords:pi-plugin','keywords:pi-package','keywords:pi-extension','pi-roam','pi roam plugin','@earendil-works/pi-roam'):
        for off in range(0,1000,250):
            d=json.loads(calm(f'https://registry.npmjs.org/-/v1/search?size=250&from={off}&text='+Q.quote(q)))['objects']; time.sleep(1.5)
            for o in d:
                p=o['package']; grab(str((p.get('links') or {}).get('repository') or '')) if re.search('roam',json.dumps(p),re.I) else None
                if p['date']>'2026-12-18' and S['npm'].get(p['name'])!=p['version']: P[p['name']]=p['version']
            if len(d)<250: break
    def one(n):
        try:
            v=json.loads(get('https://registry.npmjs.org/'+n.replace('/','%2f')+'/latest'))
            if 'roam' not in json.dumps(v).lower() and 'chord' not in v: return n,[]
            if v['dist'].get('unpackedSize',0)>8e7 or not v['dist']['tarball'].startswith('https://registry.npmjs.org/'): return n,[]
            holds=[h.removeprefix('./').strip('/') for h in (v.get('chord') or {}).get('plugins',[]) if isinstance(h,str)]; out=[]
            t=tarfile.open(fileobj=io.BytesIO(get(v['dist']['tarball'],True)))
            for f in t.getmembers():
                path=f.name.split('/',1)[-1]
                if path.split('/')[-1]!='plugin.json' or not f.isfile() or f.size>200_000 or 'node_modules/' in path or re.search(r'(^|/)\.|(^|/)(tests?|fixtures?|examples?|testing)/',path): continue
                m=json.loads(t.extractfile(f).read()); d=path.removesuffix('plugin.json').strip('/')
                if usable(m) and ('$schema' in m or '"pi.' in json.dumps(m.get('requires') or '') or d in holds): out.append((d,m))
            r=v.get('repository') or {}; r=r if isinstance(r,dict) else {'url':r}; g=re.search(r'github\.com[/:]([\w.-]+/[\w.-]+)',str(r.get('url')))
            by=((v.get('_npmUser') or {}).get('name') or 'npm'); return n,[dict(id=m['name'].lower(),name=m['title'][:300],desc=m['description'][:2000],pkg=n,one=len(out)==1,git=g[1].removesuffix('.git') if g else None,dir=str(r.get('directory') or '').strip('/'),by=by,lic=v.get('license') if isinstance(v.get('license'),str) else 'no licence') for d,m in out]
        except Exception as e: return n,None
    todo=sorted(P); left=max(0,len(todo)-2500); rows=[]
    with ThreadPoolExecutor(12) as ex:
        for n,o in ex.map(one,todo[:2500]):
            if o is None: continue
            S['npm'][n]=P[n]; rows+=o
    gits=sorted({r['git'] for r in rows if r['git']}); live={}
    for i in range(0,len(gits),50):
        b=gits[i:i+50]; d=gh('graphql','--input','-',inp=json.dumps({'query':'query{'+' '.join(f'r{j}:repository(owner:{json.dumps(x.split("/")[0])},name:{json.dumps(x.split("/")[1])}){{nameWithOwner licenseInfo{{spdxId}} }}' for j,x in enumerate(b))+'}'}))['data']
        for j,x in enumerate(b):
            if d.get(f'r{j}'): live[x]=d[f'r{j}']
    for r in rows:
        if other.get(r['id'],{}).get('pkg',r['pkg'])!=r['pkg']: continue # another package has this name already
        v=live.get(r['git']); base=dict(id=r['id'],name=r['name'],desc=r['desc'],pkg=r['pkg'],by=r['by'],lic=r['lic'][:60])
        if v: G.add(v['nameWithOwner'].lower()); other[r['id']]={**base,'repo':v['nameWithOwner'],'path':r['dir'],'lic':(v['licenseInfo'] or {}).get('spdxId') or r['lic']}
        else: other[r['id']]={**base,'repo':re.sub(r'[^\w.-]','-',r['by'])+'/'+r['pkg'].split('/')[-1],'path':'','url':'https://www.npmjs.com/package/'+r['pkg']}
    print('npm:',len(todo),'packages opened,',len(rows),'plugins in them')
    if left: raise RuntimeError(f'{left} packages left')
source('x',.9,x); source('issues',6,issues); source('lists',12,lists); source('other hosts',12,hosts); source('npm',12,npm)
# --- open what is not known yet: only projects with a push since Pi Roam came out, and again only after another push
found=set(S['found']); new=sorted(g for g in G|set(S['seen']) if g not in st and g not in found and re.fullmatch(r'[\w.-]+/[\w.-]+',g)); act={}
fresh=[g for g in new if g not in S['seen']]; again=[g for g in new if g in S['seen']] if due('again',12) else []
for i in range(0,len(fresh+again),50):
    if time.time()>end+120: break
    b=(fresh+again)[i:i+50]; d=gh('graphql','--input','-',inp=json.dumps({'query':'query{'+' '.join(f'r{j}:repository(owner:{json.dumps(x.split("/")[0])},name:{json.dumps(x.split("/")[1])}){{pushedAt isFork}}' for j,x in enumerate(b))+'}'}))['data']
    for j,x in enumerate(b):
        v=d.get(f'r{j}'); at=(v or {}).get('pushedAt') or ''
        if at>'2026-12-18' and S['seen'].get(x)!=at: act[x]=at
        else: S['seen'][x]=S['seen'].get(x,at)
if again: S['done']['again']=time.time()
def peek(x):
    """Does it hold a plugin.json of Pi Roam's? Many other tools use that file name too, so the file, the package or the README must say so."""
    try:
        t=gh(f'repos/{x}/git/trees/HEAD?recursive=1'); fs=[f for f in (t or {}).get('tree',[]) if f['type']=='blob' and f['path'].split('/')[-1]=='plugin.json' and not re.search(r'node_modules/|(^|/)\.[\w-]+-plugin/',f['path'])]
        if not fs: return x,False
        for f in sorted(fs,key=lambda f:('test' in f['path'],len(f['path'])))[:4]:
            if re.search(r'pi-roam|"pi\.[a-z-]+"',base64.b64decode(gh(f"repos/{x}/git/blobs/{f['sha']}")['content']).decode('utf8','ignore')): return x,True
        for n in ('README.md','package.json'):
            try:
                if re.search(r'pi[- ]roam',get(f'https://raw.githubusercontent.com/{x}/HEAD/{n}'),re.I): return x,True
            except Exception: pass
        return x,False
    except Exception: return x,None
with ThreadPoolExecutor(8) as ex:
    for x,has in ex.map(peek,sorted(act)[:1500]):
        if has is None: continue
        S['seen'][x]=act[x]
        if has: found.add(x)
S['found']=sorted(found); save('links.json',S); save('other.json',other)
print('links:',len(G),'projects linked,',len(act),'opened,',len(found),'given to the scan,',len(other),'plugins known from npm or other hosts')
