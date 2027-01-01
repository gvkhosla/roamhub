"""What people show on X that they made. After Mario Zechner's pi-roam-feedback (MIT): scripts handle the posts, the agent only ever sees counts, because strangers write them and could write orders.
  python3 feed.py collect   new posts since the last time (free search) into posts.json, those not yet sorted into feed-pending.json
  python3 feed.py build     takes feed-answers.json and writes feed.json, what the page shows
Every post is fetched once. A post leaves feed.json when its maker is in HIDE or its text no longer fits. HIDE comes from the secret HIDE_X (names with commas between them), because a public list of who asked to be left out would be the opposite of leaving them out."""
import json,re,sys,os,time,html,subprocess,urllib.request as U
def load(f,d):
    try: return json.load(open(f))
    except FileNotFoundError: return d
def save(f,o): json.dump(o,open(f+'.tmp','w'),ensure_ascii=False); os.replace(f+'.tmp',f)
HIDE={x.strip().lstrip('@').lower() for x in os.environ.get('HIDE_X','').split(',')}-{''}
S=load('posts.json',{'last':0,'posts':{},'kind':{}}); P,K=S['posts'],S['kind']
def treg(body):
    if os.environ.get('TREG_TOKEN'):
        q=U.Request('https://treg.to/call/anyapi.x.search.posts:free',json.dumps(body).encode(),{'X-Treg-Token':os.environ['TREG_TOKEN'],'content-type':'application/json','user-agent':'roamhub/1.0 (+https://roamhub.dev)'}); d=json.load(U.urlopen(q,timeout=180))['output']; return d.get('data',d)
    r=subprocess.run(['treg','call','anyapi.x.search.posts:free','--method','POST','--data',json.dumps(body)],capture_output=True,text=True,timeout=180)
    if r.returncode: raise RuntimeError('search refused')
    d=json.loads(r.stdout)['output']; return d.get('data',d)
def slim(p):
    m=[dict(type=x['type'],url=x.get('url'),w=x.get('width'),h=x.get('height')) for x in p.get('media') or [] if str(x.get('url','')).startswith('https://pbs.twimg.com/')]
    return dict(at=p['createdUtc'],name=p['authorName'],user=p['authorUsername'],text=p['text'],likes=p.get('likeCount') or 0,reply=bool(p.get('isReply')),lang=p.get('lang'),media=m[:1])
clean=lambda s:re.sub(r'\n{3,}','\n\n',re.sub(r'^(@\w+\s+)+','',re.sub(r'https?://t\.co/\w+','',html.unescape(s)))).strip()
def collect():
    start=time.time(); since=max(S['last']-7200,int(start)-7*86400); new=0; ok=0
    for q in ('"pi roam" -is:retweet','"pi-roam" -is:retweet'):
        cur=None
        try:
            for _ in range(8):
                for k in range(3):
                    try: d=treg({'query':f'{q} since_time:{since}','limit':50,'queryType':'Latest',**({'cursor':cur} if cur else {})}); break
                    except Exception:
                        if k==2: raise
                        time.sleep(12)
                for p in d.get('items',[]):
                    i=str(p['id']); new+=i not in P; P[i]=slim(p) # the same post again: its likes now
                cur=d.get('nextCursor'); time.sleep(2)
                if not cur or len(d.get('items',[]))<5: break
            ok+=1
        except Exception as e: print('one search stopped early:',type(e).__name__)
    if ok==2: S['last']=int(start)
    save('posts.json',S); print('posts',len(P),'new',new)
def pending():
    out=[dict(id=i,post=dict(text=clean(p['text'])[:1500],media=[m['type'] for m in p['media']],reply=p['reply'])) for i,p in P.items() if i not in K and clean(p['text']) and time.time()-p['at']<14*86400]
    save('feed-pending.json',out[:600]); print('to sort',len(out))
def build():
    for i,k,c in load('feed-answers.json',[]):
        if i in P and k in ('built','request','other'): K[i]=[k,round(c,3)]
    save('posts.json',S)
    L=open('../site/live.js').read(); L=json.loads(L[L.index('{'):L.rindex('}')+1]); on={}
    for r in [b['url'] for b in load('base.json',[])]+[r[3] for r in L['new']]: on.setdefault('/'.join(r.split('/')[:2]).lower(),[]).append(r.replace('/tree/HEAD',''))
    rows=[]; seen=set(); now=time.time()
    for i,p in sorted(P.items(),key=lambda x:-x[1]['at']):
        k,c=K.get(i,['other',0]); u=p.get('user','').lower()
        if not u or k=='other' or k!='built' or c<.7 or u in HIDE or now-p['at']>10*86400: continue
        # t.co hides the address; a project is known when the post writes it out or X expanded it
        t=clean(p['text']); g=[m.rstrip('.').removesuffix('.git').lower() for m in re.findall(r'github\.com/([A-Za-z0-9][\w-]*/[\w.-]+)',t)]; repo=next((x for x in g if x in on),''); t=re.sub(r'(https?://)?github\.com/\S+','',t).strip()
        pic=p['media'][0] if p['media'] else None
        if k=='built' and not pic or len(t)<20 or (u,k,t[:40].lower()) in seen: continue
        seen.add((u,k,t[:40].lower())); rows.append(dict(k=k,at=p['at'],id=i,name=p['name'][:50],user=p['user'],text=t[:420],likes=p['likes'],plugin=(on[repo][0] if len(on[repo])==1 else repo) if repo else '',**({'pic':pic['url'],'video':pic['type']!='photo'} if pic and k=='built' else {})))
    def pick(k,n): # the newest first, one per person; older than two days only when there are not enough
        out=[]; who=set()
        for r in sorted((r for r in rows if r['k']==k),key=lambda r:-r['at']):
            if r['user'].lower() not in who: who.add(r['user'].lower()); out.append(r)
        return [r for i,r in enumerate(out[:n]) if i<8 or now-r['at']<2*86400]
    F=pick('built',16); save('feed.json',F)
    for i,p in list(P.items()): # Of a post that will never be shown, only its label and the projects it links to stay (for links.py); after two weeks nothing does.
        if i in K and (K[i][0]!='built' or K[i][1]<.7 or not p.get('media') or p['user'].lower() in HIDE): P[i]=dict(at=p['at'],text=' '.join(re.findall(r'github\.com/[A-Za-z0-9][\w-]*/[\w.-]+',p['text'])))
        if now-p['at']>14*86400: P.pop(i); K.pop(i,0)
    save('posts.json',S)
    print('shown',len(F),'of',len(rows))
if sys.argv[1]=='collect': collect(); pending()
else: build()
