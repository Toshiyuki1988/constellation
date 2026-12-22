// アルバムに住む幽霊。地図では訪れた日の会場を渡り歩き、展覧会のページでは片隅に浮かぶ
(function () {
  const list = window.GHOST_DATA || [];
  if (!list.length) return;
  const onMap = typeof V !== 'undefined' && typeof byName === 'function';
  const folder = decodeURIComponent(location.pathname).split('/').slice(-2)[0];
  const here = onMap ? null : list.find((e) => e.id === folder);

  const style = document.createElement('style');
  style.textContent = `
#ghost{position:fixed;left:0;top:0;width:64px;height:84px;z-index:1;cursor:grab;touch-action:none;background:none;border:0;padding:0;transition:transform 2.4s ease-in-out}
#ghost.quick{transition:none}
#ghost::before{content:'';position:absolute;inset:-14px;border-radius:50%;background:radial-gradient(closest-side,#0004,#0000);animation:gaura 4s ease-in-out infinite}
#ghost svg{position:relative;display:block;animation:gfloat 3.2s ease-in-out infinite}
#ghost span{position:absolute;left:50%;top:100%;transform:translateX(-50%);font:10px 'IBM Plex Mono',monospace;background:#000;color:#fff;padding:1px 5px;white-space:nowrap}
@keyframes gfloat{50%{transform:translateY(-7px)}}
@keyframes gaura{50%{opacity:.45}}
#gtalk{position:fixed;left:0;top:0;width:min(340px,calc(100vw - 32px));max-height:62vh;display:none;flex-direction:column;background:#fff;color:#111;border:1px solid #0003;border-radius:10px;box-shadow:0 10px 30px #0004;z-index:40;font:13px/1.7 'Yu Gothic UI',sans-serif;text-align:left}
#gtalk.open{display:flex}
#gpenbtn{position:fixed;left:12px;top:45%;z-index:10;width:48px;height:48px;border-radius:50%;background:#111c;color:#fff6c2;border:1px solid #ffd84a;box-shadow:0 0 14px #ffc40088;font-size:22px;cursor:pointer}
#gpenbtn:hover{box-shadow:0 0 22px #ffc400}
#ghost{transition:transform 2.4s ease,opacity 3s}
#ghost.quick{transition:opacity 3s}
#ghost.gone{opacity:0;pointer-events:none}
#ghost.away .eye{opacity:0}
#gheld{position:fixed;display:none;padding:6px 6px 16px;background:#fff;border:1px solid #0003;box-shadow:0 6px 18px #0008;transform:rotate(-4deg);cursor:pointer;opacity:0;transition:opacity 2.5s}
#gheld.on{opacity:1}
#gheld img{display:block;max-width:104px;max-height:104px}
#gfound{position:fixed;inset:0;z-index:12;display:none;flex-direction:column;align-items:center;justify-content:center;gap:14px;background:#000d;color:#fff;font:13px 'Zen Kaku Gothic New',sans-serif}
#gfound img{max-width:80vw;max-height:74vh}#gfound a{color:#fff}
#gsay{position:fixed;z-index:7;display:none;max-width:200px;background:#fff;color:#111;border:1px solid #111;border-radius:12px;padding:8px 12px;font:12px/1.7 'Yu Gothic UI',sans-serif;pointer-events:none}
#gtalk>div{padding:8px 10px;display:flex;gap:6px;flex-wrap:wrap}
#gtalk .log{display:block;overflow:auto;flex:1;min-height:90px;white-space:pre-wrap}
#gtalk .log p{margin:0 0 8px;padding:6px 10px;border-radius:8px;background:#f1f0ec}
#gtalk .log p.me{background:#111;color:#fff;margin-left:40px}
#gtalk button{font:inherit;background:#fff;color:#111;border:1px solid #0004;border-radius:4px;padding:2px 9px;cursor:pointer}
#gtalk input{flex:1;min-width:0;font:inherit;padding:4px 8px}`;
  document.head.append(style);

  // 白い布。片目は小さな額縁、裾は一本の線にほどけていく
  const ghost = document.createElement('button');
  ghost.id = 'ghost';
  ghost.title = 'ダミー';
  ghost.innerHTML = `<svg width="64" height="84" viewBox="0 0 64 84">
<path d="M32 4C16 4 10 18 10 34C10 50 6 60 4 68C10 66 12 72 17 71C22 70 23 64 29 66C34 68 35 74 41 72C46 70 47 66 54 67C50 58 54 48 54 34C54 18 48 4 32 4Z" fill="#fff" stroke="#111" stroke-width="1.6"/>
<g class="eye"><rect x="19" y="26" width="11" height="13" fill="#fff" stroke="#111" stroke-width="2.4"/><rect x="22" y="31" width="5" height="5" fill="#111"/>
<circle cx="42" cy="32" r="3.6" fill="#111"/></g>
<path d="M54 67C62 68 58 78 48 77C40 76 38 82 46 83" fill="none" stroke="#111" stroke-width="1.4" stroke-linecap="round"/></svg>`;
  const tag = document.createElement('span');
  ghost.append(tag);
  document.body.append(ghost);

  const talk = document.createElement('div');
  talk.id = 'gtalk';
  talk.innerHTML = '<div class="pick"></div><div class="log"></div><div><input placeholder="話しかける" maxlength="300"><button class="say">送る</button><button class="bye">✕</button></div>';
  document.body.append(talk);
  window.GHOST_BUSY = () => talk.classList.contains('open') || !!document.getElementById('gpen');  // 異変の調整層が参照する
  const pick = talk.querySelector('.pick'), log = talk.querySelector('.log'), input = talk.querySelector('input');
  for (const type of ['keydown', 'keyup', 'wheel', 'pointerdown']) talk.addEventListener(type, (e) => e.stopPropagation());

  let now = here ? list.indexOf(here) : 0;
  const history = [];
  // 画面に出た幽霊の声かけ(ヒント・異変への反応)を覚えて、会話の時に一緒に渡す。ページを開いている間だけ
  const heard = [];
  window.GHOST_HEARD = (t) => { t = String(t || '').trim(); if (!t || heard[heard.length - 1] === t) return; heard.push(t); if (heard.length > 12) heard.shift(); };
  new MutationObserver((ms) => {
    for (const m of ms) { const el = m.target.nodeType === 1 ? m.target : m.target.parentElement; const b = el && el.closest('#qwhisper,#gsay'); if (b) window.GHOST_HEARD(b.textContent); }
  }).observe(document.body, {subtree: true, childList: true, characterData: true});
  const add = (text, me) => { const p = document.createElement('p'); p.textContent = text; if (me) p.className = 'me'; log.append(p); log.scrollTop = log.scrollHeight; return p; };
  const button = (label, run) => { const b = document.createElement('button'); b.textContent = label; b.onclick = run; pick.append(b); };
  const count = {};
  const next = (key) => { const lines = list[now][key]; if (!lines || !lines.length) return add('それはまだ、知らないの。'); count[key + now] = (count[key + now] ?? -1) + 1; add(lines[count[key + now] % lines.length]); };
  button('まとめて', () => next('summary'));
  button('どう思った？', () => next('kid'));

  // 論考を読む・依頼する
  const offline = () => location.protocol === 'file:' && (add('論考は「マップと幽霊.cmd」から開くと、読んだり頼んだりできるよ。'), true);
  function showEssay(md) {
    let reader = document.getElementById('read');
    if (!reader) {
      reader = document.createElement('div');
      reader.id = 'read';
      reader.innerHTML = '<button>✕</button><article></article>';
      reader.querySelector('button').onclick = () => reader.classList.remove('open');
      for (const type of ['keydown', 'wheel', 'pointerdown']) reader.addEventListener(type, (e) => e.stopPropagation());
      document.body.append(reader);
      const css = document.createElement('style');
      css.textContent = `#read{position:fixed;z-index:6;inset:0;background:#f4f3f0;color:#111;overflow:auto;display:none;padding:56px 20px 80px;text-align:left}
#read.open{display:block}#read article{max-width:42em;margin:0 auto;font:16px/2 'Yu Mincho',serif}#read h1{font-size:22px;line-height:1.6}#read h2{font-size:17px;margin-top:2.2em}#read a{color:#111}
#read>button{position:fixed;left:14px;top:10px;font-size:22px;background:#fff;color:#111;border:0;border-radius:50%;width:38px;height:38px;cursor:pointer}`;
      document.head.append(css);
    }
    const art = reader.querySelector('article');
    art.textContent = '';
    for (const line of md.split('\n')) {
      if (!line.trim()) continue;
      const m = line.match(/^(##?|-) (.*)$/);
      const e = document.createElement(!m ? 'p' : m[1] === '#' ? 'h1' : m[1] === '##' ? 'h2' : 'div');
      (m ? m[2] : line).split(/(\[[^\]]+\]\(https?:[^)]+\))/).forEach((s) => {
        const l = s.match(/^\[([^\]]+)\]\((https?:.+)\)$/);
        if (!l) return e.append(s);
        const a = document.createElement('a');
        a.textContent = l[1]; a.href = l[2]; a.target = '_blank'; a.rel = 'noreferrer';
        e.append(a);
      });
      art.append(e);
    }
    reader.classList.add('open');
    reader.scrollTop = 0;
    talk.classList.remove('open');
  }
  async function readEssay(id) {
    const {text} = await (await fetch('/essay?id=' + encodeURIComponent(id))).json();
    if (text) showEssay(text);
    else add('この展覧会の論考は、まだないよ。「論考を頼む」で書けるよ。');
  }
  button('論考を読む', () => { if (!offline()) readEssay(list[now].id); });

  let watching = null;
  function watch() {
    clearInterval(watching);
    watching = setInterval(async () => {
      const job = await (await fetch('/essay-status')).json();
      if (job.state === 'writing') return;
      clearInterval(watching);
      if (job.state === 'done') { talk.classList.add('open'); add('論考が書けたよ！「論考を読む」で読めるよ。'); place(); }
      if (job.state === 'error') add('論考は書けなかったの(' + job.error + ')');
    }, 4000);
  }
  let asked = null;
  button('論考を頼む', async () => {
    if (offline()) return;
    const id = list[now].id;
    if (asked !== id) {  // 1回目は確かめるだけ
      asked = id;
      return add(`「${list[now].title}」の論考を頼む？ 数分かかって、Claude のプランの枠を使うよ。見てほしい視点があれば下の欄に書いて、もう一度「論考を頼む」を押してね。`);
    }
    asked = null;
    const wish = input.value.trim();
    input.value = '';
    const res = await fetch('/chat', {method: 'POST', headers: {'content-type': 'application/json'}, body: JSON.stringify({essay: id, wish})});
    if (!res.ok) return add((await res.json()).error);
    add('書きはじめたよ。できたら知らせるね。このまま歩き回っていて大丈夫。');
    watch();
  });

  // 光るペン: 開いている写真の一部を囲んで、そこについて尋ねる。送るのは「送る」を押した時だけ
  function photo() {
    const open = document.querySelector('#pop.open #view img');
    if (open) return open;
    const view = document.getElementById('view');
    if (!view || document.getElementById('pop') || getComputedStyle(view).display === 'none') return null;
    return view.querySelector('.zoom>*') || view.querySelector('img,canvas');
  }
  let picture = null;
  const chip = document.createElement('div');
  chip.style.display = 'none';
  chip.innerHTML = '<img alt="囲んだ部分" style="max-width:90px;max-height:70px;border:2px solid #ffd84a"><button title="外す">✕</button>';
  log.after(chip);
  const hold = (url) => { picture = url; chip.style.display = url ? 'flex' : 'none'; if (url) chip.querySelector('img').src = url; };
  chip.querySelector('button').onclick = () => hold(null);

  function crop(el, path) {
    const r = el.getBoundingClientRect(), W = el.naturalWidth || el.width, H = el.naturalHeight || el.height;
    const pts = path.map(([x, y]) => [(x - r.left) * W / r.width, (y - r.top) * H / r.height]);
    const xs = pts.map((p) => p[0]), ys = pts.map((p) => p[1]);
    const x0 = Math.max(0, Math.min(...xs)), y0 = Math.max(0, Math.min(...ys));
    const w = Math.min(W, Math.max(...xs)) - x0, h = Math.min(H, Math.max(...ys)) - y0;
    if (w < 8 || h < 8) return null;
    const k = Math.min(1, 1000 / Math.max(w, h)), c = document.createElement('canvas');
    c.width = Math.round(w * k);
    c.height = Math.round(h * k);
    const g = c.getContext('2d');
    g.fillStyle = '#fff';  // 地図のキャンバスは透けているので、白を敷く
    g.fillRect(0, 0, c.width, c.height);
    g.drawImage(el, x0, y0, w, h, 0, 0, c.width, c.height);
    g.beginPath();  // 囲んだ線の外は暗くする
    g.rect(0, 0, c.width, c.height);
    pts.forEach(([x, y], i) => g[i ? 'lineTo' : 'moveTo']((x - x0) * k, (y - y0) * k));
    g.closePath();
    g.fillStyle = '#0009';
    g.fill('evenodd');
    return c.toDataURL('image/jpeg', 0.85);
  }

  // 何を囲んだか: 開いている写真 → 画面の中でいちばん重なる写真 → 迷宮や地図の画面そのもの
  function targetFor(path) {
    const open = photo();
    if (open) return open;
    const xs = path.map((p) => p[0]), ys = path.map((p) => p[1]);
    const box = [Math.min(...xs), Math.min(...ys), Math.max(...xs), Math.max(...ys)];
    let best = null, most = 0;
    for (const img of document.querySelectorAll('figure img')) {
      const r = img.getBoundingClientRect();
      const area = Math.max(0, Math.min(box[2], r.right) - Math.max(box[0], r.left)) * Math.max(0, Math.min(box[3], r.bottom) - Math.max(box[1], r.top));
      if (area > most && img.naturalWidth) { most = area; best = img; }
    }
    // 迷宮や地図の画面そのもの(旧: #c / 新: #view など。ペンと小さな地図の canvas は除く)
    return best || document.getElementById('c') || [...document.querySelectorAll('canvas')]
      .filter((c) => c.id !== 'gpen' && c.id !== 'mini').sort((p, q) => q.width * q.height - p.width * p.height)[0] || null;
  }

  function pen() {
    if (document.getElementById('gpen')) return;
    if (location.protocol === 'file:') { talk.classList.add('open'); place(); return add('光るペンは「マップと幽霊.cmd」から開くと使えるよ。'); }
    talk.classList.remove('open');
    const board = document.createElement('canvas');
    board.id = 'gpen';
    board.width = innerWidth;
    board.height = innerHeight;
    board.style.cssText = 'position:fixed;inset:0;z-index:50;cursor:crosshair;touch-action:none';
    document.body.append(board);
    const g = board.getContext('2d');
    g.lineCap = g.lineJoin = 'round';
    g.lineWidth = 4;
    g.strokeStyle = '#fff6c2';
    g.shadowColor = '#ffc400';
    g.shadowBlur = 18;
    let path = null;
    const done = () => { board.remove(); removeEventListener('keydown', esc, true); talk.classList.add('open'); place(); };
    const esc = (e) => { if (e.key === 'Escape') { e.stopPropagation(); done(); } };
    addEventListener('keydown', esc, true);
    for (const type of ['click', 'wheel']) board.addEventListener(type, (e) => e.stopPropagation());
    board.onpointerdown = (e) => { e.stopPropagation(); board.setPointerCapture(e.pointerId); path = [[e.clientX, e.clientY]]; };
    board.onpointermove = (e) => {
      if (!path) return;
      const [x, y] = path[path.length - 1];
      g.beginPath(); g.moveTo(x, y); g.lineTo(e.clientX, e.clientY); g.stroke();
      path.push([e.clientX, e.clientY]);
    };
    board.onpointerup = () => {
      const el = path && path.length > 2 ? targetFor(path) : null;
      const url = el ? crop(el, path) : null;
      setTimeout(() => {  // クリックが下の画面へ抜けないように、少し待って外す
        done();
        if (url) { hold(url); say('これ、どう思う？'); }
        else add('うまく囲めなかったみたい。もう一度お願い。');
      }, 60);
    };
  }
  const penButton = document.createElement('button');
  penButton.id = 'gpenbtn';
  penButton.title = '光るペン(囲むと幽霊が感想を言う)';
  penButton.textContent = '✎';
  penButton.onclick = (e) => { e.stopPropagation(); pen(); };
  document.body.append(penButton);

  // 訪問者の痕跡。作品の小窓(#lb)を開いた時に、その写真に残された感想を添える(1 日 1 回、サーバーが増やす)
  if (location.protocol.startsWith('http')) {
    let traces = [];
    const stemOf = (u) => { try { return decodeURIComponent(u).split(/[?#]/)[0].split('/').pop().replace(/\.[^.]+$/, ''); } catch (e) { return ''; } };
    const fetchTraces = async () => {
      if (!here) return;
      try { traces = (await (await fetch('/traces?id=' + encodeURIComponent(here.id))).json()).traces || []; } catch (e) { /* 無ければ出さない */ }
    };
    const lb = document.getElementById('lb');
    if (lb) {
      const box = document.createElement('div');
      box.id = 'gtrace';
      const style = document.createElement('style');
      style.textContent = '#gtrace{display:none;box-sizing:border-box;width:min(640px,92vw);max-height:22vh;overflow:auto;flex:none;background:#f3ecdc;color:#2b2620;border-radius:6px;padding:7px 14px;font:13px/1.65 "Yu Mincho",serif;text-align:left}'
        + '#gtrace small{display:block;color:#7a6c50;font-size:11px}#gtrace p{margin:4px 0 0!important;color:#2b2620!important;font-size:13px!important;white-space:pre-wrap}'
        + '#lb.gtr img{max-height:60vh!important}#lb.gtr .tx{max-height:60vh!important}';
      document.head.append(style);
      lb.append(box);
      let shown = null;
      const show = () => {
        const img = lb.querySelector('img'), stem = lb.classList.contains('on') && img ? stemOf(img.getAttribute('src') || '') : '';
        const list = stem && !img.getAttribute('src').startsWith('data:') ? traces.filter((t) => t.stem === stem).slice(-2) : [];
        const key = list.map((t) => t.date + t.name).join();
        if (key === shown) return;
        shown = key;
        box.textContent = '';
        box.style.display = list.length ? 'block' : 'none';
        lb.classList.toggle('gtr', !!list.length);
        if (!list.length) return;
        const head = box.appendChild(document.createElement('small'));
        head.textContent = '訪問者の痕跡(創作。作家の言葉でも、会場にあった文でもない)';
        for (const t of list) box.appendChild(document.createElement('p')).textContent = `${t.text}\n— ${t.name} ${t.date}`;
      };
      new MutationObserver(show).observe(lb, {attributes: true, attributeFilter: ['class', 'src'], subtree: true});
    }
    fetchTraces().then(async () => {
      try {
        const room = decodeURIComponent(location.pathname).endsWith('/迷宮.html');
        const res = await fetch('/visit', {method: 'POST', body: JSON.stringify({announce: room})});
        if (!(await res.json()).fresh) return;
        await fetchTraces();
        const text = 'ねえ、誰か来たみたい。どこかの作品の前に、何か残ってるよ。';
        notice = text;
        noticeUntil = Date.now() + 10000;
        place();
        if (window.GHOST_HEARD) window.GHOST_HEARD(text);
      } catch (e) { /* 来られない日もある */ }
    });
  }

  async function say(given) {
    const text = given || input.value.trim() || (picture ? 'これ、どう思う？' : '');
    if (!text) return;
    if (!given) input.value = '';
    add(text, true);
    if (location.protocol === 'file:') return add('いまは声が出ないの。「マップと幽霊.cmd」から開くと、お話しできるよ。');
    history.push({me: true, text});
    const wait = add('……');
    try {
      const res = await fetch('/chat', {method: 'POST', headers: {'content-type': 'application/json'}, body: JSON.stringify({here: here ? here.id : null, history, image: picture, hints: heard, quest: (document.getElementById('qt') || {}).textContent || ''})});
      const data = await res.json();
      if (!res.ok) throw new Error(data.error);
      wait.textContent = data.text;
      history.push({me: false, text: data.text});
    } catch (e) {
      history.pop();
      wait.textContent = 'うまく話せなかった(' + e.message + ')';
    }
    log.scrollTop = log.scrollHeight;
  }
  talk.querySelector('.say').onclick = () => say();
  input.addEventListener('keydown', (e) => { if (e.key === 'Enter' && !e.isComposing) say(); });
  talk.querySelector('.bye').onclick = () => talk.classList.remove('open');
  ghost.onclick = () => {
    talk.classList.toggle('open');
    if (talk.classList.contains('open') && !log.childElementCount) add(`ここは ${list[now].date}。「${list[now].title}」の日だよ。`);
  };

  // 居場所。地図では会場の下、論考では右の余白。ドラッグしたら、そこに居る(幽霊をダブルクリックすると元に戻る)
  const bubble = document.createElement('div');
  bubble.id = 'gsay';
  document.body.append(bubble);
  const readerNow = () => document.getElementById('read');
  const mode = () => (photo() ? 'photo' : readerNow() && readerNow().classList.contains('open') ? 'essay' : onMap ? 'map' : 'page');
  const load = (key) => { try { return JSON.parse(localStorage.getItem('ghost:' + key)); } catch (e) { return null; } };
  const keep = (key, value) => { try { if (value) localStorage.setItem('ghost:' + key, JSON.stringify(value)); else localStorage.removeItem('ghost:' + key); } catch (e) {} };
  const inside = (x, y, w, h) => [Math.min(innerWidth - w, Math.max(0, x)), Math.min(innerHeight - h, Math.max(0, y))];

  // つかんで動かす。少しでも動けば移動、動かなければ押したことにする
  function draggable(handle, target, done) {
    let from = null, moved = false;
    handle.addEventListener('pointerdown', (e) => {
      if (e.target.closest('button') && e.target.closest('button') !== handle) return;
      const r = target.getBoundingClientRect();
      from = [e.clientX, e.clientY, r.x, r.y];
      moved = false;
      handle.setPointerCapture(e.pointerId);
    });
    handle.addEventListener('pointermove', (e) => {
      if (!from || (!moved && Math.hypot(e.clientX - from[0], e.clientY - from[1]) < 5)) return;
      moved = true;
      done(inside(from[2] + e.clientX - from[0], from[3] + e.clientY - from[1], target.offsetWidth, target.offsetHeight), false);
    });
    handle.addEventListener('pointerup', (e) => { if (from && moved) done(inside(from[2] + e.clientX - from[0], from[3] + e.clientY - from[1], target.offsetWidth, target.offsetHeight), true); from = null; });
    handle.addEventListener('pointercancel', () => (from = null));
    return () => moved;
  }

  const pins = {map: load('map'), page: load('page'), essay: load('essay'), photo: load('photo')};
  let moving = 0, dragging = false;
  let notice = '', noticeUntil = 0;  // 訪問者の知らせ
  function place() {
    const where = mode();
    const reader = readerNow();
    penButton.style.display = where === 'essay' ? 'none' : 'block';
    let x, y;
    if (pins[where]) [x, y] = inside(pins[where][0], pins[where][1], 64, 84);
    else if (where === 'map') {
      const p = byName(list[now].venue);
      if (!p) return;
      x = p[0] * V.k + V.x - 32;
      y = p[1] * V.k + V.y + 14;
      x = Math.min(innerWidth - 76, Math.max(12, x));
      y = Math.min(innerHeight - 110, Math.max(90, y));
    } else if (where === 'essay') {
      const r = reader.querySelector('article').getBoundingClientRect();
      [x, y] = inside(r.right + 40, innerHeight * 0.4, 84, 110);
    } else {
      x = 24;
      y = innerHeight - 130;
    }
    ghost.style.transform = `translate(${x}px,${y}px)`;
    // 会話の窓は幽霊の右に出す。右が狭ければ左
    if (talk.classList.contains('open')) {
      const w = talk.offsetWidth, h = talk.offsetHeight;
      const [left, top] = inside(x + 76 + w <= innerWidth ? x + 76 : x - w - 12, y + 84 - h, w, h);
      talk.style.left = left + 'px';
      talk.style.top = top + 'px';
    }
    ghost.style.zIndex = where === 'essay' || where === 'photo' ? 9 : 1;
    tag.textContent = list[now].date;
    // 論考では、読んでいる章に合わせてつぶやく
    let line = '';
    if (where === 'essay' && here && here.essay && !talk.classList.contains('open') && reader.querySelector('h1')?.textContent === here.essayFor) {
      const passed = [...reader.querySelectorAll('h2')].filter((h) => h.getBoundingClientRect().top < innerHeight * 0.55).length;
      line = here.essay[passed] || '';
    }
    if (Date.now() < noticeUntil) line = notice;
    bubble.textContent = line;
    bubble.style.display = line ? 'block' : 'none';
    if (line) {
      const [bx, by] = inside(x - 60, y - bubble.offsetHeight - 14, bubble.offsetWidth, bubble.offsetHeight);
      bubble.style.left = bx + 'px';
      bubble.style.top = by + 'px';
    }
  }

  const wasDragged = draggable(ghost, ghost, (at, end) => {
    dragging = !end;
    pins[mode()] = at;
    if (end) keep(mode(), at);
    ghost.classList.add('quick');
    place();
  });
  const open = ghost.onclick;
  ghost.onclick = () => { if (!wasDragged()) { open(); place(); } };
  ghost.ondblclick = () => { pins[mode()] = null; keep(mode(), null); place(); };

  // まねして見る: あなたがしばらく手を止めると、幽霊はいったん消え、別の展覧会の写真を持ってきて背を向けて眺める
  const WAIT = load('wait') || 20000;  // ミリ秒
  const others = list.filter((e) => e !== here && e.photos && e.photos.length);
  if (here) {
    const held = document.createElement('div');
    held.id = 'gheld';
    held.innerHTML = '<img alt="">';
    const found = document.createElement('div');
    found.id = 'gfound';
    found.innerHTML = '<img alt=""><div></div><a></a><small>どこかを押すと閉じる</small>';
    document.body.append(held, found);
    for (const type of ['pointerdown', 'wheel', 'keydown']) found.addEventListener(type, (e) => e.stopPropagation());
    let still = performance.now(), state = 'here', timer = null, seen = null, at = [0, 0];
    const src = () => '../' + encodeURIComponent(seen.show.id) + '/' + seen.file.split('/').map(encodeURIComponent).join('/');
    const after = (ms, run) => { clearTimeout(timer); timer = setTimeout(run, ms); };
    const settle = () => { state = 'here'; held.classList.remove('on'); held.style.display = 'none'; ghost.classList.remove('gone', 'away'); };
    function leave() {
      state = 'leaving';
      ghost.classList.add('gone');
      after(5000, () => {
        const show = others[Math.floor(Math.random() * others.length)];
        seen = {show, file: show.photos[Math.floor(Math.random() * show.photos.length)]};
        held.firstChild.src = src();
        state = 'watching';
        ghost.classList.add('away');
        ghost.classList.remove('gone');
        const r = ghost.getBoundingClientRect();
        held.style.display = 'block';
        held.style.left = Math.min(innerWidth - 130, r.right + 6) + 'px';
        held.style.top = Math.max(8, r.top - 50) + 'px';
        held.style.zIndex = ghost.style.zIndex;
        held.offsetWidth;
        held.classList.add('on');
      });
    }
    function show() {
      found.querySelector('img').src = src();
      found.querySelector('div').textContent = `さっきは「${seen.show.title}」(${seen.show.date})の写真を見てたの。`;
      const a = found.querySelector('a');
      a.textContent = 'この展覧会へ行く →';
      a.href = '../' + encodeURIComponent(seen.show.id) + '/' + encodeURIComponent(seen.show.page);
      found.style.display = 'flex';
    }
    found.onclick = () => { found.style.display = 'none'; still = performance.now(); settle(); };
    held.onclick = (e) => { e.stopPropagation(); show(); };
    const talkOrShow = ghost.onclick;
    ghost.onclick = () => (state === 'here' ? talkOrShow() : (state === 'watching' || state === 'closing') && !wasDragged() && show());
    function act(e) {
      if (e.type === 'pointermove') {  // わずかな揺れは数えない
        if (Math.hypot(e.clientX - at[0], e.clientY - at[1]) < 6) return;
        at = [e.clientX, e.clientY];
      }
      still = performance.now();
      if (state === 'here' || state === 'strolling' || found.style.display === 'flex' || e.target === held.firstChild || ghost.contains(e.target)) return;
      if (state === 'leaving') { clearTimeout(timer); return settle(); }
      if (state === 'watching') {  // すぐには片づけない。のぞきに来る時間を残す
        state = 'closing';
        after(4000, () => { held.classList.remove('on'); after(2500, settle); });
      }
    }
    for (const type of ['pointermove', 'pointerdown', 'keydown', 'wheel']) addEventListener(type, act, true);
    held.addEventListener('pointerenter', () => { if (state === 'closing') { clearTimeout(timer); state = 'watching'; held.classList.add('on'); } });
    setInterval(() => {
      if (document.hidden || talk.classList.contains('open') || document.getElementById('gpen')) still = performance.now();
      else if (state === 'here' && others.length && performance.now() - still > WAIT) leave();
    }, 500);

    // 気まぐれ: 数分に一度、ふらっと姿を消して戻ってくる
    const stroll = () => setTimeout(() => {
      if (state === 'here' && !document.hidden && !talk.classList.contains('open') && !document.getElementById('gpen')) {
        state = 'strolling';
        ghost.classList.add('gone');
        after(8000, settle);
      }
      stroll();
    }, load('stroll') || 120000 + Math.random() * 180000);
    stroll();
  }

  // 時計: その日いちばん早く撮った写真の時刻から、ページを開いている間、時が進む
  if (here && here.first) {
    const [y, mo, d, h, mi, s] = here.first.split(/[: ]/).map(Number);
    const from = new Date(y, mo - 1, d, h, mi, s).getTime(), opened = Date.now();
    const clock = document.createElement('div');
    clock.id = 'gclock';
    clock.style.cssText = "position:fixed;right:14px;top:12px;z-index:1;pointer-events:none;background:#000b;color:#fff;padding:5px 12px;border-radius:4px;font:15px/1.4 'IBM Plex Mono',Consolas,monospace";
    const two = (n) => String(n).padStart(2, '0');
    const tick = () => {
      const t = new Date(from + Date.now() - opened);
      clock.textContent = `${t.getFullYear()}年${t.getMonth() + 1}月${t.getDate()}日${two(t.getHours())}:${two(t.getMinutes())}:${two(t.getSeconds())}`;
    };
    // 時計のそばにポインタがあると、秒を刻む音が聞こえる(近いほど大きい)。音は合成
    let sound = null, near = 0, tock = false;
    const unlock = () => { sound = sound || new (window.AudioContext || window.webkitAudioContext)(); sound.resume(); };
    for (const type of ['pointerdown', 'keydown']) addEventListener(type, unlock, true);
    addEventListener('pointermove', (e) => {
      const r = clock.getBoundingClientRect();
      const far = Math.hypot(Math.max(r.left - e.clientX, 0, e.clientX - r.right), Math.max(r.top - e.clientY, 0, e.clientY - r.bottom));
      near = Math.max(0, 1 - far / 260);
    }, true);
    document.documentElement.addEventListener('pointerleave', () => (near = 0));
    function click() {
      if (!sound || sound.state !== 'running' || !near || document.hidden) return;
      tock = !tock;
      const n = Math.floor(sound.sampleRate * 0.03), buffer = sound.createBuffer(1, n, sound.sampleRate), data = buffer.getChannelData(0);
      for (let i = 0; i < n; i++) data[i] = (Math.random() * 2 - 1) * Math.exp(-i / (n / 9));
      const src = sound.createBufferSource(), band = sound.createBiquadFilter(), gain = sound.createGain();
      src.buffer = buffer;
      band.type = 'bandpass';
      band.frequency.value = tock ? 1700 : 2500;
      band.Q.value = 6;
      gain.gain.value = 0.9 * near * near;
      src.connect(band).connect(gain).connect(sound.destination);
      src.start();
      clock.dataset.ticks = (Number(clock.dataset.ticks) || 0) + 1;
    }
    tick();
    setInterval(() => { tick(); click(); }, 1000);
    document.body.append(clock);
  }

  // 地図や論考を動かしている間は、遅れずについていく
  setInterval(() => { if (dragging) return; ghost.classList.toggle('quick', performance.now() > moving); place(); }, 120);
  if (onMap) {
    setInterval(() => {
      if (talk.classList.contains('open') || pins.map || list.length < 2) return;
      now = (now + 1) % list.length;
      moving = performance.now() + 2600;
    }, 12000);
  }
  addEventListener('resize', place);
  ghost.classList.add('quick');
  place();
})();
