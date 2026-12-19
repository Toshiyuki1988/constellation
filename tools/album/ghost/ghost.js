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
#gsay{position:fixed;z-index:4;display:none;max-width:200px;background:#fff;color:#111;border:1px solid #111;border-radius:12px;padding:8px 12px;font:12px/1.7 'Yu Gothic UI',sans-serif;pointer-events:none}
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
  ghost.title = '幽霊';
  ghost.innerHTML = `<svg width="64" height="84" viewBox="0 0 64 84">
<path d="M32 4C16 4 10 18 10 34C10 50 6 60 4 68C10 66 12 72 17 71C22 70 23 64 29 66C34 68 35 74 41 72C46 70 47 66 54 67C50 58 54 48 54 34C54 18 48 4 32 4Z" fill="#fff" stroke="#111" stroke-width="1.6"/>
<rect x="19" y="26" width="11" height="13" fill="#fff" stroke="#111" stroke-width="2.4"/><rect x="22" y="31" width="5" height="5" fill="#111"/>
<circle cx="42" cy="32" r="3.6" fill="#111"/>
<path d="M54 67C62 68 58 78 48 77C40 76 38 82 46 83" fill="none" stroke="#111" stroke-width="1.4" stroke-linecap="round"/></svg>`;
  const tag = document.createElement('span');
  ghost.append(tag);
  document.body.append(ghost);

  const talk = document.createElement('div');
  talk.id = 'gtalk';
  talk.innerHTML = '<div class="pick"></div><div class="log"></div><div><input placeholder="話しかける" maxlength="300"><button class="say">送る</button><button class="bye">✕</button></div>';
  document.body.append(talk);
  const pick = talk.querySelector('.pick'), log = talk.querySelector('.log'), input = talk.querySelector('input');
  for (const type of ['keydown', 'keyup', 'wheel', 'pointerdown']) talk.addEventListener(type, (e) => e.stopPropagation());

  let now = here ? list.indexOf(here) : 0;
  const history = [];
  const add = (text, me) => { const p = document.createElement('p'); p.textContent = text; if (me) p.className = 'me'; log.append(p); log.scrollTop = log.scrollHeight; return p; };
  const button = (label, run) => { const b = document.createElement('button'); b.textContent = label; b.onclick = run; pick.append(b); };
  const count = {};
  const next = (key) => { const lines = list[now][key]; if (!lines || !lines.length) return add('それはまだ、知らないの。'); count[key + now] = (count[key + now] ?? -1) + 1; add(lines[count[key + now] % lines.length]); };
  button('まとめて', () => next('summary'));
  button('どう思った？', () => next('kid'));

  async function say() {
    const text = input.value.trim();
    if (!text) return;
    input.value = '';
    add(text, true);
    if (location.protocol === 'file:') return add('いまは声が出ないの。「幽霊を起こす.cmd」から開くと、お話しできるよ。');
    history.push({me: true, text});
    const wait = add('……');
    try {
      const res = await fetch('/chat', {method: 'POST', headers: {'content-type': 'application/json'}, body: JSON.stringify({here: here ? here.id : null, history})});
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
  talk.querySelector('.say').onclick = say;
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
  const reader = document.getElementById('read');
  const mode = () => (reader && reader.classList.contains('open') ? 'essay' : onMap ? 'map' : 'page');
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

  const pins = {map: load('map'), page: load('page'), essay: load('essay')};
  let moving = 0, dragging = false;
  function place() {
    const where = mode();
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
    ghost.style.zIndex = where === 'essay' ? 4 : 1;
    tag.textContent = list[now].date;
    // 論考では、読んでいる章に合わせてつぶやく
    let line = '';
    if (where === 'essay' && here && here.essay && !talk.classList.contains('open')) {
      const passed = [...reader.querySelectorAll('h2')].filter((h) => h.getBoundingClientRect().top < innerHeight * 0.55).length;
      line = here.essay[passed] || '';
    }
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
