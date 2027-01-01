// The collections, on the front page and on their own pages. The pictures wait until somebody comes near them.
(() => {
'use strict';
const list=document.querySelector('#sets'), wide=matchMedia('(min-width:861px)');
if(list){
  const all=[...list.children], load=li=>{ li?.classList.add('seen'); for(const i of li?.querySelectorAll('img[data-src]')||[]){ i.onerror=()=>i.remove(); i.src=i.dataset.src; i.removeAttribute('data-src'); } };
  // Each day another one is open when you come. Pointing at a title, or going to it with the keyboard, opens that one.
  let met=false; const open=li=>{ for(const o of all) o.classList.toggle('on',o===li); if(wide.matches&&met) load(li); };
  if(!list.matches('.grid')){ open(all[Math.floor(Date.now()/864e5)%all.length]); met=true; for(const li of all){ let t; li.addEventListener('pointerenter',e=>{ if(e.pointerType!=='touch'){ load(li); t=setTimeout(()=>open(li),60); } }); li.addEventListener('pointerleave',()=>clearTimeout(t)); li.addEventListener('focusin',()=>open(li)); } }
  const near=new IntersectionObserver(seen=>{ for(const s of seen) if(s.isIntersecting&&(!wide.matches||list.matches('.grid')||s.target.matches('.on'))){ load(s.target); near.unobserve(s.target); } },{rootMargin:'300px'}); for(const li of all) near.observe(li);
  wide.addEventListener('change',()=>load(list.querySelector('.on')));
}
const say=(b,text)=>{ b.dataset.was||=b.textContent; clearTimeout(b.wait); b.setAttribute('aria-live','polite'); b.style.minWidth=b.offsetWidth+'px'; b.textContent=text; b.wait=setTimeout(()=>{ b.textContent=b.dataset.was; },1600); };
const copy=async(b,text)=>{ try{ await navigator.clipboard.writeText(text); say(b,'Copied'); }catch{ say(b,'Could not copy'); } };
for(const b of document.querySelectorAll('[data-copies]')) b.onclick=()=>copy(b,document.getElementById(b.dataset.copies).textContent);
const hand=!!navigator.share&&matchMedia('(pointer:coarse)').matches;
for(const b of document.querySelectorAll('[data-link]')){ if(hand) b.textContent='Share'; b.onclick=()=>hand?navigator.share({title:b.dataset.title,url:b.dataset.link}).catch(()=>{}):copy(b,b.dataset.link); }
})();
