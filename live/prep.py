"""Lists plugins that are not in the book and not yet judged: pending.json. Free of model calls."""
import json,re,unicodedata
from collections import defaultdict
def load(f,d):
    try: return json.load(open(f))
    except FileNotFoundError: return d
import difflib
other=load('other.json',{}); on={n for n in load('state.json',{'new':{}})['new']}
base=load('base.json',[]); repos=load('repos.json',{}); lab=load('labels.json',{}); dids={d['id'].lower() for d in load('directory.json',[])}
ids={b['id'].lower() for b in base}|{b['id'].lower().split('@')[0] for b in base}
flat=lambda s:re.sub(r'\W+','',s or '').lower()
# A name or description becomes one plain line: control signs, hidden signs and signs that turn the writing direction would break the page, its feed and the texts people copy for their agents.
line=lambda s,n:re.sub(r'\s+',' ',''.join(' ' if unicodedata.category(c) in('Cc','Zl','Zp') else '' if unicodedata.category(c) in('Cf','Cs','Co') and c!='\u200d' else c for c in s[:4000])).strip()[:n]
# A folder becomes an address, a file and a sentence for somebody's agent, so it has to be a plain one.
plain=lambda p:not p or len(p)<=200 and re.fullmatch(r'[\w.@+-]{1,100}(/[\w.@+-]{1,100})*',p) and not any(x.strip('.')=='' or x.lower().endswith(('.html','.git')) for x in p.split('/'))
EACH,MORE=80,300 # plugins of one maker at most, and new ones in one run: nobody fills the map, or the model's bill, in one go
# A copy keeps its words: same title and same opening of the description as something already on the map.
words={(flat(b['name']),flat(b['desc'])[:60]) for b in base}
bad=re.compile(r'(^|/)(tests?|__tests__|fixtures?|test-fixtures|examples?|templates?|evals?|testing|vendor|e2e|scaffold\w*|samples?|docs|recipes|screenshots|\.[\w-]+-plugin)(/|$)',re.I)
found=defaultdict(list)
# Pi Roam's own plugins under another name (whole copies of Pi with the name changed): same last word, nearly the same description.
pi={m['name'].lower()[3:]:str(m.get('description') or '') for o in repos.values() for p in o['plugins'] for m in [p['m'] or {}] if str(m.get('name')).lower().startswith('pi.')}
def renamed(n,d): k=n.split('.',1)[-1]; return n not in on and k in pi and difflib.SequenceMatcher(None,pi[k].lower(),d.lower()).ratio()>.75
for r,o in repos.items():
    if o['gone']: continue
    for p in o['plugins']:
        if o.get('fork') and p['path'] not in o.get('own',[]): continue # in a fork, only what the original does not have
        m=p['m'] or {}; n=m.get('name'); t=m.get('title'); d=m.get('description')
        if not all(isinstance(v,str) and v.strip() for v in (n,t,d)) or ('.' not in n and '$schema' not in p['keys'] and '"pi.' not in json.dumps(m.get('requires') or '')): continue # a name without a dot counts only if the file names its schema or asks for one of Pi Roam's own plugins
        n=n.lower()
        if not plain(p['path'].removesuffix('plugin.json').strip('/')) or not line(t,80) or not line(d,240): continue
        if n in ids or n.startswith(('pi.','acme.','example.','test.')) or bad.search(re.sub(r'(^|/)templates/(?='+re.escape(n)+'/)','/',p['path'])) or renamed(n,d): continue
        if (flat(t),flat(d)[:60]) in words: continue
        found[n].append(dict(id=n,name=line(t,80),desc=line(d,240),repo=o['name'],path=p['path'].removesuffix('plugin.json').strip('/'),lic='no licence' if o['lic']=='NOASSERTION' else o['lic']))
own=lambda c:(c['repo'].split('/')[0].lower().replace('-','')[:4]!=c['id'].split('.')[0].replace('-','')[:4],len(c['path']))
for n,c in other.items(): # only on npm, or on another host than GitHub
    if c.get('pkg'): # Whoever publishes on npm can write any GitHub project and folder into the package, and take any name there. What GitHub itself does not show in that project is npm's: GitHub names hold no dot, so nobody ends up on somebody else's page.
        if not re.fullmatch(r'(@[\w.~-]+/)?[\w.~-]+',c['pkg']): continue
        c={**c,'repo':re.sub(r'[^\w-]','-',c.get('by') or 'on')+'.npm/'+re.sub(r'[^\w.-]','-',c['pkg'].split('/')[-1]),'path':'','url':'https://www.npmjs.com/package/'+c['pkg']}
    if n in found or n in ids or n.startswith(('pi.','acme.','example.','test.')) or renamed(n,c['desc']) or (flat(c['name']),flat(c['desc'])[:60]) in words: continue
    if not re.fullmatch(r'[\w.-]+/[\w.-]+',c['repo']) or not plain(c['path']) or not line(c['name'],80) or not line(c['desc'],240): continue
    found[n].append({**c,'name':line(c['name'],80),'desc':line(c['desc'],240),'lic':line(str(c['lic']),40)})
cand={}; seen=set(); was=load('state.json',{'new':{}})['new']; per={}; more=0
# Who is on the map stays: neither the same name nor the same words sent in by somebody else take a plugin's place.
place=lambda c:(c['repo'].lower(),c['path'].lower())
for n,v in sorted(found.items(),key=lambda x:(x[0] not in on,x[0])):
    c=next((c for c in v if n in was and place(c)==place(was[n])),None) or min(v,key=own); who=c['repo'].split('/')[0].lower()
    if n not in on and (per.get(who,0)>=EACH or on and more>=MORE): continue
    per[who]=per.get(who,0)+1; more+=n not in on
    k=(flat(c['name']),flat(c['desc'])[:60])
    if k in seen: continue
    seen.add(k); cand[n]=c
json.dump(cand,open('candidates.json','w'),ensure_ascii=False)
pend=[c for n,c in cand.items() if n not in lab or lab[n].get('guess') or lab[n]['words']!=c['name']+'\n'+c['desc']]
json.dump(pend,open('pending.json','w'),ensure_ascii=False); print(len(cand),'candidates',len(pend),'to judge')
