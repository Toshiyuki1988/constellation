# 岡崎の図書館(本棚のモック)。各展覧会の 論考.md の「## 参照」を集めて、展覧会ごとの棚に並べる。
# 載せるのは題・リンク・自分の覚え書きだけ(本文・表紙の画像は載せない)。出力はアルバム側。
# 自分の本は <アルバム>/図書館/蔵書.json の [{"title","url","memo"}]
import json, pathlib, re

album = pathlib.Path('D:/Constellation_Album/2026')
out = album / '図書館'; out.mkdir(exist_ok=True)

shelves = []
for d in sorted(album.iterdir()):
    if not (d / '情報.json').exists() or not (d / '論考.md').exists(): continue
    s = (d / '論考.md').read_text(encoding='utf-8')
    if '## 参照' not in s: continue
    books = [{'title': t, 'url': u} for t, u in re.findall(r'\[([^\[\]]+)\]\((https?://(?:[^()\s]|\([^()\s]*\))+)\)', s.split('## 参照')[-1])]
    info = json.loads((d / '情報.json').read_text(encoding='utf-8'))
    if books: shelves.append({'name': info.get('head') or info.get('title') or d.name, 'date': info.get('date', ''), 'books': books})
shelves.sort(key=lambda x: x['date'])
own = out / '蔵書.json'
if own.exists():
    shelves.append({'name': '自分で足した本', 'date': '', 'books': json.loads(own.read_text(encoding='utf-8'))})

page = (pathlib.Path(__file__).parent / 'library.html').read_text(encoding='utf-8')
page = page.replace('__DATA__', 'const S=' + json.dumps(shelves, ensure_ascii=False).replace('<', '\\u003c') + ';')
(out / '本棚モック.html').write_text(page, encoding='utf-8')
print('棚', len(shelves), '冊', sum(len(x['books']) for x in shelves))
