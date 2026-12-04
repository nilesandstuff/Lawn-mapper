/**
 * THE PUBLIC PICTURES, ONE BY ONE (core session, 2026-12-04). The owner: "display it to me on a web page so I can flip
 * through and approve them one by one... Make it so I can both map the classes to ours (and add new ones if
 * necessary), reject, approve, and change labels on individual pictures (for ones that are just called plant or
 * tree)." What a decision means is lib/lessons.js; the pictures and the decisions are kept by src/lessons.js.
 */
import { KINDS, SHOWN, colourOf } from './label-tools.js';
import { LEAVE_OUT, emptyState, kindFor, keepGuesses, tally } from './lib/lessons.js';

const $ = (id) => document.getElementById(id);
const pic = $('pic'), lab = $('lab');
let index = null, state = emptyState(), list = [], at = 0, mask = null, sel = -1, saveTimer = 0, loadNo = 0;

const sets = () => index.sets;
const item = () => list[at] || null;
const kindsNow = () => [...KINDS.filter((k) => k !== 'other'), ...state.kinds, 'other'];
const shown = (k) => SHOWN[k] || k;
const esc = (s) => String(s).replace(/[&<>"]/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));

function say(t) { $('status').textContent = t; }

function save() {
  clearTimeout(saveTimer);
  say('Saving…');
  saveTimer = setTimeout(async () => {
    try {
      const r = await fetch('/api/scan/lessons', { method: 'PUT', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(state) });
      say(r.ok ? 'Saved' : `Not saved (${r.status}); it will try again with your next change`);
    } catch { say('Not saved (no connection); it will try again with your next change'); }
  }, 700);
}

function refill(keep = null) {
  const show = $('show').value, from = $('from').value;
  list = index.items.filter((i) => {
    if (from && i.set !== from) return false;
    const ok = state.pics[i.id]?.ok;
    return show === 'all' || (show === 'todo' ? ok === undefined : show === 'yes' ? ok === 1 : ok === 0) || i.id === keep;
  });
  at = Math.max(0, keep ? list.findIndex((i) => i.id === keep) : 0);
  const t = tally(state, index.items);
  $('count').textContent = `${index.items.length} pictures: ${t.yes} approved, ${t.no} rejected, ${t.todo} to go.`;
}

const tint = (kind) => (!kind ? null : kind === LEAVE_OUT ? [30, 30, 30] : colourOf(kind));
const css = (c) => (c ? `rgb(${c[0]},${c[1]},${c[2]})` : 'repeating-linear-gradient(45deg,#475569 0 3px,#0b1220 3px 6px)');

/** The owner's answer for one class of THIS picture. */
function setKind(it, cls, kind) {
  if (kind === '+') {
    const name = (prompt('The new kind\'s name') || '').trim().toLowerCase();
    if (!name || !/^[\w ()&,.'/+-]{1,40}$/.test(name)) return false;
    if (!kindsNow().includes(name)) state.kinds.push(name);
    kind = name;
  }
  ((state.pics[it.id] ||= {}).over ||= {})[cls] = kind;
  save();
  return true;
}

/** Tapping a class (in the list or on the picture): the rest of the picture dims and the class is left bare, it goes
 * to the top of the list and opens its drawer of kinds. Tapping it again puts it away. (The owner, 2026-12-04.) */
function choose(i) {
  sel = sel === i ? -1 : i;
  paint();
  if (sel >= 0) document.querySelector('li.sel')?.scrollIntoView({ block: 'nearest', behavior: 'smooth' });
}

function drawer(it, cls, now) {
  const d = document.createElement('div');
  d.className = 'drawer';
  const kinds = kindsNow();
  if (now && now !== LEAVE_OUT && !kinds.includes(now)) kinds.push(now);
  const add = (label, value, colour, on) => {
    const b = document.createElement('button');
    b.type = 'button';
    if (on) b.className = 'on';
    b.innerHTML = `${colour === undefined ? '' : `<i style="background:${css(colour)}"></i>`}${esc(label)}`;
    b.addEventListener('click', () => { if (setKind(it, cls, value)) sel = -1; paint(); });
    d.append(b);
  };
  for (const k of kinds) add(shown(k), k, tint(k), k === now);
  add('leave out', LEAVE_OUT, tint(LEAVE_OUT), now === LEAVE_OUT || !now);
  add('+ a new kind…', '+');
  return d;
}

function row(it, i, share) {
  const cls = sets()[it.set].classes[i];
  const { kind, from } = kindFor(state, sets(), it, cls);
  const li = document.createElement('li');
  const head = document.createElement('div');
  head.className = 'head';
  head.innerHTML = `<i style="background:${css(tint(kind))}"></i><span>${esc(cls)} <small>${share}%</small> ${from === 'guess' ? '<small class="guess">guess</small>' : ''}</span><b>${kind && kind !== LEAVE_OUT ? esc(shown(kind)) : '<small>left out</small>'}</b>`;
  head.addEventListener('click', () => choose(i));
  li.append(head);
  if (sel === i) { li.classList.add('sel'); li.append(drawer(it, cls, kind)); }
  return li;
}

function paint() {
  const it = item();
  $('rows').replaceChildren();
  $('which').textContent = list.length ? `${at + 1} of ${list.length}` : '';
  if (!it) {
    pic.width = lab.width = 4; pic.height = lab.height = 1;
    $('verdict').textContent = ''; $('credit').textContent = '';
    $('note').textContent = index.items.length ? 'Nothing here. Change what is shown above.' : 'No pictures yet.';
    return;
  }
  const set = sets()[it.set];
  let guesses = 0;
  // the chosen class first, and listed even when it is a sliver of the picture
  const order = [...it.has].sort((a, b) => (b[0] === sel) - (a[0] === sel));
  if (sel >= 0 && !order.some(([i]) => i === sel)) order.unshift([sel, 0]);
  for (const [i, share] of order) {
    if (share < 0.5 && i !== sel) continue;
    $('rows').append(row(it, i, share));
    if (kindFor(state, sets(), it, set.classes[i]).from === 'guess') guesses++;
  }
  const ok = state.pics[it.id]?.ok;
  $('verdict').textContent = ok === 1 ? 'Approved' : ok === 0 ? 'Rejected' : '';
  $('verdict').style.color = ok === 1 ? '#4ade80' : ok === 0 ? '#f87171' : '';
  $('credit').innerHTML = `${esc(set.name)} &middot; ${esc(it.lic || set.licence)}${it.by ? ` &middot; <a href="${esc(it.by)}" target="_blank" rel="noopener">the photograph</a>` : ''} &middot; <a href="${esc(set.link)}" target="_blank" rel="noopener">source</a>`;
  $('note').textContent = guesses ? `${guesses} ${guesses === 1 ? 'is a guess' : 'are guesses'}: approving keeps ${guesses === 1 ? 'it' : 'them'} for this picture.` : '';
  draw();
}

function draw() {
  const it = item();
  if (!it || !mask || mask.id !== it.id) { lab.getContext('2d').clearRect(0, 0, lab.width, lab.height); return; }
  const set = sets()[it.set], n = mask.w * mask.h, out = new ImageData(mask.w, mask.h), a = Math.round(+$('alpha').value * 2.55);
  const cols = set.classes.map((c) => tint(kindFor(state, sets(), it, c).kind));
  for (let k = 0; k < n; k++) {
    const v = mask.v[k], c = cols[v];
    // a chosen class is left bare, nothing drawn over it, and the rest of the picture is dimmed by the slider
    if (sel >= 0) { if (v !== sel) out.data[4 * k + 3] = a; continue; }
    if (!c) continue;
    out.data[4 * k] = c[0]; out.data[4 * k + 1] = c[1]; out.data[4 * k + 2] = c[2]; out.data[4 * k + 3] = a;
  }
  lab.width = mask.w; lab.height = mask.h;
  lab.getContext('2d').putImageData(out, 0, 0);
}

async function bitmap(url) {
  const r = await fetch(url);
  if (!r.ok) throw new Error(String(r.status));
  // the labels' greys are class numbers: no colour conversion may touch them
  return createImageBitmap(await r.blob(), { colorSpaceConversion: 'none', premultiplyAlpha: 'none' });
}

async function open() {
  const it = item(), no = ++loadNo;
  mask = null; sel = -1; unzoom();
  paint();
  if (!it) return;
  try { localStorage.setItem('lessons-at', it.id); } catch { /* no memory of the place, that is all */ }
  try {
    const [p, m] = await Promise.all([bitmap(`/api/scan/lessons?img=${it.id}`), bitmap(`/api/scan/lessons?mask=${it.id}`)]);
    if (no !== loadNo) return;
    pic.width = p.width; pic.height = p.height;
    pic.getContext('2d').drawImage(p, 0, 0);
    const c = new OffscreenCanvas(m.width, m.height), g = c.getContext('2d', { willReadFrequently: true });
    g.drawImage(m, 0, 0);
    const d = g.getImageData(0, 0, m.width, m.height).data, v = new Uint8Array(m.width * m.height);
    for (let k = 0; k < v.length; k++) v[k] = d[4 * k];
    mask = { id: it.id, w: m.width, h: m.height, v };
    draw();
    // the next one, fetched ahead so a flip does not wait
    const nx = list[at + 1];
    if (nx) { fetch(`/api/scan/lessons?img=${nx.id}`).catch(() => {}); fetch(`/api/scan/lessons?mask=${nx.id}`).catch(() => {}); }
  } catch { if (no === loadNo) $('note').textContent = 'This picture would not load. Try the next, or come back to it.'; }
}

function decide(ok) {
  const it = item();
  if (!it) return;
  (state.pics[it.id] ||= {}).ok = ok;
  if (ok === 1) keepGuesses(state, sets(), it, 0.5);
  save();
  // on to the next; in "not decided yet" the decided one leaves the list, so the place stays
  const next = list[at + 1]?.id || null;
  refill(next);
  open();
}

function step(d) { if (!list.length) return; at = Math.max(0, Math.min(list.length - 1, at + d)); open(); }

lab.addEventListener('click', (e) => {
  if (!mask || moved) return;
  const r = lab.getBoundingClientRect();
  const x = Math.min(mask.w - 1, Math.max(0, Math.floor((e.clientX - r.left) / r.width * mask.w))), y = Math.min(mask.h - 1, Math.max(0, Math.floor((e.clientY - r.top) / r.height * mask.h)));
  const i = mask.v[y * mask.w + x];
  if (sel !== i) choose(i);   // a second tap on the chosen class leaves it open
});

// PINCH TO ZOOM, DRAG TO MOVE (the owner, 2026-12-04: "make the pics zoom able"). The stage is scaled inside its frame;
// a touch that moved is not a tap.
const stage = $('stage'), wrap = $('wrap'), touches = new Map();
let zoom = 1, tx = 0, ty = 0, moved = false, pinch = null;
function place() {
  const w = wrap.clientWidth, h = wrap.clientHeight;
  zoom = Math.max(1, Math.min(8, zoom));
  tx = Math.min(0, Math.max(w - w * zoom, tx)); ty = Math.min(0, Math.max(h - h * zoom, ty));
  stage.style.transform = `translate(${tx}px,${ty}px) scale(${zoom})`;
  $('unzoom').hidden = zoom === 1;
}
function unzoom() { zoom = 1; tx = ty = 0; place(); }
wrap.addEventListener('pointerdown', (e) => { if (!touches.size) moved = false; touches.set(e.pointerId, { x: e.clientX, y: e.clientY }); pinch = null; });
wrap.addEventListener('pointermove', (e) => {
  const was = touches.get(e.pointerId);
  if (!was) return;
  const r = wrap.getBoundingClientRect();
  if (touches.size === 1) {
    if (Math.hypot(e.clientX - was.x, e.clientY - was.y) > 6) moved = true;
    if (moved && zoom > 1) { tx += e.clientX - was.x; ty += e.clientY - was.y; touches.set(e.pointerId, { x: e.clientX, y: e.clientY }); place(); }
    return;
  }
  touches.set(e.pointerId, { x: e.clientX, y: e.clientY });
  const [a, b] = [...touches.values()];
  const d = Math.hypot(a.x - b.x, a.y - b.y), cx = (a.x + b.x) / 2 - r.left, cy = (a.y + b.y) / 2 - r.top;
  if (pinch) {
    const z = Math.max(1, Math.min(8, zoom * d / pinch.d));
    // the point of the picture under the fingers' middle stays under it
    tx = cx - (pinch.cx - tx) * z / zoom; ty = cy - (pinch.cy - ty) * z / zoom; zoom = z;
    place();
  }
  pinch = { d, cx, cy }; moved = true;
});
for (const ev of ['pointerup', 'pointercancel', 'pointerleave']) wrap.addEventListener(ev, (e) => { touches.delete(e.pointerId); pinch = null; });
wrap.addEventListener('wheel', (e) => {
  e.preventDefault();
  const r = wrap.getBoundingClientRect(), cx = e.clientX - r.left, cy = e.clientY - r.top, z = Math.max(1, Math.min(8, zoom * (e.deltaY < 0 ? 1.25 : 0.8)));
  tx = cx - (cx - tx) * z / zoom; ty = cy - (cy - ty) * z / zoom; zoom = z; place();
}, { passive: false });
$('unzoom').addEventListener('click', unzoom);
$('alpha').addEventListener('input', draw);
$('yes').addEventListener('click', () => decide(1));
$('no').addEventListener('click', () => decide(0));
$('back').addEventListener('click', () => step(-1));
$('skip').addEventListener('click', () => step(1));
$('show').addEventListener('change', () => { refill(); open(); });
$('from').addEventListener('change', () => { refill(); open(); });

(async () => {
  try {
    const r = await fetch('/api/scan/lessons');
    const j = r.ok ? await r.json() : null;
    if (!j) { say(r.status === 404 ? 'Sign in on the Yard AR page first.' : `Could not read the pictures (${r.status}).`); return; }
    if (j.none) { say('No pictures have been fetched yet.'); return; }
    index = j.index; state = j.state || emptyState();
    for (const [k, s] of Object.entries(index.sets)) { const o = document.createElement('option'); o.value = k; o.textContent = `${s.name} (${index.items.filter((i) => i.set === k).length})`; $('from').append(o); }
    let moved0 = 0;
    for (const it of index.items) if (state.pics[it.id]?.ok === 1) moved0 += keepGuesses(state, sets(), it, 0.5);
    if (moved0) save();
    let was = null;
    try { was = localStorage.getItem('lessons-at'); } catch { was = null; }
    refill();
    if (was) { const k = list.findIndex((i) => i.id === was); if (k >= 0) at = k; }
    say('');
    open();
  } catch { say('Could not read the pictures.'); }
})();
