// ===== 「コンダバ川の地形図」の部屋 =====
// make_kondaba.py が、kgplus.html の描画の土台のうしろに差し込む(写真と文は D に入り、git には入らない)
// 単位は m。x は東、z は南。0〜9.8 × 0〜9.05 がギャラリー、その東の扉の外(x>10)は創作の川沿いの道
const PI=Math.PI,H=PI/2,TAU=PI*2;
const mkT=(w,h,f)=>paint(w,h,f);
const grain=(g,w,h,n,c)=>speck(g,w,h,n,c,2);
const colT=c=>flat(c,['#00000014','#ffffff14'],500,2);
const M={
  lino:flat('#8d9194',['#83878a','#989c9f','#7b8084'],2600,2),
  deck:planks('#8d7658','#4e3d28',6),pal:planks('#b08a5c','#6b4f30',4),
  net:mkT(256,256,g=>{g.clearRect(0,0,256,256);g.fillStyle='#2b3fae55';g.fillRect(0,0,256,256);g.strokeStyle='#1c2a8e';g.lineWidth=2;for(let i=0;i<=256;i+=16){g.beginPath();g.moveTo(i,0);g.lineTo(i+6,256);g.moveTo(0,i);g.lineTo(256,i+4);g.stroke();}}),
  orange:colT('#e8581c'),yellow:colT('#e9c21e'),grey:colT('#77787c'),green:colT('#39c23a'),red:colT('#c5271f'),blue:colT('#1f5fae'),black:colT('#1d1d1f'),kraft:flat('#b6a88c',['#a5977b','#c6b99e'],1800,2),
  stone:flat('#7f7d76',['#69675f','#96938a','#57554f'],3500,4),earth:flat('#8b7a5a',['#77674a','#9d8d6b','#6a7a3a'],4000,3),
  grass:mkT(256,256,g=>{g.fillStyle='#5d7233';g.fillRect(0,0,256,256);for(let i=0;i<1600;i++){g.strokeStyle=['#40551f','#7d9442','#97a756','#4f6629'][i%4];g.lineWidth=1.5;const x=rnd()*256,y=rnd()*256;g.beginPath();g.moveTo(x,y);g.lineTo(x+rnd()*6-3,y-4-rnd()*9);g.stroke();}}),
  reed:mkT(256,256,g=>{g.clearRect(0,0,256,256);for(let i=0;i<70;i++){const x=10+rnd()*236,t=30+rnd()*150,b=rnd()*30-15;g.strokeStyle=['#647c2c','#8a9a45','#b5a75f','#4c631f'][i%4];g.lineWidth=2+rnd()*2;g.beginPath();g.moveTo(x,256);g.quadraticCurveTo(x,(256+t)/2,x+b,t);g.stroke();}}),
  rice:mkT(256,256,g=>{g.fillStyle='#8a7a45';g.fillRect(0,0,256,256);for(let y=8;y<256;y+=22)for(let x=4;x<256;x+=13){g.fillStyle=['#c9ad55','#b0953f','#d8bf6a'][(x+y)%3];g.fillRect(x+rnd()*4,y+rnd()*4,5,12);}}),
  muddy:mkT(256,256,g=>{g.fillStyle='#5f6347';g.fillRect(0,0,256,256);for(let i=0;i<120;i++){g.strokeStyle=i%2?'#7b7f5e55':'#43462f55';g.lineWidth=2;const x=rnd()*256,y=rnd()*256;g.beginPath();g.moveTo(x,y);g.quadraticCurveTo(x+12,y-4,x+30,y);g.stroke();}}),
  clear:mkT(256,256,g=>{const gr=g.createLinearGradient(0,0,256,256);gr.addColorStop(0,'#5d97a8');gr.addColorStop(1,'#77b0b4');g.fillStyle=gr;g.fillRect(0,0,256,256);for(let i=0;i<130;i++){g.strokeStyle=i%3?'#d9f2ee66':'#2f667544';g.lineWidth=1.5;const x=rnd()*256,y=rnd()*256;g.beginPath();g.moveTo(x,y);g.quadraticCurveTo(x+10,y-5,x+26,y);g.stroke();}}),
  brick:mkT(256,256,g=>{g.fillStyle='#8c857a';g.fillRect(0,0,256,256);for(let j=0;j<8;j++)for(let i=-1;i<5;i++){g.fillStyle=['#77716a','#908a80','#69645c'][(i+j+9)%3];g.fillRect(i*56+(j%2)*28+2,j*32+2,52,28);}}),
  bark:flat('#5a4a35',['#463826','#70604a'],1500,3),
  clearBag:mkT(64,64,g=>{g.fillStyle='#ffffff44';g.fillRect(0,0,64,64);g.strokeStyle='#ffffffaa';g.beginPath();g.moveTo(4,60);g.lineTo(32,8);g.lineTo(60,50);g.stroke();})};
const wallG=wallTex('#d9dbdd','#eff0f0','#dcddde',['#0000000a','#ffffff10']);

// ---- 文字の紙 ----
function wrap(g,text,w){const out=[];for(const p of text.split('\n')){let l='';for(const ch of p){if(g.measureText(l+ch).width>w){out.push(l);l=ch;}else l+=ch;}out.push(l);}return out;}
function sheetTex(text,no){const W=768;let fs=27,lines,hh;const c=document.createElement('canvas').getContext('2d');
  for(;;){c.font=fs+'px sans-serif';lines=wrap(c,text,W-70);hh=lines.length*fs*1.55+90;if(hh<=1100||fs<=17)break;fs-=2;}
  const hgt=Math.max(420,Math.round(hh));const t=mkT(W,hgt,g=>{g.fillStyle='#f6f4ee';g.fillRect(0,0,W,hgt);g.fillStyle='#222';g.font=fs+'px sans-serif';g.textBaseline='top';lines.forEach((s,i)=>g.fillText(s,35,55+i*fs*1.55));
    if(no){g.strokeStyle='#c9261c';g.fillStyle='#c9261c';g.lineWidth=3;g.beginPath();g.arc(50,30,19,0,TAU);g.stroke();g.font='700 24px sans-serif';g.textAlign='center';g.textBaseline='middle';g.fillText(no,50,31);}});t.ratio=W/hgt;return t;}
const label=(text,w=512,h=96,bg='#f6f4ee',fg='#111',fs=46)=>{const t=mkT(w,h,g=>{g.fillStyle=bg;g.fillRect(0,0,w,h);g.fillStyle=fg;g.font='700 '+fs+'px sans-serif';g.textAlign='center';g.textBaseline='middle';const ls=text.split('\n');ls.forEach((s,i)=>g.fillText(s,w/2,h/2+(i-(ls.length-1)/2)*fs*1.3,w-16));});t.ratio=w/h;return t;};

// ---- 置くもの ----
const it=Object.fromEntries(D.items.map(i=>[i.id,i]));
const works=[];
// 押せる作品。kind: 'sheet' 文字の紙 / 'photo' 写真
function hang(id,x,y,z,ry,size,o){o=o||{};const d=it[id];if(!d)throw new Error('no '+id);const nx=Math.sin(ry),nz=Math.cos(ry);
  const photo=o.photo,tex=photo?texture(d.s):sheetTex(o.text||d.text,d.no),ratio=photo?d.w/d.h:tex.ratio;let w=size,h=w/ratio;const mh=o.mh||1.25;if(h>mh){h=mh;w=h*ratio;}
  if(o.two)board(x-nx*.008,y,z-nz*.008,w,h,ry+PI,tex,.98);else board(x-nx*.012,y,z-nz*.012,w+.05,h+.05,ry,photo?T.frameW:M.kraft,1);
  const q=board(x,y,z,w,h,ry,tex,1.02);const t=thing({id,it:d,q,x,y,z,w,h,ry,booth:null,title:d.title,img:d.img,all:!!o.two});works.push(t);return t;}
// 杭に掛けた札
function stake(id,x,z,ry,o){o=o||{};const y=o.y||1.3;box(x-Math.sin(ry)*.05,0,z-Math.cos(ry)*.05,.07,y+.1,.07,M.bark);solid(x,z,.16,.16).low=true;return hang(id,x,y,z,ry,o.size||.68,Object.assign({two:true},o));}
const hits=[]; // 箱の形のものを押す: [x,y,z] と半径
function hit(x,y,z,r,title,use,o){const t=thing(Object.assign({x,y,z,ry:0,w:r*2,h:r*2,r,all:true,title,use,booth:null},o||{}));return t;}
function pipe(x,z,y0,len,name,story){const qs=box(x,y0,z,.11,len,.11,M.grey,1.1);box(x,y0+len,z,.14,.04,.14,M.black);
  const s=label('↑ '+name+'の音',96,512,'#88898d','#111',30);const tag=board(x,y0+len*.55,z+.062,.1,len*.75,0,s,1);solid(x,z,.14,.14).low=true;
  return hit(x,y0+len-.06,z,.22,'パイプに耳を近づける — '+name,()=>{listen(name,story);return false;});}

// ===== ギャラリー =====
const GW=9.8,GD=9.05,DOOR=[3.7,5.5];
floor(0,0,GW,GD,0,M.lino,1,2);const ceil=floor(0,0,GW,GD,CH,T.ceil,1.02,1.2);
function wallSeg(x0,z0,x1,z1,y0=0){face(x0,z0,x1,z1,y0,CH,wallG,1);if(y0<1)solids.push([Math.min(x0,x1)-.07,Math.max(x0,x1)+.07,Math.min(z0,z1)-.07,Math.max(z0,z1)+.07]);}
wallSeg(0,0,GW,0);wallSeg(GW,GD,0,GD);wallSeg(0,GD,0,0);
wallSeg(GW,0,GW,DOOR[0]);wallSeg(GW,DOOR[1],GW,GD);wallSeg(GW,DOOR[0],GW,DOOR[1],2.4);
for(const z of DOOR)box(GW,0,z,.16,2.4,.1,T.frameW);
for(let x=1.2;x<GW;x+=2.5)for(const z of[1.8,6.9]){floor(x,z,x+.9,z+.14,CH-.01,T.light,1.05);}
// 南の扉(入口。閉じている)
face(2.1,GD-.015,.55,GD-.015,0,2.5,T.frameW,.9);box(1.33,0,GD-.04,.03,2.5,.02,T.metal);
// 八角の木の回廊
const CX=4.9,CZ=4.5,RI=2.55,RO=3.7,DH=.34,oct=(r,k)=>{const a=PI/8+k*PI/4;return[CX+Math.cos(a)*r/Math.cos(PI/8),CZ+Math.sin(a)*r/Math.cos(PI/8)];};
for(let k=0;k<8;k++){const a=oct(RO,k),b=oct(RO,k+1),c=oct(RI,k+1),d=oct(RI,k);
  quad([a[0],DH,a[1]],[b[0],DH,b[1]],[c[0],DH,c[1]],[d[0],DH,d[1]],M.deck,1.04,1,1);
  face(a[0],a[1],b[0],b[1],.2,DH,M.deck,.75);face(d[0],d[1],c[0],c[1],.2,DH,M.deck,.6);
  for(const p of[a,d])box(p[0]*.985+CX*.015,0,p[1]*.985+CZ*.015,.2,.2,.2,M.pal,.8);}
quad([.35,0,7.3],[1.25,0,8.2],[2.05,DH,7.4],[1.15,DH,6.5],M.pal,1,1,1); // スロープ
function floorY(x,z){if(x>GW)return 0;const dx=Math.abs(x-CX),dz=Math.abs(z-CZ),d=Math.max(dx,dz,(dx+dz)*Math.SQRT1_2);
  if(d>=RI&&d<=RO)return DH;return 0;}
// 中央の紙の川(淀川の立体)
const riverPaper=mkT(1024,192,g=>{g.fillStyle='#e9e3cf';g.fillRect(0,0,1024,192);grain(g,1024,192,2600,['#c9c1a855','#ffffff55']);
  const path=(y,a,w,col)=>{g.strokeStyle=col;g.lineWidth=w;g.lineCap='round';g.beginPath();for(let x=0;x<=1024;x+=16){const yy=y+Math.sin(x*.011+a)*24+Math.sin(x*.043+a*3)*8;x?g.lineTo(x,yy):g.moveTo(x,yy);}g.stroke();};
  path(96,0,26,'#8b9ad8');path(96,0,9,'#6f7fc8');path(92,.5,4,'#8b9ad8');for(let i=0;i<240;i++){const x=rnd()*1024,y=96+Math.sin(x*.011)*24+Math.sin(x*.043)*8+(rnd()-.5)*34;g.fillStyle='#8b9ad8';g.beginPath();g.ellipse(x,y,2+rnd()*9,1+rnd()*3,rnd(),0,TAU);g.fill();}});
const riverQ=[];
{const N=24,P0=i=>{const t=i/N,x=2.55+t*4.9,z=6.3-t*3.5+Math.sin(t*PI*2.1)*.35,y=.34+Math.sin(t*PI*1.6)*.22+t*.16;return[x,y,z];};
  const side=i=>{const a=P0(Math.max(0,i-.5)),b=P0(Math.min(N,i+.5)),p=P0(i),ux=b[0]-a[0],uz=b[2]-a[2],l=Math.hypot(ux,uz),nx=-uz/l*.34,nz=ux/l*.34;return[[p[0]-nx,p[1],p[2]-nz],[p[0]+nx,p[1]+.04,p[2]+nz]];};
  for(let i=0;i<N;i++){const a=P0(i),b=P0(i+1),[l0,r0]=side(i),[l1,r1]=side(i+1),u=i/N,v=(i+1)/N;
    const q=mesh([...l0,u,0,...l1,v,0,...r1,v,1,...l0,u,0,...r1,v,1,...r0,u,1],riverPaper,1);riverQ.push(q);
    if(i%4===2){box(a[0],0,a[2],.09,a[1],.09,M.bark,.9);}solid((a[0]+b[0])/2,(a[2]+b[2])/2,.42,.42).low=true;}}
// ボートと櫂
const boat=[];
{const bx=4.05,bz=3.55,bk=(x,y,z,w,h,d,t)=>boat.push(...box(bx+x,y,bz+z,w,h,d,t,1.05));
  bk(0,.02,0,.62,.08,1.15,M.black);for(const s of[-1,1])bk(s*.4,.02,0,.22,.3,1.3,M.orange);bk(0,.02,-.68,.82,.3,.2,M.orange);bk(0,.02,.68,.82,.3,.2,M.orange);
  for(const s of[-1,1]){bk(s*.78,.3,.06,.58,.035,.035,M.black);bk(s*1.12,.29,.06,.18,.02,.14,M.yellow);}
  solid(bx,bz,1.25,1.55).low=true;}
// 透明の傘と、水の入った袋
{const cx=3.25,cz=5.35,y=1.72;for(let k=0;k<8;k++){const a=k*TAU/8,b=(k+1)*TAU/8,q=mesh([cx,y+.3,cz,.5,.5, cx+Math.cos(a)*.55,y,cz+Math.sin(a)*.55,0,0, cx+Math.cos(b)*.55,y,cz+Math.sin(b)*.55,1,0],M.clearBag,1.1);q.blend=true;q.alpha=.6;}box(cx,.3,cz,.02,1.75,.02,M.black);}
for(const[x,z,s]of[[5.75,5.55,.34],[6.15,5.3,.26],[5.45,5.95,.22],[6.05,5.85,.3],[2.85,3.7,.2]]){const q=box(x,0,z,s,s*1.15,s,M.clearBag,1.15);for(const f of q){f.blend=true;f.alpha=.55;}solid(x,z,s,s).low=true;}
// 木の台と折りたたみ椅子、クーラーボックス、釣り竿
for(const[x,z]of[[3.0,4.55],[6.55,4.55],[4.95,6.35]]){box(x,0,z,.72,.24,.62,M.pal);solid(x,z,.72,.62).low=true;box(x-.1,.24,z,.3,.2,.3,M.kraft);}
box(6.75,.24,4.5,.34,.26,.24,M.blue);box(6.75,.5,4.5,.35,.05,.25,T.frameW);box(2.85,.24,4.6,.02,1.5,.02,M.black);box(2.95,.24,4.4,.2,.2,.2,M.green);
// 投影の壁(映像は静止画)
const screens=[];
function screen(id,x,y,z,ry,w,title,cap){const d=it[id];const q=board(x,y,z,w,w*d.h/d.w,ry,texture(d.s),1.12);screens.push(q);
  const s=label(title,512,72,'#111a','#fff',34);board(x,y-w*d.h/d.w/2-.14,z,w*.7,w*.7/s.ratio,ry,s,1);
  const t=thing({id,it:d,q,x,y,z,w,h:w*d.h/d.w,ry,title,img:d.img,sub:cap,booth:null});works.push(t);return t;}
screen('IMG_8762',4.9,2.05,.02,0,3.0,Q.k,'会場の映像(写真)。文は⑧');
screen('IMG_8730',4.6,2.0,GD-.02,PI,2.6,Q.i,'会場の映像(写真)');
screen('IMG_8739',.02,1.55,4.4,H,1.25,'京阪電車','会場の映像(写真と文)');
pipe(.45,3.3,.0,1.25,'電車',it.IMG_8739.text);
// 入口: ごあいさつと平面図
hang('IMG_8731',.02,1.5,7.9,H,.95);hang('IMG_8732',.02,1.5,6.75,H,.8,{photo:true});
// 青い網と、貼られた紙(西北)
{const q=board(.015,1.65,1.6,2.9,2.5,H,M.net,1);q.blend=true;box(.05,2.9,1.6,.05,.05,3,M.bark);}
hang('IMG_8733',.05,1.75,2.6,H,.8);hang('IMG_8734',.05,1.45,1.75,H,.72);hang('IMG_8742',.05,1.75,.95,H,.68);
{const q=board(1.5,1.65,.015,2.8,2.5,0,M.net,1);q.blend=true;box(1.5,2.9,.05,2.9,.05,.05,M.bark);}
hang('IMG_8737',.55,1.6,.05,0,.7);hang('IMG_8736',1.35,1.35,.05,0,.66);hang('IMG_8740',2.15,1.65,.05,0,.7);hang('IMG_8741',2.95,1.4,.05,0,.7);
hang('IMG_8743',7.1,1.55,.02,0,.74);hang('IMG_8744',8.0,1.55,.02,0,.74);
// 回廊の内側の杭: 鴨川運河、鈴木さん、鮎、清山さん、ドカン池探訪記2
stake('IMG_8746',2.65,2.6,-.75+H*2,{size:.66});stake('IMG_8750',2.0,3.7,H,{size:.66});stake('IMG_8751',2.0,5.3,H,{size:.66});
stake('IMG_8752',3.2,6.85,PI,{size:.6});stake('IMG_8752b',4.0,6.9,PI,{text:it.IMG_8752b.text,size:.66});stake('IMG_8754',5.85,6.85,PI,{size:.68});
// 透明の袋のまわり: 明治の河川改修
stake('IMG_8745',6.45,5.95,-.6,{size:.8,y:1.15});
// 古老Mさん / 皮なめし
stake('IMG_8763',3.75,4.75,.5,{size:.72,y:1.25});
stake('IMG_8760',7.75,3.55,-H,{size:.7});
for(const[x,id]of[[9.75,'IMG_8761']]){hang(id,x,1.55,6.35,-H,.8);box(x-.04,0,6.35,.05,2.3,.05,M.yellow);}
box(9.45,0,6.95,.42,.36,.6,M.pal);solid(9.45,6.95,.42,.6).low=true;box(9.45,.36,7.0,.3,.05,.34,T.metal,1.1);box(9.45,.36,6.75,.14,.2,.14,M.earth);hang('IMG_8766',9.77,.85,6.95,-H,.5,{photo:true});
// 淀川クッキング(南東)
box(8.3,.7,8.5,1.5,.05,.55,M.pal,1.1);for(const s of[-1,1])box(8.3+s*.7,0,8.5,.04,.7,.45,T.metal);solid(8.3,8.5,1.5,.55).low=true;
box(7.9,.75,8.5,.36,.04,.26,M.pal,.9);box(8.65,.75,8.45,.14,.07,.14,T.frameW);
for(const[x,z]of[[9.35,7.9],[9.35,8.35]]){box(x,0,z,.34,.14,.3,M.black);box(x,.14,z,.3,.06,.3,M.black,1.3);box(x-.27,.17,z,.24,.025,.04,M.black);}
box(7.45,0,8.55,.3,.34,.3,M.green);
hang('IMG_8756',8.3,1.55,GD-.02,PI,.85);hang('IMG_8757',9.3,1.45,GD-.02,PI,.7);hang('IMG_8755',7.35,1.5,GD-.02,PI,.75,{photo:true});
// ドカン小屋(北東): 単管と青いシート
{for(const[x,z]of[[8.35,.3],[9.6,.3],[8.35,1.6],[9.6,1.6]])box(x,0,z,.05,1.9,.05,T.metal,1.2);
  floor(8.3,.25,9.65,1.65,1.9,M.blue,.9,1);const a=face(8.35,.3,9.6,.3,.2,1.7,M.net,1,4);a.blend=true;box(8.8,0,.75,.5,.4,.5,M.pal);solid(8.8,.75,.5,.5).low=true;
  board(8.97,1.72,1.66,.9,.17,0,label('管理小屋',384,72),1);}
pipe(8.35,1.85,0,1.2,'ドカン小屋',it.IMG_8746.text);
pipe(3.45,4.25,.24,1.05,'Mさん',it.IMG_8763.text);
pipe(7.7,7.55,0,1.3,'クッキング',it.IMG_8756.text);
pipe(5.5,3.9,0,1.15,'ドカン',it.IMG_8736.text);
// 東の壁: 藁網工、看板、漁の資料
hang('IMG_8748',9.77,1.75,2.3,-H,.8,{photo:true,mh:1.6});hang('IMG_8735',9.77,1.5,1.3,-H,.55,{photo:true});hang('IMG_8759',9.77,1.5,3.15,-H,.55,{photo:true});
// 床の資料(立てかけ)
function lay(id,x,z,rot,w){const d=it[id],h=w*d.h/d.w,c=Math.cos(rot),s=Math.sin(rot),p=(u,v,y)=>[x+u*c+v*s,y,z-u*s+v*c];
  const q=quad(p(-w/2,-h/2,.2),p(w/2,-h/2,.2),p(w/2,h/2,.08),p(-w/2,h/2,.08),texture(d.s),1.05);box(x,0,z,w*.45,.09,h*.45,M.kraft);
  works.push(thing({id,it:d,q,x,y:.14,z,w,h,ry:rot,flat:true,all:true,title:d.title,img:d.img,booth:null}));solid(x,z,w*.7,h*.7).low=true;}
lay('IMG_8765',5.05,5.3,.15,.95);lay('IMG_8758',4.0,2.35,-.3,.7);lay('IMG_8764',6.25,3.25,.4,.6);lay('IMG_8747',7.0,6.0,-.5,.65);lay('IMG_8749',3.35,2.9,.6,.55);lay('IMG_8753',5.3,2.3,-.15,.6);lay('IMG_8738',2.95,6.05,.8,.55);

// ===== 外の道(創作): 伏見 → 巨椋池の跡 → 淀川 → 城北ワンド =====
const X0=GW+.07,XE=62;
const water=[];
function ground(x0,z0,x1,z1,y,tex,lit=1,u=2){return floor(x0,z0,x1,z1,y,tex,lit,u);}
function waterQ(x0,z0,x1,z1,y,tex,u=3){const q=floor(x0,z0,x1,z1,y,tex,1,u);q.wob=1;water.push(q);return q;}
const fence=(x0,x1,z0,z1)=>{const s=[x0,x1,z0,z1];s.low=true;solids.push(s);return s;};
ground(X0,-7,XE+3,17,-.06,M.grass,1,3);
ground(X0,2.1,48,8.4,0,M.earth,1.05,2.5);
fence(X0,48,1.4,1.6);fence(X0,48,8.8,9);fence(48,48.2,-1.2,1.5);fence(48,48.2,8.9,12.2);fence(48,XE,-1.4,-1.2);fence(48,XE,12.2,12.4);fence(XE,XE+.2,-1.2,12.2);
const sign=(x,z,ry,text,sub)=>{const t=label(text+(sub?'\n'+sub:''),640,sub?200:110,'#1d4d35','#fff',sub?44:52);box(x,0,z,.08,1.5,.08,M.bark);board(x+Math.sin(ry)*.05,1.75,z+Math.cos(ry)*.05,1.5,1.5/t.ratio,ry,t,1);solid(x,z,.15,.15).low=true;};
const tree=(x,z,s=1,col)=>{box(x,0,z,.18*s,1.5*s,.18*s,M.bark);for(const a of[0,H/1.5,-H/1.5]){const q=board(x,1.9*s,z,2*s,1.7*s,a,col||M.reed,.9);q.blend=true;}solid(x,z,.3,.3).low=true;};
const reeds=(x,z,s=1)=>{for(const a of[0,H]){const q=board(x,.55*s,z,1.3*s,1.1*s,a+x,M.reed,1);q.blend=true;}};
for(let x=11;x<48;x+=1.35){reeds(x,9.15+rnd()*.5,.8+rnd()*.5);if(x>22)reeds(x+.6,1.0-rnd()*.6,.7+rnd()*.6);}
const paperAt=(id,x,z,ry,size)=>stake(id,x,z,ry,{size:size||.72,y:1.35});
// 1) 伏見・鴨川運河
sign(11.2,2.3,0,'伏見へ','鴨川運河・濠川(創作)');
waterQ(X0,-3,22,1.15,.01,M.clear,2.5);face(X0,1.2,22,1.2,-.05,.34,M.brick,1);face(X0,-3.05,22,-3.05,-.05,1.0,M.brick,1,1.5);
for(let x=12;x<22;x+=3.2)tree(x,-4,1.15);
{for(let i=0;i<9;i++){const x=19+i*.02,z=-3+i*.55;box(x,.55+Math.sin(i/8*PI)*.35,z,1.4,.14,.58,M.stone,1);}board(19,1.2,1.3,1.1,.26,0,label('鋳物屋橋',384,90),1);}
// 水門(三栖閘門にならった創作)
const gate={x:15.2,z:1.0};box(14.55,0,.9,.22,2.3,.5,M.stone);box(15.85,0,.9,.22,2.3,.5,M.stone);box(15.2,2.3,.9,1.55,.24,.55,M.stone,.9);
const door=box(15.2,.02,.82,1.1,1.25,.12,M.red,.95);
for(let k=0;k<8;k++){const a=k*TAU/8;box(15.2+Math.cos(a)*.22,1.62+Math.sin(a)*.22,1.2,.07,.07,.05,M.black);}box(15.2,1.6,1.18,.06,.06,.1,T.metal,1.3);
board(15.2,2.75,1.0,1.0,.22,0,label('水門',384,84),1);solid(15.2,1.1,1.6,.6).low=true;
hit(15.2,1.6,1.25,.45,'水門のハンドル',()=>{turnGate();return false;});
paperAt('IMG_8750',13,7.8,PI);paperAt('IMG_8751',17.4,7.8,PI);paperAt('IMG_8754',20.3,2.5,0);
// 2) 巨椋池の跡
sign(23.2,2.3,0,'巨椋池の跡','東一口・太閤堤(創作)');
const fields=[];for(const[z0,z1]of[[-6,1.3],[9.6,16]])fields.push(ground(22.5,z0,34,z1,.005,M.rice,1,2));
const ogura=[waterQ(22.5,-6,34,1.3,-.5,M.clear,3),waterQ(22.5,8.9,34,16,-.5,M.clear,3),waterQ(22.5,1.6,34,8.7,-.5,M.clear,3)];
for(const q of ogura){q.hide=true;q.blend=true;q.alpha=.62;}
for(let i=0;i<6;i++)box(24.4+i*.02,i*.17,.9-i*.34,1.1,.17,.34,M.stone,1);
for(const[x,z,w]of[[26.5,-3.4,2.2],[30,-4.2,1.6],[27.5,12.5,1.8]]){box(x,0,z,w,1.3,w*.8,T.frameW,.8);box(x,1.3,z,w+.3,.16,w*.8+.3,M.black,1.4);box(x,.0,z,w+1.2,.12,w+.6,M.earth);}
box(32.6,0,-4,1.0,1.6,9,M.earth,.95);box(32.6,0,12.8,1.0,1.6,7,M.earth,.95);box(32.6,3.3,5,1.4,.3,27,M.stone,.85);for(const z of[-5,1.2,9,15])box(32.6,0,z,.35,3.3,.35,M.stone,.9);
const train=[];for(let i=0;i<3;i++){train.push(...box(32.6,3.6,-12-i*3.2,1.1,.62,2.9,M.red,1.05),...box(32.6,4.22,-12-i*3.2,1.0,.22,2.7,T.frameW,1));}
paperAt('IMG_8740',26.2,7.8,PI);paperAt('IMG_8741',29.6,7.8,PI);paperAt('IMG_8739',31.2,2.5,0);
// 3) 淀川
sign(35.2,2.3,0,'淀川','左岸の河川敷(創作)');
const river=waterQ(34,9.9,48,17,.0,M.muddy,3.5);waterQ(34,-7,48,-2.6,.0,M.muddy,3.5);
face(34,17,48,17,0,1.4,M.grass,.7,3);
const sand=[];sand.push(...box(34,0,13.2,2.6,.4,.95,M.black,1.6),...box(33.3,.4,13.2,.7,.6,.7,T.frameW,.9),...box(34.6,.4,13.2,1.2,.28,.8,M.earth,1.2));
box(40,0,.6,.07,2.6,.07,T.metal);box(43,0,.6,.07,2.6,.07,T.metal);{const q=face(40,.6,43,.6,.2,2.5,M.net,1,1);q.blend=true;q.alpha=.55;}
for(const[x,z]of[[38,7.7],[44.5,2.4]]){box(x,0,z,.07,1.0,.07,M.bark);board(x,1.2,z,.95,.6,z>5?PI:0,label(Q.notice,640,400,'#f4f1e6','#1a1a1a',40),1);solid(x,z,.2,.2).low=true;}
paperAt('IMG_8743',36.8,7.8,PI);paperAt('IMG_8744',41.2,7.8,PI);paperAt('IMG_8745',46,7.8,PI,.82);paperAt('IMG_8752b',39.2,2.5,0);
// 4) 城北ワンド・ドカン池
sign(48.9,2.4,-H,'城北ワンド','ドカン池(創作)');
ground(48,-1.2,XE,12.2,.004,M.earth,.95,2.5);
const PX=55.4,PZ=2.6;
function disc(x,z,rx,rz,y,tex,lit=1){const v=[],n=28;for(let i=0;i<n;i++){const a=i*TAU/n,b=(i+1)*TAU/n;v.push(x,y,z,.5,.5, x+Math.cos(a)*rx,y,z+Math.sin(a)*rz,.5+Math.cos(a)*1.3,.5+Math.sin(a)*1.3, x+Math.cos(b)*rx,y,z+Math.sin(b)*rz,.5+Math.cos(b)*1.3,.5+Math.sin(b)*1.3);}return mesh(v,tex,lit);}
disc(PX,PZ,4.2,3,.012,M.stone,.7);const pond=disc(PX,PZ,3.9,2.75,.022,M.muddy,1);pond.wob=1;water.push(pond);
fence(PX-3.4,PX+3.4,PZ-2.6,PZ+2.3);
// 沈んだドカン(水が澄むと見える)
const dokan=[disc(PX-.3,PZ+1.15,.62,.4,.034,M.stone,1.05),disc(PX-.3,PZ+1.15,.4,.24,.04,M.black,.8)];
for(let i=1;i<8;i++)dokan.push(disc(PX-.3+i*.22,PZ+1.15-i*.24,.34,.2,.033-i*.0004,M.stone,.95-i*.05));
for(const q of dokan)q.hide=true;
hit(PX-.3,.1,PZ+1.15,.6,'沈んだドカン',()=>{earDokan();return false;},{off:true});const dokanHit=things[things.length-1];
for(const[x,z,s]of[[51,-.5,1],[52.5,-.8,.9],[58,-.7,1.2],[60,1,1.1],[60.5,4.5,.9],[59.8,6.5,1]])reeds(x,z,s*1.3);
tree(50.2,.3,1.3);tree(60.6,9.8,1.5);tree(58.8,-.4,1.1);tree(49.3,11,1.2);
for(const[x,z]of[[50.9,4.6],[60,3]]){box(x,.14,z,1.5,.07,.8,M.pal);for(const s of[-1,1])box(x+s*.6,0,z,.07,.16,.07,M.bark);}
// 管理小屋
{for(const[x,z]of[[56.2,9.2],[59.4,9.2],[56.2,11.6],[59.4,11.6]]){box(x,0,z,.07,2.1,.07,T.metal,1.2);solid(x,z,.12,.12).low=true;}
  floor(56,9,59.6,11.8,2.1,M.blue,1,1);face(56.2,11.6,59.4,11.6,0,2.1,M.pal,.8,1);box(57.8,.55,10.6,1.3,.07,.8,M.pal);box(57.8,0,10.6,.1,.55,.1,M.bark);solid(57.8,10.6,1.3,.8).low=true;
  board(57.8,1.9,9.15,1.1,.22,PI,label('管理小屋',384,78),1);box(57.45,.62,10.45,.12,.14,.12,M.red);box(58.2,.62,10.7,.12,.14,.12,T.frameW);}
// 猫
for(const[x,z]of[[55.4,9.8],[59,8.2],[51.6,6.4]]){box(x,0,z,.2,.18,.34,M.kraft);box(x,.16,z+.15,.16,.15,.15,M.kraft,1.1);for(const s of[-1,1])box(x+s*.055,.31,z+.15,.04,.05,.03,M.black);}
paperAt('IMG_8742',49.6,3.2,-H);paperAt('IMG_8746',56,7.9,PI);paperAt('IMG_8763',53.2,9.6,.0+PI/1.3);paperAt('IMG_8757',60.6,7.6,-H,.66);
// 石の山(Mさんが一輪車で運んだ石)
const PILE={x:49.9,z:7.9};
for(let i=0;i<22;i++){const a=rnd()*TAU,r=rnd()*.5;box(PILE.x+Math.cos(a)*r,(1-r*1.6)*.24*rnd(),PILE.z+Math.sin(a)*r,.2+rnd()*.14,.14+rnd()*.1,.2+rnd()*.12,M.stone,.9+rnd()*.3);}
solid(PILE.x,PILE.z,.9,.9).low=true;box(49.2,.2,9.1,.55,.25,.4,T.metal,.9);box(49.2,0,9.35,.08,.2,.2,M.black);
// 水制を置く場所: 池の南のふち
const SPOTS=[0,1,2,3,4].map(i=>({x:PX-2.4+i*1.2,z:PZ+2.55+Math.abs(i-2)*-.06+.12,done:false}));
for(const s of SPOTS){s.mark=disc(s.x,s.z,.3,.22,.05,T.pool,1.4);s.mark.blend=true;s.mark.hide=true;
  s.stones=[];for(let k=0;k<7;k++)s.stones.push(...box(s.x+(rnd()-.5)*.28,.02+(k>4?.13:0),s.z-.45+k%5*.18,.26,.15,.22,M.stone,1+rnd()*.25));
  for(const d of[-.2,.2])s.stones.push(...box(s.x+d,0,s.z-.3,.05,.42,.05,M.bark));for(const q of s.stones)q.hide=true;}

