# 田中功起「時間がない(ときに眠ること)」のマップ部屋を作る。写真から作品の面を切り出して 作品/ に置き、tanaka.html に埋め込む。
# 写真・文(部屋.json, 論考.md)・曲はアルバム側(git に入れない)。
# 座標は、長辺 2212px に縮めた写真の上の 左上,右上,右下,左下。
import json, pathlib, re
from urllib.parse import quote
from PIL import Image, ImageOps, ImageFilter, ImageChops

folder = next(pathlib.Path('D:/Constellation_Album/2026').glob('FOCUS*田中功起*'))
out = folder / '作品'; out.mkdir(exist_ok=True)
Q = {  # 鍵: (写真, 4 隅)
    'lucid': ('6108', [(237,32),(1928,42),(1853,818),(295,795)]),
    'cat_blue': ('6108', [(726,843),(1573,855),(1529,1626),(745,1608)]),
    'origami': ('8816', [(944,171),(1575,171),(1506,804),(938,803)]),
    'dolls': ('8816', [(938,1115),(1557,1117),(1547,1726),(937,1722)]),
    'cat_stretch': ('8816', [(82,1362),(691,1362),(689,1972),(76,1977)]),
    'nabe': ('8818', [(883,1400),(1478,1397),(1470,1800),(884,1810)]),
    'calendar': ('8819', [(104,305),(1497,322),(1568,1715),(18,1712)]),
    'lockers': ('8822', [(518,264),(999,297),(1005,752),(530,760)]),
    'desk': ('8822', [(9,771),(576,764),(584,1241),(70,1297)]),
    'meal': ('8822', [(1773,736),(2113,744),(2100,1218),(1770,1115)]),
    'balloon': ('8823', [(142,573),(552,573),(557,983),(144,985)]),
    'shelf': ('8823', [(230,1365),(642,1358),(645,1775),(232,1780)]),
    'cups': ('8824', [(273,232),(560,166),(560,625),(275,640)]),
    'clockroom': ('8824', [(560,849),(920,875),(932,1390),(559,1307)]),
    'q_life': ('8824', [(921,632),(1540,602),(1539,1137),(922,1073)]),
    'classroom': ('8825', [(545,245),(1659,236),(1659,1072),(568,1040)]),
    'kitchen': ('8826', [(735,275),(1068,390),(1062,843),(738,820)]),
    'q_flood': ('8826', [(163,806),(774,849),(776,1274),(176,1382)]),
    'girl': ('8826', [(1059,1057),(1483,1076),(1472,1592),(1058,1482)]),
    'curtain': ('8827', [(1009,204),(1560,211),(1542,767),(1001,764)]),
    'q_passive': ('8827', [(403,1028),(993,1034),(990,1384),(404,1378)]),
    'hands': ('8827', [(995,1035),(1531,1038),(1514,1563),(989,1560)]),
    'sleepcat': ('8832', [(95,90),(629,97),(626,619),(89,618)]),
    'tomato': ('8832', [(80,884),(621,884),(616,1424),(73,1426)]),
    'collage': ('8832', [(1156,103),(1675,107),(1678,625),(1155,624)]),
    'purple': ('8832', [(1154,884),(1680,885),(1681,1418),(1153,1417)]),
    'q_quality': ('8832', [(625,660),(1148,660),(1148,1090),(625,1090)]),
    'q_alone': ('8832', [(1628,657),(2212,660),(2212,1097),(1629,1097)]),
    'bed': ('8833', [(292,48),(2005,52),(2030,1160),(280,1165)]),
    'cat_red': ('8833', [(92,1181),(496,1178),(486,1588),(70,1597)]),
    'cat_pink': ('8833', [(1060,1168),(1451,1167),(1458,1575),(1061,1577)]),
    'cat_sky': ('8833', [(1531,1162),(1920,1160),(1936,1562),(1543,1567)]),
}
TV = {'tv_red': ('8825', [(248,672),(590,678),(592,880),(252,872)]),
      'tv_two': ('8815', [(748,956),(1074,954),(1073,1139),(750,1138)]),
      'tv_one': ('8827', [(0,1380),(792,1383),(789,1828),(0,1820)])}

def load(n):
    f = next(folder.glob(f'IMG_{n}.[jJ][pP]*'))
    return ImageOps.exif_transpose(Image.open(f)).convert('RGB')

def cut(n, q):
    im = load(n); k = max(im.size) / 2212
    a, b, c, d = [(x * k, y * k) for x, y in q]
    dist = lambda p, r: ((p[0]-r[0])**2 + (p[1]-r[1])**2) ** .5
    w, h = (dist(a, b) + dist(d, c)) / 2, (dist(a, d) + dist(b, c)) / 2
    s = min(1, 1600 / max(w, h))
    return im.transform((round(w * s), round(h * s)), Image.QUAD, (*a, *d, *c, *b), Image.BICUBIC)

def save(im, name, **kw):
    im.save(out / name, **(kw or {'quality': 90}))
    return quote('作品/' + name)

spec = json.loads((folder / '部屋.json').read_text(encoding='utf-8'))
items = []
for p in spec['items']:
    im = cut(*Q[p['key']])
    items.append(dict(p, img=save(im, p['key'] + '.jpg'), ar=round(im.width / im.height, 4)))
tv = {k: save(cut(*v), k + '.jpg') for k, v in TV.items()}

# 部屋の物に使う小さな面(会場の写真から)
def patch(n, box, name):
    im = load(n); k = max(im.size) / 2212
    return save(im.crop([round(v * k) for v in box]).resize((256, 256)), name + '.jpg')
tex = {'card': patch('8815', (665, 1390, 860, 1580), 'p_card'), 'wood': patch('8827', (120, 1400, 300, 1560), 'p_wood')}

# 猫の線だけを抜き出す(行ごとの地の色との差)と、線の消えた地
im = cut(*Q['cat_stretch']).resize((600, 600))
empty = Image.new('RGB', im.size)
for y in range(im.height):
    row = sorted(im.crop((0, y, im.width, y + 1)).getdata(), key=sum)
    empty.paste(row[len(row) * 6 // 10], (0, y, im.width, y + 1))
diff = ImageChops.subtract(empty.convert('L'), im.convert('L'))
alpha = diff.point(lambda v: 255 if v > 14 else 0)
alpha.paste(0, (0, 0, 12, 600)); alpha.paste(0, (588, 0, 600, 600))
alpha = alpha.filter(ImageFilter.MaxFilter(5))
line = Image.new('RGBA', im.size, (252, 250, 244, 0)); line.putalpha(alpha)
tex['empty'] = save(empty, 'p_empty.jpg'); tex['line'] = save(line, 'p_line.png', optimize=True)

essay = (folder / '論考.md').read_text(encoding='utf-8')
essay = re.sub(r'(?m)^#+ ', '', essay.split('\n## 参照')[0]).strip()
D = {'items': items, 'reads': spec['reads'], 'essay': essay, 'tv': tv, 'tex': tex, 'song': quote('nemuri-solo-guitar.wav')}
assert (folder / 'nemuri-solo-guitar.wav').exists()
page = (pathlib.Path(__file__).parent / 'tanaka.html').read_text(encoding='utf-8')
# make.py が読めるように、D は 1 行の純 JSON で置く
page = page.replace('__DATA__', 'const D=' + json.dumps(D, ensure_ascii=False, separators=(',', ':')).replace('<', '\\u003c') + ';')
(folder / '迷宮.html').write_text(page, encoding='utf-8')
print('items', len(items))
