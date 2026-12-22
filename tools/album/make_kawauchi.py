# 「それを生きる 川内倫子、野田幸江」の迷宮を作る。赤い迷宮(Linder)の WebGL 土台を写し、【この展覧会】の節と床・天井・台まわりを置き換える。
# 異変は 1 つだけ(台の上に、時間をかけて伸びる芽。見つけたら論考につなぐ)。アルゴリズムの異変(anomaly.js)は載せない。
import json, pathlib, re, sys
from PIL import Image, ImageOps

ALB = pathlib.Path('D:/Constellation_Album/2026')
SRC = ALB / '04-23_Linder Sterling' / '迷宮.html'
DST = ALB / 'それを生きる 川内倫子、野田幸江'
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
BOARDS = ['9272', '9273', '9274', '9275']
HALL_N = ['9276', '9277', '9278', '9280', '9281', '9282', '9283']      # 北の壁(西から東へ)
HALL_S = ['9284', '9285', '9286', '9287', '9299']                      # 南の壁
HALL_W = ['9305']
ALCOVE = ['9288', '9290', '9296', '9297', '9300', '9308']               # 奥の部屋
PSEG = ['9292', '9293', '9294', '9298', '9301', '9302', '9303', '9309']  # 台の上(西から東へ、撮った並び)
photos = HALL_N + HALL_S + HALL_W + ALCOVE
D = {'items': [{'img': P(n), 'zone': 'A'} for n in photos] + [{'img': '図鑑.svg', 'zone': 'A'}]}   # 図鑑.svg は make_zukan.py が作る
T = {}
for n in BOARDS:
    t = (DST / '読み取り' / f'IMG_{n}.txt').read_text(encoding='utf-8').strip()
    T[P(n)] = t
SEQ = [{'src': P(n), 'kind': 'board', 't': ''} for n in BOARDS] + [{'src': P(n), 'kind': 'photo', 't': ''} for n in photos] + [{'src': '図鑑.svg', 'kind': 'photo', 't': ''}]   # 図鑑.svg は make_zukan.py が作る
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
    i, j = out.index(a), out.index(b)
    assert i < j
    out = out[:i] + new + out[j:]

SECTION = r'''/* ================= 【この展覧会】白い大広間と、長い白い台 ================= */
const P=n=>'縮小/IMG_'+n+'.jpg';
const IM={};
const DAI=['sandsq','wool','stone1','disc','cube','chip','block','mound','cubes6','foil','seeds','boulder','sponge','dish','patch',__EXTRAK__];
await Promise.all([...SEQ.map(s=>s.src),...DAI.map(k=>'台/'+k+'.png')].map(async s=>{IM[s]=await loadImg(s);}));
const MW=30,MH=26;
const g=Array.from({length:MH},()=>Array(MW).fill(1));
const zoneOf=Array.from({length:MH},()=>Array(MW).fill(''));
const carve=(z,a,b,c,d)=>{for(let y=b;y<=d;y++)for(let x=a;x<=c;x++){g[y][x]=0;zoneOf[y][x]=z;}};
carve('A',2,4,23,10);        // 大広間(スレートの床・白い壁)
carve('F',10,11,13,14);      // 入口の小廊下(解説板)
carve('B',24,7,24,7);carve('B',25,5,28,9); // 奥の部屋(映像と壁の作品)
carve('B',27,10,27,11);       // 奥の部屋の南の壁の扉(開け放ってある)
carve('G',16,12,28,24);       // 庭(創作。会場にない区画)
const ZG=Array.from({length:MH},(_,y)=>Array.from({length:MW},(_,x)=>zoneOf[y][x]));
{const q=[];for(let y=0;y<MH;y++)for(let x=0;x<MW;x++)if(ZG[y][x])q.push([x,y]);
 while(q.length){const[x,y]=q.shift();for(const[dx,dy]of[[1,0],[-1,0],[0,1],[0,-1],[1,1],[-1,-1],[1,-1],[-1,1]]){const X=x+dx,Y=y+dy;if(X>=0&&Y>=0&&X<MW&&Y<MH&&!ZG[Y][X]){ZG[Y][X]=ZG[y][x];q.push([X,Y]);}}}}
const LAMP={x:-99,y:-99};
const PL={x0:5,x1:20.5,y0:7.1,y1:7.9,h:.3};          // 長い白い台(ウレタン)
const SP={x:18.37,y:7.38};                                // 台の上の砂の四角(ここに芽が出る)
const PSEG=PSEGLIST;
const nameOf=s=>decodeURIComponent((s||'').split('/').pop());

/* ---------- タイル ---------- */
function wallBase(x,z){x.fillStyle={A:'#f1f0eb',B:'#e6e3ee',F:'#eceae2'}[z]||'#f1f0eb';x.fillRect(0,0,256,256);
 x.fillStyle='#00000012';x.fillRect(0,236,256,20);x.fillStyle='#ffffff55';x.fillRect(0,0,256,3);}
function framed(x,aspect,draw,mat){let pw=.66,ph=pw/aspect;if(ph>.62){ph=.62;pw=ph*aspect;}
 const w=pw*256,h=ph*256,a=128-w/2,b=256*.46-h/2;
 x.shadowColor='#0003';x.shadowBlur=9*S;x.shadowOffsetY=3*S;x.fillStyle=mat||'#fbfaf6';x.fillRect(a-5,b-5,w+10,h+10);x.shadowColor='transparent';draw(a,b,w,h);}
function photoTile(src,h,z,tight){
 const c=mkC(TS,TS),x=c.getContext('2d');x.scale(S,S);x.imageSmoothingQuality='high';wallBase(x,z||'A');
 const im=IM[src];if(im)framed(x,im.width/im.height,(a,b,w,hh)=>x.drawImage(im,a,b,w,hh),tight?'#f1f0eb':null);
 return{c,h:1,src,kind:'photo'};}
function boardTile(src){
 const c=mkC(TS,TS),x=c.getContext('2d');x.scale(S,S);wallBase(x,'F');
 framed(x,.86,(a,b,w,hh)=>{x.fillStyle='#fffefa';x.fillRect(a,b,w,hh);x.strokeStyle='#777';x.lineWidth=1;x.strokeRect(a+.5,b+.5,w-1,hh-1);
  const tx=(T[src]||'').trim(),ls=tx.split('\n').filter(Boolean),F='"Yu Gothic","Hiragino Sans",sans-serif';
  x.fillStyle='#1c1c1c';x.textBaseline='top';let y=b+8;const L=a+8,W=w-16;
  x.font='bold 11px '+F;const head=ls[0]&&ls[0].length<=40?ls.shift():'';
  if(head){for(const t of wrap(x,head,W)){x.fillText(t,L,y);y+=14;}y+=4;}
  x.font='8px '+F;let more=false;
  outer:for(const para of ls){for(const t of wrap(x,para,W)){if(y+10>b+hh-12){more=true;break outer;}x.fillText(t,L,y);y+=10;}y+=2;}
  if(more){x.fillStyle='#888';x.font='7px '+F;x.fillText('…(Enter で全文)',L,b+hh-10);}});
 return{c,h:1,src,kind:'board'};}
function wrap(x,s,w){const o=[];let l='';for(const ch of s){if(x.measureText(l+ch).width>w){o.push(l);l=ch;}else l+=ch;}if(l)o.push(l);return o;}
const plainTile=z=>{const c=mkC(TS,TS),x=c.getContext('2d');x.scale(S,S);wallBase(x,z);return{c,h:1};};
const PLAIN={A:plainTile('A'),B:plainTile('B'),F:plainTile('F')};

/* ---------- 壁の面ごとの割り当て(手で決めた配置。作品は壁に静かに掛ける) ---------- */
const DIRS=[['N',0,-1],['S',0,1],['W',-1,0],['E',1,0]];
const open=(x,y)=>x>=0&&y>=0&&x<MW&&y<MH&&!g[y][x];
const faceTile=new Map(),nicheCell=new Map(),cloths=[];
const key=(x,y,f)=>x+','+y+','+f;
const hang=(x,y,f,n,z,tight)=>faceTile.set(key(x,y,f),photoTile(P(n),1,z,tight));
[4,7,10,13,16,19,22].forEach((x,i)=>hang(x,3,'S',HALLN[i],'A'));
[4,7,17,20,23].forEach((x,i)=>hang(x,11,'N',HALLS[i],'A'));
hang(1,7,'E',HALLW[0],'A');
faceTile.set(key(15,11,'N'),boardTile(P(BOARDV[2])));   // 図録(野田)の元の写真と読み取りは、ここへ移した
faceTile.set(key(9,12,'E'),boardTile(P(BOARDS[0])));faceTile.set(key(9,13,'E'),boardTile(P(BOARDS[1])));
faceTile.set(key(14,12,'W'),boardTile(P(BOARDS[2])));faceTile.set(key(14,13,'W'),boardTile(P(BOARDS[3])));
faceTile.set(key(14,12,'W'),photoTile('図鑑.svg',1,'F',true));   // 図鑑(野田幸江の作品リストの描き直し、タップで作品の説明)。9274 の板を上書きする
hang(25,4,'S',ALC[0],'B',true);hang(27,4,'S',ALC[1],'B',true);hang(29,6,'W',ALC[2],'B',true);hang(29,8,'W',ALC[3],'B',true);
hang(26,10,'N',ALC[4],'B');hang(28,10,'N',ALC[5],'B',true);
/* ---------- 庭(創作)の壁。faceTile には入れない(作品の点・高画質化・クエストが拾わないように) ---------- */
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
function getTile(mx,my,f){
 const t=faceTile.get(key(mx,my,f));if(t)return t;
 const gt=gardenTile(mx,my,f);if(gt)return gt;
 const d=DIRS.find(o=>o[0]===f);return PLAIN[ZG[my+d[2]][mx+d[1]]]||PLAIN.A;}

'''
import json as _j
_ZK = _j.loads((DST / '図鑑データ.json').read_text(encoding='utf-8')); _ZC = _j.loads((DST / '図鑑切抜.json').read_text(encoding='utf-8'))
_HAVE = {'a-4','a-7','a-22','1','a-9','29','5','28','a-20','30','31','a-21','20','7','3','32','12'}
# 番号: (幅(マス。1マス=約1m)、立つ物なら 1)。実物の大きさの見当(最小は台の画素の粗さのため .045)
_WUP = {'2':(.09,0),'4':(.12,0),'6':(.13,0),'8':(.06,1),'9':(.15,0),'10':(.15,1),'11':(.2,0),'13':(.12,0),'14':(.17,0),'15':(.08,1),'16':(.05,0),'17':(.13,0),'18':(.07,0),'19':(.08,1),'21':(.05,1),'22':(.06,1),'23':(.05,0),'24':(.1,1),'25':(.2,0),'26':(.08,0),'27':(.06,1),
 'a-1':(.045,0),'a-2':(.045,0),'a-3':(.1,0),'a-5':(.07,0),'a-6':(.07,0),'a-8':(.045,0),'a-10':(.13,0),'a-11':(.045,0),'a-12':(.05,0),'a-13':(.07,0),'a-14':(.09,0),'a-15':(.045,1),'a-16':(.05,1),'a-17':(.2,1),'a-18':(.045,1),'a-19':(.12,0)}
_EX, _EXK = [], []
for _it in _ZK['items']:
    _k = _it['k']
    if _k in _HAVE or _k not in _WUP or _k not in _ZC: continue
    _w, _up = _WUP[_k]
    _vy = max(14, min(306, (_it['py'] - 148) / 197 * 320)); _vy2 = 320 - _vy                      # 図の位置を、180度回した位置へ
    _x = max(5.3, min(20.2, 25.5 - (5 + (_it['px'] - 68) / 1020 * 15.5)))
    _png = _ZC[_k]['png']; _EXK.append(js(_png))
    _EX.append("{k:%s,x:%.2f,y:%.3f,vy:%.1f,w:%s,%sphoto:%s,label:%s,no:[%s]}" % (js(_png), _x, 7.1 + _vy2 / 400, _vy2, _w, 'up:1,' if _up else '', js(_ZC[_k]['photo']), js(_k + '　' + _it['t']), js(_k)))
SECTION = SECTION.replace('__EXTRAK__', ','.join(_EXK)).replace('__EXTRA__', ',\n '.join(_EX))
SECTION = (SECTION.replace('PSEGLIST', js([P(n) for n in PSEG]))
           .replace('HALLN', js([n for n in HALL_N])).replace('HALLS', js(HALL_S)).replace('HALLW', js(HALL_W))
           .replace('ALC[', 'ALCV[').replace('BOARDS[', 'BOARDV['))
SECTION = SECTION.replace("const PSEG=", f"const BOARDV={js(BOARDS)},ALCV={js(ALCOVE)};\nconst PSEG=")
cut('/* ================= 【この展覧会】', '/* ================= 【汎用】WebGL2(GPU)の描画', SECTION)

# 霧・床・空・天井
set_line_re = lambda start, new: None
out_lines = out.split('\n')
def set_out(start, new):
    global out_lines
    idx = [i for i, l in enumerate(out_lines) if l.startswith(start)]
    assert len(idx) == 1, (start, len(idx))
    out_lines[idx[0]] = new
set_out('const FOGC=', "const FOGC=[[236,236,232],[52,50,72],[236,236,232],[236,236,232],[226,226,220],[222,230,224]].flatMap(a=>a.map(v=>v/255)),FOGD=[26,10,26,26,18,22];")
set_out('const vec3 TOP[5]', "const vec3 TOP[5]=vec3[5](vec3(240.,240.,236.),vec3(60.,58.,84.),vec3(240.,240.,236.),vec3(110.,165.,225.),vec3(230.,230.,224.));")
set_out('const vec3 HOR[5]', "const vec3 HOR[5]=vec3[5](vec3(240.,240.,236.),vec3(60.,58.,84.),vec3(240.,240.,236.),vec3(220.,232.,240.),vec3(230.,230.,224.));")
idx = [i for i, l in enumerate(out_lines) if l.startswith('H3+`in vec3 vW;uniform sampler2D uZone;`+FOGU+`out vec4 o;void main(){float zv=')]
assert len(idx) == 1
out_lines[idx[0]] = "H3+`in vec3 vW;uniform sampler2D uZone;`+FOGU+`out vec4 o;void main(){if(vW.x>15.&&vW.z>12.)discard;float d=distance(uEye,vW);vec3 c=mix(vec3(244.,244.,240.),vec3(70.,68.,92.),step(24.5,vW.x)*step(4.,vW.z)*step(vW.z,12.))/255.;o=vec4(mix(c,uFogC[0],min(.92,d/16.)),1.);}`);"
out = '\n'.join(out_lines)

FLOOR = r'''const P_FLOOR=prog(H3+`in vec3 aPos;uniform mat4 uVP;out vec3 vW;void main(){vW=aPos;gl_Position=uVP*vec4(aPos,1.);}`,
H3+`in vec3 vW;uniform sampler2D uZone;uniform sampler2D uGT;uniform vec3 uST,uSH,uGD;uniform float uDap;`+FOGU+`out vec4 o;
float h1(float n){return fract(sin(n*12.9898)*43758.5453);}
float ln(float v,float th){float w=max(fwidth(v),1e-4);return 1.-smoothstep(th,th+w,fract(v));}
void main(){float fx=vW.x,fy=vW.z;float zv=texture(uZone,vec2(fx/MWF,fy/MHF)).r*255.;int zi=int(zv/40.+.5);
 vec2 q=vec2(fx,fy)*1.6;float k=h1(floor(q.x)+floor(q.y)*37.);
 vec3 col=mix(vec3(34.,42.,58.),vec3(54.,64.,86.),k); // 青みのスレート
 col=mix(col,vec3(18.,22.,30.),max(ln(q.x,.045),ln(q.y,.045))*.85);
 col+=vec3(10.,12.,16.)*h1(floor(q.x*5.)+floor(q.y*5.)*13.);
 if(zi==1)col*=.7; if(zi==4)col=mix(col,vec3(70.,72.,80.),.25);
 if(zi==1&&fx>26.&&fx<29.&&fy>10.)col=mix(col,vec3(236.,232.,214.),smoothstep(10.,12.,fy)*.4); // 扉の先から差す光
 if(zi==5){vec3 g=texture(uGT,vec2((fx-15.)/15.,(fy-11.)/15.)).rgb*255.;
  float w=1.-smoothstep(.0,.08,max(abs(fx-18.55)-.65,abs(fy-18.2)-1.1));
  w=max(w,1.-smoothstep(.0,.08,max(abs(fx-25.6)-1.4,abs(fy-16.2)-.6)));
  w=max(w,1.-smoothstep(.0,.08,distance(vec2(fx,fy),vec2(22.92,15.18))-.4));
  w=max(w,smoothstep(22.55,22.65,fy)*(1.-smoothstep(24.9,25.,fy))*step(16.2,fx)*step(fx,28.8));
  vec3 sk=mix(uSH,uST,.35);float rip=sin(fx*7.+uTime*.0011)*sin(fy*9.-uTime*.0008);
  g=mix(g,sk*(.92+.04*rip)*.85+g*.15,w*.85);
  float dd=distance(vec2(fx,fy),vec2(17.86,15.75));float dp=smoothstep(.45,.6,sin(fx*8.+uTime*.0003)*sin(fy*7.-uTime*.00025)*.5+.5);
  g*=1.-.28*smoothstep(1.8,.5,dd)*(1.-dp)*uDap;
  col=g*uGD;}
 col/=255.;float d=distance(uEye,vW);o=vec4(mix(col,uFogC[zi],min(.9,d/uFogD[zi])),1.);}`);
'''.replace('MWF', '30.').replace('MHF', '26.')
out = '\n'.join(out_lines)
cut('const P_FLOOR=prog(', 'const P_SKY=prog(', FLOOR)

# 芽を描く(透明つきの板)
rep("vec4 c=texture(uTex,uv);int zi=int(vEx.x+.5);","vec4 c=texture(uTex,uv);int zi=int(vEx.x+.5);if(zi==5&&c.a<.4)discard;")
rep("const P_QUAD=prog(", r'''const P_BILL=prog(H3+`in vec3 aPos;in vec2 aUv;uniform mat4 uVP;out vec2 vUv;void main(){vUv=aUv;gl_Position=uVP*vec4(aPos,1.);}`,
H3+`in vec2 vUv;uniform sampler2D uTex;out vec4 o;void main(){vec4 c=texture(uTex,vUv);if(c.a<.35)discard;o=vec4(c.rgb,1.);}`);
const P_QUAD=prog(''')

PLINTH = r'''/* ================= 長い白い台と、台の上(野田幸江の什器のかたち) ================= */
// 台の上の物 1 つずつに、その物がよく写っている実際の写真を割り当てる(タップ・Enter で出る)
const PYC0=320/(PL.y1-PL.y0);
const DAIOBJ=[
 {k:'mound',x:11.46,vy:154,w:0.45,photo:'9293',label:'砂の山',no:['a-4']},
 {k:'dish',x:14.8,vy:54,w:0.2,photo:'9292',label:'ガラスの皿',no:['a-7']},
 {k:'disc',x:5.33,vy:177,w:0.17,photo:'9301',label:'茶色の泥の塊',no:['a-22']},
 {k:'cube',x:7.29,vy:44,w:0.09,photo:'9301',label:'白い小さな四角',no:['1']},
 {k:'patch',x:15.62,vy:169,w:0.2,photo:'9308',label:'ピンクの粉の四角',no:['a-9']},
 {k:'chip',x:9.51,vy:266,w:0.07,photo:'9301',label:'橙の四角',no:['29']},
 {k:'seeds',x:10.3,vy:54,w:0.45,photo:'9293',label:'白い針のような列',no:['5']},
 {k:'cubes6',x:10.05,vy:219,w:0.2,photo:'9293',label:'白い立方体',no:['28']},
 {k:'block',x:8.36,vy:218,w:0.17,photo:'9301',label:'黒い塊と、錆びた跡',no:['a-20']},
 {k:'sandsq',x:SP.x,vy:206,w:0.36,photo:'9301',label:'砂の四角と、並んだ種',no:['30','31','a-21']},
 {k:'boulder',x:17.34,y:7.66,w:0.36,up:1,photo:'9304',label:'大きな岩',no:['20']},
 {k:'foil',x:12.73,y:7.26,w:0.28,up:1,photo:'9293',label:'銀色の玉',no:['7']},
 {k:'wool',x:8.24,y:7.31,w:0.14,up:1,photo:'9301',label:'淡い円盤',no:['3']},
 {k:'stone1',x:6.12,y:7.62,w:0.13,up:1,photo:'9301',label:'灰色の綿の玉',no:['32']},
 {k:'sponge',x:19.19,y:7.49,w:0.2,up:1,photo:'9304',label:'灰色の四角い塊',no:['12']}];
// 図録の残りの作品も、図の位置(入口側から見た向きに回した位置)で台へ移す。大きさは実物の見当
const EXTRA=[__EXTRA__];
for(const o of DAIOBJ){if(o.y===undefined)o.y=PL.y0+o.vy/PYC0;}
// 図録は、入口と逆側(北側)から見た向きで描かれている。入口(南)から見る台は、図を180度回した向きになる
for(const o of DAIOBJ){if(o.k!=='sandsq')o.x=PL.x0+PL.x1-o.x;o.y=PL.y0+PL.y1-o.y;if(o.vy!==undefined)o.vy=PYC0*(PL.y1-PL.y0)-o.vy;}
DAIOBJ.push(...EXTRA);
const topC=mkC(4096,320),topT=gl.createTexture();
{const x=topC.getContext('2d'),r=rng(9272);x.fillStyle='#f3eedb';x.fillRect(0,0,4096,320);
 for(let i=0;i<3200;i++){x.fillStyle=r()<.5?'#0000000a':'#ffffff38';x.fillRect(r()*4096,r()*320,1+r()*4,1+r()*3);} // ウレタンの孔
 const PXC=4096/(PL.x1-PL.x0),PYC=320/(PL.y1-PL.y0);
 const flat=(k,wx,vy,wc)=>{const im=IM['台/'+k+'.png'];if(!im)return;const w=wc*PXC,h=wc*im.height/im.width*1.3*PYC,u=(wx-PL.x0)*PXC;x.drawImage(im,u-w/2,vy-h/2,w,h);}; // 斜めの写真で縮んだ縦を戻して貼る
 for(const o of [...DAIOBJ].sort((a,b)=>b.w-a.w))if(!o.up)flat(o.k,o.x,o.vy,o.w); // 大きい物から先に描く(小物が下に隠れない)
 gl.bindTexture(gl.TEXTURE_2D,topT);gl.pixelStorei(gl.UNPACK_FLIP_Y_WEBGL,false);gl.texImage2D(gl.TEXTURE_2D,0,gl.RGBA,gl.RGBA,gl.UNSIGNED_BYTE,topC);gl.generateMipmap(gl.TEXTURE_2D);
 gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MIN_FILTER,gl.LINEAR_MIPMAP_LINEAR);gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MAG_FILTER,gl.LINEAR);
 if(aniso)gl.texParameterf(gl.TEXTURE_2D,aniso.TEXTURE_MAX_ANISOTROPY_EXT,8);}

/* ---------- 時間をかけて、台の上で伸びるもの(滞在の秒数を、訪問をまたいで貯める) ---------- */
const GKEY='kawauchi-grown',FKEY='kawauchi-found';
let grown=0,found=false,lastSave=0,quiet=0,whispered=false;
const stageOf=()=>Math.max(0,Math.min(1,(grown-40)/480));
function drawPlant(c,w,h,s,paper){const x=c.getContext('2d');x.clearRect(0,0,w,h);if(paper){x.fillStyle='#f5efe0';x.fillRect(0,0,w,h);}
 const u=h/256,bx=w/2,by=h-6*u,top=by-(10+210*s)*u;x.lineCap='round';
 if(s<.02)return;
 x.strokeStyle='#5b9a4a';x.lineWidth=Math.max(2,(2+3*s)*u);x.beginPath();x.moveTo(bx,by);x.quadraticCurveTo(bx+10*u*s,(by+top)/2,bx+6*u*s,top);x.stroke();
 const leaf=(y,dir,len)=>{x.fillStyle='#7bb85d';x.beginPath();x.moveTo(bx+3*u*s,y);x.quadraticCurveTo(bx+dir*len*.6,y-len*.5,bx+dir*len,y-len*.15);x.quadraticCurveTo(bx+dir*len*.5,y+len*.1,bx+3*u*s,y);x.fill();};
 if(s>.2)leaf(by-(40+60*s)*u,-1,(14+34*s)*u);if(s>.32)leaf(by-(70+90*s)*u,1,(16+36*s)*u);
 const tx=bx+6*u*s;
 if(s>.62&&s<.86){x.fillStyle='#d9e8c2';x.beginPath();x.ellipse(tx,top-6*u,4*u+6*u*(s-.62),9*u+16*u*(s-.62),0,0,TAU);x.fill();}
 if(s>=.86){const k=Math.min(1,(s-.86)/.14);x.save();x.translate(tx,top-8*u);for(let i=0;i<6;i++){x.rotate(TAU/6);x.fillStyle=i%2?'#f6e6ea':'#fbf1f3';x.beginPath();x.ellipse(0,-14*u*k-4*u,5*u*k,15*u*k,0,0,TAU);x.fill();x.fillStyle='#e8a9b9';x.fillRect(-1*u,-28*u*k-2*u,2*u,5*u*k);}
  x.restore();x.fillStyle='#d9a441';x.beginPath();x.arc(tx,top-8*u,2.5*u,0,TAU);x.fill();}}
const UPR=DAIOBJ.filter(o=>o.up).map(o=>({k:o.k,x:o.x,y:o.y,w:o.w,t:IM['台/'+o.k+'.png']?mkTex(IM['台/'+o.k+'.png']):null,ar:IM['台/'+o.k+'.png']?IM['台/'+o.k+'.png'].height/IM['台/'+o.k+'.png'].width:1}));
const plantC=mkC(128,256),plantT=gl.createTexture();let plantQ=-1;
gl.bindTexture(gl.TEXTURE_2D,plantT);gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MIN_FILTER,gl.LINEAR);gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MAG_FILTER,gl.LINEAR);gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_WRAP_S,gl.CLAMP_TO_EDGE);gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_WRAP_T,gl.CLAMP_TO_EDGE);

function drawPlinth(now,vp,eye){
 const dt=Math.min(.1,(now-(drawPlinth.t||now))/1000);drawPlinth.t=now;
 if(!document.hidden&&!el('lb').classList.contains('on')){grown+=dt;}
 const s=stageOf(),q=Math.floor(s*64);
 if(q!==plantQ&&s>0){plantQ=q;drawPlant(plantC,128,256,q/64,false);gl.bindTexture(gl.TEXTURE_2D,plantT);gl.pixelStorei(gl.UNPACK_FLIP_Y_WEBGL,false);gl.texImage2D(gl.TEXTURE_2D,0,gl.RGBA,gl.RGBA,gl.UNSIGNED_BYTE,plantC);}
 gl.enable(gl.DEPTH_TEST);useP(P_QUAD);gl.bindBuffer(gl.ARRAY_BUFFER,QVBO);attr(P_QUAD,'aPos',3,5,0);attr(P_QUAD,'aUv',2,5,3);gl.uniformMatrix4fv(P_QUAD.u('uVP'),false,vp);
 const V=(x,y,z,u,v)=>[x,y,z,u,v],wq=(ax,az,bx,bz,y0,y1)=>[...V(ax,y1,az,0,0),...V(bx,y1,bz,1,0),...V(bx,y0,bz,1,1),...V(ax,y1,az,0,0),...V(bx,y0,bz,1,1),...V(ax,y0,az,0,1)];
 const draw=(arr,mode,r,g2,b)=>{gl.bufferData(gl.ARRAY_BUFFER,new Float32Array(arr),gl.DYNAMIC_DRAW);gl.uniform1f(P_QUAD.u('uMode'),mode);if(!mode)gl.uniform3f(P_QUAD.u('uCol'),r,g2,b);gl.drawArrays(gl.TRIANGLES,0,arr.length/5);};
 const{x0,x1,y0,y1,h}=PL;
 draw(wq(x0,y0,x1,y0,0,h),0,.91,.9,.87);draw(wq(x1,y1,x0,y1,0,h),0,.86,.85,.81);draw(wq(x0,y1,x0,y0,0,h),0,.88,.87,.83);draw(wq(x1,y0,x1,y1,0,h),0,.88,.87,.83);
 for(const u of[.18,.44,.72]){const nx=x0+(x1-x0)*u;draw(wq(nx,y0-.004,nx+.55,y0-.004,.0,.1),0,.16,.14,.12);draw(wq(nx+.05,y0-.006,nx+.5,y0-.006,.0,.035),0,.72,.6,.4);}
 for(const u of[.3,.6]){const nx=x0+(x1-x0)*u;draw(wq(nx+.5,y1+.004,nx,y1+.004,.0,.1),0,.16,.14,.12);}
 gl.activeTexture(gl.TEXTURE0);gl.bindTexture(gl.TEXTURE_2D,topT);gl.uniform1i(P_QUAD.u('uTex'),0);
 draw([...V(x0,h,y0,0,0),...V(x1,h,y0,1,0),...V(x1,h,y1,1,1),...V(x0,h,y0,0,0),...V(x1,h,y1,1,1),...V(x0,h,y1,0,1)],1);
 {useP(P_BILL);gl.bindBuffer(gl.ARRAY_BUFFER,QVBO);attr(P_BILL,'aPos',3,5,0);attr(P_BILL,'aUv',2,5,3);gl.uniformMatrix4fv(P_BILL.u('uVP'),false,vp);gl.activeTexture(gl.TEXTURE0);gl.uniform1i(P_BILL.u('uTex'),0);
  for(const o of UPR){if(!o.t)continue;const vx=px-o.x,vz=py-o.y,d=Math.hypot(vx,vz)||.01,ux=vx/d,uz=vz/d,Rx=uz,Rz=-ux,W=o.w/2,H=o.w*o.ar;gl.bindTexture(gl.TEXTURE_2D,o.t);
   const Q=(w,y,u,v)=>[o.x+Rx*w+ux*.01,PL.h-.01+y,o.y+Rz*w+uz*.01,u,v];gl.bufferData(gl.ARRAY_BUFFER,new Float32Array([...Q(-W,H,0,0),...Q(W,H,1,0),...Q(W,0,1,1),...Q(-W,H,0,0),...Q(W,0,1,1),...Q(-W,0,0,1)]),gl.DYNAMIC_DRAW);gl.drawArrays(gl.TRIANGLES,0,6);}}
 if(s>0){const vx=px-SP.x,vz=py-SP.y,d=Math.hypot(vx,vz)||.01,ux=vx/d,uz=vz/d,Rx=uz,Rz=-ux,W=.05,H=.2;
  useP(P_BILL);gl.bindBuffer(gl.ARRAY_BUFFER,QVBO);attr(P_BILL,'aPos',3,5,0);attr(P_BILL,'aUv',2,5,3);gl.uniformMatrix4fv(P_BILL.u('uVP'),false,vp);
  gl.activeTexture(gl.TEXTURE0);gl.bindTexture(gl.TEXTURE_2D,plantT);gl.uniform1i(P_BILL.u('uTex'),0);
  const P1=(w,y,u,v)=>[SP.x+Rx*w+ux*.01,h+y,SP.y+Rz*w+uz*.01,u,v];
  gl.bufferData(gl.ARRAY_BUFFER,new Float32Array([...P1(-W,H,0,0),...P1(W,H,1,0),...P1(W,0,1,1),...P1(-W,H,0,0),...P1(W,0,1,1),...P1(-W,0,0,1)]),gl.DYNAMIC_DRAW);gl.drawArrays(gl.TRIANGLES,0,6);}
 // ささやき(一度だけ): 台の近くで、芽がある程度育ったあとに
 if(!found&&!whispered&&s>.3&&Math.hypot(px-(PL.x0+PL.x1)/2,py-7.5)<8){quiet+=dt;if(quiet>14){whispered=true;const w=el('whisper');w.textContent='台の上は、撮った写真の並びと、同じだろうか。台の前でEnter。';w.style.opacity=1;setTimeout(()=>w.style.opacity=0,7000);}}}
function pickDai(sx,sy){ // タップした画面の位置に、いちばん近い台の上の物(芽を含む)
 const m=MAZE.vpm;if(!m)return null;const W=innerWidth,H=innerHeight,wl=castCenter();let best=null,bd=1e9;
 const cand=DAIOBJ.map(o=>({o,x:o.x,y:o.y,h:PL.h+(o.up?o.w*.5:.01)}));
 if(stageOf()>=.1)cand.push({o:{sprout:true},x:SP.x,y:SP.y,h:PL.h+.1});
 for(const c of cand){const X=c.x,Y=c.h,Z=c.y,cw=m[3]*X+m[7]*Y+m[11]*Z+m[15];if(cw<.05)continue;
  const nx=(m[0]*X+m[4]*Y+m[8]*Z+m[12])/cw,ny=(m[1]*X+m[5]*Y+m[9]*Z+m[13])/cw,qx=(nx*.5+.5)*W,qy=(1-(ny*.5+.5))*H;
  const wd=Math.hypot(c.x-px,c.y-py);if(wd>9||(wl&&wl.perp<wd-.2))continue;
  const d=Math.hypot(qx-sx,qy-sy);if(d<bd){bd=d;best=c;}}
 return best&&bd<110?best.o:null;}
function showDai(o){
 const lb=el('lb');lb.querySelector('img').src=P(o.photo).replace('縮小/','');const _tr=trHtml(o.no);lb.classList.toggle('txt',!!_tr);lb.querySelector('.tx').innerHTML=_tr;
 lb.querySelector('p').textContent=o.label+'(実際の写真。クリックで閉じる)';lb.classList.add('on');}
function sproutLook(force){
 const s=stageOf();if(s<.1)return false;const dx=SP.x-px,dy=SP.y-py,d=Math.hypot(dx,dy);if(d>(force?9:3.4))return false;
 if(!force){let da=Math.atan2(dy,dx)-pa;da=Math.atan2(Math.sin(da),Math.cos(da));if(Math.abs(da)>(d<1.6?.34:.2))return false;}
 const c=mkC(512,768);drawPlant(c,512,768,s,true);
 const lb=el('lb');lb.querySelector('img').src=c.toDataURL('image/png');lb.classList.add('txt');
 lb.querySelector('.tx').innerHTML='<small>台の上に、一本</small>撮った写真には、なかったもの。\n\n誰も置かなかった芽が、台の砂の上で伸びている。気づくためには、台をよく見る必要があった。\n\n野田幸江の作品は、人工物のウレタンの什器に、土や植物を置く。解説板は、そこに「人間の働きかけと、それを超えて生じるものとが共にある姿」を見る。ここで伸びたのは、その「超えて生じるもの」の側にいる。\n\n川内倫子の《4%》が向き合うのは、私たちが認識できる世界のごく一部と、その外にある世界。二つは「ひとつにはならないが、ともに存在している」(解説板)。見えないまま伸びていたものを、あなたは見た。\n\n(論考 §3・§4 と結びつく読み)';
 lb.querySelector('p').textContent='クリックで閉じる';lb.classList.add('on');
 if(!found){found=true;}return true;}

'''
PLINTH = PLINTH.replace('__EXTRA__', ',\n '.join(_EX))
cut('/* ================= 中庭のブラウン管', '/* ================= 歩く・描く', PLINTH)
rep("drawCrt(now,vp,eye);}", "drawPlinth(now,vp,eye);}")
rep("humUpdate();requestAnimationFrame(loop);", "requestAnimationFrame(loop);")
rep("el('beams').style.opacity=z==='D'?1:0;", "")
rep("if(Math.hypot(x-CRT.x,y-CRT.y)<.6)return false;return true;};",
    "if(x>PL.x0-.3&&x<PL.x1+.3&&y>PL.y0-.3&&y<PL.y1+.3)return false;return true;};")
rep("{const dx=px-CRT.x,dy=py-CRT.y,d=Math.hypot(dx,dy);if(d<.45&&d>1e-6){px=CRT.x+dx/d*.45;py=CRT.y+dy/d*.45;}}",
    "{const cx=Math.max(PL.x0,Math.min(PL.x1,px)),cy=Math.max(PL.y0,Math.min(PL.y1,py)),dx=px-cx,dy=py-cy,d=Math.hypot(dx,dy);if(d<.4){if(d>1e-6){px=cx+dx/d*.4;py=cy+dy/d*.4;}else{py=py<(PL.y0+PL.y1)/2?PL.y0-.4:PL.y1+.4;}}}")
out_lines = out.split('\n')
idx = [i for i, l in enumerate(out_lines) if 'const vx=CRT.x-px' in l]
assert len(idx) == 1
out_lines[idx[0]] = (" {let tn=-1e9,tf=1e9;const o=[px,py],dv=[rx,ry],lo=[PL.x0,PL.y0],hi=[PL.x1,PL.y1];let hit=true;" 
  "for(let k=0;k<2;k++){if(Math.abs(dv[k])<1e-9){if(o[k]<lo[k]||o[k]>hi[k])hit=false;}else{let a=(lo[k]-o[k])/dv[k],b=(hi[k]-o[k])/dv[k];if(a>b){const t=a;a=b;b=t;}tn=Math.max(tn,a);tf=Math.min(tf,b);}}"
  "if(hit&&tn<=tf&&tn>.05&&tn<perp&&tn<3.4){const hx=px+rx*tn;res={src:PSEG[Math.max(0,Math.min(PSEG.length-1,Math.floor((hx-PL.x0)/(PL.x1-PL.x0)*PSEG.length)))],perp:tn};}}")
out_lines[idx[0]] = ' '  # 台の写真は、物ごとに pickDai で選ぶ(区間ごとではない)
out = '\n'.join(out_lines)
rep("const WH=1,EYE=.5,ZI=", "let EYE=.5,eyeT=.5;const WH=1,ZI=")
rep("ZI={A:0,B:1,C:2,D:3,F:4}", "ZI={A:0,B:1,C:2,D:3,F:4,G:5}")
rep("uniform vec3 uFogC[5];uniform float uFogD[5];", "uniform vec3 uFogC[6];uniform float uFogD[6];")
rep("{A:700,B:1100,C:320,D:900,F:520}[z]", "{A:700,B:1100,C:320,D:900,F:520,G:420}[z]")   # 目の高さを変えられる(背伸び・しゃがむ)
rep("if(keys.v||keys.rc||keys.Home)recenter=true;", "if(keys.v||keys.rc||keys.Home){recenter=true;eyeT=.5;} if(keys.z||keys.eu)eyeT=Math.min(.95,eyeT+dt*.6);if(keys.x||keys.ed)eyeT=Math.max(.2,eyeT-dt*.6);EYE+=(eyeT-EYE)*Math.min(1,dt*10);")
rep('<button data-k="rc" title="視点を水平に戻す">⊙</button>', '<button data-k="ed" title="しゃがむ(X)">⤵</button><button data-k="eu" title="背伸び(Z)">⤴</button><button data-k="rc" title="視点と高さを戻す">⊙</button>')
rep("見上げ/見下げ R/F・縦ドラッグ", "見上げ/見下げ R/F・縦ドラッグ ・ 背伸び/しゃがむ Z/X")
rep("let px=1.5,py=1.5,pa=g[1][2]?Math.PI/2:0;", "let px=11.5,py=13.5,pa=-Math.PI/2;")
cut('const ZT={', 'const stand=', r'''const ZT={
 F:['入口 — 解説板','会場に掲げられていた文章を、機械で読み取って掲げている。'],
 A:['大広間 — 長い白い台','台のまわりを歩く。壁には川内倫子の写真。台の上は、野田幸江の作品のかたち。'],
 B:['奥の部屋','映像と、壁に付けられた作品。'],
 G:['庭 — 台の外で(創作)','会場にない区画。展示の素材と言葉から作った、もう一つの作品世界。']};
const CAP={F:'解説板は、読み取り(誤りを含む)。Enter で全文。',A:'壁の写真の前でEnter。台の前でEnterすると、その場所の実際の写真が出る。',B:'暗めの部屋。南の白い口から、庭(創作)へ出られる。',G:'ここは会場にない庭(創作)。北の戸口から戻れる。'};
''')
rep("const MS=13,spots=[];", "const MS=8,spots=[];")
rep("const ZC={A:'#e6c766',B:'#e6c766',C:'#e6c766',D:'#ffffff',F:'#e6c766'};", "const ZC={A:'#7a9fd8',B:'#b48ad8',C:'#7a9fd8',D:'#7a9fd8',F:'#7ad8b4',G:'#9ccf7a'};")
rep("{A:'#7a3a30',B:'#7a3a30',C:'#7a3a30',D:'#cfc6a8',F:'#7a3a30'}", "{A:'#3a4558',B:'#34304a',C:'#3a4558',D:'#3a4558',F:'#4a5060',G:'#3d5a3a'}")
rep("m.fillStyle='#bfe6ff';m.fillRect(CRT.x*MS-3,CRT.y*MS-2,6,4);m.fillStyle='#ff6b57';", "m.fillStyle='#ece9df';m.fillRect(PL.x0*MS,PL.y0*MS,(PL.x1-PL.x0)*MS,(PL.y1-PL.y0)*MS);m.fillStyle='#ff6b57';")
rep("function look(){if(el('lb').classList.contains('on')){el('lb').classList.remove('on');return;}",
    "function look(sx,sy){if(el('lb').classList.contains('on')){el('lb').classList.remove('on');return;}\n {const o=pickDai(sx===undefined?innerWidth/2:sx,sy===undefined?innerHeight/2:sy);if(o){if(o.sprout){if(sproutLook(true))return;}else{showDai(o);return;}}}\n if(sproutLook())return;")
rep("if(drag&&drag.moved<6&&performance.now()-drag.t<400)look();","if(drag&&drag.moved<6&&performance.now()-drag.t<400)look(e.clientX,e.clientY);")
rep("cv.addEventListener('pointerup',()=>{","cv.addEventListener('pointerup',e=>{")
rep('<div id="beams"><i></i><i></i><i></i></div>', '<div class="hud" id="whisper" style="left:50%;bottom:64px;transform:translateX(-50%);font-size:13px;color:#e8e4d4;background:#0007;padding:6px 14px;border-radius:5px;opacity:0;transition:opacity 1.6s;max-width:88vw;text-align:center"></div>')
rep("<title>迷宮(赤) — Linder: Goddess of the Mind</title>", "<title>迷宮 — それを生きる 川内倫子、野田幸江</title>")
out = re.sub(r'(<div class="hud" id="top"><a href="[^"]*">← 地図</a><b>)[^<]*(</b>)', r'\1それを生きる — 川内倫子、野田幸江\2', out, count=1)
rep("const kick=()=>{if(!AU.A){startAudio();el('snd').textContent='♪ 足音: あり';}};",
    "const amb=new Audio('環境音.m4a');amb.loop=true;amb.volume=.6;\nconst kick=()=>{if(!AU.A){startAudio();el('snd').textContent='♪ 環境音・足音: あり';}if(AU.on)amb.play().catch(()=>{});};\nel('snd').addEventListener('click',()=>{amb.muted=!AU.on;if(AU.on)amb.play().catch(()=>{});});")
rep('<script src="%E7%95%B0%E5%A4%89%E3%81%AE%E7%B4%A0.js"></script><script src="../../ghost/anomaly.js"></script>\n', '')
# 作品リスト(9274・9275)との結びつき。台の物は cat、壁の写真は WC(写真名 → 作品リストの行)で出す。
rep("lb.querySelector('p').textContent=o.label+'(実際の写真。クリックで閉じる)';lb.classList.add('on');}",
    "lb.querySelector('p').textContent=o.label+(o.cat?' — 作品リスト(野田幸江)の候補:'+o.cat+(o.cat.indexOf('未確定')<0?'(見た目からの推測)':''):'')+'(実際の写真。クリックで閉じる)';lb.classList.add('on');}")
rep("const tx=T[center.src],lb=el('lb');",
    "const tx=T[center.src],lb=el('lb');const wc=WC[center.src.split('/').pop()];")
WC = json.loads((DST / '作品リスト対応.json').read_text(encoding='utf-8')) if (DST / '作品リスト対応.json').exists() else {}
rep("const BOARDV=", "const WC=" + json.dumps(WC, ensure_ascii=False) + ";\nconst BOARDV=")
# 壁の写真の拡大時: 作品リストの行を、題の欄に出す
rep("lb.classList.toggle('txt',!!tx);lb.querySelector('.tx').innerHTML=tx?'<small>解説板の、機械による読み取り(誤りを含みます)</small>'+tx.replace(/[&<]/g,c=>c==='&'?'&amp;':'&lt;'):'';",
    "const _tr=trHtml(null,center.src.split('/').pop());lb.classList.toggle('txt',!!(tx||_tr));lb.querySelector('.tx').innerHTML=(tx?'<small>解説板の、機械による読み取り(誤りを含みます)</small>'+tx.replace(/[&<]/g,c=>c==='&'?'&amp;':'&lt;'):'')+(tx&&_tr?'\\n\\n':'')+_tr;")
rep("lb.querySelector('p').textContent='クリックで閉じる';lb.classList.add('on');}\nel('lb').addEventListener('click'",
    "lb.querySelector('p').textContent=(wc?wc+'(作品リストより)':'クリックで閉じる');lb.classList.add('on');}\nel('lb').addEventListener('click'")
# ===== 図鑑: 図の作品をタップすると、題・図の切り抜きの拡大・台の上の実際の写真が出る =====
ZKC = json.loads((DST / '図鑑切抜.json').read_text(encoding='utf-8')) if (DST / '図鑑切抜.json').exists() else {}
TRACE = json.loads((DST / '訪問者の痕跡.json').read_text(encoding='utf-8')) if (DST / '訪問者の痕跡.json').exists() else {'who': '', 'zukan': {}, 'wall': {}}
ZKDATA = json.loads((DST / '図鑑データ.json').read_text(encoding='utf-8')) if (DST / '図鑑データ.json').exists() else {'items': []}
ZKJS = r"""
const ZK=__ZK__,ZKC=__ZKC__,TR=__TR__;
// 訪問者の痕跡: 通りがかりの自然学者の覚え書き(創作)。keys の最初に見つかった感想を、読み物の形で返す
function trHtml(keys,wall){const e=a=>a.replace(/[&<]/g,c=>c==='&'?'&amp;':'&lt;');let t=null;
 if(wall)t=TR.wall[wall];else for(const k of (keys||[])){if(TR.zukan[k]){t=TR.zukan[k];break;}}
 return t?'<small style="color:#9fc7a0;display:block;margin-bottom:6px">訪問者の痕跡 — '+e(TR.who)+'</small>'+e(t):'';}
function openZukan(){
 let z=el('zk');
 if(!z){
  const st=document.createElement('style');st.textContent=`#zk{position:fixed;inset:0;z-index:60;background:#000c;display:none;flex-direction:column;align-items:center;padding:10px;box-sizing:border-box;gap:8px}
  #zk.on{display:flex}#zk .zm{position:relative;width:min(96vw,1500px,calc(58vh*${ZK.W/ZK.H}));aspect-ratio:${ZK.W}/${ZK.H};flex:none;background:#f7f4ec;border-radius:4px;overflow:hidden}
  #zk .zm img{width:100%;height:100%;display:block;pointer-events:none}
  #zk .zm button{position:absolute;border:2px solid transparent;border-radius:50%;background:transparent;cursor:pointer;padding:0}
  #zk .zm button:hover,#zk .zm button.sel{border-color:#ffd54a;background:#ffd54a33}
  #zk .zd{width:min(96vw,1100px);flex:1 1 0;min-height:150px;display:flex;gap:14px;background:#26272e;color:#eee;border-radius:6px;padding:12px;box-sizing:border-box;overflow:auto;font:14px/1.6 "Yu Gothic","Hiragino Sans",sans-serif}
  #zk .zc{width:200px;height:200px;flex:none;background-repeat:no-repeat;border:2px solid #fff;border-radius:6px}
  #zk .zr{width:200px;flex:none}#zk .zr img{width:200px;border-radius:6px;display:block}#zk .zr small{color:#aaa;display:block}
  #zk h3{margin:0 0 4px;font-size:18px}#zk .zb{background:#c9a227;color:#000;border:0;border-radius:4px;padding:6px 12px;cursor:pointer;margin-top:8px}
  #zk .zx{position:absolute;right:14px;top:10px;background:#0008;color:#fff;border:1px solid #888;border-radius:4px;font-size:18px;padding:2px 10px;cursor:pointer}`;
  document.head.appendChild(st);
  z=document.createElement('div');z.id='zk';
  z.innerHTML='<button class="zx">✕</button><div class="zm"><img src="図鑑.svg"></div><div class="zd"><div><h3>図鑑 — 野田幸江</h3>図の作品をタップすると、題と、台の上の実際の写真が出ます。茶色の枠が a-(素材)、青の枠が番号の作品。</div></div>';
  document.body.appendChild(z);
  const zm=z.querySelector('.zm'),zd=z.querySelector('.zd');
  const close=()=>z.classList.remove('on');
  z.querySelector('.zx').onclick=close;z.addEventListener('click',e=>{if(e.target===z)close();});
  addEventListener('keydown',e=>{if(e.key==='Escape'&&z.classList.contains('on')){e.stopPropagation();close();}},true);
  for(const it of ZK.items){const b=document.createElement('button');
   b.style.cssText=`left:${(it.cx-ZK.r)/ZK.W*100}%;top:${(it.cy-ZK.r)/ZK.H*100}%;width:${2*ZK.r/ZK.W*100}%;height:${2*ZK.r/ZK.H*100}%`;b.title=it.k+' '+it.t;if(!ZKC[it.k])b.style.border='2px dashed #8888';
   b.onclick=()=>{zm.querySelectorAll('button.sel').forEach(x=>x.classList.remove('sel'));b.classList.add('sel');
    const s=2.5,r=ZKC[it.k],o=r&&{png:r.png,photo:r.photo};
    const real=o?`<div class="zc" style="width:240px;height:240px;background:#e9e4d3 url(台/${o.png}.png) center/contain no-repeat"></div>`:`<div class="zc" style="background-image:url(IMG_9274.jpg);background-size:${1200*s}px auto;background-position:${-(it.px-40)*s}px ${-(it.py-40)*s}px"></div>`;
    zd.innerHTML=`${real}
     <div style="flex:1"><h3>${it.k}　${it.t.replace(/&/g,'&amp;').replace(/</g,'&lt;')}</h3>野田幸江 / 「それを生きる」の台の上の作品。<br><small style="color:#aaa">${o?'左は、会場の写真から切り抜いた、実際の作品(図録の位置と、台の写真の見た目からの推測)。':'左は、図録の図の切り抜き。この作品は、会場の写真のどこに写っているか、まだ決められていません。'}</small>
     ${o?`<br><button class="zb">台の前へ行く</button>`:''}</div>
     ${o?`<div class="zr"><img src="IMG_${o.photo}.jpg"><small>切り抜いた元の写真(IMG_${o.photo})</small></div>`:''}
     <div style="flex:1;border-left:1px solid #666;padding-left:12px;min-width:200px">${trHtml([it.k])||''}</div>`;
    const gb=zd.querySelector('.zb');if(gb)gb.onclick=()=>{close();let gx=25.5-(5+(it.px-68)/1020*15.5),gy=8.7;if(!stand(gx,gy)){gy=9.2;}px=gx;py=gy;pa=-Math.PI/2;pitch=-.8;eyeT=.85;recenter=false;};};
   zm.appendChild(b);}
 }
 z.classList.add('on');}
"""
rep("function look(sx,sy){", ZKJS.replace('__ZK__', json.dumps(ZKDATA, ensure_ascii=False, separators=(',', ':'))).replace('__ZKC__', json.dumps(ZKC, ensure_ascii=False, separators=(',', ':'))).replace('__TR__', json.dumps(TRACE, ensure_ascii=False, separators=(',', ':'))) + "\nfunction look(sx,sy){")
rep("center=castCenter();if(!center||!center.src||center.perp>4)return;", "center=castCenter();if(!center||!center.src||center.perp>4)return;if(center.src==='図鑑.svg'){openZukan();return;}")
# 図鑑.svg は、ページに埋め込む(サーバー ghost/server.mjs は .svg を配らないため、別ファイルとして読めない)
import base64 as _b64
_zk = DST / '図鑑.svg'
ZKURL = 'data:image/svg+xml;base64,' + _b64.b64encode(_zk.read_bytes()).decode() if _zk.exists() else ''
rep("const IM={};", "const ZKURL=" + json.dumps(ZKURL) + ";\nconst IM={};")
rep("IM[s]=await loadImg(s);", "IM[s]=await loadImg(s==='図鑑.svg'?ZKURL:s);")
rep('<div class="zm"><img src="図鑑.svg"></div>', '<div class="zm"><img src="\'+ZKURL+\'"></div>')
# タップした位置の先にある作品を開く(以前は、画面の中央の線の先だけを見ていたため、中央から外れた作品をタップすると、隣の板が開いていた)
rep("function castCenter(){ // 画面の中心に見えている作品(Enter で拡大するため)\n const rx=Math.cos(pa),ry=Math.sin(pa);",
    "function castCenter(da){ // 画面の中心(da があれば、そこから横にずらした向き)に見えている作品\n da=da||0;const rx=Math.cos(pa+da),ry=Math.sin(pa+da);")
rep("center=castCenter();if(!center||!center.src||center.perp>4)return;",
    "center=castCenter(sx===undefined?0:Math.atan((2*sx/innerWidth-1)*PLANE));if(!center||!center.src||center.perp>4)return;")

# ===== 庭(創作)=====
GARDEN = pathlib.Path(__file__).parent.joinpath('garden_world.js').read_text(encoding='utf-8')
rep("function drawWorld(", "var gS={st:[110,165,225],sh:[220,232,240],dim:[1,1,1],star:0,dap:0};function drawWorld(")
rep("const vec3 TOP[5]=vec3[5]", "uniform vec3 uST,uSH;uniform float uStar;const vec3 TOP[5]=vec3[5]")
rep("o=vec4(mix(HOR[uZone],TOP[uZone],k)/255.,1.);}",
    "vec3 Hc=HOR[uZone],Tc=TOP[uZone];if(uZone==3){Hc=uSH;Tc=uST;}vec3 cc=mix(Hc,Tc,k)/255.;if(uZone==3&&uStar>0.){vec2 sc=floor(vec2(atan(d.z,d.x)*260.,el*260.));float hs=fract(sin(dot(sc,vec2(12.9898,78.233)))*43758.5453);if(hs<.012&&el>.06)cc+=vec3(uStar*(.35+.5*fract(hs*97.)));}o=vec4(cc,1.);}")
rep("gl.uniform1i(P_SKY.u('uZone'),zn);", "gl.uniform1i(P_SKY.u('uZone'),zn);gardenUniforms(P_SKY);gl.uniform1f(P_SKY.u('uStar'),gS.star);")
rep("gl.uniform1i(P_FLOOR.u('uZone'),1);gl.drawArrays(gl.TRIANGLES,0,6);",
    "gl.uniform1i(P_FLOOR.u('uZone'),1);gl.activeTexture(gl.TEXTURE2);gl.bindTexture(gl.TEXTURE_2D,GT_TEX());gl.uniform1i(P_FLOOR.u('uGT'),2);gardenUniforms(P_FLOOR);gl.uniform3fv(P_FLOOR.u('uGD'),gS.dim);gl.uniform1f(P_FLOOR.u('uDap'),gS.dap);gl.activeTexture(gl.TEXTURE1);gl.drawArrays(gl.TRIANGLES,0,6);")
rep("function slide(){", "function slide0(){")
rep("if(x>PL.x0-.3&&x<PL.x1+.3&&y>PL.y0-.3&&y<PL.y1+.3)return false;return true;};", "if(x>PL.x0-.3&&x<PL.x1+.3&&y>PL.y0-.3&&y<PL.y1+.3)return false;return gardenFree(x,y);};")
rep("drawPlinth(now,vp,eye);}", "drawPlinth(now,vp,eye);drawGarden(now,vp,eye);}")
rep("function step(dt){", "function step(dt){gardenTick(dt);")
rep("function stepSound(z){const f={A:700,B:1100,C:320,D:900,F:520,G:420}[z];", "function stepSound(z){const f={A:700,B:1100,C:320,D:900,F:520,G:420}[z];if(z==='G'){gardenStep();return;}")
rep(" if(sproutLook())return;\n", " if(gardenLook(sx,sy))return;\n if(sproutLook())return;\n")
rep("/* ================= 歩く・描く", GARDEN + "\n/* ================= 歩く・描く")
(DST / '迷宮.html').write_text(out, encoding='utf-8')
print(len(out), 'bytes')
