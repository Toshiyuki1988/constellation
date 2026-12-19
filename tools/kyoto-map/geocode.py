# venues.json の各会場に座標を付ける(住所は国土地理院の住所検索、公式会場は確認済みの座標)
import json, re, ssl, pathlib, unicodedata, urllib.request, urllib.parse
from concurrent.futures import ThreadPoolExecutor

rows = json.loads(pathlib.Path('venues.json').read_text(encoding='utf-8'))
KNOWN = {'京都文化博物館': (35.009323, 135.762299), '嶋臺': (35.01115, 135.76078), '誉田屋源兵衛': (35.007923, 135.757874),
         '八竹庵': (35.007912, 135.756393), '京セラ美術館': (35.01356, 135.78329), 'ygion': (35.005917, 135.772614),
         'ASPHODEL': (35.004768, 135.773300), '有斐斎': (35.02421, 135.75735), '東本願寺': (34.99123, 135.75839), '重信会館': (34.991192, 135.761475)}
EXTRA = {'OSCAAR': '京都市北区紫野東野町1', 'OM ART': '京都市下京区東塩小路町735-3', 'agnes': '京都市東山区祇園町南側570-128',
         'Four Nines': '京都市東山区祇園町南側570-122', 'Long Slow': '京都市左京区田中上柳町126-3', 'THE GATE': '京都市中京区備前島町310', 'ル ラボ': '京都市中京区下樵木町206', 'TUNE STAY': '京都市下京区夷之町708', 'モクシー': '京都市中京区西ノ京南聖町12'}


def locate(x):
    for k, p in KNOWN.items():
        if k in x['venue']:
            return p, ''
    addr = next((a for k, a in EXTRA.items() if k in x['venue']), None) or (x['addresses'][0] if x['addresses'] else '')
    if not addr:
        return None, ''
    q = unicodedata.normalize('NFKC', addr).split(' ')[0].replace('京都府', '')
    r = json.load(urllib.request.urlopen('https://msearch.gsi.go.jp/address-search/AddressSearch?q=' + urllib.parse.quote(q), timeout=20))
    hit = next((h for h in r if '京都市' in h['properties']['title']), None)
    if not hit:
        return None, addr
    lon, lat = hit['geometry']['coordinates']
    return (lat, lon), addr


with ThreadPoolExecutor(4) as ex:
    for x, (p, addr) in zip(rows, ex.map(locate, rows)):
        x['pos'], x['address'] = p, addr
pathlib.Path('venues.json').write_text(json.dumps(rows, ensure_ascii=False, indent=1), encoding='utf-8')
print('座標あり', sum(1 for x in rows if x['pos']), '/', len(rows))
print('座標なし', [x['venue'] for x in rows if not x['pos']])
