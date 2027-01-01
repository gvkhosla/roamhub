"""Do the pages of plugins and makers stay as they are when only numbers move? python3 tools/still.py, from the base folder. Builds them from site/live.js as it is, then with other stars, dates and another Pi Roam, then without the last 30 plugins found, and counts the files that differ."""
import json,pathlib,shutil,sys,tempfile
sys.path.insert(0,'live'); import homes,pages
src=pathlib.Path('site'); text=(src/'live.js').read_text(); L=pages.js(src/'live.js','LIVE')
def made(L):
    d=pathlib.Path(tempfile.mkdtemp()); s=d/'site'; out=d/'public'; s.mkdir(); out.mkdir(parents=True,exist_ok=True)
    for f in ('app.js','data.js'): shutil.copy(src/f,s/f)
    (s/'live.js').write_text('window.LIVE='+json.dumps(L)+';'); pages.build(s,out); homes.build(s,out,'',lambda f:f)
    files={str(f.relative_to(out)):f.read_bytes() for x in ('p','by') for f in (out/x).rglob('*.html')}; shutil.rmtree(d); return files
differ=lambda a,b:sum(a[k]!=b[k] for k in a if k in b)
was=made(L); M=json.loads(json.dumps(L)); M.update(updated='2027-02-02T02:02Z',roam=['1.13.0','2027-02-02'],days=[],npm=[])
for r in M['stars']['repos'].values(): r[0]+=17; r[1]+=3; r[3]='2027-02-02'; r[4]=r[4][:-1]+'!' if r[4] else ''
n=differ(was,made(M)); print('only numbers moved:',n,'of',len(was),'pages changed')
M=json.loads(json.dumps(L)); k=len(M['new']); M['new']=M['new'][:-30]; b=len(M['pos']); M['ready']=M['ready'][:b+k-30]; M['tried']=M['tried'][:b+k-30]
old=made(M); print('30 new plugins:',len(was)-len(old),'pages added,',differ(old,was),'changed'); sys.exit(n>0)
