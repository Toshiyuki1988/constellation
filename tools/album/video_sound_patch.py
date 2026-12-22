"""映像の近くでだけ鳴る音を、迷宮ページへ埋め込む(コードだけ。音声・配置の設定はアルバム側 `音/映像の音.json`)。
設定: {"file":"映像の音","imgs":["作品の写真の stem(部分一致)",...],"near":1.8,"far":6.5,"vol":.32,"floor":0}
音声ファイル `<file>.m4a|.mp3|.wav|.ogg` が展覧会フォルダの `音/` にある時だけ鳴る。無ければ何もしない。冪等。
使い方: python video_sound_patch.py "<展覧会フォルダ名>" """
import json, pathlib, sys
A = pathlib.Path('D:/Constellation_Album/2026') / sys.argv[1]
page = A / '迷宮.html'
cfg = json.loads((A / '音' / '映像の音.json').read_text(encoding='utf-8'))
B, E = '<!--VSND-BEGIN-->', '<!--VSND-END-->'
s = page.read_text(encoding='utf-8')
if B in s: s = s[:s.index(B)] + s[s.index(E) + len(E):]
js = """(function(){const C=%s;
let au=null,started=false,vol=0;
const near=()=>{const M=window.MAZE;if(!M||!M.items)return 99;const p=M.pos();let d=99;
 for(const it of M.items){if(!C.imgs.some(k=>decodeURIComponent(it.img||'').indexOf(k)>=0))continue;const q=Math.hypot(it.x-p.x,it.y-p.y);if(q<d)d=q;}return d;};
const exts=['m4a','mp3','wav','ogg'];
const start=()=>{if(started)return;started=true;let i=0;
 const tryNext=()=>{if(i>=exts.length){au=null;return;}const a=new Audio('音/'+encodeURIComponent(C.file)+'.'+exts[i++]);a.loop=true;a.volume=0;
  a.addEventListener('error',tryNext,{once:true});a.play().then(()=>{au=a;}).catch(()=>{});};tryNext();};
['keydown','pointerdown','touchstart'].forEach(ev=>addEventListener(ev,start,{once:false,passive:true}));
setInterval(()=>{if(!au)return;const on=!(window.MAZE&&window.MAZE.snd&&window.MAZE.snd.on&&!window.MAZE.snd.on());
 const d=near();let t=on?Math.max(0,Math.min(1,1-(d-C.near)/(C.far-C.near))):0;t=t*t*(3-2*t);t=on?(C.floor||0)+(1-(C.floor||0))*t:0;
 vol+=(t*C.vol-vol)*.25;try{au.volume=Math.max(0,Math.min(1,vol));}catch(e){}},120);})();""" % json.dumps(cfg, ensure_ascii=False)
s = s.replace('</body>', B + '<script>' + js + '</script>' + E + '\n</body>', 1)
page.write_text(s, encoding='utf-8')
print('映像の音の部品を埋め込みました。音声:', [p.name for p in (A / '音').glob(cfg['file'] + '.*') if p.suffix != '.json'] or 'まだ無い(置かれた時だけ鳴る)')
