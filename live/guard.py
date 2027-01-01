"""Keeps cheap tricks off the page (search, January 2027). Nobody is accused: what does not qualify is only missing from the cards, and the reasons stand in last-run.txt, which is not public.
1. Stars: one counts for Trending when its giver's account is older than 30 days and has done anything at all (a public project, or a follower), and is not the maker's own. Five or more new stars of which most do not count: none of them does.
2. Cards: one for each maker; three stars that count; a project a day old or more, no fork, no copy of another's words, no name that looks like a known maker's.
3. Taken off by hand: off.json, a list of {"what": "owner/project", "why": "a copy of somebody else's", "on": "2 January 2027"}. "what" may also be owner/project/folder for one plugin, owner/* for everything of a maker, or the id from a plugin.json; a bare string does too. What is taken off keeps its place for when it comes back, and why is on the page and in taken-off.json.
4. A project that GitHub no longer shows, or that now belongs to somebody else under the same name, loses its install line at once (stars.py looks every hour), not after three misses.
Called by stars.py, merge.py and cloud.py. Test: python3 test_guard.py"""
import json,re,os,datetime as D
OLD=30; LEAST=3
def load(): 
    try: return json.load(open('guard.json'))
    except FileNotFoundError: return {}
def save(g): json.dump(g,open('guard.json.tmp','w'),ensure_ascii=False); os.replace('guard.json.tmp','guard.json')
day=lambda s:D.datetime.fromisoformat(s.replace('Z','+00:00'))
# --- 1. whose stars count
def people(ids,gh,known):
    """ids: {number: login}. Asks GitHub once for each person, a hundred at a time (one point of 5,000 each)."""
    ask=[(i,l) for i,l in ids.items() if str(i) not in known and re.fullmatch(r'[\w-]+',l)]
    for k in range(0,len(ask),100):
        b=ask[k:k+100]; d=gh('graphql','--input','-',inp=json.dumps({'query':'query{'+' '.join(f'u{j}:user(login:{json.dumps(l)}){{createdAt followers{{totalCount}} repositories(privacy:PUBLIC){{totalCount}}}}' for j,(_,l) in enumerate(b))+'}'}))['data']
        for j,(i,_) in enumerate(b): u=d.get(f'u{j}'); known[str(i)]=[u['createdAt'],int(u['followers']['totalCount']+u['repositories']['totalCount']>0)] if u else ['',0]
def counts(given,owner,known,now):
    """given: {number: login} of one project's new stars. How many of them count."""
    def good(i,l): made,did=known.get(str(i),['',0]); return bool(made) and did and (now-day(made)).days>=OLD and l.lower()!=owner.lower()
    n=sum(good(i,l) for i,l in given.items()); return 0 if len(given)>=5 and n*2<len(given) else n
def stars(out,given,gh,now):
    g=load(); known=g.get('people',{}); ids={i:l for w in given.values() for i,l in w.items()}
    try: people(ids,gh,known)
    except Exception as e: print('star givers not read, all their stars count this time:',str(e)[:120]); known=None
    for x,w in given.items():
        n=len(w) if known is None else counts(w,x.split('/')[0],known,now); out[x]['day']=min(n,out[x]['stars'])
        if n<len(w): print('stars that do not count:',x,len(w)-n,'of',len(w))
    if known is not None: g['people']={i:known[i] for i in known if int(i) in ids or len(known)<5000}; save(g)
# --- 4. is it still the same project
def same(out,was,own=None):
    """A name that was free for a moment can be taken by somebody else: same address, new owner, begun later."""
    # own: {project: [owner, begun]}, whom each name belonged to first. It outlives the hours in which a project is gone, which is when somebody else can take its name.
    # A project handed over keeps the day it was begun. Any other day, also an earlier one, is another project.
    own={} if own is None else own
    for x,o in was.items():
        if o.get('owner') and o.get('made') and not o.get('other'): own.setdefault(x,[o['owner'],o['made']])
    for x,v in out.items():
        o=own.get(x); had=was.get(x,{}); v['other']=bool(had.get('other') and had.get('owner')==v.get('owner') or o and v.get('owner') and v['name'].lower()==x and o[0]!=v['owner'] and v['made']!=o[1])
        if v.get('owner') and not v['other'] and v['name'].lower()==x: own[x]=[v['owner'],v['made']]
        if v['other']: print('SOMEBODY ELSE HAS THIS NAME NOW, no install line:',x)
def lost(repo,repos): v=repos.get(repo.lower()); return bool(repos) and (v is None or bool(v.get('other')))
# --- 3. taken off
def off():
    """off.json as [{what, why, on}]. A mistake in it must not bring anything back, so it stops the update and says so."""
    try: l=json.load(open('off.json'))
    except FileNotFoundError: return []
    out=[]
    for x in l:
        x=dict(what=x) if isinstance(x,str) else x; w=re.sub(r'^https://github\.com/','',x['what'].strip().lower()).rstrip('/'); w=re.sub('/(tree|blob)/[^/]+(?=/)','',w)
        if not re.fullmatch(r'[\w.-]+(/(\*|[\w.-]+(/[\w.@+-]+)*))?',w): raise SystemExit('off.json: not understood: '+w)
        out.append(dict(what=w,why=str(x.get('why','')).strip()[:200],on=str(x.get('on','')).strip()[:40]))
    return out
def changed():
    """Is something in off.json that the page does not know yet?"""
    try: had=json.load(open('body.json')).get('off')
    except FileNotFoundError: return False
    return [[x['on'],x['why']] for x in off()]!=[o[1:] for o in had or []]
def taken(key,l):
    """key: owner/project/folder, small letters. l: what off() gives."""
    for x in l:
        k=x['what']
        if '/' in k and (key==k or key.startswith(k+'/') or k.endswith('/*') and key.startswith(k[:-1])): return x
# --- 2. who may have a card
fold=lambda s:re.sub(r'[-_.]','',s.lower()).replace('rn','m').replace('vv','w').translate(str.maketrans('l1i0o5s','iiiooss'))
def cards(rows,repos,forks,now):
    """rows: [project, name, description, day found] of every plugin on the map. The projects that may have a card, most new stars first."""
    flat=lambda s:re.sub(r'[^\w]+',' ',s.lower()).strip(); first={}; words={}; known={}
    for r,n,d,f in rows:
        k=flat(d)[:80]; words.setdefault(r,set()).add(k)
        if len(k)>30: first.setdefault(k,[]).append((repos.get(r,{}).get('made','9'),r))
        o=r.split('/')[0]; known[o]=max(known.get(o,0),repos.get(r,{}).get('stars',0))
    big={fold(o):o for o,n in known.items() if n>=20}; out=[]; makers=set()
    def why(r,v):
        o=r.split('/')[0]
        if v['day']<LEAST: return 'few'
        if (now-day(v['made'])).total_seconds()<86400: return 'younger than a day'
        if r in forks: return 'a fork'
        if v.get('other'): return 'another owner'
        if big.get(fold(o),o)!=o and known.get(o,0)<known[big[fold(o)]]: return 'its maker is named like '+big[fold(o)]
        from_others=[m for k in words[r] for m in [min(first.get(k,[('',r)]))[1]] if m.split('/')[0]!=o]
        if from_others and len(from_others)*2>=len(words[r]): return 'the words of '+from_others[0]
    for r in sorted({r for r,*_ in rows if repos.get(r,{}).get('day')},key=lambda r:(-repos[r]['day'],repos[r]['stars'])):
        w=why(r,repos[r]); o=r.split('/')[0]
        if w and w!='few': print('no card for',r+':',w)
        if not w and o not in makers: makers.add(o); out.append(r)
    return out
