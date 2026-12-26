# 「コンダバ川の地形図」のマップ部屋を作る。写真と文字起こしはアルバム側(git に入れない)。
# 描画の土台は kgplus.html と共有し、会場の部分は kondaba.js、動かす部分は kondaba_main.js。
import json, pathlib, re
from PIL import Image, ImageOps

here = pathlib.Path(__file__).parent
folder = next(pathlib.Path('D:/Constellation_Album/2026').glob('Kansai Studies*'))
small = folder / '作品' / 's'; small.mkdir(parents=True, exist_ok=True)
(folder / '縮小').mkdir(exist_ok=True)

notes = {}   # 番号・題・文字起こし
for m in re.finditer(r'## @(IMG_\d+b?) (.*?)\n(.*?)(?=\n## @|\Z)', (folder / '文字起こし.md').read_text(encoding='utf-8'), re.S):
    head = m[2].strip()
    no = next((str(i + 1) for i, c in enumerate('①②③④⑤⑥⑦⑧⑨⑩⑪⑫⑬⑭⑮⑯⑰⑱⑲⑳') if head.startswith(c)), '')
    notes[m[1]] = {'title': head, 'no': no, 'text': m[3].strip()}

PLAIN = {'IMG_8730': '石原さんの川渡り(映像)', 'IMG_8762': '金子さんの川渡り(映像)', 'IMG_8738': '床の資料', 'IMG_8747': '台の上の本と資料',
         'IMG_8749': '床の資料', 'IMG_8753': '床の資料', 'IMG_8755': '淀川クッキングの台', 'IMG_8764': '会場の様子', 'IMG_8766': 'クルミの実と抽出液'}
items = []
for f in sorted((folder / '写真').glob('*.jpg')):
    big = folder / '縮小' / f.name
    if not big.exists():
        with Image.open(f) as im:
            im = ImageOps.exif_transpose(im).convert('RGB'); im.thumbnail((1200, 1200)); im.save(big, quality=82)
    s = small / f.name
    with Image.open(big) as im:
        w, h = im.size
        if not s.exists():
            c = im.copy(); c.thumbnail((512, 512)); c.save(s, quality=84)
    n = notes.get(f.stem, {})
    items.append({'id': f.stem, 'img': '縮小/' + f.name, 's': '作品/s/' + f.name, 'w': w, 'h': h,
                  'title': n.get('title') or PLAIN.get(f.stem, '会場の写真'), 'no': n.get('no', ''), 'text': n.get('text', '')})
# 同じ写真に二つ目の文があるもの(⑭)
b = notes['IMG_8752b']; a = next(i for i in items if i['id'] == 'IMG_8752')
items.append(dict(a, id='IMG_8752b', title=b['title'], no='14', text=b['text']))
next(i for i in items if i['id'] == 'IMG_8737')['no'] = ''

essay = folder / '論考.md'
E = essay.read_text(encoding='utf-8') if essay.exists() else ''
E = re.sub(r'\[([^\]]*)\]\([^)]*\)', r'\1', E)
D = {'items': items, 'essay': re.sub(r'(?m)^#+ ', '■ ', E).strip()}

base = (here / 'kgplus.html').read_text(encoding='utf-8')
head = base[:base.index('<script>\n__DATA__')]
head = head.replace('<title>KG+ SELECT 2026</title>', '<title>コンダバ川の地形図</title>')
head = head.replace('<b>KG+ SELECT 2026</b>', '<b>コンダバ川の地形図</b>')
head = re.sub(r'<div class="hud on" id="card">.*?</div>', '<div class="hud on" id="card"><h1>石原菜々子、金子仁司 / kondaba「コンダバ川の地形図」</h1><p>会場の写真をもとにした創作です。東の扉から先の道は、実際の会場にはありません</p></div>', head)
engine = base[base.index('(function(){\n// ===== 描画の土台'):base.index('// ===== 会場 =====')]
data = 'const D=' + json.dumps(D, ensure_ascii=False, separators=(',', ':')).replace('<', '\\u003c') + ';'
# 出来事(異変と引用)はアルバム側。公開リポジトリに入れない
code = '\n'.join(p.read_text(encoding='utf-8') for p in (folder / '引用.js', here / 'kondaba.js', folder / '出来事.js', here / 'kondaba_main.js'))
page = head + '<script>\n' + data + '\n' + engine + code + '\n})();\n</script>\n</body></html>\n'
(folder / '迷宮.html').write_text(page, encoding='utf-8')
print('items', len(items), 'texts', sum(1 for i in items if i['text']), 'essay', len(E))
