# 川内展: 台の物の切り抜きと、図録(野田)の作品を、人が結ぶ HTML(図録マッチング.html)を作る。
# 出力はアルバム側(展覧会の写真を含む)に置き、公開しない。
import json, re, pathlib
from PIL import Image, ImageOps
DST = pathlib.Path('D:/Constellation_Album/2026/それを生きる 川内倫子、野田幸江')
zk = json.loads((DST / '図鑑データ.json').read_text(encoding='utf-8'))
src = pathlib.Path(__file__).with_name('make_kawauchi.py').read_text(encoding='utf-8')
block = src[src.index('const DAIOBJ=['):src.index('for(const o of DAIOBJ)')]
cut = []
for m in re.finditer(r"\{k:'(\w+)'[^{}]*?photo:'(\d+)',label:'([^']*)'(?:,no:(\[[^\]]*\]))?", block):
    k, photo, label, no = m.groups()
    cut.append({'id': f'{k}#{len([c for c in cut if c["k"] == k]) + 1}', 'k': k, 'photo': photo, 'label': label, 'no': json.loads((no or '[]').replace("'", '"'))})
# 図録の切り抜き(小)
(DST / '図録切抜').mkdir(exist_ok=True)
orig = ImageOps.exif_transpose(Image.open(DST / 'IMG_9274.jpg')).convert('RGB'); K = orig.width / 1200
for it in zk['items']:
    px, py, r = it['px'], it['py'], 24
    orig.crop((int((px - r) * K), int((py - r) * K), int((px + r) * K), int((py + r) * K))).resize((120, 120)).save(DST / '図録切抜' / (it['k'] + '.jpg'), quality=75)
html = r'''<!DOCTYPE html><html lang="ja"><head><meta charset="utf-8"><meta name="robots" content="noindex,nofollow">
<meta http-equiv="Content-Security-Policy" content="default-src 'self' data:; img-src 'self' data:; style-src 'unsafe-inline'; script-src 'unsafe-inline'">
<title>台の物と図録を結ぶ(私的)</title>
<style>
*{-webkit-user-drag:none}body{margin:0;font:14px sans-serif;background:#1c1d22;color:#eee;display:flex;height:100vh}
#L{width:330px;background:#26272e;overflow:auto;padding:8px;box-sizing:border-box}#R{flex:1;overflow:auto;padding:8px}
.cut{display:flex;gap:8px;align-items:center;padding:5px;border:2px solid transparent;border-radius:6px;cursor:pointer;margin-bottom:4px;background:#2f313b}
.cut.sel{border-color:#ffd54a;background:#3b3a28}.cut .im{width:72px;height:72px;background:#e9e4d3 center/contain no-repeat;border-radius:4px;flex:none}
.cut .ph{width:72px;height:54px;object-fit:cover;border-radius:4px;flex:none}.cut small{color:#bbb;display:block;line-height:1.4}.cut b{color:#ffd54a}
#grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(150px,1fr));gap:6px}
.card{background:#2f313b;border:2px solid transparent;border-radius:6px;padding:4px;cursor:pointer;position:relative}
.card img{width:100%;display:block;border-radius:4px}.card .t{font-size:12px;line-height:1.35;margin-top:3px}.card b{color:#7cc0ff}.card.a b{color:#e8a35a}
.card.mine{border-color:#ffd54a}.card .tag{position:absolute;right:4px;top:4px;background:#ffd54a;color:#000;font-size:11px;padding:1px 5px;border-radius:8px}
.card.other{opacity:.45}.card .tag.o{background:#888;color:#fff}
button{background:#3a3c48;color:#eee;border:1px solid #555;border-radius:4px;padding:5px 9px;margin:2px;cursor:pointer}small.h{color:#aaa;line-height:1.5;display:block;margin:4px 0}
textarea{width:100%;height:110px;background:#111;color:#9f9;font-size:11px;box-sizing:border-box}
</style></head><body>
<div id="L"><small class="h">使い方: 左の切り抜きを選び、右の図録の作品を押すと、その作品と結びます(複数可、もう一度押すと外れます)。黄色の枠が、選んだ切り抜きに結んだ作品。灰色の「他」は、別の切り抜きに結んだもの。自動で保存されます。</small>
<div id="cuts"></div><button id="copy">結果をコピー</button><button id="reset">最初の推測に戻す</button><textarea id="out" readonly></textarea></div>
<div id="R"><div id="grid"></div></div>
<script>
if(!/^(localhost|127\.0\.0.1)$/.test(location.hostname)&&location.protocol!=='file:')document.body.innerHTML='このページは私的利用のためここでは開けません';
const CUT=__CUT__,ITEMS=__ITEMS__;let sel=CUT[0].id;
const init=()=>Object.fromEntries(CUT.map(c=>[c.id,c.no.slice()]));
let M=JSON.parse(localStorage.getItem('cstl-match')||'null')||init();
const save=()=>{localStorage.setItem('cstl-match',JSON.stringify(M));document.getElementById('out').value=JSON.stringify(CUT.map(c=>({切り抜き:c.k,写真:'IMG_'+c.photo,名前:c.label,図録の番号:M[c.id]})),null,1);};
function draw(){const L=document.getElementById('cuts');L.innerHTML='';
 for(const c of CUT){const d=document.createElement('div');d.className='cut'+(c.id===sel?' sel':'');
  d.innerHTML=`<div class="im" style="background-image:url(台/${c.k}.png)"></div><div><b>${c.label}</b><small>${c.k} / 写真 ${c.photo}</small><small>結んだ番号: ${M[c.id].join('、')||'(なし)'}</small></div><img class="ph" src="配置用/IMG_${c.photo}.jpg">`;
  d.onclick=()=>{sel=c.id;draw();};L.appendChild(d);}
 const G=document.getElementById('grid');G.innerHTML='';
 for(const it of ITEMS){const own=Object.keys(M).find(id=>M[id].includes(it.k));const d=document.createElement('div');
  d.className='card'+(it.k.startsWith('a-')?' a':'')+(own===sel?' mine':own?' other':'');
  const oc=own&&own!==sel?CUT.find(c=>c.id===own).label:'';
  d.innerHTML=`<img src="図録切抜/${it.k}.jpg"><div class="t"><b>${it.k}</b> ${it.t.replace(/&/g,'&amp;').replace(/</g,'&lt;')}</div>${own===sel?'<span class="tag">結んだ</span>':own?`<span class="tag o">他:${oc}</span>`:''}`;
  d.onclick=()=>{const a=M[sel];const i=a.indexOf(it.k);if(i>=0)a.splice(i,1);else{for(const id in M)M[id]=M[id].filter(x=>x!==it.k);a.push(it.k);}save();draw();};G.appendChild(d);}
 save();}
document.getElementById('copy').onclick=()=>{const o=document.getElementById('out');o.select();document.execCommand('copy');};
document.getElementById('reset').onclick=()=>{if(confirm('最初の推測に戻しますか?')){M=init();draw();}};
draw();
</script></body></html>'''
html = html.replace('__CUT__', json.dumps(cut, ensure_ascii=False)).replace('__ITEMS__', json.dumps([{'k': i['k'], 't': i['t']} for i in zk['items']], ensure_ascii=False))
(DST / '図録マッチング.html').write_text(html, encoding='utf-8')
print(len(cut), '切り抜き', len(zk['items']), '作品')
