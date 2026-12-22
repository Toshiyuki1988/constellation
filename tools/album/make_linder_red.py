import re, pathlib, sys
ALB = pathlib.Path('D:/Constellation_Album/2026/04-23_Linder Sterling')
src = (ALB / '迷宮_新.html').read_text(encoding='utf-8')

A = src.index('/* ================= 【この展覧会】')
B = src.index('/* ================= 【汎用】WebGL2(GPU)の描画')

SECTION = r'''/* ================= 【この展覧会】赤い迷宮(旧版の姿を WebGL で作り直した) ================= */
const IM={};
await Promise.all(SEQ.map(async s=>{IM[s.src]=await loadImg(s.src);}));
const MW=17,MH=17,MZ=17;
// 迷路: 毎回同じ形になる乱数(種 418)で掘る。旧版と同じ迷路
const g=Array.from({length:MZ},()=>Array(MZ).fill(1));
let seed=418;const rr=()=>(seed=(seed*16807)%2147483647)/2147483647;
const order=[];
(function dig(x,y){g[y][x]=0;order.push([x,y]);
 for(const[dx,dy]of[[1,0],[0,1],[-1,0],[0,-1]].map(d=>[rr(),d]).sort((a,b)=>a[0]-b[0]).map(p=>p[1])){
  const nx=x+dx*2,ny=y+dy*2;
  if(nx>0&&ny>0&&nx<MZ&&ny<MZ&&g[ny][nx]){g[y+dy][x+dx]=0;order.push([x+dx,y+dy]);dig(nx,ny);}}})(1,1);
// 中庭: 迷路の中ほどの 3×3 を開ける(光の差し込む吹き抜け。中央にブラウン管)
const YX=7,YY=7,YN=3,inYard=(x,y)=>x>=YX&&x<YX+YN&&y>=YY&&y<YY+YN;
for(let y=YY;y<YY+YN;y++)for(let x=YX;x<YX+YN;x++)g[y][x]=0;
const zoneOf=Array.from({length:MH},(_,y)=>Array.from({length:MW},(_,x)=>g[y][x]?'A':(inYard(x,y)?'D':'A')));
const ZG=zoneOf;
const LAMP={x:-99,y:-99};
const CRT={x:YX+YN/2,y:YY+YN/2,HALF:.55,SEC:3000};
const CRTWANT=['IMG_7539.jpg','IMG_7540.jpg','IMG_7541.jpg','IMG_7542.jpg','IMG_7543.jpg','IMG_7544.jpg'];
const nameOf=s=>decodeURIComponent((s||'').split('/').pop());

/* ---------- タイル(壁の絵1面。256 単位の座標で描く) ---------- */
function wallBase(x,lit){ // 赤い壁・腰板・金の回り縁・白い石の柱(旧版と同じ意匠)
 x.fillStyle=lit?'#ebe4d2':'#a93428';x.fillRect(0,0,256,256*.86);
 x.fillStyle=lit?'#9c957f':'#4a2318';x.fillRect(0,256*.86,256,256*.14);
 x.fillStyle='#d9c38f';x.fillRect(0,256*.06,256,Math.max(1.2,256*.012));
 x.fillStyle='#e8dcc4';x.fillRect(0,0,256*.02,256*.86);x.fillRect(256*.98,0,256*.02,256*.86);}
function framed(x,im,aspect,draw){ // 壁の中ほど(上から .46)に、白いマットの額
 let pw=.66,ph=pw/aspect;if(ph>.64){ph=.64;pw=ph*aspect;}
 const px0=128-pw*128,py0=256*.46-ph*128,w=pw*256,h=ph*256;
 x.fillStyle='#e9e2d2';x.fillRect(px0-256*.025,py0-256*.025,w+256*.05,h+256*.05);draw(px0,py0,w,h);}
function photoTile(src,h,bg){
 const c=mkC(TS,TS),x=c.getContext('2d');x.scale(S,S);x.imageSmoothingQuality='high';wallBase(x,false);
 const im=IM[src];if(im)framed(x,im,im.width/im.height,(a,b,w,hh)=>x.drawImage(im,a,b,w,hh));
 return{c,h:1,src,kind:'photo'};}
function boardTile(src){ // 解説板: 読み取った文を文字として組む(紙の板を壁に掛ける)
 const c=mkC(TS,TS),x=c.getContext('2d');x.scale(S,S);wallBase(x,false);
 framed(x,null,.86,(a,b,w,hh)=>{x.fillStyle='#f4ecda';x.fillRect(a,b,w,hh);
  const tx=(T[src]||'').trim(),ls=tx.split('\n').filter(Boolean),F='"Yu Mincho","Hiragino Mincho ProN",serif';
  x.fillStyle='#2a211a';x.textBaseline='top';let y=b+8;const L=a+8,W=w-16;
  x.font='bold 11px '+F;const head=ls[0]&&ls[0].length<=40?ls.shift():'';
  if(head){for(const t of wrap(x,head,W)){x.fillText(t,L,y);y+=14;}y+=4;}
  x.font='8px '+F;let more=false;
  outer:for(const para of ls){for(const t of wrap(x,para,W)){if(y+10>b+hh-12){more=true;break outer;}x.fillText(t,L,y);y+=10;}y+=2;}
  if(more){x.fillStyle='#8a7d6a';x.font='7px '+F;x.fillText('…(Enter で全文)',L,b+hh-10);}});
 return{c,h:1,src,kind:'board'};}
function wrap(x,s,w){const o=[];let l='';for(const ch of s){if(x.measureText(l+ch).width>w){o.push(l);l=ch;}else l+=ch;}if(l)o.push(l);return o;}
const plainTile=lit=>{const c=mkC(TS,TS),x=c.getContext('2d');x.scale(S,S);wallBase(x,lit);return{c,h:1};};
const PLAIN={red:plainTile(false),lit:plainTile(true)};

/* ---------- 壁の面ごとの割り当て: 掘った順に、撮った順で掛けていく(旧版と同じ) ---------- */
const DIRS=[['N',0,-1],['S',0,1],['W',-1,0],['E',1,0]];
const open=(x,y)=>x>=0&&y>=0&&x<MW&&y<MH&&!g[y][x];
const faceTile=new Map(),nicheCell=new Map(),cloths=[];
const key=(x,y,f)=>x+','+y+','+f;
const faces=[];
for(const[x,y]of order){if(inYard(x,y))continue;
 for(const[dx,dy]of[[1,0],[0,1],[-1,0],[0,-1]])if(g[y+dy][x+dx]){const f=DIRS.find(d=>d[1]===-dx&&d[2]===-dy)[0];faces.push([x+dx,y+dy,f]);}}
const hang=SEQ.filter(s=>!CRTWANT.includes(nameOf(s.src)));
{const step=Math.max(1,faces.length/hang.length);
 hang.forEach((s,i)=>{const[fx,fy,ff]=faces[Math.floor(i*step)];faceTile.set(key(fx,fy,ff),s.kind==='board'?boardTile(s.src):photoTile(s.src,1));});}
function getTile(mx,my,f){
 const t=faceTile.get(key(mx,my,f));if(t)return t;
 const d=DIRS.find(o=>o[0]===f);return inYard(mx+d[1],my+d[2])?PLAIN.lit:PLAIN.red;}

'''

out = src[:A] + SECTION + src[B:]

def rep(old, new, count=1):
    global out
    n = out.count(old)
    if n != count:
        print('PATCH FAIL', n, repr(old[:70])); sys.exit(1)
    out = out.replace(old, new)

# 霧の色・距離(赤い回廊=暗い霧 / 中庭=明るい霧)
rep("const FOGC=[[226,222,214],[200,184,190],[6,16,18],[240,236,228],[150,150,148]].flatMap(a=>a.map(v=>v/255)),FOGD=[18,15,9,26,15];",
    "const FOGC=[[18,11,9],[18,11,9],[18,11,9],[255,246,222],[18,11,9]].flatMap(a=>a.map(v=>v/255)),FOGD=[9,9,9,26,9];")
# 床
i0 = out.index("const P_FLOOR=prog(")
i1 = out.index("const P_SKY=prog(")
FLOOR = r'''const P_FLOOR=prog(H3+`in vec3 aPos;uniform mat4 uVP;out vec3 vW;void main(){vW=aPos;gl_Position=uVP*vec4(aPos,1.);}`,
H3+`in vec3 vW;uniform sampler2D uZone;`+FOGU+`out vec4 o;
float h1(float n){return fract(sin(n*12.9898)*43758.5453);}
float ln(float v,float th){float w=max(fwidth(v),1e-4);return 1.-smoothstep(th,th+w,fract(v));}
void main(){float fx=vW.x,fy=vW.z;float zv=texture(uZone,vec2(fx/17.,fy/17.)).r*255.;int zi=int(zv/40.+.5);
 vec3 col;
 if(zi==3){vec2 q=vec2(fx,fy)*1.3;float k=h1(floor(q.x)+floor(q.y)*31.);col=mix(vec3(233.,220.,180.),vec3(250.,240.,206.),k);col=mix(col,vec3(196.,180.,140.),max(ln(q.x,.03),ln(q.y,.03))*.55);} // 中庭: 日の当たる石の床
 else{float t=floor(fx*3.),r=h1(t)*18.;col=vec3(98.+r,68.+r*.7,42.+r*.5);col=mix(col,vec3(40.,24.,14.),ln(fx*3.,.05)*.7);col=mix(col,vec3(70.,46.,28.),ln(fy*.9+h1(t)*3.,.015)*.6);} // 赤い回廊: 暗い木の床
 col/=255.;float d=distance(uEye,vW);o=vec4(mix(col,uFogC[zi],min(.9,d/uFogD[zi])),1.);}`);
'''
out = out[:i0] + FLOOR + out[i1:]
# 空: 中庭の吹き抜けから見える空(回廊は天井で隠す)
rep("const TOP=vec3[5](vec3(214.,210.,200.),vec3(176.,160.,168.),vec3(3.,8.,10.),vec3(250.,248.,240.),vec3(120.,120.,118.));",
    "const TOP=vec3[5](vec3(58.,42.,32.),vec3(58.,42.,32.),vec3(58.,42.,32.),vec3(143.,192.,232.),vec3(58.,42.,32.));") if False else None
out = out.replace("vec3(250.,248.,240.),vec3(120.,120.,118.));", "vec3(143.,192.,232.),vec3(58.,42.,32.));")
out = out.replace("vec3(255.,252.,246.),vec3(168.,168.,164.));", "vec3(253.,246.,224.),vec3(18.,11.,9.));")
# グロー(色指定つき)・天井・板
rep("in vec2 vUv;out vec4 o;void main(){float r=length(vUv*2.-1.);", "in vec2 vUv;uniform vec3 uTint;out vec4 o;void main(){float r=length(vUv*2.-1.);")
rep("o=vec4(vec3(1.,.9,.62)*a,a);}`);", "o=vec4(uTint*a,a);}`);")
rep("/* ---------- 世界(壁の面・床)を GPU の頂点にする。マップが変わらない限り 1 回だけ ---------- */",
r'''const P_CEIL=prog(H3+`in vec3 aPos;uniform mat4 uVP;out vec3 vW;void main(){vW=aPos;gl_Position=uVP*vec4(aPos,1.);}`,
H3+`in vec3 vW;uniform sampler2D uZone;`+FOGU+`out vec4 o;void main(){float zv=texture(uZone,vec2(vW.x/17.,vW.z/17.)).r*255.;if(int(zv/40.+.5)==3)discard;float d=distance(uEye,vW);o=vec4(mix(vec3(58.,42.,32.)/255.,uFogC[0],min(.92,d/9.)),1.);}`);
const P_QUAD=prog(H3+`in vec3 aPos;in vec2 aUv;uniform mat4 uVP;out vec2 vUv;void main(){vUv=aUv;gl_Position=uVP*vec4(aPos,1.);}`,
H3+`in vec2 vUv;uniform sampler2D uTex;uniform float uMode;uniform vec3 uCol;out vec4 o;void main(){o=uMode>.5?vec4(texture(uTex,vUv).rgb,1.):vec4(uCol,1.);}`);
/* ---------- 世界(壁の面・床)を GPU の頂点にする。マップが変わらない限り 1 回だけ ---------- */''')
rep("ZI[ZG[y][x]],tl.niche?1:0", "ZI[zoneOf[y+dy][x+dx]||'A'],tl.niche?1:0")
rep("const GLOWVBO=gl.createBuffer();", "const GLOWVBO=gl.createBuffer();const CEILVBO=gl.createBuffer();gl.bindBuffer(gl.ARRAY_BUFFER,CEILVBO);gl.bufferData(gl.ARRAY_BUFFER,new Float32Array([0,WH,0,MW,WH,0,MW,WH,MH,0,WH,0,MW,WH,MH,0,WH,MH]),gl.STATIC_DRAW);\nconst QVBO=gl.createBuffer();")
rep("gl.uniform1i(P_FLOOR.u('uZone'),1);gl.drawArrays(gl.TRIANGLES,0,6);",
    "gl.uniform1i(P_FLOOR.u('uZone'),1);gl.drawArrays(gl.TRIANGLES,0,6);\n useP(P_CEIL);gl.bindBuffer(gl.ARRAY_BUFFER,CEILVBO);attr(P_CEIL,'aPos',3,3,0);gl.uniformMatrix4fv(P_CEIL.u('uVP'),false,vp);fogU(P_CEIL,now,sweep,eye);gl.uniform1i(P_CEIL.u('uZone'),1);gl.drawArrays(gl.TRIANGLES,0,6);")
rep("gl.depthMask(true);gl.disable(gl.BLEND);}\n", "gl.depthMask(true);gl.disable(gl.BLEND);drawCrt(now,vp,eye);}\n")
rep("{F,R,U,ty},zn);", "{F,R,U,ty},3);")
rep("const z=ZG[Math.floor(py)][Math.floor(px)],zn=ZI[z],sweep=now*.0006;", "const z=ZG[Math.floor(py)][Math.floor(px)],zn=ZI[z],sweep=now*.0006;el('beams').style.opacity=z==='D'?1:0;")

# 始まりの位置(旧版と同じ)
rep("let px=15.5,py=25.5,pa=-Math.PI/2;", "let px=1.5,py=1.5,pa=g[1][2]?Math.PI/2:0;")
rep("/*END*/", "") if False else None

# 当たり判定(ブラウン管は通り抜けない)
rep("for(const c of cloths)if(Math.hypot(x-c.cx,y-c.cy)<.5)return false;return true;};", "for(const c of cloths)if(Math.hypot(x-c.cx,y-c.cy)<.5)return false;if(Math.hypot(x-CRT.x,y-CRT.y)<.6)return false;return true;};")
rep("for(const c of cloths){const dx=px-c.cx,dy=py-c.cy,d=Math.hypot(dx,dy);if(d<.5&&d>1e-6){px=c.cx+dx/d*.5;py=c.cy+dy/d*.5;}}",
    "for(const c of cloths){const dx=px-c.cx,dy=py-c.cy,d=Math.hypot(dx,dy);if(d<.5&&d>1e-6){px=c.cx+dx/d*.5;py=c.cy+dy/d*.5;}}\n  {const dx=px-CRT.x,dy=py-CRT.y,d=Math.hypot(dx,dy);if(d<.45&&d>1e-6){px=CRT.x+dx/d*.45;py=CRT.y+dy/d*.45;}}")
# 画面の中心に見える作品に、ブラウン管も含める
rep(" return res;}\nfunction render(now){",
    " {const vx=CRT.x-px,vy=CRT.y-py,t=vx*rx+vy*ry,side=vx*ry-vy*rx;if(t>.15&&t<perp&&Math.abs(side)<=CRT.HALF&&crtShots.length){res={src:crtShots[crtAt].src,perp:t};}}\n return res;}\nfunction render(now){")

# ZT / CAP
j0 = out.index("const ZT={"); j1 = out.index("const stand=")
out = out[:j0] + r'''const ZT={
 A:['赤い回廊 — 撮った順の迷宮','曲がるたびに、次の作品に出会う。壁には、撮った順に掛かっている。'],
 D:['中庭 — 光の差す吹き抜け','中央のブラウン管が、いつも見る人の方を向いて、ちがう像を映している。']};
const CAP={A:'赤い壁に、白い石の柱と金の回り縁。作品は掘った順に掛かっている。',D:'空が見える。ブラウン管の前では、近づくほど雑音が大きくなる。'};
''' + out[j1:]

# ミニマップ
rep("const MS=7,spots=[];", "const MS=13,spots=[];")
rep("zn:ZG[my][mx]})", "zn:ZG[my+dy][mx+dx]})")
rep("const ZC={A:'#d9534a',B:'#c88a98',C:'#e8c040',D:'#ffffff',F:'#999999'};", "const ZC={A:'#e6c766',B:'#e6c766',C:'#e6c766',D:'#ffffff',F:'#e6c766'};")
rep("{A:'#a39a84',B:'#9c7e86',C:'#2e5052',D:'#b8b4a8',F:'#7a7872'}", "{A:'#7a3a30',B:'#7a3a30',C:'#7a3a30',D:'#cfc6a8',F:'#7a3a30'}")
rep("m.fillStyle='#fff';m.beginPath();m.arc(px*MS,py*MS,3.4,0,TAU);m.fill();", "m.fillStyle='#bfe6ff';m.fillRect(CRT.x*MS-3,CRT.y*MS-2,6,4);m.fillStyle='#ff6b57';m.beginPath();m.arc(px*MS,py*MS,3.4,0,TAU);m.fill();")
rep("m.strokeStyle='#fff';m.lineWidth=1.5;m.beginPath();m.moveTo(px*MS,py*MS)", "m.strokeStyle='#ff6b57';m.lineWidth=1.5;m.beginPath();m.moveTo(px*MS,py*MS)")

# 中庭の光の筋(CSS)
rep('<div id="lb">', '<div id="beams"><i></i><i></i><i></i></div>\n<div id="lb">')
rep("#cross{", "#beams{position:fixed;inset:0;pointer-events:none;opacity:0;transition:opacity 1.2s;mix-blend-mode:screen}#beams i{position:absolute;top:0;height:100%;background:linear-gradient(rgba(255,236,180,.12),rgba(255,236,180,0))}#beams i:nth-child(1){left:12%;width:7%;clip-path:polygon(0 0,100% 0,420% 100%,260% 100%)}#beams i:nth-child(2){left:34%;width:12%;clip-path:polygon(0 0,100% 0,280% 100%,130% 100%)}#beams i:nth-child(3){left:70%;width:5%;clip-path:polygon(0 0,100% 0,600% 100%,380% 100%)}\n#cross{")

# ブラウン管(板・グロー・雑音)
CRTJS = r'''
/* ================= 中庭のブラウン管(いつも見る人の方を向く。写真が切り替わって映る) ================= */
const crtShots=SEQ.filter(s=>CRTWANT.includes(nameOf(s.src))).sort((a,b)=>CRTWANT.indexOf(nameOf(a.src))-CRTWANT.indexOf(nameOf(b.src))).map(s=>({src:s.src,image:IM[s.src]}));
const tube=mkC(640,360),tc=tube.getContext('2d'),grain=mkC(160,90),gg=grain.getContext('2d'),dots=gg.createImageData(160,90);
let crtAt=0;const TUBE_TEX=gl.createTexture();gl.bindTexture(gl.TEXTURE_2D,TUBE_TEX);
gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MIN_FILTER,gl.LINEAR);gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MAG_FILTER,gl.LINEAR);gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_WRAP_S,gl.CLAMP_TO_EDGE);gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_WRAP_T,gl.CLAMP_TO_EDGE);
function composeTube(now,near){
 crtAt=Math.floor(now/CRT.SEC)%Math.max(1,crtShots.length);const a=crtShots[crtAt],sw=now%CRT.SEC<260,t=tc;
 t.fillStyle='#05080a';t.fillRect(0,0,640,360);
 if(a&&a.image){const k=Math.min(640/a.image.width,360/a.image.height)*(1+.05*(now%CRT.SEC)/CRT.SEC),w=a.image.width*k,h=a.image.height*k;t.drawImage(a.image,320-w/2+(sw?Math.random()*40-20:0),180-h/2,w,h);}
 for(let i=0;i<dots.data.length;i+=4){const v=Math.random()*255;dots.data[i]=dots.data[i+1]=dots.data[i+2]=v;dots.data[i+3]=255;}
 gg.putImageData(dots,0,0);t.globalAlpha=sw?.75:.06+.3*near;t.drawImage(grain,0,0,640,360);t.globalAlpha=1;
 t.fillStyle='#0004';for(let y=0;y<360;y+=4)t.fillRect(0,y,640,2);
 t.fillStyle='#bfe6ff22';t.fillRect(0,(now/9)%420-60,640,40);}
function drawCrt(now,vp,eye){
 if(!crtShots.length)return;
 const vx=px-CRT.x,vy=py-CRT.y,d=Math.hypot(vx,vy)||.01;if(d>16)return;
 if(((CRT.x-px)*Math.cos(pa)+(CRT.y-py)*Math.sin(pa))/d<-.25)return; // 背中側は描かない
 const ux=vx/d,uy=vy/d,Rx=uy,Rz=-ux,near=Math.max(0,1-d/3);
 composeTube(now,near);gl.bindTexture(gl.TEXTURE_2D,TUBE_TEX);gl.pixelStorei(gl.UNPACK_FLIP_Y_WEBGL,false);gl.texImage2D(gl.TEXTURE_2D,0,gl.RGBA,gl.RGBA,gl.UNSIGNED_BYTE,tube);
 const H=CRT.HALF,quad=(w0,w1,y0,y1,off)=>{const ox=ux*off,oz=uy*off,P=(w,y,u,v)=>[CRT.x+Rx*w+ox,y,CRT.y+Rz*w+oz,u,v];
  return[...P(w0,y1,0,0),...P(w1,y1,1,0),...P(w1,y0,1,1),...P(w0,y1,0,0),...P(w1,y0,1,1),...P(w0,y0,0,1)];};
 gl.enable(gl.DEPTH_TEST);useP(P_QUAD);gl.bindBuffer(gl.ARRAY_BUFFER,QVBO);attr(P_QUAD,'aPos',3,5,0);attr(P_QUAD,'aUv',2,5,3);gl.uniformMatrix4fv(P_QUAD.u('uVP'),false,vp);
 const draw=(arr,mode)=>{gl.bufferData(gl.ARRAY_BUFFER,new Float32Array(arr),gl.DYNAMIC_DRAW);gl.uniform1f(P_QUAD.u('uMode'),mode);gl.drawArrays(gl.TRIANGLES,0,6);};
 gl.uniform3f(P_QUAD.u('uCol'),.086,.094,.102);
 draw(quad(-H,H,.24-.025,.86+.025,0),0);draw(quad(-.033,.033,0,.24-.02,0),0); // 枠と脚
 gl.activeTexture(gl.TEXTURE0);gl.bindTexture(gl.TEXTURE_2D,TUBE_TEX);gl.uniform1i(P_QUAD.u('uTex'),0);draw(quad(-H*.95,H*.95,.24,.86,.004),1); // 画面
 // 青白いにじみ
 gl.enable(gl.BLEND);gl.blendFunc(gl.ONE,gl.ONE);gl.depthMask(false);useP(P_GLOW);gl.bindBuffer(gl.ARRAY_BUFFER,QVBO);attr(P_GLOW,'aPos',3,5,0);attr(P_GLOW,'aUv',2,5,3);gl.uniformMatrix4fv(P_GLOW.u('uVP'),false,vp);
 const k=(.28+.14*near+.03*Math.random());gl.uniform3f(P_GLOW.u('uTint'),.59*k,.82*k,1.*k);
 gl.bufferData(gl.ARRAY_BUFFER,new Float32Array(quad(-1.3,1.3,.55-1.3,.55+1.3,.012)),gl.DYNAMIC_DRAW);gl.drawArrays(gl.TRIANGLES,0,6);
 gl.depthMask(true);gl.disable(gl.BLEND);}
// ブラウン管の雑音(合成)。近いほど大きく、壁の向こうではこもる
let hum=null,humTick=0;
function humUpdate(){if(++humTick%5)return;const A=AU.A;if(!A||A.state!=='running')return;
 if(!hum){const out=A.createGain();out.gain.value=0;out.connect(AU.master||A.destination);
  const buf=A.createBuffer(1,A.sampleRate*2,A.sampleRate),da=buf.getChannelData(0);for(let i=0;i<da.length;i++)da[i]=(Math.random()*2-1)*(Math.random()<.002?3:1)*.5;
  const hiss=A.createBufferSource(),high=A.createBiquadFilter(),low=A.createOscillator(),soft=A.createBiquadFilter(),q=A.createGain();
  hiss.buffer=buf;hiss.loop=true;high.type='highpass';high.frequency.value=1800;hiss.connect(high).connect(out);
  low.type='sawtooth';low.frequency.value=60;soft.type='lowpass';soft.frequency.value=300;q.gain.value=.8;low.connect(soft).connect(q).connect(out);hiss.start();low.start();hum={g:out};}
 const vx=CRT.x-px,vy=CRT.y-py,d=Math.hypot(vx,vy);let behind=false;
 for(let s=.3;s<d-.3&&!behind;s+=.25)if(wallAt(Math.floor(px+vx/d*s),Math.floor(py+vy/d*s)))behind=true;
 const gain=(!AU.on||el('lb').classList.contains('on'))?0:.14*Math.max(0,1-d/3.5)**2*(behind?.2:1);
 hum.g.gain.setTargetAtTime(gain,A.currentTime,.1);}
'''
rep("/* ================= 歩く・描く ================= */", CRTJS + "\n/* ================= 歩く・描く ================= */")
rep("step(dt);render(now);requestAnimationFrame(loop);}", "step(dt);render(now);humUpdate();requestAnimationFrame(loop);}")
# 表題
rep("<title>迷宮 — Linder: Goddess of the Mind</title>", "<title>迷宮(赤) — Linder: Goddess of the Mind</title>")

# このリンダー展の元写真は 写真/ にある(他の展は展覧会フォルダ直下)。拡大・高画質化はそこから読む
out = out.replace("replace('縮小/','')", "replace('縮小/','写真/')")
(ALB / '迷宮_赤.html').write_text(out, encoding='utf-8')
print(len(out), 'bytes')
