// The plugins as site/app.js counts them, for the share image and the film.
const COLORS=['#4d9abf','#f08f88','#c6c6c6','#6ab98e','#efbe58','#a798d6','#83ccd2'];
const ALL=[...PLUGINS.map((r,i)=>LIVE.pos[i]&&{name:r[0],repo:r[2],t:r[5],g:r[6],lx:LIVE.pos[i][0],ly:LIVE.pos[i][1]}).filter(Boolean),...LIVE.new.map(r=>({name:r[0],repo:r[2],t:r[5],g:r[6],lx:r[7],ly:r[8]}))].map((p,i)=>({...p,i}));
{ const n={}; for(const p of ALL) n[p.repo.toLowerCase()]=(n[p.repo.toLowerCase()]||0)+1; for(const p of ALL){ const s=LIVE.stars.repos[p.repo.toLowerCase()]; p.love=s&&s[2]>=LIVE.stars.since?s[0]:0; p.tall=p.love/n[p.repo.toLowerCase()]; p.many=n[p.repo.toLowerCase()]; } }
