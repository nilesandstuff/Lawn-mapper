/**
 * THE GROUND AS ONE SURFACE, ON THE PAGE (core session, 2027-01-01; docs/TWIN-TUNING.md 6.122 (5), (13), (14); together.html).
 * What the surface IS has its one home in ground-sheet.js, and the bench judged that. This only draws it: the choice
 * "Ground", the dots laid on the surface, and a plate under each square foot so that no black shows through. Off by default.
 *
 * Nothing is asked of the file at load. When the choice is first picked a worker (ground-worker.js) gives one number a
 * dot, and the plates; the page keeps no more than that.
 */
import { MAKES, NAMED, groundSheet, heightAt, plates, tints } from './ground-sheet.js';

const IN = 2.54, NAMES = new Uint8Array(256); for (const k of [1, 3, 4]) NAMES[k] = 1;      // cm; turf, porous, paved
/** What `lay` holds of a dot that is not pressed: loose ground, drawn small and faint where it lies; and any other, as ever */
export const LOOSE = 32766, AS_IS = 32767;

/**
 * Was this file made with the truer ground? Its header says so, in the two words surfaces.py has written there since 2026-12-31: `under` the
 * sheet of each walk's own ground, `heights` its dots at the heights it measured itself. BOTH, and these: that is the kind of file that held
 * (6.122 (13)); any other value of either is one of the bench's nulls. It is never guessed from the dots. MIND: `heights` is written when it was
 * done, `under` when it was asked for; a walk whose own ground could not be told was read as today, and the header does not say so (the log does).
 */
export const truerGround = (hdr) => hdr?.under === 'sheet' && hdr?.heights === 'own-heights';

/**
 * What the page draws, from the file's arrays. Pure.
 * lay: a dot's height on the surface (cm), LOOSE or AS_IS. loose: the numbers of the loose ones, walk by walk.
 * The plates, many of them: at (5 corners of 3, m, as the page has them: east, up, south; the fifth in the middle), tint (3 bytes), and by walk and
 * plate (q * k + i) seen and sure: one more than the most pictures behind any dot of that walk pressed there (0: none there), of every such dot
 * and of those somebody else looked at too. So a plate goes when the last dot on it does.
 */
export function laid(T) {
  const G = groundSheet(T), P = plates(T, G), C = tints(T, G, P), n = T.hdr.n, lay = new Int16Array(n), { grid, middle } = T.hdr, num = new Int32Array(P.length).fill(-1), { on, z, sq, sort } = G, { col, asked } = T, pics = T.seen; let m = 0, l = 0;
  for (let c = 0; c < P.length; c++) if (P[c]) num[c] = m++;
  const at = new Float32Array(m * 15), tint = new Uint8Array(m * 3), seen = new Uint8Array(m * T.walks.length), sure = new Uint8Array(m * T.walks.length), F = grid.cellM;
  for (let c = 0; c < P.length; c++) {
    const k = num[c]; if (k < 0) continue;
    const x = (grid.i0 + (c % G.w)) * F - middle[0], y = (grid.j0 + Math.floor(c / G.w)) * F - middle[1];
    for (let j = 0; j < 5; j++) { const u = j === 4 ? 0.5 : j & 1, v = j === 4 ? 0.5 : j >> 1, o = k * 15 + j * 3; at[o] = x + u * F; at[o + 1] = (heightAt(G.corner, c, u, v) - IN / 2) / 100; at[o + 2] = -(y + v * F); }      // (half an inch under)
    for (let j = 0; j < 3; j++) tint[k * 3 + j] = C[c * 3 + j];
  }
  for (let i = 0; i < n; i++) {
    if (on[i]) { lay[i] = z[i]; continue; }
    const s = sort[i]; if ((s === MAKES || s === NAMED) && NAMES[col[i * 4 + 3]]) { lay[i] = LOOSE; l++; } else lay[i] = AS_IS;
  }
  for (let q = 0; q < T.walks.length; q++) for (let i = T.walks[q].start, to = i + T.walks[q].n; i < to; i++) {
    if (!on[i]) continue;
    const k = num[sq[i]]; if (k < 0) continue;
    const a = q * m + k, s = Math.min(254, pics[i]) + 1; if (s > seen[a]) seen[a] = s;
    if (s > sure[a] && asked[i] <= 200) sure[a] = s;
  }
  const loose = new Uint32Array(l); for (let i = 0, k = 0; k < l; i++) if (lay[i] === LOOSE) loose[k++] = i;
  return { lay, loose, at, tint, seen, sure, many: m, walks: T.walks.map((w) => ({ start: w.start, n: w.n })) };
}

/** Which plates stand: those with a dot on them still drawn, of a walk that is ticked, seen by `least` pictures, and with `sure` one somebody else looked at too. -> their triangles, four a plate */
export function standing(R, ticked, least, sure) {
  const m = R.many, by = sure ? R.sure : R.seen, out = []; for (let k = 0; k < m; k++) if (ticked.some((on, q) => on && by[q * m + k] > least)) for (const [a, b] of [[0, 1], [1, 3], [3, 2], [2, 0]]) out.push(k * 5 + a, k * 5 + b, k * 5 + 4);
  return new Uint32Array(out);
}

/**
 * IS THE CHOICE OFFERED AT ALL? Not since 2027-01-02: asked again by a judge put right, the surface's floor as a whole stands 0.31 in over the dots'
 * own where 0.3 is let pass (6.126 (12); 6.122 (6)'s D4). It comes back when it is known why. All of it stays here and is tested.
 */
export const OFFERED = false;

/** What the page says of it. Of two maps the line is short, for the buttons under it must stay on the phone, and it says what a word given now is kept as. */
export const WORDS = {
  what: 'One surface: each square foot of ground at the middle height of its dots, from every walk, ticked or not. It hides how far they scatter.',
  whatTrial: 'Ground at the middle height of its dots; how far they scatter is hidden. What you say now is kept as said of this drawing.',
  other: 'Today\'s map is always drawn dot by dot. What you say now is kept as said of the one surface.',
  work: 'Working out the surface…',
  more: 'With one surface on: it is made from every walk, ticked or not. A ground dot on it is drawn whole whatever "Doubtful dots" says, for its doubt was of its height; "only confirmed dots" still leaves out those nobody else looked at. Ground dots a foot or more off it, and ground with too few dots or too scattered to make a surface, stay small and faint where they lie.',
  notCome: 'The program for the surface could not be fetched (no signal?). Every dot is drawn as before; pick it again in a moment.',
};

/** The choice on the page. tell(text): the page's own line at the top ('' gives it back). changed(): the way the ground is drawn is another one now (see `on`). */
export function groundChoice({ THREE, uni, tell, changed = () => {}, offered = OFFERED }) {
  const $ = (s) => document.querySelector(s), able = []; let picked = false, shown = null, told = '', stale = false, was = false;
  const on = () => picked && able.some((A) => A.R);
  const say = (t) => { told = t; tell(t); };
  /** Takes back what was last said here, working or failed, but never what the page has said since */
  const quiet = () => { if (told && $('#status').textContent === told) tell(''); told = ''; };
  const plateMaterial = () => new THREE.ShaderMaterial({
    side: THREE.DoubleSide, polygonOffset: true, polygonOffsetFactor: 2, polygonOffsetUnits: 2,      // (a dot is a small square facing the eye: without this the floor would cut off its lower half)
    uniforms: { mode: uni.mode, cutOn: uni.cutOn, cutAt: uni.cutAt, cutDir: uni.cutDir },
    vertexShader: 'attribute vec3 tint; varying vec3 vC, vP; void main() { vC = tint; vec4 p = modelMatrix * vec4(position, 1.0); vP = p.xyz; gl_Position = projectionMatrix * viewMatrix * p; }',
    // the slice cuts the plates as it cuts the dots; in the colours that mean something a plate has none of its own: ground green under "what the map used it for", dark under the rest
    fragmentShader: `uniform float mode, cutOn; uniform vec3 cutAt, cutDir; varying vec3 vC, vP;
      void main() {
        if (cutOn > 0.5) { vec3 q = vP - cutAt; if (abs(q.x * cutDir.z - q.z * cutDir.x) > 0.4572 || abs(dot(q, cutDir)) > 3.6576) discard; }
        gl_FragColor = vec4(mode < 0.5 ? vC : mode > 2.5 && mode < 3.5 ? vec3(0.07, 0.42, 0.2) : vec3(0.17, 0.19, 0.24), 1.0);
      }`,
  });
  /** The plates counted again. Some tens of thousands by every walk: so once a tap, whatever it changed, and only while they are to be seen */
  const recount = () => { stale = false; for (const { L, R } of able) if (R && L.plates) { L.plates.geometry.setIndex(new THREE.BufferAttribute(standing(R, L.walks.map((w) => !!w.pts?.visible), uni.smin.value, uni.doubt.value > 2.5), 1)); } };
  /** A walk ticked, or another of the page's controls moved ("All walks" says it once for each) */
  const refresh = () => { if (stale) return; stale = true; queueMicrotask(() => { if (stale && picked) recount(); }); };
  function draw(A) {
    const { L } = A, here = picked && !!A.R; L.sheet.value = here ? 1 : 0; if (L.plates) L.plates.visible = here; for (const w of L.walks) if (w.loose) w.loose.visible = here;
  }
  /**
   * LOOSE GROUND IS FAINT AGAINST WHAT IS BEHIND IT. The page's faint dot is 28 parts of its colour in 100 on the stage's own near black, drawn
   * dark and solid, for there was only black behind. Over a light floor the same dot is a black speck, and a clean lawn looked like pepper. So
   * these are drawn last and let what is behind them through: on black the very same dot, on the floor a breath of its colour.
   */
  const looseMaterial = (of) => Object.assign(of.clone(), { uniforms: { ...of.uniforms, sheet: { value: 2 } }, transparent: true, fragmentShader: 'uniform float doubt; varying vec3 vC; void main() { gl_FragColor = vec4(vC, abs(doubt - 1.0) > 0.5 ? 0.28 : 1.0); }' });
  function put(A, r, walks) {
    const { L, free } = A, kept = (a, n, norm) => { const b = new THREE.BufferAttribute(a, n, norm); b.onUpload(free); return b; }, lay = kept(r.lay, 1), index = kept(r.loose, 1), geo = new THREE.BufferGeometry(), m = r.many, tint = new Uint8Array(m * 15), at = (v) => { let a = 0, b = r.loose.length; while (a < b) { const c = (a + b) >> 1; if (r.loose[c] < v) a = c + 1; else b = c; } return a; };
    L.walks.forEach((w, q) => {
      if (!w.pts) return;
      const { start, n } = walks[q], g = new THREE.BufferGeometry(), from = at(start); w.pts.geometry.setAttribute('lay', lay); for (const [k, v] of Object.entries(w.pts.geometry.attributes)) g.setAttribute(k, v);
      g.setIndex(index); g.setDrawRange(from, at(start + n) - from); g.boundingSphere = new THREE.Sphere();
      const o = w.loose = new THREE.Points(g, looseMaterial(w.pts.material)); o.frustumCulled = false; o.renderOrder = 2; o.visible = false; w.pts.add(o);      // (the walk's own child: unticked with it)
    });
    for (let k = 0; k < m; k++) for (let j = 0; j < 15; j++) tint[k * 15 + j] = r.tint[k * 3 + (j % 3)];
    geo.setAttribute('position', kept(r.at, 3)); geo.setAttribute('tint', kept(tint, 3, true)); geo.boundingSphere = new THREE.Sphere();
    L.plates = new THREE.Mesh(geo, plateMaterial()); L.plates.frustumCulled = false; L.group.add(L.plates);
    A.R = { seen: r.seen, sure: r.sure, many: m }; recount();
  }
  const ask = (what) => new Promise((ok, no) => {
    // (a worker whose files do not come says only that it failed: one that never began was not stopped by the phone)
    const w = new Worker('/ground-worker.js', { type: 'module' }), end = (f, v) => { w.terminate(); f(v); }; let begun = false;
    w.onmessage = ({ data }) => { if (data.begun) begun = true; else if (data.error) end(no, new Error(data.error)); else end(ok, data); };
    w.onerror = (e) => end(no, Object.assign(new Error(e.message || 'the phone stopped it'), { notCome: !begun }));
    w.postMessage(what);
  });
  async function work(A) {
    A.busy = true; quiet(); const soon = setTimeout(() => { A.said = true; say(WORDS.work); label(); }, 250);
    try { const r = await ask(A.file); put(A, r, r.walks); quiet(); } catch (e) { picked = false; $('#ground').value = 'dots'; say(e.notCome ? WORDS.notCome : `The surface could not be worked out (${e.message}). Every dot is drawn as before.`); }
    clearTimeout(soon); A.busy = A.said = false; able.forEach(draw); label();
  }
  /** The choice and the line beside it, for the map that is on the stage. */
  function label() {
    const A = able.find((a) => a.L === shown), line = $('#ground-say'); $('#ground-row').hidden = $('#ground-box').hidden = !A;
    line.hidden = !able.length || (A ? !picked && A.trial : !picked); $('#ground-more').hidden = !able.length;
    // ALL ITS TEXTS STAND IN THE LINE, ONE SEEN: of two maps the line is as high as the longest of them, or the answers under it would move with every tap of the big button, and "Undo" come to stand where a word stood
    const two = able.some((a) => a.trial), now = A ? (A.said ? 'work' : 'what') : 'other';
    line.replaceChildren(...['what', ...(two ? ['other'] : []), 'work'].map((k) => Object.assign(document.createElement('span'), { className: k === now ? 'on' : '', textContent: two && k === 'what' ? WORDS.whatTrial : WORDS[k] })));
    $('#ground-more').textContent = WORDS.more;
    if (was !== on()) { was = !was; changed(); }
  }
  $('#ground').addEventListener('change', (e) => { picked = e.target.value === 'one'; if (picked && stale) recount(); able.forEach(draw); label(); if (picked) for (const A of able) if (!A.R && !A.busy) work(A); });
  return {
    refresh,
    /** A map has come on the stage that can be drawn so. file: what its file holds (together-file.js), or where it is read again, a map's arrays having gone from the page. free: lets go of an array once it is on the graphics card. trial: one of two maps */
    offer(L, hdr, { file, free, trial = false }) { if (offered && truerGround(hdr)) able.push({ L, file: typeof file === 'string' ? { url: file } : { hdr: { n: hdr.n, grid: hdr.grid, middle: hdr.middle }, walks: file.walks, pos: file.pos, col: file.col, used: file.used, seen: file.seen, asked: file.asked }, free, trial, R: null }); },
    /** Which map is looked at now */
    show(L) { shown = L; label(); },
    /** The phone took the graphics card's memory back, and what was worked out was nowhere else: every dot again, and the choice can be picked anew */
    lost() { picked = false; $('#ground').value = 'dots'; for (const A of able) { A.R = null; const { L } = A; if (L.plates) { L.group.remove(L.plates); L.plates = null; } for (const w of L.walks) if (w.loose) { w.pts.remove(w.loose); w.loose = null; w.pts.geometry.deleteAttribute('lay'); } draw(A); } label(); },
    /** Picked and worked out, whichever of the two maps is on the stage: then the two are not being compared dot against dot */
    on,
  };
}
