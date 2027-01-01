/* What a plugin can touch, in its window. By "reach". live/reach/page.mjs puts the facts (window.TOUCH) in front; app.js loads the file with the first window. */
(() => {
'use strict';
const T=window.TOUCH, el=(tag,props={},...kids)=>{ const n=Object.assign(document.createElement(tag),props); n.append(...kids); return n; };
const SIGN={ commands:'M1.500 2.500h13v11h-13zM4 6l2.500 2L4 10M8.500 10.500h3', files:'M3 1.500h6.500L13 5v9.500H3zM9.500 1.500V5H13M5.500 8.500h5M5.500 11h5', network:'M8 1.500a6.500 6.500 0 1 0 0 13 6.500 6.500 0 0 0 0-13zM1.500 8h13M8 1.500c2.200 2 2.800 4.200 2.800 6.500S10.200 12.500 8 14.500C5.800 12.500 5.200 10.300 5.200 8S5.800 3.500 8 1.500z', secrets:'M5 7.500a3 3 0 1 0 0 6 3 3 0 0 0 0-6zM7.200 8.300l6.300-6.300M11 4.500l2 2M9.300 6.200l1.400 1.400',
  microphone:'M8 1.500A2 2 0 0 0 6 3.500v4a2 2 0 0 0 4 0v-4a2 2 0 0 0-2-2zM3.500 7.500a4.500 4.500 0 0 0 9 0M8 12v2.500', camera:'M1.500 4.500h3L6 2.500h4l1.500 2h3v9h-13zM8 6.500a2.300 2.300 0 1 0 0 4.600 2.300 2.300 0 0 0 0-4.600z', screen:'M1.500 2.500h13v8.500h-13zM5.500 14h5M8 11v3', agents:'M1.500 2.500h13v8.500H7l-3 3v-3H1.500zM4.500 5.500h7M4.500 8h4.500', inside:'M1.500 7.500L8 2l6.500 5.500M3.500 6v8h9V6M6.500 14v-4h3v4', unclear:'M7 2a5 5 0 1 0 0 10A5 5 0 0 0 7 2zM10.700 10.700l3.800 3.800' };
const draw=name=>{ const s=document.createElementNS('http://www.w3.org/2000/svg','svg'), p=document.createElementNS('http://www.w3.org/2000/svg','path'); s.setAttribute('viewBox','0 0 16 16'); s.setAttribute('aria-hidden','true'); p.setAttribute('d',SIGN[name]||SIGN.unclear); s.append(p); return s; };
const day=s=>new Date(s+'T12:00Z').toLocaleDateString('en-GB',{day:'numeric',month:'long',timeZone:'UTC'});
let all; // the whole file with the places in the code: only for who asks for them
const whole=src=>all??=fetch(src).then(r=>r.ok?r.json():Promise.reject(Error(r.status))).catch(e=>{ all=null; throw e; });
/** Fills `box` for plugin number i; false when its code was not read. how: what "How we read the code" does. */
T.fill=(box,i,{key,repo,src,how,among})=>{ const f=T.list[i]; if(!f) return false; const [read,older,gap,...l]=f, rows=[];
  for(let k=0;k<l.length;k+=2){ const [sign,what]=T.said[l[k]], li=el('li',{},draw(sign),el('b',{textContent:what})); if(l[k+1]) li.append(el('span',{textContent:l[k+1]})); li.dataset.sign=sign; rows.push(li); }
  const where=el('button',{type:'button',className:'link',textContent:'Show me in the code'}), more=el('button',{type:'button',className:'link',textContent:'How we read it'}), ask=el('p',{className:'ask'},where,more); more.onclick=how;
  if(!repo||!rows.some(r=>!['inside','unclear'].includes(r.dataset.sign))) where.remove();
  where.onclick=async()=>{ where.disabled=true; try{ const p=(await whole(src)).plugins[key]; for(const r of rows){ const m=/^(.+):(\d+)$/.exec(p.at[r.dataset.sign]||''); if(!m||!/^[\da-f]{40}$/.test(p.commit)) continue; const a=el('a',{href:`https://github.com/${repo}/blob/${p.commit}/${m[1].split('/').map(encodeURIComponent).join('/')}#L${m[2]}`,target:'_blank',rel:'noopener',textContent:`${m[1].split('/').pop()}, line ${m[2]}`}); r.append(a); } where.remove(); }catch{ where.disabled=false; where.textContent='Not now. Try again'; } };
  box.replaceChildren(el('h3',{textContent:'What it can touch'}),el('ul',{role:'list'},...rows),el('p',{className:'small',textContent:`${gap?T.gap[gap-1]+' ':''}A program read its code on ${day(T.day[read])}${older?', and the project has changed since':''}. It can miss things.${among?' This is about this plugin, not the others its project installs.':''}`}),ask); return true; };
dispatchEvent(new Event('touch'));
})();
