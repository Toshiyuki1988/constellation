# 岡崎の図書館。make.py から毎回呼ばれ、展覧会を足すと自動で反映される。各展覧会の 論考.md の「## 参照」を集めて棚に並べ、
# 作中の物の切り抜き・手書きの落書き・各部屋の曲を添える。出力はアルバム側(git の外)。
# 載せる本は題・リンク・自分の覚え書きだけ(本文・表紙の画像は載せない)。
#   <アルバム>/図書館/蔵書.json  自分の本 [{"title","url","memo"}]
#   <アルバム>/図書館/飾り.json  無い展覧会は、cover の写真を切り抜く。形: {展覧会フォルダ名の一部: {"words":[..], "cuts":[{"f":写真, "p":囲み 0..1, "raw":囲みのまま切る}]}}
import json, pathlib, re, sys
from urllib.parse import quote
import cv2, numpy as np
from PIL import Image, ImageOps, ImageDraw

album = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else 'D:/Constellation_Album/2026')
out = album / '図書館'; (out / '切り抜き').mkdir(parents=True, exist_ok=True)
here = pathlib.Path(__file__).parent
load = lambda n, default: json.loads((out / n).read_text(encoding='utf-8')) if (out / n).exists() else default
deco = load('飾り.json', {})

def cutout(src, poly, dst, raw=False):
    """囲みの中の物を抜き(GrabCut)、はさみで切ったような白いふちを付ける"""
    im = Image.open(src)
    if poly is None:
        rgba = im.convert('RGBA'); a = np.array(rgba.getchannel('A')); rgb = np.array(rgba.convert('RGB'))
        mask = (a > 90).astype(np.uint8)
    else:
        im = ImageOps.exif_transpose(im).convert('RGB'); im.thumbnail((900, 900)); rgb = np.array(im)
        h, w = rgb.shape[:2]
        pts = np.array([(x * w, y * h) for x, y in poly], np.int32)
        inside = np.zeros((h, w), np.uint8); cv2.fillPoly(inside, [pts], 1)
        k = np.ones((max(3, w // 40),) * 2, np.uint8)
        m = np.where(inside == 1, cv2.GC_PR_FGD, cv2.GC_BGD).astype(np.uint8)
        m[cv2.erode(inside, k, iterations=2) == 1] = cv2.GC_PR_FGD
        if not raw: cv2.grabCut(rgb[:, :, ::-1].copy(), m, None, np.zeros((1, 65)), np.zeros((1, 65)), 5, cv2.GC_INIT_WITH_MASK)
        mask = inside if raw else np.isin(m, (cv2.GC_FGD, cv2.GC_PR_FGD)).astype(np.uint8)
        if mask.sum() < inside.sum() * .35: mask = inside   # 抜けすぎたら、囲みのまま切る
        n, lab, st, _ = cv2.connectedComponentsWithStats(mask)
        if n > 2:
            big = max(st[1:, cv2.CC_STAT_AREA])
            mask = np.isin(lab, [i for i in range(1, n) if st[i, cv2.CC_STAT_AREA] > big * .08]).astype(np.uint8)
    pad = max(8, max(mask.shape) // 45)
    mask = np.pad(mask, pad * 2); rgb = np.pad(rgb, ((pad * 2,) * 2, (pad * 2,) * 2, (0, 0)))
    edge = cv2.dilate(mask, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (pad * 2 + 1,) * 2))
    cnt, _ = cv2.findContours(edge, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    paper = np.zeros_like(edge)
    cv2.fillPoly(paper, [cv2.approxPolyDP(c, pad * .45, True) for c in cnt], 1)
    color = np.where(mask[..., None] == 1, rgb, np.array([253, 251, 246], np.uint8))
    res = Image.fromarray(np.dstack([color, paper * 255]).astype(np.uint8), 'RGBA')
    res = res.crop(res.getbbox()); res.thumbnail((420, 420)); res.save(dst)

shelves, songs, n = [], [], 0
for d in sorted(album.iterdir()):
    if not (d / '情報.json').exists() or not (d / '論考.md').exists(): continue
    s = (d / '論考.md').read_text(encoding='utf-8')
    books = [{'title': t, 'url': u} for t, u in re.findall(r'\[([^\[\]]+)\]\((https?://(?:[^()\s]|\([^()\s]*\))+)\)', s.split('## 参照')[-1])] if '## 参照' in s else []
    info = json.loads((d / '情報.json').read_text(encoding='utf-8'))
    key, art = next(((k, v) for k, v in deco.items() if k in d.name), (None, {}))
    cuts = []
    wanted = art.get('cuts', [])
    if not art and info.get('cover') and (d / info['cover']).exists():   # 飾りを決めていない展覧会: 表紙の中央を切り抜く
        wanted = [{'f': info['cover'], 'p': [(.2, .1), (.8, .1), (.92, .5), (.8, .9), (.2, .9), (.08, .5)]}]
    for c in wanted:
        n += 1; cutout(d / c['f'], c.get('p'), out / '切り抜き' / f'{n}.png', c.get('raw', False)); cuts.append(quote(f'切り抜き/{n}.png'))
    name = info.get('head') or info.get('title') or d.name
    shelves.append({'name': name, 'date': info.get('date', ''), 'books': books, 'key': key, 'words': art.get('words', []), 'cuts': cuts})
    # 各部屋で鳴らしている曲: 展覧会フォルダ直下と 音/ の音源(環境音の録音と、別音源版の _orch は除く)
    titles = {'畑の笛': '畑の笛(自作)', 'nemuri-solo-guitar': '眠りのギター(自作)', '映像の音': '映像の音(自作)'}
    for f in sorted([*d.glob('*'), *d.glob('音/*')]):
        if f.suffix.lower() not in ('.wav', '.mp3', '.m4a', '.ogg') or f.stem.startswith('環境音') or f.stem.endswith('_orch'): continue
        songs.append({'title': titles.get(f.stem, f.stem), 'from': name, 'date': info.get('date', ''), 'src': '../' + quote(d.name) + '/' + quote(f.relative_to(d).as_posix())})
    if '福島' in d.name and not (d / '音/畑の笛.wav').exists(): songs.append({'title': '畑の笛(自作)', 'from': name, 'date': info.get('date', ''), 'synth': True})
shelves.sort(key=lambda x: x['date']); songs.sort(key=lambda x: x['date'])
own = load('蔵書.json', [])
if own: shelves.append({'name': '自分で足した本', 'date': '', 'books': own, 'key': None, 'words': ['何もしない時間'], 'cuts': []})

# 福島の部屋の旋律は、部屋のページから同じコードを持ってくる(曲を二重に持たない)
fk = (here / 'fukushima.html').read_text(encoding='utf-8')
synth = fk[fk.index('// 曲: 笛の旋律'):fk.index('function startMusic')]

page = (here / 'library.html').read_text(encoding='utf-8')
page = page.replace('__DATA__', 'const S=' + json.dumps(shelves, ensure_ascii=False).replace('<', '\\u003c') + ';\nconst M=' + json.dumps(songs, ensure_ascii=False) + ';')
page = page.replace('__SYNTH__', synth)
(out / '図書館.html').write_text(page, encoding='utf-8')
# 地図に出す札の絵(本の背)
card = Image.new('RGB', (200, 168), '#f3ead9'); g = ImageDraw.Draw(card)
for i, (color, h) in enumerate(zip(['#7b3b34', '#2f5d55', '#33496e', '#8a6a2a', '#5b4266', '#9a4f2c', '#2b6170'], [112, 130, 102, 122, 134, 108, 118])):
    g.rectangle([22 + i * 23, 146 - h, 42 + i * 23, 146], fill=color)
g.rectangle([10, 146, 190, 156], fill='#9a6a3e')
card.save(out / '札.jpg', quality=90)
print('棚', len(shelves), '冊', sum(len(x['books']) for x in shelves), '切り抜き', n, '曲', [x['title'] for x in songs])
