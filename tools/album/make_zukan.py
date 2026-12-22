# 「図鑑」: 川内展の野田幸江の作品リスト(IMG_9274 の図)を、SVG に描き直す。
# 図の物の位置に、図の写真を切り抜いたものと番号を置き、題の一覧を下に添える。壁に 1 枚掛ける(make_kawauchi.py)。
# 切り抜きは展覧会の写真から作るので、出力(図鑑.svg)はアルバム側に置き、公開しない(git に入れない)。
import base64, io, pathlib
from PIL import Image, ImageOps
DST = pathlib.Path('D:/Constellation_Album/2026/それを生きる 川内倫子、野田幸江')
N = {1:'Flower — 黄花コスモス・スクエア①',2:'白の凝縮 2026〜②',3:'Flower — セイタカアワダチソウ球体 —',4:'なでる — 綿毛と土と圧 —',
 5:'イヌビエの中になぜケイヌビエができるのか',6:'チューリップのめしべ',7:'白の凝縮 2026〜③',8:'Flower — 黄花コスモス・6面体—①',9:'朽ち木の絵画(a&b)',
 10:'土手のススキ — 降雨経年劣化 —',11:'田んぼ — 稲の根・スクエア手織り —',12:'田んぼ — 稲の根とお米の膜 —',13:'無題 — painting —',14:'セイタカアワダチソウの枕',
 15:'ガマの凝縮',16:'造花',17:'タイサンボクのおしべ',18:'朽ち木と土の絵画',19:'白の凝縮 2026〜④',20:'なでる — ゆらゆら・綿毛と土と圧 —',
 21:'Flower — 黄花コスモス —',22:'なでる — 小さな円柱 —',23:'造花',24:'土手のススキとセイタカアワダチソウ',25:'チガヤの芯で閉じる',26:'黄花コスモスの綿糸',
 27:'Flower — 黄花コスモス・6面体 —②',28:'田んぼ — 米のキューブ —',29:'Flower — 黄花コスモス・スクエア②',30:'蜘蛛の糸とサツキ',31:'田んぼ — 稲の根と米 —',32:'白の凝縮 2026〜①'}
A = {1:'サツキ落雁',2:'フヨウ種',3:'ススキ種',4:'土',5:'もち',6:'鉄筋',7:'雑草種(ススキ・キバナコスモス・仙人草ほか)',8:'タンポポ種',9:'ガマ・わた毛',10:'泥',
 11:'もち',12:'オオスズメバチ',13:'翁草(オキナグサ)種',14:'わた毛,土',15:'矢じり',16:'シカのフン',17:'地層',18:'ハスの種',19:'コブナグサ種',20:'セイタカアワダチソウゼリー',21:'米粒',22:'泥'}
# 図(IMG_9274 を長辺 1200 に縮めた座標)の、物の位置(目で読んだ概数。±8px)
POS = {'1':(219,175),'2':(253,127),'3':(281,200),'4':(300,163),'5':(417,181),'6':(540,250),'7':(577,188),'8':(650,190),'9':(840,183),'10':(905,150),
 '11':(990,197),'12':(1002,243),'13':(1010,152),'14':(1043,150),'15':(1090,285),'16':(1124,285),'17':(1048,303),'18':(994,318),'19':(925,330),'20':(880,285),
 '21':(833,272),'22':(803,295),'23':(738,375),'24':(714,333),'25':(667,331),'26':(643,289),'27':(487,375),'28':(400,283),'29':(365,312),'30':(190,265),'31':(208,298),'32':(142,275),
 'a-1':(103,196),'a-2':(140,170),'a-3':(165,192),'a-4':(493,243),'a-5':(635,232),'a-6':(673,209),'a-7':(713,181),'a-8':(755,198),'a-9':(767,250),'a-10':(945,201),'a-11':(945,220),
 'a-12':(973,150),'a-13':(1048,270),'a-14':(850,311),'a-15':(830,303),'a-16':(687,272),'a-17':(605,296),'a-18':(565,322),'a-19':(527,372),'a-20':(289,282),'a-21':(225,283),'a-22':(90,257)}
orig = ImageOps.exif_transpose(Image.open(DST / 'IMG_9274.jpg')).convert('RGB'); K = orig.width / 1200
SC, OX, OY = 2.353, 100, 100            # 図の画素 → SVG
sx = lambda px: OX + (px - 68) * SC
sy = lambda py: OY + (py - 105) * SC
W, TOP = 2600, 0
def crop(cx, cy, r=19):
    im = orig.crop((int((cx - r) * K), int((cy - r) * K), int((cx + r) * K), int((cy + r) * K))).resize((96, 96))
    b = io.BytesIO(); im.save(b, 'JPEG', quality=72); return base64.b64encode(b.getvalue()).decode()
esc = lambda s: s.replace('&', '&amp;').replace('<', '&lt;')
o = [f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="{W}" height="1250" viewBox="0 0 {W} 1250" font-family="Yu Gothic, Hiragino Sans, sans-serif">',
     f'<rect width="{W}" height="1250" fill="#f7f4ec"/><text x="100" y="70" font-size="44" font-weight="bold" fill="#2a2a2a">図鑑 — 野田幸江</text>',
     f'<text x="660" y="70" font-size="24" fill="#777">「それを生きる」の台の上の作品。図録の配置図を描き直し、図の写真を、同じ場所に置いた(機械による切り抜きと読み取り。誤りを含みます)</text>',
     f'<rect x="{sx(68)}" y="{sy(148)}" width="{sx(1088)-sx(68)}" height="{sy(345)-sy(148)}" fill="#ece7d6" stroke="#8a8470" stroke-width="3"/>']
for k, (px, py) in POS.items():
    cx, cy = sx(px), sy(py); r = 40
    o.append(f'<clipPath id="c{k}"><circle cx="{cx:.0f}" cy="{cy:.0f}" r="{r}"/></clipPath>')
    o.append(f'<image x="{cx-r:.0f}" y="{cy-r:.0f}" width="{2*r}" height="{2*r}" clip-path="url(#c{k})" xlink:href="data:image/jpeg;base64,{crop(px, py)}"/>')
    o.append(f'<circle cx="{cx:.0f}" cy="{cy:.0f}" r="{r}" fill="none" stroke="{"#b5651d" if k.startswith("a") else "#2d5d8a"}" stroke-width="3"/>')
    o.append(f'<text x="{cx+r*0.55:.0f}" y="{cy-r*0.45:.0f}" font-size="26" font-weight="bold" fill="#1c1c1c" stroke="#f7f4ec" stroke-width="6" paint-order="stroke">{k}</text>')
# 題の一覧(3 列)
rows = [(f'a-{i}', A[i]) for i in A] + [(str(i), N[i]) for i in N]
y0 = sy(400); colw = (W - 200) / 3; per = (len(rows) + 2) // 3
for i, (k, t) in enumerate(rows):
    c, r = divmod(i, per)
    o.append(f'<text x="{100+c*colw:.0f}" y="{y0+r*34:.0f}" font-size="24" fill="#222"><tspan font-weight="bold" fill="{"#b5651d" if k.startswith("a") else "#2d5d8a"}">{k}</tspan>　{esc(t)}</text>')
import json
ZK = [{'k': k, 't': (A[int(k[2:])] if k.startswith('a-') else N[int(k)]), 'cx': round(sx(px)), 'cy': round(sy(py)), 'px': px, 'py': py} for k, (px, py) in POS.items()]
(DST / '図鑑データ.json').write_text(json.dumps({'W': W, 'H': 1250, 'r': 40, 'items': ZK}, ensure_ascii=False), encoding='utf-8')
o.append('</svg>')
(DST / '図鑑.svg').write_text('\n'.join(o), encoding='utf-8'); print('図鑑.svg', len('\n'.join(o)) // 1024, 'KB')
