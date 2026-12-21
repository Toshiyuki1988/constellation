# マップ部屋の台帳と、新しい設計の重なりを調べる。
# 使い方: python maproom_check.py 新設計.json   (台帳と同じ形の 1 件。無ければ台帳の一覧だけ出す)
import json, sys, pathlib
L = json.loads((pathlib.Path(__file__).parent / 'maproom_ledger.json').read_text(encoding='utf-8'))['rooms']
KEYS = ['type', 'layout', 'floor', 'wall', 'ceiling', 'tech3d', 'anomaly']
def tags(r): return {k + ':' + t for k in KEYS for t in r.get(k, [])}
def jac(a, b): return len(a & b) / len(a | b) if a | b else 0
if len(sys.argv) < 2:
    print('使用済みの語(新しい設計は、ここに無い語を増やす):')
    for k in KEYS: print(' ', k, sorted({t for r in L for t in r.get(k, [])}))
    sys.exit()
new = json.loads(pathlib.Path(sys.argv[1]).read_text(encoding='utf-8'))
nt = tags(new); worst = 0
for r in L:
    s = jac(nt, tags(r)); a = new['grid'][0] * new['grid'][1] / (r['grid'][0] * r['grid'][1])
    flag = '  ← 近すぎ(語が3割以上同じ)' if s >= .3 else ''
    print(f"{r['id']:10s} 語の一致 {s:.2f}  面積比 {a:.2f}  共通: {sorted(nt & tags(r))}{flag}")
    worst = max(worst, s)
print('判定:', '作り直し推奨' if worst >= .3 else 'よし(型が重なっていない)')
