"""python3 test_makers.py, in this folder: corrections from a post of a maker to the page, without the network and without touching what the updates remember. Uses what the updates know when it is here, and else makes a small memory out of sample/live.js, so that it runs everywhere."""
import json,os,pathlib,shutil,subprocess,sys,tempfile
here=pathlib.Path(__file__).resolve().parent; bad=0
def ok(c,s):
    global bad; bad+=not c; print('ok  ' if c else 'BAD ',s)
d=pathlib.Path(tempfile.mkdtemp()); shutil.copytree(here,d/'live'); shutil.copytree(here.parent/'site',d/'site'); os.chdir(d/'live'); sys.path.insert(0,str(d/'live'))
import community,homes,pages
def small(): # the whole book, and the sample's newer plugins, as the updates would know them
    L=pages.js(here.parent/'sample/live.js','LIVE'); put=lambda f,o:json.dump(o,open(f,'w')); C={}
    for r in L['new']: npm=r[3].startswith('https:'); k=r[3].replace('/tree/HEAD','').lower(); C[k]=dict(id=k,name=r[0],desc=r[1],repo=r[2],path='/'.join(r[3].split('/')[4:]) if not npm else '',lic=r[4],**({'url':r[3]} if npm else {}))
    put('candidates.json',C); put('labels.json',{k:dict(words=c['name']+'\n'+c['desc'],t=r[5],real=1,bad=0,idea=-1,ip=0) for (k,c),r in zip(C.items(),L['new'])}); put('state.json',dict(cells={},new={},miss={},exempt=[])); S=L['stars']
    put('stars.json',dict(at=S['at'],since=S['since'],roam=L['roam'],repos={r:dict(name=r,stars=v[0],day=v[1],made=v[2],pushed=v[3],holds=[],asks='',owner=1) for r,v in S['repos'].items()}))
    for f in ('reach.json','collections.json'): shutil.copy(here.parent/'sample'/f,d/'site')
    r=subprocess.run([sys.executable,'merge.py','--force'],capture_output=True,text=True,env={**os.environ,'NOSCAN':'1'}); assert 'CHANGED' in r.stdout,r.stdout+r.stderr
if not all((here/f).exists() for f in ('state.json','stars.json','labels.json','candidates.json')) or not (here.parent/'site/live.js').exists(): small()
before=pages.rows(d/'site')[2]; book=next(p for p in before if not p['new'] and p['stars'] and p['kind']!='Languages'); new=next(p for p in before if p['new'] and p['kind']!='Voice & media' and p['key'].count('/')==1); gone=next(p for p in before if p['new'] and p is not new); many=next(p for p in before if sum(o['project']==p['project'] for o in before)>3 and p['project'] not in (book['project'],new['project'],gone['project']))
bot=lambda data,who='github-actions[bot]',kind='Bot':dict(user=dict(login=who,type=kind),body='<!-- check -->\n<!-- mend '+json.dumps(data,sort_keys=True)+' -->\nThank you.')
issue=lambda n,title,labels,at='2027-01-01T10:00:00Z':dict(number=n,title=title,body='',user=dict(login='ann'),created_at=at,updated_at=at,labels=[dict(name=l) for l in labels])
CAT='https://github.com/user-attachments/assets/1b2c'
issues=[issue(1,'x',['mended']),issue(2,'x',['mended']),issue(3,'x',['mended']),issue(4,'x',['mended']),issue(5,'x',['mended']),issue(6,'x',['mended','hide']),issue(7,f'Mine ({book["key"]})',['submitted']),issue(8,'x',['mended'])]
answers={1:[bot(dict(key=book['key'],about='A line of my own.',kind='Languages',different='It sings.'))],2:[bot(dict(key=new['key'],kind='Voice & media',picture=CAT))],3:[bot(dict(key=gone['key'],off='one'))],4:[bot(dict(key=many['project'],off='all'))],
  5:[bot(dict(key=new['key'],about='hacked'),'eve','User')],6:[bot(dict(key=new['key'],about='hidden'))],8:[bot(dict(key=book['key'],about='A newer <b>line</b>.',picture='https://evil.example/x.png'))]}
community.gh=lambda path:issues if path.startswith('issues?') else answers[int(path.split('/')[1])]
community.main(); S=json.load(open('community.json')); M=S['mends']
ok(M[book['key'].lower()]['about']=='A newer bline/b.' and M[book['key'].lower()]['different']=='It sings.' and 'picture' not in M[book['key'].lower()],'the newer post counts, field by field, and only plain words and pictures on GitHub')
ok('about' not in M[new['key'].lower()],'an answer that is not the bot\'s, and a hidden post, count for nothing')
ok(book['key'].lower() not in S['posts'],'a post whose title was changed by hand to another plugin is left out')
def merge():
    r=subprocess.run([sys.executable,'merge.py','--force'],capture_output=True,text=True,env={**os.environ,'NOSCAN':'1'}); assert 'CHANGED' in r.stdout,r.stdout+r.stderr; return {p['key']:p for p in pages.rows(d/'site')[2]},pages.js(d/'site/live.js','LIVE')
P,L=merge(); k=book['key']
ok(P[k]['about']==book['about'] and P[k]['kind']=='Languages','words wait until they were read, the kind does not')
for m in S['mends'].values(): m['fit']=True
json.dump(S,open('community.json','w')); P,L=merge(); cells=json.load(open('state.json'))['cells']
ok(P[k]['about']=='A newer bline/b.' and L['votes'][k.lower()][2]=='It sings.','then they stand on the page')
ok(P[new['key']]['kind']=='Voice & media' and P[new['key']]['color']==next(p['color'] for p in before if p['kind']=='Voice & media') and L['pics'][new['key'].lower()]==CAT,'another kind, its colour, and the picture')
ok(gone['key'] not in P and not any(p['project']==many['project'] for p in P.values()) and len(before)-len(P)==1+sum(p['project']==many['project'] for p in before),'taken off, one and a whole project, and nobody else')
ok(len({tuple(c) for c in cells.values()})==len(cells),'no two plugins share a place')
(d/'public/x').mkdir(parents=True); r=subprocess.run(['node','pack.mjs',str(d/'public/x')],capture_output=True,text=True); ok(r.returncode==0 and json.loads(r.stdout)['n']==len(P) and 'A newer bline/b.' in (d/'public/x/text.js').read_text(),'the front page says the same'); 
S.update(mends={}); json.dump(S,open('community.json','w')); P,L=merge(); same=lambda p:(p['key'],p['about'],p['kind'])
ok(sorted(map(same,P.values()))==sorted(map(same,before)),'the posts closed: everything is as the projects say')
shutil.rmtree(d); sys.exit(bad>0)
