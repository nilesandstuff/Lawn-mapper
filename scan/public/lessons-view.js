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
let index = null, state = emptyState(), list = [], at = 0, mask = null, scope = 'set', sel = -1, selIn = 'pic', saveTimer = 0, loadNo = 0;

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

/** The owner's answer for one class, for the set or for this picture. '' takes the answer away. */
function setKind(it, cls, kind, where) {
  if (kind === '+') {
    const name = (prompt('The new kind\'s name') || '').trim().toLowerCase();
    if (!name || !/^[\w ()&,.'/+-]{1,40}$/.test(name)) return false;
    if (!kindsNow().includes(name)) state.kinds.push(name);
    kind = name;
  }
  if (where === 'picture') {
    const p = (state.pics[it.id] ||= {});
    if (kind) (p.over ||= {})[cls] = kind; else if (p.over) { delete p.over[cls]; if (!Object.keys(p.over).length) delete p.over; }
    if (!('ok' in p) && !p.over) delete state.pics[it.id];
  } else {
    const m = (state.map[it.set] ||= {});
    // "not set" over a guess has to be said, or the guess comes straight back
    if (kind) m[cls] = kind; else if (sets()[it.set].suggest?.[cls]) m[cls] = LEAVE_OUT; else delete m[cls];
  }
  save();
  return true;
}

/** Tapping a class (in a list or on the picture): it is lit on the picture, goes to the top of the picture's list and
 * opens its drawer of kinds. Tapping it again puts it away. (The owner, 2026-12-04.) */
function choose(i, where) {
  if (sel === i && selIn === where) sel = -1; else { sel = i; selIn = where; }
  paint();
  if (sel >= 0) document.querySelector('li.sel')?.scrollIntoView({ block: 'nearest', behavior: 'smooth' });
}

function drawer(it, cls, now, where) {
  const d = document.createElement('div');
  d.className = 'drawer';
  if (where === 'pic') {
    const f = document.createElement('div');
    f.className = 'for';
    f.innerHTML = `<button type="button" data-scope="set" class="${scope === 'set' ? 'on' : ''}">every ${esc(sets()[it.set].name)} picture</button><button type="button" data-scope="picture" class="${scope === 'picture' ? 'on' : ''}">this picture only</button>`;
    f.addEventListener('click', (e) => { const v = e.target.dataset?.scope; if (v) { scope = v; paint(); } });
    d.append(f);
  }
  const kinds = kindsNow();
  if (now && now !== LEAVE_OUT && !kinds.includes(now)) kinds.push(now);
  const add = (label, value, colour, on) => {
    const b = document.createElement('button');
    b.type = 'button';
    if (on) b.className = 'on';
    b.innerHTML = `${colour === undefined ? '' : `<i style="background:${css(colour)}"></i>`}${esc(label)}`;
    b.addEventListener('click', () => { if (setKind(it, cls, value, where === 'all' ? 'set' : scope)) sel = -1; paint(); });
    d.append(b);
  };
  for (const k of kinds) add(shown(k), k, tint(k), k === now);
  add('leave out', LEAVE_OUT, tint(LEAVE_OUT), now === LEAVE_OUT);
  add('not set', '', null, !now);
  add('+ a new kind…', '+');
  return d;
}

function row(it, i, share, where) {
  const cls = sets()[it.set].classes[i];
  const { kind, from } = kindFor(state, sets(), where === 'all' ? { id: '', set: it.set } : it, cls);
  const li = document.createElement('li');
  const tag = from === 'guess' ? '<small class="guess">guess</small>' : from === 'picture' ? '<small class="own">this picture</small>' : '';
  const head = document.createElement('div');
  head.className = 'head';
  head.innerHTML = `<i style="background:${css(tint(kind))}"></i><span>${esc(cls)}${share === null ? '' : ` <small>${share}%</small>`} ${tag}</span><b>${kind ? esc(kind === LEAVE_OUT ? 'leave out' : shown(kind)) : '<small>not set</small>'}</b>`;
  head.addEventListener('click', () => choose(i, where));
  li.append(head);
  if (sel === i && selIn === where) { li.classList.add('sel'); li.append(drawer(it, cls, kind, where)); }
  return li;
}

function paint() {
  const it = item();
  $('rows').replaceChildren(); $('all').replaceChildren();
  $('which').textContent = list.length ? `${at + 1} of ${list.length}` : '';
  if (!it) {
    pic.width = lab.width = 4; pic.height = lab.height = 1;
    $('verdict').textContent = ''; $('credit').textContent = '';
    $('note').textContent = index.items.length ? 'Nothing here. Change what is shown above.' : 'No pictures yet.';
    return;
  }
  const set = sets()[it.set];
  let unset = 0, guesses = 0;
  // the chosen class first, and listed even when it is a sliver of the picture
  const order = [...it.has].sort((a, b) => (b[0] === sel) - (a[0] === sel));
  if (sel >= 0 && selIn === 'pic' && !order.some(([i]) => i === sel)) order.unshift([sel, 0]);
  for (const [i, share] of order) {
    if (share < 0.5 && !(i === sel && selIn === 'pic')) continue;
    $('rows').append(row(it, i, share, 'pic'));
    const k = kindFor(state, sets(), it, set.classes[i]);
    if (!k.kind) unset++; else if (k.from === 'guess') guesses++;
  }
  if ($('all-wrap').open) set.classes.forEach((c, i) => { if (c) $('all').append(row(it, i, null, 'all')); });
  const ok = state.pics[it.id]?.ok;
  $('verdict').textContent = ok === 1 ? 'Approved' : ok === 0 ? 'Rejected' : '';
  $('verdict').style.color = ok === 1 ? '#4ade80' : ok === 0 ? '#f87171' : '';
  $('credit').innerHTML = `${esc(set.name)} &middot; ${esc(it.lic || set.licence)}${it.by ? ` &middot; <a href="${esc(it.by)}" target="_blank" rel="noopener">the photograph</a>` : ''} &middot; <a href="${esc(set.link)}" target="_blank" rel="noopener">source</a>`;
  $('note').textContent = [unset ? `${unset} not set: left out unless you set ${unset === 1 ? 'it' : 'them'}.` : '', guesses ? `${guesses} ${guesses === 1 ? 'is a guess' : 'are guesses'}: approving keeps ${guesses === 1 ? 'it' : 'them'} for every ${set.name} picture.` : ''].filter(Boolean).join(' ');
  draw();
}

function draw() {
  const it = item();
  if (!it || !mask || mask.id !== it.id) { lab.getContext('2d').clearRect(0, 0, lab.width, lab.height); return; }
  const set = sets()[it.set], n = mask.w * mask.h, out = new ImageData(mask.w, mask.h), a = Math.round(+$('alpha').value * 2.55);
  const cols = set.classes.map((c) => tint(kindFor(state, sets(), it, c).kind));
  for (let k = 0; k < n; k++) {
    const v = mask.v[k], c = cols[v];
    // a chosen class is lit (in its kind's colour; white while it has none) and the rest fall back
    if (sel >= 0) {
      if (v === sel) { const w = c || [255, 255, 255]; out.data[4 * k] = w[0]; out.data[4 * k + 1] = w[1]; out.data[4 * k + 2] = w[2]; out.data[4 * k + 3] = c ? 190 : 130; }
      else { out.data[4 * k + 3] = 110; }
      continue;
    }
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
  mask = null; sel = -1;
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
  if (!mask) return;
  const r = lab.getBoundingClientRect();
  const x = Math.min(mask.w - 1, Math.max(0, Math.floor((e.clientX - r.left) / r.width * mask.w))), y = Math.min(mask.h - 1, Math.max(0, Math.floor((e.clientY - r.top) / r.height * mask.h)));
  const i = mask.v[y * mask.w + x];
  if (sel === i && selIn === 'pic') return;   // a second tap on the lit class leaves it open
  choose(i, 'pic');
});
$('alpha').addEventListener('input', draw);
$('yes').addEventListener('click', () => decide(1));
$('no').addEventListener('click', () => decide(0));
$('back').addEventListener('click', () => step(-1));
$('skip').addEventListener('click', () => step(1));
$('show').addEventListener('change', () => { refill(); open(); });
$('from').addEventListener('change', () => { refill(); open(); });
$('all-wrap').addEventListener('toggle', paint);

(async () => {
  try {
    const r = await fetch('/api/scan/lessons');
    const j = r.ok ? await r.json() : null;
    if (!j) { say(r.status === 404 ? 'Sign in on the Yard AR page first.' : `Could not read the pictures (${r.status}).`); return; }
    if (j.none) { say('No pictures have been fetched yet.'); return; }
    index = j.index; state = j.state || emptyState();
    for (const [k, s] of Object.entries(index.sets)) { const o = document.createElement('option'); o.value = k; o.textContent = `${s.name} (${index.items.filter((i) => i.set === k).length})`; $('from').append(o); }
    let was = null;
    try { was = localStorage.getItem('lessons-at'); } catch { was = null; }
    refill();
    if (was) { const k = list.findIndex((i) => i.id === was); if (k >= 0) at = k; }
    say('');
    open();
  } catch { say('Could not read the pictures.'); }
})();
