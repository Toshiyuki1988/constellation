# raw_*.json から、1 枚で開ける絵地図 kyoto.html を作る
import json, math, pathlib, re
from PIL import Image, ImageStat

base = pathlib.Path(__file__).parent
LAT0, LON0 = 35.01, 135.76
KY = 111000.0
KX = KY * math.cos(math.radians(LAT0))


def xy(p):
    return [round((p['lon'] - LON0) * KX), round((LAT0 - p['lat']) * KY)]  # 単位はメートル


def load(name):
    f = base / f'raw_{name}.json'
    return json.loads(f.read_text(encoding='utf-8'))['elements'] if f.exists() else []


def simplify(pts, tol):
    if len(pts) < 3:
        return pts
    keep = [pts[0]]
    for p in pts[1:-1]:
        if math.dist(p, keep[-1]) >= tol:
            keep.append(p)
    return keep + [pts[-1]]


def rings(el):
    """way はそのまま、relation は外周の切れ端をつないで輪にする。"""
    if 'geometry' in el:
        return [[xy(p) for p in el['geometry']]]
    segs = [[xy(p) for p in m['geometry']] for m in el.get('members', []) if m.get('geometry') and m.get('role') != 'inner']
    out = []
    while segs:
        r = segs.pop()
        while r[0] != r[-1]:
            for i, s in enumerate(segs):
                if s[0] == r[-1]:
                    r += segs.pop(i)[1:]
                    break
                if s[-1] == r[-1]:
                    r += segs.pop(i)[::-1][1:]
                    break
            else:
                break
        out.append(r)
    return out


def center(el):
    if 'lat' in el:
        return xy(el)
    if 'center' in el:
        return xy(el['center'])
    pts = [p for r in rings(el) for p in r]
    return [(min(p[i] for p in pts) + max(p[i] for p in pts)) // 2 for i in (0, 1)] if pts else None


points, seen = [], []


def add(kind, el, rank):
    t = el.get('tags', {})
    name, c = t.get('name:ja') or t.get('name'), center(el)
    if not name or not c or any(n == name and math.dist(c, q) < 250 for n, q in seen):
        return
    seen.append((name, c))
    points.append([c[0], c[1], kind, name, rank, t.get('website', '')])


def fame(t):
    return ('wikipedia' in t) * 2 + ('wikidata' in t) + ('heritage' in t) * 2 + ('name:en' in t)


for el in load('art'):
    t = el.get('tags', {})
    add('gallery' if t.get('tourism') == 'gallery' or t.get('shop') == 'art' or 'ギャラリー' in t.get('name', '') else 'museum', el, 3 + fame(t))
for el in load('sight'):
    t = el.get('tags', {})
    kind = {'shinto': 'shrine', 'buddhist': 'temple'}.get(t.get('religion'), 'sight')
    add(kind, el, fame(t))

shapes = {'city': [], 'wood': [], 'park': [], 'water': [], 'river': [], 'building': []}
for el in load('arch'):
    t = el.get('tags', {})
    for r in rings(el):
        shapes['building'].append(simplify(r, 2))
    skip = t.get('tourism') in ('hotel', 'hostel', 'guest_house') or 'shop' in t or t.get('building') in ('hotel', 'retail', 'apartments') \
        or any(w in t.get('name', '') for w in ('ホテル', 'HOTEL', 'Hotel', 'MIMARU', '会議室', 'House'))
    if not skip and t.get('amenity') != 'place_of_worship':
        add('arch', el, fame(t))
for el in load('water'):
    line = el.get('tags', {}).get('waterway')
    for r in rings(el):
        shapes['river' if line else 'water'].append(simplify(r, 12))
for el in load('green'):
    t = el.get('tags', {})
    if t.get('natural') == 'peak':
        add('peak', el, 1 + fame(t))
        continue
    for r in rings(el):
        shapes['park'].append(simplify(r, 6))
    add('park', el, fame(t))
for el in load('wood'):
    for r in rings(el):
        if len(r) > 3:
            shapes['wood'].append(simplify(r, 35))
for el in load('city'):
    shapes['city'] = [simplify([xy(p) for p in m['geometry']], 60) for m in el.get('members', []) if m.get('geometry')]

# KYOTOGRAPHIE 2026 の会場(展示は公式の 2026 年のページ、座標は OpenStreetMap と国土地理院の住所検索)
KG = [
    ('八竹庵(旧川崎家住宅)', 35.007912, 135.756393, 'インフォメーション町家\nファトマ・ハッスーナ\nA4 Arts Foundation'),
    ('京都市京セラ美術館 本館', 35.01356, 135.78329, '森山大道\nアーネスト・コール\nピーター・ヒューゴ'),
    ('有斐斎弘道館', 35.02421, 135.75735, 'ジュリエット・アニェル'),
    ('誉田屋源兵衛', 35.007923, 135.757874, 'タンディウェ・ムリウ(竹院の間)\nフェデリコ・エストル(黒蔵)'),
    ('京都文化博物館 別館', 35.009323, 135.762299, 'リンダー・スターリング'),
    ('ASPHODEL', 35.004768, 135.773300, '柴田早理'),
    ('嶋臺ギャラリー', 35.01115, 135.76078, 'アントン・コービン'),
    ('ygion', 35.005917, 135.772614, '福島あつし'),
    ('重信会館', 34.991192, 135.761475, 'イヴ・マルシャン&ロマ・メェッフェル'),
    ('出町桝形商店街 DELTA', 35.03028, 135.76916, 'タンディウェ・ムリウ'),
    ('東本願寺 大玄関', 34.99123, 135.75839, 'レボハン・ハンイェ'),
    ('NTT西日本 三条コラボレーションプラザ', 35.009212, 135.759598, 'KODOMOGRAPHIE(子ども向け)\n※位置はおおよそ'),
    ('JR京都駅 インフォメーション', 34.98585, 135.75877, '案内所(中央口)'),
]
# 本人のリスト(list.py と geocode.py が作る venues.json)を会場ごとにまとめる。リストにない公式会場は KG から足す
groups = {}
for x in json.loads((base / 'venues.json').read_text(encoding='utf-8')):
    if not x['pos']:
        continue
    key = (round(x['pos'][0], 4), round(x['pos'][1], 4))
    g = groups.setdefault(key, {'name': x['venue'], 'pos': x['pos'], 'kind': 'list', 'link': x['link'], 'note': []})
    if 'www.kyotographie.jp' in x['link']:
        g['kind'] = 'kg'
    lines = [x['title']]
    if x['venue'] != g['name']:
        lines.append('  会場: ' + x['venue'])
    if x['hours']:
        lines.append('  ' + ' '.join(x['hours'].split()))
    g['note'].append('\n'.join(lines))
listed = [g['pos'] for g in groups.values()]
for g in groups.values():
    points.append(xy({'lat': g['pos'][0], 'lon': g['pos'][1]}) + [g['kind'], g['name'], 9, g['link'], '\n'.join(g['note'])])
for name, lat, lon, note in KG:
    if all(math.dist(xy({'lat': lat, 'lon': lon}), xy({'lat': p[0], 'lon': p[1]})) > 80 for p in listed):
        points.append(xy({'lat': lat, 'lon': lon}) + ['kg', name, 9, 'https://www.kyotographie.jp/editions/2026', note])
door = xy({'lat': 35.009323, 'lon': 135.762299})
thumbs = sorted((base.parent / 'LINDER STERLING_ndlocr' / '_thumbs').glob('*.jpg'))
cover = '../LINDER%20STERLING_ndlocr/_thumbs/' + thumbs[1].name if len(thumbs) > 1 else ''
points.sort(key=lambda p: -p[4])
data = json.dumps({'points': points, 'shapes': shapes, 'door': door, 'cover': cover}, ensure_ascii=False, separators=(',', ':')).replace('<', '\\u003c')
html = (base / 'template.html').read_text(encoding='utf-8').replace('__DATA__', data)
(base / 'kyoto.html').write_text(html, encoding='utf-8')
count = {}
for p in points:
    count[p[2]] = count.get(p[2], 0) + 1
print(count, {k: len(v) for k, v in shapes.items()}, f'{len(html) // 1024} KB')

# Linder Sterling の会場から入る迷宮。作品と掲示の一文は、読み取り結果のページから取る
src = base.parent / 'LINDER STERLING_ndlocr' / 'キャンバス.html'
if src.exists():
    line = next(l for l in src.read_text(encoding='utf-8').splitlines() if l.startswith('const D='))
    items, rooms = [], []
    for cl in json.loads(line[8:].rstrip(';'))['clusters']:
        title = next((c['title'] for c in cl if c.get('title')), '')
        rooms.append([{'title': c.get('title', ''), 'text': [t for ja, t in c['paras'] if ja]} for c in cl if c['type'] != 'photo' and c.get('paras')])
        for c in cl:
            if c['type'] == 'photo':
                f = src.parent / (pathlib.Path(c['id']).stem + '.txt')
                own = f.read_text(encoding='utf-8').strip() if f.exists() else ''
                if len(re.findall('[ぁ-んァ-ヶ一-龠A-Za-z]', own)) < 15:  # 数字や記号だけの読み違いは出さない
                    own = ''
                items.append({'img': '../LINDER%20STERLING_ndlocr/' + c['img'], 'title': title, 'time': c['time'], 'room': len(rooms) - 1, 'own': own})
            elif c.get('title'):
                sent = next((t.split('。')[0] + '。' for ja, t in c['paras'] if ja and '。' in t), '')
                small = src.parent / '_thumbs' / (pathlib.Path(c['id']).stem + '.jpg')  # 解説板の縮小版は無いことがある
                with Image.open(small if small.exists() else base.parent / 'LINDER STERLING' / c['id']) as im:
                    wall = ImageStat.Stat(im.convert('RGB').resize((60, 80))).median  # 解説板の写真は、ほとんどが壁の色
                items.append({'title': c['title'], 'text': sent, 'time': c['time'], 'room': len(rooms) - 1, 'wall': '#%02x%02x%02x' % tuple(wall)})
    maze = (base / 'maze_template.html').read_text(encoding='utf-8')
    (base / 'maze.html').write_text(maze.replace('__DATA__', json.dumps({'items': items, 'rooms': rooms}, ensure_ascii=False).replace('<', '\\u003c')), encoding='utf-8')
    print('迷宮', len(items))
