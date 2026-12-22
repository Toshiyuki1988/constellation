/* ================= 庭(創作)の床・空・水 ================= */
// 範囲 x15-30,z11-26 を 1枚の絵にする(約102px/マス)。水は床シェーダーが空を映す。
const GX0=15,GY0=11,GSZ=1536,GPX=GSZ/15;
const GX=x=>(x-GX0)*GPX,GY=y=>(y-GY0)*GPX;
const gpt=it=>({x:28-(it.px-80)/1050*11,y:21-(it.py-127)/248*7.4});   // 図録の図(図を描いた側から見た向き)→ 畑
let _gt=null;
function buildGT(){
 const c=mkC(GSZ,GSZ),x=c.getContext('2d'),r=rng(7700);
 x.fillStyle='#78623f';x.fillRect(0,0,GSZ,GSZ);
 for(let i=0;i<5200;i++){x.fillStyle=r()<.5?'#6b5636':'#876e48';x.beginPath();x.ellipse(r()*GSZ,r()*GSZ,3+r()*14,2+r()*7,r()*3,0,6.283);x.fill();}
 const rect=(a,b,c2,d,col)=>{x.fillStyle=col;x.fillRect(GX(a),GY(b),GX(c2)-GX(a),GY(d)-GY(b));};
 // 畑(草の緑のまだら)
 rect(16.7,13.15,28.2,21.45,'#6d8a46');
 for(let i=0;i<9000;i++){const px=16.7+r()*11.5,py=13.15+r()*8.3;x.fillStyle=r()<.5?'#5a7a3a':(r()<.5?'#82a054':'#9a9a58');x.beginPath();x.ellipse(GX(px),GY(py),2+r()*8,1.5+r()*4,r()*3,0,6.283);x.fill();}
 // 生垣の下・土手の下の濃い帯
 rect(16,23.8,29,25,'#2f4a2a');rect(16,12,16.35,24,'#4b3a26');rect(28.6,12,29,24,'#5b4630');
 // 水(下絵。色はシェーダーが空で上書き)
 const water=(a,b,c2,d)=>{x.fillStyle='#3a4a5a';x.fillRect(GX(a),GY(b),GX(c2)-GX(a),GY(d)-GY(b));};
 water(17.9,17.1,19.2,19.3);water(24.2,15.6,27.0,16.8);water(16.2,22.6,28.8,24.95);
 x.fillStyle='#3a4a5a';x.beginPath();x.arc(GX(22.92),GY(15.18),.4*GPX,0,6.283);x.fill();
 // 田んぼの刈り株の列
 x.strokeStyle='#6a7a5a';x.lineWidth=1.5;
 for(let yy=17.2;yy<19.25;yy+=.17)for(let xx=17.95;xx<19.15;xx+=.1){x.beginPath();x.moveTo(GX(xx),GY(yy));x.lineTo(GX(xx)+r()*2-1,GY(yy)-5);x.stroke();}
 for(let yy=15.65;yy<16.75;yy+=.17)for(let xx=24.25;xx<26.95;xx+=.1){x.beginPath();x.moveTo(GX(xx),GY(yy));x.lineTo(GX(xx)+r()*2-1,GY(yy)-5);x.stroke();}
 // 池のハスの葉
 for(let i=0;i<7;i++){const a=r()*6.283,d=r()*.28;x.fillStyle='#4f7a3c';x.beginPath();x.arc(GX(22.92+Math.cos(a)*d),GY(15.18+Math.sin(a)*d),.07*GPX,0,6.283);x.fill();}
 // 畦道(台の上面と同じ白)
 const path=(a,b,c2,d)=>{rect(a,b,c2,d,'#f3eedb');};
 path(16.2,12.55,28.8,13.15);path(16.15,12.55,16.7,22.05);path(28.2,12.55,28.8,22.05);path(16.15,21.45,28.8,22.05);
 for(let i=0;i<2600;i++){const t=r();let px,py;if(t<.25){px=16.2+r()*12.6;py=12.55+r()*.6;}else if(t<.5){px=16.2+r()*12.6;py=21.45+r()*.6;}else if(t<.75){px=16.15+r()*.55;py=12.55+r()*9.5;}else{px=28.2+r()*.6;py=12.55+r()*9.5;}
  x.fillStyle=r()<.5?'#d8d2bb':'#ffffff';x.fillRect(GX(px),GY(py),1+r()*2,1+r()*2);}
 // 畦道の縁を土へぼかす
 x.strokeStyle='#78623f55';x.lineWidth=7;x.strokeRect(GX(16.15),GY(12.55),GX(28.8)-GX(16.15),GY(22.05)-GY(12.55));
 // 図の54点
 const SOIL=new Set(['a-4','a-10','a-22']),ROUND=new Set(['a-5','a-11']);
 const F='"Yu Gothic","Hiragino Sans",sans-serif';x.textBaseline='middle';x.textAlign='center';
 for(const it of ZK.items){const p=gpt(it),cx=GX(p.x),cy=GY(p.y),s=.3*GPX;
  if(SOIL.has(it.k)){x.fillStyle='#4a3a28';x.beginPath();x.ellipse(cx,cy,s*.6,s*.5,0,0,6.283);x.fill();}
  else if(ROUND.has(it.k)){x.fillStyle='#f3eedb';x.beginPath();x.arc(cx,cy,s*.5,0,6.283);x.fill();}
  else{x.fillStyle='#f3eedb';x.fillRect(cx-s/2,cy-s/2,s,s);}
  if(it.k==='a-21'){x.fillStyle='#fff';for(let i=0;i<24;i++)x.fillRect(cx-s+r()*s*2,cy+s*.6+r()*8,3,2);}
  if(/^(5|30|31|a-7|a-8|a-9|a-14)$/.test(it.k)){x.fillStyle='#2e2a22';for(let i=0;i<12;i++){x.beginPath();x.arc(cx+(r()-.5)*s*2.2,cy+(r()-.5)*s*2.2,1.6,0,6.283);x.fill();}}
  x.fillStyle='#8c8a82';x.font='bold 11px '+F;x.fillText(it.k.replace('a-','a'),cx,cy);}
 return c;}
function GT_TEX(){return _gt||(_gt=mkTex(buildGT()));}

/* ---------- 時刻の空(端末の時刻だけを見る。記録しない) ---------- */
const GTAB=[ // h, 天頂, 地平, 色味, 星, 木漏れ日
 [0,[22,28,52],[58,62,92],[.55,.58,.72],1,0],[5,[40,52,92],[120,110,130],[.70,.70,.80],.6,0],
 [6.5,[140,170,210],[240,215,190],[.95,.90,.85],0,.6],[12,[110,165,225],[220,232,240],[1,1,1],0,1],
 [16.5,[120,150,200],[240,220,190],[1,.95,.88],0,.8],[18,[80,90,150],[245,180,140],[.85,.75,.70],0,.4],
 [19.5,[34,40,78],[90,80,110],[.60,.60,.75],.8,0],[24,[22,28,52],[58,62,92],[.55,.58,.72],1,0]];
function gardenTime(){
 const q=/[?&]h=([\d.]+)/.exec(location.search),dt=new Date(),h=q?+q[1]:dt.getHours()+dt.getMinutes()/60;
 let i=0;while(i<GTAB.length-2&&h>=GTAB[i+1][0])i++;const a=GTAB[i],b=GTAB[i+1],t=Math.max(0,Math.min(1,(h-a[0])/(b[0]-a[0])));
 const L=(u,v)=>u.map((e,k)=>e+(v[k]-e)*t);
 gS.st=L(a[1],b[1]);gS.sh=L(a[2],b[2]);gS.dim=L(a[3],b[3]).map(v=>Math.max(.55,v));gS.star=a[4]+(b[4]-a[4])*t;gS.dap=a[5]+(b[5]-a[5])*t;
 for(let k=0;k<3;k++)FOGC[15+k]=gS.sh[k]*.95/255;}
gardenTime();setInterval(gardenTime,60000);
function gardenUniforms(p){gl.uniform3fv(p.u('uST'),gS.st);gl.uniform3fv(p.u('uSH'),gS.sh);}
