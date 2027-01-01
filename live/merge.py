"""Takes the labels, gives every new plugin a hexagon, checks the result and writes live.js. Prints SAME, CHANGED or FAIL."""
import json,re,sys,math,os,datetime as D
from collections import defaultdict,deque
def load(f,d):
    try: return json.load(open(f))
    except FileNotFoundError: return d
def save(f,o): json.dump(o,open(f+'.tmp','w'),ensure_ascii=False); os.replace(f+'.tmp',f)
def fail(s): print('FAIL',s); sys.exit(1)
base=load('base.json',[]); repos=load('repos.json',{}); cand=load('candidates.json',{}); lab=load('labels.json',{}); st=load('state.json',{'cells':{},'new':{},'miss':{},'exempt':None})
for id,name,a in load('result.json',[]): lab[id]=dict(words=name,**a)
save('labels.json',lab)
now=D.datetime.now(D.timezone.utc); group={b['t']:b['g'] for b in base}
# --- which of the book's plugins are gone: missing in three checks in a row
seen={str((p['m'] or {}).get('name')).lower() for o in repos.values() if not o['gone'] for p in o['plugins']}
miss=[b['id'] for b in base if b['id'].lower() not in seen]
if st['exempt'] is None: st['exempt']=[i for i in miss if not repos.get('/'.join(next(b for b in base if b['id']==i)['url'].lower().split('/')[:2]),{}).get('gone')]
miss=[i for i in miss if i not in st['exempt']]; once=0 if os.environ.get('NOSCAN') else 1; st['miss']={i:st['miss'].get(i,0)+once for i in miss} # only a new look counts
gone={i for i,n in st['miss'].items() if n>=3}
import guard; taken=guard.off(); off={x['what'] for x in taken if '/' not in x['what']} # search: taken off by hand, at once (off.json). Its place on the map waits for it
off|={b['id'] for b in base if b['id'].lower() in off}
# --- the new ones
want={n:c for n,c in cand.items() if n in lab and lab[n]['real']>=.5 and lab[n]['bad']<.5}
for n,c in want.items():
    o=st['new'].get(n,{}); t=lab[n]['t'] if o.get('guess') else o.get('t',lab[n]['t'])
    if o and t!=o['t']: st['cells'].pop(n,None) # sorted better than the guess: it moves
    st['new'][n]={**c,'t':t,**({'guess':1} if lab[n].get('guess') else {}),'found':o.get('found',now.strftime('%Y-%m-%d')),'miss':0}
for n in list(st['new']):
    if n not in want:
        st['new'][n]['miss']+=once
        moved=any((c['name'],c['repo'])==(st['new'][n]['name'],st['new'][n]['repo']) for c in want.values()) # renamed by its maker
        if moved or st['new'][n]['miss']>=3: del st['new'][n]
if len(gone)>120: fail(f'{len(gone)} of the book\'s plugins look gone')
fresh=[n for n in st['new'] if n not in st['cells']]
if st['cells'] and len(fresh)>800: fail(f'{len(fresh)} new plugins at once')
# --- hexagon cells: axial coordinates on the book's own lattice
W=9.336; R=W*math.sqrt(3)/2; x0,y0=base[0]['x'],base[0]['y']
def cell(x,y): r=round((y-y0)/R); return (round((x-x0)/W-r/2),r)
def xy(c): return (x0+W*(c[0]+c[1]/2),y0+R*c[1])
NB=[(1,0),(-1,0),(0,1),(0,-1),(1,-1),(-1,1)]; near=lambda c:[(c[0]+a,c[1]+b) for a,b in NB]
if not st['cells']:
    st['cells']={b['id']:list(cell(b['x'],b['y'])) for b in base}
terr={b['id']:b['t'] for b in base}; terr.update({n:c['t'] for n,c in st['new'].items()})
# --- makers: what they mended themselves (community.py). Another kind moves the plugin to that island; "off" leaves it out of what the page reads, and keeps its place for when they change their mind.
mends=load('community.json',{}).get('mends',{}); key=lambda u:re.sub('^https://[^/]+/','',u).replace('/tree/HEAD','').lower()
keys={b['id']:key(b['url']) for b in base}; keys.update({n:key(c.get('url') or c['repo']+('/'+c['path'] if c['path'] else '')) for n,c in st['new'].items()})
names=json.loads(re.search(r'const TERR = (\[.*?\]);',open('../site/app.js').read())[1]); moved=st.setdefault('moved',{})
for i in terr:
    m=mends.get(keys[i],{}); to=names.index(m['kind']) if m.get('kind') in names else None
    if to!=moved.get(i):
        st['cells'].pop(i,None); moved.pop(i,None)
        if to is not None: moved[i]=to
        if i in st['new'] and i not in fresh: fresh.append(i)
    if to is not None: terr[i]=to
off|={i for i,k in keys.items() if guard.taken(k,taken)}
off|={i for i,k in keys.items() if mends.get(k,{}).get('off') or mends.get('/'.join(k.split('/')[:2]),{}).get('off')=='all'}
for i in list(st['cells']):
    if i not in terr or i in gone: del st['cells'][i]
for b in base:
    if b['id'] not in st['cells'] and b['id'] not in gone: fresh.append(b['id'])
at={tuple(c):i for i,c in st['cells'].items()}
if len(at)!=len(st['cells']): fail('two plugins share a hexagon')
home={t:(sum(b['x'] for b in base if b['t']==t)/n,sum(b['y'] for b in base if b['t']==t)/n) for t in range(26) for n in [sum(b['t']==t for b in base)]}
old={b['id'] for b in base if b['old']}
def dist(c,t): x,y=xy(c); return math.hypot(x-home[t][0],y-home[t][1])/W
def whole(t,without):
    s={c for c,i in at.items() if terr[i]==t and c!=without}
    if not s: return False
    q=[next(iter(s))]; ok={q[0]}
    while q:
        for n in near(q.pop()):
            if n in s and n not in ok: ok.add(n); q.append(n)
    return len(ok)==len(s)
def place(new):
    t=terr[new]; prev={t:None}; q=deque([t]); end=None
    while q:
        u=q.popleft(); mine=[c for c,i in at.items() if terr[i]==u]
        free={n for c in mine for n in near(c) if n not in at}
        if free: end=(u,min(free,key=lambda c:dist(c,u)-1.1*sum(n in at for n in near(c)))); break
        for v in {terr[at[n]] for c in mine for n in near(c) if n in at}-set(prev): prev[v]=u; q.append(v)
    if not end: fail('no room for '+new)
    u,e=end
    # Walk back: each territory on the way hands one border hexagon to the next.
    while prev[u] is not None:
        w=prev[u]; give=[c for c,i in at.items() if terr[i]==u and any(n in at and terr[at[n]]==w for n in near(c))]
        give.sort(key=lambda c:dist(c,w)+(6 if at[c] in old else 0)-.5*sum(n in at and terr[at[n]]==w for n in near(c)))
        c=next((c for c in give[:12] if whole(u,c)),give[0]); i=at.pop(c); at[e]=i; e=c; u=w
    at[e]=new
for i in sorted(fresh): place(i)
st['cells']={i:list(c) for c,i in at.items()}
# --- the file the page reads
pos=lambda i:[round(v,1) for v in xy(st['cells'][i])] if i in st['cells'] and i not in off else 0
cuts=load('ideas-cut.json',[]) # per idea, the certainty at which the model counts as many of the book's plugins as the book does
def idea(n): v=lab.get(n,{}); i=v.get('idea',-1); return i if i>=0 and v['ip']>=cuts[i] else -1
new=[]
for n,c in sorted(st['new'].items(),key=lambda x:(x[1]['found'],x[0])):
    if n not in st['cells'] or n in off: continue
    url=c.get('url') or c['repo']+('/tree/HEAD/'+c['path'] if c['path'] else ''); x,y=pos(n)
    m=mends.get(keys[n],{}); new.append([c['name'],m['about'] if m.get('about') and m.get('fit') else c['desc'],c['repo'],url,c['lic'],terr[n],group[terr[n]],x,y,c['found'],idea(n)]+(['npm:'+c['pkg']] if c.get('pkg') else []))
def mended(k,m,i): return {**({'about':m['about']} if m.get('about') and m.get('fit') else {}),**({'t':moved[i]} if i in moved else {}),**({'picture':m['picture']} if m.get('picture') else {})}
fixed={k:v for i,k in sorted(keys.items()) if k in mends and i in st['cells'] and i not in off for v in [mended(k,mends[k],i)] if v} # words and kind: read by pages.py and pack.mjs
com=load('community.json',{}); body=dict(off=[[keys.get(next((i for i in keys if i.lower()==x['what']),''),x['what']),x['on'],x['why']] for x in taken],mended=fixed,pos=[pos(b['id']) for b in base],new=new,**{'votes':{k:[p['n'],p['votes'],p['say'] if p.get('fit') else '',p['by'],p['at'],int(p['pick'])] for k,p in com.get('posts',{}).items()}|{k:[m['n'],0,m['different'],m['by'],m['at'],0] for k,m in mends.items() if m.get('different') and m.get('fit')},'won':[[d,w['k'],w['votes'],w['n']] for d,w in sorted(com.get('won',{}).items()) if w][-30:]}); total=sum(p!=0 for p in body['pos'])+len(new)
if total<1200 or any(not re.fullmatch(r'[\w.-]+/[\w.-]+',r[2]) for r in new): fail('the result looks wrong')
stars=load('stars.json',{'at':'','since':'','repos':{}}); had=load('body.json',{}); star_at=had.pop('stars_at','') # star counts alone bring a new version only when the live ones are over an hour old
stale=bool(stars['at']) and (not star_at or D.datetime.fromisoformat(stars['at'].replace('Z','+00:00'))-D.datetime.fromisoformat(star_at.replace('Z','+00:00'))>D.timedelta(hours=1))
same=had==json.loads(json.dumps(body)) and not stale
save('state.json',st)
if same and '--force' not in sys.argv: print('SAME',total); sys.exit()
save('body.next.json',{**body,'stars_at':stars['at']})
def fits(r,v):
    """Does the range r allow the version v? As npm reads it, for the shapes people write; None when it says nothing we can read."""
    v=tuple(map(int,v.split('.'))); known=False
    for part in r.split('||'):
        ok=True; found=re.findall(r'(\^|~|>=|<=|>|<|=)?\s*v?(\d+)(?:\.(\d+|x|\*))?(?:\.(\d+|x|\*))?(-[\w.]+)?',part)
        if not found or ' - ' in part: continue
        known=True
        for op,a,b,c,_ in found:
            n=[int(a)]+[int(q) for q in (b,c) if q.isdigit()]; low=tuple(n+[0]*(3-len(n)))
            top=(low[0]+1,0,0) if op=='^' and low[0] or len(n)==1 else (low[0],low[1]+1,0) if op in '^~' and op or len(n)==2 else (low[0],low[1],low[2]+1)
            ok&={'>=':v>=low,'>':v>low,'<':v<low,'<=':v<=low}.get(op,low<=v<top)
        if ok: return True
    return False if known else None
def asks(v): # the oldest Pi Roam a project asks for and whether the one out now fits, as "1.12+" or "1.10!"
    r=v.get('asks',''); n=sorted(tuple(map(int,x)) for x in re.findall(r'(?<!<)(?<!<=)(?<![\d.])(\d+)\.(\d+)',re.sub(r'<=?\s*[\d.]+','',r))); ok=fits(r,stars['roam'][0]) if r and stars.get('roam') else None
    return '' if ok is None or not n or n[0][0]<1 else '%d.%d'%n[0]+('+' if ok else '!')
live={**body,'roam':stars.get('roam'),'posts':load('feed.json',[]),'stars':dict(at=stars['at'],since=stars['since'],repos={r:[v['stars'],v['day'],v['made'],v.get('pushed','')[:10],asks(v)] for r,v in stars['repos'].items()})}
# --- new projects per day: the day (UTC) GitHub says each project on the map was created
mine={'/'.join(b['url'].split('/')[:2]).lower() for b in base if b['id'] in st['cells']}|{r[2].lower() for r in new}
made=[stars['repos'][r]['made'][:10] for r in mine if r in stars['repos']]; first=D.date(2026,12,18)
days=[[d,made.count(d)] for d in (str(first+D.timedelta(days=i)) for i in range((now.date()-first).days+1))]
has={(r,p['path'].removesuffix('plugin.json').strip('/').lower()):p['tests'] for r,o in repos.items() for p in o['plugins'] if 'tests' in p}
def where(u): u=u.lower().split('/'); return '/'.join(u[:2]),'/'.join(u[4:])
# one character per plugin, the book's first and then the new ones: can one line install it, does it have tests (- : not known)
def ready(u):
    if u.startswith('https:'): return '0'
    r,path=where(u)
    if guard.lost(r,stars['repos']): return '-' # search: GitHub does not show this project now
    h=[x.removeprefix('./').strip('/').lower() for x in stars['repos'].get(r,{}).get('holds',[])]
    if not path or path=='.': return '1' if not h or '.' in h or '' in h else '0'
    hit=lambda x:re.fullmatch('/'.join('[^/]*'.join(re.escape(y) for y in z.split('*')) for z in x.split('/')),path)
    return '1' if any(hit(x) for x in h if x[:1]!='!') and not any(hit(x[1:].removeprefix('./')) for x in h if x[:1]=='!') else '0'
urls=[b['url'] for b in base]+[r[3] for r in new]; ones=''.join(map(ready,urls)); tried=''.join('-' if where(u) not in has else '1' if has[where(u)] else '0' for u in urls); print('one-line install:',ones.count('1'),'of',len(urls),', projects not there:',ones.count('-'))
plugin_rows=[('/'.join(b['url'].lower().split('/')[:2]),b['name'],b['desc'],'') for b,p in zip(base,body['pos']) if p]+[(r[2].lower(),r[0],r[1],r[9]) for r in new]; live['cards']=guard.cards(plugin_rows,stars['repos'],{x for x,o in repos.items() if o.get('fork')},now) # search: who may have a Trending card
tests=[has[k] for k in [where(b['url']) for b in base if b['id'] in st['cells'] and b['id'] not in off]+[where(r[3]) for r in new] if k in has]; print('tests known for',len(tests),'of',total)
pics=load('pics.json',{'pics':{}})['pics']|{k:v['picture'] for k,v in fixed.items() if v.get('picture')}; size=load('sizes.json',{}); sized=lambda u:size.get(u,[None])[0] # sizes.py: 0 for a picture that is gone
pics={k:pics[k] for k in map(key,urls) if pics.get(k) and sized(pics[k])!=0}; live.update(pics=pics,sizes={k:sized(u) for k,u in pics.items() if sized(u)},ready=ones,tried=tried,tests=round(100*sum(tests)/max(1,len(tests))),days=days,npm=stars.get('npm',[]),directory=len(load('directory.json',[])))
open('../site/live.js','w').write('window.LIVE='+json.dumps(dict(updated=now.strftime('%Y-%m-%dT%H:%MZ'),checked=sum(not o['gone'] for o in repos.values()),**live),ensure_ascii=False,separators=(',',':'))+';\n')
was={r[0]+r[2] for r in (load('body.json',{'new':[]}))['new']}
print('CHANGED',total,'on the map,',len(new),'since the book,',len(gone),'gone. Added:',', '.join(r[0]+' ('+r[2].split('/')[0]+')' for r in new if r[0]+r[2] not in was)[:900])
