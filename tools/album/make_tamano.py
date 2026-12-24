# 玉野大介展「秋分」のマップ部屋を作る。作品写真から絵の面を切り出して 作品/ に置き、tamano.html に埋め込む。
# 写真・文(部屋.json, 論考.md)はアルバム側(git に入れない)。ここにはコードと切り出しの座標だけを置く。
# 座標は、長辺 800px に縮めた写真の上の 左上,右上,右下,左下。使い方: python make_tamano.py
import json, pathlib, re
from urllib.parse import quote
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageOps
folder = pathlib.Path('D:/Constellation_Album/2026/「秋分」　玉野大介 展')
Q = {
 'kitsuen':(8688,[(38,154),(401,154),(402,453),(45,454)]), 'agura':(8688,[(498,188),(771,189),(763,419),(495,415)]),
 'tsuma':(8689,[(20,214),(116,214),(119,342),(25,342)]), 'ketsudan':(8689,[(230,175),(521,176),(519,415),(233,415)]),
 'owarai':(8689,[(653,198),(763,198),(760,361),(651,361)]),
 'hanger':(8690,[(56,213),(204,217),(208,338),(69,345)]), 'tanuki':(8690,[(405,198),(501,196),(494,342),(400,337)]),
 'hige':(8691,[(48,161),(430,165),(424,474),(53,468)]), 'seibutsu':(8691,[(594,207),(747,207),(739,405),(591,403)]),
 'toilet':(8692,[(13,140),(400,144),(399,458),(24,454)]), 'denshin':(8692,[(510,194),(782,193),(775,397),(509,397)]),
 'mado':(8693,[(18,66),(305,58),(313,431),(33,433)]), 'kannon':(8693,[(530,196),(738,194),(749,478),(536,476)]),
 'jungle':(8694,[(80,170),(536,175),(521,703),(90,696)]), 'suberidai':(8695,[(29,147),(541,133),(510,709),(72,707)]),
 'clinic':(8696,[(89,72),(698,81),(682,527),(102,536)]), 'boat':(8697,[(14,200),(569,200),(548,643),(31,639)]),
 'hei':(8698,[(25,209),(576,221),(558,654),(30,649)]), 'heijo':(8699,[(59,308),(504,308),(500,612),(62,612)]),
 'mure1':(8700,[(37,210),(252,210),(252,387),(37,387)]), 'mure2':(8700,[(324,234),(515,234),(515,366),(324,366)]),
 'mure3':(8700,[(570,208),(789,210),(789,387),(570,385)]),
}
out = folder / '作品'; out.mkdir(exist_ok=True)
cache = {}
for key, (n, pts) in Q.items():
    if n not in cache:
        cache[n] = ImageOps.exif_transpose(Image.open(folder / f'IMG_{n}.jpg')).convert('RGB')
    im = cache[n]; s = max(im.size) / 800
    (a, b, c, d) = [(x * s, y * s) for x, y in pts]
    dist = lambda p, q: ((p[0]-q[0])**2 + (p[1]-q[1])**2) ** .5
    w, h = (dist(a, b) + dist(d, c)) / 2, (dist(a, d) + dist(b, c)) / 2
    k = min(1, 1600 / max(w, h)); size = (round(w * k), round(h * k))
    im.transform(size, Image.QUAD, (*a, *d, *c, *b), Image.BICUBIC).save(out / f'{key}.jpg', quality=90)

def save_ar(key):
    with Image.open(out / key) as im:
        return quote('作品/' + key), round(im.width / im.height, 4)

# 「ひげ」: 人の形を切り抜いた絵(公園で眠る人)と、人のいない地面だけの絵を作る(座標は 作品/hige.jpg を幅1600にした時の値)
MAN = [(20,620),(60,600),(190,595),(320,470),(420,405),(520,398),(845,435),(1000,520),(1180,640),(1262,698),(1355,700),(1445,732),(1482,808),(1515,848),
       (1445,908),(1370,918),(1260,898),(1150,918),(960,912),(830,872),(720,795),(620,702),(470,665),(385,695),(300,785),(220,815),(160,850),(0,858),(0,765),(62,748),(112,700),(100,680),(30,652)]
hige = Image.open(out / 'hige.jpg').convert('RGB')
k = hige.width / 1600
mask = Image.new('L', hige.size, 0)
ImageDraw.Draw(mask).polygon([(x * k, y * k) for x, y in MAN], fill=255)
man = hige.copy(); man.putalpha(mask.filter(ImageFilter.GaussianBlur(1.5)))
box = mask.getbbox(); man.crop(box).save(out / 'sleeper.png')
# 地面の下の帯を、鏡写しに敷きつめて、人の所を埋める
strip = hige.crop((0, round(930 * k), hige.width, hige.height - 8))
fill = hige.copy(); y, flip = round(375 * k), True
while y < box[3] + 20:
    fill.paste(ImageOps.flip(strip) if flip else strip, (0, y)); y += strip.height; flip = not flip
soft = mask.filter(ImageFilter.MaxFilter(21)).filter(ImageFilter.GaussianBlur(22 * k))
Image.composite(fill, hige, soft).save(out / 'hige_empty.jpg', quality=90)

spec = json.loads((folder / '部屋.json').read_text(encoding='utf-8'))
items = []
for p in spec['paintings']:
    img, ar = save_ar(p['key'] + '.jpg')
    items.append(dict(p, img=img, ar=ar))

# 丸い台の上のもの: 写真から多角形で切り抜く
st = spec['stool']
im = ImageOps.exif_transpose(Image.open(folder / st['src'])).convert('RGB'); s_ = max(im.size) / 800
pts = [(x * s_, y * s_) for x, y in [(232,501),(244,498),(250,512),(252,528),(261,548),(250,556),(232,552),(220,544),(222,530),(228,528)]]
m = Image.new('L', im.size, 0); ImageDraw.Draw(m).polygon(pts, fill=255)
im.putalpha(m.filter(ImageFilter.GaussianBlur(2))); im.crop(m.getbbox()).save(out / 'stool.png')
img, ar = save_ar('stool.png')
stool = {'img': img, 'ar': ar, 'title': st['title'], 'text': st['text']}

# 外観(蔦の家)
ex = ImageOps.exif_transpose(Image.open(folder / 'IMG_8701.jpg')).convert('RGB'); ex.thumbnail((1200, 1600)); ex.save(out / 'facade.jpg', quality=88)

essay = (folder / '論考.md').read_text(encoding='utf-8')
essay = re.sub(r'(?m)^#+ ', '', essay.split('\n## 参照')[0]).strip()
sl, sar = save_ar('sleeper.png')
D = {'items': items, 'reads': spec['reads'], 'essay': essay, 'stool': stool, 'facade': quote('作品/facade.jpg'),
     'sleeper': {'img': sl, 'ar': sar}, 'empty': quote('作品/hige_empty.jpg')}
page = (pathlib.Path(__file__).parent / 'tamano.html').read_text(encoding='utf-8')
# make.py が読めるように、D は 1 行の純 JSON で置く
page = page.replace('__DATA__', 'const D=' + json.dumps(D, ensure_ascii=False, separators=(',', ':')).replace('<', '\\u003c') + ';')
(folder / '迷宮.html').write_text(page, encoding='utf-8')
print('paintings', len(items))
