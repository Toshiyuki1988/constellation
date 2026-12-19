# OpenStreetMap(Overpass API)から京都市の施設・名所・建築・自然を取得して raw_*.json に保存する
import sys, time, pathlib, urllib.request, urllib.parse, urllib.error
from concurrent.futures import ThreadPoolExecutor

base = pathlib.Path(__file__).parent
AREA = '[out:json][timeout:90];area["name"="京都市"]["admin_level"="7"]->.k;'
Q = {
    'art': '(nwr["tourism"~"^(museum|gallery)$"](area.k);nwr["amenity"="arts_centre"](area.k);nwr["shop"="art"]["name"](area.k););out center tags;',
    'sight': '(nwr["amenity"="place_of_worship"]["name"](area.k);nwr["tourism"="attraction"]["name"](area.k);nwr["historic"]["name"]["wikidata"](area.k););out center tags;',
    'arch': '(way["building"]["name"]["wikidata"](area.k);way["building"]["heritage"]["name"](area.k););out geom;',
    'water': '(way["waterway"="river"](area.k);way["waterway"="canal"]["name"](area.k);way["natural"="water"](area.k);relation["natural"="water"](area.k););out geom;',
    'green': '(way["leisure"~"^(park|garden)$"]["name"](area.k);nwr["natural"="peak"]["name"](area.k););out geom;',
    'wood': '(way["natural"="wood"](area.k);way["landuse"="forest"](area.k);relation["natural"="wood"](area.k);relation["landuse"="forest"](area.k););out geom;',
    'city': 'relation["name"="京都市"]["admin_level"="7"];out geom;',
}


def get(name):
    f = base / f'raw_{name}.json'
    if f.exists():
        return f'{name}: 取得済み'
    data = urllib.parse.urlencode({'data': AREA + Q[name]}).encode()
    for attempt in range(4):
        try:
            req = urllib.request.Request('https://overpass-api.de/api/interpreter', data, {'User-Agent': 'personal-map-script/1.0'})
            body = urllib.request.urlopen(req, timeout=100).read()
            if b'"remark"' in body[-600:]:
                return f'{name}: 途中で打ち切り {body[-300:]!r}'
            f.write_bytes(body)
            return f'{name}: {len(body) // 1024} KB'
        except (urllib.error.URLError, TimeoutError) as err:
            last = err
            time.sleep(8 * (attempt + 1))
    return f'{name}: 失敗 {last}'


with ThreadPoolExecutor(2) as ex:  # 公開サーバーの同時接続の上限に合わせる
    for r in ex.map(get, sys.argv[1:] or Q):
        print(r, flush=True)
