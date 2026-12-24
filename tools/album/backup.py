# アルバムの控え(写真を抜く)を pCloud に作る。写真の原本は Google フォト
# 使い方: python backup.py [--if-due]   --if-due は、7日たった時か展覧会が増減した時だけ作る
import csv, datetime, filecmp, hashlib, json, pathlib, shutil, subprocess, sys
from PIL import Image

album = pathlib.Path('D:/Constellation_Album')
proto = pathlib.Path('D:/Constellation_V2/kyoto-map')
repo = pathlib.Path(__file__).resolve().parents[2]
dest = pathlib.Path('P:/Backups/ConstellationMap2026/album')
PHOTOS = {'.jpg', '.jpeg', '.png', '.heic'}
DAYS = 7

RESTORE = '''# 写真を戻す.py: Google フォトから落とした写真を、撮影時刻で見分けて元の場所へコピーする
import csv, hashlib, pathlib, shutil, sys
from PIL import Image

def key(f):
    e = Image.open(f).getexif().get_ifd(0x8769)
    return (str(e.get(36867, '')), str(e.get(37521, '')))

here = pathlib.Path(__file__).parent
root = pathlib.Path(sys.argv[2] if len(sys.argv) > 2 else 'D:/')
want = {(r['撮影日時'], r['秒以下']): r for r in csv.DictReader(open(here / '写真一覧.csv', encoding='utf-8-sig'))}
total = len(want)
for f in pathlib.Path(sys.argv[1]).rglob('*'):
    if f.suffix.lower() not in ('.jpg', '.jpeg', '.png', '.heic'):
        continue
    r = want.pop(key(f), None)
    if r:
        out = root / r['フォルダ'] / r['ファイル名']
        out.parent.mkdir(parents=True, exist_ok=True)
        if not out.exists():
            shutil.copy2(f, out)
print(f'戻せた: {total - len(want)} 枚 / 見つからない: {len(want)} 枚')
for r in want.values():
    print('  ', r['フォルダ'], r['ファイル名'], r['撮影日時'])
'''

HOWTO = '''ConstellationMap のアルバムの復元(写真の原本は Google フォト)

入っていないもの: 写真と縮小版、ブラウザに付けた「見た」の印。

1. このフォルダの Constellation_Album を D:\\ にコピーする。
2. 一つ上の base フォルダの中身を D:\\Constellation_V2\\kyoto-map にコピーする。
3. 写真一覧.csv の撮影日の写真を Google フォトから JPEG でダウンロードして展開し、
   python 写真を戻す.py 展開したフォルダ
4. program.bundle を取り出す:  git clone -b v2 program.bundle 復元先
5. 復元先で  python tools\\album\\make.py  を実行する(縮小版と地図が作り直される)。
'''

def exhibitions():
    return sorted(str(p.parent.relative_to(album)) for p in album.glob('*/*/情報.json'))

def due():
    done = sorted(dest.glob('*/完了.json'))
    if not done:
        return True
    last = json.loads(done[-1].read_text(encoding='utf-8'))
    age = datetime.date.today() - datetime.date.fromisoformat(last['date'])
    return age.days >= DAYS or last['exhibitions'] != exhibitions()

def main():
    if not dest.anchor or not pathlib.Path(dest.anchor).exists():
        print('控え: pCloud(P:)が見つからないので、今回は作りません')
        return
    if '--if-due' in sys.argv and not due():
        return
    today = datetime.date.today().isoformat()
    out = dest / today
    base = dest / 'base'
    base.mkdir(parents=True, exist_ok=True)
    for f in list(proto.glob('*.json')) + [proto / 'maze.html', proto / 'mock' / 'map2026-ab.html']:
        to = base / f.relative_to(proto)
        to.parent.mkdir(parents=True, exist_ok=True)
        if not to.exists() or not filecmp.cmp(f, to):
            shutil.copy2(f, to)
    rows = []
    for f in sorted(album.rglob('*')):
        if not f.is_file():
            continue
        rel = f.relative_to(album)
        if f.suffix.lower() in PHOTOS:
            if '縮小' not in rel.parts:
                e = Image.open(f).getexif().get_ifd(0x8769)
                rows.append([('Constellation_Album' / rel.parent).as_posix(), f.name, str(e.get(36867, '')), str(e.get(37521, '')),
                             hashlib.sha256(f.read_bytes()).hexdigest()])
            continue
        to = out / 'Constellation_Album' / rel
        to.parent.mkdir(parents=True, exist_ok=True)
        if to.exists():  # 隠し属性のファイル(.gitignore)は上書きできないので、控えの側を消してから写す
            to.unlink()
        shutil.copy2(f, to)
    with open(out / '写真一覧.csv', 'w', encoding='utf-8-sig', newline='') as fh:
        w = csv.writer(fh)
        w.writerow(['フォルダ', 'ファイル名', '撮影日時', '秒以下', 'sha256'])
        w.writerows(rows)
    (out / '写真を戻す.py').write_text(RESTORE, encoding='utf-8')
    (out / '復元のしかた.txt').write_text(HOWTO, encoding='utf-8')
    subprocess.run(['git', '-C', str(repo), 'bundle', 'create', str(out / 'program.bundle'), 'main', 'v2'], check=True, capture_output=True)
    (out / '完了.json').write_text(json.dumps({'date': today, 'exhibitions': exhibitions()}, ensure_ascii=False), encoding='utf-8')
    print(f'控えを作りました: {out}(写真 {len(rows)} 枚は一覧だけ)')

main()
