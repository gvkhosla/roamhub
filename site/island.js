/* The picture of the page: every kind of plugin is an island, every plugin a block on it, and the more stars a block has the taller it stands.
   Drawn pixel by pixel into a small picture and then enlarged, so it stays pixel art at every size. Used by app.js, web/og.html and the film. */
window.Island = (list, colors) => {
  const hash=(a,b=0)=>{ const v=Math.sin(a*127.1+b*311.7+7.3)*43758.5453; return v-Math.floor(v); };
  const kinds=[...new Set(list.map(p=>p.t))].map(t=>({t,all:list.filter(p=>p.t===t)})).sort((a,b)=>b.all.length-a.all.length);
  for(const k of kinds) if(k.all[0].lx!==undefined){ k.x0=k.all.reduce((s,p)=>s+p.lx,0)/k.all.length; k.y0=k.all.reduce((s,p)=>s+p.ly,0)/k.all.length; } for(const k of kinds) k.r=Math.sqrt(k.all.length/Math.PI)*1.03;
  const I={ kinds, night:false, s:6, k:2, art:null, ids:null, hover:-1 };
  // Islands: pushed apart until none touches another, pulled to the middle, wide on a wide page and tall on a phone. u runs to the right on the page, v down.
  I.layout=(wide,gap=1.5,given)=>{ if(given) for(const k of kinds){ const [X,Y]=given[k.t]; k.u=(X-Y)/Math.SQRT2; k.v=(X+Y)/Math.SQRT2; } else { const cx=kinds.reduce((s,k)=>s+k.x0*k.all.length,0)/list.length, cy=kinds.reduce((s,k)=>s+k.y0*k.all.length,0)/list.length;
    for(const k of kinds){ k.u=(k.x0-cx)/7*Math.sqrt(wide); k.v=(k.y0-cy)/7/Math.sqrt(wide); }
    for(let n=0;n<900;n++){ const pull=.02*(1-n/900)+.0015; for(const k of kinds){ k.u-=k.u*pull/wide; k.v-=k.v*pull*wide; } for(let m=0;m<3;m++) for(let i=0;i<kinds.length;i++) for(let j=i+1;j<kinds.length;j++){ const a=kinds[i], b=kinds[j], du=b.u-a.u||.01, dv=b.v-a.v||.01, d=Math.hypot(du,dv), want=a.r+b.r+gap; if(d<want){ const f=(want-d)/d/2, w=b.r/(a.r+b.r); a.u-=du*f*2*w; a.v-=dv*f*2*w; b.u+=du*f*2*(1-w); b.v+=dv*f*2*(1-w); } } }
    } I.land=new Map(); for(const k of kinds){ const X=Math.round((k.u+k.v)/Math.SQRT2), Y=Math.round((k.v-k.u)/Math.SQRT2), R=Math.ceil(k.r)+3, cells=[]; for(let x=-R;x<=R;x++) for(let y=-R;y<=R;y++) cells.push([x,y,Math.hypot(x,y)*(1+.1*Math.sin(Math.atan2(y,x)*3+k.t)+.05*Math.sin(Math.atan2(y,x)*5+k.t*2))+hash(x+k.t*9,y)*.35]); cells.sort((a,b)=>a[2]-b[2]); k.X=X; k.Y=Y;
      // The tall ones stand near the middle, not in a strict order.
      const order=[...k.all].sort((a,b)=>b.tall*(.75+.5*hash(b.i))-a.tall*(.75+.5*hash(a.i))||hash(a.i)-hash(b.i)); order.forEach((p,i)=>{ p.x=X+cells[i][0]; p.y=Y+cells[i][1]; I.land.set(p.x+','+p.y,p); }); k.top=k.all.reduce((a,b)=>b.tall>a.tall?b:a); }
    I.sea=new Map(); for(const p of list) for(let x=-3;x<=3;x++) for(let y=-3;y<=3;y++){ const key=(p.x+x)+','+(p.y+y), d=Math.hypot(x,y); if(d<=3.1&&!I.land.has(key)&&!(I.sea.get(key)<=d)) I.sea.set(key,d); }
    I.water=[...I.sea].map(([key,d])=>{ const [x,y]=key.split(',').map(Number); return {x,y,d}; }).filter(w=>w.d<=1.5||w.d<=2.3&&hash(w.x,w.y)<.72||hash(w.x,w.y)<.3).sort((a,b)=>a.x+a.y-b.x-b.y);
    for(const p of list){ p.sw=I.land.get(p.x+','+(p.y+1)); p.se=I.land.get((p.x+1)+','+p.y); p.tree=hash(p.i,21)<.17; }
    I.order=[...list].sort((a,b)=>a.x+a.y-b.x-b.y||a.x-b.x); const u=list.map(p=>p.x-p.y), v=list.map(p=>p.x+p.y); I.box=[Math.min(...u)-3,Math.min(...v)-2,Math.max(...u)+3,Math.max(...v)+5];
    // Boats on open water, never two near each other.
    I.boats=[]; for(const w of [...I.water].filter(w=>w.d>=1.9&&w.x+w.y>I.box[1]+8).sort((a,b)=>hash(a.x,a.y+2)-hash(b.x,b.y+2))) if(I.boats.length<7&&!I.boats.some(b=>Math.abs((b.x-b.y)-(w.x-w.y))+Math.abs((b.x+b.y)-(w.x+w.y))<26)&&![[0,1],[1,0],[1,1],[2,1],[1,2],[2,2]].some(([x,y])=>I.land.has((w.x+x)+','+(w.y+y)))) I.boats.push(w);
    I.size(); return I; };
  const high=I.high=p=>I.s*(.6+(p.tall>0?.4+Math.log2(1+p.tall)**1.18*1.12:hash(p.i)*.45));
  I.size=()=>{ const s=I.s, [a,b,c,d]=I.box; I.up=Math.ceil(Math.max(...list.map(p=>high(p)-((p.x+p.y)-b)*s/2)))+s+8; I.w=(c-a)*s; I.h=Math.ceil((d-b)*s/2)+I.up+s; I.ox=-a*s; I.oy=I.up-b*s/2; I.pix=new ImageData(I.w,I.h); I.buf=new Uint32Array(I.pix.data.buffer); I.ids=new Uint16Array(I.w*I.h); };
  I.at=p=>[I.ox+(p.x-p.y)*I.s,I.oy+(p.x+p.y)*I.s/2-p.now];           // the middle of a block's upper corner, in small pixels
  const rgb=h=>[1,3,5].map(i=>parseInt(h.slice(i,i+2),16)), pack=(c,a=255)=>((a<<24)|(Math.round(c[2])<<16)|(Math.round(c[1])<<8)|Math.round(c[0]))>>>0, mix=(a,b,u)=>a.map((v,i)=>v+(b[i]-v)*u), clamp=v=>Math.max(0,Math.min(255,v));
  I.tones=night=>{ I.night=night; I.seaBuf=null; for(const p of list) p.hue=null; const paper=night?[28,28,28]:[252,252,252]; I.paper=paper; for(const k of kinds){ const lean=[0,.13,-.08,.2,-.14][k.t%5]; for(const p of k.all){ const j=(I.plain?0:(hash(p.i,3)-.5)*.13)+lean*.7, base=rgb(colors[p.g]).map(v=>clamp(j>0?v+(255-v)*j:v*(1+j))); p.c=night?base.map(v=>v*.8):base; } }
    I.seas=night?[[42,68,80],[36,54,63],[32,42,48]]:[[190,222,230],[216,236,241],[234,245,247]]; };
  // show: which plugins stay (null: all). age: how far the islands have come up out of the sea, in milliseconds (Infinity: they stand).
  I.step=(show,age=Infinity,ease=.16)=>{ let busy=false; for(const p of list){ const on=!show||show.has(p), want=on?high(p)+(show?I.s*1.1:0)+(I.hover===p.i?I.s*.5:0):I.s*.4, born=age===Infinity?1:Math.max(0,Math.min(1,(age-p.wait)/520)), rise=1-(1-born)**3; const pale=on?0:1; if(age!==Infinity){ p.now=I.s*.4+(want-I.s*.4)*rise; p.pale=1-(1-pale)*rise; if(born<1) busy=true; continue; } p.now+=(want-p.now)*ease; p.pale+=(pale-p.pale)*ease; if(Math.abs(want-p.now)<.4&&Math.abs(pale-p.pale)<.02){ p.now=want; p.pale=pale; } else busy=true; } return busy; };
  // The colours of a block: worked out once while it stands or lies still.
  const paint=p=>{ const night=I.night, dim=p.pale*(night?.8:.82), T=mix(p.c,I.paper,dim), L=mix(T,[20,30,60],night?.34:.17), R=mix(T,[20,30,60],night?.5:.33); return { dim, T, top:pack(T), rim:pack(mix(T,[255,255,255],night?.16:.32)), left:pack(L), right:pack(R), foot:pack(mix(R,[20,30,60],.2)), litL:pack(night?[255,221,130]:mix(L,[255,255,255],.62)), off:pack(night?mix(L,[10,14,30],.35):mix(R,[255,255,255],.34)) }; };
  I.draw=()=>{ const {w,h,buf,ids,s,night}=I, half=s/2;
    // the sea never changes: drawn once for each size and theme
    if(I.seaOf!==w+'/'+h+'/'+night||!I.seaBuf){ buf.fill(0); const seas=I.seas.map(c=>pack(c)), glint=pack(night?[70,104,118]:[236,247,250]);
      for(const q of I.water){ const cx=I.ox+(q.x-q.y)*s, y0=I.oy+(q.x+q.y)*half, c=seas[q.d<=1.05?0:q.d<=1.5?1:2]; for(let r=0;r<s;r++){ const y=y0+r, n=r<half?2*(r+1):2*(s-r); if(y<0||y>=h) continue; buf.fill(c,y*w+cx-n,y*w+cx+n); } if(hash(q.x,q.y+5)<.1&&q.d<=1.5){ const y=y0+half; buf.fill(glint,y*w+cx-2,y*w+cx+2); } }
      I.seaBuf=buf.slice(); I.seaOf=w+'/'+h+'/'+night; for(const p of list) p.hue=null; } else buf.set(I.seaBuf);
    ids.fill(0); const HOT=pack(night?[255,255,255]:[28,28,28]);
    for(const p of I.order){ const H=Math.round(p.now); if(H<=0) continue; if(!p.hue||p.hueAt!==p.pale){ p.hue=paint(p); p.hueAt=p.pale; } const {T,top,rim,left,right,foot,litL,off}=p.hue, cx=I.ox+(p.x-p.y)*s, y0=I.oy+(p.x+p.y)*half-H, id=p.i+1, hot=I.hover===p.i;
      const glass=p.pale<.5&&H>s*2.2;
      // How much of a side can be seen: what stands right before it covers the rest.
      for(let dx=-s;dx<s;dx++){ const d=dx<0?-dx-1:dx, a=y0+s-1-(d>>1)+1, x=cx+dx; if(x<0||x>=w) continue; const before=dx<0?p.sw:p.se, end=before&&before.now>0?Math.min(H,H-Math.round(before.now)+s):H, side=dx<0?left:right, pane=glass&&d>0&&d<s-1&&d%3!==0; for(let j=0;j<end;j++){ const y=a+j; if(y<0||y>=h) continue; const at=y*w+x; let c=j===H-1?foot:side; if(pane&&j>1&&j<H-2&&j%4===2){ if(night) c=hash(p.i*3+(dx<0?0:1)+Math.floor(d/3)*7,(j>>2)+1)<.46?litL:off; else c=dx<0?litL:off; } buf[at]=c; ids[at]=id; } }
      const face=hot?HOT:top; for(let r=0;r<s;r++){ const y=y0+r, n=r<half?2*(r+1):2*(s-r); if(y<0||y>=h) continue; const b=y*w+cx; buf.fill(face,b-n,b+n); ids.fill(id,b-n,b+n); if(!hot&&r<half){ buf[b-n]=buf[b-n+1]=rim; buf[b+n-2]=buf[b+n-1]=rim; } }
      // trees where nothing tall stands
      if(!hot&&p.pale<.5&&!p.tall&&s>=6&&p.tree){ const leaf=pack(mix(T,[24,60,52],night?.5:.42)), sun=pack(mix(T,[24,60,52],night?.3:.2)), wood=pack(mix(T,[60,36,26],.65)), y=y0+half; for(const [i,j,c] of [[0,0,wood],[-1,-1,leaf],[0,-1,leaf],[1,-1,leaf],[-1,-2,sun],[0,-2,leaf],[1,-2,leaf],[0,-3,sun]]){ const Y=y+j; if(Y>=0) buf[Y*w+cx+i]=c; } } }
    for(const b of I.boats){ const x=I.ox+(b.x-b.y)*s, y=I.oy+(b.x+b.y)*half+half, dot=(dx,dy,c)=>{ const X=x+dx, Y=y+dy; if(X>=0&&X<w&&Y>=0&&Y<h&&!ids[Y*w+X]) buf[Y*w+X]=c; }, hull=pack(night?[120,72,58]:[122,74,58]), sail=pack(night?[214,220,226]:[255,255,255]), edge=pack(night?[150,160,170]:[150,176,188]), lamp=pack([255,214,110]); for(let i=-3;i<=3;i++) dot(i,1,hull); for(let i=-2;i<=2;i++) dot(i,2,hull); for(let j=0;j<6;j++){ dot(0,-j,edge); for(let i=1;i<=3-(j>>1);i++) dot(i,-j,sail); } for(let j=0;j<4;j++) for(let i=1;i<=2-(j>>1);i++) dot(-i,-j,edge); if(night) dot(-3,0,lamp); }
    // a flag on the tallest of each large island
    for(const p of [...kinds.filter(k=>k.all.length>45).map(k=>k.top).filter(p=>!p.picked),...list.filter(p=>p.picked)]){ if(p.pale>.5||p.now<s*.5) continue; const [x,y]=I.at(p), pole=pack(night?[230,230,230]:[60,60,60]), cloth=pack(p.picked?[240,180,40]:night?[255,255,255]:[28,28,28]), Y=Math.round(y+half); for(let j=1;j<=s+3;j++) if(Y-j>=0) buf[(Y-j)*w+x]=pole; for(let j=0;j<3;j++) for(let i=1;i<=4-(j===1?1:0);i++) if(Y-s-3+j>=0) buf[(Y-s-3+j)*w+x+i]=cloth; }
  };
  I.put=(ctx,x,y,k=I.k)=>{ I.small||=document.createElement('canvas'); if(I.small.width!==I.w||I.small.height!==I.h){ I.small.width=I.w; I.small.height=I.h; } I.small.getContext('2d').putImageData(I.pix,0,0); ctx.imageSmoothingEnabled=false; ctx.drawImage(I.small,x,y,I.w*k,I.h*k); };
  I.pick=(x,y)=>{ x|=0; y|=0; return x<0||y<0||x>=I.w||y>=I.h?-1:I.ids[y*I.w+x]-1; };
  // Up out of the sea: the islands in the middle first, on each the tall ones last.
  I.waits=()=>{ const far=Math.max(...kinds.map(k=>Math.hypot(k.u,k.v))); for(const k of kinds) for(const p of k.all) p.wait=Math.hypot(k.u,k.v)/far*700+Math.hypot(p.x-k.X,p.y-k.Y)*26+hash(p.i,9)*160; };
  for(const p of list){ p.now=0; p.pale=0; p.wait=0; }
  return I;
};
