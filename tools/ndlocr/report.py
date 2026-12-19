import sys, html, pathlib
src, out = map(pathlib.Path, sys.argv[1:3])
rows, total, with_text = [], 0, 0
for f in sorted(src.glob('*.[jJ]*')):
    t = out / (f.stem + '.txt')
    body = t.read_text(encoding='utf-8', errors='replace').strip() if t.exists() else '(結果なし)'
    n = len(''.join(body.split())); total += n; with_text += bool(n) and t.exists()
    u = f.resolve().as_uri()
    rows.append(f'<section><a href="{u}"><img loading="lazy" src="{u}"></a><pre><b>{html.escape(f.name)}</b>\n{html.escape(body)}</pre></section>')
(out / 'report.html').write_text('<!DOCTYPE html><html lang="ja"><meta charset="utf-8"><title>NDLOCR の見比べ</title><style>body{font-family:system-ui;margin:20px}section{display:grid;grid-template-columns:420px 1fr;gap:20px;border-bottom:1px solid #ddd;padding:16px 0}img{width:100%}pre{white-space:pre-wrap;font:14px/1.7 system-ui;margin:0}</style>' + ''.join(rows), encoding='utf-8')
print(f'写真 {len(rows)} 枚 / 文字あり {with_text} 枚 / 合計 {total} 文字')
