# 使い方: python run.py 写真フォルダ [出力フォルダ]
# 向き(EXIF)を直したコピーを作り、3 組に分けて NDLOCR-Lite で読む。元の写真は読むだけ。
import sys, os, shutil, subprocess, tempfile, time, pathlib
from PIL import Image, ImageOps
base = pathlib.Path(__file__).parent
src = pathlib.Path(sys.argv[1]).resolve()
args = [a for a in sys.argv[1:] if a != '--no-open']
out = pathlib.Path(args[1]).resolve() if len(args) > 1 else src.with_name(src.name + '_ndlocr')
out.mkdir(exist_ok=True)
files = [f for f in sorted(src.iterdir()) if f.suffix.lower() in ('.jpg', '.jpeg', '.png')]
start = time.time()
with tempfile.TemporaryDirectory(dir=base) as tmp:
    parts = [pathlib.Path(tmp, str(n)) for n in range(3)]
    for p in parts: p.mkdir()
    for i, f in enumerate(files):
        ImageOps.exif_transpose(Image.open(f)).convert('RGB').save(parts[i % 3] / (f.stem + '.jpg'), quality=95)
    env = dict(os.environ, PYTHONUTF8='1')
    procs = [subprocess.Popen([str(base / 'bin' / 'ndlocr-lite.exe'), '--sourcedir', str(p), '--output', str(out)],
                              env=env, stdout=subprocess.DEVNULL) for p in parts]
    codes = [p.wait() for p in procs]
subprocess.run([sys.executable, str(base / 'report.py'), str(src), str(out)], check=True)
subprocess.run([sys.executable, str(base / 'organize.py'), str(src), str(out)], check=True)
print(f'{int(time.time() - start)} 秒 / 終了コード {codes}\n出力先: {out}\\キャンバス.html')
if os.name == 'nt' and '--no-open' not in sys.argv: os.startfile(out / 'キャンバス.html')
