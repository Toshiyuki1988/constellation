# ../kyoto.html の地図データに道路(raw_road.json)を足して map2026-mock.html を作る
import json, math, pathlib
here = pathlib.Path(__file__).parent
src = here.parent
line = next(l for l in (src / 'kyoto.html').read_text(encoding='utf-8').splitlines() if l.startswith('const D='))
D = json.loads(line[8:].rstrip(';'))
KY = 111000.0
KX = KY * math.cos(math.radians(35.01))
D['shapes']['road'], D['shapes']['major'] = [], []
for el in json.loads((src / 'raw_road.json').read_text(encoding='utf-8'))['elements']:
    pts = [[round((p['lon'] - 135.76) * KX), round((35.01 - p['lat']) * KY)] for p in el['geometry']]
    keep = [pts[0]]
    for p in pts[1:-1]:
        if math.dist(p, keep[-1]) >= 25:
            keep.append(p)
    keep.append(pts[-1])
    big = el['tags']['highway'] in ('trunk', 'primary', 'secondary', 'tertiary')
    D['shapes']['major' if big else 'road'].append(keep)
if D.get('cover'):
    D['cover'] = '../' + D['cover']
data = json.dumps(D, ensure_ascii=False, separators=(',', ':')).replace('<', '\\u003c')
out = here / 'map2026-mock.html'
out.write_text((here / 'template.html').read_text(encoding='utf-8').replace('__DATA__', data), encoding='utf-8')
print(out.stat().st_size // 1024, 'KB', len(D['shapes']['road']), len(D['shapes']['major']))
