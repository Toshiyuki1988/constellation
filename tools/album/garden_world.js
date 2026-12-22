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

/* ================= 庭(創作)の植物の板・当たり判定・読む・動き ================= */
const P_GBILL=prog(H3+`in vec3 aPos;in vec2 aUv;uniform mat4 uVP;out vec2 vUv;out vec3 vW;void main(){vUv=aUv;vW=aPos;gl_Position=uVP*vec4(aPos,1.);}`,
H3+`in vec2 vUv;in vec3 vW;uniform sampler2D uTex;uniform vec3 uGD;`+FOGU+`out vec4 o;void main(){vec4 c=texture(uTex,vUv);if(c.a<.35)discard;float d=distance(uEye,vW);o=vec4(mix(c.rgb*uGD,uFogC[5],min(.9,d/uFogD[5])),1.);}`);
let GSPR=null,GINST=null,GFLUFF=null;
const GGRP={cosmos:['1','8','21','26','27','29','a-7'],gold:['3','14','24'],susuki:['10','a-3','24'],grass:['25','5','a-19'],gama:['15','a-9'],tulip:['6'],satsuki:['30','a-1'],fluff:['4','20','22','a-14','a-8','a-13']};
function gMk(w,h,fn,seed){const c=mkC(w,h),x=c.getContext('2d');x.clearRect(0,0,w,h);fn(x,rng(seed),w,h);return{t:mkTex(c),ar:h/w};}
function gBlade(x,r,x0,y0,len,lean,col,wd){x.strokeStyle=col;x.lineWidth=wd;x.lineCap='round';x.beginPath();x.moveTo(x0,y0);x.quadraticCurveTo(x0+lean*.3,y0-len*.6,x0+lean,y0-len);x.stroke();}
function gBuildSprites(){const S={};
 S.cosmos=gMk(128,160,(x,r,w,h)=>{for(const[fx,fy]of[[40,60],[84,40],[64,100]]){gBlade(x,r,64,h,h-fy,fx-64,'#4f7a3a',2);for(let i=0;i<8;i++){x.save();x.translate(fx,fy);x.rotate(i*.785);x.fillStyle=i%2?'#f2c230':'#f7d54a';x.beginPath();x.ellipse(0,-12,5,12,0,0,6.283);x.fill();x.restore();}x.fillStyle='#b5651d';x.beginPath();x.arc(fx,fy,5,0,6.283);x.fill();}},11);
 S.gold=gMk(96,200,(x,r,w,h)=>{gBlade(x,r,48,h,150,0,'#5c7a3a',3);for(let i=0;i<340;i++){const t=r(),py=20+t*120,sp=6+t*22,px=48+(r()-.5)*sp*2;x.fillStyle=r()<.5?'#e2b82a':'#f0cc44';x.beginPath();x.arc(px,py,2+r()*2,0,6.283);x.fill();}},12);
 S.susuki=gMk(128,200,(x,r,w,h)=>{for(let i=0;i<9;i++){gBlade(x,r,40+r()*48,h,90+r()*70,(r()-.5)*70,r()<.5?'#a8a060':'#7a8a4a',2.5);}for(let i=0;i<5;i++){const bx=50+r()*30,tp=40+r()*40;gBlade(x,r,bx,h-60,h-60-tp,(r()-.5)*40,'#8a8450',2);for(let j=0;j<26;j++){x.strokeStyle='#e0d6b4';x.lineWidth=1.2;x.beginPath();const px=bx+(r()-.5)*30,py=tp+r()*40;x.moveTo(px,py);x.lineTo(px+(r()-.5)*14,py-10-r()*10);x.stroke();}}},13);
 S.grass=gMk(96,110,(x,r,w,h)=>{for(let i=0;i<22;i++)gBlade(x,r,10+r()*76,h,40+r()*60,(r()-.5)*36,r()<.5?'#7a9a4a':'#98a85a',1.8);},14);
 S.gama=gMk(96,240,(x,r,w,h)=>{for(let i=0;i<4;i++)gBlade(x,r,30+r()*36,h,150+r()*60,(r()-.5)*60,'#6a8a44',4);gBlade(x,r,48,h,170,0,'#5a7a3a',3);x.fillStyle='#6a4428';x.beginPath();x.roundRect?x.roundRect(43,60,10,56,5):x.rect(43,60,10,56);x.fill();x.strokeStyle='#8a7a50';x.lineWidth=2;x.beginPath();x.moveTo(48,60);x.lineTo(48,36);x.stroke();},15);
 S.tulip=gMk(64,100,(x,r,w,h)=>{gBlade(x,r,32,h,70,0,'#5c8a3a',3);x.fillStyle='#f2e8a0';x.beginPath();x.moveTo(32,16);x.lineTo(20,32);x.lineTo(44,32);x.closePath();x.fill();x.fillStyle='#e8c860';x.beginPath();x.arc(32,32,10,0,3.1416);x.fill();},16);
 S.satsuki=gMk(128,112,(x,r,w,h)=>{for(let i=0;i<14;i++){x.fillStyle=r()<.5?'#2f5a2c':'#3a6a34';x.beginPath();x.arc(14+r()*100,55+r()*40,18+r()*12,0,6.283);x.fill();}for(let i=0;i<7;i++){x.fillStyle='#f6f2e4';x.beginPath();x.arc(14+r()*100,40+r()*50,3.5,0,6.283);x.fill();}x.strokeStyle='#ffffffa0';x.lineWidth=.8;for(let i=0;i<12;i++){x.beginPath();x.moveTo(110,24);x.lineTo(110-i*8,24+i*5);x.stroke();}x.beginPath();x.arc(100,34,18,2.1,4.8);x.stroke();},17);
 S.fluff=gMk(64,64,(x,r)=>{for(let i=0;i<90;i++){const a=r()*6.283;x.strokeStyle=r()<.5?'#f4f2ea':'#d8d4c4';x.lineWidth=1.1;x.beginPath();x.moveTo(32,32);x.lineTo(32+Math.cos(a)*(18+r()*12),32+Math.sin(a)*(18+r()*12));x.stroke();}x.fillStyle='#fff';x.beginPath();x.arc(32,32,4,0,6.283);x.fill();},18);
 S.tree=gMk(256,384,(x,r,w,h)=>{x.fillStyle='#5a4430';x.fillRect(120,200,16,184);x.fillRect(100,300,56,12);for(let i=0;i<46;i++){x.fillStyle=r()<.5?'#3f6a38':'#4f7e44';x.beginPath();x.ellipse(40+r()*176,50+r()*190,26+r()*20,18+r()*14,0,0,6.283);x.fill();}for(let i=0;i<9;i++){const bx=50+r()*156,by=60+r()*170;x.fillStyle='#fbf8ec';x.beginPath();x.ellipse(bx,by,15,10,r()*3,0,6.283);x.fill();x.fillStyle='#e8dca8';x.beginPath();x.arc(bx,by,3,0,6.283);x.fill();}},19);
 S.log=gMk(160,48,(x,r)=>{x.fillStyle='#6a5236';x.beginPath();x.roundRect?x.roundRect(4,8,152,34,16):x.rect(4,8,152,34);x.fill();x.fillStyle='#00000022';x.fillRect(4,30,152,12);x.strokeStyle='#4a3826';x.lineWidth=1;for(let i=0;i<14;i++){x.beginPath();x.moveTo(10+r()*140,12+r()*26);x.lineTo(20+r()*140,12+r()*26);x.stroke();}x.fillStyle='#8a6a48';x.beginPath();x.ellipse(150,25,7,16,0,0,6.283);x.fill();x.strokeStyle='#4a3826';x.beginPath();x.ellipse(150,25,3.5,8,0,0,6.283);x.stroke();for(let i=0;i<5;i++){x.fillStyle='#8a8a60';x.beginPath();x.arc(20+r()*100,9,3+r()*3,0,6.283);x.fill();}},20);
 S.lotus=gMk(48,64,(x,r,w,h)=>{gBlade(x,r,24,h,44,0,'#5a7a3a',2);for(let i=0;i<7;i++){x.save();x.translate(24,20);x.rotate(-1.2+i*.4);x.fillStyle='#fbf8ec';x.beginPath();x.ellipse(0,-9,5,10,0,0,6.283);x.fill();x.restore();}x.fillStyle='#e8c860';x.beginPath();x.arc(24,20,3,0,6.283);x.fill();},21);
 return S;}
function gInit(){if(GINST)return;GSPR=gBuildSprites();GINST=[];const byK={};for(const it of ZK.items)byK[it.k]=it;
 const add=(t,x,y,w,h,r,k)=>GINST.push({t,x,y,w,h,r:r||0,k});
 const SZ={cosmos:[.45,.56],gold:[.4,.85],susuki:[.5,.85],grass:[.34,.4],gama:[.26,.95],tulip:[.2,.33],satsuki:[.42,.37],fluff:[.2,.2]};
 for(const t in GGRP)for(const k of GGRP[t]){const it=byK[k];if(!it)continue;const p=gpt(it),s=SZ[t];
  if(t==='cosmos'){add(t,p.x-.28,p.y-.18,s[0],s[1],0,k);add(t,p.x+.3,p.y+.12,s[0]*.9,s[1]*.95,0,k);}
  else if(t==='fluff'){add(t,p.x,p.y,s[0],s[1],0,k);}
  else add(t,p.x+(t==='susuki'&&k==='24'?.3:0),p.y-.22,s[0],s[1],(t==='gold'||t==='susuki'||t==='gama')?.1:(t==='satsuki'?.18:0),k);}
 add('tree',17.86,15.75,1.9,2.85,.15,'17');
 for(const k of['9','18']){const p=gpt(byK[k]);add('log',p.x,p.y-.2,.8,.24,.2,k);GINST[GINST.length-1].ax=.2;}
 for(let i=0;i<6;i++)add('gama',17.2+i*2.1,22.35,.26,.95,.1,null);
 for(const yy of[14,16.6,19.2,21.6])add('susuki',16.4,yy,.5,.85,.1,null);
 add('lotus',22.92,15.18,.16,.24,0,'a-18');
 for(const k of['2','7','19','32','16','23']){const rc=ZKC[k];if(!rc)continue;const w=(k==='16'||k==='23')?.22:.16,p=gpt(byK[k]),im=new Image();
  im.onload=()=>{GSPR['i'+k]={t:mkTex(im),ar:im.height/im.width};add('i'+k,p.x,p.y,w,w*im.height/im.width,0,k);};im.src='台/'+rc.png+'.png';}
 const FP=['4','20','22'].map(k=>gpt(byK[k]));GFLUFF=[];for(let i=0;i<8;i++){const b=FP[i%3];GFLUFF.push({bx:b.x,by:b.y,i});}}
const GWATER=[[17.9,17.1,19.2,19.3],[24.2,15.6,27.0,16.8],[16.2,22.6,28.8,24.95]],GPOND=[22.92,15.18,.4];
function gInWater(x,y){for(const[a,b,c,d]of GWATER)if(x>a&&x<c&&y>b&&y<d)return true;return Math.hypot(x-GPOND[0],y-GPOND[1])<GPOND[2];}
function gardenPush(){if(!(px>15&&py>12))return;gInit();
 for(const o of GINST)if(o.r){const dx=px-o.x,dy=py-o.y,d=Math.hypot(dx,dy),m=o.r+.2;if(d<m&&d>1e-6){px=o.x+dx/d*m;py=o.y+dy/d*m;}}
 for(const[a,b,c,d]of GWATER){const e=.18;if(px>a-e&&px<c+e&&py>b-e&&py<d+e){const l=px-(a-e),r=(c+e)-px,t=py-(b-e),bo=(d+e)-py,m=Math.min(l,r,t,bo);if(m===l)px=a-e;else if(m===r)px=c+e;else if(m===t)py=b-e;else py=d+e;}}
 {const dx=px-GPOND[0],dy=py-GPOND[1],d=Math.hypot(dx,dy),m=GPOND[2]+.18;if(d<m&&d>1e-6){px=GPOND[0]+dx/d*m;py=GPOND[1]+dy/d*m;}}}
function gardenFree(x,y){if(!(x>15&&y>12))return true;gInit();if(gInWater(x,y))return false;for(const o of GINST)if(o.r&&Math.hypot(x-o.x,y-o.y)<o.r+.2)return false;return true;}
function slide(){for(let k=0;k<2;k++){slide0();gardenPush();}slide0();}
function drawGarden(now,vp,eye){if(!(py>12||px>24.4))return;gInit();
 gl.enable(gl.DEPTH_TEST);useP(P_GBILL);gl.bindBuffer(gl.ARRAY_BUFFER,QVBO);attr(P_GBILL,'aPos',3,5,0);attr(P_GBILL,'aUv',2,5,3);
 gl.uniformMatrix4fv(P_GBILL.u('uVP'),false,vp);fogU(P_GBILL,now,0,eye);gl.uniform3fv(P_GBILL.u('uGD'),gS.dim);gl.activeTexture(gl.TEXTURE0);gl.uniform1i(P_GBILL.u('uTex'),0);
 const by={};for(const o of GINST)(by[o.t]||(by[o.t]=[])).push(o);
 const quad=(o,cx,cz,y0)=>{const vx=px-cx,vz=py-cz,d=Math.hypot(vx,vz)||.01,ux=vx/d,uz=vz/d,Rx=uz,Rz=-ux,W=o.w/2,H=o.h;
  const Q=(w,y,u,v)=>[cx+Rx*w+ux*.01,y0+y,cz+Rz*w+uz*.01,u,v];return[...Q(-W,H,0,0),...Q(W,H,1,0),...Q(W,0,1,1),...Q(-W,H,0,0),...Q(W,0,1,1),...Q(-W,0,0,1)];};
 for(const t in by){const v=[];for(const o of by[t])v.push(...quad(o,o.x,o.y,0));gl.bindTexture(gl.TEXTURE_2D,GSPR[t].t);gl.bufferData(gl.ARRAY_BUFFER,new Float32Array(v),gl.DYNAMIC_DRAW);gl.drawArrays(gl.TRIANGLES,0,v.length/5);}
 {const v=[];for(const f of GFLUFF){const a=now*.00008*(1+.1*f.i)+f.i*1.7,o={w:.2,h:.2};v.push(...quad(o,f.bx+Math.cos(a)*.6,f.by+Math.sin(a*.8)*.6,.15+.12*(1+Math.sin(now*.0007+f.i))));}
  gl.bindTexture(gl.TEXTURE_2D,GSPR.fluff.t);gl.bufferData(gl.ARRAY_BUFFER,new Float32Array(v),gl.DYNAMIC_DRAW);gl.drawArrays(gl.TRIANGLES,0,v.length/5);}}
/* ---------- 音: 庭にいる間は環境音を少し上げる。足音は床の材質で変える ---------- */
function gardenTick(dt){const tg=(px>15&&py>12)?.8:.6;if(Math.abs(amb.volume-tg)>.002)amb.volume=Math.max(0,Math.min(1,amb.volume+(tg-amb.volume)*Math.min(1,dt/2)));}
function gardenStep(){const onPath=(py>12.55&&py<13.15&&px>16.2&&px<28.8)||(py>21.45&&py<22.05&&px>16.15&&px<28.8)||(px>16.15&&px<16.7&&py>12.55&&py<22.05)||(px>28.2&&px<28.8&&py>12.55&&py<22.05);
 const inField=px>16.7&&px<28.2&&py>13.15&&py<21.45;
 if(onPath)burst('bandpass',900,1.2,.1,.05);else if(inField)burst('highpass',2400,.7,.07,.03);else burst('bandpass',420,1.2,.1,.05);tone(78,52,.1,.03);}
/* ---------- 読む ---------- */
const GTX={
 cosmos:'黄色い花が、白い四角のまわりに群れて咲いている。図録のこの位置にあった作品の題に、花の名がある。畑のほうへ、その姿を引き出した。',
 gold:'背の高い草が、黄色い穂を立てている。台の上では見えなかった草の高さが、畑では腰のあたりまである。',
 susuki:'ススキの穂が揺れずに立っている。土地に生えるものと、人が置いたものとの境目は、ここではあいまいなまま残してある。',
 grass:'細い草が、四角のそばに群れている。踏まれても起き上がる、背の低い草。',
 gama:'ガマの穂が、水の近くで立っている。水のあるところに、作品の素材が来た土地の湿りを置いた。',
 tulip:'チューリップのめしべだけが、土から立っている。花びらは、もうない。',
 satsuki:'サツキの低い茂みに、蜘蛛の糸が張られている。人が刈り込んだ形と、そこに住みついたものが、一つの茂みにある。',
 fluff:'綿毛が、四角のまわりをゆっくり漂っている。台の上の綿の玉のように、軽く、掴みどころがない。',
 tree:'タイサンボクの木。白い大きな花が、高い枝で咲いている。畑の木陰には、動く光の斑が落ちる。',
 log:'朽ちた木が、畑に横たわっている。苔が少し付いている。',
 lotus:'小さな池に、ハスの花が一輪。葉が水面をおおっている。'};
const GSOIL=new Set(['a-4','a-10','a-22']),GRICE=new Set(['a-21','a-5','a-11']);
const GFOOT='\n\n(この庭は会場にない創作。題は図録より)';
function gardenShow(o){const lb=el('lb'),it=o.k&&ZK.items.find(i=>i.k===o.k),rc=o.k&&ZKC[o.k];
 const im=lb.querySelector('img');
 const GIF='data:image/gif;base64,R0lGODlhAQABAAAAACH5BAEKAAEALAAAAAABAAEAAAICTAEAOw==';let uu=GIF;if(rc&&o.k!=='a-12')uu='台/'+rc.png+'.png';im.src=uu;
 let body=o.t?GTX[o.t]:(o.water?'水が、空を映している。深さは分からない。足を入れる前に、立ち止まる。':o.wall);
 if(!o.t&&!o.water&&!o.wall)body=GSOIL.has(o.k)?'土、あるいは泥。作品の素材が来た土地の姿を、畑の土として置いた。':GRICE.has(o.k)?'米やもちのかたち。畑の一隅で、土に混じって白く見える。':'図録のこの位置にあった作品を、畑の一区画として置いた。白い四角は、台のウレタンの白さに合わせている。';
 const esc=s=>s.replace(/[&<]/g,c=>c==='&'?'&amp;':'&lt;');
 lb.classList.add('txt');lb.querySelector('.tx').innerHTML='<small>庭(創作)'+(it?' — 図録 '+esc(it.k):'')+'</small>'+(it?esc(it.t)+'\n\n':'')+esc(body)+GFOOT+(it?'\n\n'+trHtml([it.k]):'')+(it?'\n\n<button class="zbtn" style="background:#c9a227;border:0;border-radius:4px;padding:6px 12px;cursor:pointer">図鑑で見る</button>':'');
 lb.querySelector('p').textContent='クリックで閉じる';lb.classList.add('on');
 const b=lb.querySelector('.zbtn');if(b)b.addEventListener('click',e=>{e.stopPropagation();lb.classList.remove('on');openZukan();setTimeout(()=>{const bt=[...document.querySelectorAll('#zk .zm button')].find(x=>x.title.startsWith(o.k+' '));if(bt)bt.click();},0);});}
function gardenPick(sx,sy){const m=MAZE.vpm;if(!m)return null;const W=innerWidth,H=innerHeight,wl=castCenter();let best=null,bd=1e9;
 const cand=[];for(const it of ZK.items){const p=gpt(it);cand.push({o:{k:it.k},x:p.x,y:p.y,h:.03});}
 for(const o of GINST)cand.push({o:{t:o.t[0]==='i'?(GGRP.cosmos.length?'':''):o.t,k:o.k,plant:1},x:o.x,y:o.y,h:o.h*.5});
 for(const c of cand){const X=c.x,Y=c.h,Z=c.y,cw=m[3]*X+m[7]*Y+m[11]*Z+m[15];if(cw<.05)continue;
  const nx=(m[0]*X+m[4]*Y+m[8]*Z+m[12])/cw,ny=(m[1]*X+m[5]*Y+m[9]*Z+m[13])/cw,qx=(nx*.5+.5)*W,qy=(1-(ny*.5+.5))*H;
  const wd=Math.hypot(c.x-px,c.y-py);if(wd>4.5||(wl&&wl.perp<wd-.2))continue;
  const d=Math.hypot(qx-sx,qy-sy)-(c.o.plant?18:0);if(d<bd){bd=d;best=c;}}
 return best&&bd<110?best.o:null;}
function gardenLook(sx,sy){if(!(px>15&&py>12))return false;gInit();
 const o=gardenPick(sx===undefined?innerWidth/2:sx,sy===undefined?innerHeight/2:sy);
 if(o){if(o.plant&&!o.t)o.t=null;if(o.plant&&o.k){const g=Object.keys(GGRP).find(t=>GGRP[t].includes(o.k));if(!o.t&&g)o.t=g;}if(o.t==='i')o.t=null;
  if(o.plant&&(o.k==='17'))o.t='tree';if(o.plant&&(o.k==='9'||o.k==='18'))o.t='log';if(o.plant&&o.k==='a-18')o.t='lotus';
  if(o.plant&&!o.k)o.t=o.t||'gama';
  gardenShow(o);return true;}
 const a=pa+(sx===undefined?0:Math.atan((2*sx/innerWidth-1)*PLANE));
 if(pitch<-.02){const d=EYE/Math.tan(-pitch);if(d<5){const gx=px+Math.cos(a)*d,gy=py+Math.sin(a)*d;if(gInWater(gx,gy)){gardenShow({water:1});return true;}}}
 if(Math.abs(pitch)<.6){const dx=Math.cos(a),dy=Math.sin(a);let bt=1e9,w=null;
  const hit=(t,name)=>{if(t>0&&t<bt){bt=t;w=name;}};
  if(Math.abs(dx)>1e-6){hit((16-px)/dx,'W');hit((29-px)/dx,'E');}if(Math.abs(dy)>1e-6){hit((12-py)/dy,'N');hit((25-py)/dy,'S');}
  const WT={W:'土手の断面。層になった土の中に、錆びた鉄筋と、石の矢じりが埋まっている。どちらも、この土地を通ったものの跡。上端には草が房になって垂れている。',E:'低い土の畦。畑と外とを分けるだけの、ほんの少しの盛り上がり。',N:'漆喰の外壁。軒の影が落ちて、下のほうに泥がはねている。ここから先は会場の外の壁だけが続いている。',S:'サツキの生垣。刈り込まれた低い緑に、白い小さな花が混じる。この先は水だった。'};
  if(w&&bt<3.5){gardenShow({wall:WT[w]});return true;}}
 return false;}
