// The numbers on the page of a plugin or a maker. They change all day, the pages do not, so they come from numbers.json.
(() => {
'use strict';
const $=s=>document.querySelector(s), all=s=>document.querySelectorAll(s), base='', num=n=>n.toLocaleString('en'), DONE='<svg viewBox="0 0 16 16" aria-hidden="true"><path d="M3 8.500l3.500 3.500L13 4.500"/></svg>';
for(const b of all('.copy')){ const was=b.innerHTML; b.onclick=async()=>{ try{ await navigator.clipboard.writeText(b.previousElementSibling.textContent); b.innerHTML=DONE; }catch{ b.textContent='!'; } setTimeout(()=>{ b.innerHTML=was; },1600); }; }
const share=$('[data-share]'); if(share) share.onclick=async()=>{ const url=$('link[rel=canonical]').href; if(navigator.share&&matchMedia('(pointer:coarse)').matches) return void navigator.share({title:document.title,url}).catch(()=>{}); try{ await navigator.clipboard.writeText(url); share.textContent='Link copied'; }catch{ share.textContent='Could not copy'; } setTimeout(()=>{ share.textContent='Share'; },1600); };
if(location.hash==='#yours'&&$('#yours')) $('#yours').open=true;
// An address with other capitals, or a plugin that left while its maker is still here.
if($('[data-lost]')){ const here=decodeURI(location.pathname).replace(/\/$/,'').toLowerCase(); if(/^\/(p|by)\//.test(here)) fetch(base+'/sitemap.xml').then(r=>r.text()).then(t=>{ const l=[...t.matchAll(/<loc>https:\/\/roamhub\.dev([^<]+)/g)].map(m=>m[1]), hit=l.find(u=>decodeURI(u).toLowerCase()===here); if(hit&&hit!==location.pathname) return location.replace(hit);
    const who=here.split('/')[2], by=l.find(u=>u===`${base}/by/${who}`); if(by){ const a=document.createElement('a'); a.href=by; a.textContent=`See what ${who} made`; $('#lost').append(' ',a,'.'); } }).catch(()=>{}); return; }
const one=$('[data-project]'), many=$('[data-projects]'); if(!one&&!many) return;
fetch(base+'/numbers.json').then(r=>r.json()).then(N=>{
  const list=(one?[one.dataset.project]:many.dataset.projects.split(' ')).map(k=>N.projects[k]).filter(Boolean), love=list.reduce((n,p)=>n+p[0],0), slot=$('[data-stars]');
  if(love){ slot.innerHTML='<svg viewBox="0 0 16 16" aria-hidden="true"><path d="M8 1.800l1.900 4 4.300.5-3.200 3 .9 4.300L8 11.400l-3.900 2.200.9-4.300-3.200-3 4.300-.5z"/></svg>'; slot.append(num(love)); slot.title=`${num(love)} ${love===1?'star':'stars'} on GitHub`; slot.ariaLabel=slot.title; slot.role='img'; }
  if(one&&list[0]){ const [,,changed,asks]=list[0], c=$('[data-changed]'), f=$('[data-fits]'); if(c&&changed) c.textContent=new Date(changed+'T12:00Z').toLocaleDateString('en-GB',{day:'numeric',month:'long',timeZone:'UTC'}); if(f&&asks) f.textContent=asks.endsWith('+')?' or later':' only'; }
  if(/^\d+\.\d+/.test(N.roam)) for(const s of all('code [data-roam]')) s.textContent='^'+N.roam;
}).catch(()=>{});
})();
