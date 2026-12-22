"""小物(ClaudeBlender の成果物)を、リンダー展の迷宮へ置く。コードだけ(画像・成果物・配置は含まない)。
配置は、アルバム側の `小物/配置.js`(git 外)から読む。無ければ何も置かない。冪等。"""
import re, sys, pathlib
A = pathlib.Path('D:/Constellation_Album/2026') / (sys.argv[1] if len(sys.argv) > 1 else '04-23_Linder Sterling')   # 引数: 展覧会のフォルダ名
page = A / '迷宮.html'
s = page.read_text(encoding='utf-8')
props = (pathlib.Path(__file__).parent / 'props.js').read_text(encoding='utf-8')
layout_p = A / '小物' / '配置.js'
layout = layout_p.read_text(encoding='utf-8') if layout_p.exists() else ''
B, E = '/* PROPS-BEGIN */', '/* PROPS-END */'
s = re.sub(re.escape(B) + r'.*?' + re.escape(E) + r'\n', '', s, flags=re.S)
block = (B + '\n' + props + '\nfunction fogOf(x,z){const r=ZG[Math.floor(z)]&&ZG[Math.floor(z)][Math.floor(x)],zi=ZI[r]||0;return {c:FOGC.slice(zi*3,zi*3+3),d:FOGD[zi]};}\n'
         'PROPS.init(gl);\n' + layout + '\n' + E + '\n')
key = 'function drawWorld('
assert s.count(key) == 1
s = s.replace(key, block + key, 1)
HOOKS = [('drawCrt(now,vp,eye);}', 'drawCrt(now,vp,eye);PROPS.draw(gl,now,vp,eye,fogOf);}'),                       # リンダー
         (' exDraw(now,vp,cam);\n gl.depthMask(true);gl.disable(gl.BLEND);}', ' exDraw(now,vp,cam);\n gl.depthMask(true);gl.disable(gl.BLEND);PROPS.draw(gl,now,vp,eye,fogOf);}')]   # レボハン
if 'PROPS.draw(gl,now,vp,eye,fogOf)' not in s:
    for o, n in HOOKS:
        if s.count(o) == 1:
            s = s.replace(o, n, 1); break
    else:
        raise SystemExit('drawWorld の末尾が見つかりません。HOOKS に足してください')
page.write_text(s, encoding='utf-8')
print('小物の部品を埋め込みました。配置:', '有り' if layout else '無し')
