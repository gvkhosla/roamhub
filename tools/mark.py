"""The mark: ten squares on a grid of 4 by 4 (four coral, four blue, two yellow). At rest they are a plug. In the bar they slide: plug, a skyline like the islands, plug; twice, then they stay a plug. Pi's own logo is never shown or passed through: Earendil's trademark policy asks not to animate it (1 January 2027).
Writes it wherever it is used. Run from the base folder: python3 tools/mark.py, then tools/og.py for the icons."""
import re
from itertools import permutations
C=dict(r='#f08f88',b='#4d9abf',y='#efbe58')
PLUG=['.y.y','.rrr','b..r','bbb.']; SKY=['.r..','.ry.','brb.','brby']
cells=lambda S,c:[(x,y) for y,l in enumerate(S) for x,v in enumerate(l) if v==c]
far=lambda a,b:abs(a[0]-b[0])+abs(a[1]-b[1])
WAY=[] # colour and the two places of each square, chosen so that all of them together go the shortest way
for c in C:
    A,D=cells(PLUG,c),cells(SKY,c); assert len(A)==len(D)
    q=min(permutations(D),key=lambda q:sum(far(a,d) for a,d in zip(A,q)))
    WAY+=[(c,a,d) for a,d in zip(A,q)]
SQ='M0 0h1.04v1.04h-1.04z' # a hair larger than its place, so that no line of the page shows between two at odd sizes
def parts(moving): return ''.join(f'<path class="q{i}" fill="{C[c]}" d="{SQ}"/>' if moving else f'<path fill="{C[c]}" d="M{a[0]} {a[1]}h1.04v1.04h-1.04z"/>' for i,(c,a,_) in enumerate(WAY))
BLOCKS='class="blocks" '
svg=lambda size,moving:f'<svg {BLOCKS if moving else ""}shape-rendering="crispEdges" width="{size}" height="{size}" viewBox="0 0 4 4" aria-hidden="true">{parts(moving)}</svg>'
HOLD=(3.2,2.4); GO=.5; LAG=.055; SPAN=GO+LAG*(len(WAY)-1); T=sum(HOLD)+2*SPAN
css='/* the mark: ten squares that change places (tools/mark.py) */\n'
for i,(c,*at) in enumerate(WAY):
    f=[(0,*at[0],'')]; t=0
    for n in range(2):
        t+=HOLD[n]; a,b=at[n],at[(n+1)%2]; s=t+LAG*i
        # first along, then up or down, as a square slides on a grid
        if a!=b: f+=[(s,*a,'cubic-bezier(.45,0,.3,1)')]+([(s+GO/2,b[0],a[1],'cubic-bezier(.45,0,.2,1)')] if a[0]!=b[0] and a[1]!=b[1] else [])+[(s+GO,*b,'')]
        t+=SPAN
    f.append((T,*at[0],''))
    css+=f'.q{i}{{transform:translate({at[0][0]}px,{at[0][1]}px);animation:q{i} {T:.3f}s -{HOLD[0]-.7:.1f}s 2}}@keyframes q{i}{{'+''.join(f'{s/T*100:.3f}%{{transform:translate({x}px,{y}px)'+(f';animation-timing-function:{e}' if e else '')+'}' for s,x,y,e in f)+'}'
css+='@media(prefers-reduced-motion:reduce){.blocks path{animation:none!important}}\n/* end of the mark */\n'
if __name__=='__main__':
    def ed(p,pat,new):
        s=open(p).read(); s,k=re.subn(pat,lambda m:new,s,count=1,flags=re.S); assert k==1,(p,pat); open(p,'w').write(s)
    ed('site/style.css',r'/\* the mark: .*?/\* end of the mark \*/\n',css)
    ed('site/index.html',r'(?<=aria-label="RoamHub, to the top">)<svg.*?</svg>',svg(28,True)); ed('site/index.html',r'(?<=<div class="foot"><div>)<svg.*?</svg>',svg(20,False))
    ed('live/pages.py',r'(?<=<a class="mark" href="/">)<svg.*?</svg>',svg(28,True)); ed('live/pages.py',r'<g (?:shape-rendering="crispEdges" )?transform="translate\(9 [\d.]+\) scale\([\d.]+\)">.*?</g>',f'<g shape-rendering="crispEdges" transform="translate(9 6) scale(4)">{parts(False)}</g>')
    for f in ('web/og.html','web/card.html'): ed(f,r'(?<=<div class="m">)<svg.*?</svg>',svg(34,False))
    open('web/icon.svg','w').write(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="-.5 -.5 5 5" shape-rendering="crispEdges">{parts(False)}</svg>\n'); print(f'{T:.1f} s')
