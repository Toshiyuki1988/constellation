# 台の上の物を、実際の写真から切り抜いて、台/*.png にする(私的利用。写真は公開しない)
import pathlib, sys
from PIL import Image, ImageOps, ImageDraw, ImageFilter
D = pathlib.Path('D:/Constellation_Album/2026/それを生きる 川内倫子、野田幸江')
out = D / '台'; out.mkdir(exist_ok=True)
K = 6.3  # 一覧表(幅640)の座標 → 元写真
# 名前: (写真, 一覧の座標 x0,y0,x1,y1(セル内), 形 'e'=楕円 'r'=四角, 余白)
S = {
 'sandsq': ('9301', (195,232,395,375), 'r'),
 'wool':   ('9301', (396,153,437,197), 'e'),
 'stone1': ('9301', (135,272,180,320), 'e'),
 'disc':   ('9301', (38,246,110,287), 'e'),
 'cube':   ('9301', (298,148,327,182), 'r'),
 'chip':   ('9301', (583,293,614,324), 'r'),
 'block':  ('9301', (438,266,490,320), 'e'),
 'mound':  ('9293', (185,66,368,162), 'e'),
 'cubes6': ('9293', (468,30,532,78), 'r'),
 'foil':   ('9293', (8,192,108,292), 'e'),
 'seeds':  ('9293', (430,168,602,242), 'r'),
 'boulder':('9304', (52,196,198,318), 'e'),
 'sponge': ('9304', (356,172,424,222), 'r'),
 'dish':   ('9292', (340,318,472,412), 'e'),
 'patch':  ('9292', (138,188,222,247), 'r'),
}
for k, (n, (a, b, c, d), shape) in S.items():
    im = ImageOps.exif_transpose(Image.open(D / f'IMG_{n}.jpg')).convert('RGB')
    # 一覧のセル(幅640)の座標。9304 と 9293 は、縦位置が一覧の行の下にあるので、そのまま元写真の比率で扱う
    sx = im.width / 640.0
    box = tuple(int(v * sx) for v in (a, b, c, d))
    cr = im.crop(box).convert('RGBA')
    w, h = cr.size
    m = Image.new('L', (w, h), 0)
    dr = ImageDraw.Draw(m)
    f = max(2, int(min(w, h) * .12))
    if shape == 'e': dr.ellipse((f, f, w - f, h - f), fill=255)
    else: dr.rectangle((f, f, w - f, h - f), fill=255)
    m = m.filter(ImageFilter.GaussianBlur(f * .7))
    cr.putalpha(m)
    cr.thumbnail((420, 420))
    cr.save(out / f'{k}.png')
    print(k, cr.size)
