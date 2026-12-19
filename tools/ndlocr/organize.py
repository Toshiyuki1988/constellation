# 使い方: python organize.py 写真フォルダ OCR結果フォルダ
# 解説パネルを章の見出しにして、撮った順に 1 本の流れへ並べる。端末内の処理だけで、どこにも送らない。
import sys, re, json, html, pathlib
from datetime import datetime
from PIL import Image, ImageOps

src, out = map(pathlib.Path, sys.argv[1:3])
thumbs = out / '_thumbs'
thumbs.mkdir(exist_ok=True)
TITLE = re.compile(r'^(.{1,80}?)\s*[,，、]\s*((?:19|20)\d\d(?:\s*[-–—~〜]\s*(?:19|20)\d\d)?)$')
JA = re.compile(r'[\u3040-\u30ff\u4e00-\u9fff]')
e = html.escape


def read_lines(f):
    p = out / (f.stem + '.json')
    if not p.exists():
        return []
    return [l for block in json.loads(p.read_text(encoding='utf-8'))['contents'] for l in block]


def is_panel(lines):
    body = ''.join(l['text'] for l in lines)
    body = re.sub(r'(.{1,3}?)\1{4,}', '', body)  # 作品の模様の誤読は、同じ文字の繰り返しになる
    conf = sum(l.get('confidence', 0) for l in lines) / max(len(lines), 1)
    return len(body) >= 200 and conf >= 0.8


def paragraphs(lines):
    """折り返された行をつなぐ。日本語と英語の切り替わりで段落を分ける。"""
    result = []
    for text in (l['text'].strip() for l in lines):
        if not text:
            continue
        ja = bool(JA.search(text))
        short = (len(text) < 12 and not text.endswith('。')) or TITLE.match(text) or text.startswith(('映像作品', 'Video Duration'))
        if result and not short and not result[-1][2] and result[-1][0] == ja:
            result[-1][1] += ('' if ja else ' ') + text
        else:
            result.append([ja, text, bool(short)])
    return [(ja, t) for ja, t, _ in result]


def taken(f):
    with Image.open(f) as im:
        x = im.getexif()
        return str(x.get_ifd(0x8769).get(36867) or x.get(306) or ''), f.name


def thumb(f):
    t = thumbs / (f.stem + '.jpg')
    if not t.exists():
        with Image.open(f) as im:
            im.draft('RGB', (1200, 1200))
            im = ImageOps.exif_transpose(im).convert('RGB')
            im.thumbnail((1200, 1200))
            im.save(t, quality=82)
    return f'_thumbs/{e(t.name)}'.replace('#', '%23')


files = sorted((f for f in src.iterdir() if f.suffix.lower() in ('.jpg', '.jpeg', '.png')), key=taken)
chapters = [{'title': 'はじめに', 'year': '', 'items': []}]
fulltext = []
for f in files:
    lines = read_lines(f)
    if is_panel(lines):
        paras = paragraphs(lines)
        head = next((m for m in (TITLE.match(t) for _, t in paras[:2]) if m), None)
        if head and head.group(1).strip() != chapters[-1]['title']:
            chapters.append({'title': head.group(1).strip(), 'year': head.group(2), 'items': []})
            paras = [p for p in paras if p[1] != head.group(0)]
        chapters[-1]['items'].append(('panel', f, paras))
        fulltext.append(f'=== {f.name} ===\n' + '\n'.join(l['text'] for l in lines))
    else:
        chapters[-1]['items'].append(('work', f, None))
        # 全文には、短いキャプションも残す(模様の誤読は除く)
        keep = [l['text'] for l in lines if l.get('confidence', 0) >= 0.8 and not re.search(r'(.)\1{4,}', l['text'])]
        if len(''.join(keep)) >= 10:
            fulltext.append(f'=== {f.name} ===\n' + '\n'.join(keep))
chapters = [c for c in chapters if c['items']]


def when(f):
    try:
        return datetime.strptime(taken(f)[0][:19], '%Y:%m:%d %H:%M:%S')
    except ValueError:
        return None


def swatches(f):
    """写真の主な色 5 つ(標本の色見本)。"""
    with Image.open(out / '_thumbs' / (f.stem + '.jpg')) as im:
        q = im.convert('RGB').resize((64, 64)).quantize(5)
    pal = q.getpalette()
    return ''.join('<i style="flex:%d;background:#%02x%02x%02x"></i>' % (n, *pal[i * 3:i * 3 + 3])
                   for n, i in sorted(q.getcolors(), reverse=True))


times = {f: when(f) for f in files}
stamps = sorted(t for t in times.values() if t)
t0, t1 = (stamps[0], stamps[-1]) if stamps else (None, None)
span = max((t1 - t0).total_seconds(), 1) if t0 else 1
hm = lambda t: t.strftime('%H:%M') if t else '--:--'
starts = [next((times[f] for _, f, _ in c['items'] if times[f]), None) for c in chapters]

body, marks, number = [], [], 0
for n, c in enumerate(chapters):
    start = starts[n]
    after = next((s for s in starts[n + 1:] if s), t1)
    mins = round((after - start).total_seconds() / 60) if start and after else 0
    stay = f'ここに約{mins}分' if mins else ''
    quote, specimens = [], []
    for kind, f, paras in c['items']:
        if times[f] and t0:
            x = (times[f] - t0).total_seconds() / span * 100
            marks.append(f'<a class="{kind}" href="#c{n}" style="left:{x:.2f}%" title="{hm(times[f])} {e(c["title"])}"></a>')
        src_link = e(f.resolve().as_uri())
        if kind == 'panel':
            sent = [s + '。' for ja, t in paras if ja for s in t.split('。')[:-1]]
            if sent and len(quote) < 2:
                quote.append(f'<blockquote>{e(sent[0])}<cite><a href="{src_link}">掲示より({hm(times[f])})　続きは写真で</a></cite></blockquote>')
        else:
            number += 1
            specimens.append(f'<figure style="--r:{(number * 37 % 7 - 3) * .45:.2f}deg"><a href="{src_link}"><img loading="lazy" src="{thumb(f)}" alt="{e(f.name)}"></a>'
                             f'<div class="sw">{swatches(f)}</div><figcaption>No.{number:02d}　{hm(times[f])}</figcaption></figure>')
    key = e(c['items'][0][1].name)
    body.append(f'<section id="c{n}"><div class="margin"><b>{hm(start)}</b><span>{stay}</span></div>'
                f'<h2>{e(c["title"])}<span>{e(c["year"])}</span></h2>{"".join(quote)}<div class="specimens">{"".join(specimens)}</div>'
                f'<div class="notes" data-key="{key}"><ol></ol><textarea rows="2" placeholder="思い出したこと(Ctrl+Enter で書き留める)"></textarea></div></section>')

day = t0.strftime('%Y.%m.%d') if t0 else ''
total = round(span / 60) if t0 else 0
page = f"""<!DOCTYPE html><html lang="ja"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>野帳 — {e(src.name)}</title><style>
body{{margin:0;color:#2b2a26;font:15px/2 "Yu Mincho",serif;background:#efe9da}}
main{{max-width:820px;margin:24px auto;padding:48px 36px 100px 110px;background:#fbf8ee linear-gradient(#0000 27px,#cfdccf 28px);background-size:100% 28px;box-shadow:0 2px 18px #0002;position:relative}}
main:before{{content:"";position:absolute;top:0;bottom:0;left:92px;border-left:2px solid #d9908077}}
h1{{font-size:28px;margin:0;letter-spacing:.15em}} .meta,cite,figcaption,.margin span,h2 span{{color:#857f70;font-size:12px;font-style:normal}}
.walk{{position:relative;height:30px;margin:28px 0 4px;border-bottom:2px solid #6f6a5c}}
.walk a{{position:absolute;bottom:-5px;width:6px;height:6px;margin-left:-3px;border-radius:50%;background:#6f6a5c}}
.walk a.panel{{width:2px;margin-left:-1px;height:22px;border-radius:0;background:#b5523f}}
.ends{{display:flex;justify-content:space-between;font-size:11px;color:#857f70}}
section{{position:relative;margin-top:84px}}
.margin{{position:absolute;left:-98px;width:76px;text-align:right;line-height:1.5}} .margin b{{display:block;font:600 15px/2 Consolas,monospace}}
h2{{font-size:20px;margin:0 0 16px}} h2 span{{margin-left:10px}}
blockquote{{margin:14px 0;padding:2px 0 2px 16px;border-left:3px solid #b5523f88;font-size:14px}} cite{{display:block}} a{{color:inherit}}
.specimens{{display:flex;align-items:flex-start;flex-wrap:wrap;gap:22px;margin:28px 0}}
figure{{margin:0;flex:1 1 190px;max-width:300px;background:#fff;padding:8px 8px 2px;box-shadow:0 2px 8px #0003;transform:rotate(var(--r));position:relative}}
figure:before{{content:"";position:absolute;top:-9px;left:34%;width:32%;height:18px;background:#e6d9a8aa}}
img{{width:100%;display:block}} .sw{{display:flex;height:7px;margin-top:6px}}
.notes ol{{list-style:none;padding:0;margin:0}} .notes li{{font-family:"HG行書体","Yu Kyokasho","YuKyokasho",serif;font-size:17px;color:#1f3a68;white-space:pre-wrap}} .notes li small{{color:#857f70;margin-right:10px;font-size:11px}}
textarea{{width:100%;border:0;border-bottom:1px dashed #a59f8e;background:#0000;font:inherit;color:#1f3a68;resize:vertical;outline:0}}
button{{font:inherit;background:#0000;border:1px solid #a59f8e;cursor:pointer}}
@media(max-width:600px){{main{{padding-left:20px;margin:0}} main:before{{display:none}} .margin{{position:static;text-align:left;width:auto}}}}
</style></head><body><main>
<h1>野帳</h1><div>{e(src.name)}</div><div class="meta">{day}　{hm(t0)}–{hm(t1)}({total}分)　標本 {number} 点</div>
<div class="walk">{''.join(marks)}</div><div class="ends"><span>{hm(t0)}</span><span>足あと(点=撮影、赤線=解説を撮った所)</span><span>{hm(t1)}</span></div>
{''.join(body)}
<p style="margin-top:90px"><button id="save">書き込みをテキストで保存</button></p>
</main><script>
// 書き込みは消さずに日付つきで重ねる(このブラウザの中に保存)
const K='fieldnote:'+{json.dumps(src.name, ensure_ascii=False).replace('<', chr(92) + 'u003c')};
const data=JSON.parse(localStorage.getItem(K)||'{{}}');
document.querySelectorAll('.notes').forEach(box=>{{
  const k=box.dataset.key, ol=box.querySelector('ol'), ta=box.querySelector('textarea');
  const add=n=>{{const li=document.createElement('li'),s=document.createElement('small');s.textContent=n.d;li.append(s,n.t);ol.append(li);}};
  (data[k]||[]).forEach(add);
  const commit=()=>{{const t=ta.value.trim();if(!t)return;const n={{d:new Date().toLocaleDateString('ja-JP'),t}};(data[k]=data[k]||[]).push(n);localStorage.setItem(K,JSON.stringify(data));add(n);ta.value='';}};
  ta.addEventListener('keydown',ev=>{{if(ev.ctrlKey&&ev.key==='Enter')commit();}});
  ta.addEventListener('blur',commit);
}});
document.getElementById('save').onclick=()=>{{
  const out=[...document.querySelectorAll('section')].map(s=>'## '+s.querySelector('h2').firstChild.textContent+'\\n'+[...s.querySelectorAll('li')].map(l=>l.textContent).join('\\n')).join('\\n\\n');
  const a=document.createElement('a');a.href=URL.createObjectURL(new Blob([out],{{type:'text/plain'}}));a.download='野帳の書き込み.txt';a.click();
}};
</script></body></html>"""
(out / '野帳.html').write_text(page, encoding='utf-8')
(out / '全文.txt').write_text('\n\n'.join(fulltext), encoding='utf-8-sig')
print(f'章 {len(chapters)} / 標本 {number} / {total} 分')

# 星図: 作品写真と掲示の一文を星にして、歩いた順の渦に並べる。線は自分で引く
import math, zlib
stars, heads = [], []
for c in chapters:
    start_id = None
    for kind, f, paras in c['items']:
        s = {'id': f.name, 'chapter': c['title'], 'time': hm(times[f]), 'src': f.resolve().as_uri(),
             'min': (times[f] - t0).total_seconds() / 60 if times[f] else 0, 'note': c['items'][0][1].name}
        if kind == 'work':
            s['img'] = f'_thumbs/{f.stem}.jpg'.replace('#', '%23')
        else:
            sent = [x + '。' for ja, t in paras if ja for x in t.split('。')[:-1] if 15 <= len(x) <= 70]
            if not sent:
                continue
            s['text'] = sent[0]
        i, h = len(stars), zlib.crc32(f.name.encode())
        a = 4.2 * math.sqrt(i + 1)  # 星どうしの間隔がそろう渦
        r = 125 * math.sqrt(i + 1)
        s['x'] = round(r * 1.35 * math.cos(a) + h % 61 - 30)
        s['y'] = round(r * math.sin(a) + (h >> 8) % 61 - 30)
        start_id = start_id or s['id']
        stars.append(s)
    if start_id:
        heads.append({'id': start_id, 'title': c['title']})
data = json.dumps({'name': src.name, 'day': day, 'stars': stars, 'chapters': heads}, ensure_ascii=False).replace('<', chr(92) + 'u003c')
template = pathlib.Path(__file__).with_name('star_template.html').read_text(encoding='utf-8')
(out / '星図.html').write_text(template.replace('__DATA__', data), encoding='utf-8')
print(f'星 {len(stars)}')

# キャンバス: V1 の見た目と操作のまま、章ごとのまとまりに並べて出す
clusters = []
for c in chapters:
    cl = []
    for kind, f, paras in c['items']:
        card = {'id': f.name, 'time': hm(times[f]), 'src': f.resolve().as_uri()}
        if kind == 'work':
            with Image.open(out / '_thumbs' / (f.stem + '.jpg')) as im:
                card.update(type='photo', img=f'_thumbs/{f.stem}.jpg'.replace('#', '%23'), ratio=im.height / im.width)
        else:
            card.update(type='text', paras=paras, title='' if any(x.get('title') for x in cl) else c['title'])
        cl.append(card)
    clusters.append(cl)
data = json.dumps({'name': src.name, 'day': day, 'clusters': clusters}, ensure_ascii=False).replace('<', chr(92) + 'u003c')
template = pathlib.Path(__file__).with_name('canvas_template.html').read_text(encoding='utf-8')
(out / 'キャンバス.html').write_text(template.replace('__DATA__', data), encoding='utf-8')
