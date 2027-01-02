/**
 * ONE MAP WITH ITS WALLS DRAWN THROUGH THE DOTS (core session, 2027-01-02; walls.html?lot=second; docs/TWIN-TUNING.md 6.127 (9), (10)): a showing by a link of its own, for the owner's eyes. No live page and no trial page reads it, and no map.
 *
 * The stage is the 3D view's own (together-view.js; walls.html puts this in the place of the two maps' switch). The bench put a map's 3D file, its faces, and which feet the video model could check (scan/tools/wall-showing.mjs); the phone finds nothing, it lays the dots on the faces by wall-faces.js lay().
 * With the walls off every dot is as the file has it. What the owner says is kept (eyes-tools.js keeper) as walls-said.json, and is a word beside the measures.
 */
import { keeper, latest } from './eyes-tools.js';
import { fromFile, lay } from './wall-faces.js';

const $ = (s) => document.querySelector(s), FT = .3048, IN = .0254, TALL = 12;      // (squares up a face: wall-faces.js RULE.tall)
export const COLOUR = { checked: [56, 189, 248], not: [251, 146, 60], none: [100, 116, 139] };
const row = (l, n) => Array.isArray(l) && l.length === n && l.every(Number.isFinite), bits = (s) => typeof s === 'string' && /^[01]+$/.test(s);
/** walls.json, read with care; null when it is not one */
export function readWalls(j) {
  if (!j || typeof j.id !== 'string' || !/^walls-[a-z0-9]{1,40}\.bin$/.test(j.file || '') || !Array.isArray(j.faces) || !j.faces.length || ![j.told?.at50, j.told?.at80, j.told?.none].every(Number.isFinite)) return null;
  if (!j.faces.every((f) => f && row(f.p, 2) && row(f.t, 2) && row([f.a, f.b, f.from, f.lean], 4) && f.b > f.a && bits(f.plate) && bits(f.seen) && f.seen.length === f.plate.length)) return null;
  return { id: j.id, file: j.file, of: j.of, told: j.told, faces: j.faces };
}
/** What lay() made of the file's dots, as what is to be changed and what it was: at[], and for each east, north (cm) and the byte it is drawn by. A dot laid on a face is drawn whole there, one beside it that nobody else bears out small and faint; no other is touched */
export function changes(T, K, L) {
  let n = 0; for (const v of L.on) if (v) n++; const at = new Int32Array(n), was = { xy: new Int16Array(2 * n), asked: new Uint8Array(n) }, now = { xy: new Int16Array(2 * n), asked: new Uint8Array(n) }; n = 0;
  for (let i = 0; i < L.on.length; i++) { if (!L.on[i]) continue; let x = T.pos[i * 3], y = T.pos[i * 3 + 1]; at[n] = i; was.xy[2 * n] = x; was.xy[2 * n + 1] = y; was.asked[n] = T.asked[i]; now.asked[n] = L.on[i] === 1 ? 200 : 0;
    if (L.on[i] === 1) { const f = K[L.to[i]], off = (x / 2.54 - f.p[0]) * f.t[1] - (y / 2.54 - f.p[1]) * f.t[0] - f.lean * (T.over[i] * 10 / 2.54 - 48); x -= off * f.t[1] * 2.54; y += off * f.t[0] * 2.54; }
    now.xy[2 * n] = Math.round(x); now.xy[2 * n + 1] = Math.round(y); n++; }
  return { at, was, now };
}
export const put = (T, C, v) => { C.at.forEach((i, k) => { T.pos[i * 3] = v.xy[2 * k]; T.pos[i * 3 + 1] = v.xy[2 * k + 1]; T.asked[i] = v.asked[k]; }); };
/** Was every foot of the face that lies under this stretch of it, lo to hi (in along it), checked? A face closed at a corner runs up to 12 in on past the feet that were judged, and one cut back there has its squares across two of them: a square is checked only where all of it is */
export function wholly(f, seen, lo, hi) { const a = Math.floor((lo - f.from + .1) / 12), b = Math.ceil((hi - f.from - .1) / 12); if (a < 0 || b > seen.length || b <= a) return false; for (let j = a; j < b; j++) if (seen[j] !== '1') return false; return true; }      // (.1: what the kept file is rounded to)
/** The full squares of every face as four corners each (m: east, height, south), whose they are and whether the model checked all of that square's foot. The ground under a face is its own dots' (their height less how far over the ground they are), foot by foot */
export function squares(T, K, L, seen) {
  const G = K.map((f) => new Float64Array(2 * f.nt)), at = [], face = [], ok = [];
  for (let i = 0; i < L.on.length; i++) if (L.on[i] === 1) { const q = L.to[i], f = K[q], c = Math.max(0, Math.min(f.nt - 1, Math.floor(((T.pos[i * 3] / 2.54 - f.p[0]) * f.t[0] + (T.pos[i * 3 + 1] / 2.54 - f.p[1]) * f.t[1] - f.a) / 12))); G[q][2 * c] += T.pos[i * 3 + 2] / 100 - T.over[i] / 10; G[q][2 * c + 1]++; }
  K.forEach((f, q) => {
    const g = (c) => (c >= 0 && c < f.nt && G[q][2 * c + 1] ? G[q][2 * c] / G[q][2 * c + 1] : NaN), edge = (c, d) => { const a = g(c), b = g(c + d); return Math.abs(a - b) < .5 * FT ? (a + b) / 2 : a; }; f.floor = g(f.nt >> 1); if (!(f.floor > -1e9)) f.floor = g([...Array(f.nt).keys()].find((c) => g(c) > -1e9)) || 0;
    for (let c = 0; c < f.nt; c++) for (let h = 0; h < TALL; h++) { if (!f.full[c * TALL + h]) continue;
      for (const [d, v] of [[0, h], [1, h], [1, h + 1], [0, h + 1]]) { const u = Math.min(f.b, f.a + 12 * (c + d)), a = f.lean * (12 * v - 48), e = (f.p[0] + f.t[0] * u + f.t[1] * a) * IN, n = (f.p[1] + f.t[1] * u - f.t[0] * a) * IN; at.push(e, edge(c, d ? 1 : -1) + v * FT, -n); }
      face.push(q); ok.push(wholly(f, seen[q], f.a + 12 * c, Math.min(f.b, f.a + 12 * (c + 1))) ? 1 : 0); } });
  return { at: new Float32Array(at), face: Int16Array.from(face), ok: Uint8Array.from(ok) };
}
/** Which side of each face lies open, 1 to its right and -1 to its left: where more of the map's ground is within 5 ft of a place 8 ft off its middle. To stand there, no more */
export function outside(T, K) {
  const s = K.map((f) => { const u = (f.a + f.b) / 2; return [1, -1].map((v) => [f.p[0] + f.t[0] * u + v * 96 * f.t[1], f.p[1] + f.t[1] * u - v * 96 * f.t[0], 0]); });
  for (let i = 0; i < T.used.length; i += 7) if (T.used[i] === 1) { const x = T.pos[i * 3] / 2.54, y = T.pos[i * 3 + 1] / 2.54; for (const p of s) for (const q of p) if (Math.abs(x - q[0]) < 60 && Math.abs(y - q[1]) < 60) q[2]++; }
  return s.map(([a, b]) => (a[2] >= b[2] ? 1 : -1));
}

/** Where to stand before a face, `off` m off its middle on its open side v, and what to look at (m: east, height, south): 6 ft over the ground THERE or over the wall's own foot, whichever is higher, for on a slope the two are far apart. The ground there is the map's own dots of it within 5 ft
 *  (10 or 20 where there are too few), the higher ones of them, so that a step or a bank does not hide the eye; none, and it is the wall's */
export function before(T, f, v, off) {
  const u = (f.a + f.b) / 2, e = (f.p[0] + f.t[0] * u) * IN, n = (f.p[1] + f.t[1] * u) * IN, x = e + v * f.t[1] * off, y = n - v * f.t[0] * off, N = [];
  for (let i = 0; i < T.used.length; i++) if (T.used[i] === 1) { const a = T.pos[i * 3] / 100 - x, b = T.pos[i * 3 + 1] / 100 - y, d = a * a + b * b; if (d < (20 * FT) ** 2) N.push([d, T.pos[i * 3 + 2] / 100]); }
  let here = f.floor; for (const r of [5, 10, 20]) { const z = N.filter(([d]) => d < (r * FT) ** 2).map((p) => p[1]).sort((a, b) => a - b); if (z.length >= 10) { here = z[Math.floor(.8 * z.length)]; break; } }
  return { eye: [x, Math.max(here, f.floor) + 6 * FT, -y], to: [e, f.floor + 4 * FT, -n] };
}
/** What the page says of the blue: the inches up to the next whole one, so that no number told is better than the measured one */
export const checkedWords = (t) => `Checked against the video model: half stand within ${Math.ceil(t.at50)} in of its walls, 8 of 10 ft within about ${Math.ceil(t.at80)} in; ${Math.ceil(100 * t.none - 1e-6)} ft in 100 had no wall there.`;

/** (the name together-view.js calls) */
export async function trial({ lot, THREE, stageUp, layer, readTogether, parseTogether, view }) {
  const at = (file, init) => fetch(`/api/scan/eyes?lot=${encodeURIComponent(lot)}&file=${encodeURIComponent(file)}`, { credentials: 'same-origin', ...init }), status = (t) => { $('#status').textContent = t; }, flip = $('#flip');
  const res = await at('walls.json', { cache: 'no-store' }).catch(() => null); if (!res) { status('No signal. Try again in a moment.'); return; }
  const j = await res.json().catch(() => null), W = res.ok ? readWalls(j) : null; if (!W) { status(res.status !== 404 ? 'It could not be read.' : j?.error === 'not made yet' ? 'Nothing is waiting to be looked at here.' : 'Sign in on the first page, then open this again.'); return; }
  const sw = (c, t) => `<i style="background:rgb(${c})"></i> ${t}`;
  $('#what').innerHTML = `Drawn through the dots, not measured. ${sw(COLOUR.checked, checkedWords(W.told))} ${sw(COLOUR.not, 'Could not be checked.')} Some corners are left open, and walls with nothing drawn stay dots. Come closer to see it.`;
  stageUp(); const { scene, camera, controls, renderer } = view(); let T = null, K, C, S, side, mesh, tint, lone, pos, asked, on = true, picked = -1, over = false;
  renderer.domElement.addEventListener('webglcontextlost', (e) => { e.preventDefault(); over = true; $('#again').hidden = false; words(); }); $('#again').addEventListener('click', () => location.reload());

  /* ---- what the owner says ---- */
  const keep = keeper({ name: `eyes-walls:${lot}`, list: 'answers', fetchIt: (init) => at('walls-said.json', init), tell: (t, bad = false) => { $('#kept').textContent = t; $('#kept').classList.toggle('bad', bad); }, changed: () => words() });
  const mine = () => latest(keep.entries().filter((e) => e && (e.undo || e.showing === W.id)), (e) => (Number.isInteger(e.wall) ? e.wall : 'all'));
  const say = (o) => { keep.add(o.undo ? o : { showing: W.id, of: W.of, ...o }); words(); };
  function words() {
    const M = mine(), e = M.get('all'), ready = !!T && !over, n = [...M.keys()].filter((k) => k !== 'all').length;
    flip.disabled = !ready && !flip.dataset.retry; flip.setAttribute('aria-pressed', String(on)); if (ready) flip.innerHTML = on ? 'You see the walls<small>Tap to see the dots alone</small>' : 'You see the dots alone<small>Tap to see the walls</small>';
    $('#said').querySelectorAll('button').forEach((b) => { b.disabled = !ready; b.classList.toggle('on', b.dataset.say === e?.say); b.setAttribute('aria-pressed', String(b.dataset.say === e?.say)); }); $('#undo').disabled = !e;
    $('#ask').textContent = `Do these look like your walls?${n ? ` (${n} said to be no wall)` : ''}`;
    $('#pick').hidden = !ready || !on; if (!ready) return; const f = W.faces[picked], count = (s) => [...s].filter((v) => v === '1').length;
    $('#pick-say').textContent = !f ? 'Tap a wall, or go from one to the next.' : `Wall ${picked + 1} of ${K.length}: ${count(f.plate)} ft, ${count(f.seen)} of them checked.${f.alone ? ' It stands alone: a wall, a fence or a hedge.' : ''}`;
    $('#closer').hidden = $('#none').hidden = !f; $('#none').textContent = M.has(picked) ? 'It is a wall after all' : 'This is no wall'; paint(M);
  }
  /** Each square its colour: checked or not; grey once the owner said it is no wall; and the one picked in full, the others a little held back */
  function paint(M) { S.face.forEach((q, i) => { const c = M.has(q) ? COLOUR.none : S.ok[i] ? COLOUR.checked : COLOUR.not, k = picked < 0 || q === picked ? 1 : .55; for (let v = 0; v < 4; v++) for (let d = 0; d < 3; d++) tint.array[(i * 4 + v) * 3 + d] = c[d] * k; }); tint.needsUpdate = true; lone.visible = picked >= 0; if (picked >= 0) { const B = []; S.face.forEach((q, i) => { if (q === picked) B.push(i); }); frame(B); } }
  /** A white line round the one picked */
  function frame(B) { const E = new Map(), A = S.at, name = (k) => [0, 1, 2].map((d) => Math.round(A[k * 3 + d] * 50)).join(); for (const i of B) for (const [a, b] of [[0, 1], [1, 2], [2, 3], [3, 0]]) { const p = i * 4 + a, q = i * 4 + b, n = [name(p), name(q)].sort().join(' '); if (E.has(n)) E.set(n, null); else E.set(n, [p, q]); } const v = []; for (const e of E.values()) if (e) for (const k of e) v.push(A[k * 3], A[k * 3 + 1], A[k * 3 + 2]); lone.geometry.dispose(); lone.geometry = new THREE.BufferGeometry().setAttribute('position', new THREE.Float32BufferAttribute(v, 3)); }
  const show = (v) => { on = v; put(T, C, on ? C.now : C.was); pos.needsUpdate = asked.needsUpdate = true; mesh.visible = on; if (!on) { picked = -1; lone.visible = false; } words(); };

  /* ---- where the camera stands ---- */
  let flying = 0; $('#stage').addEventListener('pointerdown', () => { flying++; }, { capture: true });
  function fly(eye, to) { const a = camera.position.clone(), b = controls.target.clone(), t0 = performance.now(), me = ++flying, go = () => { if (me !== flying) return; const f = Math.min(1, (performance.now() - t0) / 600), e = f * f * (3 - 2 * f); camera.position.lerpVectors(a, eye, e); controls.target.lerpVectors(b, to, e); if (f < 1) requestAnimationFrame(go); }; go(); }
  /** Before one wall, on its open side, at the height of an eye over the ground there: as far off as shows it whole, 35 ft at the most */
  function closer() { const f = K[picked], wide = Math.tan(camera.fov * Math.PI / 360) * Math.min(1, camera.aspect), off = Math.max(12, Math.min(35, 1.1 * (f.b - f.a) / 24 / wide)) * FT, { eye, to } = before(T, f, side[picked], off); fly(new THREE.Vector3(...eye), new THREE.Vector3(...to)); }
  const ray = new THREE.Raycaster();
  /** The wall under a fingertip, or just beside it: dots before it hide it from the eye, not from the finger */
  function under(x, y) { const r = renderer.domElement.getBoundingClientRect(); for (const d of [0, 9, 18]) { let b = null; for (let k = 0; k < (d ? 8 : 1); k++) { const X = x + d * Math.cos(k * Math.PI / 4), Y = y + d * Math.sin(k * Math.PI / 4); ray.setFromCamera(new THREE.Vector2(2 * (X - r.left) / r.width - 1, 1 - 2 * (Y - r.top) / r.height), camera); const h = ray.intersectObject(mesh)[0]; if (h && (!b || h.distance < b.distance)) b = h; } if (b) return S.face[b.faceIndex >> 1]; } return -1; }
  { let d = null; const el = renderer.domElement; el.addEventListener('pointerdown', (e) => { d = d || !e.isPrimary ? null : [e.clientX, e.clientY, performance.now()]; }); el.addEventListener('pointercancel', () => { d = null; }); el.addEventListener('pointerup', (e) => { const p = d; d = null; if (!p || !T || !on || Math.hypot(e.clientX - p[0], e.clientY - p[1]) > 9 || performance.now() - p[2] > 600) return; picked = under(e.clientX, e.clientY); words(); }); }

  async function begin() {
    let M; delete flip.dataset.retry; flip.disabled = true; let late = false;
    try {
      const r = await at(W.file); if (!r.ok) throw new Error(r.status === 404 ? 'newer' : String(r.status));
      M = parseTogether(await readTogether(r, (got, total) => { if (late) return; flip.textContent = `Reading ${(got / 1e6).toFixed(0)}${total ? ` of ${(total / 1e6).toFixed(0)}` : ''} MB…`; if (total) $('#bar').style.width = `${Math.min(100, 100 * got / total)}%`; }));
    } catch (e) { late = true; flip.dataset.retry = '1'; flip.disabled = false; flip.textContent = e.message === 'newer' ? 'A newer one has been put here. Read the page again.' : /fetch|network|load failed/i.test(e.message) ? 'No signal. Tap to try again.' : `It could not be read (${e.message}). Tap to try again.`; return; } finally { $('#bar').style.width = '0'; }
    flip.textContent = 'Drawing the walls…'; await new Promise((ok) => setTimeout(ok, 30));
    K = fromFile({ faces: W.faces }); const L = lay(M, K); S = squares(M, K, L, W.faces.map((f) => f.seen)); C = changes(M, K, L); side = outside(M, K);
    const Y = layer(M); Y.floor.visible = Y.lidar.visible = false;      // (the 3D view's coloured squares and the lidar's outline, flat under the yard: this page names neither and has no box for them)
    const g = Y.walks.find((w) => w.pts).pts.geometry; pos = g.getAttribute('position'); asked = g.getAttribute('asked');
    const geo = new THREE.BufferGeometry(), n = S.face.length, ix = new Uint32Array(6 * n); for (let i = 0; i < n; i++) ix.set([0, 1, 2, 0, 2, 3].map((k) => 4 * i + k), 6 * i); tint = new THREE.BufferAttribute(new Uint8Array(12 * n), 3, true); geo.setAttribute('position', new THREE.BufferAttribute(S.at, 3)); geo.setAttribute('tint', tint); geo.setIndex(new THREE.BufferAttribute(ix, 1));
    // a screen, two specks in three, laid an inch and more behind its own dots, so that what the photos saw shows on it and what is behind shows through it. From over some 50 ft a dot is never under a pixel and would hide it whole: there it is drawn 3 ft before them
    mesh = new THREE.Mesh(geo, new THREE.ShaderMaterial({ side: THREE.DoubleSide, uniforms: { px: { value: renderer.getPixelRatio() } }, vertexShader: 'attribute vec3 tint; varying vec3 vC; void main() { vC = tint; vec4 e = modelViewMatrix * vec4(position, 1.0); float d = max(0.05, length(e.xyz)); e.xyz *= 1.0 + mix(0.04, -1.0, smoothstep(10.0, 18.0, d)) / d; gl_Position = projectionMatrix * e; }', fragmentShader: 'uniform float px; varying vec3 vC; void main() { vec2 c = floor(gl_FragCoord.xy / px); if (mod(c.x + c.y, 3.0) < 0.5) discard; gl_FragColor = vec4(vC * 0.8, 1.0); }' })); mesh.frustumCulled = false; scene.add(mesh);
    lone = new THREE.LineSegments(new THREE.BufferGeometry(), new THREE.LineBasicMaterial({ color: 0xffffff })); lone.frustumCulled = false; lone.visible = false; scene.add(lone);
    { const X = [0, 1, 2].map((d) => { let lo = 1e9, hi = -1e9; for (let i = d; i < S.at.length; i += 3) { lo = Math.min(lo, S.at[i]); hi = Math.max(hi, S.at[i]); } return [lo, hi]; }), mid = new THREE.Vector3(...X.map(([a, b]) => (a + b) / 2)), t = Math.tan(camera.fov * Math.PI / 360), off = Math.max(8, .66 * (X[0][1] - X[0][0]) / (t * camera.aspect), .62 * (X[2][1] - X[2][0]) / t); mid.z += .12 * (X[2][1] - X[2][0]); camera.position.set(mid.x, mid.y + .7 * off, mid.z + .72 * off); controls.target.copy(mid); }
    T = M; status(''); show(true);
  }
  flip.addEventListener('click', () => (flip.dataset.retry ? begin() : T && show(!on)));
  $('#next').addEventListener('click', () => { picked = (picked + 1) % K.length; closer(); words(); }); $('#closer').addEventListener('click', closer);
  $('#none').addEventListener('click', () => { const e = mine().get(picked), f = W.faces[picked]; say(e ? { undo: e.id } : { wall: picked, say: 'nowall', face: { p: f.p, t: f.t, a: f.a, b: f.b } }); });
  $('#said').addEventListener('click', (e) => { const k = e.target.dataset.say; if (k && mine().get('all')?.say !== k) say({ say: k }); }); $('#undo').addEventListener('click', () => { const e = mine().get('all'); if (e) say({ undo: e.id }); });
  addEventListener('online', () => keep.save()); document.addEventListener('visibilitychange', () => keep.save());
  words(); keep.open().then(words, () => { $('#kept').textContent = 'What you said before could not be read just now. Nothing of it is lost.'; }); await begin();
}
