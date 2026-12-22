/* ---------- 庭(創作)の壁の絵。上端が透明なもの(生垣・畦・土手の草の房)は、壁シェーダーが alpha で抜く ---------- */
const GCOL={S:'#ece8de'},gcache={};
function wtile(h,src,draw){const c=mkC(TS,TS),x=c.getContext('2d');x.scale(S,S);draw(x);return{c,h,src};}
function houseTile(v){const k='h'+v;if(gcache[k])return gcache[k];const r=rng(6100+v);   // 北の外壁(漆喰)
 return gcache[k]=wtile(1,'garden:house',x=>{x.fillStyle=GCOL.S;x.fillRect(0,0,256,256);
  for(let i=0;i<420;i++){x.fillStyle=r()<.5?'#0000000c':'#ffffff18';x.fillRect(r()*256,r()*256,1+r()*6,1+r()*3);}
  const g=x.createLinearGradient(0,0,0,40);g.addColorStop(0,'#00000030');g.addColorStop(1,'#00000000');x.fillStyle=g;x.fillRect(0,0,256,40);   // 軒の影
  for(let i=0;i<60;i++){x.fillStyle='#6a4e3016';x.beginPath();x.ellipse(r()*256,216+r()*40,2+r()*8,1+r()*3,0,0,6.283);x.fill();}});}   // 泥はね
function bankTile(v,sp){const k='b'+v+(sp||'');if(gcache[k])return gcache[k];const r=rng(6200+v*13+(sp?7:0));   // 西の土手の断面(地層)
 return gcache[k]=wtile(1,'garden:bank',x=>{x.clearRect(0,0,256,256);
  const cols=['#6b4e30','#8a6a3e','#a58654','#5a4a3a','#7c6a52','#94744a','#6a5236'];let y=30;
  for(let b=0;y<256;b++){const hh=18+r()*26;x.fillStyle=cols[(b+v)%cols.length];x.beginPath();x.moveTo(0,y);for(let u=0;u<=256;u+=16)x.lineTo(u,y+Math.sin(u*.05+b*2+v)*4);
   x.lineTo(256,y+hh);for(let u=256;u>=0;u-=16)x.lineTo(u,y+hh+Math.sin(u*.04+b)*4);x.closePath();x.fill();y+=hh;}
  x.fillStyle='#00000010';for(let i=0;i<300;i++)x.fillRect(r()*256,30+r()*226,1+r()*3,1+r()*2);
  for(let i=0;i<18;i++){x.fillStyle=r()<.5?'#c9b99a':'#4a4036';x.beginPath();x.ellipse(r()*256,40+r()*210,2+r()*5,1.5+r()*3,r()*3,0,6.283);x.fill();}
  if(sp==='arrow'){x.fillStyle='#4b4b52';x.beginPath();x.moveTo(84,150);x.lineTo(150,176);x.lineTo(84,202);x.lineTo(98,176);x.closePath();x.fill();x.strokeStyle='#2a2a30';x.lineWidth=1.5;x.stroke();}   // 矢じり
  if(sp==='rebar'){x.strokeStyle='#8a3c1c';x.lineWidth=9;x.lineCap='round';x.beginPath();x.moveTo(40,196);x.lineTo(220,150);x.stroke();
   x.strokeStyle='#b4562c';x.lineWidth=2;for(let u=60;u<210;u+=22){const yy=196-(u-40)*.255;x.beginPath();x.moveTo(u,yy-5);x.lineTo(u+6,yy+5);x.stroke();}}   // 錆びた鉄筋
  for(let u=0;u<256;u+=3){const hh=10+r()*20;x.strokeStyle=r()<.5?'#5f8a3a':'#7aa04a';x.lineWidth=2;x.lineCap='round';x.beginPath();x.moveTo(u,38);x.quadraticCurveTo(u+(r()-.5)*8,38-hh*.6,u+(r()-.5)*12,38-hh);x.stroke();}});}   // 上端の草の房
function hedgeTile(v){const k='g'+v;if(gcache[k])return gcache[k];const r=rng(6300+v);   // 南のサツキの生垣(低い)
 return gcache[k]=wtile(.45,'garden:hedge',x=>{x.clearRect(0,0,256,256);
  for(let i=0;i<15;i++){const cx=i*18+r()*10-6,cy=84+r()*26,rr=36+r()*14;x.fillStyle=r()<.5?'#2f5a2c':'#3a6a34';x.beginPath();x.arc(cx,cy,rr,0,6.283);x.fill();}
  x.fillStyle='#2a4f28';x.fillRect(0,128,256,128);
  x.globalCompositeOperation='source-atop';
  for(let i=0;i<900;i++){x.fillStyle=r()<.5?'#4f8a44':'#244a22';x.fillRect(r()*256,30+r()*226,1+r()*3,1+r()*3);}
  for(let i=0;i<6;i++){x.fillStyle='#f6f2e4';x.beginPath();x.arc(20+r()*216,70+r()*100,2+r()*2,0,6.283);x.fill();}   // 白い小さな花
  x.globalCompositeOperation='source-over';});}
function ridgeTile(v){const k='r'+v;if(gcache[k])return gcache[k];const r=rng(6400+v);   // 東の畦(低い土の盛り)
 return gcache[k]=wtile(.28,'garden:edge',x=>{x.clearRect(0,0,256,256);
  x.fillStyle='#7c6040';x.beginPath();x.moveTo(0,256);x.lineTo(0,96);for(let u=0;u<=256;u+=16)x.lineTo(u,92+Math.sin(u*.07+v)*10);x.lineTo(256,256);x.closePath();x.fill();
  x.globalCompositeOperation='source-atop';for(let i=0;i<500;i++){x.fillStyle=r()<.5?'#6a5030':'#8f7048';x.fillRect(r()*256,90+r()*166,1+r()*4,1+r()*3);}x.globalCompositeOperation='source-over';
  for(let u=0;u<256;u+=3){const hh=14+r()*26;x.strokeStyle=r()<.5?'#6f8a45':'#8aa05a';x.lineWidth=2;x.lineCap='round';x.beginPath();x.moveTo(u,104);x.quadraticCurveTo(u+(r()-.5)*8,104-hh*.6,u+(r()-.5)*12,104-hh);x.stroke();}});}
function signTile(){if(gcache.sign)return gcache.sign;const c=mkC(TS,TS),x=c.getContext('2d');x.scale(S,S);x.fillStyle=GCOL.S;x.fillRect(0,0,256,256);
 framed(x,.86,(a,b,w,hh)=>{x.fillStyle='#fffefa';x.fillRect(a,b,w,hh);x.strokeStyle='#777';x.lineWidth=1;x.strokeRect(a+.5,b+.5,w-1,hh-1);
  const F='"Yu Gothic","Hiragino Sans",sans-serif';x.fillStyle='#1c1c1c';x.textBaseline='top';x.font='bold 11px '+F;let y=b+8;const L=a+8,W=w-16;
  for(const t of wrap(x,'庭(創作)',W)){x.fillText(t,L,y);y+=14;}y+=4;x.font='8px '+F;
  for(const t of wrap(x,'会場にない区画。展示の素材と言葉から作った、もう一つの作品世界です。',W)){x.fillText(t,L,y);y+=10;}});
 return gcache.sign={c,h:1,src:'garden:sign'};}
function doorTile(){if(gcache.door)return gcache.door;const c=mkC(TS,TS),x=c.getContext('2d');x.scale(S,S);x.fillStyle='#e8e5da';x.fillRect(0,0,256,256);
 x.shadowColor='#0004';x.shadowBlur=8;x.fillStyle='#f8f7f2';x.fillRect(70,14,116,236);x.shadowColor='transparent';   // 内側へ開け放った、白い扉の板
 x.fillStyle='#00000018';x.fillRect(66,14,4,236);x.strokeStyle='#00000022';x.strokeRect(82,28,92,96);x.strokeRect(82,140,92,96);
 x.fillStyle='#b8964a';x.beginPath();x.arc(172,138,6,0,6.283);x.fill();                                          // 真鍮の取っ手
 return gcache.door={c,h:1,src:'garden:door'};}
function gardenTile(mx,my,f){
 if(mx===26&&my===10&&f==='E')return doorTile();
 const d=DIRS.find(o=>o[0]===f),nx=mx+d[1],ny=my+d[2];
 if(!(ny>=0&&nx>=0&&ny<MH&&nx<MW)||zoneOf[ny][nx]!=='G')return null;
 if(mx===28&&my===11&&f==='S')return signTile();
 const v=mx*7+my*3;
 if(f==='S')return houseTile(v%2);
 if(f==='E')return bankTile(v%4,my===17?'arrow':my===20?'rebar':'');
 if(f==='N')return hedgeTile(v%3);
 return ridgeTile(v%2);}
