# 福島あつし「灼熱の太陽の下で」のマップ部屋を作る。写真から絵の面を切り出して 作品/ に置き、fukushima.html に埋め込む。
# 写真・文(部屋.json, 論考.md)はアルバム側(git に入れない)。座標は、長辺 800px に縮めた写真の上の 左上,右上,右下,左下。
import json, pathlib, re
from urllib.parse import quote
from PIL import Image, ImageOps

folder = pathlib.Path('D:/Constellation_Album/2026/KYOTOGRAPHIE 2026 福島あつし')
out = folder / '作品'; out.mkdir(exist_ok=True)
QUADS = {
    'leaves': [(0,66),(599,158),(599,755),(0,799)], 'water': [(53,222),(287,200),(281,628),(62,546)],
    'worms': [(11,160),(799,192),(799,443),(20,530)], 'couple': [(60,132),(488,138),(432,578),(122,578)],
    'fire': [(0,127),(599,66),(599,757),(0,648)], 'face': [(0,50),(599,153),(599,655),(0,742)],
    'shed': [(0,101),(797,101),(786,508),(0,531)], 'harvest': [(14,161),(799,165),(799,515),(18,511)],
    'burn': [(0,12),(799,8),(799,592),(0,590)], 'nap': [(48,95),(770,86),(780,570),(50,580)],
    'net': [(2,123),(598,87),(550,768),(35,708)],
    'floor1': [(167,100),(412,100),(555,520),(12,520)], 'floor2': [(168,170),(440,170),(596,600),(25,600)],
}

def load(name):
    return ImageOps.exif_transpose(Image.open(folder / name)).convert('RGB')

def cut(src, q, size=None):
    im = load(src); k = max(im.size) / 800
    a, b, c, d = [(x * k, y * k) for x, y in q]
    if not size:
        dist = lambda p, r: ((p[0]-r[0])**2 + (p[1]-r[1])**2) ** .5
        w, h = (dist(a, b) + dist(d, c)) / 2, (dist(a, d) + dist(b, c)) / 2
        s = min(1, 1600 / max(w, h)); size = (round(w * s), round(h * s))
    return im.transform(size, Image.QUAD, (*a, *d, *c, *b), Image.BICUBIC)

def save(im, name):
    im.save(out / name, quality=90)
    return quote('作品/' + name)

spec = json.loads((folder / '部屋.json').read_text(encoding='utf-8'))
items = []
for p in spec['paintings']:
    im = cut(p['src'], QUADS[p['key']])
    items.append(dict(p, img=save(im, p['key'] + '.jpg'), ar=round(im.width / im.height, 4)))
for p in spec['floor']:
    items.append(dict(p, img=save(cut(p['src'], QUADS[p['key']], (800, 1550)), p['key'] + '.jpg'), ar=800/1550, floor=True,
                      text='会場のガラスのテーブルに並んでいた写真。上から見下ろして見る。'))
# 野菜の壁(会場の写真の、野菜が山になっている所)
veg = save(cut('IMG_8083.jpg', [(20,170),(270,170),(270,420),(20,420)], (1024, 1024)), 'veg.jpg')
pn = load('IMG_8076.jpg'); pn.thumbnail((1600, 1600)); panel = save(pn, 'panel.jpg')

essay = (folder / '論考.md').read_text(encoding='utf-8')
essay = re.sub(r'(?m)^#+ ', '', essay.split('\n## 参照')[0]).strip()
D = {'items': items, 'reads': spec['reads'], 'essay': essay, 'veg': veg, 'panel': panel}
page = (pathlib.Path(__file__).parent / 'fukushima.html').read_text(encoding='utf-8')
page = page.replace('//__VIEWER__', (pathlib.Path(__file__).parent / 'viewer.js').read_text(encoding='utf-8'))
# make.py が読めるように、D は 1 行の純 JSON で置く
page = page.replace('__DATA__', 'const D=' + json.dumps(D, ensure_ascii=False, separators=(',', ':')).replace('<', '\\u003c') + ';')
(folder / '迷宮.html').write_text(page, encoding='utf-8')
print('items', len(items))
