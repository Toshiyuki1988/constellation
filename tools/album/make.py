# 年ごとのアルバム(D:\Constellation_Album\年)を作り直す: 地図.html と、展覧会ごとのページ
# 各展覧会フォルダの 情報.json が元。写真と、手で直す 記録.md は変えない(記録.md は無い時だけ作る)
# 使い方: python make.py [年のフォルダ]
import json, math, pathlib, re, shutil, subprocess, sys
sys.path.insert(0, str(pathlib.Path(__file__).parent))
import anomaly_gen
from urllib.parse import quote, unquote
from PIL import Image, ImageOps, ImageStat

here = pathlib.Path(__file__).parent
proto = pathlib.Path('D:/Constellation_V2')
year = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else 'D:/Constellation_Album/2026')

def read_const(path):
    text = path.read_text(encoding='utf-8')
    line = next(l for l in text.splitlines() if l.startswith('const D='))
    return text, line, json.loads(line[8:].rstrip(';'))

def js(data):
    return json.dumps(data, ensure_ascii=False, separators=(',', ':')).replace('<', '\\u003c')

def sub(s, old, new):
    assert old in s, old
    return s.replace(old, new)

def thumb(f, folder):
    out = folder / '縮小' / f.name
    out.parent.mkdir(exist_ok=True)
    if not out.exists():
        with Image.open(f) as im:
            im = ImageOps.exif_transpose(im).convert('RGB')
            im.thumbnail((1200, 1200))
            im.save(out, quality=82)
    with Image.open(out) as im:
        return out, im.size

def wall_page(folder, info):
    if (folder / '論考.md').exists() and not any(r.get('essay') for r in info['rooms']):
        info['rooms'][0]['essay'] = '論考.md'
    rooms = []
    for room in info['rooms']:
        items = []
        for name, label in room['photos']:
            _, (w, h) = thumb(folder / name, folder)
            t = folder / '読み取り' / (pathlib.Path(name).stem + '.txt')
            text = t.read_text(encoding='utf-8').strip() if t.exists() and label.startswith('解説') else ''
            items.append({'src': quote(name), 'thumb': '縮小/' + quote(name), 'w': w, 'h': h, 'label': label, 'text': text})
        essay = (folder / room['essay']).read_text(encoding='utf-8') if room.get('essay') else ''
        rooms.append({'essay': essay, 'title': room['title'], 'artist': room['artist'], 'note': room.get('note', ''), 'items': items})
    html = (here / 'wall.html').read_text(encoding='utf-8')
    html = html.replace('__TITLE__', info['title']).replace('__SUB__', f"{info['venue']} / 見た日 {info['date']}")
    (folder / info['page']).write_text(html.replace('__DATA__', js({'rooms': rooms})), encoding='utf-8')
    note = folder / '記録.md'
    if not note.exists():
        out = [f"# {info['title']}", '', f"- 会場: {info['venue']}", f"- 見た日: {info['date']}(写真の撮影日)"]
        for room in rooms:
            out += ['', f"## {room['title']} / {room['artist']}", '', room['note'], f"出典: {info['rooms'][rooms.index(room)].get('url', '')}"]
        out += ['', '## 感想', '', '', '## 解説の読み取り(機械の読み取りのまま。誤りがあります)']
        for room in rooms:
            for it in room['items']:
                if it['text']:
                    out += ['', f"### {it['label']}", '', it['text']]
        note.write_text('\n'.join(out) + '\n', encoding='utf-8')

def courtyard(page, photos):
    """迷宮のページに中庭を足す。何度実行しても同じ結果になる"""
    page = re.sub(r'/\*yard\*/.*?/\*end yard\*/\n', '', page, flags=re.S)
    if not photos and 'YARD.lit' not in page:  # 一から手で作った迷宮ページには、共通の部品を足さない
        return page
    if 'YARD.lit' not in page:
        page = sub(page, "g.fillStyle=h.side?'#8f2a22':'#a93428';",
                   "const lit=typeof YARD!=='undefined'&&YARD.lit(h);if(typeof YARD!=='undefined')YARD.air(x,col,dx-dy*k,dy+dx*k,h.d,half,scale);"
                   "g.fillStyle=lit?(h.side?'#d6cdb8':'#ebe4d2'):h.side?'#8f2a22':'#a93428';")
        page = sub(page, "g.fillStyle='#4a2318';", "g.fillStyle=lit?'#9c957f':'#4a2318';")
        page = sub(page, "Math.min(.85,h.d/9)", "lit?Math.min(.22,h.d/40):Math.min(.85,h.d/9)")
        page = sub(page, "const c=cast(dx,dy);front=", "if(typeof YARD!=='undefined')YARD.beams(W,H);\n  const c=cast(dx,dy);front=")
    if not photos:
        return page
    code = (here / 'courtyard.js').read_text(encoding='utf-8').replace('__PHOTOS__', js(photos))
    return sub(page, "const mini=document.getElementById('mini')", '/*yard*/' + code + "/*end yard*/\nconst mini=document.getElementById('mini')")

def build_maze(folder, info):
    """情報.json の rooms から迷宮を作る(写真は展覧会フォルダの直下)"""
    items, rooms = [], []
    for n, room in enumerate(info['rooms']):
        panels = []
        for name, label in room['photos']:
            thumb(folder / name, folder)
            with Image.open(folder / name) as im:
                time = str(im.getexif().get_ifd(0x8769).get(36867, ''))[11:16]
            if label.startswith('解説'):
                t = folder / '読み取り' / (pathlib.Path(name).stem + '.txt')
                text = [x for x in t.read_text(encoding='utf-8').split('\n') if x.strip()] if t.exists() else []
                panels.append({'title': room['title'], 'text': text})
                with Image.open(folder / '縮小' / name) as im:
                    wall = ImageStat.Stat(im.convert('RGB').resize((60, 80))).median
                first = text[0].split('。')[0] + '。' if text else ''
                items.append({'title': room['title'], 'text': first, 'time': time, 'room': n, 'wall': '#%02x%02x%02x' % tuple(wall)})
            else:
                items.append({'img': '縮小/' + quote(name), 'title': room['title'], 'time': time, 'room': n, 'own': ''})
        rooms.append(panels)
    D = {'items': items, 'rooms': rooms}
    page = (here.parent / 'kyoto-map' / 'maze_template.html').read_text(encoding='utf-8').replace('__DATA__', js(D))
    head = info.get('head', info['title'])
    page = sub(page, '<title>迷宮 — LINDER STERLING</title>', f'<title>迷宮 — {head}</title>')
    page = sub(page, '<b>LINDER: GODDESS OF THE MIND</b>', f'<b>{head}</b>')
    page = sub(page, "src.replace('_ndlocr/_thumbs/','/')", "src.replace('縮小/','')")
    return page, D

def lighthouse(page, info):
    colors = info.get('walls')  # [暗い面, 明るい面, 腰板]
    if colors:
        for old, new in zip(('#8f2a22', '#a93428', '#4a2318'), colors):
            page = page.replace(old, new)
    if not info.get('light'):
        return page
    code = (here / 'lighthouse.js').read_text(encoding='utf-8').replace('__GLOW__', js(info.get('glow', [])))
    return sub(page, "const mini=document.getElementById('mini')", code + "\nconst mini=document.getElementById('mini')")

def maze_page(folder, info):
    for f in (folder / '写真').glob('*.jpg'):  # 控えから戻した直後は縮小版が無い
        thumb(f, folder)
    if (folder / info['page']).exists() and 'rooms' not in info:
        page = folder / info['page']
        old = page.read_text(encoding='utf-8')
        new = courtyard(old, info.get('courtyard'))
        if new != old:
            page.write_text(new, encoding='utf-8')
        return
    if 'rooms' in info:
        maze, D = build_maze(folder, info)
    else:  # 最初の迷宮(リンダー展)は、試作で作ったページを写す
        maze, line, D = read_const(proto / 'kyoto-map' / 'maze.html')
        for it in D['items']:
            if it.get('img'):
                it['img'] = '縮小/' + unquote(it['img'].rsplit('/', 1)[1])
                assert (folder / it['img']).exists() and (folder / '写真' / it['img'].split('/')[1]).exists(), it['img']
        maze = maze.replace(line, 'const D=' + js(D) + ';')
        maze = sub(maze, "src.replace('_ndlocr/_thumbs/','/')", "src.replace('縮小/','写真/')")
    maze = sub(maze, 'href="kyoto.html"', 'href="../地図.html"')
    (folder / info['page']).write_text(lighthouse(courtyard(maze, info.get('courtyard')), info), encoding='utf-8')
    note = folder / '記録.md'
    if not note.exists():
        out = [f"# {info['title']}", '', f"- 会場: {info['venue']}", f"- 見た日: {info['date']}(写真の撮影日)", '', '## 感想', '', '',
               '## 解説板の読み取り(機械の読み取りのまま。誤りがあります)']
        for room in D['rooms']:
            for p in room:
                out += ['', f"### {p['title'] or '(題なし)'}", ''] + p['text']
        note.write_text('\n'.join(out) + '\n', encoding='utf-8')

infos = []
for folder in sorted(p for p in year.iterdir() if (p / '情報.json').exists()):
    info = json.loads((folder / '情報.json').read_text(encoding='utf-8'))
    (maze_page if info['form'] == '迷宮' else wall_page)(folder, info)
    infos.append((folder, info))
infos.sort(key=lambda x: x[1]['date'])

page, line, M = read_const(proto / 'kyoto-map' / 'mock' / 'map2026-ab.html')
ky = 111000.0
kx = ky * math.cos(math.radians(35.01))
# 大阪の下絵を、京都の座標に重ねる(データは citymap.py で作った osaka.html。原点と経度の縮みを合わせる)
osaka = proto / 'osaka-map' / 'osaka.html'
if osaka.exists():
    O = read_const(osaka)[2]
    r = kx / (ky * math.cos(math.radians(34.69)))
    move = lambda x, y: [round(x * r + (135.50 - 135.76) * kx), round(y + (35.01 - 34.69) * ky)]
    for k, rings in O['shapes'].items():
        M['shapes'].setdefault(k, []).extend([[move(*q) for q in ring] for ring in rings])
    names = {p[3] for p in M['points']}
    M['points'] += [move(p[0], p[1]) + p[2:6] for p in O['points'] if p[2] != 'list' and p[3] not in names]
album, visits = {}, {}
for folder, info in infos:
    name = info.get('mark', info['venue'])  # 同じ会場で入口を分けたい時は 情報.json の mark と lat/lon
    if not any(p[3] == name for p in M['points']):
        M['points'].append([round((info['lon'] - 135.76) * kx), round((35.01 - info['lat']) * ky), 'gallery', name, 9, info.get('url', ''), info.get('address', '')])
    album.setdefault(name, []).append([f"{info['date']} {info['title']}", quote(f"{folder.name}/{info['page']}")])
    visits.setdefault(info['date'], []).append(name)
# 岡崎の図書館(ロームシアター京都のあたり。位置はおおよそ): 参照の本棚を作り直して、地図に建てる
subprocess.run([sys.executable, str(here / 'make_library.py'), str(year)], check=True)
LIB = '岡崎の図書館'
M['points'].append([round((135.7793 - 135.76) * kx), round((35.01 - 35.0136) * ky), 'gallery', LIB, 9, '', '京都市左京区岡崎最勝寺町'])
album[LIB] = [['本棚をひらく', quote('図書館/図書館.html')]]
M['album'] = album
# 会場の外へ広がる展覧会(情報.json の span): 扱った土地まで線を引く
M['spans'] = [{'label': i['span']['label'], 'points': [[round((lon - 135.76) * kx), round((35.01 - lat) * ky)] for lat, lon in i['span']['points']]} for _, i in infos if i.get('span')]
M['points'].sort(key=lambda p: p[3] != '国立国際美術館')  # 大阪の拠点を最初に描いて、名前の場所を取る
maze = next(((f, i) for f, i in infos if i['form'] == '迷宮'), None)
# 会場ごとの札: いちばん新しい展覧会の写真(情報.json の cover があればそれ)
M['thumbs'] = {}
for folder, info in infos:
    if info.get('cover'):
        img = info['cover']
    elif info['form'] == '迷宮':
        img = unquote(next(i['img'] for i in read_const(folder / info['page'])[2]['items'] if i.get('img')))
    else:
        img = '縮小/' + next(n for r in info['rooms'] for n, label in r['photos'] if not label.startswith('解説'))
    assert (folder / img).exists(), img
    M['thumbs'][info.get('mark', info['venue'])] = [quote(f'{folder.name}/{img}'), '→']  # アプリには「迷宮」「展示」の語を出さない
M['thumbs'][LIB] = [quote('図書館/札.jpg'), '本棚']
M.pop('cover', None)
page = page.replace(line, 'const D=' + js(M) + ';')
page = re.sub(r'<link href="https://fonts\.googleapis\.com[^>]*>\n?', '', page)
page = page.replace("'Fraunces',serif", "'Yu Mincho',serif")
page = sub(page, '<title>ConstellationMap2026 モック</title>', '<title>ConstellationMap2026</title>')
page = re.sub(r'<div class="toolbar">.*?</div>', '<div class="toolbar"><button id="star"><b>✦</b>星座</button><button id="hub"><b>◎</b>大阪へ</button><button id="home"><b>◎</b>京都へ</button></div>', page, flags=re.S)
# 迷宮だけの札をやめて、記録のある会場すべてに写真の札を出す
page = sub(page, "if(D.door&&on.kg){const [x,y]=at(D.door);boxes.push([x+26,y-88,x+92,y-16]);}",
    """const cards=Object.keys(D.album).map(n=>{const [x,y]=at(byName(n));return {n,x,y};});
 for(const c of cards){const s=cards.some(o=>o!==c&&o.x>=c.x&&o.x-c.x<150&&Math.abs(o.y-c.y)<80)?-1:1;c.cx=c.x+s*48;c.cy=c.y-58;boxes.push([c.cx-32,c.cy-36,c.cx+32,c.cy+36]);}""")
page, n = re.subn(r" if\(D\.door&&on\.kg&&!sky\)\{.*?g\.restore\(\);\}\n", lambda m: """ for(const s of D.spans||[]){g.save();g.strokeStyle='#2b4fae';g.lineWidth=2.5;g.globalAlpha=sky?.3:.75;g.setLineDash([7,5]);g.beginPath();s.points.forEach((p,i)=>{const [x,y]=at(p);i?g.lineTo(x,y):g.moveTo(x,y);});g.stroke();g.setLineDash([]);
  const [x,y]=at(s.points[s.points.length-1]);g.fillStyle='#2b4fae';g.beginPath();g.arc(x,y,4,0,7);g.fill();g.font='11px "Zen Kaku Gothic New",sans-serif';g.textAlign='center';g.textBaseline='top';g.fillText(s.label,x,y+8);g.restore();}
 thumbs=[];for(const c of cards){const [src,label]=D.thumbs[c.n];let im=pics[src];if(!im){im=pics[src]=new Image();im.onload=draw;im.src=src;}
  g.save();g.globalAlpha=sky&&!today.has(c.n)?.35:1;g.strokeStyle='#0006';g.beginPath();g.moveTo(c.x,c.y);g.lineTo(c.cx,c.cy+24);g.stroke();
  g.translate(c.cx,c.cy);g.rotate(-.04);g.shadowColor='#0000002a';g.shadowBlur=14;g.shadowOffsetY=5;g.fillStyle='#fff';g.fillRect(-30,-34,60,66);g.shadowColor='transparent';
  if(im.complete&&im.width){const k=Math.max(50/im.width,42/im.height),w=50/k,h=42/k;g.drawImage(im,(im.width-w)/2,(im.height-h)/2,w,h,-25,-29,50,42);}
  g.fillStyle='#000';g.font='10px "IBM Plex Mono","Zen Kaku Gothic New",monospace';g.textAlign='center';g.textBaseline='middle';g.fillText(label,0,23);g.restore();thumbs.push(c);}
""", page, flags=re.S)
assert n == 1
page = sub(page, "let door=null;", "let door=null,thumbs=[];const pics={};")
page, n = re.subn(r" if\(door&&Math\.abs.*?return;\}\n", lambda m: """ const c=thumbs.find(c=>Math.abs(c.cx-e.clientX)<30&&Math.abs(c.cy-e.clientY)<33);
 if(c){const list=D.album[c.n];if(list.length===1)location.href=list[0][1];else show(byName(c.n));return;}
""", page)
assert n == 1
page = sub(page, "const KEY='map2026-mock-visits';", "const KEY='album%s-visits';" % year.name)
# 見本の日の代わりに、写真のある訪問を入れる
last = infos[-1][1]['date']
page, n = re.subn(r"visits\[SAMPLE\]=\[[^\n]*\n", lambda m: f"for(const [k,v] of Object.entries({js(visits)}))visits[k]=[...new Set([...v,...(visits[k]||[])])];\n", page)
assert n == 1
page = sub(page, "let day=SAMPLE,", f"let day='{last}',")
page = sub(page, "const o={...visits};delete o[SAMPLE];", "const o={...visits};")
page = page.replace('day=SAMPLE', f"day='{last}'")
# 記録のある会場は、分類の表示が切れていても出し、開くと展覧会へ行けるようにする
page = sub(page, "if(!on[kind]||today.has(name))continue;", "if((!on[kind]&&!D.album[name])||today.has(name))continue;")
page = sub(page, " const link=(s,u)=>", " for(const [t,h] of D.album[name]||[])add('button','開く: '+t).onclick=()=>location.href=h;\n const link=(s,u)=>")
# 大阪の拠点(国立国際美術館)と、京都の中心を行き来する。途中で少し引いて、移動した距離が見えるようにする
page = sub(page, '</body>', '''<script>(function(){
const at0={x:(W/2-V.x)/V.k,y:(H/2-V.y)/V.k,k:V.k};let run=0;
function fly(x,y,k){const s={x:(W/2-V.x)/V.k,y:(H/2-V.y)/V.k,k:V.k},id=++run,t0=performance.now(),far=Math.min(1.8,Math.hypot(x-s.x,y-s.y)/15000);
 (function step(now){if(id!==run)return;const u=Math.min(1,Math.max(0,(now-t0)/1400)),e=(1-Math.cos(Math.PI*u))/2;
  const z=Math.exp(Math.log(s.k)*(1-e)+Math.log(k)*e-Math.sin(Math.PI*e)*far);V={k:z,x:W/2-(s.x+(x-s.x)*e)*z,y:H/2-(s.y+(y-s.y)*e)*z};draw();if(u<1)requestAnimationFrame(step);})(t0);}
addEventListener('pointerdown',e=>{if(e.target.tagName==='CANVAS')run++;},true);
document.getElementById('hub').onclick=()=>{const p=byName('国立国際美術館');if(p)fly(p[0],p[1],.14);};
document.getElementById('home').onclick=()=>fly(at0.x,at0.y,at0.k);
})();</script>
</body>''')
# 拠点は、ほかの印と重なっても印と名前を出す
page = sub(page, "const main=kind==='kg';", "const main=kind==='kg',hub=name==='国立国際美術館';")
page = sub(page, "if(!main&&V.k<.45&&", "if(!main&&!hub&&V.k<.45&&")
page = sub(page, "if(V.k>.03){const font=(main?", "if(V.k>.03){const font=(main||hub?")
page = sub(page, "if(free(boxes,tb)&&(main||V.k>.09)){boxes.push(tb);text(name,x,y+10,main?t.label:", "if(hub||free(boxes,tb)&&(main||V.k>.09)){boxes.push(tb);text(name,x,y+10,main||hub?t.label:")
(year / '地図.html').write_text(page, encoding='utf-8')
# 幽霊: 部品をアルバムに置き、台詞をまとめ、各ページに住まわせる
gdir = year.parent / 'ghost'
gdir.mkdir(exist_ok=True)
for name in ('ghost.js', 'server.mjs', 'anomaly.js', 'visitors.mjs', 'memory.mjs'):
    shutil.copy2(here / 'ghost' / name, gdir / name)
if not (gdir / '論考の書き方.md').exists():  # 手で直した内容は残す
    shutil.copy2(here / 'ghost' / '論考の書き方.md', gdir)
(gdir / 'config.json').write_text(json.dumps({'make': str(here.resolve() / 'make.py')}), encoding='utf-8')
lines = []
for folder, info in infos:
    t = folder / '台詞.json'
    said = json.loads(t.read_text(encoding='utf-8')) if t.exists() else {}
    if info['form'] == '迷宮':
        photos = [unquote(i['img']) for i in read_const(folder / info['page'])[2]['items'] if i.get('img')]
    else:
        photos = ['縮小/' + n for r in info['rooms'] for n, label in r['photos'] if not label.startswith('解説')]
    shots = [str(Image.open(f).getexif().get_ifd(0x8769).get(36867, '')) for f in folder.rglob('*')
             if f.suffix.lower() in ('.jpg', '.jpeg') and '縮小' not in f.parts]
    first = min((s for s in shots if s), default='')  # いちばん早い写真の撮影日時
    lines.append({'first': first, 'id': folder.name, 'title': info['title'], 'venue': info['venue'], 'date': info['date'], 'page': info['page'], 'photos': photos, **said})
(year / '幽霊.js').write_text('window.GHOST_DATA=' + js(lines) + ';\n', encoding='utf-8')
# 展示の幽霊(総合的な異変): 迷宮ごとに、入力の偶然の一致から異変を生む。中身は表示しない(作者にも予測できないため)
for folder, info in infos:
    if info['form'] != '迷宮' or info.get('anomaly') == 'custom':  # custom: 異変をページに直接設計した展覧会
        continue
    D = read_const(folder / info['page'])[2]
    pf = [(unquote(i['img']), pathlib.Path(unquote(i['img'])).name) for i in D['items'] if i.get('img')]
    boards = [p.stem + '.jpg' for p in (folder / '読み取り').glob('*.txt')]
    seeds = [f for f in (folder / '縮小').glob('*.jpg')]
    seed = anomaly_gen.build(folder, info, pf, boards, seeds)
    it = folder / '解釈.json'
    interp = json.loads(it.read_text(encoding='utf-8')) if it.exists() else {}
    (folder / '異変の素.js').write_text('window.ANOM_SEED=' + js(seed) + ';window.ANOM_INTERP=' + js(interp) + ';\n', encoding='utf-8')
    print('異変', folder.name[:16], seed['stat'], '件数', len(seed['events']), '解釈済み', sum(1 for e in seed['events'] if e['id'] in interp))
for path, up in [(year / '地図.html', '')] + [(f / i['page'], '../') for f, i in infos]:
    text = path.read_text(encoding='utf-8')
    if 'ghost.js' not in text:
        tags = f'<script src="{up}%E5%B9%BD%E9%9C%8A.js"></script><script src="{up}../ghost/ghost.js"></script>\n'
        cut = text.rfind('</body>')
        path.write_text(text + tags if cut < 0 else text[:cut] + tags + text[cut:], encoding='utf-8')
    text = path.read_text(encoding='utf-8')
    if up and (path.parent / '異変の素.js').exists() and 'ghost/anomaly.js"' not in text:
        tags = '<script src="%E7%95%B0%E5%A4%89%E3%81%AE%E7%B4%A0.js"></script><script src="../../ghost/anomaly.js"></script>\n'
        cut = text.rfind('</body>')
        path.write_text(text + tags if cut < 0 else text[:cut] + tags + text[cut:], encoding='utf-8')
# 鑑賞者(1日1人、どこか1つの部屋に現れる)。部屋の台詞は <展覧会>/鑑賞者.json {"works":{作品の題かファイル名:台詞},"other":[台詞]}
shutil.copy2(here / 'viewer.js', gdir / 'viewer.js')
shutil.copy2(here / 'zoom.js', gdir / 'zoom.js')   # 写真の小窓のズーム(全部屋で共通)
rooms = {}
for folder, info in infos:
    if info['form'] != '迷宮':
        continue
    t = folder / '鑑賞者.json'
    rooms[folder.name] = json.loads(t.read_text(encoding='utf-8')) if t.exists() else {'other': ['ゆっくり見ていくと、時間を忘れますね。', 'どうぞ、先に見てください。わたしはもう少しここに。']}
    path = folder / info['page']
    text = path.read_text(encoding='utf-8')
    if 'VROOM_B=' not in text and 'const things=' in text:   # 作品の一覧を持つ部屋: 鑑賞者が読めるように渡す
        text, n = re.subn(r'\n\}\)\(\);\n</script>', lambda m: '\nwindow.VROOM_B={P,things,solids,open,cv,lb,vp:()=>VP};' + m[0], text, count=1)
        assert n == 1, folder.name
    if 'VROOM_H=' not in text and 'const ZONES' in text:
        text, n = re.subn(r'\n\}\)\(\);\n</script>(?![\s\S]*\n\}\)\(\);\n</script>)', lambda m: '\nwindow.VROOM_H={P,zone:()=>zone,ZONES,solids,targets,cv,lb,vp:()=>VP};' + m[0], text)
        assert n == 1, folder.name
    if 'VROOM_T=' not in text and 'wallAt=(cx,cy)' in text and '(async()=>{' in text:
        text, n = re.subn(r'\n\}\)\(\);\n</script>', lambda m: "\nwindow.VROOM_T={pos:()=>({x:px,z:py}),wallAt,canvas:document.getElementById('view')};" + m[0], text, count=1)
        assert n == 1, folder.name
    if 'VROOM_VP=' not in text and 'drawWorld(now,mul(Pm,V),' in text:
        text = text.replace('drawWorld(now,mul(Pm,V),', 'drawWorld(now,window.VROOM_VP=mul(Pm,V),')
    if 'ghost/viewer.js' not in text:
        tags = '<script src="../%E9%91%91%E8%B3%9E%E8%80%85.js"></script><script src="../../ghost/viewer.js"></script>\n'
        cut = text.rfind('</body>')
        text = text + tags if cut < 0 else text[:cut] + tags + text[cut:]
    if 'ghost/zoom.js' not in text:
        tag = '<script src="../../ghost/zoom.js"></script>\n'
        cut = text.rfind('</body>')
        text = text + tag if cut < 0 else text[:cut] + tag + text[cut:]
    path.write_text(text, encoding='utf-8')
(year / '鑑賞者.js').write_text('window.VIEWER_DATA=' + js({'rooms': rooms}) + ';\n', encoding='utf-8')
backup = here.resolve() / 'backup.py'
(year.parent / 'マップと幽霊.cmd').write_bytes(f'@echo off\r\nchcp 65001 >nul\r\ncd /d "%~dp0"\r\nstart "" /b python "{backup}" --if-due\r\nnode ghost\\server.mjs --open\r\npause\r\n'.encode('utf-8'))
(year.parent / 'Duetへの依頼文.txt').write_text('''鑑賞スケジュールは「予定.csv」(UTF-8)1つにまとめてください。
列: 展覧会名, 会場名, 住所, 開始日, 終了日, 開館時間, 休館日, 料金, 公式URL, 情報を確認した日, 未確認の点
・公式サイトで確認できた事実だけを書き、確認できない項目は空欄にして「未確認の点」に書く
・画像や紹介文は転載しない(公式URLだけでよい)
・私の写真や感想は使わない
・Duet のタスクの中で完結させ、Claude Code のセッションは起動しない
''', encoding='utf-8')
print('展覧会', len(infos), '訪問', visits)
if year.resolve() == pathlib.Path('D:/Constellation_Album/2026').resolve():
    subprocess.run([sys.executable, str(backup), '--if-due'])
