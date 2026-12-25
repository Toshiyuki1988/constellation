# 八竹庵(ファトマ・ハッスーナ / A4 Arts Foundation)のマップ部屋を作る。
# 文・配置・切り抜きの指定は、アルバム側の 部屋.json(git に入れない)。ここにはコードだけを置く。
import json, pathlib, re
from urllib.parse import quote
import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageOps

here = pathlib.Path(__file__).parent
folder = pathlib.Path('D:/Constellation_Album/2026/ファトマ・ハッスーナ')
spec = json.loads((folder / '部屋.json').read_text(encoding='utf-8'))
out = folder / '縮小'
out.mkdir(exist_ok=True)

def cut(it, key):
    """元の写真を向きだけ直して、full(拡大用)と img(壁や台に貼る用)を作る。元の写真は変えない"""
    im = ImageOps.exif_transpose(Image.open(folder / it['src'])).convert('RGB')
    if it.get('quad'):   # 斜めに撮ったスクリーンや解説板を、正面向きに直す。quad は 2000px に縮めた画像の上の 左上・右上・右下・左下
        k = max(im.size) / 2000
        q = np.float32(it['quad']) * k
        side = lambda a, b: float(np.linalg.norm(q[a] - q[b]))
        w, h = (side(0, 1) + side(3, 2)) / 2, (side(0, 3) + side(1, 2)) / 2
        l, t, r, b = [v * k for v in it.get('pad', [0, 0, 0, 0])]
        dst = np.float32([[l, t], [l + w, t], [l + w, t + h], [l, t + h]])
        im = Image.fromarray(cv2.warpPerspective(np.asarray(im), cv2.getPerspectiveTransform(q, dst),
                             (round(w + l + r), round(h + t + b)), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE))
    if it.get('rot'):
        im = im.rotate(it['rot'], expand=True)
    full = im.copy(); full.thumbnail((2000, 2000)); full.save(out / f'{key}_full.jpg', quality=90)
    if it.get('crop'):   # 2000px に縮めた画像の上の座標
        im = full.crop(it['crop'])
    else:
        im = full.copy()
    im.thumbnail((1200, 1200)); im.save(out / f'{key}.jpg', quality=88)
    it.update(img=quote(f'縮小/{key}.jpg'), full=quote(f'縮小/{key}_full.jpg'), ar=round(im.width / im.height, 4))

def screen_quad(f):
    """暗がりに浮かぶ画面の四隅(左上, 右上, 右下, 左下)"""
    mask = (cv2.cvtColor(f, cv2.COLOR_BGR2GRAY) > 12).astype(np.uint8)
    mask = cv2.morphologyEx(mask, cv2.MORPH_CLOSE, np.ones((25, 25), np.uint8))
    p = max(cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)[0], key=cv2.contourArea).reshape(-1, 2)
    s, d = p[:, 0] + p[:, 1], p[:, 0] - p[:, 1]
    return [p[s.argmin()], p[d.argmax()], p[s.argmax()], p[d.argmin()]]

def slides(it, key):
    """動画から静止画を切り出し、貼る面と同じ大きさの正面向きにする。動画そのものはページで使わない"""
    w, h = Image.open(out / f'{key}.jpg').size
    dst = np.float32([[0, 0], [w, 0], [w, h], [0, h]])
    urls = []
    for i, s in enumerate(it['slides']['shots']):
        cap = cv2.VideoCapture(str(folder / s['src']))
        cap.set(cv2.CAP_PROP_POS_MSEC, s['t'] * 1000)
        ok, f = cap.read()
        assert ok, s
        q = np.float32(s.get('quad') or screen_quad(f))
        f = cv2.warpPerspective(f, cv2.getPerspectiveTransform(q, dst), (w, h), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
        Image.fromarray(cv2.cvtColor(f, cv2.COLOR_BGR2RGB)).save(out / f'{key}_s{i:02d}.jpg', quality=88)
        urls.append(quote(f'縮小/{key}_s{i:02d}.jpg'))
    it.update(img=urls[0], full=urls[0], sec=it['slides']['sec'], slides=urls)

def card(it, key):
    """写真ではなく、文の札。it['card'] の行を描き、it['essay'] の md を拡大表示の本文にする"""
    im = Image.new('RGB', (600, 800), '#e9e2d2')
    d = ImageDraw.Draw(im)
    for i, line in enumerate(it['card']):
        d.text((300, 250 + i * 100), line, fill='#241b12', anchor='mm', font=ImageFont.truetype('C:/Windows/Fonts/yumin.ttf', 76 if i == 0 else 38))
    im.save(out / f'{key}.jpg', quality=90)
    md = (folder / it['essay']).read_text(encoding='utf-8')
    md = re.sub(r'\[([^\]]*)\]\((\S*)\)', r'\1', md.split('\n## 参照')[0])
    it.update(img=quote(f'縮小/{key}.jpg'), ar=0.75, text=re.sub(r'(?m)^#+ ', '', md).strip())

for n, it in enumerate(spec['items']):
    (card if 'card' in it else cut)(it, f'h{n:02d}')
    if it.get('slides'):
        slides(it, f'h{n:02d}')
if spec.get('phone'):
    cut(spec['phone'], 'phone')
    if spec['phone'].get('slides'):
        slides(spec['phone'], 'phone')

page = (here / 'hachiku.html').read_text(encoding='utf-8')
page = page.replace('__PROPS__', (here / 'props.js').read_text(encoding='utf-8'))
page = page.replace('__DATA__', json.dumps(spec, ensure_ascii=False, separators=(',', ':')).replace('</', '<\\/'))
(folder / '迷宮.html').write_text(page, encoding='utf-8')
print('items', len(spec['items']))
