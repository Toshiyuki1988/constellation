# 展示の幽霊(総合的な異変)の生成層。人が書くのは「部品・束ね規則・写像表」だけで、
# どんな異変がこの展覧会に生まれるかは、入力(写真・読み取り・論考・情報.json)の偶然の一致で決まる。
# 台詞も書かない: 文は OCR と論考から切った断片をそのまま使う。
# 作者(Claude)は結果を事前に列挙できない。出力は 異変の素.js に書くだけで、make.py は件数しか表示しない。
import hashlib, json, math, pathlib, random, re
from PIL import Image, ImageOps, ImageStat

JA = re.compile(r'[\u3040-\u30ff\u4e00-\u9fff]')
BAD = re.compile(r'本稿|解釈|確かめ|Claude|AI|http|読み取り|執筆|参照|\[|\]|\(|\)')
YEAR = re.compile(r'(1[5-9]\d\d|20[0-2]\d)')

# ---- 写像表: 束ねた素片の種類 → 選んでよい (担い手, 操作) ----
#   担い手: drifter(漂う物) / exhibit(展示物) / venue(会場そのもの) / time(時間) / speak(幽霊くんの口)
MAP = {
    'pp': [('drifter', 'echo'), ('exhibit', 'double'), ('exhibit', 'swap'), ('venue', 'tint'), ('drifter', 'orbit'), ('exhibit', 'drift')],
    'pf': [('drifter', 'hold'), ('exhibit', 'double'), ('speak', 'say'), ('drifter', 'wander'), ('time', 'chime'), ('exhibit', 'blink')],
    'ff': [('speak', 'say'), ('venue', 'breathe'), ('drifter', 'wander'), ('exhibit', 'blink'), ('venue', 'hush')],
    'fn': [('time', 'chime'), ('speak', 'say'), ('venue', 'hush'), ('drifter', 'hold')],
    'pn': [('time', 'atclock'), ('exhibit', 'swap'), ('venue', 'tilt'), ('drifter', 'orbit')],
}
FORMS = {  # 担い手ごとの、時間のかたち
    'drifter': ['drift', 'drift', 'periodic'], 'exhibit': ['instant', 'drift', 'periodic'],
    'venue': ['drift', 'periodic', 'progressive'], 'time': ['instant', 'clock'], 'speak': ['instant'],
}
PER_KIND_MAX = 5
TOTAL_MAX = 16


def hh(*xs):
    return int(hashlib.sha256('|'.join(map(str, xs)).encode('utf-8')).hexdigest()[:12], 16)


def to_min(t):
    m = re.match(r'(\d+):(\d+)', t or '')
    return int(m[1]) * 60 + int(m[2]) if m else None


def features(thumb):
    with Image.open(thumb) as im:
        im = ImageOps.exif_transpose(im).convert('RGB')
        w, h = im.size
        small = im.resize((48, 48))
        med = ImageStat.Stat(small).median
        g = small.convert('L')
        st = ImageStat.Stat(g)
        con = st.stddev[0] / 128
        r, gg, b = [c / 255 for c in med]
        mx, mn = max(r, gg, b), min(r, gg, b)
        d = mx - mn
        if d == 0: hue = 0
        elif mx == r: hue = 60 * (((gg - b) / d) % 6)
        elif mx == gg: hue = 60 * ((b - r) / d + 2)
        else: hue = 60 * ((r - gg) / d + 4)
        return {'med': '#%02x%02x%02x' % tuple(med), 'hue': round(hue), 'lum': round(st.mean[0] / 255, 2), 'con': round(con, 2), 'asp': round(w / h, 2)}


def frags_of(text, src, at=None):
    out = []
    for sent in re.split(r'[。\n!?!?]', text):
        sent = sent.strip(' 　"「」')
        parts = [sent] if len(sent) <= 28 else [p.strip() for p in sent.split('、')]
        for p in parts:
            if 4 <= len(p) <= 28 and len(JA.findall(p)) / len(p) > .6 and not BAD.search(p):
                yr = YEAR.search(sent)
                out.append({'t': p, 'src': src, 'at': at, 'yr': int(yr[1]) if yr else None})
    return out


def bigrams(s):
    s = re.sub(r'[\s、。,.　]', '', s)
    return {s[i:i + 2] for i in range(len(s) - 1)}


def build(folder, info, photo_files, board_files, seed_files):
    """photo_files: [(img の相対パス, 元ファイル名)] 作品の写真。board_files: 解説板の写真名。
    返り値: ANOM_SEED(dict)。失敗しても例外にしない(異変が無いだけ)"""
    folder = pathlib.Path(folder)
    h = hashlib.sha256()
    for f in sorted(seed_files):
        h.update(pathlib.Path(f).read_bytes())
    h.update(json.dumps(info, ensure_ascii=False, sort_keys=True).encode('utf-8'))
    for name in ('論考.md',):
        if (folder / name).exists():
            h.update((folder / name).read_bytes())
    seed = int(h.hexdigest()[:16], 16)
    rnd = random.Random(seed)

    def exif_time(name):
        for sub in ('', '写真/'):
            p = folder / (sub + name)
            if p.exists():
                with Image.open(p) as im:
                    return str(im.getexif().get_ifd(0x8769).get(36867, ''))[11:16]
        return ''

    photos = []
    for img, orig in photo_files:
        thumb = folder / img
        if not thumb.exists():
            continue
        f = features(thumb)
        photos.append({'img': img, 'time': exif_time(orig), 'id': 'p' + hashlib.md5(img.encode()).hexdigest()[:5], **f})
    frs = []
    for b in board_files:
        t = folder / '読み取り' / (pathlib.Path(b).stem + '.txt')
        if t.exists():
            frs += frags_of(t.read_text(encoding='utf-8'), 'ocr', exif_time(b))
    es = folder / '論考.md'
    if es.exists():
        body = re.split(r'^## 参照', es.read_text(encoding='utf-8'), flags=re.M)[0]
        frs += frags_of(body, 'essay')
    seen, uniq = set(), []
    for f in frs:
        if f['t'] not in seen:
            seen.add(f['t']); uniq.append(f)
    frs = uniq
    for i, f in enumerate(frs):
        f['id'] = 'f%d' % (hh(f['t']) % 100000)

    # ---- 束ね規則: 素片の全ペアの「一致の強さ」 ----
    bonds = []
    for i, a in enumerate(photos):
        for b in photos[i + 1:]:
            ta, tb = to_min(a['time']), to_min(b['time'])
            if ta is None or tb is None: continue
            dt = abs(ta - tb)
            dc = math.dist([int(a['med'][k:k + 2], 16) for k in (1, 3, 5)], [int(b['med'][k:k + 2], 16) for k in (1, 3, 5)]) / 441
            bonds.append(('pp', .55 * math.exp(-dt / 12) + .45 * (1 - dc) ** 3, a, b))
    ocr = [f for f in frs if f['src'] == 'ocr']
    ess = [f for f in frs if f['src'] == 'essay']
    for p in photos:
        tp = to_min(p['time'])
        if tp is None: continue
        for f in ocr:
            tf = to_min(f['at'])
            if tf is not None:
                bonds.append(('pf', math.exp(-abs(tp - tf) / 8), p, f))
    ng = {f['id']: bigrams(f['t']) for f in frs}
    for a in ocr:
        for b in ess:
            u = len(ng[a['id']] & ng[b['id']])
            if u >= 2:
                bonds.append(('ff', min(1, u / max(3, len(ng[a['id']] | ng[b['id']])) * 3), a, b))
    for f in frs:
        if f['yr']:
            bonds.append(('fn', .5 + .1 * ((hh(f['id']) % 5) / 5), f, {'yr': f['yr'], 'id': 'y%d' % f['yr']}))
            for p in photos:
                tp = to_min(p['time'])
                if tp is None: continue
                # 偶然の一致: 年の下 2 桁が、写真の「分」か「時」とぴったり同じ
                if f['yr'] % 100 == tp % 60 or f['yr'] % 100 == tp // 60:
                    bonds.append(('pn', 1.0, p, {'yr': f['yr'], 'id': 'y%d' % f['yr'], 't': f['t']}))
    bonds.sort(key=lambda b: (-b[1], hh(b[2]['id'], b[3]['id'])))

    # ---- 異変にする ----
    events, count = [], {}
    used = set()
    for kind, s, a, b in bonds:
        if len(events) >= TOTAL_MAX: break
        if count.get(kind, 0) >= PER_KIND_MAX: continue
        key = (a['id'], b['id'])
        if key in used or a['id'] in used: continue
        used.add(key); used.add(a['id'])
        pr = hh(seed, a['id'], b['id'])
        carrier, op = MAP[kind][pr % len(MAP[kind])]
        form = FORMS[carrier][(pr >> 8) % len(FORMS[carrier])]
        ph = [x for x in (a, b) if 'img' in x]
        fr = [x for x in (a, b) if 't' in x and 'src' in x]
        if kind == 'pn': fr = [{'t': b['t'], 'src': 'essay', 'id': b['id']}]
        if not ph and carrier in ('drifter', 'exhibit'):  # 素材が無ければ捨てる(直さない)
            continue
        if not fr and carrier == 'speak':
            near = [f for f in ocr if ph and to_min(f['at']) is not None and to_min(ph[0]['time']) is not None]
            if not near: continue
            fr = [min(near, key=lambda f: abs(to_min(f['at']) - to_min(ph[0]['time'])))]
        p0 = ph[0] if ph else None
        hue = p0['hue'] if p0 else (hh(a['id']) % 360)
        ev = {'id': 'e%05d' % (hh(seed, kind, a['id'], b['id']) % 100000), 'kind': kind, 'strength': round(s, 2), 'carrier': carrier, 'op': op, 'form': form,
              'photos': [x['img'] for x in ph], 'frag': [x['t'] for x in fr][:2], 'hue': hue, 'tint': (p0['med'] if p0 else '#c8b890'),
              'dur': 18 + min(24, len(' '.join(x['t'] for x in fr)) * 1.2) if fr else 22 + (pr % 12),
              'amp': round(.35 + (p0['con'] if p0 else .3) * .9, 2), 'mode': ['collage', 'double', 'flow', 'plain'][(pr >> 4) % 4]}
        if form == 'periodic': ev['period'] = 70 + (pr >> 12) % 140
        if form == 'clock' or op == 'atclock':
            yr = b.get('yr') or a.get('yr')
            ev['form'] = 'clock'; ev['minute'] = (yr % 60) if yr else (pr % 60)
        if op == 'swap' and len(ph) > 1: ev['photos'] = [ph[1]['img'], ph[0]['img']]
        if op == 'swap' and len(ph) < 2:  # 入れ替える相手が無い → ほかの写真の中から、色が近いものを偶然ひとつ
            pool = [x for x in photos if x['id'] != p0['id']]
            if not pool: continue
            ev['photos'] = [p0['img'], pool[hh(seed, p0['id']) % len(pool)]['img']]
        events.append(ev); count[kind] = count.get(kind, 0) + 1
    # 同じ id が出ないよう保証
    seen_id = set(); out = []
    for e in events:
        if e['id'] not in seen_id:
            seen_id.add(e['id']); out.append(e)
    return {'id': folder.name, 'date': info['date'], 'seed': seed, 'photos': photos, 'events': out,
            'stat': {'photos': len(photos), 'frags': len(frs), 'bonds': len(bonds)}}
