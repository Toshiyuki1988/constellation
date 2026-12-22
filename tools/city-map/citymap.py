# 都市の絵地図を作る共通スクリプト(京都の tools/kyoto-map を一般化)
# 使い方: python citymap.py osaka fetch   → OpenStreetMap から raw_*.json を取得(D:/Constellation_V2/<都市>-map/)
#         python citymap.py osaka build   → <都市>.html を作る
# 展示は venues_<都市>.json(title, venue, lat, lon, link, hours)に書く。無ければ地図だけ。
import sys, json, math, time, pathlib, urllib.request, urllib.parse, urllib.error
from concurrent.futures import ThreadPoolExecutor

CITIES = {
    'osaka': dict(jp='大阪', city='大阪市', lat0=34.69, lon0=135.50, year='2026', suffix='大阪'),
    'aichi': dict(jp='愛知', city='名古屋市|瀬戸市', lat0=35.19, lon0=136.99, year='2025', suffix='愛知', k=.03),  # あいち2025(名古屋市と瀬戸市)
}
here = pathlib.Path(__file__).parent
key = sys.argv[1]
C = CITIES[key]
out = pathlib.Path('D:/Constellation_V2') / f'{key}-map'  # 取得データと出力はアルバム側(git 外)
out.mkdir(parents=True, exist_ok=True)
AREA = '[out:json][timeout:120];area["name"~"^(%s)$"]["admin_level"~"^(7|8)$"]->.k;' % C['city']  # 市が複数なら | で並べる
Q = {  # 京都と同じ。寺社は大都市だと多すぎるので名のあるものだけ
    'art': '(nwr["tourism"~"^(museum|gallery)$"](area.k);nwr["amenity"="arts_centre"](area.k);nwr["shop"="art"]["name"](area.k););out center tags;',
    'sight': '(nwr["amenity"="place_of_worship"]["name"]["wikidata"](area.k);nwr["tourism"="attraction"]["name"](area.k);nwr["historic"]["name"]["wikidata"](area.k););out center tags;',
    'arch': '(way["building"]["name"]["wikidata"](area.k);way["building"]["heritage"]["name"](area.k););out geom;',
    'water': '(way["waterway"="river"](area.k);way["waterway"="canal"]["name"](area.k);way["natural"="water"](area.k);relation["natural"="water"](area.k););out geom;',
    'green': '(way["leisure"~"^(park|garden)$"]["name"](area.k);nwr["natural"="peak"]["name"](area.k););out geom;',
    'wood': '(way["natural"="wood"](area.k);way["landuse"="forest"](area.k););out geom;',
    'city': 'relation["name"~"^(%s)$"]["admin_level"~"^(7|8)$"];out geom;' % C['city'],
}


def get(name):
    f = out / f'raw_{name}.json'
    if f.exists():
        return f'{name}: 取得済み'
    data = urllib.parse.urlencode({'data': AREA + Q[name]}).encode()
    last = ''
    for attempt in range(4):
        try:
            req = urllib.request.Request('https://overpass-api.de/api/interpreter', data, {'User-Agent': 'personal-map-script/1.0'})
            body = urllib.request.urlopen(req, timeout=130).read()
            if b'"remark"' in body[-600:]:
                return f'{name}: 途中で打ち切り {body[-300:]!r}'
            f.write_bytes(body)
            return f'{name}: {len(body) // 1024} KB'
        except (OSError, ValueError) as err:
            last = err
            time.sleep(8 * (attempt + 1))
    return f'{name}: 失敗 {last}'


if sys.argv[2] == 'fetch':
    with ThreadPoolExecutor(2) as ex:  # 公開サーバーの同時接続の上限に合わせる
        for r in ex.map(get, sys.argv[3:] or Q):
            print(r, flush=True)
    sys.exit()

KY = 111000.0
KX = KY * math.cos(math.radians(C['lat0']))
xy = lambda p: [round((p['lon'] - C['lon0']) * KX), round((C['lat0'] - p['lat']) * KY)]


def load(name):
    f = out / f'raw_{name}.json'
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
    if 'geometry' in el:
        return [[xy(p) for p in el['geometry']]]
    segs = [[xy(p) for p in m['geometry']] for m in el.get('members', []) if m.get('geometry') and m.get('role') != 'inner']
    res = []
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
        res.append(r)
    return res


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


fame = lambda t: ('wikipedia' in t) * 2 + ('wikidata' in t) + ('heritage' in t) * 2 + ('name:en' in t)
for el in load('art'):
    t = el.get('tags', {})
    add('gallery' if t.get('tourism') == 'gallery' or t.get('shop') == 'art' or 'ギャラリー' in t.get('name', '') else 'museum', el, 3 + fame(t))
for el in load('sight'):
    t = el.get('tags', {})
    add({'shinto': 'shrine', 'buddhist': 'temple'}.get(t.get('religion'), 'sight'), el, fame(t))
shapes = {'city': [], 'wood': [], 'park': [], 'water': [], 'river': [], 'building': []}
for el in load('arch'):
    t = el.get('tags', {})
    for r in rings(el):
        shapes['building'].append(simplify(r, 2))
    skip = t.get('tourism') in ('hotel', 'hostel', 'guest_house') or 'shop' in t or t.get('building') in ('hotel', 'retail', 'apartments') \
        or any(w in t.get('name', '') for w in ('ホテル', 'HOTEL', 'Hotel', '会議室'))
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

vf = here / f'venues_{key}.json'  # 展示(自分で見に行ったもの)。座標は緯度経度で書く
groups = {}
for x in (json.loads(vf.read_text(encoding='utf-8')) if vf.exists() else []):
    k = (round(x['lat'], 4), round(x['lon'], 4))
    g = groups.setdefault(k, dict(name=x['venue'], p=xy(x), link=x.get('link', ''), note=[]))
    g['note'].append(x['title'] + (('\n  ' + x['hours']) if x.get('hours') else ''))
for g in groups.values():
    points.append(g['p'] + ['list', g['name'], 9, g['link'], '\n'.join(g['note'])])
points.sort(key=lambda p: -p[4])
data = json.dumps({'points': points, 'shapes': shapes}, ensure_ascii=False, separators=(',', ':')).replace('<', '\\u003c')
t = (here.parent / 'kyoto-map' / 'template.html').read_text(encoding='utf-8')
t = t.replace('京都 絵地図', f"{C['jp']} 絵地図{'(' + C['year'] + ')' if key == 'aichi' else ''}").replace("' 京都'", "' %s'" % C['suffix'])
t = t.replace("kg:['KYOTOGRAPHIE 2026','#111111'],", '').replace("'KG+・展示(リスト)'", "'見た展示'")
t = t.replace('V={k:.07,x:W/2,y:H/2};', 'V={k:%s,x:W/2,y:H/2};' % C.get('k', .07))  # 最初の縮尺
(out / f'{key}.html').write_text(t.replace('__DATA__', data), encoding='utf-8')
cnt = {}
for p in points:
    cnt[p[2]] = cnt.get(p[2], 0) + 1
print(cnt, {k: len(v) for k, v in shapes.items()})
