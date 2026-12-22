# 川内展: 図録(野田)の図と台の写真を並べ、要素を丸で囲んで、人が結ぶ HTML(図録つなぎ.html)を作る。
# 出力はアルバム側(展覧会の写真を含む)に置き、公開しない。
import pathlib
from PIL import Image, ImageOps
DST = pathlib.Path('D:/Constellation_Album/2026/それを生きる 川内倫子、野田幸江')
(DST / '配置用2').mkdir(exist_ok=True)
PH = [n for n in range(9279, 9313) if n not in (9280, 9281, 9282, 9283, 9284, 9285, 9286, 9287, 9299, 9300, 9305) and (DST / f'IMG_{n}.jpg').exists()]
for n in PH:
    out = DST / '配置用2' / f'IMG_{n}.jpg'
    if not out.exists():
        im = ImageOps.exif_transpose(Image.open(DST / f'IMG_{n}.jpg')).convert('RGB'); im.thumbnail((1400, 1400)); im.save(out, quality=78)
html = r'''<!DOCTYPE html><html lang="ja"><head><meta charset="utf-8"><meta name="robots" content="noindex,nofollow">
<meta http-equiv="Content-Security-Policy" content="default-src 'self' data:; img-src 'self' data:; style-src 'unsafe-inline'; script-src 'unsafe-inline'">
<title>図録と台の写真をつなぐ(私的)</title>
<style>
*{-webkit-user-drag:none;user-select:none;-webkit-user-select:none}body{margin:0;font:14px sans-serif;background:#1c1d22;color:#eee;display:flex;flex-direction:column;height:100vh}
#bar{padding:6px 8px;background:#26272e;display:flex;gap:10px;align-items:center;flex-wrap:wrap}#st{color:#ffd54a}
#panes{flex:1;display:flex;min-height:0}.pane{flex:1;overflow:auto;background:#111;border-right:2px solid #333;position:relative}
svg{display:block;touch-action:none;cursor:crosshair}.pane h4{position:sticky;left:0;top:0;margin:0;padding:3px 8px;background:#000a;font-size:12px;z-index:2;width:max-content}
#strip{display:flex;gap:4px;padding:4px;overflow-x:auto;background:#26272e}#strip img{height:54px;border:2px solid transparent;cursor:pointer;flex:none}#strip img.on{border-color:#ffd54a}#strip img.has{outline:2px solid #6c6}
button,select{background:#3a3c48;color:#eee;border:1px solid #555;border-radius:4px;padding:4px 9px;cursor:pointer}
#bot{display:flex;gap:8px;height:150px;background:#26272e;padding:6px;box-sizing:border-box}#lst{flex:1;overflow:auto;font-size:12px}#lst div{display:flex;gap:6px;align-items:center;padding:1px 0}
#lst input{width:90px;background:#111;color:#fff;border:1px solid #555;border-radius:3px}#out{width:34%;background:#111;color:#9f9;font-size:11px}
.dot{display:inline-block;width:12px;height:12px;border-radius:50%}
</style></head><body>
<div id="bar"><b>図録と台の写真をつなぐ</b>
<span>拡大 <select id="zoom"><option selected>1</option><option>2</option><option>3</option><option>4</option></select></span>
<button id="del">選択した丸を消す(Delete)</button><button id="copy">結果をコピー</button><span id="st"></span>
<small style="color:#aaa">使い方: 左右とも、囲みたい要素の中心から外へドラッグして丸を描く → 左の丸を押して選び、右の丸を押すと結ぶ(逆も可。もう一度で外れる)。丸を押すと選べる。</small></div>
<div id="panes"><div class="pane" id="PL"><h4>図録(野田)の図</h4><svg id="sl"></svg></div><div class="pane" id="PR"><h4 id="hr"></h4><svg id="sr"></svg></div></div>
<div id="strip"></div>
<div id="bot"><div id="lst"></div><textarea id="out" readonly></textarea></div>
<script>
if(!/^(localhost|127\.0\.0\.1)$/.test(location.hostname)&&location.protocol!=='file:')document.body.innerHTML='このページは私的利用のためここでは開けません';
const PH=__PH__,NS='http://www.w3.org/2000/svg',COL=['#ff5a5a','#ffb03b','#7bd36b','#3bc9db','#6d8cff','#c06dff','#ff6dc0','#b5e61d','#ff8a4b','#4be3a3'];
let S=JSON.parse(localStorage.getItem('cstl-link')||'null')||{c:[],l:[],n:1};// c: {id,pane:'plan'|'<写真>',x,y,r(画像の幅に対する割合),label}
let photo=PH[0],sel=null,dim={plan:[1200,900]};
const save=()=>localStorage.setItem('cstl-link',JSON.stringify(S));
const imgOf=p=>p==='plan'?'配置用/plan_9274.jpg':`配置用2/IMG_${p}.jpg`;
const cols=id=>{const m=S.c.filter(c=>c.pane==='plan');return COL[(m.findIndex(c=>c.id===id)+COL.length*9)%COL.length];};
const planOf=id=>S.l.filter(([a,b])=>a===id||b===id).map(([a,b])=>a===id?b:a).map(x=>S.c.find(c=>c.id===x)).filter(c=>c&&c.pane==='plan');
const nm=c=>c.label||('○'+(S.c.filter(q=>q.pane==='plan').indexOf(c)+1));
function el(n,a,p){const e=document.createElementNS(NS,n);for(const k in a)e.setAttribute(k,a[k]);p&&p.appendChild(e);return e;}
function load(p){return new Promise(r=>{if(dim[p])return r();const i=new Image();i.onload=()=>{dim[p]=[i.naturalWidth,i.naturalHeight];r();};i.src=imgOf(p);});}
async function draw(){await load(photo);const z=+document.getElementById('zoom').value;
 for(const [svg,p] of [[document.getElementById('sl'),'plan'],[document.getElementById('sr'),photo]]){
  const [W,H]=dim[p],w=Math.round((innerWidth/2-4)*z);svg.setAttribute('viewBox',`0 0 ${W} ${H}`);svg.setAttribute('width',w);svg.setAttribute('height',Math.round(w*H/W));svg.dataset.p=p;svg.innerHTML='';
  el('image',{href:imgOf(p),x:0,y:0,width:W,height:H},svg);
  for(const c of S.c.filter(c=>c.pane===p)){const cx=c.x*W,cy=c.y*W,r=c.r*W,link=p==='plan'?[c]:planOf(c.id),on=sel===c.id;
   const color=p==='plan'?cols(c.id):(link[0]?cols(link[0].id):'#999');const cir=el('circle',{cx,cy,r,fill:on?'#ffd54a33':'#00000010',stroke:on?'#fff':color,'stroke-width':on?W/260:W/380,'stroke-dasharray':(p!=='plan'&&!link.length)?W/120+' '+W/200:''},svg);
   cir.dataset.id=c.id;const t=el('text',{x:cx+r*.7,y:cy-r*.7,fill:color,'font-size':W/55,'font-weight':'bold','paint-order':'stroke',stroke:'#000','stroke-width':W/200},svg);
   t.textContent=p==='plan'?nm(c):(link.map(nm).join('・')||'');}
 }
 document.getElementById('hr').textContent='台の写真 IMG_'+photo;
 const st=document.getElementById('strip');st.innerHTML='';PH.forEach(n=>{const i=document.createElement('img');i.src=imgOf(n);i.className=(n===photo?'on ':'')+(S.c.some(c=>c.pane===n)?'has':'');i.onclick=()=>{photo=n;sel=null;draw();};i.title=n;st.appendChild(i);});
 const pl=S.c.filter(c=>c.pane==='plan');document.getElementById('lst').innerHTML=pl.length?pl.map(c=>`<div><span class="dot" style="background:${cols(c.id)}"></span><input data-id="${c.id}" value="${c.label||''}" placeholder="番号(例 a-4)"> 写真の丸: ${S.l.filter(([a,b])=>a===c.id||b===c.id).length}</div>`).join(''):'図録の図に丸を描くと、ここに並びます(番号を入れると、わかりやすくなります)。';
 document.querySelectorAll('#lst input').forEach(i=>{i.oninput=()=>{S.c.find(c=>c.id==i.dataset.id).label=i.value;save();out();};i.onchange=draw;});
 document.getElementById('st').textContent=sel?'選択中: '+(()=>{const c=S.c.find(c=>c.id===sel);return c.pane==='plan'?'図録の '+nm(c)+'(右の写真の丸を押すと結ぶ)':'写真の丸(左の図録の丸を押すと結ぶ)';})():'';
 out();save();}
function out(){document.getElementById('out').value=JSON.stringify({丸:S.c.map(c=>({id:c.id,場所:c.pane==='plan'?'図録':'IMG_'+c.pane,x:+c.x.toFixed(4),y:+(c.y).toFixed(4),半径:+c.r.toFixed(4),番号:c.label||''})),つなぎ:S.l},null,0);}
function pt(svg,e){const p=svg.createSVGPoint();p.x=e.clientX;p.y=e.clientY;const q=p.matrixTransform(svg.getScreenCTM().inverse());return q;}
for(const svg of [document.getElementById('sl'),document.getElementById('sr')]){
 svg.addEventListener('dragstart',e=>e.preventDefault());
 svg.addEventListener('pointerdown',e=>{e.preventDefault();const p=svg.dataset.p,[W]=dim[p],hit=e.target.dataset&&e.target.dataset.id;
  if(hit){const c=S.c.find(c=>c.id==hit),cur=sel&&S.c.find(c=>c.id===sel);
   if(cur&&(cur.pane==='plan')!==(c.pane==='plan')){const [a,b]=cur.pane==='plan'?[cur.id,c.id]:[c.id,cur.id];const i=S.l.findIndex(q=>q[0]===a&&q[1]===b);if(i>=0)S.l.splice(i,1);else S.l.push([a,b]);}
   sel=c.id;draw();return;}
  const s=pt(svg,e);let cir=el('circle',{cx:s.x,cy:s.y,r:1,fill:'#ffd54a33',stroke:'#ffd54a','stroke-width':W/380},svg);svg.setPointerCapture(e.pointerId);
  const mv=ev=>{const q=pt(svg,ev);cir.setAttribute('r',Math.hypot(q.x-s.x,q.y-s.y));};
  const up=ev=>{svg.removeEventListener('pointermove',mv);svg.removeEventListener('pointerup',up);const q=pt(svg,ev),r=Math.hypot(q.x-s.x,q.y-s.y);
   if(r>W/200){const c={id:S.n++,pane:p,x:s.x/W,y:s.y/W,r:r/W,label:''};S.c.push(c);sel=c.id;}draw();};
  svg.addEventListener('pointermove',mv);svg.addEventListener('pointerup',up);});}
function del(){if(!sel)return;S.c=S.c.filter(c=>c.id!==sel);S.l=S.l.filter(([a,b])=>a!==sel&&b!==sel);sel=null;draw();}
document.getElementById('del').onclick=del;addEventListener('keydown',e=>{if((e.key==='Delete')&&!/INPUT/.test(document.activeElement.tagName))del();});
document.getElementById('zoom').onchange=draw;document.getElementById('copy').onclick=()=>{const o=document.getElementById('out');o.select();document.execCommand('copy');};
draw();
</script></body></html>'''
html = html.replace('__PH__', str(PH))
(DST / '図録つなぎ.html').write_text(html, encoding='utf-8'); print('写真', len(PH))
