/**
 * THE OWNER CORRECTS THE YARD LABELLER (core session, 2026-11-28; label-tools.js holds the rules and the file format).
 *
 * The owner: "I like your idea for correcting the naming. Build all of that. The tap an object in the image to select
 * could be useful too. Or even a content aware select tool like in Photoshop." Instead of naming Segment Anything's
 * shapes (which leave half the ground out, lump some things and cut others into boards), each photo shows the yard
 * labeller's own guess, run HERE on the phone (onnxruntime-web; the model from /api/scan/model), and the owner fixes
 * only what is wrong: a patch of one colour, an object outlined by SlimSAM (transformers.js, in
 * the browser, loaded only when that tool is first used), or a brush. Kept beside the walk as fix.json and
 * fix-NNNN.png (admin only); the teacher's prep (scan/tools/yard_distill_prep.py) reads them.
 */
import { GW, GH, IN_W, IN_H, SURE, KINDS, GROUPS, codeOf, nameOfCode, colourOfCode, regionOf, stroke, encodeFix, decodeFix } from './label-tools.js';

const LABELLER = 'yard-labeller-v6';   // v6 (2026-12-05, docs/SCAN-PLAN.md 176): the owner's public pictures in, a public shrub taught as 'a shrub or an evergreen'
const MODEL_URL = `/api/scan/model?name=${LABELLER}.onnx`;
const UNSURE = 255;

const $ = (s) => document.querySelector(s);
const walk = new URLSearchParams(location.search).get('walk');
const part = (name, init) => fetch(`/api/scan/twin?walk=${encodeURIComponent(walk)}&part=${encodeURIComponent(name)}`, { credentials: 'same-origin', ...init });
const S = {
  photos: [], p: 0, kinds: [], fix: null, sess: null, ort: null, loading: null, sam: null, states: new Map(),
  cur: null, tool: 'area', kind: 1, sel: null, picks: [], undo: [], hide: false, view: { s: 1, tx: 0, ty: 0 }, timer: 0, token: 0, dirty: new Set(),
};

async function main() {
  if (!walk) { $('#status').textContent = 'Which walk? Open this from a walk\'s twin page.'; return; }
  $('#twin-link').href = `/twin.html?walk=${encodeURIComponent(walk)}`;
  const r = await fetch(`/api/scan/twin?walk=${encodeURIComponent(walk)}`, { credentials: 'same-origin' });
  if (!r.ok) { $('#status').textContent = `Could not read the walk (${r.status}).`; return; }
  const names = (await r.json()).parts.map((x) => x.name);
  S.photos = names.filter((n) => /^key-\d{4}\.jpg$/.test(n)).sort();
  S.allPhotos = S.photos;
  // A SET OF PUBLIC PICTURES BY TOPIC (2026-12-07; scan/tools/lessons_fetch.py oitopics): its meta.json says what each
  // picture was picked for. The owner: "let me filter by fences in the public pics queue. (Same for pools and hot tubs)"
  if (names.includes('meta.json')) {
    try {
      const m = await (await part('meta.json')).json();
      if (m?.kind === 'public pictures' && m.photos) {
        S.tags = {}; const count = new Map();
        for (const [n, info] of Object.entries(m.photos)) { S.tags[n] = info.tags || []; for (const t of S.tags[n]) count.set(t, (count.get(t) || 0) + 1); }
        const sel = $('#tag');
        if (sel && count.size) {
          sel.innerHTML = `<option value="">Every picture (${S.photos.length})</option>` + [...count].sort((a, b) => b[1] - a[1]).map(([t, c]) => `<option value="${t}">${t} (${c})</option>`).join('');
          $('#tag-wrap').hidden = false;
          sel.addEventListener('change', () => {
            S.photos = sel.value ? S.allPhotos.filter((n) => (S.tags[n] || []).includes(sel.value)) : S.allPhotos;
            if (!S.photos.length) S.photos = S.allPhotos;
            $('#at').max = String(S.photos.length - 1);
            const todo = S.photos.findIndex((n) => !S.fix.photos[n]?.done);
            show(todo >= 0 ? todo : 0);
          });
        }
      }
    } catch { /* no topics: every picture, as before */ }
  }
  if (names.includes('seg.json')) { const a = $('#name-link'); $('#name-wrap').hidden = false; a.href = `/name.html?walk=${encodeURIComponent(walk)}`; }
  if (!S.photos.length) { $('#status').textContent = 'This walk kept no photos.'; return; }
  try { const f = await part('fix.json'); if (f.ok) S.fix = await f.json(); } catch { /* none yet */ }
  const k = await fetch(`/api/scan/model?name=${LABELLER}.json`, { credentials: 'same-origin' });
  if (!k.ok) { $('#status').textContent = `The labeller's kinds could not be read (${k.status}).`; return; }
  // THE KINDS are this page's own (label-tools.js KINDS, the owner's list of 2026-11-28); the labeller's kinds are
  // put onto them by name, an older kind it cannot split shown as a group ("paved (which kind?)")
  S.modelKinds = (await k.json()).kinds;
  S.modelLut = Uint8Array.from(S.modelKinds.map((n) => codeOf(n, S.modelKinds)));
  S.kinds = KINDS;
  if (!S.fix) S.fix = { v: 2, kinds: S.kinds, grid: [GW, GH], labeller: LABELLER, photos: {} };
  S.fix.labeller = LABELLER;
  $('#at').max = String(S.photos.length - 1);
  buttons(); wire();
  sam().catch((e) => { $('#obj-note').textContent = `the outliner could not be loaded (${e.message})`; });
  S.loading = labeller().catch((e) => { say(`The labeller could not be started (${e.message}). You can still draw.`); return null; });
  const firstTodo = S.photos.findIndex((n) => !S.fix.photos[n]?.done);
  await show(firstTodo >= 0 ? firstTodo : 0);
}

/* ---------- the two models, each in a worker of its own (label-worker.js) ---------- */
/** THE PAGE NEVER RUNS A MODEL ITSELF (the owner, 2026-11-29: "When going to the next pic, the entire page freezes for
 * 5-15 seconds"): each one's seconds of work are done off the page's thread, so the buttons answer meanwhile. */
function helper() {
  const w = new Worker('/label-worker.js', { type: 'module' }), wait = new Map();
  let n = 0, dead = null;
  const fail = (msg) => { dead = msg; for (const [, p] of wait) p[1](new Error(msg)); wait.clear(); };
  w.onmessage = ({ data }) => { const p = wait.get(data.id); if (!p) return; wait.delete(data.id); if (data.error) p[1](new Error(data.error)); else p[0](data); };
  w.onerror = (e) => { e.preventDefault?.(); fail(e.message || 'the worker failed'); };
  const ask = (msg, tr = []) => new Promise((res, rej) => { if (dead) { rej(new Error(dead)); return; } const id = ++n; wait.set(id, [res, rej]); w.postMessage({ ...msg, id }, tr); });
  ask.post = (msg) => w.postMessage(msg);
  return ask;
}
// TWO OUTLINERS, TURN ABOUT (2026-12-04; the owner: "it would freeze up the page while it loaded, pre loading the next
// picture helped, but it still could've been better"). A worker does one job at a time, and a photo's look takes it
// 5-15 s on a phone: with one outliner, a tap on THIS photo waited behind the NEXT photo's look being made ahead.
// Even photos use one worker and odd photos the other, so the next photo's look never stands in a tap's way.
const LW = helper(), SWS = [helper(), helper()];
const sideOf = (name) => Math.max(0, S.photos.indexOf(name)) & 1;
S.emb = new Map();

/* ---------- the yard labeller, on the phone ---------- */
async function labeller() {
  say('Starting the labeller on this phone (about 15 MB the first time)…');
  await LW({ op: 'load', model: MODEL_URL });
  say('');
  return true;
}
async function guess(bitmap) {
  if (!(await S.loading)) return null;
  const c = document.createElement('canvas'); c.width = IN_W; c.height = IN_H;
  const g = c.getContext('2d', { willReadFrequently: true }); g.imageSmoothingQuality = 'high'; g.drawImage(bitmap, 0, 0, IN_W, IN_H);
  const rgba = g.getImageData(0, 0, IN_W, IN_H).data.buffer, lut = S.modelLut.slice().buffer;
  const r = await LW({ op: 'guess', model: MODEL_URL, rgba, lut }, [rgba, lut]);
  return { code: r.code, sure: r.sure };
}

/* ---------- SlimSAM, for "tap an object" ---------- */
function sam(side = 0) {
  S.sam ||= [null, null];
  if (!S.sam[side]) {
    if (!S.sam[1 - side]) $('#obj-note').textContent = 'loading the outliner (about 10 MB, once)…';
    S.sam[side] = SWS[side]({ op: 'sam' }).then(() => { if (/loading the outliner/.test($('#obj-note').textContent)) $('#obj-note').textContent = ''; return true; });
    S.sam[side].catch(() => { S.sam[side] = null; });
  }
  return S.sam[side];
}
/**
 * A PHOTO'S LOOK FOR THE OUTLINER, MADE BEFORE IT IS ASKED (the owner, 2026-11-28: "automatically load sam for the next
 * photo in the queue and when arriving on a photo right away if sam isn't already loaded... I've been using the object
 * tap on every photo"): the outliner is loaded when the page opens, each photo's look is made on arrival, and the next
 * photo's (with its guess) while the owner works on this one. The last few are kept.
 */
function embedOf(st) {
  if (!S.emb.has(st.name)) {
    const side = sideOf(st.name), pr = sam(side).then(() => SWS[side]({ op: 'embed', name: st.name, blob: st.blob }));
    pr.catch(() => S.emb.delete(st.name));
    S.emb.set(st.name, pr);
    for (const k of [...S.emb.keys()]) if (S.emb.size > 3 && k !== st.name && k !== S.cur?.name) { S.emb.delete(k); SWS[sideOf(k)].post({ op: 'drop', name: k }); }
  }
  return S.emb.get(st.name);
}
/** The object at one tap (fx, fy: 0-1 across the photo) -> its outline on the label grid. */
async function samMask(q) {
  const cur = S.cur, side = sideOf(cur.name);
  await sam(side);
  let ready = false; const look = embedOf(cur).then((v) => { ready = true; return v; });
  await Promise.resolve();
  if (!ready) $('#obj-note').textContent = 'looking at this photo…';
  await look;
  const r = await SWS[side]({ op: 'mask', name: cur.name, blob: cur.blob, x: q.x, y: q.y });
  $('#obj-note').textContent = `the outliner is ${Math.min(100, Math.round(100 * r.iou))}% sure of it`;
  return r.mask;
}

/* ---------- a photo ---------- */
const numberOf = (name) => name.match(/\d{4}/)[0];
async function show(p) {
  flush();                                 // saved behind the page: going on never waits for the phone's connection
  S.p = p = Math.max(0, Math.min(S.photos.length - 1, p));
  const mine = ++S.token, name = S.photos[p];
  $('#at').value = String(p);
  $('#which').textContent = `photo ${p + 1} of ${S.photos.length}${S.fix.photos[name]?.done ? ', done' : ''}`;
  S.sel = null; S.picks = []; S.poly = []; S.undo = []; S.view = { s: 1, tx: 0, ty: 0 };
  const st = await loadState(name);
  if (mine !== S.token) return;
  S.cur = st;
  const cv = $('#pic'); cv.width = st.bitmap.width; cv.height = st.bitmap.height; cv.getContext('2d').drawImage(st.bitmap, 0, 0);
  const lab = $('#lab'); lab.width = GW; lab.height = GH;
  fit();
  draw(); tally();
  embedOf(st).catch((e) => { $('#obj-note').textContent = `the outliner could not look at this photo (${e.message})`; });
  if (!st.guess) {
    say('The labeller is looking at this photo…');
    st.guess = await guessOf_(st).catch((e) => { say(`The labeller failed on this photo (${e.message}).`); return null; });
    if (mine === S.token) { say(''); draw(); }
  }
  // the next photo, ready before it is wanted: its picture, its guess, its look for the outliner
  if (p + 1 < S.photos.length) loadState(S.photos[p + 1]).then((nx) => { if (S.cur === st) { guessOf_(nx).then((g) => { nx.guess = nx.guess || g; }).catch(() => {}); embedOf(nx).catch(() => {}); } }).catch(() => {});
}
/** A photo's guess, made once (the same promise for whoever asks). */
function guessOf_(st) {
  if (!st.guessing) st.guessing = guess(st.bitmap).then((g) => { if (!g) st.guessing = null; return g; }, (e) => { st.guessing = null; throw e; });
  return st.guessing;
}
/** A photo's picture, colours and saved corrections, read once and kept (the last dozen). */
async function loadState(name) {
  let st = S.states.get(name);
  if (!st) {
    const blob = await part(name).then((r) => r.blob()), bitmap = await createImageBitmap(blob);
    const c = document.createElement('canvas'); c.width = GW; c.height = GH;
    const g = c.getContext('2d', { willReadFrequently: true }); g.imageSmoothingQuality = 'high'; g.drawImage(bitmap, 0, 0, GW, GH);
    const px = g.getImageData(0, 0, GW, GH).data, rgb = new Uint8Array(GW * GH * 3);
    for (let i = 0; i < GW * GH; i++) { rgb[i * 3] = px[i * 4]; rgb[i * 3 + 1] = px[i * 4 + 1]; rgb[i * 3 + 2] = px[i * 4 + 2]; }
    st = { name, blob, bitmap, rgb, paint: new Uint8Array(GW * GH), kept: new Uint8Array(GW * GH), guess: null, done: !!S.fix.photos[name]?.done };
    if (S.fix.photos[name]) {
      try {
        const f = await part(`fix-${numberOf(name)}.png`);
        if (f.ok) {
          const im = await createImageBitmap(await f.blob()), fc = document.createElement('canvas'); fc.width = GW; fc.height = GH;
          const fg = fc.getContext('2d', { willReadFrequently: true }); fg.drawImage(im, 0, 0);
          const d = decodeFix(fg.getImageData(0, 0, GW, GH).data), lut = kindsLut();
          for (let i = 0; i < GW * GH; i++) { st.paint[i] = d.paint[i] === UNSURE ? UNSURE : lut[d.paint[i]]; st.kept[i] = lut[d.kept[i]]; }
        }
      } catch { /* drawn again */ }
    }
    S.states.set(name, st);
    if (S.states.size > 12) for (const [k, v] of S.states) { if (k !== name && k !== S.cur?.name && !S.dirty.has(k)) { v.bitmap.close?.(); S.states.delete(k); break; } }
  }
  return st;
}
/** fix.json's codes (as they were saved) -> this page's (by name: an older "paving" or "tree" a group, stairs none);
 * a group's code stays. */
function kindsLut() {
  const lut = new Uint8Array(256), from = S.fix.kinds || S.kinds;
  for (let i = 0; i < from.length; i++) lut[i + 1] = codeOf(from[i], from);
  for (const g of Object.keys(GROUPS)) lut[g] = Number(g);
  return lut;
}
/** What is shown at each cell: the owner's drawing, else what they accepted before, else the guess. -> { code, sure } code: kind + 1, UNSURE, or 0 */
function shown(st, i) {
  if (st.paint[i]) return { code: st.paint[i], own: true };
  if (st.kept[i]) return { code: st.kept[i], own: false, sure: 1 };
  if (st.guess) return { code: st.guess.code[i], own: false, sure: st.guess.sure[i] };
  return { code: 0, own: false, sure: 0 };
}
/** The guess as the file wants it: what was accepted before counts as sure. */
function baseGuess(st) {
  if (!st.guess && !st.kept.some((v) => v)) return null;
  const code = new Uint8Array(GW * GH), sure = new Float32Array(GW * GH);
  for (let i = 0; i < GW * GH; i++) {
    if (st.kept[i]) { code[i] = st.kept[i]; sure[i] = 1; } else if (st.guess) { code[i] = st.guess.code[i]; sure[i] = st.guess.sure[i]; }
  }
  return { code, sure };
}

function draw() {
  const st = S.cur, g = $('#lab').getContext('2d'), img = g.createImageData(GW, GH), o = img.data;
  if (!S.hide) {
    const cols = new Map();
    for (let y = 0; y < GH; y++) for (let x = 0; x < GW; x++) {
      const i = y * GW + x, s = shown(st, i), k = i * 4;
      if (S.sel && S.sel[i]) { o[k] = 240; o[k + 1] = 70; o[k + 2] = 230; o[k + 3] = 150; continue; }
      // UNSURE: cleared, the photo alone (the owner, 2026-11-28: "Make it so the unsure button clears the shapes completely")
      if (s.code === UNSURE) continue;
      if (!s.code) continue;
      if (!cols.has(s.code)) cols.set(s.code, colourOfCode(s.code));
      const c = cols.get(s.code);
      const edge = (x + 1 < GW && shown(st, i + 1).code !== s.code) || (y + 1 < GH && shown(st, i + GW).code !== s.code);
      // the owner's own: solid; a sure guess: lighter; an unsure guess: striped (never taught unless given a kind)
      const a = edge ? 230 : s.own ? 140 : s.sure >= SURE ? 90 : ((x + y) % 4 < 2 ? 110 : 0);
      o[k] = c[0]; o[k + 1] = c[1]; o[k + 2] = c[2]; o[k + 3] = a;
    }
  }
  g.putImageData(img, 0, 0);
  names();
  drawShape();
}
/**
 * EACH AREA'S NAME WRITTEN IN IT (the owner, 2026-11-28: "Could you print the name given to an area on the page in a
 * shape like it is with the other label page?"): every patch of one kind of 120 cells or more gets its kind's name at
 * its deepest point (the cell farthest from its edge), white where the owner drew it, pale where it is the labeller's
 * guess, with "?" where the guess is unsure. Drawn a moment after the last change, so a brush stroke stays smooth.
 */
let namesTimer = 0;
function names() { clearTimeout(namesTimer); namesTimer = setTimeout(writeNames, 120); }
function writeNames() {
  const st = S.cur, cv = $('#txt');
  if (!st) return;
  drawShape();
  // drawn sharp at the zoom, and as big on the screen whatever the zoom
  const dpr = window.devicePixelRatio || 1, zs = S.view.s, f = dpr * Math.min(zs, 3);
  cv.width = Math.max(1, Math.round(cv.offsetWidth * f)); cv.height = Math.max(1, Math.round(cv.offsetHeight * f));
  const g = cv.getContext('2d');
  g.clearRect(0, 0, cv.width, cv.height);
  if (S.hide) return;
  const n = GW * GH, code = new Uint16Array(n), own = new Uint8Array(n), unsure = new Uint8Array(n);
  for (let i = 0; i < n; i++) { const s = shown(st, i); code[i] = s.code; own[i] = s.own ? 1 : 0; unsure[i] = !s.own && s.sure < SURE ? 1 : 0; }
  // distance to the patch's edge (two passes, 1 straight and 1.4 across)
  const d = new Float32Array(n);
  for (let y = 0; y < GH; y++) for (let x = 0; x < GW; x++) {
    const i = y * GW + x, c = code[i];
    d[i] = (x === 0 || y === 0 || x === GW - 1 || y === GH - 1 || code[i - 1] !== c || code[i + 1] !== c || code[i - GW] !== c || code[i + GW] !== c) ? 0 : 1e9;
  }
  for (let y = 1; y < GH; y++) for (let x = 1; x < GW - 1; x++) { const i = y * GW + x; if (d[i]) d[i] = Math.min(d[i], d[i - 1] + 1, d[i - GW] + 1, d[i - GW - 1] + 1.4, d[i - GW + 1] + 1.4); }
  for (let y = GH - 2; y >= 0; y--) for (let x = GW - 2; x > 0; x--) { const i = y * GW + x; if (d[i]) d[i] = Math.min(d[i], d[i + 1] + 1, d[i + GW] + 1, d[i + GW + 1] + 1.4, d[i + GW - 1] + 1.4); }
  // the patches, and each one's deepest cell
  const seen = new Uint8Array(n), st_ = [];
  g.font = `600 ${Math.round((13 * f) / zs)}px system-ui, sans-serif`; g.textAlign = 'center'; g.textBaseline = 'middle'; g.lineJoin = 'round'; g.lineWidth = (3.5 * f) / zs; g.strokeStyle = 'rgba(0,0,0,.85)';
  for (let i0 = 0; i0 < n; i0++) {
    if (seen[i0] || !code[i0] || code[i0] === UNSURE) continue;
    const c = code[i0]; let size = 0, best = i0, mine = 0, unsureN = 0;
    seen[i0] = 1; st_.push(i0);
    while (st_.length) {
      const i = st_.pop(), x = i % GW; size++; mine += own[i]; unsureN += unsure[i];
      if (d[i] > d[best]) best = i;
      if (x + 1 < GW && !seen[i + 1] && code[i + 1] === c) { seen[i + 1] = 1; st_.push(i + 1); }
      if (x > 0 && !seen[i - 1] && code[i - 1] === c) { seen[i - 1] = 1; st_.push(i - 1); }
      if (i + GW < n && !seen[i + GW] && code[i + GW] === c) { seen[i + GW] = 1; st_.push(i + GW); }
      if (i - GW >= 0 && !seen[i - GW] && code[i - GW] === c) { seen[i - GW] = 1; st_.push(i - GW); }
    }
    if (size < 120 || d[best] < 2) continue;
    const label = (c === UNSURE ? 'unsure' : nameOfCode(c)) + (!mine && unsureN * 2 > size ? '?' : '');
    const px = ((best % GW) + 0.5) / GW * cv.width, py = (Math.floor(best / GW) + 0.5) / GH * cv.height;
    g.strokeText(label, px, py); g.fillStyle = mine * 2 > size ? '#ffffff' : '#dbeafe'; g.fillText(label, px, py);
  }
}
/** The photo as tall as about three fifths of the screen (the tools stay in reach below it), times the zoom. */
function fit() {
  const st = S.cur; if (!st) return;
  const full = $('main').clientWidth - 20, w = Math.min(full, (0.62 * innerHeight * st.bitmap.width) / st.bitmap.height);
  $('#wrap').style.width = `${Math.round(w)}px`; $('#wrap').style.margin = '0 auto';
  view();
}
/** THE ZOOM AND PAN (the owner, 2026-11-28: "make the image able to be zoomed with pinch, and the pinch doesn't count
 * as a touch (especially for the brush). And two fingers to pan in brush, or just 1 finger to pan for other tools"):
 * the photo scaled and moved inside its frame, never past its own edges. */
function view() {
  const v = S.view, st = $('#stage'), W = st.offsetWidth, H = st.offsetHeight;
  v.s = Math.max(1, Math.min(8, v.s));
  v.tx = Math.min(0, Math.max(W - W * v.s, v.tx)); v.ty = Math.min(0, Math.max(H - H * v.s, v.ty));
  st.style.transform = `translate(${v.tx}px, ${v.ty}px) scale(${v.s})`;
  $('#zoom').disabled = v.s === 1;
  names();
}
function tally() {
  const ph = S.fix.photos, done = Object.values(ph).filter((x) => x.done).length, drawn = Object.values(ph).reduce((a, x) => a + (x.drawn || 0), 0);
  $('#status').textContent = `${done} of ${S.photos.length} photos done; ${drawn.toLocaleString()} cells drawn by you.`;
}
const say = (t) => { $('#say').textContent = t; };

/* ---------- changes ---------- */
function apply(code) {
  const st = S.cur;
  if (S.sel) {
    S.undo.push(st.paint.slice());
    for (let i = 0; i < GW * GH; i++) if (S.sel[i]) st.paint[i] = code;
    S.sel = null; S.picks = []; S.poly = []; $('#obj-note').textContent = '';
    changed();
  }
  if (code !== 0 && code !== UNSURE) S.kind = code;
  S.brushCode = code;
  if (S.tool === 'brush') say(`Painting: ${code === UNSURE ? 'unsure' : code ? nameOfCode(code) : 'back to the guess'}. Tap a kind below to change it.`);
  buttons(); draw();
}
function changed() {
  const st = S.cur;
  S.dirty.add(st.name);
  clearTimeout(S.timer); S.timer = setTimeout(flush, 2500);
  $('#saved').textContent = 'not saved yet';
  void st;
}
/** One save at a time; asked again while one is going, it goes again after it. */
function flush() {
  clearTimeout(S.timer);
  if (S.flushing) { S.flushAgain = true; return S.flushing; }
  S.flushing = flush_().finally(() => { S.flushing = null; if (S.flushAgain) { S.flushAgain = false; flush(); } });
  return S.flushing;
}
async function flush_() {
  if (!S.dirty.size && !S.fixDirty) return;
  $('#saved').textContent = 'saving…';
  let name = null;
  try {
    for (name of [...S.dirty]) {
      const st = S.states.get(name);
      S.dirty.delete(name);                // a change made while this one is sent marks it again
      if (!st) continue;
      const { rgba, tally: t } = encodeFix(st.paint, baseGuess(st), st.done);
      const c = document.createElement('canvas'); c.width = GW; c.height = GH;
      c.getContext('2d').putImageData(new ImageData(rgba, GW, GH), 0, 0);
      const blob = await new Promise((res) => c.toBlob(res, 'image/png'));
      const r = await part(`fix-${numberOf(name)}.png`, { method: 'PUT', body: blob });
      if (!r.ok) throw new Error(String(r.status));
      S.fix.photos[name] = { done: st.done, at: new Date().toISOString(), ...t };
      S.fixDirty = true;
    }
    name = null;
    S.fix.kinds = S.kinds; S.fix.v = 2; S.fix.at = new Date().toISOString();
    const r = await part('fix.json', { method: 'PUT', body: JSON.stringify(S.fix) });
    if (!r.ok) throw new Error(String(r.status));
    S.fixDirty = false;
    $('#saved').textContent = S.dirty.size ? 'not saved yet' : 'saved'; tally();
  } catch (e) {
    if (name) S.dirty.add(name);
    $('#saved').textContent = `NOT saved (${e.message}); it will be tried again`; clearTimeout(S.timer); S.timer = setTimeout(flush, 8000);
  }
}

/* ---------- the controls ---------- */
function buttons() {
  const box = $('#kinds'); box.innerHTML = '';
  const add = (label, code, colour) => {
    const b = document.createElement('button'); b.type = 'button'; b.className = 'kind' + (S.tool === 'brush' && S.brushCode === code ? ' on' : '');
    b.innerHTML = `<i style="background:${colour}"></i>`; b.append(label);
    b.addEventListener('click', () => apply(code)); box.append(b);
  };
  S.kinds.forEach((k, i) => { const c = colourOfCode(i + 1); add(nameOfCode(i + 1), i + 1, `rgb(${c[0]},${c[1]},${c[2]})`); });
  add('unsure: clear it (not taught)', UNSURE, 'transparent');
  add('the guess (take my painting off)', 0, 'transparent');
}
function cellOf(e) {
  const r = $('#lab').getBoundingClientRect();
  return { x: Math.max(0, Math.min(GW - 1, Math.floor(((e.clientX - r.left) / r.width) * GW))), y: Math.max(0, Math.min(GH - 1, Math.floor(((e.clientY - r.top) / r.height) * GH))), fx: (e.clientX - r.left) / r.width, fy: (e.clientY - r.top) / r.height };
}
function describe(x, y) {
  const s = shown(S.cur, y * GW + x);
  if (s.code === UNSURE) return 'Here: marked unsure by you.';
  if (!s.code) return 'Here: no guess yet.';
  return `Here: ${nameOfCode(s.code)}${s.own ? ', drawn by you' : s.sure >= SURE ? `, the labeller's guess (${Math.round(100 * s.sure)}% sure)` : `, the labeller's guess but unsure (${Math.round(100 * s.sure)}%)`}.`;
}
/* ---------- the shape tool ---------- */
/**
 * A SHAPE DRAWN CORNER BY CORNER (the owner, 2026-12-07: "a shape tool to draw the window shapes more easily. So tap to
 * add corners, tap an existing corner to remove it, and then a checkmark to indicate that it's done (or it's done when
 * the label is added. Don't restrict the shape tool to only windows)"). The corners are kept as places on the photo
 * (0-1 across and down), so they stay put under a zoom. Three or more make a selection like any other tool's: a kind
 * tapped names it. The check mark closes this shape and lets another be begun, both still selected.
 */
function polyMask(poly) {
  const m = new Uint8Array(GW * GH);
  if (poly.length < 3) return m;
  let x0 = 1, x1 = 0, y0 = 1, y1 = 0;
  for (const p of poly) { x0 = Math.min(x0, p.fx); x1 = Math.max(x1, p.fx); y0 = Math.min(y0, p.fy); y1 = Math.max(y1, p.fy); }
  for (let y = Math.max(0, Math.floor(y0 * GH)); y <= Math.min(GH - 1, Math.ceil(y1 * GH)); y++) for (let x = Math.max(0, Math.floor(x0 * GW)); x <= Math.min(GW - 1, Math.ceil(x1 * GW)); x++) {
    const px = (x + 0.5) / GW, py = (y + 0.5) / GH; let inside = false;
    for (let a = 0, b = poly.length - 1; a < poly.length; b = a++) {
      const A = poly[a], B = poly[b];
      if ((A.fy > py) !== (B.fy > py) && px < ((B.fx - A.fx) * (py - A.fy)) / (B.fy - A.fy) + A.fx) inside = !inside;
    }
    if (inside) m[y * GW + x] = 1;
  }
  return m;
}
/** What is selected: every pick, and the shape being drawn once it has three corners. */
function rebuildSel() {
  const parts = [...S.picks]; if ((S.poly || []).length >= 3) parts.push(polyMask(S.poly));
  S.sel = null;
  if (parts.length) { S.sel = new Uint8Array(GW * GH); for (const m of parts) for (let k = 0; k < m.length; k++) if (m[k]) S.sel[k] = 1; }
}
function shapeTap(e, fx, fy) {
  S.poly ||= [];
  const r = $('#lab').getBoundingClientRect();
  const hit = S.poly.findIndex((p) => Math.hypot(r.left + p.fx * r.width - e.clientX, r.top + p.fy * r.height - e.clientY) <= 22);
  if (hit >= 0) S.poly.splice(hit, 1); else S.poly.push({ fx, fy });
  rebuildSel();
  const n = S.poly.length;
  say(hit >= 0 ? `Corner taken away: ${n} left.` : n < 3 ? `${n} corner${n === 1 ? '' : 's'}: tap the next (three make a shape). Tap a corner again to take it away.` : `${n} corners. Tap a kind below to name the shape, tap ✓ to close it and draw another, or tap on for more corners.`);
  draw();
}
function shapeDone() {
  if ((S.poly || []).length >= 3) { S.picks.push(polyMask(S.poly)); S.poly = []; rebuildSel(); say('Shape closed. Tap a kind below to name it, or draw another shape first.'); draw(); } else say('A shape needs three corners.');
}
/** The shape being drawn, over the photo: its outline and its corners, as big on the screen whatever the zoom. */
function drawShape() {
  const cv = $('#shape'); if (!cv) return;
  const dpr = window.devicePixelRatio || 1, zs = S.view.s, f = dpr * Math.min(zs, 3);
  cv.width = Math.max(1, Math.round(cv.offsetWidth * f)); cv.height = Math.max(1, Math.round(cv.offsetHeight * f));
  const g = cv.getContext('2d'), P = S.poly || [];
  g.clearRect(0, 0, cv.width, cv.height);
  if (!P.length || S.tool !== 'shape') return;
  g.lineWidth = (2.5 * f) / zs; g.strokeStyle = '#f0abfc'; g.lineJoin = 'round';
  g.beginPath(); P.forEach((p, k) => (k ? g.lineTo(p.fx * cv.width, p.fy * cv.height) : g.moveTo(p.fx * cv.width, p.fy * cv.height)));
  if (P.length >= 3) g.closePath();
  g.stroke();
  for (const p of P) { g.beginPath(); g.arc(p.fx * cv.width, p.fy * cv.height, (6 * f) / zs, 0, 6.2832); g.fillStyle = '#fff'; g.fill(); g.lineWidth = (2 * f) / zs; g.strokeStyle = '#a21caf'; g.stroke(); }
}
/** A tap with a selecting tool: what is already selected there is let go; else the patch, or the object, is added. */
async function tap(e) {
  if (!S.cur || S.tool === 'brush') return;
  const { x, y, fx, fy } = cellOf(e), i = y * GW + x;
  if (S.tool === 'shape') { shapeTap(e, fx, fy); return; }
  const hit = S.picks.findIndex((m) => m[i]);
  if (hit >= 0) S.picks.splice(hit, 1);
  else if (S.tool === 'area') {
    const codes = new Uint16Array(GW * GH); for (let k = 0; k < GW * GH; k++) codes[k] = shown(S.cur, k).code;
    S.picks.push(regionOf(codes, x, y));
  } else if (S.tool === 'object') {
    try { S.picks.push(await samMask({ x: fx, y: fy })); } catch (err) { $('#obj-note').textContent = `the outliner failed (${err.message})`; }
  }
  rebuildSel();
  say(hit >= 0 ? `Let go.${S.sel ? ' The rest is still selected.' : ''}` : `${describe(x, y)} ${S.sel ? 'Selected (pink): tap a kind below, or tap it again to let it go.' : ''}`);
  draw();
}
/** The fingers on the photo: one finger paints with the brush, else pans (and a still one taps); two fingers pinch and
 * pan, and a stroke the first finger had begun is taken back (a pinch never paints). */
function gestures() {
  const wrap = $('#wrap'), P = new Map();
  let stroke_ = false, last = null, multi = false, moved = false, pan = null, pinch = null;
  const centre = () => { const a = [...P.values()]; return { x: (a[0].x + a[1].x) / 2, y: (a[0].y + a[1].y) / 2, d: Math.hypot(a[0].x - a[1].x, a[0].y - a[1].y) }; };
  const origin = () => { const r = wrap.getBoundingClientRect(); return { x: r.left + wrap.clientLeft, y: r.top + wrap.clientTop }; };
  wrap.addEventListener('pointerdown', (e) => {
    if (!S.cur) return;
    e.preventDefault(); wrap.setPointerCapture(e.pointerId);
    P.set(e.pointerId, { x: e.clientX, y: e.clientY });
    if (P.size === 1) {
      multi = false; moved = false; pan = null;
      if (S.tool === 'brush') { S.undo.push(S.cur.paint.slice()); stroke_ = true; last = cellOf(e); paintAt(last, last); }
      else pan = { x: e.clientX, y: e.clientY, tx: S.view.tx, ty: S.view.ty };
    } else if (P.size === 2) {
      multi = true;
      if (stroke_) { S.cur.paint = S.undo.pop(); stroke_ = false; last = null; draw(); }
      const c = centre(), o = origin(), v = S.view;
      pinch = { d: c.d, s: v.s, px: (c.x - o.x - v.tx) / v.s, py: (c.y - o.y - v.ty) / v.s };
    }
  });
  wrap.addEventListener('pointermove', (e) => {
    if (!P.has(e.pointerId)) return;
    P.set(e.pointerId, { x: e.clientX, y: e.clientY });
    if (P.size >= 2 && pinch) {
      const c = centre(), o = origin(), v = S.view;
      v.s = Math.max(1, Math.min(8, (pinch.s * c.d) / Math.max(1, pinch.d)));
      v.tx = c.x - o.x - pinch.px * v.s; v.ty = c.y - o.y - pinch.py * v.s;
      view();
    } else if (P.size === 1 && stroke_) { const c = cellOf(e); paintAt(last, c); last = c; }
    else if (P.size === 1 && pan) {
      if (Math.hypot(e.clientX - pan.x, e.clientY - pan.y) > 8) moved = true;
      if (moved) { S.view.tx = pan.tx + e.clientX - pan.x; S.view.ty = pan.ty + e.clientY - pan.y; view(); }
    }
  });
  const up = (e) => {
    if (!P.has(e.pointerId)) return;
    P.delete(e.pointerId);
    if (P.size === 1) {      // one finger left after a pinch: it pans with the tapping tools, does nothing with the brush
      pinch = null;
      const q = [...P.values()][0];
      pan = S.tool === 'brush' ? null : { x: q.x, y: q.y, tx: S.view.tx, ty: S.view.ty }; moved = true;
    }
    if (P.size) return;
    pinch = null;
    if (stroke_) { stroke_ = false; last = null; changed(); }
    else if (!multi && !moved && e.type === 'pointerup' && S.tool !== 'brush') tap(e);
    pan = null;
  };
  wrap.addEventListener('pointerup', up); wrap.addEventListener('pointercancel', up);
  // a mouse's wheel zooms about the pointer (a computer)
  wrap.addEventListener('wheel', (e) => {
    e.preventDefault();
    const o = origin(), v = S.view, px = (e.clientX - o.x - v.tx) / v.s, py = (e.clientY - o.y - v.ty) / v.s;
    v.s = Math.max(1, Math.min(8, v.s * Math.exp(-e.deltaY / 400)));
    v.tx = e.clientX - o.x - px * v.s; v.ty = e.clientY - o.y - py * v.s; view();
  }, { passive: false });
}
function wire() {
  $('#prev').addEventListener('click', () => show(S.p - 1)); $('#next').addEventListener('click', () => show(S.p + 1));
  $('#at').addEventListener('change', (e) => show(Number(e.target.value)));
  gestures();
  for (const b of document.querySelectorAll('#tools button')) b.addEventListener('click', () => {
    S.tool = b.dataset.tool; S.sel = null; S.picks = []; S.poly = [];
    $('#opt-shape').hidden = S.tool !== 'shape';
    if (S.tool === 'shape') say('Tap the corners of the shape, one by one. Tap a corner again to take it away.');
    for (const x of document.querySelectorAll('#tools button')) x.classList.toggle('on', x === b);
    $('#opt-brush').hidden = S.tool !== 'brush';
    if (S.tool === 'brush' && S.brushCode == null) S.brushCode = S.kind;
    say(S.tool === 'brush' ? `Painting: ${S.brushCode === UNSURE ? 'unsure' : S.brushCode ? nameOfCode(S.brushCode) : 'back to the guess'}. Tap a kind below to change it.` : '');
    buttons(); draw();
  });
  // CLEAR EVERYTHING (the owner, 2026-11-28: "a button that just clears all existing shapes... I'm clearing most of them on
  // every pic anyways"): the whole photo unsure (the bare photo, nothing taught) until given kinds
  $('#wipe').addEventListener('click', () => { if (!S.cur) return; S.undo.push(S.cur.paint.slice()); S.cur.paint.fill(UNSURE); S.sel = null; S.picks = []; changed(); draw(); say('Cleared: now give kinds to what you can tell (it is never taught where you give none).'); });
  $('#shape-done').addEventListener('click', shapeDone);
  $('#shape-back').addEventListener('click', () => { if ((S.poly || []).length) { S.poly.pop(); rebuildSel(); draw(); } });
  $('#clear').addEventListener('click', () => { S.poly = []; S.sel = null; S.picks = []; $('#obj-note').textContent = ''; draw(); });
  $('#undo').addEventListener('click', () => { const u = S.undo.pop(); if (u) { S.cur.paint = u; changed(); draw(); } });
  $('#hide').addEventListener('click', () => { S.hide = !S.hide; $('#hide').textContent = S.hide ? 'Show the labels' : 'Hide the labels'; draw(); });
  $('#zoom').addEventListener('click', () => { S.view = { s: 1, tx: 0, ty: 0 }; view(); });
  $('#done').addEventListener('click', async () => {
    if (!S.cur) return;
    if (!S.cur.guess && !S.cur.kept.some((v) => v)) { say('The labeller has not guessed this photo yet: wait a moment.'); return; }
    S.cur.done = true; S.dirty.add(S.cur.name);
    S.fix.photos[S.cur.name] = { ...(S.fix.photos[S.cur.name] || {}), done: true };   // so "next to do" skips it before it is saved
    show(S.p + 1);
  });
  $('#todo').addEventListener('click', () => {
    for (let k = 1; k <= S.photos.length; k++) { const q = (S.p + k) % S.photos.length; if (!S.fix.photos[S.photos[q]]?.done) { show(q); return; } }
    say('Every photo is done.');
  });
  window.addEventListener('resize', fit);
  window.addEventListener('beforeunload', (e) => { if (S.dirty.size || S.flushing) { flush(); e.preventDefault(); e.returnValue = ''; } });
}
function paintAt(a, b) {
  const m = new Uint8Array(GW * GH); stroke(m, a.x, a.y, b.x, b.y, Number($('#size').value));
  const code = S.brushCode ?? S.kind;
  for (let i = 0; i < m.length; i++) if (m[i]) S.cur.paint[i] = code;
  draw();
}

main().catch((e) => { $('#status').textContent = `Could not read the walk: ${e.message}`; });
