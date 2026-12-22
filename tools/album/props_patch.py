"""小物(ClaudeBlender の成果物)を、リンダー展の迷宮へ置く。コードだけ(画像・成果物・配置は含まない)。
配置は、アルバム側の `小物/配置.js`(git 外)から読む。無ければ何も置かない。冪等。"""
import re, pathlib
A = pathlib.Path('D:/Constellation_Album/2026/04-23_Linder Sterling')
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
hook_old = 'drawCrt(now,vp,eye);}'
hook_new = 'drawCrt(now,vp,eye);PROPS.draw(gl,now,vp,eye,fogOf);}'
if hook_new not in s:
    assert s.count(hook_old) == 1; s = s.replace(hook_old, hook_new, 1)
page.write_text(s, encoding='utf-8')
print('小物の部品を埋め込みました。配置:', '有り' if layout else '無し')
