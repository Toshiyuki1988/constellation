// 展示の幽霊(総合的な異変)の実行と調整。
//  生成層: make.py が 異変の素.js(ANOM_SEED)に書く。ここは「どれを・いつ・どこで」出すかだけを偶然で決める。
//  解釈層: 解釈.json(ANOM_INTERP)。生成後に Claude が読んで書く台詞・反応(shy/follow/freeze/flicker)・予兆の一言。
//  調整層(DIRECTOR): 出す/遅らせる/弱める/見送る、の 4 つだけ。出来事の中身(凍結済み)は書き換えない。
// 迷宮ページは window.MAZE を用意して 'maze-ready' を送る(窓口の約束は下の MAZE 参照)。
//  MAZE = { MW, MH, wallAt(x,y), pos()->{x,y,a}, vp()->行列(列優先), R()->[rx,rz], img(name)->Image|null,
//           items:[{img,x,y,nx,ny}] (壁の作品の中心と外向きの法線), canvas, snd:{on(),tone,burst}, busy()->bool, tick: ←こちらが設定 }
(() => {
  const SEED = window.ANOM_SEED, INTERP = window.ANOM_INTERP || {};
  if (!SEED || !SEED.events || !SEED.events.length) return;
  const TAU = Math.PI * 2;
  const rnd = () => crypto.getRandomValues(new Uint32Array(1))[0] / 4294967296;
  const pick = (a) => a[Math.floor(rnd() * a.length)];
  const clamp = (v, a, b) => Math.min(b, Math.max(a, v));
  const freeze = (o) => { Object.values(o).forEach((v) => v && typeof v === 'object' && freeze(v)); return Object.freeze(o); };
  const EVENTS = freeze(JSON.parse(JSON.stringify(SEED.events)));
  const interp = (id) => INTERP[id] || {};

  // ---- 調整層の定数(1 か所) ----
  const DIR = { first: [25000, 20000], gap: [45000, 60000], quiet: 1500, omen: [12000, 7000, 2000], maxWait: 60000, alphaCap: .85, firstGain: .65, minDist: 5, maxDist: 12 };

  let M = null;
  const started = () => { if (M) return; M = window.MAZE; setup(); };
  addEventListener('maze-ready', started);
  if (window.MAZE) started();

  function setup() {
    // 体験は、開くたびにリセット(記録しない)。同じ訪問の中での重み付けだけ、メモリに持つ
    const _shown = {}, _clock = {};
    const shown = (id) => _shown[id] || 0;
    const addShown = (id) => { _shown[id] = shown(id) + 1; };
    const lastClock = (id) => _clock[id] || 0;

    // ---- 画面 ----
    const ov = document.createElement('canvas');
    ov.style.cssText = 'position:fixed;inset:0;width:100%;height:100%;pointer-events:none;z-index:3';
    document.body.append(ov);
    const og = ov.getContext('2d');
    const veil = document.createElement('div');
    veil.style.cssText = 'position:fixed;inset:0;pointer-events:none;z-index:2;opacity:0;mix-blend-mode:multiply';
    document.body.append(veil);
    const cap = document.createElement('div');
    cap.style.cssText = 'position:fixed;left:50%;bottom:64px;transform:translateX(-50%);pointer-events:none;z-index:6;color:#efe6cf;background:rgba(24,20,16,.62);font:13px/1.6 "Yu Mincho",serif;padding:8px 18px;border-radius:6px;opacity:0;transition:opacity 1.2s;max-width:80vw;text-align:center;letter-spacing:.06em';
    document.body.append(cap);
    const bub = document.createElement('div');
    bub.style.cssText = 'position:fixed;left:30px;bottom:150px;max-width:240px;pointer-events:none;z-index:7;background:rgba(255,255,255,.92);color:#222;font:13px/1.5 system-ui,sans-serif;padding:7px 12px;border-radius:14px;opacity:0;transition:opacity .4s';
    document.body.append(bub);
    let bubT = 0;
    const say = (s, ms) => { if (window.GHOST_HEARD) window.GHOST_HEARD(s); bub.textContent = s; bub.style.opacity = 1; clearTimeout(bubT); bubT = setTimeout(() => { bub.style.opacity = 0; }, ms); };
    window.GHOST_SAY = say;   // 他の部品(小物の配置など)から、幽霊の一言を出す窓口
    let capT = 0;
    const caption = (s, ms) => { cap.textContent = s; cap.style.opacity = 1; clearTimeout(capT); capT = setTimeout(() => { cap.style.opacity = 0; }, ms); };
    const hov = document.createElement('div');
    hov.style.cssText = 'position:fixed;pointer-events:none;z-index:7;background:rgba(24,20,16,.74);color:#efe6cf;font:13px/1.5 system-ui,sans-serif;padding:6px 12px;border-radius:14px;opacity:0;transition:opacity .35s;transform:translate(-50%,-100%);white-space:nowrap';
    document.body.append(hov);
    let mx = -1, my = -1, Q = 1;
    addEventListener('pointermove', (e) => { mx = e.clientX; my = e.clientY; });

    // ---- 投影 ----
    function project(x, y, z) {
      const vp = M.vp(); if (!vp) return null;
      const v = [x, y, z, 1], o = [0, 0, 0, 0];
      for (let r = 0; r < 4; r++) for (let c = 0; c < 4; c++) o[r] += vp[c * 4 + r] * v[c];
      if (o[3] < .12) return null;
      return { x: (o[0] / o[3] * .5 + .5) * innerWidth, y: (1 - (o[1] / o[3] * .5 + .5)) * innerHeight, w: o[3] };
    }
    const onScreen = (s, m) => !!s && s.x > -(m || 0) && s.x < innerWidth + (m || 0) && s.y > -(m || 0) && s.y < innerHeight + (m || 0);
    // 遭遇として数えられる「いま見えている」状態か(クエスト用)。視界の外・壁の向こう・作品小窓や別タブの間は、数えない
    function visibleNow(a) {
      if (busy() || a.t < 0) return false;
      const p = M.pos(), c = a.ev.carrier;
      if (c === 'exhibit') {
        const it = a.it; if (!a.am || a.k < .3) return false;
        if (Math.hypot(it.x - p.x, it.y - p.y) > 9 || !los(p.x, p.y, it.x + it.nx * .4, it.y + it.ny * .4)) return false;
        if (!onScreen(project(it.x, .5, it.y), 0)) return false;
        if (a.ev.op === 'blink') return a.blinks.some((b) => a.t > b && a.t < b + .25);  // まばたきは、消えている瞬間に見ていること
        return true;
      }
      if (c === 'drifter') {
        if (a.alpha < .25 || !los(p.x, p.y, a.x, a.y)) return false;
        return onScreen(project(a.x, .42, a.y), 0);
      }
      if (c === 'venue') return a.t >= 3;   // 画面全体に出る変化(段々に濃くなるので、濃くなってから)
      return a.t >= 1;
    }
    const seenNeed = (a) => a.ev.carrier === 'exhibit' ? (a.ev.op === 'blink' ? .2 : 1.5) : a.ev.carrier === 'venue' ? 2.5 : 1.5;
    // 遭遇 → 幽霊のコメント → 達成(ANOM_ON_FOUND)
    function onSeen(a) {
      a.seen = true; const I = interp(a.ev.id), lines = I.say && I.say.length ? I.say : [];
      const q = !!window.ANOM_QUEST;  // 収集型でない展(旧方式)は、開始時に一言済み。遭遇の知らせだけ出す
      if (q && lines.length) { say(lines[0], 5500); if (lines[1]) setTimeout(() => say(lines[1], 5500), 5800); }
      setTimeout(() => { if (window.ANOM_ON_FOUND) { try { window.ANOM_ON_FOUND(a); } catch (e) {} } }, q && lines.length ? 4000 : 1500);
      if (window.GHOST_HEARD) window.GHOST_HEARD('(記録)「わたし」の視界に、部屋の変化が入った');
      log({ id: a.ev.id, decision: 'seen', visSec: +(a.vis || 0).toFixed(1) });
    }
    const los = (ax, ay, bx, by) => { for (let i = 1; i < 14; i++) { const f = i / 14; if (M.wallAt(Math.floor(ax + (bx - ax) * f), Math.floor(ay + (by - ay) * f))) return false; } return true; };
    const clear = (x, y) => !(M.wallAt(Math.floor(x), Math.floor(y)) || M.wallAt(Math.floor(x - .3), Math.floor(y)) || M.wallAt(Math.floor(x + .3), Math.floor(y)) || M.wallAt(Math.floor(x), Math.floor(y - .3)) || M.wallAt(Math.floor(x), Math.floor(y + .3)));
    const daysSince = Math.max(0, (Date.now() - new Date(SEED.date + 'T12:00:00').getTime()) / 864e5);

    // ---- 動きの検出(調整層の「いま操作中か」) ----
    let lastMove = performance.now(), pp = M.pos();
    function sense(now) { const p = M.pos(); if (Math.hypot(p.x - pp.x, p.y - pp.y) > .004 || Math.abs(p.a - pp.a) > .006) lastMove = now; pp = p; }
    const busy = () => document.hidden || (M.busy && M.busy()) || (window.GHOST_BUSY && window.GHOST_BUSY());

    // ---- 記録(あとで観察するため) ----
    function log(rec) {
      rec = { t: new Date().toISOString(), exh: SEED.id, ...rec };
      (window.ANOM_LOG = window.ANOM_LOG || []).push(rec);
      try {
        if (location.protocol.startsWith('http')) fetch('/anomaly-log', { method: 'POST', body: JSON.stringify(rec) }).catch(() => {});
        else { const k = 'anom-log'; const a = JSON.parse(localStorage.getItem(k) || '[]'); a.push(rec); localStorage.setItem(k, JSON.stringify(a.slice(-200))); }
      } catch (e) { /* 記録できなくても、出来事は続ける */ }
    }

    // ---- 絵を作る(漂う物の姿) ----
    const mask = (() => { const c = document.createElement('canvas'); c.width = 128; c.height = 200; const g = c.getContext('2d'); g.fillStyle = '#fff'; g.beginPath(); g.arc(64, 46, 24, 0, TAU); g.fill(); g.beginPath(); g.moveTo(35, 75); g.quadraticCurveTo(64, 64, 93, 75); g.lineTo(103, 185); g.lineTo(25, 185); g.closePath(); g.fill(); return c; })();
    const mk = () => { const c = document.createElement('canvas'); c.width = 128; c.height = 200; return c; };
    function makeLook(ev) {
      const ims = ev.photos.map((n) => M.img(n)).filter(Boolean);
      const fr = [...Array(8)].map((_, n) => ({ u: rnd() * .55, v: rnd() * .55, w: .25 + rnd() * .2, h: .25 + rnd() * .2, x: rnd() * 100 - 10, y: 10 + rnd() * 160, s: 45 + rnd() * 40, r: rnd() * 1.2 - .6, sp: .4 + rnd() * .8, ph: rnd() * 6.28, k: n % 2 }));
      const w = mk(), out = mk();
      const layer = (g, now, seed) => {
        g.globalCompositeOperation = 'source-over'; g.globalAlpha = 1; g.clearRect(0, 0, 128, 200);
        const mode = ims.length ? ev.mode : 'plain', im = ims[seed % ims.length || 0];
        if (mode === 'plain') { g.fillStyle = seed ? '#ffe9a8' : ev.tint; g.fillRect(0, 0, 128, 200); }
        else if (mode === 'double') { g.fillStyle = '#e9e0cc'; g.fillRect(0, 0, 128, 200); const k = Math.max(128 / im.width, 200 / im.height) * 1.25; g.drawImage(im, (128 - im.width * k) / 2 + Math.sin(now * .0007 + seed) * 11, (200 - im.height * k) / 2 + Math.cos(now * .0005 + seed) * 9, im.width * k, im.height * k); }
        else if (mode === 'flow') { g.fillStyle = '#e9e0cc'; g.fillRect(0, 0, 128, 200); const k = 128 / im.width * 1.1, hh = im.height * k, o = (now * (seed ? -.015 : .022)) % hh; for (let y = -hh + o; y < 200; y += hh) g.drawImage(im, (128 - im.width * k) / 2, y, im.width * k, hh); }
        else { g.fillStyle = '#ece3cf'; g.fillRect(0, 0, 128, 200); fr.forEach((f, n) => { const m = ims[(f.k + seed) % ims.length]; const dx = Math.sin(now * .0004 * f.sp + f.ph) * 13, dy = Math.cos(now * .0003 * f.sp + f.ph) * 10; g.save(); g.translate(f.x + dx + f.s / 2, f.y + dy + f.s / 2); g.rotate(f.r + Math.sin(now * .0005 * f.sp + n) * .18); g.globalAlpha = .85; g.drawImage(m, f.u * m.width, f.v * m.height, f.w * m.width, f.h * m.height, -f.s / 2, -f.s / 2, f.s, f.s * f.h / f.w); g.restore(); }); }
        g.globalCompositeOperation = 'source-atop'; g.fillStyle = 'rgba(255,240,200,.16)'; g.fillRect(0, 0, 128, 200);
        g.globalCompositeOperation = 'destination-in'; g.drawImage(mask, 0, 0); g.globalCompositeOperation = 'source-over';
      };
      return { out, paint(now) {
        const g = out.getContext('2d'), wg = w.getContext('2d'), br = Math.sin(now * .0015);
        g.globalCompositeOperation = 'source-over'; g.globalAlpha = 1; g.clearRect(0, 0, 128, 200);
        for (const [seed, ox, al] of [[0, -(4 + 2 * br), .62], [1, 4 + 2 * br, .55]]) {
          layer(wg, now, seed); g.save(); g.globalAlpha = al; g.shadowColor = 'rgba(110,96,70,.55)'; g.shadowBlur = 3; g.drawImage(w, ox, 0);
          g.shadowColor = 'rgba(255,236,170,.9)'; g.shadowBlur = 9; g.globalAlpha = al * .7; g.drawImage(w, ox, 0); g.restore();
        }
        g.globalAlpha = .5; g.fillStyle = '#3a3226'; g.beginPath(); g.ellipse(56, 47, 2.5, 4, 0, 0, TAU); g.ellipse(72, 47, 2.5, 4, 0, 0, TAU); g.fill(); g.globalAlpha = 1;
        g.globalCompositeOperation = 'destination-out'; const gr = g.createLinearGradient(0, 145, 0, 200); gr.addColorStop(0, 'rgba(0,0,0,0)'); gr.addColorStop(1, 'rgba(0,0,0,1)'); g.fillStyle = gr; g.fillRect(0, 145, 128, 55); g.globalCompositeOperation = 'source-over';
      } };
    }

    // ---- 担い手 ----
    const A = [];          // いま起きている出来事
    const carriers = {
      drifter: {
        ready(ev) { const p = M.pos(); for (let i = 0; i < 300; i++) { const x = rnd() * M.MW, y = rnd() * M.MH, d = Math.hypot(x - p.x, y - p.y); if (d < DIR.minDist || d > DIR.maxDist || !clear(x, y)) continue;
            const dir = Math.atan2(y - p.y, x - p.x), ad = Math.abs(Math.atan2(Math.sin(dir - p.a), Math.cos(dir - p.a))); if (ad < .7 && los(p.x, p.y, x, y)) continue; // 視界の正面にいきなり出さない
            return { x, y }; } return null; },
        init(a, spot) { Object.assign(a, { x: spot.x, y: spot.y, dir: rnd() * TAU, look: makeLook(a.ev), tex: 0, trail: [], hit: false, shy: false }); if (a.ev.op === 'hold') a.life = Math.min(a.life, 30); },
        update(a, dt, now) {
          const p = M.pos(), r = a.re, d = Math.hypot(a.x - p.x, a.y - p.y);
          if (d < 1.3 && !a.shy && r !== 'follow') { a.shy = true; a.life = Math.min(a.life, a.t + 2.5); }
          if (a.ev.op === 'hold') { if (d < 3 && !a.shy) { a.shy = true; a.life = Math.min(a.life, a.t + 2.5); } }
          else if (a.ev.op === 'orbit' && M.items.length) {
            if (!a.center) { const it = M.items.slice().sort((u, v) => Math.hypot(u.x - a.x, u.y - a.y) - Math.hypot(v.x - a.x, v.y - a.y)).find((it) => clear(it.x + it.nx * 1.5, it.y + it.ny * 1.5)); a.center = it ? [it.x + it.nx * 1.5, it.y + it.ny * 1.5] : null; a.ang = 0; }
            if (a.center) { a.ang += dt * .35; const nx = a.center[0] + Math.cos(a.ang) * .6, ny = a.center[1] + Math.sin(a.ang) * .6; if (clear(nx, ny)) { a.x = nx; a.y = ny; } }
          } else if (r === 'follow') { const ang = Math.atan2(p.y - a.y, p.x - a.x); if (d > 2.2) { const nx = a.x + Math.cos(ang) * .55 * dt, ny = a.y + Math.sin(ang) * .55 * dt; if (clear(nx, ny)) { a.x = nx; a.y = ny; } } a.life = Math.min(a.life, 16); }
          else if (r === 'freeze') { const dir = Math.atan2(a.y - p.y, a.x - p.x), ad = Math.abs(Math.atan2(Math.sin(dir - p.a), Math.cos(dir - p.a))); a.frozen = ad < .5; if (!a.frozen) a.dir += (rnd() - .5) * dt * 2.2, walk(a, dt); }
          else { a.dir += (rnd() - .5) * dt * 2.2; walk(a, dt); }
          a.trail.push([now, a.x, a.y]); while (a.trail.length > 400) a.trail.shift();
          a.alpha = Math.min(1, a.t / 3, Math.max(0, (a.life - a.t) / 4)) * DIR.alphaCap * a.gain * (r === 'flicker' ? (.55 + .45 * Math.sin(now * .02) * Math.sin(now * .013)) : 1);
        },
        draw(a, now) {
          if (a.alpha < .01) return; if (now - a.tex > 110) { a.look.paint(now); a.tex = now; }
          const echo = a.ev.op === 'echo', spots = [[a.x, a.y, 1]];
          if (echo) { const tr = a.trail.find((q) => q[0] >= now - 2200); if (tr) spots.push([tr[1], tr[2], .6]); }
          const p = M.pos(); a.hit = false;
          for (const [x, y, k] of spots) {
            if (!los(p.x, p.y, x, y)) continue;
            const f = project(x, 0, y), h = project(x, .84, y); if (!f || !h) continue;
            const ht = f.y - h.y, w = ht * .5; if (ht < 4 || ht > innerHeight * 1.5) continue;
            og.globalAlpha = a.alpha * k; og.drawImage(a.look.out, f.x - w / 2, h.y, w, ht);
            if (k === 1 && a.alpha > .25 && Math.abs(mx - f.x) < w * .6 && Math.abs(my - (h.y + ht / 2)) < ht * .55) { a.hit = true; a.sx = f.x; a.sy = h.y - 8; }
          }
          og.globalAlpha = 1;
          const lines = a.say;
          if (a.hit && now > (a.sayUntil || 0) + 900) { hov.textContent = pick(lines); a.sayUntil = now + 3200; }
          if (a.hit || now < (a.sayUntil || 0)) { if (a.sx != null) { hov.style.left = a.sx + 'px'; hov.style.top = a.sy + 'px'; } hov.style.opacity = 1; } else hov.style.opacity = 0;
        },
        end() { hov.style.opacity = 0; },
      },
      exhibit: {
        ready(ev) { const it = M.items.find((i) => i.img === ev.photos[0]); if (!it) return null; const p = M.pos(); const d = Math.hypot(it.x - p.x, it.y - p.y); if (window.ANOM_QUEST && !onScreen(project(it.x, .5, it.y), 0)) return null; return d < 11 && los(p.x, p.y, it.x + it.nx * .5, it.y + it.ny * .5) ? { it } : null; },
        init(a, s) { a.it = s.it; a.am = M.img(a.ev.photos[0]); a.bm = M.img(a.ev.photos[1] || a.ev.photos[0]); a.blinks = [rnd() * 6, 7 + rnd() * 6, 14 + rnd() * 8]; },
        update(a) { const k = Math.min(1, a.t / 3, Math.max(0, (a.life - a.t) / 4)); a.k = k * a.gain; },
        draw(a, now) {
          const it = a.it, p = M.pos(); if (!a.am || !los(p.x, p.y, it.x + it.nx * .4, it.y + it.ny * .4)) return;
          const tx = -it.ny, ty = it.nx, op = a.ev.op, k = a.k, amp = a.ev.amp;
          const quad = (img, off, out, al) => {
            const ar = img.width / img.height, hw = ar >= 1 ? .38 : .38 * ar, hh = ar >= 1 ? .38 / ar : .38;
            const cx = it.x + tx * off + it.nx * out, cz = it.y + ty * off + it.ny * out, c = .5;
            const tl = project(cx - tx * hw, c + hh, cz - ty * hw), tr = project(cx + tx * hw, c + hh, cz + ty * hw), bl = project(cx - tx * hw, c - hh, cz - ty * hw);
            if (!tl || !tr || !bl) return;
            const sx = (tr.x - tl.x) / img.width, sy = (tr.y - tl.y) / img.width, ux = (bl.x - tl.x) / img.height, uy = (bl.y - tl.y) / img.height;
            if (Math.abs(sx * img.width) < 3 && Math.abs(sy * img.width) < 3) return;
            og.save(); og.globalAlpha = clamp(al, 0, DIR.alphaCap); og.setTransform(Q * sx, Q * sy, Q * ux, Q * uy, Q * tl.x, Q * tl.y);
            og.drawImage(img, 0, 0); og.restore();
          };
          if (op === 'double') quad(a.am, Math.sin(a.t * .6) * .22 * amp * 2, .05, .45 * k);
          else if (op === 'drift') quad(a.am, ((a.t / a.life) * 2 - 1) * 1.3, .05, .4 * k);
          else if (op === 'swap') quad(a.bm, 0, .03, .9 * k * (.6 + .4 * Math.sin(a.t * .5)));
          else if (op === 'blink') { const on = a.blinks.some((b) => a.t > b && a.t < b + .25); if (on) { quad(a.am, 0, .03, 0); og.save(); og.globalAlpha = .75 * k; og.fillStyle = a.ev.tint; const q = [project(it.x - tx * .4 + it.nx * .03, .88, it.y - ty * .4 + it.ny * .03), project(it.x + tx * .4 + it.nx * .03, .88, it.y + ty * .4 + it.ny * .03), project(it.x + tx * .4 + it.nx * .03, .12, it.y + ty * .4 + it.ny * .03), project(it.x - tx * .4 + it.nx * .03, .12, it.y - ty * .4 + it.ny * .03)]; if (q.every(Boolean)) { og.beginPath(); q.forEach((v, i) => (i ? og.lineTo(v.x, v.y) : og.moveTo(v.x, v.y))); og.fill(); } og.restore(); } }
        },
      },
      venue: {
        ready() { return {}; },
        init(a) { a.amp = clamp(a.ev.amp, .3, 1) * a.gain; },
        update(a) {
          const k = Math.min(1, a.t / 4, Math.max(0, (a.life - a.t) / 5)), v = a.amp, op = a.ev.op;
          if (op === 'tint') { veil.style.background = a.ev.tint; veil.style.opacity = (.22 * v * k).toFixed(3); }
          else if (op === 'breathe') { veil.style.background = 'radial-gradient(ellipse at center,transparent 35%,#000 130%)'; veil.style.opacity = (k * v * .5 * (.5 + .5 * Math.sin(a.t * 1.1))).toFixed(3); }
          else if (op === 'tilt') M.canvas.style.transform = `rotate(${(Math.sin(a.t * .25) * .9 * v * k).toFixed(3)}deg) scale(${1 + .04 * k})`;
          else if (op === 'hush') M.canvas.style.filter = `saturate(${(1 - .6 * v * k).toFixed(3)}) brightness(${(1 - .14 * v * k).toFixed(3)})`;
        },
        draw() {},
        end(a) { veil.style.opacity = 0; M.canvas.style.transform = ''; M.canvas.style.filter = ''; },
      },
      time: {
        ready() { return {}; },
        init(a) {
          const f = a.ev.frag[0] || '', hz = 220 + a.ev.hue / 360 * 440, t = new Date(), mm = String(a.ev.op === 'atclock' ? a.ev.minute : t.getMinutes()).padStart(2, '0');
          caption((a.ev.op === 'atclock' ? `${String(t.getHours()).padStart(2, '0')}:${mm}` : (SEED.photos.find((p) => p.img === a.ev.photos[0]) || {}).time || '') + (f ? '　' + f : ''), 8000);
          M.snd.tone(hz, hz * .8, .5, .06); setTimeout(() => M.snd.tone(hz * 1.5, hz * 1.2, .5, .04), 380);
          a.life = Math.min(a.life, 9);
        },
        update() {}, draw() {},
      },
      speak: {
        ready() { return {}; },
        init(a) { const f = a.ev.frag[0] || ''; say('「' + f + '」', 7000); a.life = Math.min(a.life, 8); },
        update() {}, draw() {},
      },
    };
    function walk(a, dt) { const nx = a.x + Math.cos(a.dir) * .4 * dt, ny = a.y + Math.sin(a.dir) * .4 * dt; if (!clear(nx, ny)) a.dir += Math.PI * (.6 + rnd() * .8); else { a.x = nx; a.y = ny; } }

    // ---- 予定(偶然に選ぶのは、どれを・いつか) ----
    let pend = null, nextAt = performance.now() + DIR.first[0] + rnd() * DIR.first[1], emitted = 0;
    function msUntilMinute(m) { const n = new Date(), s = (m - n.getMinutes() + 60) % 60; return s * 60000 - n.getSeconds() * 1000 - n.getMilliseconds(); }
    function choose(now) {
      const EXC = window.ANOM_EXCLUDE || [];  // クエスト用: 些細すぎて出さない異変
      for (const ev of EVENTS) if (ev.form === 'clock' && !EXC.includes(ev.id) && now - lastClock(ev.id) > 3600000) { const ms = msUntilMinute(ev.minute); if (ms <= DIR.omen[0]) { _clock[ev.id] = now; return { ev, at: now + Math.max(0, ms), t0: now, om: 0 }; } }
      const pool = EVENTS.filter((e) => e.form !== 'clock' && !EXC.includes(e.id) && !A.some((a) => a.ev.id === e.id));
      if (!pool.length) return null;
      const FD = window.ANOM_FOUND;  // クエスト用: まだ遭遇していないものを優先する
      const w = pool.map((e) => 1 / Math.pow(1 + shown(e.id) + (FD && FD.has(e.id) ? 6 : 0), 1.5)), tot = w.reduce((s, x) => s + x, 0);
      let r = rnd() * tot; let ev = pool[pool.length - 1]; for (let i = 0; i < pool.length; i++) { r -= w[i]; if (r <= 0) { ev = pool[i]; break; } }
      return { ev, at: nextAt, t0: now, om: 0 };
    }
    const hz = (ev) => 90 + ev.hue / 360 * 120;
    function omen(p, now) {
      const rem = p.at - now, ev = p.ev, I = interp(ev.id);
      if (p.om < 1 && rem < DIR.omen[0]) { p.om = 1; M.snd.burst('lowpass', 240, .5, .1, .05); M.snd.tone(hz(ev), hz(ev) * .65, .09, .05); setTimeout(() => M.snd.burst('lowpass', 240, .5, .1, .04), 300); }
      if (p.om < 2 && rem < DIR.omen[1]) { p.om = 2; say(I.omen || pick(['…ん？ いま、なにか通った気がする。', 'うしろの方で、音がしたよ。', 'ちょっと、空気がうすくなったね。', 'ねえ、あっちのほう、へんな感じ。']), 4500); }
      if (p.om < 3 && rem < DIR.omen[2]) { p.om = 3; M.snd.burst('bandpass', 1500, 10, .6, .03); }
    }
    // ---- 調整層: 出す / 遅らせる / 弱める / 見送る ----
    function direct(p, now) {
      if (busy() || (!window.ANOM_QUEST && now - lastMove < DIR.quiet) || A.some((a) => a.t >= 0)) return { action: 'delay', delayMs: 1500 };
      if (now - p.t0 > DIR.maxWait + (p.at - p.t0)) return { action: 'skip' };
      const c = carriers[p.ev.carrier], spot = c.ready(p.ev);
      if (!spot) return { action: 'delay', delayMs: 2000 };
      const gain = (emitted === 0 && !window.ANOM_QUEST ? DIR.firstGain : 1) * (p.ev.form === 'progressive' ? Math.min(1.4, 1 + daysSince / 120) : 1);
      return { action: gain < 1 ? 'attenuate' : 'emit', gain: Math.min(1, gain), spot };
    }
    function start(p, d, now) {
      const ev = p.ev, I = interp(ev.id);
      const a = { ev, t: 0, life: ev.dur, gain: d.gain, re: I.reaction || 'shy', say: I.say && I.say.length ? I.say : (ev.frag.length ? ev.frag : ['…']), tag: I.title || '' };
      carriers[ev.carrier].init(a, d.spot); A.push(a); emitted++; addShown(ev.id);
      if (window.ANOM_ON_START) { try { window.ANOM_ON_START(a); } catch (e) {} }  // クエストが、出来事の開始を知る(読むだけ)
      if (!window.ANOM_QUEST && !['drifter', 'speak'].includes(ev.carrier) && I.say && I.say.length) setTimeout(() => say(pick(I.say), 5500), 2500);  // 解釈層: 起きていることへの、ひとこと
      log({ id: ev.id, kind: ev.kind, carrier: ev.carrier, op: ev.op, form: ev.form, decision: d.action, gain: +d.gain.toFixed(2), waitedMs: Math.round(now - p.at), photos: ev.photos, frag: ev.frag, re: a.re });
    }
    function schedule(now) {
      const gap = DIR.gap[0] + rnd() * DIR.gap[1]; nextAt = now + gap;
    }

    // ---- 毎フレーム(ページの描画の直後に呼ばれる) ----
    let last = 0;
    M.tick = (now) => {
      const dt = Math.min(.1, (now - (last || now)) / 1000); last = now; sense(now);
      const q = Q = Math.min(devicePixelRatio || 1, 2), w = Math.round(innerWidth * q), h = Math.round(innerHeight * q);
      if (ov.width !== w || ov.height !== h) { ov.width = w; ov.height = h; }
      og.setTransform(q, 0, 0, q, 0, 0); og.clearRect(0, 0, innerWidth, innerHeight);
      if (!M.snd.on()) { /* 音が出ない間も、見た目の出来事は続ける */ }
      if (!window.ANOM_OFF && !window.ANOM_QUEST && !pend && !A.some((a) => a.t >= 0) && now >= nextAt - DIR.omen[0]) { pend = choose(now); if (!pend) schedule(now); }
      if (pend) {
        omen(pend, now);
        if (now >= pend.at) {
          const d = direct(pend, now);
          if (d.action === 'delay') pend.at = now + d.delayMs;
          else if (d.action === 'skip') { log({ id: pend.ev.id, decision: 'skip' }); pend = null; schedule(now); }
          else { start(pend, d, now); pend = null; schedule(now); }
        }
      }
      for (let i = A.length - 1; i >= 0; i--) {
        const a = A[i], c = carriers[a.ev.carrier]; a.t += dt;
        if (a.t < 0) continue;                       // 間をあけて戻ってくる出来事の、待っている間
        c.update(a, dt, now); c.draw(a, now);
        if ((window.ANOM_QUEST || window.ANOM_SEEN_TRACK) && !a.seen && visibleNow(a)) { a.vis = (a.vis || 0) + dt; if (a.vis >= seenNeed(a)) onSeen(a); }
        if (a.t >= a.life) {
          if (c.end) c.end(a);
          if (a.ev.form === 'periodic' && (a.n = (a.n || 0) + 1) < 3) { a.t = -a.ev.period; a.life = a.ev.dur * .6; }  // 一度きりでなく、間をあけて数回だけ戻る
          else A.splice(i, 1);
        }
      }
    };
    // クエスト用: 作品小窓を閉じた時など、外から「この異変を始めて」と頼む(時間では始まらない)。始められなければ false
    window.ANOM_TRIGGER = (id) => { if (!M || pend || A.some((a) => a.ev.id === id)) return false; const ev = EVENTS.find((e) => e.id === id); if (!ev) return false; const t = performance.now(); pend = { ev, at: t, t0: t, om: 3 }; return true; };
    window.ANOM_DEBUG = { events: () => EVENTS.length, ids: () => EVENTS.map((e) => e.id), active: () => A.length, list: () => A, probe: (id, now) => { const ev = EVENTS.find((e) => e.id === id), c = carriers[ev.carrier]; return { busy: busy(), sinceMove: Math.round(now - lastMove), ready: !!c.ready(ev), pend: !!pend, active: A.length, nextAt: Math.round(nextAt) }; }, force: (id) => { pend = { ev: EVENTS.find((e) => e.id === id) || EVENTS[0], at: performance.now(), t0: performance.now(), om: 3 }; } };
  }
})();
