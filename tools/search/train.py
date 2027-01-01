"""Makes site/words.bin: a small vector for each everyday word, so the page's search understands "talk instead of typing" without a server. By hand, seldom: cd to the base folder, python3 live/web.py, then
  uv run --with sentence-transformers --with model2vec --with wordfreq python tools/search/train.py [words] [dims] [out]
A large language model (BAAI/bge-base-en-v1.5, MIT) reads 200,000 everyday sentences (tatoeba.org, CC BY 2.0) and says which plugins each is closest to; the small vectors are trained to say the same. Then it learns from 9,000 wishes a model on the same computer made up for the plugins (made_up.py). Starting point: minishlab/potion-base-32M (MIT). The sentences and the model stay here, only numbers for single words are published. New plugins need nothing: the page adds up the vectors of their own words."""
import bz2,json,math,os,re,sys,random,unicodedata,urllib.request,collections,struct
import numpy as np, torch
from wordfreq import top_n_list
N=int(sys.argv[1]) if len(sys.argv)>1 else 7000; d=int(sys.argv[2]) if len(sys.argv)>2 else 48; out=sys.argv[3] if len(sys.argv)>3 else 'site/words.bin'; steps=int(os.environ.get('STEPS','7000')); EXTRA=int(os.environ.get('EXTRA','2400'))
here=os.path.dirname(os.path.abspath(__file__)); C=os.environ.get('CACHE','/tmp/pi-search'); os.makedirs(C,exist_ok=True); random.seed(1); np.random.seed(1); torch.manual_seed(1); dev='mps' if torch.backends.mps.is_available() else 'cpu'
# --- the same two functions as in site/search.js
cut=lambda s:re.findall(r'[^\W_]+',''.join(c for c in unicodedata.normalize('NFKD',s.lower()) if not unicodedata.combining(c)))
def stem(w):
    if len(w)<4 or re.search(r'\d|[^a-z]',w): return w
    if len(w)>4 and w.endswith('ies'): w=w[:-3]+'y'
    elif w.endswith('s') and not re.search('(ss|us|is)$',w): w=w[:-1]
    for e in ('ing','ed'):
        if w.endswith(e) and len(w)-len(e)>2 and re.search('[aeiouy]',w[:-len(e)]):
            w=w[:-len(e)]; w=w[:-1] if re.search(r'([bdgkmnprtv])\1$',w) else w; break
    return w[:-1] if len(w)>3 and w.endswith('e') else w
P=json.load(open(os.environ.get('PLUGINS','web/public/plugins.json')))['plugins']; names=[p['name'] for p in P]; about=[p['name']+': '+p['about'] for p in P]
words=[[stem(w) for w in cut(t)] for t in about]; df=collections.Counter(w for d_ in words for w in set(d_))
voc=[]; seen=set()
for w in [w for w,_ in df.most_common() if df[w]>1]+[stem(w) for x in top_n_list('en',N) for w in cut(x)]+[w for w,_ in df.most_common()]:
    if w not in seen and re.fullmatch('[a-z]{2,16}',w): seen.add(w); voc.append(w)
voc=sorted(voc); ix={w:i+1 for i,w in enumerate(voc)}; print(len(voc),'words')
# --- what people might type: everyday sentences, single words, and pieces of descriptions; never the wishes of the test
f=C+'/texts.json'
if not os.path.exists(f):
    b=C+'/eng.bz2'
    if not os.path.exists(b): urllib.request.urlretrieve('https://downloads.tatoeba.org/exports/per_language/eng/eng_sentences.tsv.bz2',b)
    test={j['wish'].lower() for j in json.load(open(here+'/judged.json'))}; S=set()
    for l in bz2.open(b,'rt'):
        s=l.rstrip('\n').split('\t')[2]
        if 2<len(s.split())<15 and not re.search(r"\b(Tom|Mary|Mennad|Sami|Layla|Ziri|Yanni|Skura|John|Algeria\w*|Kabyl\w*|Berber|Islam|Boston|Australia|Rima|Walid|Gabor|Martino)\b",s): S.add(s)
    S=random.sample(sorted(S),200000); S+=[w for w in top_n_list('en',12000)]*2
    for a in about: S+=[x.strip() for x in re.split(r'[:,.;]| and ',a) if 2<len(x.split())<15]
    S=[s for s in S if s.lower().strip(' .?!') not in test]; json.dump(S,open(f,'w'))
S=json.load(open(f)); f=C+'/teacher.npz'
if not os.path.exists(f):
    from sentence_transformers import SentenceTransformer
    m=SentenceTransformer('BAAI/bge-base-en-v1.5',device=dev); T=m.encode(['Represent this sentence for searching relevant passages: '+s for s in S],normalize_embeddings=True,batch_size=512).astype('float16'); D=m.encode(about,normalize_embeddings=True,batch_size=128).astype('float16'); np.savez(f,T=T,D=D)
z=np.load(f); T=torch.tensor(z['T'].astype('float32')).to(dev); D=torch.tensor(z['D'].astype('float32')).to(dev)
# made-up wishes: here the plugin it was made for counts as much as what the large model says
W=json.load(open(C+'/wishes.json')) if os.path.exists(C+'/wishes.json') else {}; key={p['key']:i for i,p in enumerate(P)}; test={j['wish'].lower() for j in json.load(open(here+'/judged.json'))}
M=[(w,key[k]) for k,l in W.items() if k in key for w in l if 1<len(w)<90 and w.lower() not in test]; print(len(M),'made-up wishes')
if M:
    f=C+'/made.npz'
    if not os.path.exists(f) or len(np.load(f)['T'])!=len(M):
        from sentence_transformers import SentenceTransformer
        np.savez(f,T=SentenceTransformer('BAAI/bge-base-en-v1.5',device=dev).encode(['Represent this sentence for searching relevant passages: '+w for w,_ in M],normalize_embeddings=True,batch_size=512).astype('float16'))
    T2=torch.tensor(np.load(f)['T'].astype('float32')).to(dev); at=torch.tensor([i for _,i in M]).to(dev)
def table(L,n): # rows of word numbers, 0 is nothing
    a=np.zeros((len(L),n),'int64')
    for i,l in enumerate(L):
        l=[ix[w] for w in l if w in ix][:n]; a[i,:len(l)]=l
    return torch.tensor(a).to(dev)
q=table([[stem(w) for w in cut(s)] for s in S],16); dd=table(words,48); q2=table([[stem(w) for w in cut(s)] for s,_ in M],16) if M else None
from model2vec import StaticModel
pm=StaticModel.from_pretrained('minishlab/potion-base-32M'); V=np.array([pm.embedding[pm.tokenize([w])[0]].sum(0) if len(pm.tokenize([w])[0]) else np.zeros(pm.dim) for w in voc]); _,_,Vt=np.linalg.svd(V,full_matrices=False); X=V@Vt[:d].T; X/=np.abs(X).mean()*1.25
E=torch.nn.Parameter(torch.tensor(np.vstack([np.zeros(d),X]).astype('float32')).to(dev)); k=torch.nn.Parameter(torch.tensor(math.log(20.)).to(dev)); opt=torch.optim.Adam([{'params':[E],'lr':.02},{'params':[k],'lr':.005}]); sched=torch.optim.lr_scheduler.CosineAnnealingLR(opt,steps)
def four(E): lim=3.; x=(E/lim).clamp(-1,1)*7; return ((x.round()-x).detach()+x)*lim/7
def vec(E,a,drop=0):
    m=(a>0).float()
    if drop: m=m*(torch.rand_like(m)>drop)
    return torch.nn.functional.normalize((E[a]*m[...,None]).sum(1),dim=1,eps=1e-3)
single=torch.tensor([' ' not in s for s in S]).to(dev)
for i in range(steps):
    b=torch.randint(0,len(S),(512,),device=dev); e=four(E); s=vec(e,q[b])@vec(e,dd,.15).T*k.exp(); t=(T[b]@D.T)*30
    # Everyday sentences stand among the plugins as well. Without them, all words that no plugin uses yet end up in one corner, and the first new plugin that does use some of them answers every odd question.
    o=torch.randint(0,len(S),(EXTRA,),device=dev); s=torch.cat([s,vec(e,q[b])@vec(e,q[o]).T*k.exp()],1); t=torch.cat([t,(T[b]@T[o].T)*30],1)
    loss=torch.nn.functional.kl_div(s.log_softmax(1),t.log_softmax(1),log_target=True,reduction='batchmean')
    if M:
        b=torch.randint(0,len(M),(512,),device=dev); l=(vec(e,q2[b],.1)@vec(e,dd,.15).T*k.exp()).log_softmax(1); t=((T2[b]@D.T)*30).log_softmax(1)
        loss=loss+float(os.environ.get('MADE','.8'))*(torch.nn.functional.kl_div(l,t,log_target=True,reduction='batchmean')+torch.nn.functional.nll_loss(l,at[b]))
    opt.zero_grad(); loss.backward(); opt.step(); sched.step()
    if i%1000==0 or i==steps-1: print(i,round(loss.item(),3),round(k.exp().item(),1),flush=True)
x=((E/3.).clamp(-1,1)*7).round().detach().cpu().numpy()[1:].astype(int)+8 # 1 to 15
if d%2: raise SystemExit('dims must be even')
x=x.reshape(len(voc),d); text=' '.join(voc).encode(); body=(x[:,0::2]*16+x[:,1::2]).astype('uint8').tobytes()
open(out,'wb').write(struct.pack('<III',len(voc),d,len(text))+text+body); print(out,os.path.getsize(out)//1024,'KB')
