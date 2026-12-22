# 「笹本晃 ラボラトリー」(国立国際美術館, 大阪)の歩ける空間を作る。リンダーの WebGL 土台を写し、【この展覧会】の節・床・天井・光を置き換える。
# 平面は点対称(中心のまわりに 180 度回すと重なる)の「8 の字」。間取り・素材は他の展覧会から写さない。
# 異変は 1 つだけ(中身は 隠し要素.md)。アルゴリズムの異変(anomaly.js)は載せない。写真・読み取りはアルバム側だけに置き、git に入れない。
# 作り直しの順: make_sasamoto.py → quest_patch.py → props_patch.py → video_sound_patch.py(後の 3 つは展覧会フォルダ名を渡す)
import json, pathlib, re, sys
from PIL import Image, ImageOps

ALB = pathlib.Path('D:/Constellation_Album/2026')
SRC = ALB / '04-23_Linder Sterling' / '迷宮.html'
DST = ALB / '「笹本晃\u3000ラボラトリー」'
if not (DST / '情報.json').exists():
    sys.exit('情報.json がありません')

# 写真の番号 → 元のファイル名(拡張子つき)。番号は、名前順に並べた時の位置。68・69 は別の展覧会(浅野真一展)の写真なので使わない
STEMS = ['1789115182104-photo', '1789115837176-photo', '1789115866753-photo', '1789116023680-photo', '1789116155986-photo', '1789116215659-photo',
 '1789116298497-photo', '1789116353475-photo', '1789116424740-photo', '1789116457290-photo', '1789116519776-photo', '1789116547915-photo',
 '1789116731576-photo', '1789116751893-photo', '1789116781544-photo', '1789116812934-photo', '1789117186315-photo', '1789117227915-photo',
 '1789117262533-photo', '1789117317026-photo', '1789117389328-photo', '1789117545742-IMG_8670', '1789117742120-photo', '1789117944641-photo',
 '1789118039772-photo', '1789118071133-photo', '1789118116588-photo', '1789118167691-photo', '1789118209870-photo', '1789118246030-photo',
 '1789118293570-photo', '1789118374736-photo', '1789118411261-photo', '1789118454107-photo', '1789118491835-photo', '1789118524292-photo',
 '1789118574399-photo', '1789118606739-photo', '1789118624866-photo', '1789118670982-photo', '1789118750012-photo', '1789118791207-photo',
 '1789118811391-photo', '1789118891612-photo', '1789118944626-photo', '1789118964243-photo', '1789119151032-photo', '1789119440319-photo',
 '1789121108313-IMG_8680', '1789121123605-IMG_8676', '1789121139530-IMG_8674', '1789121947863-IMG_8682', '1789132170308-IMG_8662',
 '1789132417702-IMG_8671', '1789132474429-IMG_8672', '1789132523606-IMG_8683', '1789132532098-IMG_8684', '1789132538473-IMG_8685',
 '1789132544014-IMG_8686', '1789132549832-IMG_8687', '1789132666687-IMG_8669', '1789132684676-IMG_8668', '1789132707662-IMG_8667',
 '1789132723603-IMG_8666', '1789132738494-IMG_8664', '1789132767044-IMG_8665', '1789132776972-IMG_8663', 'IMG_5740', 'IMG_5743', 'IMG_5749',
 'IMG_5773', 'IMG_8673', 'IMG_8675', 'IMG_8678', 'IMG_8679', 'IMG_8681']
orig = {}
for f in DST.iterdir():
    if f.is_file() and f.suffix.lower() in ('.jpg', '.jpeg'):
        orig[f.stem] = f.name
(DST / '縮小').mkdir(exist_ok=True)
for st, name in orig.items():
    out = DST / '縮小' / (st + '.jpg')
    if not out.exists():
        with Image.open(DST / name) as im:
            im = ImageOps.exif_transpose(im).convert('RGB')
            im.thumbnail((1200, 1200))
            im.save(out, quality=82)

def P(n): return f'縮小/{STEMS[n]}.jpg'
BOARD_N = [73, 74]                        # 説明札の写真(文字は 読み取り から、描き文字の板にする)
ROOMS = {                                  # 部屋ごとの作品(番号)。壁の面の数に合わせて、まわりに等間隔で掛ける
    'hub':  [21, 22, 53, 54, 24, 28, 55, 56, 57, 58, 59, 43, 44],
    'N':    [3, 4, 5, 52, 40],
    'S':    [6, 7, 8, 9, 10, 11, 36, 67, 12, 13, 14],
    'W':    [1, 2, 19, 26, 27, 31, 32, 33, 34, 35, 37, 38, 61, 25],
    'E':    [15, 20, 60, 62, 63, 64, 65, 66, 39, 29, 30],
    'DK1':  [16, 17, 18, 23, 71, 75],
    'DK2':  [45, 48, 49, 50, 72, 73, 74],
}
SLIDE_N = {40: [40, 41, 42, 51, 70], 45: [45, 46, 47]}   # 映像スライド(点対称・ドゥー・ナット)。先頭の番号の面で、順に切り替わる
used = sorted({n for v in ROOMS.values() for n in v} | {n for v in SLIDE_N.values() for n in v} | {0})
assert sorted(used) == [n for n in range(len(STEMS)) if n not in (68, 69)], 'まだ置いていない写真があります'
RECT = {'hub': [9, 9, 15, 15], 'N': [3, 2, 12, 5], 'S': [12, 19, 21, 22], 'W': [2, 7, 4, 17], 'E': [20, 7, 22, 17], 'DK1': [6, 7, 8, 9], 'DK2': [16, 15, 18, 17]}
REG = [{'k': k, 'r': RECT[k], 'it': [(P(n) if n in BOARD_N else P(n)) for n in ROOMS[k]]} for k in ROOMS]

T = {}
for n in BOARD_N:
    t = (DST / '読み取り' / (STEMS[n] + '.txt')).read_text(encoding='utf-8').strip().split('\n', 1)[1].strip()
    T[P(n)] = t
T['note:venue'] = ('この空間について(創作です)\n国立国際美術館の「笹本晃 ラボラトリー」(2026年7月19日〜11月3日)を見た時の写真から、想像でつくった空間です。'
                   '実際の部屋の数・形・寸法・順路・作品の位置とは異なります。壁の色や床は、写真に写っていたもの(白い壁、暗い寄木の床、青い四角、黄緑の円形の絨毯など)を手がかりにしていますが、再現ではありません。')
T['note:plan'] = ('この平面について(創作です)\n平面は、中心の八角形の部屋をはさんで、180度回すと重なるようにつくりました(点対称)。'
                  'ビデオ作品の説明札に「点対称(舞台)」という題があったことから、思いついた形です。作家や会場の意図ではありません。')
SEQ = [{'src': P(n), 'kind': 'board', 't': ''} for n in BOARD_N] + [{'src': P(n), 'kind': 'photo', 't': ''} for n in used if n not in BOARD_N]
# 作品番号とキャプション(アルバム側の 作品一覧.json と sasamoto-works.json。文は git に入れない)
WL = json.loads((DST / '作品一覧.json').read_text(encoding='utf-8'))
TITLE = {str(w['no']): w['title'] for w in WL['works']}
TEXT = {str(w['no']): w['captions'] for w in WL['works']}
NUM = {p['f']: p['w'] for p in json.loads((DST / 'sasamoto-works.json').read_text(encoding='utf-8'))['photos']}
NUM.update({'IMG_5773.jpg': '21', 'IMG_8673.jpg': '18', 'IMG_8675.jpg': '49'})   # V1 に無い写真で、何の作品か分かるもの
DIRECT = {}
for c in json.loads((DST / 'sasamoto-captions.json').read_text(encoding='utf-8')):
    for f in c['photos']:
        DIRECT.setdefault(f, []).append(c['text'])
WK = {}
for n in used:
    if n in BOARD_N or STEMS[n] not in orig:
        continue
    f = orig[STEMS[n]]
    w = NUM.get(f, '')
    head = f'{w}　{TITLE[w]}' if w in TITLE else ('9–12　シュー・ライト・ボックス' if w == '9-12' else '')
    texts = list(TEXT.get(w, []))
    texts += [t for t in DIRECT.get(f, []) if t not in texts]
    if head or texts:
        WK[P(n)] = {'h': head, 't': '\n\n'.join(texts)}
SLIDES = {P(k): [P(n) for n in v] for k, v in SLIDE_N.items()}
D = {'items': [{'img': P(n), 'zone': 'A'} for n in used]}
ORIG = {P(n): orig[STEMS[n]] for n in used if STEMS[n] in orig}
js = lambda o: json.dumps(o, ensure_ascii=False, separators=(',', ':')).replace('<', '\\u003c')

src = SRC.read_text(encoding='utf-8')
lines = src.split('\n')

def set_line(start, new):
    global lines
    idx = [i for i, l in enumerate(lines) if l.startswith(start)]
    assert len(idx) == 1, (start, len(idx))
    lines[idx[0]] = new

set_line('const D=', 'const D=' + js(D) + ';')
set_line('const T=', 'window.ANOM_OFF=true;const T=' + js(T) + ';')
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

def set_out(start, new):
    global out
    ls = out.split('\n')
    idx = [i for i, l in enumerate(ls) if l.startswith(start)]
    assert len(idx) == 1, (start, len(idx))
    ls[idx[0]] = new
    out = '\n'.join(ls)

# ====================================================================== 【この展覧会】
SECTION = r'''/* ================= 【この展覧会】点対称の平面(創作) ================= */
const IM={};
const ORIG=__ORIG__,REG=__REG__,WK=__WK__,SLIDES=__SLIDES__;
await Promise.all(SEQ.map(async s=>{IM[s.src]=await loadImg(s.src);}));
const MW=25,MH=25,MZ=25;
const g=Array.from({length:MH},()=>Array(MW).fill(1));
const zoneOf=Array.from({length:MH},()=>Array(MW).fill(''));
const carve=(z,a,b,c,d)=>{for(let y=b;y<=d;y++)for(let x=a;x<=c;x++){g[y][x]=0;zoneOf[y][x]=z;}};
carve('C',9,9,15,15);                                  // 中央の八角形
for(const[x,y]of[[9,9],[10,9],[9,10],[15,9],[14,9],[15,10],[9,15],[10,15],[9,14],[15,15],[14,15],[15,14]]){g[y][x]=1;zoneOf[y][x]='';}
carve('A',3,2,12,5);carve('A',12,6,12,8);              // 北の部屋と、ハブへの通路
carve('D',12,19,21,22);carve('D',12,16,12,18);         // 南の部屋と、ハブへの通路
carve('F',5,12,8,12);carve('A',16,12,19,12);           // 西・東の通路
carve('F',2,7,4,17);carve('A',20,7,22,17);             // 西・東の長い部屋
carve('A',3,6,3,6);carve('D',21,18,21,18);             // 北の部屋と西の部屋、南の部屋と東の部屋をつなぐ口
carve('B',6,7,8,9);carve('B',7,6,7,6);                 // 暗い部屋 1
carve('B',16,15,18,17);carve('B',17,18,17,18);         // 暗い部屋 2
const ZG=Array.from({length:MH},(_,y)=>Array.from({length:MW},(_,x)=>zoneOf[y][x]));
{const q=[];for(let y=0;y<MH;y++)for(let x=0;x<MW;x++)if(ZG[y][x])q.push([x,y]);
 while(q.length){const[x,y]=q.shift();for(const[dx,dy]of[[1,0],[-1,0],[0,1],[0,-1],[1,1],[-1,-1],[1,-1],[-1,1]]){const X=x+dx,Y=y+dy;if(X>=0&&Y>=0&&X<MW&&Y<MH&&!ZG[Y][X]){ZG[Y][X]=ZG[y][x];q.push([X,Y]);}}}}
const LAMP={x:-99,y:-99};
const PED={x:-99,y:-99,r:.5};
const HC={x:12.5,y:12.5};
const nameOf=s=>decodeURIComponent((s||'').split('/').pop());
const fit=a=>{let pw=.66,ph=pw/a;if(ph>.62){ph=.62;pw=ph*a;}return[pw,ph];};   // 作品の大きさ(壁 1 マスに対する割合)。額は付けない
const BZ={};

/* ---------- タイル(壁の絵 1 面。256 単位の座標) ---------- */
const WALLC={A:['#eeece6','#cfcabd'],B:['#1b1e26','#0c0e14'],C:['#e9e2c8','#c9c1a2'],D:['#c9d2d8','#a9b4bc'],F:['#3a6f6c','#244a48']};
function plaster(x,z){
 const[a,b]=WALLC[z]||WALLC.A;x.fillStyle=a;x.fillRect(0,0,256,256);
 const r=rng(z.charCodeAt(0));
 for(let i=0;i<240;i++){x.fillStyle=r()<.5?'#00000008':'#ffffff12';x.fillRect(r()*256,r()*256,2+r()*10,1+r()*4);}
 if(z==='D'){x.fillStyle='#2f66c455';for(let k=0;k<4;k++)x.fillRect(14+k*62,198,34,34);}      // 低い所に、青い四角の帯
 if(z==='F'){const gr=x.createLinearGradient(0,0,0,256);gr.addColorStop(0,'#7fd9a622');gr.addColorStop(.3,'#7fd9a600');x.fillStyle=gr;x.fillRect(0,0,256,256);}
 x.fillStyle=b;x.fillRect(0,236,256,20);x.fillStyle='#ffffff30';x.fillRect(0,234,256,2);}
function screenTile(src,z,i){      // 映像スライドの 1 コマ(黒い画面と、下の点)
 const c=mkC(TS,TS),x=c.getContext('2d');x.scale(S,S);x.imageSmoothingQuality='high';plaster(x,z);
 const L=SLIDES[src],im=IM[L[i]],w=214,h=150,a=128-w/2,b=256*.46-h/2;
 x.shadowColor='#9fc6ff';x.shadowBlur=14*S;x.fillStyle='#000';x.fillRect(a-4,b-4,w+8,h+8);x.shadowColor='transparent';
 if(im){const k=Math.min(w/im.width,h/im.height),dw=im.width*k,dh=im.height*k;x.drawImage(im,128-dw/2,b+(h-dh)/2,dw,dh);}
 for(let j=0;j<L.length;j++){x.fillStyle=j===i?'#3a7bd5':'#8888';x.beginPath();x.arc(128+(j-(L.length-1)/2)*9,b+h+11,2,0,7);x.fill();}
 return c;}
function photoTile(src,h,z){
 z=z||'A';if(SLIDES[src])return{c:screenTile(src,z,0),h:1,src,kind:'photo',bg:z,slide:0};const c=mkC(TS,TS),x=c.getContext('2d');x.scale(S,S);x.imageSmoothingQuality='high';plaster(x,z);
 const im=IM[src];
 if(im){const[pw,ph]=fit(im.width/im.height),w=pw*256,hh=ph*256,a=128-w/2,b=256*.46-hh/2;
  if(z==='B'){x.shadowColor='#9fc6ff';x.shadowBlur=14;x.fillStyle='#000';x.fillRect(a,b,w,hh);x.shadowColor='transparent';}
  else{x.fillStyle='#00000030';x.fillRect(a-1.4,b-1.4,w+2.8,hh+2.8);}
  x.drawImage(im,0,0,im.width,im.height,a,b,w,hh);}
 return{c,h:1,src,kind:'photo',bg:z};}
function wrap(x,s,w){const o=[];let l='';for(const ch of s){if(x.measureText(l+ch).width>w){o.push(l);l=ch;}else l+=ch;}if(l)o.push(l);return o;}
function boardTile(src){      // 説明札・断り書き(描き文字)
 const z=BZ[src]||'A',c=mkC(TS,TS),x=c.getContext('2d');x.scale(S,S);plaster(x,z);
 const pw=.66,ph=.62,w=pw*256,h=ph*256,a=128-w/2,b=256*.46-h/2;
 x.shadowColor='#0004';x.shadowBlur=6*S;x.shadowOffsetY=2*S;x.fillStyle='#fdfcf8';x.fillRect(a,b,w,h);x.shadowColor='transparent';
 x.strokeStyle='#8a8578';x.lineWidth=.8;x.strokeRect(a+.4,b+.4,w-.8,h-.8);
 const ls=(T[src]||'').trim().split('\n').filter(Boolean),F='"Yu Gothic","Hiragino Sans",sans-serif';
 x.fillStyle='#1c1c1c';x.textBaseline='top';let y=b+8;const L=a+8,W=w-16;
 const head=ls[0]&&ls[0].length<=40?ls.shift():'';
 x.font='bold 11px '+F;if(head){for(const t of wrap(x,head,W)){x.fillText(t,L,y);y+=14;}y+=3;}
 x.font='8px '+F;let more=false;
 outer:for(const para of ls){for(const t of wrap(x,para,W)){if(y+10>b+h-8){more=true;break outer;}x.fillText(t,L,y);y+=10;}y+=2;}
 if(more){x.fillStyle='#888';x.font='7px '+F;x.fillText('…(Enter で全文)',L,b+h-10);}
 return{c,h:1,src,kind:'board'};}
const plainTile=z=>{const c=mkC(TS,TS),x=c.getContext('2d');x.scale(S,S);plaster(x,z);return{c,h:1};};
const PLAIN={A:plainTile('A'),B:plainTile('B'),C:plainTile('C'),D:plainTile('D'),F:plainTile('F')};

/* ---------- 壁の割り当て: 部屋ごとに、壁の面を perimeter の順に等間隔で選んで掛ける ---------- */
const DIRS=[['N',0,-1],['S',0,1],['W',-1,0],['E',1,0]];
const open=(x,y)=>x>=0&&y>=0&&x<MW&&y<MH&&!g[y][x];
const faceTile=new Map(),nicheCell=new Map(),cloths=[],extra=new Map();
const key=(x,y,f)=>x+','+y+','+f;
const put=(x,y,f,src,board)=>{const z=ZG[y+DIRS.find(o=>o[0]===f)[2]][x+DIRS.find(o=>o[0]===f)[1]];if(board)BZ[src]=z;faceTile.set(key(x,y,f),board?boardTile(src):photoTile(src,1,z));};
const RES=new Set([key(11,16,'N'),key(13,16,'N'),key(13,8,'S')]);
put(11,16,'N',P0,false);
put(13,16,'N','note:venue',true);
put(13,8,'S','note:plan',true);
function facesOf(r){const L=[],cx=(r[0]+r[2]+1)/2,cy=(r[1]+r[3]+1)/2;
 for(let y=r[1];y<=r[3];y++)for(let x=r[0];x<=r[2];x++){if(g[y][x])continue;
  for(const[f,dx,dy]of DIRS){const wx=x+dx,wy=y+dy;if(!(wx>=0&&wy>=0&&wx<MW&&wy<MH&&g[wy][wx]))continue;
   const back=DIRS.find(o=>o[1]===-dx&&o[2]===-dy)[0],k=key(wx,wy,back);if(RES.has(k)||faceTile.has(k))continue;
   L.push({x:wx,y:wy,f:back,a:(Math.atan2(wy+.5-cy,wx+.5-cx)+Math.PI*2.5)%(Math.PI*2)});}}
 return L.sort((p,q)=>p.a-q.a);}
for(const R of REG){const L=facesOf(R.r),n=R.it.length;
 R.it.forEach((s,i)=>{const f=L[Math.min(L.length-1,Math.floor((i+.5)*L.length/n))];const board=T[s]!==undefined;put(f.x,f.y,f.f,s,board);});}
function getTile(mx,my,f){
 const t=faceTile.get(key(mx,my,f));if(t)return t;
 const e=extra.get(key(mx,my,f));if(e)return e;
 const d=DIRS.find(o=>o[0]===f);return PLAIN[ZG[my+d[2]][mx+d[1]]]||PLAIN.A;}

'''
SECTION = SECTION.replace('__WK__', js(WK)).replace('__SLIDES__', js(SLIDES)).replace('__ORIG__', js(ORIG)).replace('__REG__', js(REG)).replace('P0', js(P(0)))
cut('/* ================= 【この展覧会】', '/* ================= 【汎用】WebGL2(GPU)の描画', SECTION)

set_out('const FOGC=', "const FOGC=[[232,230,222],[8,9,13],[230,222,196],[196,206,214],[26,64,64]].flatMap(a=>a.map(v=>v/255)),FOGD=[30,9,26,24,13];")
set_out('const vec3 TOP[5]', "const vec3 TOP[5]=vec3[5](vec3(232.,230.,222.),vec3(8.,9.,13.),vec3(230.,222.,196.),vec3(196.,206.,214.),vec3(26.,64.,64.));")
set_out('const vec3 HOR[5]', "const vec3 HOR[5]=vec3[5](vec3(240.,238.,230.),vec3(12.,14.,20.),vec3(236.,228.,204.),vec3(210.,218.,224.),vec3(34.,80.,78.));")

# ====================================================================== シェーダー(壁・床・天井)
WALL = r'''const P_WALL=prog(H3+`in vec3 aPos;in vec2 aUv;in vec3 aEx;uniform mat4 uVP;out vec2 vUv;out vec3 vW;out vec3 vEx;
void main(){vUv=aUv;vW=aPos;vEx=aEx;gl_Position=uVP*vec4(aPos,1.);}`,
H3+`in vec2 vUv;in vec3 vW;in vec3 vEx;uniform sampler2D uTex;uniform float uGhost;uniform vec2 uLamp;`+FOGU+`out vec4 o;
void main(){vec2 uv=vUv;if(uGhost>.5)uv.x+=.012*sin(uTime*.0006+vW.x+vW.z);
 vec4 c=texture(uTex,uv);int zi=int(vEx.x+.5);float d=distance(uEye,vW);
 float fa=vEx.y>.5?min(.35,d/40.):min(.9,d/uFogD[zi]);fa=clamp(fa+vEx.z,0.,1.);
 vec3 base=c.rgb;
 if(zi==1)base*=.94; else base*=mix(.74,1.06,clamp(vW.y,0.,1.));
 vec3 col=mix(base,uFogC[zi],fa);
 o=vec4(col,uGhost>.5?.16:1.);}`);
'''
FLOOR = r'''const P_FLOOR=prog(H3+`in vec3 aPos;uniform mat4 uVP;out vec3 vW;void main(){vW=aPos;gl_Position=uVP*vec4(aPos,1.);}`,
H3+`in vec3 vW;uniform sampler2D uZone;`+FOGU+`out vec4 o;
float h1(float n){return fract(sin(n*12.9898)*43758.5453);}
float h2(vec2 p){return fract(sin(dot(p,vec2(12.9898,78.233)))*43758.5453);}
void main(){float fx=vW.x,fy=vW.z;float zv=texture(uZone,vec2(fx/25.,fy/25.)).r*255.;int zi=int(zv/40.+.5);vec3 col;
 vec2 lp=fract(vec2(fx,fy)/3.)-.5;float pool=exp(-dot(lp,lp)*6.);
 if(zi==0){ // 暗い寄木(ブロック)
  vec2 p=vec2(fx,fy)*1.6,c=floor(p),f=fract(p);float s=mod(c.x+c.y,2.)<.5?f.y:f.x;float pl=floor(s*4.);float rn=h1(c.x*7.+c.y*13.+pl);
  col=mix(vec3(50.,37.,29.),vec3(88.,65.,49.),rn);
  float seam=1.-smoothstep(.0,.05,abs(fract(s*4.)-.0)<.5?min(fract(s*4.),1.-fract(s*4.)):0.);
  float edge=1.-smoothstep(.0,.035,min(min(f.x,1.-f.x),min(f.y,1.-f.y)));
  col*=1.-.45*max(seam*.5,edge);col*=.78+.55*pool;
  if(fx>19.&&fy>6.&&fy<18.)col=mix(col,col.bgr*1.15,.55);
 }else if(zi==1){ // 暗い絨毯
  col=vec3(15.,17.,23.)+vec3(7.)*h2(floor(vec2(fx,fy)*45.));
 }else if(zi==2){ // ハブ: 石の床と、黄緑の円形の絨毯
  float r=distance(vec2(fx,fy),vec2(12.5,12.5));
  vec3 st=vec3(184.,176.,154.)*(.95+.05*h2(floor(vec2(fx,fy)*8.)));
  float seam=1.-smoothstep(.0,.04,min(abs(fract(fx)-.5),abs(fract(fy)-.5))-.46);st*=1.-.12*seam;
  float m=1.-smoothstep(2.82,2.95,r);
  vec3 cp=mix(vec3(170.,186.,82.),vec3(146.,168.,66.),.5+.5*sin(r*9.))*(.93+.07*h2(floor(vec2(fx,fy)*60.)));
  cp*=1.-.18*smoothstep(.05,.0,abs(r-2.55));
  col=mix(st,cp,m);col*=1.-.25*smoothstep(.1,.0,abs(r-2.9));
 }else if(zi==3){ // コンクリートに青い四角
  col=vec3(168.,174.,178.)*(.94+.06*h2(floor(vec2(fx,fy)*30.)));
  vec2 cell=fract(vec2(fx,fy)/3.2),q=abs(cell-.5);float sq=step(max(q.x,q.y),.17);
  col=mix(col,vec3(36.,84.,190.),sq*.88);col*=.86+.3*pool;
 }else{ // 青緑の廊下: 濡れたような暗い床に、緑の光だまり
  col=vec3(15.,40.,42.)*(.9+.1*h2(floor(vec2(fx,fy)*20.)));
  col+=vec3(60.,150.,100.)*pool*.5;
  col*=1.-.3*(1.-smoothstep(.0,.03,min(abs(fract(fx)-.5),abs(fract(fy)-.5))-.47));}
 col/=255.;float d=distance(uEye,vW);o=vec4(mix(col,uFogC[zi],min(.9,d/uFogD[zi])),1.);}`);
'''
CEIL = r'''const P_CEIL=prog(H3+`in vec3 aPos;uniform mat4 uVP;out vec3 vW;void main(){vW=aPos;gl_Position=uVP*vec4(aPos,1.);}`,
H3+`in vec3 vW;uniform sampler2D uZone;`+FOGU+`out vec4 o;
void main(){float zv=texture(uZone,vec2(vW.x/25.,vW.z/25.)).r*255.;int zi=int(zv/40.+.5);float d=distance(uEye,vW);vec3 col;
 if(zi==0){float s=smoothstep(.0,.05,abs(fract(vW.x/3.)-.5)-.455);col=mix(vec3(255.,252.,240.),vec3(232.,230.,222.),s);}      // 白い天井に、蛍光の筋
 else if(zi==1)col=vec3(6.,7.,10.);
 else if(zi==2){float r=distance(vW.xz,vec2(12.5,12.5));float ring=smoothstep(.06,.0,abs(r-2.3));col=mix(vec3(236.,228.,204.),vec3(255.,250.,226.),ring)*(1.-.08*smoothstep(2.0,.0,r));}   // 天窓の輪
 else if(zi==3){float p=smoothstep(.0,.04,abs(fract(vW.z*.8)-.5)-.44);col=mix(vec3(120.,128.,134.),vec3(170.,176.,182.),p);}
 else{float gx=smoothstep(.0,.03,abs(fract(vW.x)-.5)-.47)*smoothstep(.0,.03,abs(fract(vW.z)-.5)-.47);col=mix(vec3(52.,102.,100.),vec3(18.,44.,46.),gx);}
 col/=255.;o=vec4(mix(col,uFogC[zi],min(.92,d/34.)),1.);}`);
const P_BILL=prog(H3+`in vec3 aPos;in vec2 aUv;uniform mat4 uVP;out vec2 vUv;void main(){vUv=aUv;gl_Position=uVP*vec4(aPos,1.);}`,
H3+`in vec2 vUv;uniform sampler2D uTex;out vec4 o;void main(){vec4 c=texture(uTex,vUv);if(c.a<.35)discard;o=vec4(c.rgb,1.);}`);
'''
cut('const P_WALL=prog(', 'const P_FLOOR=prog(', WALL)
cut('const P_FLOOR=prog(', 'const P_SKY=prog(', FLOOR)
cut('const P_CEIL=prog(', 'const P_QUAD=prog(', CEIL)

# ====================================================================== 吊るした角錐(板)と、ハブの仕掛け
MODEL = r'''/* ================= ハブの飾り ================= */
function mkSpr(w,h,fn){const c=mkC(w,h),x=c.getContext('2d');fn(x,w,h);return mkTex(c);}
const PYT=mkSpr(128,256,(x,w,h)=>{x.strokeStyle='#8a8a8a';x.lineWidth=3;x.beginPath();x.moveTo(64,0);x.lineTo(64,120);x.stroke();
 x.fillStyle='#b9a766';x.beginPath();x.moveTo(24,120);x.lineTo(104,120);x.lineTo(64,236);x.closePath();x.fill();
 x.fillStyle='#8f7f45';x.beginPath();x.moveTo(64,120);x.lineTo(104,120);x.lineTo(64,236);x.closePath();x.fill();
 x.strokeStyle='#5c5028';x.lineWidth=2;x.beginPath();x.moveTo(24,120);x.lineTo(104,120);x.lineTo(64,236);x.closePath();x.stroke();});
const W7=mkSpr(128,128,(x)=>{const gr=x.createRadialGradient(48,44,6,64,70,58);gr.addColorStop(0,'#fffaf8');gr.addColorStop(1,'#ffc9da');
 x.fillStyle='#ff9ec0';x.beginPath();x.ellipse(24,76,12,9,0,0,TAU);x.fill();x.beginPath();x.ellipse(104,76,12,9,0,0,TAU);x.fill();
 x.fillStyle=gr;x.beginPath();x.arc(64,76,46,0,TAU);x.fill();x.strokeStyle='#e58aab';x.lineWidth=2.5;x.stroke();
 x.fillStyle='#ffb6cf';x.beginPath();x.moveTo(40,38);x.lineTo(88,38);x.lineTo(64,2);x.closePath();x.fill();x.strokeStyle='#e58aab';x.stroke();
 x.fillStyle='#ffe27a';x.beginPath();x.arc(64,4,6,0,TAU);x.fill();
 x.fillStyle='#4a3340';x.beginPath();x.arc(48,74,5,0,TAU);x.fill();x.beginPath();x.arc(80,74,5,0,TAU);x.fill();
 x.fillStyle='#ff8fb0aa';x.beginPath();x.ellipse(36,90,8,5,0,0,TAU);x.fill();x.beginPath();x.ellipse(92,90,8,5,0,0,TAU);x.fill();
 x.strokeStyle='#4a3340';x.lineWidth=2.5;x.beginPath();x.arc(64,88,7,.15*Math.PI,.85*Math.PI);x.stroke();});
const STT=mkSpr(64,64,(x)=>{x.fillStyle='#fff3b0';x.beginPath();for(let i=0;i<8;i++){const a=i*Math.PI/4,r=i%2?7:30;x.lineTo(32+Math.cos(a)*r,32+Math.sin(a)*r);}x.closePath();x.fill();});
let gz=0,fd=false;
const gsay=(t,ms)=>{if(window.GHOST_SAY){window.GHOST_SAY(t,ms);return;}const w=el('gsay');w.textContent=t;w.style.opacity=1;clearTimeout(gsay.t);gsay.t=setTimeout(()=>{w.style.opacity=0;},ms||9000);};
function onFd(){fd=true;window.CUSTOM_FOUND=true;
 gsay('こっちを見てる、見たことない子。あなたが動くと、中心をはさんだ反対側で、同じだけ動いてた。この空間の平面は、中心のまわりに半回転させると重なる(点対称)。「点対称(舞台)」という題のビデオ、舞台の上にいたのは、私たちのほうかもしれないね。',17000);}
const qh=()=>{const cy=Math.floor(py),cx=Math.floor(px);return ZG[cy]&&ZG[cy][cx]==='C'&&!g[cy][cx]&&Math.hypot(px-HC.x,py-HC.y)<3.5;};
const qm=()=>({x:2*HC.x-px,y:2*HC.y-py});
function gzTick(dt){
 if(fd||document.hidden||el('lb').classList.contains('on'))return;
 if(!qh()){gz=Math.max(0,gz-dt*.4);return;}
 const m=qm(),dx=m.x-px,dy=m.y-py,d=Math.hypot(dx,dy);
 if(d>1.2&&d<4.8){let da=Math.atan2(dy,dx)-pa;da=Math.atan2(Math.sin(da),Math.cos(da));if(Math.cos(da)>.86)gz+=dt;else gz=Math.max(0,gz-dt*.4);}
 else gz=Math.max(0,gz-dt*.4);
 if(gz>=2.2)onFd();}
function drawModel(now,vp,eye){
 const dt=Math.min(.1,(now-(drawModel.t||now))/1000);drawModel.t=now;gzTick(dt);
 const dc=Math.hypot(px-HC.x,py-HC.y);if(dc>13)return;
 gl.enable(gl.DEPTH_TEST);useP(P_BILL);gl.bindBuffer(gl.ARRAY_BUFFER,QVBO);attr(P_BILL,'aPos',3,5,0);attr(P_BILL,'aUv',2,5,3);gl.uniformMatrix4fv(P_BILL.u('uVP'),false,vp);gl.activeTexture(gl.TEXTURE0);gl.uniform1i(P_BILL.u('uTex'),0);
 const spr=(tex,x,yc,z,w,h)=>{const vx=px-x,vz=py-z,d=Math.hypot(vx,vz)||.01,ux=vx/d,uz=vz/d,Rx=uz,Rz=-ux,W=w/2,H=h/2;gl.bindTexture(gl.TEXTURE_2D,tex);
  const Q=(a,b,u,v)=>[x+Rx*a+ux*.01,yc+b,z+Rz*a+uz*.01,u,v];
  gl.bufferData(gl.ARRAY_BUFFER,new Float32Array([...Q(-W,H,0,0),...Q(W,H,1,0),...Q(W,-H,1,1),...Q(-W,H,0,0),...Q(W,-H,1,1),...Q(-W,-H,0,1)]),gl.DYNAMIC_DRAW);gl.drawArrays(gl.TRIANGLES,0,6);};
 for(let i=0;i<7;i++){const a=i/7*TAU+.4,r=i%2?1.15:2.0,x=HC.x+Math.cos(a)*r,z=HC.y+Math.sin(a)*r,sw=.12+.88*Math.abs(Math.cos(now*.0006+i*1.7));
  spr(PYT,x,.76+.012*Math.sin(now*.0012+i),z,.2*sw+.02,.48);}
 if(qh()&&Math.hypot(px-HC.x,py-HC.y)>.9){const m=qm(),bob=.03*Math.sin(now*.003),k=fd?1.15:1;
  spr(W7,m.x,.27+bob,m.y,.3*k,.3*k);
  if(fd)for(let i=0;i<4;i++){const a=now*.0016+i*TAU/4;spr(STT,m.x+Math.cos(a)*.26,.3+.07*Math.sin(now*.003+i*2),m.y+Math.sin(a)*.26,.06,.06);}}
 gl.disable(gl.DEPTH_TEST);}
function drawX(m){      // 見つけた後の、小さな書き込み
 m.fillStyle='#bfe6ff';m.fillRect(HC.x*MS-1,HC.y*MS-1,2,2);
 if(!fd)return;
 m.strokeStyle='#fff3b088';m.lineWidth=.8;
 for(let i=0;i<spots.length;i++){const s=spots[i];let b=-1,bd=1.1;for(let j=0;j<spots.length;j++){if(j===i)continue;const d=Math.hypot(spots[j].wx-(2*HC.x-s.wx),spots[j].wy-(2*HC.y-s.wy));if(d<bd){bd=d;b=j;}}
  if(b>i){m.beginPath();m.moveTo(s.wx*MS,s.wy*MS);m.lineTo(spots[b].wx*MS,spots[b].wy*MS);m.stroke();}}
 m.fillStyle='#fff3b0';m.beginPath();m.arc(HC.x*MS,HC.y*MS,3,0,TAU);m.fill();}
function noteLook(src){const lb=el('lb');lb.querySelector('img').src=boardTile(src).c.toDataURL('image/png');lb.classList.add('txt');
 lb.querySelector('.tx').innerHTML='<small>創作(この空間の断り書き)</small>'+(T[src]||'').replace(/[&<]/g,c=>c==='&'?'&amp;':'&lt;');lb.querySelector('p').textContent='クリックで閉じる';lb.classList.add('on');}
window.OBS={get gz(){return gz;},get found(){return fd;},tick:gzTick,q:qm,setp:(x,y,a)=>{px=x;py=y;pa=a;},qh};
if(/sim=1/.test(location.hash)){setTimeout(()=>{const r={};
 const run=(x,y,face,dur)=>{gz=0;fd=false;window.CUSTOM_FOUND=false;px=x;py=y;const m=qm();pa=face?Math.atan2(m.y-py,m.x-px):Math.atan2(m.y-py,m.x-px)+Math.PI;for(let t=0;t<dur;t+=.05)gzTick(.05);return fd;};
 r.look3s=run(10.7,12.5,true,3);r.away10s=run(10.7,12.5,false,10);r.center3s=run(12.5,12.5,true,3);r.outside3s=run(5.5,12.5,true,3);r.near2s=run(10.7,12.5,true,2);
 gz=0;fd=false;window.CUSTOM_FOUND=false;px=12.5;py=13.4;pa=Math.PI/2;
 document.documentElement.dataset.obs=JSON.stringify(r);},400);}
'''
cut('/* ================= 中庭のブラウン管', '/* ================= 歩く・描く', MODEL)
rep("drawCrt(now,vp,eye);PROPS.draw(gl,now,vp,eye,fogOf);}", "drawModel(now,vp,eye);PROPS.draw(gl,now,vp,eye,fogOf);}")
rep("humUpdate();requestAnimationFrame(loop);", "requestAnimationFrame(loop);")
rep("el('beams').style.opacity=z==='D'?1:0;", "")
rep("for(const c of cloths)if(Math.hypot(x-c.cx,y-c.cy)<.5)return false;if(Math.hypot(x-CRT.x,y-CRT.y)<.6)return false;return true;};",
    "for(const c of cloths)if(Math.hypot(x-c.cx,y-c.cy)<.5)return false;if(Math.hypot(x-PED.x,y-PED.y)<.62)return false;return true;};")
rep("{const dx=px-CRT.x,dy=py-CRT.y,d=Math.hypot(dx,dy);if(d<.45&&d>1e-6){px=CRT.x+dx/d*.45;py=CRT.y+dy/d*.45;}}",
    "{const dx=px-PED.x,dy=py-PED.y,d=Math.hypot(dx,dy);if(d<PED.r&&d>1e-6){px=PED.x+dx/d*PED.r;py=PED.y+dy/d*PED.r;}}")
ls = out.split('\n')
idx = [i for i, l in enumerate(ls) if 'const vx=CRT.x-px' in l]
assert len(idx) == 1
ls[idx[0]] = ' '
out = '\n'.join(ls)

rep("let px=1.5,py=1.5,pa=g[1][2]?Math.PI/2:0;", "let px=12.5,py=13.4,pa=Math.PI/2;{const m=location.hash.match(/pos=([\\d.]+),([\\d.]+),(-?[\\d.]+)/);if(m){px=+m[1];py=+m[2];pa=+m[3];}}")
cut('const ZT={', 'const stand=', r'''const ZT={
 A:['白い壁の部屋(創作を含む)','暗い寄木の床に、白い壁。蛍光の筋が、天井に並ぶ。'],
 B:['暗い部屋(創作)','画面だけが光る、小さな部屋。'],
 C:['中央の八角形の部屋(創作)','黄緑の円形の絨毯。四方に口があり、どこから来ても、ここを通る。'],
 D:['青い四角の部屋(創作)','床と壁の低い所に、青い四角が並ぶ。'],
 F:['青緑の長い部屋(創作)','緑の灯りが、等間隔にたまっている。']};
const CAP={A:'作品の前でEnter(拡大)。ハブの入口の近くに、この空間についての断り書きがある。',B:'暗い部屋(創作)。説明札の前でEnterすると、全文が読める。',C:'中央のハブ。北・南・西・東に口がある。',D:'青い四角の部屋(創作)。',F:'長い部屋(創作)。奥は北の部屋へつながる。'};
''')
rep("const MS=13,spots=[];", "const MS=9,spots=[];")
rep("const ZC={A:'#e6c766',B:'#e6c766',C:'#e6c766',D:'#ffffff',F:'#e6c766'};", "const ZC={A:'#e6c766',B:'#9ec3ff',C:'#d8f08c',D:'#ffffff',F:'#9ef0c8'};")
rep("{A:'#7a3a30',B:'#7a3a30',C:'#7a3a30',D:'#cfc6a8',F:'#7a3a30'}", "{A:'#8a8578',B:'#2c3040',C:'#a8b060',D:'#6a8aa8',F:'#2a6a66'}")
rep("m.fillStyle='#bfe6ff';m.fillRect(CRT.x*MS-3,CRT.y*MS-2,6,4);", "drawX(m);")
rep("mkC(240,224)", "mkC(240,240)")
rep("m.fillRect(0,0,240,224)", "m.fillRect(0,0,240,240)")
rep("m.clearRect(0,0,240,224)", "m.clearRect(0,0,240,240)")
rep("*224/r.height/MS", "*240/r.height/MS", 2)
rep('<canvas class="hud" id="mini" width="240" height="224">', '<canvas class="hud" id="mini" width="240" height="240">')
rep("const f={A:700,B:1100,C:320,D:900,F:520}[z];", "const f={A:480,B:260,C:380,D:900,F:600}[z];")
rep('<div id="beams"><i></i><i></i><i></i></div>', '<div class="hud" id="gsay" style="left:50%;bottom:92px;transform:translateX(-50%);max-width:min(560px,86vw);background:#fffffffa;color:#222;font:16px/1.65 system-ui,sans-serif;padding:12px 18px;border-radius:16px;box-shadow:0 4px 22px #000a;opacity:0;transition:opacity .4s;z-index:62;text-align:center;text-shadow:none"></div>')
rep("<title>迷宮(赤) — Linder: Goddess of the Mind</title>", "<title>笹本晃 ラボラトリー</title>")
out = re.sub(r'(<div class="hud" id="top"><a href="[^"]*">← 地図</a><b>)[^<]*(</b>)', r'\1笹本晃 ラボラトリー\2', out, count=1)
rep('<script src="%E7%95%B0%E5%A4%89%E3%81%AE%E7%B4%A0.js"></script><script src="../../ghost/anomaly.js"></script>\n', '')
rep("await loadBig(t.src.replace('縮小/','写真/'))", "await loadBig(ORIG[t.src]||t.src)")
rep("function castCenter(){ // 画面の中心に見えている作品(Enter で拡大するため)\n const rx=Math.cos(pa),ry=Math.sin(pa);",
    "function castCenter(da){ // 画面の中心(da があれば、そこから横にずらした向き)に見えている作品\n da=da||0;const rx=Math.cos(pa+da),ry=Math.sin(pa+da);")
rep("function look(){if(el('lb').classList.contains('on')){el('lb').classList.remove('on');return;}\n center=castCenter();if(!center||!center.src||center.perp>4)return;",
    "function look(sx,sy){if(el('lb').classList.contains('on')){el('lb').classList.remove('on');return;}\n center=castCenter(sx===undefined?0:Math.atan((2*sx/innerWidth-1)*PLANE));if(!center||!center.src||center.perp>4)return;if(center.src.startsWith('note:')){noteLook(center.src);return;}")
rep("el('lb').querySelector('img').src=center.src.replace('縮小/','写真/');", "el('lb').querySelector('img').src=ORIG[center.src]||center.src;")   # 拡大は元の写真(この展は展覧会フォルダ直下。写真/ は無い)
rep("if(drag&&drag.moved<6&&performance.now()-drag.t<400)look();", "if(drag&&drag.moved<6&&performance.now()-drag.t<400)look(e.clientX,e.clientY);")
rep("cv.addEventListener('pointerup',()=>{", "cv.addEventListener('pointerup',e=>{")
# 映像スライド: 壁の画面と拡大表示を、同じ間隔で切り替える。近づいた時の作り直し(高画質化)は対象外
rep(" if(t.hi||t.loading||!t.src)return;", " if(t.hi||t.loading||!t.src||t.slide!==undefined)return;")
rep("dispatchEvent(new Event('maze-ready'));", """for(const t of faceTile.values()){if(t.slide===undefined)continue;
 const old=TS,os=S;TS=1024;S=4;const F=SLIDES[t.src].map((_,i)=>mkTex(screenTile(t.src,t.bg,i)));TS=old;S=os;t.tex=F[0];
 setInterval(()=>{if(document.hidden)return;t.slide=(t.slide+1)%F.length;t.tex=F[t.slide];},3200);}
dispatchEvent(new Event('maze-ready'));""")
# 拡大表示に、作品番号・作品名と、現地で読み取った解説を添える
rep(" const tx=T[center.src],lb=el('lb');", " const w=WK[center.src],tx=T[center.src]||(w&&(w.h+(w.t?'\\n\\n'+w.t:''))),lb=el('lb');slideLook(center.src);")
rep("""'<small>解説板の、機械による読み取り(誤りを含みます)</small>'+""", """'<small>'+(!w?'解説板の、機械による読み取り(誤りを含みます)':w.t?'会場で読み取った解説(読み取りの誤りや、対応の取り違えがありえます)':'作品リストより(解説は撮れていません)')+'</small>'+""")
rep("el('lb').addEventListener('click'", """let slideT=0;
function slideLook(src){clearInterval(slideT);const L=SLIDES[src];if(!L)return;let i=0;
 const img=el('lb').querySelector('img'),show=()=>{img.src=ORIG[L[i]]||L[i];};show();
 slideT=setInterval(()=>{if(!el('lb').classList.contains('on')){clearInterval(slideT);return;}i=(i+1)%L.length;show();},3200);}
el('lb').addEventListener('click'""")
rep('#lb{gap:14px}', '#lb{gap:14px;z-index:55}')      # クエストの枠より手前に出す
(DST / '迷宮.html').write_text(out, encoding='utf-8')
print(len(out), 'bytes')
