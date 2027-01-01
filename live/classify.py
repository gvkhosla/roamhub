"""Sorts what is new with a decision model that can only pick a label. plugins: pending.json to result.json; posts: feed-pending.json to feed-answers.json. Asks clef at Radius with RADIUS_API_KEY. Without a key, posts wait, and a plugin goes where the most similar ones already are (this agrees with clef on 6 in 10); such a guess is marked, and asked again once there is a key. Texts are strangers' data; only labels and counts leave this script."""
import json,os,re,math,sys,time,urllib.request
from collections import Counter,defaultdict
from concurrent.futures import ThreadPoolExecutor
load=lambda f:json.load(open(f)); key=os.environ.get('RADIUS_API_KEY'); asked=Counter()
def ask(state,questions):
    r=urllib.request.Request('https://radius.pi.dev/v1/decision',json.dumps(dict(model='clef',context=dict(state=state,questions=questions))).encode(),{'authorization':'Bearer '+key,'content-type':'application/json','user-agent':'roamhub/1.0 (+https://roamhub.dev)'})
    for k in range(4):
        try: return json.load(urllib.request.urlopen(r,timeout=60))['answers']
        except Exception:
            if k==3: raise
            time.sleep(3*(k+1))
def posts():
    todo=load('feed-pending.json') if key else []; Q=load('feed-question.json')
    def one(p):
        if asked['failed']>8: return
        try: a=ask(p['post'],Q)['kind']; asked['sorted']+=1; return [p['id'],'built' if a['choice']=='built' else 'other',a.get('confidence',0)]
        except Exception: asked['failed']+=1
    with ThreadPoolExecutor(12) as ex: R=[r for r in ex.map(one,todo) if r]
    json.dump(R,open('feed-answers.json','w')); print('posts',dict(asked) if key else 'wait: no key')
def plugins():
    pend=load('pending.json'); Q,QI=load('questions.json'),load('ideas-question.json'); lab=load('labels.json') if os.path.exists('labels.json') else {} # empty at the very first run
    if len(pend)>1500: raise SystemExit(f'too many to judge at once: {len(pend)}')
    def model(c):
        a=ask(dict(name=c['name'],description=c['desc'],repository=c['repo'],folder=c['path']),Q); i=ask(dict(name=c['name'],description=c['desc']),QI)['idea']
        if not 0<=int(a['territory']['choice'][1:])<26: raise ValueError('no such kind')
        return dict(t=int(a['territory']['choice'][1:]),real=a['real']['probability'],bad=a['bad']['probability'],idea=-1 if i['choice']=='none' else int(i['choice'][1:]),ip=i.get('probability',i.get('probabilities',{}).get(i['choice'],0)))
    words=lambda s:[re.sub(r'(ies|es|s|ing|ed)$','',w) if len(w)>4 else w for w in re.findall(r'[a-z0-9]+',s.lower())]
    def bag(n,d): a,b=words(n),words(d); return Counter(a*2+b+[x+'_'+y for l in (a,b) for x,y in zip(l,l[1:])])
    seen=[(bag(b['name'],b['desc']),b['t']) for b in load('base.json')]+[(bag(*v['words'].split('\n',1)),v['t']) for v in lab.values() if v['real']>=.5 and not v.get('guess')]
    df=Counter(w for c,_ in seen for w in c); at=defaultdict(list)
    def vec(c): v={w:(1+math.log(x))*math.log((len(seen)+1)/(df[w]+.5)) for w,x in c.items()}; m=math.sqrt(sum(x*x for x in v.values())) or 1; return {w:x/m for w,x in v.items()}
    for i,(c,_) in enumerate(seen):
        for w,x in vec(c).items(): at[w].append((i,x))
    def guess(c):
        near=Counter(); votes=Counter()
        for w,x in vec(bag(c['name'],c['desc'])).items():
            for i,y in at[w]: near[i]+=x*y
        for i,v in near.most_common(15): votes[seen[i][1]]+=v*v
        test=re.search(r'\btests? (only|copies|fixture|session)\b|\bfor tests\b|\(test\)|\bfixture$',c['name']+' '+c['desc'],re.I)
        return dict(t=votes.most_common(1)[0][0] if votes else 0,real=0 if test else 1,bad=0,idea=-1,ip=0,guess=1)
    def one(c):
        if key and asked['failed']<9:
            try: r=model(c); asked['asked']+=1; return c,r
            except Exception as e:
                asked['failed']+=1
                if asked['failed']==1: print('the model did not answer:',type(e).__name__,getattr(e,'code',''))
        asked['guessed']+=1; return c,guess(c)
    with ThreadPoolExecutor(12) as ex: R=[[c['id'],c['name']+'\n'+c['desc'],r] for c,r in ex.map(one,pend)]
    json.dump(R,open('result.json','w'),ensure_ascii=False); print('plugins',dict(asked))
def says():
    """What makers say of their plugins: shown when the model finds it fit for a public page."""
    S=load('community.json'); Q={'bad':load('questions.json')['bad']}; todo=[(k,p) for k,p in [*S['posts'].items(),*S.get('mends',{}).items()] if p.get('say') and 'fit' not in p] if key else []
    for k,p in todo:
        try: p['fit']=ask(dict(name=k.split('/')[-1],description=p['say']),Q)['bad']['probability']<.5
        except Exception: pass
    json.dump(S,open('community.json','w'),ensure_ascii=False); print('words read',len(todo))
{'plugins':plugins,'posts':posts,'says':says}[sys.argv[1]]()
