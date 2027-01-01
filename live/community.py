"""What people sent in: reads the public project gvkhosla/pi-roam-plugins-community, where a bot has checked each post (its check.py), into community.json.
posts: plugins to add, and what their sender says is different. mends: what makers corrected about their own plugins (another picture, line or kind, what is different, off the map), as long as their post is open.
A mend is read from the bot's own answer, never from the post: a maker can edit the post after the bot has looked, but nobody can edit the bot's answer. Prints NEW and the projects not read yet, for cloud.py. What people write is data, and is looked at again here."""
import datetime as D,json,re,subprocess,unicodedata
R='gvkhosla/pi-roam-plugins-community'; BOT='github-actions[bot]'
def load(f,d):
    try: return json.load(open(f))
    except FileNotFoundError: return d
def gh(path):
    r=subprocess.run(['gh','api',f'repos/{R}/{path}'],capture_output=True,text=True,timeout=60)
    if r.returncode: raise SystemExit('community not read: '+r.stderr[:120])
    return json.loads(r.stdout)
def clean(s,n):
    s=''.join(' ' if unicodedata.category(c) in('Cc','Zl','Zp') else '' if unicodedata.category(c) in('Cf','Co','Cs') else c for c in s) if isinstance(s,str) else ''
    return re.sub(r'\s+',' ',re.sub(r'https?:\S+|[<>\[\]`*#|\\]','',s)).strip()[:n]
PICTURE=re.compile(r'https://(github\.com/user-attachments/assets/[\w-]+|(raw|user-images)\.githubusercontent\.com/(?!.*\.\.)[\w./%@+~-]+\.(png|jpe?g|webp|gif))',re.I)
def mended(text):
    """The bot's answer: {key, picture, about, kind, different, off}, only what is well formed. None when it holds no correction."""
    m=re.match(r'<!-- check -->\n<!-- mend (\{.*\}) -->\n',(text or '').replace('\r',''))
    try: d=json.loads(m[1])
    except (TypeError,ValueError): return None
    k=d.get('key')
    if not isinstance(k,str) or not re.fullmatch(r'[\w.-]+/[\w.-]+(/[\w./@+-]+)?',k): return None
    if d.get('off') in('one','all'): return dict(key=k.lower(),off=d['off'])
    out=dict(about=clean(d.get('about'),240),different=clean(d.get('different'),220),kind=clean(d.get('kind'),60),picture=d['picture'] if isinstance(d.get('picture'),str) and len(d['picture'])<400 and PICTURE.fullmatch(d['picture']) else '')
    return {'key':k.lower(),**{a:b for a,b in out.items() if b}}
def main():
    S=load('community.json',{'posts':{},'won':{}}); S.pop('weeks',0); S.pop('week',0); S.setdefault('won',{}); posts={}; read={}; mends={}; now=D.datetime.now(D.timezone.utc)
    for page in range(1,20):
        l=gh(f'issues?state=open&per_page=100&page={page}')
        for i in l:
            names={x['name'] for x in i['labels']}; n=str(i['number'])
            if 'pull_request' in i or 'hide' in names: continue
            if 'mended' in names:
                had=S.get('read',{}).get(n) # opened again only when something in it changed, or when it was so fresh last time that the bot may have answered since
                if not had or had['at']!=i['updated_at'] or not had['settled']: c=next((c for c in gh(f'issues/{n}/comments?per_page=100') if c['user']['login']==BOT and c['user']['type']=='Bot' and c['body'].startswith('<!-- check -->')),None); had=dict(at=i['updated_at'],settled=now-D.datetime.fromisoformat(i['updated_at'].replace('Z','+00:00'))>D.timedelta(hours=1),mend=mended(c['body']) if c else None)
                read[n]=had
                if had['mend']: d=dict(had['mend']); mends.setdefault(d.pop('key'),[]).append((i['number'],i['user']['login'],i['created_at'],d))
                continue
            m=re.search(r'\(([\w.-]+/[\w.-]+(?:/[\w./@+-]+)?)\)$',i['title'])
            if not m or not names&{'submitted','nominated'}: continue
            parts=re.split(r'^### .*$',(i['body'] or '').replace('\r',''),flags=re.M); say=parts[2].strip() if len(parts)>2 else ''; say='' if say=='_No response_' else re.sub(r'https?://\S+|[<>\[\]`*#|]','',re.sub(r'\s+',' ',say)).strip()[:220]
            if '/'.join(m[1].lower().split('/')[:2]) not in (i['body'] or '').lower(): continue # the title was changed by hand
            k=m[1].lower(); say=say if i['user']['login'].lower()==k.split('/')[0] else '' # anybody may send a plugin in, but only its maker has a word on its page
            old=S['posts'].get(k,{}); posts[k]=dict(n=i['number'],votes=0,by=i['user']['login'],say=say,pick='pick' in names,at=i['created_at'],**({'fit':old['fit']} if old.get('say')==say and 'fit' in old else {}))
        if len(l)<100: break
    # Of two corrections of one plugin the newer one counts, field by field. "say" is what classify.py reads before the words are shown.
    M={}
    for k,l in mends.items():
        d={}
        for n,by,at,v in sorted(l,key=lambda x:x[0]): d.update(v,n=n,by=by,at=at)
        say=' '.join(x for x in (d.get('about'),d.get('different')) if x); old=S.get('mends',{}).get(k,{})
        if say: d['say']=say
        if say and old.get('say')==say and 'fit' in old: d['fit']=old['fit']
        M[k]=d
    S.update(posts=posts,mends=M,read=read)
    repos=load('repos.json',{}); fresh=sorted({'/'.join(k.split('/')[:2]) for k in posts}-set(repos))
    json.dump(S,open('community.json','w'),ensure_ascii=False)
    print(len(posts),'posts,',len(M),'corrections'); print('NEW',','.join(fresh))
if __name__=='__main__': main()
