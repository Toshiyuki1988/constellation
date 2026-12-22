# 図鑑の単体モック(3D 空間なしで、図鑑の見た目と操作だけを確かめる)。出力はアルバム側に置く(公開しない)。
import base64, json, pathlib
D = pathlib.Path('D:/Constellation_Album/2026/それを生きる 川内倫子、野田幸江')
zk = json.loads((D / '図鑑データ.json').read_text(encoding='utf-8')); zkc = json.loads((D / '図鑑切抜.json').read_text(encoding='utf-8'))
svg = 'data:image/svg+xml;base64,' + base64.b64encode((D / '図鑑.svg').read_bytes()).decode()
html = r'''<!DOCTYPE html><html lang="ja"><head><meta charset="utf-8"><meta name="robots" content="noindex,nofollow">
<meta http-equiv="Content-Security-Policy" content="default-src 'self' data:; img-src 'self' data:; style-src 'unsafe-inline'; script-src 'unsafe-inline'">
<title>図鑑のモック(私的)</title><style>
body{margin:0;background:#1c1d22;color:#eee;font:14px/1.6 "Yu Gothic","Hiragino Sans",sans-serif;display:flex;flex-direction:column;align-items:center;gap:8px;padding:10px;box-sizing:border-box;min-height:100vh}
.zm{position:relative;width:min(96vw,1500px,calc(58vh*__AR__));aspect-ratio:__W__/__H__;background:#f7f4ec;border-radius:4px;overflow:hidden;flex:none}.zm img{width:100%;height:100%;display:block;pointer-events:none}
.zm button{position:absolute;border:2px solid transparent;border-radius:50%;background:transparent;cursor:pointer;padding:0}.zm button:hover,.zm button.sel{border-color:#ffd54a;background:#ffd54a33}
.zd{width:min(96vw,1100px);flex:1 1 0;min-height:180px;display:flex;gap:14px;background:#26272e;border-radius:6px;padding:12px;box-sizing:border-box;overflow:auto}
.zc{width:240px;height:240px;flex:none;border:2px solid #fff;border-radius:6px;background-repeat:no-repeat}.zr{width:220px;flex:none}.zr img{width:220px;border-radius:6px;display:block}small{color:#aaa}h3{margin:0 0 4px;font-size:18px}
#cov{color:#ffd54a}</style></head><body>
<div id="cov"></div><div class="zm" id="zm"><img src="__SVG__"></div><div class="zd" id="zd"><div><h3>図鑑 — 野田幸江(モック)</h3>図の丸を押すと、会場の写真から切り抜いた作品が出ます。点線の丸は、まだ会場の写真に結べていない作品です。</div></div>
<script>
if(!/^(localhost|127\.0\.0\.1)$/.test(location.hostname)&&location.protocol!=='file:')document.body.innerHTML='このページは私的利用のためここでは開けません';
const ZK=__ZK__,ZKC=__ZKC__;const zm=document.getElementById('zm'),zd=document.getElementById('zd');
document.getElementById('cov').textContent=`会場の写真に結べた作品: ${ZK.items.filter(i=>ZKC[i.k]).length} / ${ZK.items.length}`;
for(const it of ZK.items){const b=document.createElement('button');
 b.style.cssText=`left:${(it.cx-ZK.r)/ZK.W*100}%;top:${(it.cy-ZK.r)/ZK.H*100}%;width:${2*ZK.r/ZK.W*100}%;height:${2*ZK.r/ZK.H*100}%`;b.title=it.k+' '+it.t;if(!ZKC[it.k])b.style.border='2px dashed #8888';
 b.onclick=()=>{zm.querySelectorAll('button.sel').forEach(x=>x.classList.remove('sel'));b.classList.add('sel');const r=ZKC[it.k],s=2.5;
  zd.innerHTML=(r?`<div class="zc" style="background:#e9e4d3 url(台/${r.png}.png) center/contain no-repeat"></div>`:`<div class="zc" style="background-image:url(IMG_9274.jpg);background-size:${1200*s}px auto;background-position:${-(it.px-40)*s}px ${-(it.py-40)*s}px"></div>`)+
  `<div style="flex:1"><h3>${it.k}　${it.t.replace(/&/g,'&amp;').replace(/</g,'&lt;')}</h3>野田幸江 / 「それを生きる」の台の上の作品。<br><small>${r?'左は、会場の写真から切り抜いた、実際の作品(図録の位置と、台の写真の見た目からの推測)。':'左は、図録の図の切り抜き。この作品は、会場の写真のどこに写っているか、まだ決められていません。'}</small></div>`+
  (r?`<div class="zr"><img src="IMG_${r.photo}.jpg"><small>切り抜いた元の写真(IMG_${r.photo})</small></div>`:'');};
 zm.appendChild(b);}
</script></body></html>'''
html = html.replace('__SVG__', svg).replace('__AR__', str(zk['W'] / zk['H'])).replace('__W__', str(zk['W'])).replace('__H__', str(zk['H'])).replace('__ZK__', json.dumps(zk, ensure_ascii=False)).replace('__ZKC__', json.dumps(zkc, ensure_ascii=False))
(D / '図鑑モック.html').write_text(html, encoding='utf-8'); print('図鑑モック.html', len(zkc), '/', len(zk['items']))
