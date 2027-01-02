/**
 * A PHOTO WITH ONE PLACE OUTLINED ON IT (core session, 2026-12-31; ask.html): opened close enough that the place can be
 * told, the rest dimmed a little (or one line along it, with dashes as far off as it may be, and nothing dimmed; or, light, a thin line round it and nothing dimmed, where what is inside is to be looked at closely); two fingers make it bigger, one moves it, a sideways flick is the next photo. A page of
 * its own beside edges-view.js, which draws many lines and is left as it is. The two functions of sizes are pure and tested
 * (scan/test/ask-page.test.js).
 */
const lim = (v, a, b) => Math.max(a, Math.min(b, v));

/** How a photo first stands: the outline in the middle with a quarter of itself about it; no smaller than the stage is wide,
    unless the outline would be cut off above or below, and no more than `most` times that. stage, photo: [w, h]; out: loops of [u, v], 0-1 of the photo. -> { s: stage px a photo px, cx, cy: what of the photo stands in the middle } */
export function restAt([W, H], [w, h], out, most = 3) {
  const p = out.flat().map(([u, v]) => [lim(u, 0, 1), lim(v, 0, 1)]), x = p.map((q) => q[0]), y = p.map((q) => q[1]);
  const x0 = Math.min(...x), x1 = Math.max(...x), y0 = Math.min(...y), y1 = Math.max(...y), wide = W / w;
  const s = lim(Math.min(W / (1.5 * Math.max(0.02, x1 - x0) * w), H / (1.5 * Math.max(0.02, y1 - y0) * h)), Math.max(Math.min(wide, H / h), Math.min(wide, H / (1.08 * Math.max(0.02, y1 - y0) * h))), most * wide);
  return held([W, H], [w, h], { s, cx: (x0 + x1) / 2, cy: (y0 + y1) / 2 });
}
/** The same look, moved so that no empty edge shows where the photo could fill it. */
export function held([W, H], [w, h], { s, cx, cy }) {
  const a = Math.min(0.5, W / 2 / (w * s)), b = Math.min(0.5, H / 2 / (h * s));
  return { s, cx: lim(cx, a, 1 - a), cy: lim(cy, b, 1 - b) };
}

/** stage: the box, with a canvas in it; next(d): a flick asks for the next photo (1) or the one before (-1). */
export function photoStage(stage, { next = () => {} } = {}) {
  const cv = stage.querySelector('canvas'), G = cv.getContext('2d'), fingers = new Map();
  let bmp = null, out = [], line = null, look = null, rest = 0, bare = false, g = null, near = null, light = false;
  const size = () => [stage.clientWidth, stage.clientHeight], photo = () => [bmp.width, bmp.height];
  const atRest = () => (line ? restAt(size(), photo(), [line, ...out], 2.2) : near ? restAt(size(), photo(), near, 4) : restAt(size(), photo(), out));      // (a line says what it is along only with the wall and the roof about it)
  const frame = () => { const [W, H] = size(), [w, h] = photo(); return { x: W / 2 - look.cx * w * look.s, y: H / 2 - look.cy * h * look.s, w: w * look.s, h: h * look.s }; };
  function draw() {
    const [W, H] = size(), d = Math.min(3, devicePixelRatio || 1);
    if (cv.width !== Math.round(W * d) || cv.height !== Math.round(H * d)) { cv.width = Math.round(W * d); cv.height = Math.round(H * d); }
    G.setTransform(d, 0, 0, d, 0, 0); G.clearRect(0, 0, W, H);
    if (!bmp) return;
    const F = frame(); G.imageSmoothingQuality = 'high'; G.drawImage(bmp, F.x, F.y, F.w, F.h);
    if (bare) return;
    if (line) {        // thin, or it would hide the very edge it is asked about
      const put = (l, shut) => { G.beginPath(); l.forEach(([u, v], i) => G[i ? 'lineTo' : 'moveTo'](F.x + u * F.w, F.y + v * F.h)); if (shut) G.closePath(); };
      G.lineJoin = 'round'; for (const r of out) { put(r, true); for (const [c, w] of [['#0009', 3], ['#fde047', 1.3]]) { G.setLineDash([6, 5]); G.strokeStyle = c; G.lineWidth = w; G.stroke(); } }
      G.setLineDash([]); put(line, false); for (const [c, w] of [['#000b', 4.5], ['#fde047', 2]]) { G.strokeStyle = c; G.lineWidth = w; G.stroke(); } return;
    }
    const path = new Path2D(); for (const r of out) { r.forEach(([u, v], i) => path[i ? 'lineTo' : 'moveTo'](F.x + u * F.w, F.y + v * F.h)); path.closePath(); }
    if (light) { G.lineJoin = 'round'; for (const [c, w] of [['#0008', 3.5], ['#fde047', 1.5]]) { G.strokeStyle = c; G.lineWidth = w; G.stroke(path); } return; }
    const all = new Path2D(); all.rect(0, 0, W, H); all.addPath(path); G.fillStyle = '#0006'; G.fill(all, 'evenodd');
    G.lineJoin = 'round'; for (const [c, w] of [['#000', 6], ['#fff', 3]]) { G.strokeStyle = c; G.lineWidth = w; G.stroke(path); }
  }
  const at = (e) => { const r = stage.getBoundingClientRect(); return [e.clientX - r.left, e.clientY - r.top]; };
  const move = (dx, dy) => { const [w, h] = photo(); look = held(size(), photo(), { s: look.s, cx: look.cx - dx / (w * look.s), cy: look.cy - dy / (h * look.s) }); };
  function zoom(k, x, y) {
    const F = frame(), u = (x - F.x) / F.w, v = (y - F.y) / F.h, [W, H] = size(), [w, h] = photo(), s = lim(look.s * k, Math.min(W / w, H / h), 8 * W / w);
    look = held(size(), photo(), { s, cx: u - (x - W / 2) / (w * s), cy: v - (y - H / 2) / (h * s) });
  }
  const two = () => { const [a, b] = [...fingers.values()]; return { d: Math.max(20, Math.hypot(a[0] - b[0], a[1] - b[1])), x: (a[0] + b[0]) / 2, y: (a[1] + b[1]) / 2 }; };
  cv.addEventListener('pointerdown', (e) => {
    if (e.pointerType === 'mouse' && e.button) return;
    if (e.isPrimary) fingers.clear();
    if (fingers.size > 1) return;
    fingers.set(e.pointerId, at(e)); try { cv.setPointerCapture(e.pointerId); } catch { /* a finger already gone */ }
    // (a photo no nearer than it first stood is flicked on, however wide it is; one made bigger is moved about)
    if (fingers.size === 1) { const p = at(e); g = { x: p[0], y: p[1], t: performance.now(), flick: !look || look.s <= rest * 1.05 }; } else if (g) g.flick = false;
  });
  cv.addEventListener('pointermove', (e) => {
    if (!fingers.has(e.pointerId)) return;
    const p = at(e), was = fingers.get(e.pointerId);
    if (!bmp) { fingers.set(e.pointerId, p); return; }
    if (fingers.size === 2) { const a = two(); fingers.set(e.pointerId, p); const b = two(); move(b.x - a.x, b.y - a.y); zoom(b.d / a.d, b.x, b.y); draw(); return; }
    fingers.set(e.pointerId, p); move(p[0] - was[0], p[1] - was[1]); draw();
  });
  const lift = (e, stopped) => {
    if (!fingers.delete(e.pointerId) || fingers.size || !g) return;
    const p = at(e), q = g, dx = p[0] - q.x, dy = p[1] - q.y; g = null;
    if (!stopped && q.flick && Math.abs(dx) > 45 && Math.abs(dx) > 1.6 * Math.abs(dy) && performance.now() - q.t < 500) next(dx < 0 ? 1 : -1);
  };
  cv.addEventListener('pointerup', (e) => lift(e, false)); cv.addEventListener('pointercancel', (e) => lift(e, true));
  cv.addEventListener('wheel', (e) => { if (!bmp) return; e.preventDefault(); const p = at(e); zoom(Math.exp(-e.deltaY * 0.0022), p[0], p[1]); draw(); }, { passive: false });
  new ResizeObserver(() => { if (bmp) { look = Math.abs(look.s - rest) < 1e-6 ? atRest() : held(size(), photo(), look); if (g === null) rest = Math.min(rest, look.s); } draw(); }).observe(stage);
  return {
    /** loops: the place's border; along: the line asked about, and then the loops are its dashes; how.near: loops of what to open on instead; how.light: a thin line and nothing dimmed */
    show(b, loops, along = null, how = {}) { if (b !== bmp) bmp?.close?.(); bmp = b; out = loops; line = along; near = how.near || null; light = !!how.light; look = atRest(); rest = look.s; draw(); },
    clear() { bmp?.close?.(); bmp = null; draw(); },
    bare(on) { bare = on; draw(); },
  };
}
