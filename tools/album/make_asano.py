# 「Summer Show 2026 浅野真一 2018-2026」(Nii Fine Arts, 大阪)の迷宮を作る。リンダーの WebGL 土台を写し、【この展覧会】の節・床・天井・光・奥の部屋を置き換える。
# 間取り・素材は他の展覧会から写さない。異変は 1 つだけ(奥の暗い部屋の模型。中身は 隠し要素.md)。アルゴリズムの異変(anomaly.js)は載せない。
import json, pathlib, re, sys
from PIL import Image, ImageOps

ALB = pathlib.Path('D:/Constellation_Album/2026')
SRC = ALB / '04-23_Linder Sterling' / '迷宮.html'
DST = ALB / 'Summer Show 2026 「浅野真一 2018-2026」'
if not (DST / '情報.json').exists():
    sys.exit('情報.json がありません')

# 縮小版(1200px)
(DST / '縮小').mkdir(exist_ok=True)
for f in sorted(DST.glob('IMG_*.jpg')):
    out = DST / '縮小' / f.name
    if not out.exists():
        with Image.open(f) as im:
            im = ImageOps.exif_transpose(im).convert('RGB')
            im.thumbnail((1200, 1200))
            im.save(out, quality=82)

def P(n): return f'縮小/IMG_{n}.jpg'
WORKS_N = ['8645', '8646', '8647', '8649', '8651', '8652', '8653', '8654', '8655', '8657', '8658', '8659']
BOARDS = ['8646(1)', '8648', '8650', '8661']
# 作品の部分(写真の割合 x0,y0,x1,y1)。写真には、壁と札も写っているので、作品だけを掛ける(目で見て決めた)
CROP = {'IMG_8645.jpg': [.065, .105, .955, .805], 'IMG_8646.jpg': [.055, .135, .955, .885], 'IMG_8647.jpg': [.06, .105, .91, .915],
        'IMG_8649.jpg': [.045, .095, .935, .90], 'IMG_8651.jpg': [.065, .225, .945, .755], 'IMG_8652.jpg': [.125, .065, .895, .875],
        'IMG_8653.jpg': [.16, .05, .90, .85], 'IMG_8654.jpg': [.17, .17, .80, .92], 'IMG_8655.jpg': [.10, .17, .80, .89],
        'IMG_8657.jpg': [.145, .05, .93, .81], 'IMG_8658.jpg': [.17, .085, .83, .785], 'IMG_8659.jpg': [.14, .03, .895, .815]}
D = {'items': [{'img': P(n), 'zone': 'A'} for n in WORKS_N]}
T = {}
for n in BOARDS:
    t = (DST / '読み取り' / f'IMG_{n}.txt').read_text(encoding='utf-8').strip()
    if n == '8661':
        t = '作家の言葉\n' + t
    T[P(n)] = t
T['note:venue'] = ('会場について(創作を含みます)\nこの展示室は、大阪・中津の長屋を改装したギャラリー Nii Fine Arts(キタの北ナガヤ)を手がかりに、想像でつくったものです。'
                   '実際の寸法・動線・作品の配置とは異なります。札の位置も、作品との対応が確かなもの(MS7 環状星雲のある静物)を除き、想像です。')
T['note:obs'] = ('観測の間(創作)\n会場にはない、小さな暗い部屋です。作家の言葉(宇宙の成り立ちや、存在の神秘へと飛んでいく)と、'
                 '作品の題(公転する部屋、天気輪、環状星雲)から、ふくらませました。')
SEQ = [{'src': P(n), 'kind': 'board', 't': ''} for n in BOARDS] + [{'src': P(n), 'kind': 'photo', 't': ''} for n in WORKS_N]
js = lambda o: json.dumps(o, ensure_ascii=False, separators=(',', ':')).replace('<', '\\u003c')

src = SRC.read_text(encoding='utf-8')
lines = src.split('\n')

def set_line(start, new):
    global lines
    idx = [i for i, l in enumerate(lines) if l.startswith(start)]
    assert len(idx) == 1, (start, len(idx))
    lines[idx[0]] = new

set_line('const D=', 'const D=' + js(D) + ';')
set_line('const T=', 'const T=' + js(T) + ';')
set_line('const SEQ=', 'const SEQ=' + js(SEQ) + ';')
out = '\n'.join(lines)

def rep(old, new, count=1):
    global out
    n = out.count(old)
    if n != count:
        print('PATCH FAIL', n, repr(old[:90])); sys.exit(1)
    out = out.replace(old, new)

def cut(a, b, new):
    global out
    assert out.count(a) == 1, ('cut', a, out.count(a))
    i, j = out.index(a), out.index(b)
    assert i < j, ('cut order', a, b)
    out = out[:i] + new + out[j:]

# ====================================================================== 【この展覧会】
SECTION = r'''/* ================= 【この展覧会】長屋の細長い展示室と、奥の暗い観測の間(創作) ================= */
const P=n=>'縮小/IMG_'+n+'.jpg';
const IM={};
const CROP=__CROP__;
await Promise.all(SEQ.map(async s=>{IM[s.src]=await loadImg(s.src);}));
const MW=30,MH=12;
const g=Array.from({length:MH},()=>Array(MW).fill(1));
const zoneOf=Array.from({length:MH},()=>Array(MW).fill(''));
const carve=(z,a,b,c,d)=>{for(let y=b;y<=d;y++)for(let x=a;x<=c;x++){g[y][x]=0;zoneOf[y][x]=z;}};
carve('A',2,4,21,5);          // 長屋の展示室(幅 2 マス、長さ 20 マス)
carve('B',22,5,22,5);         // 東の戸
carve('B',23,3,27,7);         // 観測の間(創作)
const ZG=Array.from({length:MH},(_,y)=>Array.from({length:MW},(_,x)=>zoneOf[y][x]));
{const q=[];for(let y=0;y<MH;y++)for(let x=0;x<MW;x++)if(ZG[y][x])q.push([x,y]);
 while(q.length){const[x,y]=q.shift();for(const[dx,dy]of[[1,0],[-1,0],[0,1],[0,-1],[1,1],[-1,-1],[1,-1],[-1,1]]){const X=x+dx,Y=y+dy;if(X>=0&&Y>=0&&X<MW&&Y<MH&&!ZG[Y][X]){ZG[Y][X]=ZG[y][x];q.push([X,Y]);}}}}
const LAMP={x:-99,y:-99};
const PED={x:25.5,y:5.5,r:.5,h:.16};                    // 観測の間の中央の台
const nameOf=s=>decodeURIComponent((s||'').split('/').pop());
const fit=a=>{let pw=.66,ph=pw/a;if(ph>.62){ph=.62;pw=ph*a;}return[pw,ph];};   // 作品の大きさ(壁 1 マスに対する割合)。額は付けない

/* ---------- 時間(ページを開いてから約 8 分で、朝 → 夕方)。URL の t=0〜1 は撮影用 ---------- */
const T0=performance.now(),DAYMS=480000,TOVR=(location.hash.match(/t=([\d.]+)/)||[])[1];
const WINX=[8.15,8.85,15.15,15.85];                      // 南の壁の格子窓 2 つ(マス 8 と 15 の中の、幅 .7)
const SUN={t:0,s:[0,.2,1],low:1,amb:[1,1,1],c:[1,1,1],k:1};
const sm=(a,b,x)=>{x=Math.max(0,Math.min(1,(x-a)/(b-a)));return x*x*(3-2*x);};
const SUNG=`uniform vec3 uSun,uAmb,uSunC;uniform vec4 uWin;uniform float uSunK;
float sunL(vec3 p){
 if(uSun.z<.02||p.z>5.9||p.x>22.)return 0.;
 float t=(6.-p.z)/uSun.z;float h=p.y+t*uSun.y,xx=p.x+t*uSun.x;
 float vy=smoothstep(.0,.03,min(h-.25,.8-h));
 float u1=(xx-uWin.x)/(uWin.y-uWin.x),u2=(xx-uWin.z)/(uWin.w-uWin.z);
 float m1=smoothstep(.0,.05,min(u1,1.-u1)),m2=smoothstep(.0,.05,min(u2,1.-u2));
 float u=m1>m2?u1:u2;float m=max(m1,m2);float v=(h-.25)/.55;
 float bars=smoothstep(.015,.04,abs(u-.5))*smoothstep(.015,.04,abs(v-.333))*smoothstep(.015,.04,abs(v-.667));
 return vy*m*bars;}
`;
function sunUpdate(now){
 const t=TOVR!==undefined?Math.max(0,Math.min(1,+TOVR)):Math.min(1,(now-T0)/DAYMS);
 const ed=6+22*Math.sin(Math.PI*t),e=ed*Math.PI/180,ph=(55-110*t)*Math.PI/180;   // 太陽の高さ(6〜28 度)と向き(東 → 西)
 SUN.t=t;SUN.s=[Math.cos(e)*Math.sin(ph),Math.sin(e),Math.cos(e)*Math.cos(ph)];SUN.low=Math.max(0,Math.min(1,(28-ed)/22));
 const lerp3=(a,b,k)=>a.map((v,i)=>v+(b[i]-v)*k);
 const a=t<.5?lerp3([.96,.99,1.06],[1,1,1],t*2):lerp3([1,1,1],[1.16,.88,.66],(t-.5)*2);   // 朝の白 → 夕方の橙
 const dk=1-.14*sm(.6,1,t);SUN.amb=a.map(v=>v*dk);
 SUN.c=lerp3([1,.98,.95],[1,.70,.40],sm(.4,1,t));SUN.k=.8+.3*Math.sin(Math.PI*t);
 FOGC[0]=Math.min(1,.84*SUN.amb[0]);FOGC[1]=Math.min(1,.82*SUN.amb[1]);FOGC[2]=Math.min(1,.78*SUN.amb[2]);}
function sunU(p){const s=SUN;gl.uniform3f(p.u('uSun'),s.s[0],s.s[1],s.s[2]);gl.uniform4f(p.u('uWin'),WINX[0],WINX[1],WINX[2],WINX[3]);
 gl.uniform3f(p.u('uAmb'),s.amb[0],s.amb[1],s.amb[2]);gl.uniform3f(p.u('uSunC'),s.c[0],s.c[1],s.c[2]);gl.uniform1f(p.u('uSunK'),s.k);}

/* ---------- タイル(壁の絵 1 面。256 単位の座標) ---------- */
function plaster(x,z){
 x.fillStyle=z==='B'?'#141a36':'#efede6';x.fillRect(0,0,256,256);
 const r=rng(z==='B'?7:11);
 if(z==='B'){for(let i=0;i<70;i++){x.fillStyle='#9fb4ee'+(r()<.5?'44':'88');x.fillRect(r()*256,r()*226,1,1);}}
 else{for(let i=0;i<260;i++){x.fillStyle=r()<.5?'#00000008':'#ffffff12';x.fillRect(r()*256,r()*256,2+r()*10,1+r()*4);}}
 x.fillStyle=z==='B'?'#0a0e22':'#cfc9ba';x.fillRect(0,236,256,20);                    // 幅木
 x.fillStyle=z==='B'?'#26305a':'#ffffff66';x.fillRect(0,234,256,2);}
function photoTile(src,h,z){
 const c=mkC(TS,TS),x=c.getContext('2d');x.scale(S,S);x.imageSmoothingQuality='high';plaster(x,'A');
 const im=IM[src],cr=CROP[nameOf(src)];
 if(im&&cr){const sx=cr[0]*im.width,sy=cr[1]*im.height,sw=(cr[2]-cr[0])*im.width,sh=(cr[3]-cr[1])*im.height,[pw,ph]=fit(sw/sh),w=pw*256,hh=ph*256,a=128-w/2,b=256*.46-hh/2;
  x.fillStyle='#00000030';x.fillRect(a-1.4,b-1.4,w+2.8,hh+2.8);x.drawImage(im,sx,sy,sw,sh,a,b,w,hh);}
 return{c,h:1,src,kind:'photo'};}
const PLATE=new Set([P('8646(1)'),P('8648'),P('8650')]);
function wrap(x,s,w){const o=[];let l='';for(const ch of s){if(x.measureText(l+ch).width>w){o.push(l);l=ch;}else l+=ch;}if(l)o.push(l);return o;}
function boardTile(src){      // 札(小さい)・作家の言葉(大きい)・断り書き
 const c=mkC(TS,TS),x=c.getContext('2d');x.scale(S,S);const zb=src==='note:obs';plaster(x,zb?'B':'A');
 const plate=PLATE.has(src),pw=plate?.62:.66,ph=plate?.34:.62,w=pw*256,h=ph*256,a=128-w/2,b=256*.46-h/2;
 x.shadowColor='#0004';x.shadowBlur=6*S;x.shadowOffsetY=2*S;x.fillStyle='#fdfcf8';x.fillRect(a,b,w,h);x.shadowColor='transparent';
 x.strokeStyle='#8a8578';x.lineWidth=.8;x.strokeRect(a+.4,b+.4,w-.8,h-.8);
 const ls=(T[src]||'').trim().split('\n').filter(Boolean),F='"Yu Gothic","Hiragino Sans",sans-serif';
 x.fillStyle='#1c1c1c';x.textBaseline='top';let y=b+8;const L=a+8,W=w-16;
 const head=ls[0]&&ls[0].length<=40?ls.shift():'';
 x.font='bold 11px '+F;if(head){for(const t of wrap(x,head,W)){x.fillText(t,L,y);y+=14;}y+=3;}
 const fs=plate?9:8,lh=plate?11:10;x.font=fs+'px '+F;let more=false;
 outer:for(const para of ls){for(const t of wrap(x,para,W)){if(y+lh>b+h-8){more=true;break outer;}x.fillText(t,L,y);y+=lh;}y+=2;}
 if(more){x.fillStyle='#888';x.font='7px '+F;x.fillText('…(Enter で全文)',L,b+h-10);}
 return{c,h:1,src,kind:'board'};}
function windowTile(){const c=mkC(TS,TS),x=c.getContext('2d');x.scale(S,S);plaster(x,'A');       // 長屋の格子窓
 const x0=.15*256,x1=.85*256,y0=(1-.8)*256,y1=(1-.25)*256;
 x.fillStyle='#d9d3c2';x.fillRect(x0-8,y1,x1-x0+16,6);x.fillStyle='#bdb6a3';x.fillRect(x0-8,y1+6,x1-x0+16,2);
 const gr=x.createLinearGradient(0,y0,0,y1);gr.addColorStop(0,'#fdfcf4');gr.addColorStop(1,'#f4efdf');x.fillStyle=gr;x.fillRect(x0,y0,x1-x0,y1-y0);
 const r=rng(33);for(let i=0;i<7;i++){x.fillStyle='#9db08a22';x.beginPath();x.ellipse(x0+r()*(x1-x0),y0+r()*(y1-y0)*.7,10+r()*18,6+r()*10,0,0,TAU);x.fill();}   // 外の木の影絵
 x.strokeStyle='#4f4032';x.lineWidth=3.4;x.strokeRect(x0,y0,x1-x0,y1-y0);x.lineWidth=2.2;
 x.beginPath();x.moveTo((x0+x1)/2,y0);x.lineTo((x0+x1)/2,y1);x.stroke();
 for(const k of[1/3,2/3]){x.beginPath();x.moveTo(x0,y0+(y1-y0)*k);x.lineTo(x1,y0+(y1-y0)*k);x.stroke();}
 x.lineWidth=.8;for(let i=1;i<10;i++){const xx=x0+(x1-x0)*i/10;if(Math.abs(xx-(x0+x1)/2)<4)continue;x.beginPath();x.moveTo(xx,y0);x.lineTo(xx,y1);x.stroke();}   // 細い縦の格子
 return{c,h:1};}
function doorTile(){const c=mkC(TS,TS),x=c.getContext('2d');x.scale(S,S);plaster(x,'B');                // 開け放った障子
 x.fillStyle='#e9e3cf';x.fillRect(60,16,136,218);x.strokeStyle='#6b5640';x.lineWidth=3;x.strokeRect(60,16,136,218);x.lineWidth=1.5;
 for(let i=1;i<4;i++){x.beginPath();x.moveTo(60+136*i/4,16);x.lineTo(60+136*i/4,234);x.stroke();}for(let j=1;j<6;j++){x.beginPath();x.moveTo(60,16+218*j/6);x.lineTo(196,16+218*j/6);x.stroke();}
 return{c,h:1};}
function chartTile(seed){const c=mkC(TS,TS),x=c.getContext('2d');x.scale(S,S);plaster(x,'B');const r=rng(seed),cx=128,cy=118,R=90;        // 星図(創作)
 x.fillStyle='#070b20';x.beginPath();x.arc(cx,cy,R+7,0,TAU);x.fill();x.strokeStyle='#6d89c9';x.lineWidth=.9;
 for(const k of[.33,.66,1]){x.beginPath();x.arc(cx,cy,R*k,0,TAU);x.stroke();}
 for(let i=0;i<24;i++){const a=i*TAU/24;x.globalAlpha=i%2?.3:.65;x.beginPath();x.moveTo(cx,cy);x.lineTo(cx+Math.cos(a)*R,cy+Math.sin(a)*R);x.stroke();}x.globalAlpha=1;
 const st=[];for(let i=0;i<110;i++){const a=r()*TAU,d=Math.sqrt(r())*R*.96;st.push([cx+Math.cos(a)*d,cy+Math.sin(a)*d,.5+r()*1.5]);}
 x.fillStyle='#e2ebff';for(const s of st){x.beginPath();x.arc(s[0],s[1],s[2],0,TAU);x.fill();}
 x.strokeStyle='#a9c0f0';x.lineWidth=.9;for(let k=0;k<4;k++){let p=st[Math.floor(r()*st.length)];x.beginPath();x.moveTo(p[0],p[1]);for(let j=0;j<4;j++){let b=null,bd=1e9;for(const s of st){const d=Math.hypot(s[0]-p[0],s[1]-p[1]);if(d>6&&d<bd&&r()<.8){bd=d;b=s;}}if(!b)break;x.lineTo(b[0],b[1]);p=b;}x.stroke();}
 x.fillStyle='#8fa4d8';x.font='7px "Yu Gothic",sans-serif';x.fillText('星図(創作)',cx-18,cy+R+12);
 return{c,h:1};}
const plainTile=z=>{const c=mkC(TS,TS),x=c.getContext('2d');x.scale(S,S);plaster(x,z);return{c,h:1};};
const PLAIN={A:plainTile('A'),B:plainTile('B')};

/* ---------- 壁の割り当て(手で決めた。作品は壁に静かに掛ける) ---------- */
const DIRS=[['N',0,-1],['S',0,1],['W',-1,0],['E',1,0]];
const open=(x,y)=>x>=0&&y>=0&&x<MW&&y<MH&&!g[y][x];
const faceTile=new Map(),nicheCell=new Map(),cloths=[],extra=new Map();
const key=(x,y,f)=>x+','+y+','+f;
const WORKS=[];
const hang=(x,y,f,n)=>{const s=P(n),t=photoTile(s,1);faceTile.set(key(x,y,f),t);const im=IM[s],cr=CROP[nameOf(s)];WORKS.push({x,y,f,a:(cr[2]-cr[0])*im.width/((cr[3]-cr[1])*im.height)});};
const note=(x,y,f,n)=>faceTile.set(key(x,y,f),boardTile(n));
// 北の壁(南向きの面)
hang(3,3,'S','8645');hang(6,3,'S','8646');note(7,3,'S',P('8646(1)'));hang(9,3,'S','8647');hang(12,3,'S','8649');hang(15,3,'S','8652');hang(18,3,'S','8651');note(20,3,'S',P('8648'));
// 南の壁(北向きの面)。窓は 8 と 15
hang(3,6,'N','8653');hang(5,6,'N','8654');hang(10,6,'N','8655');hang(12,6,'N','8657');hang(17,6,'N','8658');hang(19,6,'N','8659');note(21,6,'N',P('8650'));
// 西の壁(入口の背後): 作家の言葉と、断り書き
note(1,4,'E',P('8661'));note(1,5,'E','note:venue');
// 観測の間
note(28,5,'W','note:obs');
const WIN=windowTile();extra.set(key(8,6,'N'),WIN);extra.set(key(15,6,'N'),WIN);
{const dt=doorTile();extra.set(key(22,4,'S'),dt);extra.set(key(22,6,'N'),dt);}
for(const[x,y,f,sd]of[[24,2,'S',1],[26,2,'S',2],[24,8,'N',3],[26,8,'N',4],[28,4,'W',5],[28,6,'W',6],[22,3,'E',7],[22,7,'E',8],[23,2,'S',9],[27,8,'N',10]])extra.set(key(x,y,f),chartTile(sd));
function getTile(mx,my,f){
 const t=faceTile.get(key(mx,my,f));if(t)return t;
 const e=extra.get(key(mx,my,f));if(e)return e;
 const d=DIRS.find(o=>o[0]===f);return PLAIN[ZG[my+d[2]][mx+d[1]]]||PLAIN.A;}

'''
SECTION = SECTION.replace('__CROP__', js(CROP))
cut('/* ================= 【この展覧会】', '/* ================= 【汎用】WebGL2(GPU)の描画', SECTION)

# 霧・空
def set_out(start, new):
    global out
    ls = out.split('\n')
    idx = [i for i, l in enumerate(ls) if l.startswith(start)]
    assert len(idx) == 1, (start, len(idx))
    ls[idx[0]] = new
    out = '\n'.join(ls)
set_out('const FOGC=', "const FOGC=[[214,208,196],[9,12,30],[18,11,9],[255,246,222],[18,11,9]].flatMap(a=>a.map(v=>v/255)),FOGD=[34,9,9,26,9];")
set_out('const vec3 TOP[5]', "const vec3 TOP[5]=vec3[5](vec3(214.,208.,196.),vec3(4.,6.,20.),vec3(3.,8.,10.),vec3(143.,192.,232.),vec3(58.,42.,32.));")
set_out('const vec3 HOR[5]', "const vec3 HOR[5]=vec3[5](vec3(236.,230.,218.),vec3(12.,16.,44.),vec3(16.,30.,32.),vec3(253.,246.,224.),vec3(18.,11.,9.));")

# ====================================================================== シェーダー(壁・床・天井)
WALL = r'''const P_WALL=prog(H3+`in vec3 aPos;in vec2 aUv;in vec3 aEx;uniform mat4 uVP;out vec2 vUv;out vec3 vW;out vec3 vEx;
void main(){vUv=aUv;vW=aPos;vEx=aEx;gl_Position=uVP*vec4(aPos,1.);}`,
H3+`in vec2 vUv;in vec3 vW;in vec3 vEx;uniform sampler2D uTex;uniform float uGhost;uniform vec2 uLamp;`+FOGU+SUNG+`out vec4 o;
void main(){vec2 uv=vUv;if(uGhost>.5)uv.x+=.012*sin(uTime*.0006+vW.x+vW.z);
 vec4 c=texture(uTex,uv);int zi=int(vEx.x+.5);float d=distance(uEye,vW);
 float fa=vEx.y>.5?min(.35,d/40.):min(.9,d/uFogD[zi]);fa=clamp(fa+vEx.z,0.,1.);
 vec3 base=c.rgb;
 if(zi==0){base*=uAmb;if(abs(vW.z-4.)<.03){float L=sunL(vW);base+=base*uSunC*L*uSunK*.85+uSunC*L*uSunK*.07;}}   // 北の壁に落ちる、窓の光の四角
 vec3 col=mix(base,uFogC[zi],fa);
 o=vec4(col,uGhost>.5?.16:1.);}`);
'''
FLOOR = r'''const P_FLOOR=prog(H3+`in vec3 aPos;uniform mat4 uVP;out vec3 vW;void main(){vW=aPos;gl_Position=uVP*vec4(aPos,1.);}`,
H3+`in vec3 vW;uniform sampler2D uZone;`+FOGU+SUNG+`out vec4 o;
float h1(float n){return fract(sin(n*12.9898)*43758.5453);}
float ln(float v,float th){float w=max(fwidth(v),1e-4);return 1.-smoothstep(th,th+w,fract(v));}
void main(){float fx=vW.x,fy=vW.z;float zv=texture(uZone,vec2(fx/30.,fy/12.)).r*255.;int zi=int(zv/40.+.5);vec3 col;
 if(zi==0){ // 古い板張り(長手は東西)
  float pl=fy*5.5,pr=floor(pl),rn=h1(pr);float xs=fx*.55+rn*7.,pc=floor(xs),cn=h1(pr*31.+pc);
  col=mix(vec3(88.,64.,42.),vec3(132.,98.,64.),cn*.8+.2*rn);
  col*=.93+.1*sin(fy*95.+cn*20.+sin(fx*3.+rn*9.)*2.);
  col=mix(col,col*.32,max(ln(pl,.035),ln(xs,.012)));
  col*=1.-.14*exp(-pow((fy-5.)*2.2,2.));
  col*=uAmb*255./255.;
  float L=sunL(vec3(fx,0.,fy));col+=col*uSunC*L*uSunK*1.25+uSunC*55.*L*uSunK*.14;
 }else{ // 観測の間: 暗い板と、公転の軌道
  float pl=fy*4.,rn=h1(floor(pl));col=mix(vec3(22.,26.,42.),vec3(34.,38.,60.),rn);col*=1.-.5*ln(pl,.04);
  float rr=distance(vec2(fx,fy),vec2(25.5,5.5));float ring=0.;
  for(int i=0;i<5;i++){float r0=.72+.26*float(i);float w=fwidth(rr);ring=max(ring,1.-smoothstep(.003,.003+w*1.6,abs(rr-r0)));}
  col+=ring*vec3(70.,98.,160.)*.8+vec3(60.,46.,24.)*exp(-rr*rr*1.0);
  col*=mix(.45,1.,smoothstep(22.,23.,fx));}
 col/=255.;float d=distance(uEye,vW);o=vec4(mix(col,uFogC[zi],min(.9,d/uFogD[zi])),1.);}`);
'''
CEIL = r'''const P_CEIL=prog(H3+`in vec3 aPos;uniform mat4 uVP;out vec3 vW;void main(){vW=aPos;gl_Position=uVP*vec4(aPos,1.);}`,
H3+`in vec3 vW;uniform sampler2D uZone;`+FOGU+SUNG+`out vec4 o;
float h1(vec2 p){return fract(sin(dot(p,vec2(12.9898,78.233)))*43758.5453);}
void main(){float zv=texture(uZone,vec2(vW.x/30.,vW.z/12.)).r*255.;int zi=int(zv/40.+.5);float d=distance(uEye,vW);
 if(zi==1){ // 夜空の天井: 星と、ゆっくり回る星図の円
  vec2 p=vW.xz-vec2(25.5,5.5);float r=length(p),an=atan(p.y,p.x)+uTime*.00005;
  vec3 col=mix(vec3(10.,15.,40.),vec3(3.,5.,16.),clamp(r/3.,0.,1.))/255.;
  vec2 gq=floor(vW.xz*13.);float hs=h1(gq);
  if(hs>.88){vec2 f=fract(vW.xz*13.)-vec2(h1(gq+3.),h1(gq+5.))*.6-.2;float sz=.06+.1*h1(gq+7.);float tw=.65+.35*sin(uTime*.002*(1.+hs*3.)+hs*40.);col+=vec3(.75,.85,1.)*smoothstep(sz,0.,length(f))*tw*(.5+hs*.6);}
  float w=fwidth(r)*1.5;float rl=0.;for(int i=0;i<3;i++){rl=max(rl,1.-smoothstep(.0,w+.01,abs(r-(.75+.7*float(i)))));}
  float ad=abs(fract(an/(6.2832/24.)+.5)-.5)*(6.2832/24.)*r;float sl=1.-smoothstep(.0,fwidth(ad)*1.5+.004,ad);
  col+=vec3(.26,.4,.68)*max(rl,sl*step(.45,r))*step(r,2.2)*.6;
  o=vec4(mix(col,uFogC[1],min(.92,d/9.)),1.);return;}
 float bm=smoothstep(.0,.05,abs(fract(vW.x*.5)-.5)-.44);   // 古い梁
 vec3 col=vec3(220.,214.,200.)/255.*uAmb*(1.-.12*bm);o=vec4(mix(col,uFogC[0],min(.92,d/34.)),1.);}`);
const P_BILL=prog(H3+`in vec3 aPos;in vec2 aUv;uniform mat4 uVP;out vec2 vUv;void main(){vUv=aUv;gl_Position=uVP*vec4(aPos,1.);}`,
H3+`in vec2 vUv;uniform sampler2D uTex;out vec4 o;void main(){vec4 c=texture(uTex,vUv);if(c.a<.35)discard;o=vec4(c.rgb,1.);}`);
const P_SHAD=prog(H3+`in vec3 aPos;in vec2 aUv;uniform mat4 uVP;out vec2 vUv;void main(){vUv=aUv;gl_Position=uVP*vec4(aPos,1.);}`,
H3+`in vec2 vUv;uniform vec2 uHalf,uShift;uniform float uFe,uA;out vec4 o;
float bx(vec2 p,vec2 h,float fe){return smoothstep(0.,fe,min(h.x-abs(p.x),h.y-abs(p.y)));}
void main(){float s=bx(vUv-uShift,uHalf,uFe);float p=bx(vUv,uHalf,.004);o=vec4(0.,0.,0.,uA*s*(1.-p));}`);
'''
cut('const P_WALL=prog(', 'const P_FLOOR=prog(', WALL)
cut('const P_FLOOR=prog(', 'const P_SKY=prog(', FLOOR)
cut('const P_CEIL=prog(', 'const P_QUAD=prog(', CEIL)

# ====================================================================== 作品の影・観測の間の模型・異変
MODEL = r'''/* ================= 作品の影(日の高さで長さが変わる)と、観測の間の模型(創作) ================= */
function drawShadows(now,vp,eye){
 const s=SUN.s,low=SUN.low,TH=.07*(1+.8*low);
 gl.enable(gl.DEPTH_TEST);useP(P_SHAD);gl.bindBuffer(gl.ARRAY_BUFFER,QVBO);attr(P_SHAD,'aPos',3,5,0);attr(P_SHAD,'aUv',2,5,3);gl.uniformMatrix4fv(P_SHAD.u('uVP'),false,vp);
 gl.enable(gl.BLEND);gl.blendFunc(gl.SRC_ALPHA,gl.ONE_MINUS_SRC_ALPHA);gl.depthMask(false);gl.enable(gl.POLYGON_OFFSET_FILL);gl.polygonOffset(-2,-2);
 for(const w of WORKS){const d=DIRS.find(o=>o[0]===w.f),nx=d[1],nz=d[2],Rx=nz,Rz=-nx,cx=w.x+.5+nx*.5,cz=w.y+.5+nz*.5;
  if(Math.hypot(cx-px,cz-py)>12)continue;
  const[pw,ph]=fit(w.a),sdn=s[0]*nx+s[2]*nz;let tan,ver,al;
  if(sdn>.12){tan=-TH*(s[0]*Rx+s[2]*Rz)/sdn;ver=-TH*s[1]/sdn;al=.16+.26*low;}else{tan=0;ver=-TH*.4;al=.12;}   // 窓の光が当たる北の壁は、日の向きで。南の壁は、やわらかく下へ
  const M=Math.abs(tan)+.07,hx=pw/2+M,hy=ph/2+M,yc=.54;
  const Q=(l,m)=>[cx+Rx*l+nx*.003,yc+m,cz+Rz*l+nz*.003,l,m];
  gl.bufferData(gl.ARRAY_BUFFER,new Float32Array([...Q(-hx,hy),...Q(hx,hy),...Q(hx,-hy),...Q(-hx,hy),...Q(hx,-hy),...Q(-hx,-hy)]),gl.DYNAMIC_DRAW);
  gl.uniform2f(P_SHAD.u('uHalf'),pw/2,ph/2);gl.uniform2f(P_SHAD.u('uShift'),tan,ver);gl.uniform1f(P_SHAD.u('uFe'),.02+.03*low);gl.uniform1f(P_SHAD.u('uA'),al);
  gl.drawArrays(gl.TRIANGLES,0,6);}
 gl.disable(gl.POLYGON_OFFSET_FILL);gl.depthMask(true);gl.disable(gl.BLEND);}

// 太陽系の模型。球は 5 つ(作品「木の板に球を並べた絵」の色)。軌道を円盤(いつもこちらを向く板)で近似する
const ORB=[{r:.72,w:.50,d:.10,c:[201,120,58],a:.6},{r:.98,w:.37,d:.20,c:[111,138,122],a:2.4},{r:1.24,w:-.29,d:.12,c:[224,176,48],a:4.1},{r:1.50,w:.22,d:.09,c:[40,100,80],a:1.2},{r:1.76,w:.16,d:.08,c:[238,236,226],a:5.3}];
const REV=2,BY=.30;
const orbPos=(i,tm)=>{const o=ORB[i],a=o.a+o.w*tm/1000;return{x:PED.x+Math.cos(a)*o.r,y:PED.y+Math.sin(a)*o.r};};
function ballTex(c3,rough){const c=mkC(128,128),x=c.getContext('2d');const rgb=k=>'rgb('+(Math.min(255,c3[0]*k)|0)+','+(Math.min(255,c3[1]*k)|0)+','+(Math.min(255,c3[2]*k)|0)+')';
 const gr=x.createRadialGradient(46,42,6,64,64,60);gr.addColorStop(0,rgb(1.45));gr.addColorStop(.45,rgb(1));gr.addColorStop(1,rgb(.38));
 x.fillStyle=gr;x.beginPath();x.arc(64,64,60,0,TAU);x.fill();
 if(rough){x.save();x.beginPath();x.arc(64,64,60,0,TAU);x.clip();const r=rng(5);for(let i=0;i<220;i++){x.fillStyle=r()<.5?'#00000014':'#ffffff10';x.fillRect(r()*128,r()*128,1+r()*5,1);}x.restore();}
 return c;}
const BT=ORB.map(o=>mkTex(ballTex(o.c,o.d>.15)));
const SUNT=mkTex((()=>{const c=mkC(128,128),x=c.getContext('2d'),gr=x.createRadialGradient(54,50,4,64,64,60);gr.addColorStop(0,'#fff7d8');gr.addColorStop(.5,'#ffd27a');gr.addColorStop(1,'#f09a3a');x.fillStyle=gr;x.beginPath();x.arc(64,64,60,0,TAU);x.fill();return c;})());
const HALOT=mkTex((()=>{const c=mkC(128,128),x=c.getContext('2d');x.strokeStyle='#fff2c8';x.lineWidth=7;x.beginPath();x.arc(64,64,56,0,TAU);x.stroke();return c;})());
let gazeT=0,foundObs=false;
function gsay(t,ms){if(window.GHOST_SAY){window.GHOST_SAY(t,ms);return;}const w=el('gsay');w.textContent=t;w.style.opacity=1;clearTimeout(gsay.t);gsay.t=setTimeout(()=>{w.style.opacity=0;},ms||9000);}
function onFoundObs(){foundObs=true;window.CUSTOM_FOUND=true;
 gsay('この球だけ、逆に回ってる。「公転する部屋」って、部屋ごと回ってるのかも。窓の光が動くのは、太陽が回るからだと思ってた。でも、見つめている私たちのほうが、ゆっくり回る部屋の中にいるだけなのかもしれないね。',16000);}
function gazeTick(tm,dt,pxx,pyy,paa){        // 球に近づいて(1.5 マス以内)、視線を向けて 2.5 秒見ると、見つけたことになる
 if(foundObs)return;
 const p=orbPos(REV,tm),dx=p.x-pxx,dy=p.y-pyy,d=Math.hypot(dx,dy);
 if(d<1.5&&d>.15){let da=Math.atan2(dy,dx)-paa;da=Math.atan2(Math.sin(da),Math.cos(da));if(Math.cos(da)>.82)gazeT+=dt;else gazeT=Math.max(0,gazeT-dt*.4);}
 else gazeT=Math.max(0,gazeT-dt*.4);
 if(gazeT>=2.5)onFoundObs();}
function drawModel(now,vp,eye){
 const dt=Math.min(.1,(now-(drawModel.t||now))/1000);drawModel.t=now;
 if(!document.hidden&&!el('lb').classList.contains('on'))gazeTick(now,dt,px,py,pa);
 const dx0=PED.x-px,dy0=PED.y-py,dd=Math.hypot(dx0,dy0)||.01;if(dd>26)return;
 if(dd>3&&(dx0*Math.cos(pa)+dy0*Math.sin(pa))/dd<-.3)return;
 gl.enable(gl.DEPTH_TEST);useP(P_QUAD);gl.bindBuffer(gl.ARRAY_BUFFER,QVBO);attr(P_QUAD,'aPos',3,5,0);attr(P_QUAD,'aUv',2,5,3);gl.uniformMatrix4fv(P_QUAD.u('uVP'),false,vp);
 const V=(x,y,z,u,v)=>[x,y,z,u,v],wq=(ax,az,bx,bz,y0,y1)=>[...V(ax,y1,az,0,0),...V(bx,y1,bz,1,0),...V(bx,y0,bz,1,1),...V(ax,y1,az,0,0),...V(bx,y0,bz,1,1),...V(ax,y0,az,0,1)];
 const draw=(arr,r,g2,b)=>{gl.bufferData(gl.ARRAY_BUFFER,new Float32Array(arr),gl.DYNAMIC_DRAW);gl.uniform1f(P_QUAD.u('uMode'),0);gl.uniform3f(P_QUAD.u('uCol'),r,g2,b);gl.drawArrays(gl.TRIANGLES,0,arr.length/5);};
 const N=12,PR=.38,h=PED.h;
 for(let i=0;i<N;i++){const a0=i/N*TAU,a1=(i+1)/N*TAU,sh=.75+.25*Math.cos((a0+a1)/2-2.),x0=PED.x+Math.cos(a0)*PR,z0=PED.y+Math.sin(a0)*PR,x1=PED.x+Math.cos(a1)*PR,z1=PED.y+Math.sin(a1)*PR;
  draw(wq(x0,z0,x1,z1,0,h),.34*sh,.28*sh,.22*sh);
  draw([...V(PED.x,h,PED.y,0,0),...V(x0,h,z0,0,0),...V(x1,h,z1,0,0)],.52,.44,.34);}
 draw(wq(PED.x-.03,PED.y,PED.x+.03,PED.y,h,.36),.6,.5,.3);draw(wq(PED.x,PED.y-.03,PED.x,PED.y+.03,h,.36),.6,.5,.3);
 // 球と、中央の太陽(いつもこちらを向く板)
 const ux0=px-PED.x,uz0=py-PED.y;
 useP(P_BILL);gl.bindBuffer(gl.ARRAY_BUFFER,QVBO);attr(P_BILL,'aPos',3,5,0);attr(P_BILL,'aUv',2,5,3);gl.uniformMatrix4fv(P_BILL.u('uVP'),false,vp);gl.activeTexture(gl.TEXTURE0);gl.uniform1i(P_BILL.u('uTex'),0);
 const spr=(tex,x,y,z,wd)=>{const vx=px-x,vz=py-z,d=Math.hypot(vx,vz)||.01,ux=vx/d,uz=vz/d,Rx=uz,Rz=-ux,W=wd/2;gl.bindTexture(gl.TEXTURE_2D,tex);
  const Q=(w,yy,u,v)=>[x+Rx*w+ux*.01,y+yy,z+Rz*w+uz*.01,u,v];
  gl.bufferData(gl.ARRAY_BUFFER,new Float32Array([...Q(-W,W,0,0),...Q(W,W,1,0),...Q(W,-W,1,1),...Q(-W,W,0,0),...Q(W,-W,1,1),...Q(-W,-W,0,1)]),gl.DYNAMIC_DRAW);gl.drawArrays(gl.TRIANGLES,0,6);};
 spr(SUNT,PED.x,.4,PED.y,.2);
 for(let i=0;i<ORB.length;i++){const p=orbPos(i,now);spr(BT[i],p.x,BY,p.y,ORB[i].d);if(foundObs&&i===REV)spr(HALOT,p.x,BY,p.y,ORB[i].d*1.9);}
 // 太陽のにじみ
 gl.enable(gl.BLEND);gl.blendFunc(gl.ONE,gl.ONE);gl.depthMask(false);useP(P_GLOW);gl.bindBuffer(gl.ARRAY_BUFFER,QVBO);attr(P_GLOW,'aPos',3,5,0);attr(P_GLOW,'aUv',2,5,3);gl.uniformMatrix4fv(P_GLOW.u('uVP'),false,vp);
 {const vx=px-PED.x,vz=py-PED.y,d=Math.hypot(vx,vz)||.01,ux=vx/d,uz=vz/d,Rx=uz,Rz=-ux,W=.75,k=.55+.05*Math.sin(now*.0013);gl.uniform3f(P_GLOW.u('uTint'),1.*k,.74*k,.36*k);
  const Q=(w,yy,u,v)=>[PED.x+Rx*w+ux*.02,.4+yy,PED.y+Rz*w+uz*.02,u,v];
  gl.bufferData(gl.ARRAY_BUFFER,new Float32Array([...Q(-W,W,0,0),...Q(W,W,1,0),...Q(W,-W,1,1),...Q(-W,W,0,0),...Q(W,-W,1,1),...Q(-W,-W,0,1)]),gl.DYNAMIC_DRAW);gl.drawArrays(gl.TRIANGLES,0,6);}
 gl.depthMask(true);gl.disable(gl.BLEND);}
// 模型をタップ/Enter(3.4 マス以内で、そちらを向いている時): 作品の題と作家の言葉から読む
function modelLook(){
 const dx=PED.x-px,dy=PED.y-py,d=Math.hypot(dx,dy);if(d>3.4||px<21.5)return false;
 let da=Math.atan2(dy,dx)-pa;da=Math.atan2(Math.sin(da),Math.cos(da));if(Math.cos(da)<.35)return false;
 const c=mkC(640,400),x=c.getContext('2d');x.fillStyle='#070b20';x.fillRect(0,0,640,400);
 const r=rng(3);for(let i=0;i<160;i++){x.fillStyle='rgba(200,220,255,'+(.3+r()*.6)+')';x.fillRect(r()*640,r()*400,1+r()*1.5,1+r()*1.5);}
 x.strokeStyle='#4a6aa8';x.lineWidth=1;for(let i=0;i<5;i++){x.beginPath();x.ellipse(320,230,70+i*52,16+i*13,0,0,TAU);x.stroke();}
 const sg=x.createRadialGradient(320,230,2,320,230,40);sg.addColorStop(0,'#fff7d8');sg.addColorStop(.5,'#ffd27a');sg.addColorStop(1,'#f0903a00');x.fillStyle=sg;x.beginPath();x.arc(320,230,40,0,TAU);x.fill();
 ORB.forEach((o,i)=>{const a=o.a,rx=70+i*52,ry=16+i*13;x.fillStyle='rgb('+o.c.join(',')+')';x.beginPath();x.arc(320+Math.cos(a)*rx,230+Math.sin(a)*ry,o.d*70,0,TAU);x.fill();});
 const lb=el('lb');lb.querySelector('img').src=c.toDataURL('image/png');lb.classList.add('txt');
 lb.querySelector('.tx').innerHTML='<small>観測の間の模型(創作。会場にはありません)</small>'+
  '作家の言葉は、窓から差す光を見つめるうちに、意識が「宇宙の成り立ちや、存在の神秘へと飛んでいく」と言う。それは「さながら、白昼の幻燈」。\n\n'+
  '題の一つは「公転する部屋」。机の上の小さな物(球、星図、望遠鏡、化石)が、ここでは、台の上の五つの球と、天井の星図の円になっている。\n\n'+
  '展示室の窓の光は、八分ほどで朝から夕方へ動いた。ここでは、動くのは球のほうだ。'+
  (foundObs?'\n\n<b>見つけたもの:</b> 球のうち、黄色の一つだけが、ほかと逆向きに回っている。\n展示室の光は、太陽が回るから動く。「公転する部屋」は、部屋ごと回っているのかもしれない。回っているのは、窓の外か、それとも、見つめている私たちの側か。作家の言葉のように、小さな物を見つめることが、そのまま、回転の側へ入ることになる。\n(論考の「見つめる時間」「スケールの飛躍」と結びつく読み)':'');
 lb.querySelector('p').textContent='クリックで閉じる';lb.classList.add('on');return true;}
function noteLook(src){const lb=el('lb');lb.querySelector('img').src=boardTile(src).c.toDataURL('image/png');lb.classList.add('txt');
 lb.querySelector('.tx').innerHTML='<small>創作(この空間の断り書き)</small>'+(T[src]||'').replace(/[&<]/g,c=>c==='&'?'&amp;':'&lt;');lb.querySelector('p').textContent='クリックで閉じる';lb.classList.add('on');}
// 論理の検査用(#…,sim=1 で、起動時に自動で走らせて結果を <html data-obs> に書く)
window.OBS={orb:ORB,pos:orbPos,get gaze(){return gazeT;},get found(){return foundObs;}};
if(/sim=1/.test(location.hash)){setTimeout(()=>{const res={};
 const run=(face,dur)=>{gazeT=0;foundObs=false;window.CUSTOM_FOUND=false;let tm=1000;const p0=orbPos(REV,tm),ang=Math.atan2(p0.y-PED.y,p0.x-PED.x),X=p0.x+Math.cos(ang)*.8,Y=p0.y+Math.sin(ang)*.8;
  for(let t=0;t<dur;t+=.05){tm+=50;const p=orbPos(REV,tm);const a=face?Math.atan2(p.y-Y,p.x-X):Math.atan2(p.y-Y,p.x-X)+Math.PI;gazeTick(tm,.05,X,Y,a);}return foundObs;};
 res.look3s=run(true,3);res.away10s=run(false,10);res.near2s=run(true,2);const wasFound=foundObs;
 const dirs=ORB.map((o,i)=>Math.sign(o.w));res.dirs=dirs.join(',');gazeT=0;foundObs=false;window.CUSTOM_FOUND=false;
 document.documentElement.dataset.obs=JSON.stringify(res);},400);}
'''
cut('/* ================= 中庭のブラウン管', '/* ================= 歩く・描く', MODEL)
rep("drawCrt(now,vp,eye);PROPS.draw(gl,now,vp,eye,fogOf);}", "drawShadows(now,vp,eye);drawModel(now,vp,eye);PROPS.draw(gl,now,vp,eye,fogOf);}")
rep("humUpdate();requestAnimationFrame(loop);", "requestAnimationFrame(loop);")
rep("el('beams').style.opacity=z==='D'?1:0;", "")
rep("fogU(P_FLOOR,now,sweep,eye);", "fogU(P_FLOOR,now,sweep,eye);sunU(P_FLOOR);")
rep("fogU(P_CEIL,now,sweep,eye);", "fogU(P_CEIL,now,sweep,eye);sunU(P_CEIL);")
rep("fogU(P_WALL,now,sweep,eye);", "fogU(P_WALL,now,sweep,eye);sunU(P_WALL);")
rep("drawWorld(now,sweep,VPm,eye,{F,R,U,ty},3);", "sunUpdate(now);drawWorld(now,sweep,VPm,eye,{F,R,U,ty},3);")

# 当たり判定: 台(円)。CRT の箇所を置き換える
rep("for(const c of cloths)if(Math.hypot(x-c.cx,y-c.cy)<.5)return false;if(Math.hypot(x-CRT.x,y-CRT.y)<.6)return false;return true;};",
    "for(const c of cloths)if(Math.hypot(x-c.cx,y-c.cy)<.5)return false;if(Math.hypot(x-PED.x,y-PED.y)<.62)return false;return true;};")
rep("{const dx=px-CRT.x,dy=py-CRT.y,d=Math.hypot(dx,dy);if(d<.45&&d>1e-6){px=CRT.x+dx/d*.45;py=CRT.y+dy/d*.45;}}",
    "{const dx=px-PED.x,dy=py-PED.y,d=Math.hypot(dx,dy);if(d<PED.r&&d>1e-6){px=PED.x+dx/d*PED.r;py=PED.y+dy/d*PED.r;}}")
ls = out.split('\n')
idx = [i for i, l in enumerate(ls) if 'const vx=CRT.x-px' in l]
assert len(idx) == 1
ls[idx[0]] = ' '
out = '\n'.join(ls)

rep("let px=1.5,py=1.5,pa=g[1][2]?Math.PI/2:0;", "let px=2.4,py=4.5,pa=0;")
cut('const ZT={', 'const stand=', r'''const ZT={
 A:['長屋の展示室(創作を含む)','窓から差す日の光が、床と壁を、ゆっくり滑っていく。'],
 B:['観測の間(創作)','会場にはない、小さな暗い部屋。天井の星図の下で、模型が回っている。']};
const CAP={A:'作品の前でEnter(拡大)。入口の背後(西の壁)に、作家の言葉がある。東のはしの戸の先は、創作の部屋。',B:'ここは会場にない部屋(創作)。台の模型の前でEnterすると、読める。'};
''')
rep("const MS=13,spots=[];", "const MS=8,spots=[];")
rep("const ZC={A:'#e6c766',B:'#e6c766',C:'#e6c766',D:'#ffffff',F:'#e6c766'};", "const ZC={A:'#d88a2a',B:'#9ec3ff',C:'#e6c766',D:'#ffffff',F:'#e6c766'};")
rep("{A:'#7a3a30',B:'#7a3a30',C:'#7a3a30',D:'#cfc6a8',F:'#7a3a30'}", "{A:'#6a6354',B:'#2c3860',C:'#7a3a30',D:'#cfc6a8',F:'#7a3a30'}")
rep("m.fillStyle='#bfe6ff';m.fillRect(CRT.x*MS-3,CRT.y*MS-2,6,4);", "m.fillStyle='#ffd27a';m.beginPath();m.arc(PED.x*MS,PED.y*MS,3,0,TAU);m.fill();for(const wx of[8.5,15.5]){m.fillStyle='#fff6cc';m.fillRect((wx-.35)*MS,6*MS-1,.7*MS,2);}")
rep("mkC(240,224)", "mkC(240,96)")
rep("m.fillRect(0,0,240,224)", "m.fillRect(0,0,240,96)")
rep("m.clearRect(0,0,240,224)", "m.clearRect(0,0,240,96)")
rep("*224/r.height/MS", "*96/r.height/MS", 2)
rep('<canvas class="hud" id="mini" width="240" height="224">', '<canvas class="hud" id="mini" width="240" height="96">')
rep("#mini{right:12px;top:40px;", "#mini{width:min(44vw,380px);right:12px;top:40px;")
rep("const f={A:700,B:1100,C:320,D:900,F:520}[z];", "const f={A:480,B:300,C:320,D:900,F:520}[z];")
rep('<div id="beams"><i></i><i></i><i></i></div>', '<div class="hud" id="gsay" style="left:50%;bottom:92px;transform:translateX(-50%);max-width:min(560px,86vw);background:#fffffffa;color:#222;font:16px/1.65 system-ui,sans-serif;padding:12px 18px;border-radius:16px;box-shadow:0 4px 22px #000a;opacity:0;transition:opacity .4s;z-index:62;text-align:center;text-shadow:none"></div>')
rep("<title>迷宮(赤) — Linder: Goddess of the Mind</title>", "<title>迷宮 — Summer Show 2026 浅野真一 2018-2026</title>")
out = re.sub(r'(<div class="hud" id="top"><a href="[^"]*">← 地図</a><b>)[^<]*(</b>)', r'\1Summer Show 2026 — 浅野真一 2018-2026\2', out, count=1)
rep('<script src="%E7%95%B0%E5%A4%89%E3%81%AE%E7%B4%A0.js"></script><script src="../../ghost/anomaly.js"></script>\n', '')
out = out.replace("'縮小/','写真/'", "'縮小/',''")           # 元の写真は、展覧会フォルダの直下にある
# タップした位置の先にある作品を開く(中央から外れた作品も)。断り書き・模型も読める
rep("function castCenter(){ // 画面の中心に見えている作品(Enter で拡大するため)\n const rx=Math.cos(pa),ry=Math.sin(pa);",
    "function castCenter(da){ // 画面の中心(da があれば、そこから横にずらした向き)に見えている作品\n da=da||0;const rx=Math.cos(pa+da),ry=Math.sin(pa+da);")
rep("function look(){if(el('lb').classList.contains('on')){el('lb').classList.remove('on');return;}\n center=castCenter();if(!center||!center.src||center.perp>4)return;",
    "function look(sx,sy){if(el('lb').classList.contains('on')){el('lb').classList.remove('on');return;}\n if(modelLook())return;\n center=castCenter(sx===undefined?0:Math.atan((2*sx/innerWidth-1)*PLANE));if(!center||!center.src||center.perp>4)return;if(center.src.startsWith('note:')){noteLook(center.src);return;}")
rep("if(drag&&drag.moved<6&&performance.now()-drag.t<400)look();", "if(drag&&drag.moved<6&&performance.now()-drag.t<400)look(e.clientX,e.clientY);")
rep("cv.addEventListener('pointerup',()=>{", "cv.addEventListener('pointerup',e=>{")
out = out.replace('・ 見る Enter/タップ</span>', '・ 見る Enter/タップ ・ 光は時間で動く</span>')
(DST / '迷宮.html').write_text(out, encoding='utf-8')
print(len(out), 'bytes')
