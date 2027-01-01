// The search as it was on 1 January 2027 (app.js of commit 82b9a76), only to compare with.
import { world } from "./world.mjs"; const { P: TODAY, TERR, IDEAS } = world();
const ALIKE=['phone iphone ios mobile android pwa','voice dictate dictation speech microphone speak aloud transcribe','usage quota limit limits meter spend cost budget','worktree worktrees branch branches','theme themes colour color colours colors look skin palette','browser chrome safari firefox web','memory remember recall knowledge','notify notification notifications alert alerts ping push','secret secrets password passwords 1password vault keychain credentials','kanban board boards','todo todos to-do task tasks checklist','schedule scheduled cron automation automations recurring','git github gitlab pr prs','diff diffs review','session sessions thread threads chat chats','coordinator orchestrator orchestrate delegate supervisor','picture pictures image images photo','database sql postgres sqlite','calendar agenda events','mail email gmail inbox','note notes obsidian notion markdown','server ssh remote host hosting','safety safe approve approval approvals permission permissions guard sandbox','font fonts typography','sidebar rail navigation','translate translation language languages','context compaction compact tokens','question questions ask form','game games play','computer desktop mac','research papers sources citations','music sound sounds audio spotify','model models provider providers router','search find'].map(r=>r.split(' '));
const NAMES=new Set('obsidian notion spotify gmail github gitlab safari firefox chrome 1password postgres sqlite'.split(' ')); // a name finds only itself
const SKIP=new Set('a an the for to of in on my me i with and or that which is are it its from by want need plugin plugins pi roam some something find'.split(' '));
const plain=s=>s.toLowerCase().normalize('NFKD').replace(/[\u0300-\u036f]/g,''), cut=s=>plain(s).match(/[\p{L}\p{N}]+/gu)||[];
const IDEA=k=>k>=0?IDEAS[k]:'';
const VOCAB=new Map(); let full=false; // the words are sorted into the index once the descriptions are here
const wordsOf=p=>[[plain(p.name),new Set(cut(p.name)),1],[plain(IDEA(p.idea)),new Set(cut(IDEA(p.idea))),.5],[plain(p.desc),new Set(cut(p.desc)),.45],[plain(TERR[p.t]),new Set(cut(TERR[p.t])),.35],[plain(p.repo),new Set(cut(p.repo)),.4]];
function index(){ for(const p of TODAY){ p.f=wordsOf(p); for(const f of p.f) for(const w of f[1]) VOCAB.set(w,(VOCAB.get(w)||0)+1); } full=true; }
const hit=(p,w)=>{ let best=0; for(const [text,set,k] of p.f){ let v=0; if(set.has(w)) v=10; else if(w.length>1&&[...set].some(x=>x.startsWith(w))) v=7; else if(w.length>2&&text.includes(w)) v=3; if(v*k>best) best=v*k; } return best; };
const close=(a,b)=>{ if(Math.abs(a.length-b.length)>1) return false; let i=0; while(i<a.length&&a[i]===b[i]) i++; const A=a.slice(i),B=b.slice(i); return A.slice(1)===B.slice(1)||A.slice(1)===B||A===B.slice(1)||(A[0]===B[1]&&A[1]===B[0]&&A.slice(2)===B.slice(2)); };
function search(text) {
  const t=plain(text).trim(); if(/^[\w.-]+\/[\w.-]+/.test(t)){ const l=TODAY.filter(p=>p.key.toLowerCase().startsWith(t)); if(l.length) return {list:l.map(p=>[p,1]),words:[]}; }
  let w=cut(t); const kept=w.filter(x=>!SKIP.has(x)); if(kept.length) w=kept; let mended='';
  // A word no plugin uses may be a slip of the finger: take the commonest word one letter away.
  w=w.map(x=>{ if(x.length<4||[...VOCAB.keys()].some(v=>v.includes(x))) return x; const c=[...VOCAB].filter(([v])=>v.length>3&&close(x,v)).sort((a,b)=>b[1]-a[1])[0]; if(c) mended=c[0]; return c?c[0]:x; });
  const also=w.map(x=>x.length>1&&!NAMES.has(x)?(ALIKE.find(r=>r.includes(x))||[]).filter(y=>y!==x):[]);
  const rated=TODAY.map(p=>{ let sum=0,n=0; w.forEach((x,k)=>{ let v=hit(p,x); if(v<4.5) for(const y of also[k]){ if(p.f.some(([,set])=>set.has(y))) v=Math.max(v,hit(p,y)*.5); } if(v){ sum+=v; n++; } }); if(n>1&&p.f[0][0].includes(w.join(' '))) sum+=8; else if(n===1&&w.length===1&&p.f[0][0]===w[0]) sum+=4; return [p,sum+(n?Math.min(8,Math.log2(1+p.love)*1.1):0),n]; });
  let list=rated.filter(r=>r[2]===w.length); const all=list.length>0; if(!all) list=rated.filter(r=>r[2]===Math.max(...rated.map(r=>r[2]))&&r[2]);
  return {list,words:[...w,...also.flat()],mended,near:!all&&w.length>1&&list.length>0};
}

index(); export const old = (t) => search(t).list.sort((a, b) => b[1] - a[1] || b[0].love - a[0].love || a[0].name.localeCompare(b[0].name)).map((r) => r[0].i);
