"""python3 test_guard.py: the rules of guard.py, told as the tricks they are meant to stop."""
import datetime as D,io,os,json,tempfile,contextlib,guard as G
now=D.datetime(2027,1,2,12,tzinfo=D.timezone.utc); known={'1':['2015-01-01T00:00:00Z',1],'2':['2016-01-01T00:00:00Z',1],'3':['2018-01-01T00:00:00Z',1],'4':['2026-12-30T00:00:00Z',1],'5':['2019-01-01T00:00:00Z',0],**{str(i):['2026-12-31T00:00:00Z',0] for i in range(10,90)}}
def c(given,owner='maker'): return G.counts(given,owner,known,now)
assert c({1:'a',2:'b',3:'c'})==3
assert c({1:'maker',2:'b'})==1                       # a star for yourself
assert c({1:'a',4:'new',5:'empty'})==1               # accounts made this week, or never used
assert c({1:'a',2:'b',**{i:f'x{i}' for i in range(10,60)}})==0 # bought by the hundred: the two real ones do not save it
R={n:dict(stars=s,day=d,made=m,owner=1,name=n) for n,s,d,m in (('honest/new',9,9,'2026-12-31T00:00:00Z'),('honest/two',8,8,'2026-12-25T00:00:00Z'),('thief/new',7,7,'2026-12-31T00:00:00Z'),('badlogic/voice',80,3,'2026-12-21T00:00:00Z'),('badiogic/voice',6,6,'2026-12-30T00:00:00Z'),('fast/one',50,50,'2027-01-02T09:00:00Z'),('few/one',2,2,'2026-12-25T00:00:00Z'),('forker/one',5,5,'2026-12-25T00:00:00Z'))}
text=lambda s:f'{s} does something useful that nobody else has done before'
rows=[(n,'Name',text(n),'') for n in R if n!='thief/new']+[('thief/new','Name',text('badlogic/voice'),'')]
with contextlib.redirect_stdout(io.StringIO()): got=G.cards(rows,R,{'forker/one'},now)
assert got==['honest/new','badlogic/voice'],got      # one for each maker; copy, look-alike, fork, hours-old and too few stay out
with tempfile.TemporaryDirectory() as d:
    here=os.getcwd(); os.chdir(d); assert G.off()==[]; json.dump([{'what':'bad/one','on':'2 January 2027','why':'steals passwords'},'https://github.com/Some/Repo/tree/main/plugins/x','evil/*','some.plugin-id'],open('off.json','w')); off=G.off()
    json.dump(['what is this?'],open('off.json','w'))
    try: G.off(); slip=False
    except SystemExit: slip=True
    os.chdir(here); assert slip               # a slip in the file stops the update, it brings nothing back
assert [x['what'] for x in off]==['bad/one','some/repo/plugins/x','evil/*','some.plugin-id'],off
assert G.taken('bad/one/plugins/y',off)['why']=='steals passwords' and not G.taken('bad/one2',off) and not G.taken('some/repo',off) and G.taken('evil/anything/at/all',off) and not G.taken('evil2/x',off)
was={'a/b':dict(owner=1,made='2026-12-21',name='a/b')}; out={'a/b':dict(owner=2,made='2027-01-01',name='a/b')}
with contextlib.redirect_stdout(io.StringIO()): G.same(out,was); assert out['a/b']['other'] and G.lost('a/b',out) and G.lost('gone/away',out); again={'a/b':dict(owner=2,made='2027-01-01',name='a/b')}; G.same(again,out)
assert again['a/b']['other']                          # it stays so at the next look
mine={'a/b':dict(owner=1,made='2027-01-01',name='a/b')}; G.same(mine,was); assert not mine['a/b']['other'] # its maker made it anew
print('ok')
