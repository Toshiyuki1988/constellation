# KG+ SELECT 2026(グループ展)のマップ部屋を作る。写真・文・出来事はアルバム側(git に入れない)。
# 先にアルバム側の 切り抜き.py を実行しておく。出来事のコードはアルバム側の 出来事.js(あれば差し込む)。
import re
import json, pathlib, shutil
from urllib.parse import quote
from PIL import Image

folder = next(pathlib.Path('D:/Constellation_Album/2026').glob('KG*SELECT*'))
spec = json.loads((folder / '部屋.json').read_text(encoding='utf-8'))
w = json.loads((folder / '作品.json').read_text(encoding='utf-8'))
small = folder / '作品' / 's'; small.mkdir(exist_ok=True)
for it in w['items']:
    src, dst = folder / '作品' / it['img'], small / it['img']
    if not dst.exists() or dst.stat().st_mtime < src.stat().st_mtime:
        im = Image.open(src); im.thumbnail((420, 420)); im.save(dst, quality=84)
# 小物(ClaudeBlender で焼いたもの)をアルバム側へ写す
for name in ('kg_booktable', 'kg_sofa', 'kg_ceilrail', 'bench'):
    src = pathlib.Path('C:/ClaudeBlender/out/items') / name
    if (src / f'{name}.json').exists():
        dst = folder / '小物' / name; dst.mkdir(parents=True, exist_ok=True)
        for ext in ('json', 'bin', 'jpg'):
            shutil.copy2(src / f'{name}.{ext}', dst / f'{name}.{ext}')
for it in w['items']:
    n = it['img']; it['img'] = quote('作品/' + n); it['s'] = quote('作品/s/' + n)
for b in w['boards'].values():
    b['img'] = quote('作品/' + b['img'])
for k, v in spec['artists'].items():   # 区画ごとの論考(あれば解説板に続けて出す)
    f = folder / '論考' / (k + '.md')
    if f.exists():
        t = f.read_text(encoding='utf-8')
        t = re.sub(r'\[([^\]]*)\]\([^)]*\)', r'\1', t)
        v['essay'] = re.sub(r'(?m)^#+ ', '■ ', t).strip()
D = {'items': w['items'], 'boards': w['boards'], 'artists': spec['artists'], 'venue': spec['venue']}
extra = folder / '出来事.js'
code = extra.read_text(encoding='utf-8') if extra.exists() else ''
page = (pathlib.Path(__file__).parent / 'kgplus.html').read_text(encoding='utf-8')
page = page.replace('__DATA__', 'const D=' + json.dumps(D, ensure_ascii=False, separators=(',', ':')).replace('<', '\\u003c') + ';')
page = page.replace('__EXTRA__', code.replace('</script', '<\\/script'))
(folder / '迷宮.html').write_text(page, encoding='utf-8')
print('items', len(w['items']), 'extra', len(code))
