"""Finds the picture a maker shows in the README: pics.json, one address per plugin, shown only in that plugin's opened card. A plugin in a folder of its own needs a README there; the project's README counts when the project holds one or two plugins. Badges, logos and pictures from other hosts than GitHub are left out. Only projects changed since the last look are read."""
import json,re,subprocess,posixpath
from urllib.parse import quote,unquote
def load(f,d):
    try: return json.load(open(f))
    except FileNotFoundError: return d
S=load('pics.json',{'seen':{},'pics':{}}); stars=load('stars.json',{})['repos']; st=load('state.json',{}); by={}
for u in [b['url'] for b in load('base.json',[]) if b['id'] in st['cells']]+[c['repo']+('/tree/HEAD/'+c['path'] if c['path'] else '') for c in st['new'].values() if not c.get('url')]:
    p=u.split('/'); by.setdefault('/'.join(p[:2]).lower(),set()).add('/'.join(p[4:]))
due=[r for r in sorted(by) if r in stars and S['seen'].get(r)!=stars[r].get('pushed')][:1200]
def picture(text,repo,folder):
    text=text[:30_000] # what is made to keep the patterns below busy takes the square of its length
    text=re.sub(r'<!--.*?-->','',text,flags=re.S); text=re.sub(r'^[ \t]*(```+|~~~+).*?^[ \t]*\1[ \t]*$|`[^`\n]+`','',text,flags=re.S|re.M) # an address inside code is an example
    for a,b in re.findall(r'!\[[^\]]*\]\(\s*<?([^)\s>]+)|<img[^>]+?src=["\']([^"\']+)',text):
        u=(a or b).strip()
        if re.search(r'badge|shields\.io|logo|icon|avatar|star-history|banner-ad|sponsor|qr',u,re.I) or '..' in u and u.count('..')>folder.count('/')+1: continue
        m=re.match(r'https://github\.com/([\w.-]+/[\w.-]+)/(?:blob|raw)/([^?#]+)',u)
        if m: u=f'https://raw.githubusercontent.com/{m[1]}/{m[2]}'
        if re.match(r'https://github\.com/user-attachments/assets/[\w-]+$',u): return u
        if u.startswith('https://'):
            if re.match(r'https://(raw|user-images)\.githubusercontent\.com/[^\s"<>]+\.(png|jpe?g|webp|gif)$',u,re.I): return u
            continue
        if re.match(r'[a-z]+:|//|#',u,re.I) or not re.search(r'\.(png|jpe?g|webp|gif)([?#].*)?$',u,re.I): continue
        path=posixpath.normpath(posixpath.join('' if u.startswith('/') else folder,unquote(re.sub(r'[?#].*','',u)).lstrip('/')))
        if not path.startswith('..'): return f'https://raw.githubusercontent.com/{repo}/HEAD/{quote(path)}'
asks=[(r,f) for r in due for f in sorted(by[r])[:60]]; read=0
for i in range(0,len(asks),40):
    b=asks[i:i+40]; q='query{'+' '.join(f'r{j}:repository(owner:{json.dumps(r.split("/")[0])},name:{json.dumps(r.split("/")[1])}){{nameWithOwner own:object(expression:{json.dumps("HEAD:"+(f+"/" if f else "")+"README.md")}){{...on Blob{{text}}}} top:object(expression:"HEAD:README.md"){{...on Blob{{text}}}}}}' for j,(r,f) in enumerate(b))+'}'
    out=subprocess.run(['gh','api','graphql','--input','-'],input=json.dumps({'query':q}),capture_output=True,text=True,timeout=120).stdout
    try: d=json.loads(out)['data']
    except Exception: print('some READMEs not read, next time'); break
    for j,(r,f) in enumerate(b):
        v=d.get(f'r{j}') or {}; k=(r+('/'+f if f else '')).lower(); t=lambda o:(v.get(o) or {}).get('text') or ''
        p=picture(t('own'),v.get('nameWithOwner',r),f) or (picture(t('top'),v.get('nameWithOwner',r),'') if len(by[r])<3 else None); read+=1
        if p and len(p)<400: S['pics'][k]=p
        else: S['pics'].pop(k,None)
else:
    for r in due: S['seen'][r]=stars[r].get('pushed')
json.dump(S,open('pics.json','w')); print('READMEs read',read,', pictures',len(S['pics']))
