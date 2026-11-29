/**
 * THE OWNER CORRECTS THE YARD LABELLER (core session, 2026-11-28; label-tools.js holds the rules and the file format).
 *
 * The owner: "I like your idea for correcting the naming. Build all of that. The tap an object in the image to select
 * could be useful too. Or even a content aware select tool like in Photoshop." Instead of naming Segment Anything's
 * shapes (which leave half the ground out, lump some things and cut others into boards), each photo shows the yard
 * labeller's own guess, run HERE on the phone (onnxruntime-web; the model from /api/scan/model), and the owner fixes
 * only what is wrong: a patch of one colour, a magic wand by colour, an object outlined by SlimSAM (transformers.js, in
 * the browser, loaded only when that tool is first used), or a brush. Kept beside the walk as fix.json and
 * fix-NNNN.png (admin only); the teacher's prep (scan/tools/yard_distill_prep.py) reads them.
 */
import { GW, GH, IN_W, IN_H, SURE, KINDS, GROUPS, codeOf, nameOfCode, colourOfCode, toInput, guessOf, regionOf, wandOf, stroke, maskToGrid, encodeFix, decodeFix } from './label-tools.js';

const LABELLER = 'yard-labeller-v2';
const ORT = 'https://cdn.jsdelivr.net/npm/onnxruntime-web@1.20.1/dist/';
const HF = 'https://cdn.jsdelivr.net/npm/@huggingface/transformers@3.1.2/dist/transformers.min.js';
const SAM_MODEL = 'Xenova/slimsam-77-uniform';
const UNSURE = 255;

const $ = (s) => document.querySelector(s);
const walk = new URLSearchParams(location.search).get('walk');
const part = (name, init) => fetch(`/api/scan/twin?walk=${encodeURIComponent(walk)}&part=${encodeURIComponent(name)}`, { credentials: 'same-origin', ...init });
const S = {
  photos: [], p: 0, kinds: [], fix: null, sess: null, ort: null, loading: null, sam: null, states: new Map(),
  cur: null, tool: 'area', kind: 1, sel: null, points: [], cut: false, undo: [], hide: false, zoom: 1, timer: 0, token: 0, dirty: new Set(),
};

async function main() {
  if (!walk) { $('#status').textContent = 'Which walk? Open this from a walk\'s twin page.'; return; }
  $('#twin-link').href = `/twin.html?walk=${encodeURIComponent(walk)}`;
  const r = await fetch(`/api/scan/twin?walk=${encodeURIComponent(walk)}`, { credentials: 'same-origin' });
  if (!r.ok) { $('#status').textContent = `Could not read the walk (${r.status}).`; return; }
  const names = (await r.json()).parts.map((x) => x.name);
  S.photos = names.filter((n) => /^key-\d{4}\.jpg$/.test(n)).sort();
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
  S.loading = labeller().catch((e) => { say(`The labeller could not be started (${e.message}). You can still draw.`); return null; });
  const firstTodo = S.photos.findIndex((n) => !S.fix.photos[n]?.done);
  await show(firstTodo >= 0 ? firstTodo : 0);
}

/* ---------- the yard labeller, on the phone ---------- */
async function labeller() {
  say('Starting the labeller on this phone (about 15 MB the first time)…');
  const ort = await import(`${ORT}ort.wasm.min.mjs`);
  ort.env.wasm.wasmPaths = ORT;
  const m = await fetch(`/api/scan/model?name=${LABELLER}.onnx`, { credentials: 'same-origin' });
  if (!m.ok) throw new Error(`the model: ${m.status}`);
  S.sess = await ort.InferenceSession.create(await m.arrayBuffer(), { executionProviders: ['wasm'] });
  S.ort = ort;
  say('');
  return S.sess;
}
async function guess(bitmap) {
  if (!(await S.loading)) return null;
  const c = document.createElement('canvas'); c.width = IN_W; c.height = IN_H;
  const g = c.getContext('2d', { willReadFrequently: true }); g.imageSmoothingQuality = 'high'; g.drawImage(bitmap, 0, 0, IN_W, IN_H);
  const x = new S.ort.Tensor('float32', toInput(g.getImageData(0, 0, IN_W, IN_H).data), [1, 3, IN_H, IN_W]);
  const out = await S.sess.run({ pixels: x });
  const t = out.kinds, [, C, h, w] = t.dims;
  return guessOf(t.data, C, h, w, S.modelLut);
}

/* ---------- SlimSAM, for "tap an object" ---------- */
async function sam() {
  if (S.sam) return S.sam;
  $('#obj-note').textContent = 'loading the outliner (about 10 MB, once)…';
  const T = await import(HF);
  T.env.allowLocalModels = false;
  const [model, processor] = await Promise.all([T.SamModel.from_pretrained(SAM_MODEL), T.AutoProcessor.from_pretrained(SAM_MODEL)]);
  S.sam = { T, model, processor, photo: null, inputs: null, emb: null };
  $('#obj-note').textContent = '';
  return S.sam;
}
async function samMask() {
  const s = await sam(), cur = S.cur;
  if (s.photo !== cur.name) {
    $('#obj-note').textContent = 'looking at this photo…';
    const image = await s.T.RawImage.fromBlob(cur.blob);
    s.inputs = await s.processor(image); s.emb = await s.model.get_image_embeddings(s.inputs); s.photo = cur.name;
  }
  const [rh, rw] = s.inputs.reshaped_input_sizes[0];
  const pts = S.points.map((q) => [q.x * rw, q.y * rh]);
  const input_points = new s.T.Tensor('float32', pts.flat(), [1, 1, pts.length, 2]);
  const input_labels = new s.T.Tensor('int64', BigInt64Array.from(S.points.map((q) => BigInt(q.on ? 1 : 0))), [1, 1, pts.length]);
  const out = await s.model({ ...s.emb, input_points, input_labels });
  const masks = await s.processor.post_process_masks(out.pred_masks, s.inputs.original_sizes, s.inputs.reshaped_input_sizes);
  const m = masks[0][0], [n, H, W] = m.dims, iou = out.iou_scores.data;
  let best = 0; for (let i = 1; i < n; i++) if (iou[i] > iou[best]) best = i;
  $('#obj-note').textContent = `${S.points.length} tap${S.points.length === 1 ? '' : 's'}; the outliner is ${Math.min(100, Math.round(100 * iou[best]))}% sure`;
  return maskToGrid(m.data.subarray(best * H * W, (best + 1) * H * W), W, H);
}

/* ---------- a photo ---------- */
const numberOf = (name) => name.match(/\d{4}/)[0];
async function show(p) {
  await flush();
  S.p = p = Math.max(0, Math.min(S.photos.length - 1, p));
  const mine = ++S.token, name = S.photos[p];
  $('#at').value = String(p);
  $('#which').textContent = `photo ${p + 1} of ${S.photos.length}${S.fix.photos[name]?.done ? ', done' : ''}`;
  S.sel = null; S.points = []; S.undo = [];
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
    if (S.states.size > 12) for (const [k, v] of S.states) { if (k !== name && !S.dirty.has(k)) { v.bitmap.close?.(); S.states.delete(k); break; } }
  }
  if (mine !== S.token) return;
  S.cur = st;
  const cv = $('#pic'); cv.width = st.bitmap.width; cv.height = st.bitmap.height; cv.getContext('2d').drawImage(st.bitmap, 0, 0);
  const lab = $('#lab'); lab.width = GW; lab.height = GH;
  fit();
  draw(); tally();
  if (!st.guess) {
    say('The labeller is looking at this photo…');
    st.guess = await guess(st.bitmap).catch((e) => { say(`The labeller failed on this photo (${e.message}).`); return null; });
    if (mine === S.token) { say(''); draw(); }
  }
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
      if (s.code === UNSURE) { if ((x + y) % 4 < 2) { o[k] = 30; o[k + 1] = 30; o[k + 2] = 30; o[k + 3] = 170; } continue; }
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
  if (S.tool === 'object' && S.points.length) {
    for (const q of S.points) { g.beginPath(); g.arc(q.x * GW, q.y * GH, 2.5, 0, Math.PI * 2); g.fillStyle = q.on ? '#22c55e' : '#ef4444'; g.fill(); g.lineWidth = 1; g.strokeStyle = '#fff'; g.stroke(); }
  }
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
  const r = cv.getBoundingClientRect(), dpr = window.devicePixelRatio || 1;
  cv.width = Math.max(1, Math.round(r.width * dpr)); cv.height = Math.max(1, Math.round(r.height * dpr));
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
  g.font = `600 ${Math.round(13 * dpr)}px system-ui, sans-serif`; g.textAlign = 'center'; g.textBaseline = 'middle'; g.lineJoin = 'round'; g.lineWidth = 3.5 * dpr; g.strokeStyle = 'rgba(0,0,0,.85)';
  for (let i0 = 0; i0 < n; i0++) {
    if (seen[i0] || !code[i0]) continue;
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
  const full = $('#wrap').clientWidth, w = Math.min(full, (0.62 * innerHeight * st.bitmap.width) / st.bitmap.height);
  $('#stage').style.width = `${Math.round(w * S.zoom)}px`;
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
    S.sel = null; S.points = []; $('#obj-note').textContent = '';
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
async function flush() {
  clearTimeout(S.timer);
  if (!S.dirty.size) return;
  $('#saved').textContent = 'saving…';
  try {
    for (const name of [...S.dirty]) {
      const st = S.states.get(name);
      if (!st) { S.dirty.delete(name); continue; }
      const { rgba, tally: t } = encodeFix(st.paint, baseGuess(st), st.done);
      const c = document.createElement('canvas'); c.width = GW; c.height = GH;
      c.getContext('2d').putImageData(new ImageData(rgba, GW, GH), 0, 0);
      const blob = await new Promise((res) => c.toBlob(res, 'image/png'));
      const r = await part(`fix-${numberOf(name)}.png`, { method: 'PUT', body: blob });
      if (!r.ok) throw new Error(String(r.status));
      S.fix.photos[name] = { done: st.done, at: new Date().toISOString(), ...t };
      S.dirty.delete(name);
    }
    S.fix.kinds = S.kinds; S.fix.v = 2; S.fix.at = new Date().toISOString();
    const r = await part('fix.json', { method: 'PUT', body: JSON.stringify(S.fix) });
    if (!r.ok) throw new Error(String(r.status));
    $('#saved').textContent = 'saved'; tally();
  } catch (e) { $('#saved').textContent = `NOT saved (${e.message}); it will be tried again`; S.timer = setTimeout(flush, 8000); }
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
  add('unsure: do not teach', UNSURE, 'repeating-linear-gradient(45deg,#111 0 3px,#888 3px 6px)');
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
async function tap(e) {
  if (!S.cur || S.tool === 'brush') return;
  const { x, y, fx, fy } = cellOf(e);
  if (S.tool === 'area') {
    const codes = new Uint16Array(GW * GH); for (let i = 0; i < GW * GH; i++) codes[i] = shown(S.cur, i).code;
    const m = regionOf(codes, x, y); S.sel = S.sel || new Uint8Array(GW * GH); for (let i = 0; i < m.length; i++) if (m[i]) S.sel[i] = 1;
  } else if (S.tool === 'wand') {
    const m = wandOf(S.cur.rgb, x, y, Number($('#tol').value)); S.sel = S.sel || new Uint8Array(GW * GH); for (let i = 0; i < m.length; i++) if (m[i]) S.sel[i] = 1;
  } else if (S.tool === 'object') {
    S.points.push({ x: fx, y: fy, on: !S.cut }); draw();
    try { S.sel = await samMask(); } catch (err) { $('#obj-note').textContent = `the outliner failed (${err.message})`; S.points.pop(); }
  }
  say(`${describe(x, y)} ${S.sel ? 'Selected (pink): now tap a kind below.' : ''}`);
  draw();
}
function wire() {
  $('#prev').addEventListener('click', () => show(S.p - 1)); $('#next').addEventListener('click', () => show(S.p + 1));
  $('#at').addEventListener('change', (e) => show(Number(e.target.value)));
  $('#lab').addEventListener('click', tap);
  for (const b of document.querySelectorAll('#tools button')) b.addEventListener('click', () => {
    S.tool = b.dataset.tool; S.sel = null; S.points = [];
    for (const x of document.querySelectorAll('#tools button')) x.classList.toggle('on', x === b);
    for (const t of ['wand', 'object', 'brush']) $(`#opt-${t}`).hidden = S.tool !== t;
    $('#lab').classList.toggle('brush', S.tool === 'brush');
    if (S.tool === 'brush' && S.brushCode == null) S.brushCode = S.kind;
    if (S.tool === 'object') sam().catch((e) => { $('#obj-note').textContent = `the outliner could not be loaded (${e.message})`; });
    say(S.tool === 'brush' ? `Painting: ${S.brushCode === UNSURE ? 'unsure' : S.brushCode ? nameOfCode(S.brushCode) : 'back to the guess'}. Tap a kind below to change it.` : '');
    buttons(); draw();
  });
  $('#obj-add').addEventListener('click', () => { S.cut = false; $('#obj-add').classList.add('on'); $('#obj-cut').classList.remove('on'); });
  $('#obj-cut').addEventListener('click', () => { S.cut = true; $('#obj-cut').classList.add('on'); $('#obj-add').classList.remove('on'); });
  // the brush: drag to paint the chosen kind straight on
  let last = null;
  $('#lab').addEventListener('pointerdown', (e) => {
    if (S.tool !== 'brush' || !S.cur) return;
    e.preventDefault(); $('#lab').setPointerCapture(e.pointerId);
    S.undo.push(S.cur.paint.slice()); last = cellOf(e);
    paintAt(last, last);
  });
  $('#lab').addEventListener('pointermove', (e) => { if (!last) return; const c = cellOf(e); paintAt(last, c); last = c; });
  const end = () => { if (last) { last = null; changed(); } };
  $('#lab').addEventListener('pointerup', end); $('#lab').addEventListener('pointercancel', end);
  $('#clear').addEventListener('click', () => { S.sel = null; S.points = []; $('#obj-note').textContent = ''; draw(); });
  $('#undo').addEventListener('click', () => { const u = S.undo.pop(); if (u) { S.cur.paint = u; changed(); draw(); } });
  $('#hide').addEventListener('click', () => { S.hide = !S.hide; $('#hide').textContent = S.hide ? 'Show the labels' : 'Hide the labels'; draw(); });
  $('#zoom').addEventListener('click', () => { S.zoom = S.zoom >= 3 ? 1 : S.zoom + 1; fit(); $('#zoom').textContent = `Zoom ${S.zoom}×`; });
  $('#done').addEventListener('click', async () => {
    if (!S.cur) return;
    if (!S.cur.guess && !S.cur.kept.some((v) => v)) { say('The labeller has not guessed this photo yet: wait a moment.'); return; }
    S.cur.done = true; S.dirty.add(S.cur.name); await flush(); show(S.p + 1);
  });
  $('#todo').addEventListener('click', () => {
    for (let k = 1; k <= S.photos.length; k++) { const q = (S.p + k) % S.photos.length; if (!S.fix.photos[S.photos[q]]?.done) { show(q); return; } }
    say('Every photo is done.');
  });
  window.addEventListener('resize', fit);
  window.addEventListener('beforeunload', (e) => { if (S.dirty.size) { flush(); e.preventDefault(); e.returnValue = ''; } });
}
function paintAt(a, b) {
  const m = new Uint8Array(GW * GH); stroke(m, a.x, a.y, b.x, b.y, Number($('#size').value));
  const code = S.brushCode ?? S.kind;
  for (let i = 0; i < m.length; i++) if (m[i]) S.cur.paint[i] = code;
  draw();
}

main().catch((e) => { $('#status').textContent = `Could not read the walk: ${e.message}`; });
