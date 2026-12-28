/**
 * THE ROOF EDGES A TOOL FOUND, DRAWN ON THE WALK'S OWN PHOTOS (core session, 2026-12-28; docs/TWIN-TUNING.md 6.82).
 *
 * The owner, of roof edges still coming from the lidar: "I think this hasn't been explored fully/correctly. There were
 * plenty of good looks at roof edges. Why can't the AR just find roof edges?" The finder placed about one foot in six
 * and nobody had seen one of its lines on a real photo. So: one photo at a time, large, with what the tool found, what
 * it threw away and what it searched; and, only if the owner wants to, "Draw a missed edge".
 *
 * /edges.html?walk=<id>[&tool=lines|undersides|carry|missed][&p=<which photo>]. Reads edgelook-<tool>.json and the photos beside the
 * walk by the route every walk page uses (/api/scan/twin, the admin only). The owner's edges: owner-edges.json, saved as
 * changes put into the file as it stands then (edges-tools.js saveChanges), and held on this phone until they are saved.
 */
import { KINDS, kindsOf, ownOn, readLook, sayOf, whyOf, lineSay, near, merged, mineOf, countOf, idOf, saveChanges } from '/edges-tools.js';

const $ = (s) => document.querySelector(s);
const Q = new URLSearchParams(location.search), walk = Q.get('walk');
const part = (name, init) => fetch(`/api/scan/twin?walk=${encodeURIComponent(walk)}&part=${encodeURIComponent(name)}`, { credentials: 'same-origin', ...init });
const TOOLS = { lines: 'By lines', undersides: 'By undersides', carry: 'Carried on', missed: 'Missed ones', trunks: 'Trunks' };
const MINE = 'owner-edges.json';

const S = { looks: [], look: null, p: 0, bmp: null, token: 0, file: null, on: Object.fromEntries(Object.entries(KINDS).map(([k, K]) => [k, K.on])),
  k: 1, cx: 0.5, cy: 0.5, fill: true, pick: -1, picks: [], draft: null, drawn: [], bare: false, bad: false, more: false };
const cv = $('#pic'), stage = $('#stage'), G = cv.getContext('2d');

/* ---- the photo and its lines ---- */
const photo = () => S.look.photos[S.p];
const mine = () => mineOf(S.file, photo().key).map((e) => ({ kind: 'mine', pts: e.pts, id: idOf(e), ft: null, photos: null, say: '' }));
const shapes = () => [...photo().shapes, ...mine()];
const size = () => [stage.clientWidth, stage.clientHeight];
const fit = () => { const [w, h] = size(); return Math.min(w / S.bmp.width, h / S.bmp.height); };
const MAXK = 14;
/** Where the photo lies on the stage, in css pixels: { x, y, w, h }. Kept from being dragged off it. */
function frame() {
  const [W, H] = size(), s = fit() * S.k, w = S.bmp.width * s, h = S.bmp.height * s;
  const hold = (c, l, L) => (l <= L ? 0.5 : Math.max(L / 2 / l, Math.min(1 - L / 2 / l, c)));
  S.cx = hold(S.cx, w, W); S.cy = hold(S.cy, h, H);
  return { x: W / 2 - S.cx * w, y: H / 2 - S.cy * h, w, h };
}
const toPx = (F) => ([u, v]) => [F.x + u * F.w, F.y + v * F.h];
const wide = () => S.bmp && S.bmp.width * fit() * S.k > size()[0] + 2;   // room to drag sideways: then a drag is not a swipe
const fillK = () => { const [w, h] = size(); return Math.max(w / S.bmp.width, h / S.bmp.height) / fit(); };

let asked = 0;
const draw = () => { if (!asked) asked = requestAnimationFrame(() => { asked = 0; paint(); }); };
function path(q) { G.beginPath(); q.forEach(([x, y], i) => (i ? G.lineTo(x, y) : G.moveTo(x, y))); }
/** A line that reads over a bright sky and over dark wood alike: its colour on a dark band, and picked, on a white one too. away: one this photo does not show itself, thinner and half see-through. */
function line(q, kind, picked, away = false) {
  const K = away ? { ...kind, w: Math.max(1.5, kind.w * 0.5) } : kind; G.globalAlpha = away && !picked ? 0.6 : 1;
  G.lineJoin = 'round'; G.lineCap = 'round'; G.setLineDash([]);
  path(q);
  if (picked) { G.strokeStyle = '#ffffff'; G.lineWidth = K.w + 9; G.stroke(); }
  G.strokeStyle = K.w < 2 ? 'rgba(0,0,0,.6)' : 'rgba(0,0,0,.8)'; G.lineWidth = K.w + (K.w < 2 ? 2 : 4); G.stroke();
  G.strokeStyle = K.col; G.lineWidth = K.w; if (K.dash) { G.lineCap = 'butt'; G.setLineDash(K.dash); } G.stroke(); G.setLineDash([]); G.globalAlpha = 1;
}
function paint() {
  const [W, H] = size(), d = Math.min(3, devicePixelRatio || 1);
  if (cv.width !== Math.round(W * d) || cv.height !== Math.round(H * d)) { cv.width = Math.round(W * d); cv.height = Math.round(H * d); }
  G.setTransform(d, 0, 0, d, 0, 0); G.clearRect(0, 0, W, H);
  if (!S.bmp) return;
  const F = frame(), px = toPx(F), all = shapes();
  G.imageSmoothingQuality = 'high'; G.drawImage(S.bmp, F.x, F.y, F.w, F.h);
  G.save(); G.beginPath(); G.rect(F.x, F.y, F.w, F.h); G.clip();
  // the guides and the thrown away under the found, the owner's own over them, the picked one last
  const order = ['wall', 'faint', 'lidar', 'other', 'cable', 'height', 'alone', 'placed', 'mine'];
  if (!S.bare) all.map((s, i) => [s, i]).filter(([s]) => S.on[s.kind]).sort((a, b) => (a[1] === S.pick) - (b[1] === S.pick) || order.indexOf(a[0].kind) - order.indexOf(b[0].kind))
    .forEach(([s, i]) => line(s.pts.map(px), KINDS[s.kind], i === S.pick, s.away));
  G.restore();
  if (S.draft) {
    const q = S.draft.map(px);
    if (q.length > 1) line(q, KINDS.mine, false);
    for (const [x, y] of q) { G.beginPath(); G.arc(x, y, 6, 0, 7); G.fillStyle = KINDS.mine.col; G.fill(); G.lineWidth = 2; G.strokeStyle = '#000'; G.stroke(); G.beginPath(); G.arc(x, y, 1.5, 0, 7); G.fillStyle = '#fff'; G.fill(); }
  }
  // changed only when it changes: this runs at every frame of a pinch
  const lab = S.k > 1.02 ? 'Whole' : 'Bigger';
  if ($('#fill').textContent !== lab) { $('#fill').textContent = lab; $('#fill').setAttribute('aria-pressed', String(S.k > 1.02)); }
}

const held = new Map();   // the photos read or being read, by their place in the list: this one, the two beside it -> { p, stop, read }
function photoOf(i) {
  if (!held.has(i)) {
    const stop = new AbortController(), h = { stop, read: false };
    h.p = (async () => {
      const r = await part(S.look.photos[i].key, { signal: stop.signal });
      if (!r.ok) throw new Error(r.status === 404 ? 'it is gone, or you are signed out: open the Yard AR page and sign in' : `the site said ${r.status}`);
      const b = await createImageBitmap(await r.blob()); h.read = true; return b;
    })();
    held.set(i, h); h.p.catch(() => { if (held.get(i) === h) held.delete(i); });
  }
  return held.get(i).p;
}
/** Forget a photo: its reading is stopped, so that what was passed over does not hold up the one asked for. */
function drop(i) { const h = held.get(i); held.delete(i); if (h.read) h.p.then((b) => b.close()); else h.stop.abort(); }
const plain = (e) => (/fetch|network|load failed/i.test(e.message) ? 'is there a signal?' : e.message);
async function show(p) {
  S.p = p = Math.max(0, Math.min(S.look.photos.length - 1, p));
  const mineT = ++S.token, look = S.look;
  S.bmp = null; S.pick = -1; S.picks = []; S.bare = S.bad = S.more = false; $('#none').hidden = true;
  $('#stage-say').textContent = 'Reading the photo…'; $('#stage-say').hidden = false;
  $('#which').textContent = `${p + 1}/${look.photos.length}`;
  $('#prev').disabled = p === 0; $('#next').disabled = p === look.photos.length - 1;
  $('#draw').disabled = $('#fill').disabled = true; bare(false);
  { const u = new URL(location.href); u.searchParams.set('p', String(p + 1)); if (S.looks.length > 1) u.searchParams.set('tool', look.tool); history.replaceState(null, '', u); }
  draw(); words(); legend();
  for (const [i, h] of [...held]) if (Math.abs(i - p) > 2 || (!h.read && i !== p)) drop(i);
  let bmp = null;
  try { bmp = await photoOf(p); } catch (e) { if (mineT === S.token) { $('#stage-say').textContent = `This photo could not be read (${plain(e)}). Tap here to try again.`; S.bad = true; words(); } return; }
  if (mineT !== S.token) return;
  S.bmp = bmp; bare(false); $('#stage-say').hidden = true; $('#draw').disabled = $('#fill').disabled = false;
  start(); draw(); words();
  for (const i of [p + 1, p - 1]) if (look.photos[i]) photoOf(i).catch(() => {});
}
/** How a photo is first shown: all of it, or, till "Whole" is asked for, filling the stage about the lines on it. */
function start() {
  S.k = S.fill ? fillK() : 1; S.cx = S.cy = 0.5;
  const q = shapes().filter((s) => S.on[s.kind] && (KINDS[s.kind].found || s.kind === 'mine')).flatMap((s) => s.pts).filter(([u, v]) => u >= 0 && u <= 1 && v >= 0 && v <= 1);
  if (q.length) { S.cx = q.reduce((a, b) => a + b[0], 0) / q.length; S.cy = q.reduce((a, b) => a + b[1], 0) / q.length; } else if (S.fill) S.cy = 0.35;
}

/** The photo with its lines, or by itself: a line lies on the very edge it is to be judged by. */
function bare(on) {
  S.bare = on; const b = $('#hide'); b.hidden = !S.bmp || !shapes().length; b.textContent = on ? 'Show lines' : 'Hide lines'; b.setAttribute('aria-pressed', String(on)); draw();
}

/* ---- the words and the legend ---- */
function words() {
  const box = $('#say'), P = photo(); box.textContent = '';
  const b = document.createElement('b');
  $('#none').hidden = true;
  let own = false;
  if (S.draft) {
    b.textContent = S.draft.length < 2 ? 'Tap along the edge the tool missed. ' : 'Tap on, or Done. ';
    box.append(b, S.draft.length ? `${S.draft.length} point${S.draft.length === 1 ? '' : 's'}. Two fingers still zoom.` : 'Two taps are enough for a straight edge. Two fingers zoom.');
  } else if (S.pick >= 0) {
    const s = shapes()[S.pick], L = lineSay(s, S.look.tool); own = s.kind === 'mine';
    b.textContent = `${L.head}. `; b.style.color = KINDS[s.kind].col;
    box.append(b, L.text, S.picks.length > 1 ? ` (${S.picks.length} lines here: tap again for the next.)` : '');
  } else if (S.bad) box.append('Without the photo its lines are not shown.');
  else {
    const w = sayOf(P, S.on, S.look.tool); $('#none').hidden = !w.none || !S.bmp; $('#none').textContent = w.head.replace('.', '');
    b.textContent = w.head; box.append(b, ` ${w.text}${w.text ? ' ' : ''}`);
    if (P.why) {
      const i = document.createElement('span'), y = whyOf(P.why), t = P.t != null ? ` ${Math.floor(P.t / 60)}:${String(Math.floor(P.t % 60)).padStart(2, '0')} into the walk.` : '';
      i.className = 'dim'; i.textContent = `${[y.first, ...(S.more ? y.more : [])].join('. ')}.${t}`; box.append(i);
      if (y.more.length && !S.more) { const m = document.createElement('button'); m.type = 'button'; m.id = 'more'; m.textContent = `${y.more.length} more`; m.addEventListener('click', () => { S.more = true; words(); }); box.append(' ', m); }
    }
  }
  $('#look-row').hidden = !!S.draft; $('#draw-row').hidden = !S.draft;
  $('#done').disabled = !S.draft || S.draft.length < 2; $('#undo-point').disabled = !S.draft?.length;
  const last = S.drawn[S.drawn.length - 1];
  $('#undo-edge').hidden = !!S.draft || !last || last.key !== P.key; $('#take').hidden = !!S.draft || !own;
  $('#mine-row').hidden = $('#undo-edge').hidden && $('#take').hidden;
  if (!$('#tools').hidden) $('#tools').querySelectorAll('button').forEach((x) => { x.disabled = !!S.draft; });
}
function legend() {
  const box = $('#legend'), here = {}, any = new Set(S.look.photos.flatMap((p) => p.shapes.map((s) => s.kind)));
  if (countOf(S.file)) any.add('mine');
  for (const s of shapes()) here[s.kind] = (here[s.kind] || 0) + 1;
  box.textContent = '';
  for (const [k, K] of Object.entries(kindsOf(S.look.tool))) {
    if (!any.has(k)) continue;
    const b = document.createElement('button'); b.type = 'button'; b.dataset.kind = k; b.setAttribute('aria-pressed', String(S.on[k])); b.classList.toggle('zero', !here[k]);
    b.innerHTML = `<svg width="18" height="10" aria-hidden="true"><line x1="1" y1="5" x2="17" y2="5" stroke="#000" stroke-width="8"/><line x1="1" y1="5" x2="17" y2="5" stroke="${K.col}" stroke-width="${K.w}"${K.dash ? ` stroke-dasharray="${K.dash.map((d) => Math.max(2, d / 1.6)).join(' ')}"` : ''}/></svg>`;
    b.append(`${K.name}${here[k] ? ` ${here[k]}` : ''}`);
    b.addEventListener('click', () => { S.on[k] = !S.on[k]; if (S.pick >= 0 && !S.on[shapes()[S.pick].kind]) S.pick = -1; legend(); words(); draw(); });
    box.append(b);
  }
}

/* ---- fingers: tap a line, swipe to the next photo, pinch, drag ---- */
const fingers = new Map();
let g = null;   // the gesture since the first finger landed: { x, y, t, moved, pinched }
const at = (e) => { const r = stage.getBoundingClientRect(); return [e.clientX - r.left, e.clientY - r.top]; };
function zoom(k, x, y) {
  const F = frame(), u = (x - F.x) / F.w, v = (y - F.y) / F.h, [W, H] = size();
  S.k = Math.max(1, Math.min(MAXK, k));
  const s = fit() * S.k; S.cx = u - (x - W / 2) / (S.bmp.width * s); S.cy = v - (y - H / 2) / (S.bmp.height * s);
  draw();
}
/** Whether the photo stands at its left and at its right side: there a swipe that way has nothing left to move, and goes on. */
const sides = () => { if (!S.bmp) return [true, true]; const F = frame(); return [F.x > -2, F.x + F.w < size()[0] + 2]; };
const pair = () => { const [a, b] = [...fingers.values()]; return { d: Math.max(20, Math.hypot(a[0] - b[0], a[1] - b[1])), x: (a[0] + b[0]) / 2, y: (a[1] + b[1]) / 2 }; };
stage.addEventListener('pointerdown', (e) => {
  if (e.pointerType === 'mouse' && e.button) return;
  if (e.isPrimary) fingers.clear();                    // a lifting the page did not hear of is forgotten here
  if (fingers.size > 1) return;
  const p = at(e); fingers.set(e.pointerId, p);
  try { stage.setPointerCapture(e.pointerId); } catch { /* a finger already gone */ }
  if (fingers.size === 1) g = { x: p[0], y: p[1], t: performance.now(), moved: false, pinched: false, side: sides() }; else if (g) g.pinched = true;
});
stage.addEventListener('pointermove', (e) => {
  if (!fingers.has(e.pointerId) || !g) return;
  const p = at(e), was = fingers.get(e.pointerId);
  if (fingers.size === 2) {
    if (!S.bmp) { fingers.set(e.pointerId, p); return; }
    const a = pair(); fingers.set(e.pointerId, p); const b = pair(), F = frame();
    S.cx -= (b.x - a.x) / F.w; S.cy -= (b.y - a.y) / F.h; zoom(S.k * (b.d / a.d), b.x, b.y);
    return;
  }
  if (!g.moved && Math.hypot(p[0] - g.x, p[1] - g.y) > 9) g.moved = true;
  fingers.set(e.pointerId, p);
  if (g.moved && S.bmp && S.k > 1) { const F = frame(); S.cx -= (p[0] - was[0]) / F.w; S.cy -= (p[1] - was[1]) / F.h; draw(); }
});
const lift = (e, stopped) => {
  if (!fingers.delete(e.pointerId) || fingers.size || !g) return;
  const p = at(e), q = g; g = null;
  if (stopped || q.pinched) return;
  if (!q.moved) { tap(p); return; }
  const dx = p[0] - q.x, dy = p[1] - q.y;
  if (!S.draft && S.look && (!(S.bmp && wide()) || q.side[dx > 0 ? 0 : 1]) && Math.abs(dx) > 45 && Math.abs(dx) > 1.6 * Math.abs(dy) && performance.now() - q.t < 900) step(dx < 0 ? 1 : -1);
};
stage.addEventListener('pointerup', (e) => lift(e, false)); stage.addEventListener('pointercancel', (e) => lift(e, true));
stage.addEventListener('wheel', (e) => { if (!S.bmp) return; e.preventDefault(); const p = at(e); zoom(S.k * Math.exp(-e.deltaY * 0.0022), p[0], p[1]); }, { passive: false });
const step = (d) => { const p = S.p + d; if (S.look && !S.draft && p >= 0 && p < S.look.photos.length) show(p); };

function tap(p) {
  if (!S.look) return;
  if (!S.bmp) { if (/try again/.test($('#stage-say').textContent)) show(S.p); return; }
  const F = frame();
  if (S.draft) {
    const u = (p[0] - F.x) / F.w, v = (p[1] - F.y) / F.h, ex = 14 / F.w, ey = 14 / F.h;
    if (u < -ex || u > 1 + ex || v < -ey || v > 1 + ey) return;       // beside the photo; just over its rim is its rim
    const c = (x) => +Math.max(0, Math.min(1, x)).toFixed(4); S.draft.push([c(u), c(v)]);
    words(); draw(); return;
  }
  if (S.bare) { bare(false); return; }
  const all = shapes(), hit = near(all.map((s) => (S.on[s.kind] ? s : { pts: [] })), p, 22, toPx(F));
  const again = hit.length > 1 && S.pick >= 0 && hit.length === S.picks.length && hit.every((i) => S.picks.includes(i));
  S.pick = !hit.length ? -1 : again ? S.picks[(S.picks.indexOf(S.pick) + 1) % S.picks.length] : hit[0];
  if (!again) S.picks = hit;
  words(); draw();
}

/* ---- the owner's own edges ---- */
const HELD = `edges-change:${walk}:`;   // each change waits on this phone under a name of its own till it is saved
const waiting = new Map();              // name -> change
const SENT = '"sent"';                  // what a change's name holds once it is saved: another tab of this phone that has it too leaves it be (kept a day)
const keepSent = (name) => { try { localStorage.setItem(name, SENT); } catch { try { localStorage.removeItem(name); } catch { /* it is only sent once more */ } } };
const sentElsewhere = (name) => { try { return localStorage.getItem(name) === SENT; } catch { return false; } };
function change(c) {
  const name = `${HELD}${Date.now()}-${Math.random().toString(36).slice(2, 8)}`;
  waiting.set(name, c);
  try { localStorage.setItem(name, JSON.stringify(c)); } catch { /* no room: it waits in this page */ }
  S.file = merged(S.file, [c], new Date().toISOString());
  saveSoon(400);
}
const saved = (text, bad = false) => { const el = $('#saved'); el.textContent = text; el.classList.toggle('bad', bad); };
let timer = 0, busy = false;
function saveSoon(ms) { clearTimeout(timer); timer = setTimeout(save, ms); saved('Saving your edges…'); }
async function readMine() {
  const r = await part(MINE, { cache: 'no-store' });
  if (r.status === 404) return { file: null, version: 'none' };
  if (!r.ok) throw new Error(String(r.status));
  let file; try { file = JSON.parse(await r.text()); } catch (e) { if (e instanceof SyntaxError) throw new Error('the file your edges are kept in is damaged: tell Claude'); throw e; }
  return { file, version: r.headers.get('X-Version') };
}
async function save() {
  clearTimeout(timer); timer = 0;
  if (busy || !waiting.size) return;
  busy = true;
  for (const n of [...waiting.keys()]) if (sentElsewhere(n)) waiting.delete(n);
  const now = [...waiting.entries()].sort((a, b) => (a[0] < b[0] ? -1 : 1));
  try {
    const file = !now.length ? (await readMine()).file || merged(null, [], '') : await saveChanges({   // (all sent by another tab: only read)
      read: readMine, changes: now.map(([, c]) => c),
      write: async (body, version) => {
        const r = await part(MINE, { method: 'PUT', headers: { 'Content-Type': 'application/json', ...(version ? { 'X-If-Version': version } : {}) }, body: JSON.stringify(body) });
        if (r.status === 412) return 'changed';
        if (!r.ok) throw new Error(r.status === 404 ? 'are you still signed in?' : String(r.status));
        return 'ok';
      },
    });
    for (const [name] of now) { waiting.delete(name); keepSent(name); }
    // what the file holds now (another phone's edges too), and any change made while it was being saved. The picked line keeps its pick.
    const pick = S.pick >= 0 ? shapes()[S.pick] : null;
    S.file = merged(file, [...waiting.values()], file.at);
    if (pick) { S.pick = shapes().findIndex((s) => (pick.id ? s.id === pick.id : s === pick)); S.picks = S.pick >= 0 ? [S.pick] : []; }
    const n = countOf(S.file); saved(n ? `Saved. ${n} edge${n === 1 ? '' : 's'} of yours on this walk's photos.` : 'Saved. No edges of yours on this walk.');
    legend(); words(); draw();
  } catch (e) {
    saved(`NOT saved yet (${plain(e)}). It is held on this phone and tried again.`, true);
    timer = setTimeout(save, 8000);
  } finally { busy = false; }
  if (waiting.size && !timer) saveSoon(200);
}
function finish(keep) {
  const pts = S.draft; S.draft = null;
  if (keep && pts?.length > 1) {
    const edge = { id: `e${Date.now().toString(36)}${Math.random().toString(36).slice(2, 7)}`, at: new Date().toISOString(), pts };
    S.drawn.push({ key: photo().key, id: edge.id }); S.on.mine = true;
    change({ do: 'add', key: photo().key, edge });
  }
  legend(); words(); bare(false);
}
function takeAway(key, id) {
  S.drawn = S.drawn.filter((d) => d.id !== id); S.pick = -1; S.picks = [];
  change({ do: 'take', key, id }); legend(); words(); draw();
}

function wire() {
  const key = (tool) => { $('#key').textContent = ''; for (const K of Object.values(kindsOf(tool))) { const li = document.createElement('li'), b = document.createElement('b'); b.textContent = K.name; b.style.color = K.col; li.append(b, `: ${K.long[0].toLowerCase()}${K.long.slice(1)}.`); $('#key').append(li); } };
  S.key = key;
  $('#prev').addEventListener('click', () => step(-1)); $('#next').addEventListener('click', () => step(1));
  $('#fill').addEventListener('click', () => { if (!S.bmp) return; if (S.k > 1.02) { S.fill = false; S.k = 1; } else { S.fill = true; start(); if (S.k < 1.3) S.k = 2; } draw(); });
  $('#hide').addEventListener('pointerdown', (e) => e.stopPropagation()); $('#hide').addEventListener('click', () => bare(!S.bare));
  $('#draw').addEventListener('click', () => { S.draft = []; S.pick = -1; S.picks = []; words(); draw(); });
  $('#undo-point').addEventListener('click', () => { S.draft?.pop(); words(); draw(); });
  $('#done').addEventListener('click', () => finish(true)); $('#stop').addEventListener('click', () => finish(false));
  $('#undo-edge').addEventListener('click', () => { const d = S.drawn[S.drawn.length - 1]; if (d) takeAway(d.key, d.id); });
  $('#take').addEventListener('click', () => { const s = shapes()[S.pick]; if (s?.kind === 'mine') takeAway(photo().key, s.id); });
  addEventListener('keydown', (e) => { if (e.key === 'ArrowLeft') step(-1); else if (e.key === 'ArrowRight') step(1); });
  new ResizeObserver(draw).observe(stage);
  // the page put away or the signal back with a change still waiting: saved now, not at the next try
  document.addEventListener('visibilitychange', () => { if (waiting.size) save(); }); addEventListener('online', () => { if (waiting.size) save(); });
}
function choose(look, p) {
  S.look = look; for (const i of [...held.keys()]) drop(i);
  // what is switched on goes from tool to tool, but where a tool shows by itself what the others hide
  S.shared ??= S.on; S.own ??= {}; const own = ownOn(look.tool); S.on = Object.keys(own).length ? (S.own[look.tool] ??= { ...S.shared, ...own }) : S.shared;
  S.key(look.tool); $('#draw').hidden = look.tool === 'trunks';      // (what is drawn by hand here is kept as a roof's edge)
  $('#title').textContent = document.title = look.tool === 'trunks' ? 'Trunks on the photos' : 'Roof edges on the photos';
  $('#tool-say').textContent = look.say; $('#run-say').textContent = [Number.isFinite(Date.parse(look.made)) ? `Made ${new Date(look.made).toLocaleString()}` : '', look.run ? `run ${look.run}` : ''].filter(Boolean).join(', ');
  $('#tools').querySelectorAll('button').forEach((b) => b.classList.toggle('on', b.dataset.tool === look.tool));
  if (!look.photos.length) { S.token++; S.bmp = null; $('#stage-say').hidden = false; $('#stage-say').textContent = 'The tool kept no photos of this walk.'; return; }
  show(p);
}

async function main() {
  const stop = (t) => { $('#stage-say').textContent = t; };
  if (!walk) { stop('Which walk? Open this from the list of walks on the Yard AR page.'); return; }
  $('#twin-link').href = `/twin.html?walk=${encodeURIComponent(walk)}`;
  const l = await part0(); if (!l) { stop('The walk could not be read. Are you still signed in?'); return; }
  const files = l.map((n) => /^edgelook-([a-z0-9]{1,24})\.json$/.exec(n)).filter(Boolean).sort((a, b) => (b[1] === 'lines') - (a[1] === 'lines'));
  if (!files.length) { stop('No roof edges have been drawn for this walk yet.'); return; }
  const bad = [];
  for (const [n, tool] of files) { const j = await part(n, { cache: 'no-store' }).then((r) => (r.ok ? r.json() : null)).catch(() => null); const L = readLook(j); if (L) S.looks.push({ ...L, tool }); else bad.push(tool); }
  if (!S.looks.length) { stop('The file of lines could not be read. Try the page again.'); return; }
  // what waited on this phone from before is put in, and sent
  try { for (let i = 0; i < localStorage.length; i++) { const n = localStorage.key(i); if (n?.startsWith(HELD) && !sentElsewhere(n)) { const c = JSON.parse(localStorage.getItem(n)); if (c?.key && (c.do === 'take' || c.edge?.pts)) waiting.set(n, c); } } } catch { /* no store: nothing waited */ }
  try { for (const n of Object.keys(localStorage)) if (n.startsWith(HELD) && sentElsewhere(n) && Date.now() - parseInt(n.slice(HELD.length), 10) > 864e5) localStorage.removeItem(n); } catch { /* left there */ }
  if (l.includes(MINE)) { try { S.file = (await readMine()).file; const n = countOf(S.file); if (n) saved(`${n} edge${n === 1 ? '' : 's'} of yours on this walk's photos.`); } catch (e) { saved(`The edges you drew before could not be read just now (${plain(e)}). Nothing of them is thrown away: new ones are added when they can be read.`, true); } }
  if (waiting.size) { S.file = merged(S.file, [...waiting.values()], ''); saveSoon(200); }
  if (S.looks.length > 1) {
    $('#tools').hidden = false; $('#title').hidden = true;
    for (const L of S.looks) { const b = document.createElement('button'); b.type = 'button'; b.dataset.tool = L.tool; b.textContent = TOOLS[L.tool] || L.tool; b.addEventListener('click', () => { if (S.look !== L) choose(L, Math.max(0, L.photos.findIndex((x) => x.key === S.look.photos[S.p]?.key))); }); $('#tools').append(b); }
  }
  wire();
  choose(S.looks.find((L) => L.tool === Q.get('tool')) || S.looks[0], (Number(Q.get('p')) || 1) - 1);
}
/** The names of the walk's parts; null when they cannot be read. */
const part0 = () => fetch(`/api/scan/twin?walk=${encodeURIComponent(walk)}`, { credentials: 'same-origin' }).then((r) => (r.ok ? r.json() : null)).then((j) => (j ? (j.parts || []).map((p) => p.name) : null)).catch(() => null);

main().catch((e) => { $('#stage-say').hidden = false; $('#stage-say').textContent = `Could not be shown: ${e.message}`; });
