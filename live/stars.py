"""Counts GitHub stars for the projects on the map: stars.json. For projects begun since Pi Roam came out it also reads the public activity feed, which gives the time of each star. A failure leaves the last counts in place."""
import json,subprocess,os,re,sys,urllib.request,datetime as D
from concurrent.futures import ThreadPoolExecutor
SINCE='2026-12-20' # projects older than this earned their stars for something else
def gh(*a,inp=None):
    r=subprocess.run(['gh','api',*a],capture_output=True,text=True,input=inp,timeout=90)
    if r.returncode and not r.stdout.startswith('{"data"'): raise RuntimeError(r.stderr[:200])
    return json.loads(r.stdout)
now=D.datetime.now(D.timezone.utc)
R=sorted({'/'.join(b['url'].split('/')[:2]).lower() for b in json.load(open('base.json'))}|{c['repo'].lower() for c in json.load(open('candidates.json')).values() if not c.get('url')})
R=[r for r in R if re.fullmatch(r'[\w.-]+/[\w.-]+',r)]; out={}
def holds(o):
    """The folders a project's package.json names as plugins (chord.plugins). Pi Roam installs those, or a plugin at the top, from one line."""
    try: p=json.loads(o['text'])['chord']['plugins']
    except Exception: return []
    return [x for x in p[:200] if isinstance(x,str) and len(x)<200 and x.count('*')<3] if isinstance(p,list) else [] # many stars in one name would keep merge.py busy for years
def asks(o):
    """Which Pi Roam a project asks for: what its package.json says under peerDependencies, as written."""
    try: r=json.loads(o['text'])['peerDependencies']['@earendil-works/pi-roam']
    except Exception: return ''
    return r if isinstance(r,str) and re.search(r'\d+\.\d+',r) and len(r)<60 else ''
for i in range(0,len(R),80):
    b=R[i:i+80]; q='query{'+' '.join(f'r{j}:repository(owner:{json.dumps(x.split("/")[0])},name:{json.dumps(x.split("/")[1])}){{nameWithOwner owner{{...on User{{databaseId}} ...on Organization{{databaseId}}}} stargazerCount createdAt pushedAt object(expression:"HEAD:package.json"){{...on Blob{{text}}}}}}' for j,x in enumerate(b))+'}'
    d=gh('graphql','--input','-',inp=json.dumps({'query':q}))['data']
    for j,x in enumerate(b):
        v=d.get(f'r{j}')
        if v: out[x]=dict(name=v['nameWithOwner'],owner=(v['owner'] or {}).get('databaseId'),stars=v['stargazerCount'],made=v['createdAt'],day=0,pushed=v['pushedAt'] or '',holds=holds(v['object']),asks=asks(v['object']))
if len(out)<len(R)*.85: sys.exit('too many projects missing')
def feed(x):
    who={}; cut=(now-D.timedelta(hours=24)).strftime('%Y-%m-%dT%H:%M:%SZ')
    for page in (1,2,3):
        e=gh(f'repos/{x}/events?per_page=100&page={page}')
        who|={v['actor']['id']:v['actor']['login'] for v in e if v['type']=='WatchEvent' and v['created_at']>=cut}
        if len(e)<100 or e[-1]['created_at']<cut: break
    return x,who
due=[x for x,v in out.items() if v['made']>=SINCE and v['stars']>=2]
with ThreadPoolExecutor(6) as ex: given=dict(ex.map(feed,due))
import guard; guard.stars(out,{x:w for x,w in given.items() if w},gh,now) # search: whose stars count
g=guard.load()
try: guard.same(out,json.load(open('stars.json'))['repos'],g.setdefault('owners',{})); guard.save(g)
except FileNotFoundError: pass
# --- npm's downloads of Pi Roam per day; npm publishes a day's number the day after, until then it says 0
try: npm=json.load(open('stars.json')).get('npm',[])
except FileNotFoundError: npm=[]
try:
    d=json.loads(urllib.request.urlopen(f'https://api.npmjs.org/downloads/range/2026-12-21:{now:%Y-%m-%d}/@earendil-works/pi-roam',timeout=60).read())['downloads']
    d=[[v['day'],v['downloads']] for v in d]
    while d and not d[-1][1]: d.pop()
    if len(d)>=len(npm): npm=d
except Exception as e: print('npm downloads not read, the last ones stay:',str(e)[:120])
# --- the Pi Roam that is out now
try: roam=json.load(open('stars.json')).get('roam')
except FileNotFoundError: roam=None
try:
    d=json.loads(urllib.request.urlopen('https://registry.npmjs.org/@earendil-works/pi-roam',timeout=60).read()); v=d['dist-tags']['latest']
    if re.fullmatch(r'\d+\.\d+\.\d+',v): roam=[v,d['time'][v][:10]]
except Exception as e: print('Pi Roam\'s version not read, the last one stays:',str(e)[:120])
try: hist=json.load(open('stars.json')).get('hist',{})
except FileNotFoundError: hist={}
hist[f'{now:%Y-%m-%d}']=[len(out),sum(v['stars'] for v in out.values() if v['made']>=SINCE)] # projects and their stars, one row a day, for later
json.dump(dict(hist=hist,roam=roam,at=now.strftime('%Y-%m-%dT%H:%MZ'),since=SINCE,npm=npm,repos=out),open('stars.json.tmp','w'),ensure_ascii=False); os.replace('stars.json.tmp','stars.json')
print('stars counted for',len(out),'projects, activity read for',len(due))
