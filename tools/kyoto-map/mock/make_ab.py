# 4 案の template.html から、A(ふだん)+ B(星座)の template_ab.html を作って map2026-ab.html に組み立てる
import pathlib, re
here = pathlib.Path(__file__).parent
s = (here / 'template.html').read_text(encoding='utf-8')

def sub(old, new, count=1):
    global s
    assert s.count(old) >= 1, old
    s = s.replace(old, new, count)

# テーマは A と B だけ
a, b = s.index(' C:{name:'), s.index("let M='A'")
s = s[:a].rstrip().rstrip(',') + '};\n' + s[b:]
sub("#note{", "#days{position:fixed;left:50%;bottom:88px;transform:translateX(-50%);display:none;gap:6px;z-index:2;white-space:nowrap}\n#days button,#card button{font:12px 'IBM Plex Mono','Zen Kaku Gothic New';background:#fff;border:1px solid #0003;border-radius:3px;padding:5px 10px;cursor:pointer}\n#days button.on{background:#000;color:#fff}\n#card button{display:block;width:100%;margin-top:8px}\n.toolbar button.on{background:#000;color:#fff;border-radius:4px}\n#note{")
sub('<div id="card"></div><div id="note"></div>', '<div id="card"></div><div id="days"></div><div id="note"></div>')
sub('<button><b>⋰</b>結ぶ</button>', '<button id="star"><b>✦</b>星座</button>')

# 「見た」の記録(このブラウザの中だけ)。見本の日は実際の記録ではない
sub("function map(t){", """const KEY='map2026-mock-visits';
let visits={};try{visits=JSON.parse(localStorage.getItem(KEY))||{};}catch(e){}
const d0=new Date(),TODAY=[d0.getFullYear(),d0.getMonth()+1,d0.getDate()].map(n=>String(n).padStart(2,'0')).join('-'),SAMPLE='見本の日';
visits[SAMPLE]=['八竹庵','誉田屋','京都文化博物館','嶋臺','ygion','京セラ'].map(q=>D.points.find(p=>p[2]==='kg'&&p[3].includes(q))).filter(Boolean).map(p=>p[3]);
let day=SAMPLE,sky=false,t0=0;
const byName=n=>D.points.find(p=>p[3]===n&&['kg','list'].includes(p[2]))||D.points.find(p=>p[3]===n);
const seen=()=>new Set(Object.values(visits).flat());
function save(){const o={...visits};delete o[SAMPLE];try{localStorage.setItem(KEY,JSON.stringify(o));}catch(e){}}
function starShape(x,y,R){g.fillStyle='#000';g.beginPath();for(let i=0;i<8;i++){const a=i*Math.PI/4-Math.PI/2,r=i%2?R*.24:R;g.lineTo(x+r*Math.cos(a),y+r*Math.sin(a));}g.closePath();g.fill();}
function constellation(at){ // 選んだ日の会場を、見た順に結ぶ
 const pts=(visits[day]||[]).map(byName).filter(Boolean).map(at),k=Math.min(1,(performance.now()-t0)/900)*(pts.length-1);
 g.strokeStyle='#000';g.lineWidth=1.2;g.beginPath();
 pts.forEach(([x,y],i)=>{if(!i)g.moveTo(x,y);else if(i<=k)g.lineTo(x,y);else if(i-1<k){const [px,py]=pts[i-1],f=k-i+1;g.lineTo(px+(x-px)*f,py+(y-py)*f);}});g.stroke();
 const used=[];pts.forEach(([x,y],i)=>{g.save();g.shadowColor='#fff';g.shadowBlur=8;starShape(x,y,13);g.restore();
  const n=used.filter(([a,b])=>Math.hypot(a-x,b-y)<20).length;used.push([x,y]);
  text(String(i+1),x-14-n*13,y-20,'#000','700 12px "IBM Plex Mono",monospace');
  text(visits[day][i],x,y+13,'#000','700 12px "Zen Kaku Gothic New"');});
 if(k<pts.length-1)draw();
}
function days(){const box=document.getElementById('days');box.textContent='';box.style.display=sky?'flex':'none';
 for(const k of Object.keys(visits)){if(!visits[k].length)continue;const b=document.createElement('button');b.textContent=k+'('+visits[k].length+')';b.classList.toggle('on',k===day);b.onclick=()=>{day=k;t0=performance.now();days();draw();};box.append(b);}}
function setSky(v){sky=v;M=v?'B':'A';t0=performance.now();document.getElementById('star').classList.toggle('on',v);card.style.display='none';
 document.getElementById('note').textContent=v?'星座: その日に見た順で会場がつながる。':'ふだんの地図。会場を開いて「見た」を押すと星になる。';days();draw();}
function map(t){""")

# B の常時の線は消す。星座の時は会場の名前と印を薄くする
s = re.sub(r" if\(t\.aster\)\{g\.strokeStyle='#0007'.*?\n", "", s)
sub("for(const p of D.points){const [,,kind,name,rank]=p;if(!on[kind])continue;", "const mine=seen(),today=new Set(sky?visits[day]:[]);g.globalAlpha=sky?.28:1;\n for(const p of D.points){const [,,kind,name,rank]=p;if(!on[kind]||today.has(name))continue;")
sub("  mark(t,kind,x,y);boxes.push", "  if(!sky&&mine.has(name))starShape(x,y,9);else mark(t,kind,x,y);boxes.push")
sub(" if(D.door&&on.kg){const x=D.door[0]", " g.globalAlpha=1;if(sky){for(const n of today){const p=byName(n);if(p){const [x,y]=at(p);hits.unshift({x,y,hw:12,hh:12,p});}}constellation(at);}\n if(D.door&&on.kg&&!sky){const x=D.door[0]")
sub("door={x:x+58,y:y-52};", "door={x:x+58,y:y-52};", 1)
sub("raf=0;const t=T[M]", "raf=0;door=null;const t=T[M]")

# 詳細に「見た」ボタン
sub(" const link=(s,u)=>", """ if(['kg','list','museum','gallery'].includes(kind)){const list=visits[TODAY]||[],done=list.includes(name);
  add('button',done?'今日の「見た」を取り消す':'✦ 見た').onclick=()=>{visits[TODAY]=done?list.filter(n=>n!==name):[...list,name];if(!visits[TODAY].length)delete visits[TODAY];else day=TODAY;if(!visits[day])day=SAMPLE;save();show(p);days();t0=0;draw();};}
 const link=(s,u)=>""")

# 上の切り替えボタンをやめて、下の「星座」で切り替える
a, b = s.index('function mode(m){'), s.index('function size(){')
s = s[:a] + "document.getElementById('star').onclick=()=>setSky(!sky);\naddEventListener('keydown',e=>{if(e.key.toLowerCase()==='s')setSky(!sky);});\n" + s[b:]
sub("mode(T[location.hash[1]]?location.hash[1]:'A');", "setSky(location.hash==='#star');")
exec((here / 'fit.py').read_text(encoding='utf-8'))
(here / 'template_ab.html').write_text(s, encoding='utf-8')

build = (here / 'build.py').read_text(encoding='utf-8').replace("'map2026-mock.html'", "'map2026-ab.html'").replace("'template.html'", "'template_ab.html'")
exec(compile(build, 'build_ab', 'exec'))
