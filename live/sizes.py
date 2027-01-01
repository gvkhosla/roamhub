"""How large is each picture in pics.json: sizes.json, one [width, height, bytes] per address, 0 when there is no such picture any more. A plugin's page needs it to leave the right room before the picture is there, and to know whether it is good enough to stand for the plugin when somebody shares the link. Reads the first 64 KB of each from GitHub's file host, not its API, and only when the project changed since the last look."""
import json,os,re,struct,time,urllib.error,urllib.request
from concurrent.futures import ThreadPoolExecutor
def load(f,d):
    try: return json.load(open(f))
    except FileNotFoundError: return d
def size(b):
    """Width and height from the first bytes of a PNG, GIF, WebP or JPEG. None when it is none of them."""
    if b[:8]==b'\x89PNG\r\n\x1a\n': return struct.unpack('>II',b[16:24])
    if b[:4]==b'GIF8': return struct.unpack('<HH',b[6:10])
    if b[:4]==b'RIFF' and b[8:12]==b'WEBP':
        if b[12:16]==b'VP8X': return 1+int.from_bytes(b[24:27],'little'),1+int.from_bytes(b[27:30],'little')
        if b[12:16]==b'VP8L': n=int.from_bytes(b[21:25],'little'); return 1+(n&0x3fff),1+(n>>14&0x3fff)
        if b[12:16]==b'VP8 ': return tuple(v&0x3fff for v in struct.unpack('<HH',b[26:30]))
    if b[:2]==b'\xff\xd8':
        i=2
        while i+9<len(b):
            if b[i]!=255: i+=1; continue
            m=b[i+1]
            if m==255: i+=1; continue
            if 0xc0<=m<=0xcf and m not in (0xc4,0xc8,0xcc): h,w=struct.unpack('>HH',b[i+5:i+9]); return w,h
            i+=2 if m in (1,*range(0xd0,0xd9)) else 2+struct.unpack('>H',b[i+2:i+4])[0]
def look(u):
    """[width, height, bytes], 0 when it is gone or no picture, None when GitHub did not answer."""
    try:
        with urllib.request.urlopen(urllib.request.Request(u,headers={'Range':'bytes=0-65535','User-Agent':'roamhub/1.0 (+https://roamhub.dev)'}),timeout=20) as r: b=r.read(65536); n=(r.headers.get('Content-Range') or '').rsplit('/',1)[-1] or r.headers.get('Content-Length')
        s=size(b); return [*s,int(n) if str(n).isdigit() else 0] if s and all(s) else 0
    except urllib.error.HTTPError as e: return 0 if e.code in (403,404,410) else None
    except Exception: return None
if __name__=='__main__':
    S=load('sizes.json',{}); stars=load('stars.json',{}).get('repos',{}); want={}
    for k,u in load('pics.json',{'pics':{}})['pics'].items(): want[u]=(stars.get('/'.join(k.split('/')[:2])) or {}).get('pushed','')
    for m in load('community.json',{}).get('mends',{}).values():
        if m.get('picture'): want[m['picture']]='mended'
    S={u:v for u,v in S.items() if u in want}; due=[u for u,p in want.items() if u not in S or S[u][1]!=p]; end=time.time()+int(os.environ.get('SIZES','60'))
    with ThreadPoolExecutor(12) as ex:
        for u,s in zip(due,ex.map(lambda u:look(u) if time.time()<end else None,due)):
            if s is not None: S[u]=[s,want[u]]
    json.dump(S,open('sizes.json.tmp','w')); os.replace('sizes.json.tmp','sizes.json'); print('pictures measured',len(due),', good ones',sum(bool(v[0]) for v in S.values()),'of',len(want))
