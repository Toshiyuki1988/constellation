// ---- 鑑賞者: 1日1人、どこか1つのマップ部屋にいる。作品を見て回り、近づくと向き直ってひとこと言う。台詞は架空。
// make.py が各部屋へ読み込ませる。部屋の違いは下の「部屋の読み方」で吸収する。#viewer を付けて開くと、その部屋に必ず出る。
(function(){
const DATA=window.VIEWER_DATA; if(!DATA)return;
const today=new Date().toLocaleDateString('sv-SE'),id=decodeURIComponent(location.pathname).split('/').at(-2);
let seed=[...today].reduce((a,c)=>(a*31+c.charCodeAt(0))%2147483647,7)||1;
const rand=()=>(seed=(seed*48271)%2147483647)/2147483647,one=a=>a[rand()*a.length|0];
for(let i=0;i<5;i++)rand();
const ids=Object.keys(DATA.rooms);
if(one(ids)!==id&&!location.hash.includes('viewer'))return;
if(!DATA.rooms[id])return;

// ---- 姿(日ごとに変わる)
const age=one(['child','young','adult','adult','old','old']);
const who={age,skin:one(['#f6d3b3','#e5b48c','#c68a62','#96603f','#5e3b28']),top:one(['#3f6e9a','#a8483a','#4f7a52','#d0a03a','#6d5a8c','#e9e4da','#2f3540','#d77f9a','#58a0a0']),
  bottom:one(['#2e3440','#6b5844','#3e556e','#7a3f4a','#51603a','#b59a6a']),wear:one(['pants','pants','skirt','dress']),hair:one(['short','short','long','bun','tail','bob','scarf','turban','bald']),
  beard:age!=='child'&&rand()<.18,glasses:rand()<.3,hat:rand()<.05?'white':rand()<.14?'beret':null,wheels:rand()<.1,cane:age==='old'&&rand()<.6,bag:rand()<.35,wide:.86+rand()*.34};
const hairColor=who.age==='old'?one(['#d8d4ce','#a9a5a0']):one(['#1d1614','#3b2618','#6e4424','#a5702f']);
const TALL={child:.54,young:.74,adult:.8,old:.72}[age]*(.95+rand()*.1)*(who.wheels?.82:1);
function figure(back){
  const c=document.createElement('canvas');c.width=256;c.height=512;const g=c.getContext('2d');
  const fill=(col,f)=>{g.fillStyle=col;g.beginPath();f();g.fill();},oval=(x,y,rx,ry,col)=>fill(col,()=>g.ellipse(x,y,rx,ry,0,0,7)),rect=(x,y,w,h,col,r=14)=>fill(col,()=>g.roundRect(x,y,w,h,r));
  const line=(col,w,pts)=>{g.strokeStyle=col;g.lineWidth=w;g.lineCap='round';g.beginPath();pts.forEach(([x,y],i)=>g[i?'lineTo':'moveTo'](x,y));g.stroke();};
  const w=who.wide,kid=age==='child',stoop=age==='old'?14:0,head=kid?1.18:1;
  const sy=(who.wheels?172:132)+stoop;
  if(who.wheels){g.strokeStyle='#2b2b30';g.lineWidth=14;for(const x of[50,206]){g.beginPath();g.ellipse(x,420,26,82,0,0,7);g.stroke();}rect(62,300,132,130,'#41444c');rect(82,370,40,118,who.bottom);rect(134,370,40,118,who.bottom);}
  else{const leg=who.wear==='pants'?who.bottom:who.skin;rect(128-50*w,300,40*w,190,leg);rect(128+10*w,300,40*w,190,leg);}
  rect(128-58*w,482,54*w,28,'#26211f');rect(128+4*w,482,54*w,28,'#26211f');
  rect(128-64*w,sy,128*w,(who.wheels?378:332)-sy,who.top,34);rect(128-86*w,sy+12,30,148,who.top);rect(128+86*w-30,sy+12,30,148,who.top);oval(128-71*w,sy+166,13,15,who.skin);oval(128+71*w,sy+166,13,15,who.skin);
  if(!who.wheels&&who.wear!=='pants'){const col=who.wear==='dress'?who.top:who.bottom;fill(col,()=>{g.moveTo(128-58*w,296);g.lineTo(128+58*w,296);g.lineTo(128+84*w,410);g.lineTo(128-84*w,410);});}
  if(who.bag){line('#4a3524',9,[[128-52*w,sy+8],[128+66*w,sy+158]]);rect(128+52*w,sy+146,50,56,'#6e4f33',12);}
  if(who.cane){line('#5a3d28',11,[[128+74*w,sy+168],[128+100*w,500]]);line('#5a3d28',11,[[128+74*w,sy+168],[128+58*w,sy+162]]);}
  const hy=sy-48*head+(stoop?6:0),r=46*head;
  rect(112,hy+34,32,34,who.skin,6);
  const h=who.hair;
  if(back&&h==='long')rect(128-r,hy-10,r*2,128,hairColor,40);
  if(!back&&(h==='long'||h==='bob'))rect(128-r-6,hy-14,r*2+12,h==='long'?128:74,hairColor,30);
  oval(128,hy,r,r*1.12,who.skin);
  if(h==='scarf'){const col=one2;fill(col,()=>g.ellipse(128,hy-4,r+9,r*1.26,0,0,7));rect(128-r-7,hy,(r+7)*2,88,col,30);if(!back)oval(128,hy+6,r*.72,r*.84,who.skin);}
  else if(h==='turban'){if(back)oval(128,hy+10,r*.9,r*.76,hairColor);oval(128,hy-r*.52,r*1.18,r*.82,'#c9782f');line('#8f521c',5,[[128-r,hy-r*.45],[128-r*.1,hy-r*1.15],[128+r,hy-r*.55]]);}
  else if(back){if(h!=='bald')oval(128,hy-6,r+3,r*1.1,hairColor);if(h==='long'||h==='bob')rect(128-r-4,hy-8,r*2+8,h==='long'?118:56,hairColor,34);if(h==='bun')oval(128,hy-r*1.15,24,22,hairColor);if(h==='tail')oval(128,hy+r*.9,18,52,hairColor);}
  else if(h!=='bald'){fill(hairColor,()=>g.ellipse(128,hy-r*.3,r+4,r*.96,0,Math.PI,0));if(h==='bun')oval(128,hy-r*1.22,24,20,hairColor);if(h==='tail')oval(128+r,hy+22,14,46,hairColor);}
  else if(age==='old'){oval(128-r*.92,hy+4,9,20,hairColor);oval(128+r*.92,hy+4,9,20,hairColor);}
  if(!back){if(who.beard)fill(hairColor,()=>g.ellipse(128,hy+r*.6,r*.66,r*.55,0,0,Math.PI));
    oval(128-16*head,hy+2,4,5,'#2a1c16');oval(128+16*head,hy+2,4,5,'#2a1c16');line(who.beard?'#f0d8c4':'#2a1c1699',3,[[116,hy+25],[128,hy+29],[140,hy+25]]);
    if(who.glasses){g.strokeStyle='#33302c';g.lineWidth=4;for(const s of[-1,1]){g.beginPath();g.arc(128+s*17*head,hy+2,13,0,7);g.stroke();}line('#33302c',4,[[124,hy],[132,hy]]);}}
  if(who.hat==='white'){oval(128,hy-r*.66,r*1.7,17,'#f7f4ec');rect(128-r*.84,hy-r*1.55,r*1.68,r*.92,'#f7f4ec',22);}
  if(who.hat==='beret'){oval(128+10,hy-r*.92,r*1.06,r*.46,'#8a2f2a');oval(128+12,hy-r*1.32,6,9,'#8a2f2a');}
  c.style.cssText='position:absolute;left:0;top:0;width:100%;height:100%';return c;}
const one2=one(['#b5533f','#3f6e6a','#5a4a7a','#8a7a4a']);
const faces={back:figure(true),front:figure(false)};

// ---- 部屋の読み方。世界の座標は (x, 高さ, z)
function room(){
  if(window.VROOM_H){const R=window.VROOM_H,home=R.zone(),Z=R.ZONES[home],here=()=>R.zone()===home;   // 区画を移る部屋(八竹庵)。始めの区画にいる
    return{canvas:R.cv,vp:R.vp,here,pos:()=>({x:R.P.x,z:R.P.z}),busy:()=>R.lb.style.display==='flex'||R.lb.classList.contains('on'),
      block:(x,z)=>x<Z.x0+.1||x>Z.x1-.1||z<Z.z0+.1||z>Z.z1-.1||R.solids.some(q=>x>q[0]-.04&&x<q[1]+.04&&z>q[2]-.04&&z<q[3]+.04),
      works:R.targets.filter(t=>t.zone===home).map(t=>({name:t.title||'',x:t.x,z:t.z,tries:[[Math.sin(t.ry)*.8,Math.cos(t.ry)*.8],[Math.sin(t.ry)*.4,Math.cos(t.ry)*.4],[.6,0],[-.6,0],[0,.6],[0,-.6]]}))};}
  if(window.VROOM_B){const R=window.VROOM_B;   // 作品の一覧と当たり判定を持つ部屋(田中・福島・秋分・八竹庵)
    const block=(x,z)=>!R.open(x|0,z|0)||R.solids.some(q=>x>q[0]-.07&&x<q[1]+.07&&z>q[2]-.07&&z<q[3]+.07);
    return{canvas:R.cv,vp:R.vp,here:R.here,home:R.home,pos:()=>({x:R.P.x,z:R.P.z}),block,busy:()=>R.lb.classList.contains('on'),
      works:R.things.map(t=>({name:t.title||'',x:t.x,z:t.z,tries:t.all?[[.8,0],[-.8,0],[0,.8],[0,-.8]]:[[Math.sin(t.ry)*.8,Math.cos(t.ry)*.8],[Math.sin(t.ry)*.45,Math.cos(t.ry)*.45]]}))};}
  if(window.MAZE){const M=window.MAZE;          // 迷路の部屋(リンダー・レボハン・浅野・笹本・川内)
    return{canvas:M.canvas,vp:()=>M.vp(),pos:()=>{const p=M.pos();return{x:p.x,z:p.y};},block:(x,z)=>!!M.wallAt(Math.floor(x),Math.floor(z)),busy:()=>M.busy(),
      works:M.items.map(t=>({name:String(t.img).split('/').pop(),x:t.x,z:t.y,tries:[[t.nx*.8,t.ny*.8],[t.nx*.45,t.ny*.45]]}))};}
  if(window.VROOM_T&&window.VROOM_VP!==undefined){const R=window.VROOM_T;   // タンディウェの部屋。作品の一覧が無いので、空いた所を見て回る
    return{canvas:R.canvas,vp:()=>window.VROOM_VP,pos:R.pos,block:(x,z)=>!!R.wallAt(Math.floor(x),Math.floor(z)),busy:()=>false,works:null};}
  return null;}

function start(){
  const R=room(); if(!R||!R.vp())return false;
  const lines=DATA.rooms[id];
  // ---- 道順: 0.25 マスの格子で、立てる所を幅優先で探す
  const S=.25,clear=(x,z)=>[[0,0],[.09,0],[-.09,0],[0,.09],[0,-.09]].every(([a,b])=>!R.block(x+a,z+b));
  const key=(i,j)=>i+','+j,cell=(x,z)=>[Math.round(x/S),Math.round(z/S)];
  const near=(x,z)=>{const[a,b]=cell(x,z);for(let r=0;r<12;r++)for(let i=-r;i<=r;i++)for(let j=-r;j<=r;j++){if(Math.max(Math.abs(i),Math.abs(j))!==r)continue;if(clear((a+i)*S,(b+j)*S))return[a+i,b+j];}return null;};
  const h0=R.home||R.pos(),home=near(h0.x,h0.z); if(!home)return true;
  const seen=new Map([[key(...home),null]]),queue=[home];
  for(let n=0;n<queue.length&&queue.length<20000;n++){const[i,j]=queue[n];for(const[a,b]of[[1,0],[-1,0],[0,1],[0,-1]]){const k=key(i+a,j+b);if(!seen.has(k)&&clear((i+a)*S,(j+b)*S)){seen.set(k,[i,j]);queue.push([i+a,j+b]);}}}
  const path=(from,to)=>{  // to から来た道をたどって、from へ戻る道を作る
    const prev=new Map([[key(...to),null]]),q=[to];
    for(let n=0;n<q.length;n++){const[i,j]=q[n];if(i===from[0]&&j===from[1])break;for(const[a,b]of[[1,0],[-1,0],[0,1],[0,-1]]){const k=key(i+a,j+b);if(!prev.has(k)&&seen.has(k)){prev.set(k,[i,j]);q.push([i+a,j+b]);}}}
    const out=[];for(let c=prev.get(key(...from));c;c=prev.get(key(...c)))out.push([c[0]*S,c[1]*S]);return out;};
  let spots=[];
  if(R.works)for(const w of R.works)for(const[dx,dz]of w.tries){const c=cell(w.x+dx,w.z+dz);if(seen.has(key(...c))){spots.push({c,see:[w.x,w.z],name:w.name});break;}}
  else for(let n=30;n<queue.length;n+=97){const c=queue[n];spots.push({c,see:[c[0]*S+1,c[1]*S],name:''});}
  // 近い順につなぎ、離れた所を選ぶ
  const tour=[];let cur=home;
  while(spots.length&&tour.length<14){spots.sort((a,b)=>Math.hypot(a.c[0]-cur[0],a.c[1]-cur[1])-Math.hypot(b.c[0]-cur[0],b.c[1]-cur[1]));const s=spots.shift();if(tour.every(t=>Math.hypot(t.c[0]-s.c[0],t.c[1]-s.c[1])*S>1)){tour.push(s);cur=s.c;}}
  if(!tour.length)tour.push({c:home,see:[home[0]*S,home[1]*S-1],name:''});

  const box=document.createElement('div');box.style.cssText='position:fixed;pointer-events:none;display:none';box.append(faces.back,faces.front);
  R.canvas.after(box);
  const el=document.createElement('div');el.id='vsay';
  el.style.cssText='position:fixed;transform:translate(-50%,-100%);max-width:270px;background:#fffdf6f5;color:#2b2119;font:14px/1.6 "Yu Mincho",serif;padding:9px 14px;border-radius:12px;box-shadow:0 3px 14px #0006;pointer-events:none;display:none;z-index:6';
  document.body.append(el);
  let i=0,step=1,x=tour[0].c[0]*S,z=tour[0].c[1]*S,walk=[],wait=9,said=false,talk=0,spoken=0,look=tour[0].see,last=performance.now();
  const sight=(p)=>{for(let k=1;k<24;k++)if(R.block(p.x+(x-p.x)*k/24,p.z+(z-p.z)*k/24))return false;return true;};
  const line=()=>{const t=tour[i].name,hit=(lines.works||{})[t];if(hit)return hit;const o=lines.other;return o[(spoken++)%o.length];};
  function project(px_,y,pz,m,r){const w=m[3]*px_+m[7]*y+m[11]*pz+m[15];if(w<.05)return null;
    return[r.left+((m[0]*px_+m[4]*y+m[8]*pz+m[12])/w+1)/2*r.width,r.top+(1-(m[1]*px_+m[5]*y+m[9]*pz+m[13])/w)/2*r.height];}
  function frame(now){requestAnimationFrame(frame);const dt=Math.min(.05,(now-last)/1000);last=now;
    const p=R.pos(),busy=R.busy(),d=Math.hypot(p.x-x,p.z-z),here=!R.here||R.here(),sees=here&&!busy&&d<1.35&&sight(p);
    if(sees&&!said){said=true;talk=8;el.textContent=line();const note=document.createElement('small');note.textContent=' — 鑑賞者(架空)';note.style.opacity=.6;el.append(note);}
    if(d>2.2)said=false;
    talk-=dt;const toPlayer=sees&&talk>0;
    if(!toPlayer&&!busy){
      if(walk.length){const[tx,tz]=walk[0],l=Math.hypot(tx-x,tz-z),m=.45*dt*(age==='old'?.7:age==='child'?1.25:1);look=[tx,tz];
        if(l<=m){x=tx;z=tz;walk.shift();if(!walk.length){wait=7+Math.random()*9;look=tour[i].see;}}else{x+=(tx-x)/l*m;z+=(tz-z)/l*m;}}
      else if((wait-=dt)<=0&&tour.length>1){if(i+step<0||i+step>=tour.length)step=-step;i+=step;walk=path(cell(x,z),tour[i].c);if(!walk.length){x=tour[i].c[0]*S;z=tour[i].c[1]*S;wait=5;}}}
    const to=toPlayer?[p.x,p.z]:look,front=(to[0]-x)*(p.x-x)+(to[1]-z)*(p.z-z)>0;
    faces.front.style.display=front?'':'none';faces.back.style.display=front?'none':'';
    const bob=walk.length&&!toPlayer&&!who.wheels?Math.abs(Math.sin(now/170))*.018:0,m=R.vp(),r=R.canvas.getBoundingClientRect();
    const foot=here&&!busy&&d>.3&&sight(p)&&project(x,bob,z,m,r),top=foot&&project(x,TALL+bob,z,m,r);
    if(!top){box.style.display=el.style.display='none';return;}
    const h=foot[1]-top[1],wd=h/2;box.style.cssText='position:fixed;pointer-events:none;left:'+((foot[0]+top[0])/2-wd/2)+'px;top:'+top[1]+'px;width:'+wd+'px;height:'+h+'px';
    if(toPlayer){el.style.display='block';el.style.left=Math.max(140,Math.min(innerWidth-140,top[0]))+'px';el.style.top=Math.max(110,top[1]-6)+'px';}else el.style.display='none';}
  requestAnimationFrame(frame);
  window.VIEWER={who,block:R.block,put:(a,b)=>{x=a;z=b;walk=[];wait=30;},stops:tour.length,walkable:seen.size,where:()=>({x,z,i}),go:(k)=>{i=k;x=tour[k].c[0]*S;z=tour[k].c[1]*S;walk=[];wait=30;look=tour[k].see;},tour:tour.map(t=>[t.c[0]*S,t.c[1]*S,t.name])};
  return true;}
let tries=0;const t=setInterval(()=>{if(start()||++tries>40)clearInterval(t);},250);
})();
