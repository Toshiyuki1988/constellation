# 「THANDIWE MURIU タンディウェ・ムリウ Camo」(誉田屋源兵衛 竹院の間)の迷宮を作る。
# 間取りは、町家(通り庭・坪庭・座敷)に根ざした創作。解説板と撮影した写真から組む。
# 異変は 1 つだけ(牡丹のワックス・プリントの壁に、柄へ溶けた人影)。アルゴリズムの異変(anomaly.js)は載せない。
# 使い方: python make_thandiwe.py   (そのあと python make.py で地図と幽霊を作り直す)
import json, pathlib, sys
from PIL import Image, ImageOps

ALB = pathlib.Path('D:/Constellation_Album/2026')
DST = ALB / 'THANDIWE MURIU タンディウェ・ムリウ Camo'
if not (DST / '情報.json').exists():
    sys.exit('情報.json がありません')

(DST / '縮小').mkdir(exist_ok=True)
for f in sorted(DST.glob('IMG_*.jpg')):
    out = DST / '縮小' / f.name
    if not out.exists():
        with Image.open(f) as im:
            im = ImageOps.exif_transpose(im).convert('RGB')
            im.thumbnail((1200, 1200))
            im.save(out, quality=82)

def P(n): return f'縮小/IMG_{n}.jpg'
L = {
    'art': ['7619', '7620', '7621', '7622', '7623', '7625', '7627', '7627(1)', '7629'],  # 〈Camo〉の人物像
    'snap': ['7630', '7631', '7632', '7624', '7628', '7634'],                           # 会場の記録写真
    'mth': ['7637', '7638', '7639'],                                                    # 一如(More Than Half)
    'kimono': ['7641', '7643'],                                                         # 着物
    'tokonoma': ['7626'],                                                               # 床の間の小さな展示
    'screen': '7635',                                                                   # ことわざの画面
    'boards': ['7617', '7618', '7633', '7636', '7640', '7642'],
}
photos = L['art'] + L['snap'] + L['mth'] + L['kimono'] + L['tokonoma'] + [L['screen']]
D = {'items': [{'img': P(n), 'zone': 'A'} for n in photos]}
T = {}
for n in L['boards'] + [L['screen']]:
    T[P(n)] = (DST / '読み取り' / f'IMG_{n}.txt').read_text(encoding='utf-8').strip()
js = lambda o: json.dumps(o, ensure_ascii=False, separators=(',', ':')).replace('<', '\\u003c')

html = (pathlib.Path(__file__).parent / 'thandiwe.html').read_text(encoding='utf-8')
parts = (pathlib.Path(__file__).parent / 'parts3d.js').read_text(encoding='utf-8')
html = html.replace('__PARTS3D__', parts)
for k, v in {'__D__': js(D), '__T__': js(T), '__L__': js(L)}.items():
    assert k in html, k
    html = html.replace(k, v)
(DST / '迷宮.html').write_text(html, encoding='utf-8')
print('書きました:', DST / '迷宮.html', len(html))
