// 写真の小窓(#lb)のズーム。全部屋で共通(make.py が差し込む)。
// 写真をクリック=その場所を拡大/戻す、ホイール・2本指=拡大縮小、ドラッグ=移動。写真の外を押すと今まで通り閉じる。
(() => {
  const lb = document.getElementById('lb');
  if (!lb) return;
  let img = null, z = 1, x = 0, y = 0, moved = false;
  const pts = new Map();
  const paint = () => {
    img.style.transform = z > 1 ? `translate(${x}px,${y}px) scale(${z})` : '';
    img.style.cursor = z > 1 ? 'grab' : 'zoom-in';
    img.style.touchAction = 'none';
    const tx = lb.querySelector('.tx');   // 拡大した写真が解説文に重なっても、文は読めるように上に置く
    if (tx) { tx.style.position = 'relative'; tx.style.zIndex = 2; }
  };
  const reset = () => { if (img) { z = 1; x = y = 0; paint(); } pts.clear(); };
  const use = (t) => { if (t !== img) { reset(); img = t; z = 1; x = y = 0; } };
  // (cx,cy) の下にある点を動かさずに、倍率を nz にする
  const zoomAt = (cx, cy, nz) => {
    nz = Math.min(8, Math.max(1, nz));
    const r = img.getBoundingClientRect(), mx = r.left + r.width / 2 - x, my = r.top + r.height / 2 - y;
    x = cx - mx - (cx - mx - x) * nz / z;
    y = cy - my - (cy - my - y) * nz / z;
    z = nz;
    if (z === 1) x = y = 0;
    paint();
  };
  const onImg = (e) => e.target.tagName === 'IMG' && lb.contains(e.target);
  lb.addEventListener('wheel', (e) => {
    const t = onImg(e) ? e.target : z > 1 ? img : null;
    if (!t || (e.target.closest && e.target.closest('.tx'))) return;
    e.preventDefault(); e.stopPropagation();
    use(t);
    zoomAt(e.clientX, e.clientY, z * (e.deltaY < 0 ? 1.2 : 1 / 1.2));
  }, { passive: false });
  lb.addEventListener('pointerdown', (e) => {
    if (!onImg(e)) return;
    e.preventDefault();
    use(e.target);
    if (!pts.size) moved = false;
    pts.set(e.pointerId, [e.clientX, e.clientY]);
    img.setPointerCapture(e.pointerId);
    paint();
  });
  lb.addEventListener('pointermove', (e) => {
    const p = pts.get(e.pointerId);
    if (!p) return;
    const q = [...pts].find(([id]) => id !== e.pointerId);
    const dx = e.clientX - p[0], dy = e.clientY - p[1];
    if (!moved && Math.hypot(dx, dy) < 5) return;
    moved = true;
    if (q) {
      const d0 = Math.hypot(p[0] - q[1][0], p[1] - q[1][1]), d1 = Math.hypot(e.clientX - q[1][0], e.clientY - q[1][1]);
      if (d0) zoomAt((e.clientX + q[1][0]) / 2, (e.clientY + q[1][1]) / 2, z * d1 / d0);
    } else if (z > 1) { x += dx; y += dy; paint(); }
    pts.set(e.pointerId, [e.clientX, e.clientY]);
  });
  for (const type of ['pointerup', 'pointercancel']) lb.addEventListener(type, (e) => pts.delete(e.pointerId));
  // 写真の上のクリックは小窓を閉じない(部屋側の「押したら閉じる」より先に受ける)
  addEventListener('click', (e) => {
    if (!onImg(e)) return;
    e.stopPropagation();
    use(e.target);
    if (!moved) zoomAt(e.clientX, e.clientY, z > 1 ? 1 : 2.5);
    moved = false;
  }, true);
  new MutationObserver(() => { reset(); if (img && lb.contains(img)) img.style.cursor = 'zoom-in'; })
    .observe(lb, { attributes: true, childList: true, subtree: true, attributeFilter: ['class', 'src'] });
})();
