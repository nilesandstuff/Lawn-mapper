/**
 * TWO MAPS OF THE YARD, ONE BUTTON BETWEEN THEM (core session, 2026-12-31; together.html?lot=<lot>&trial=1;
 * docs/SCAN-PLAN.md, the last section). The owner: "In general, use my eyes more."
 *
 * The bench puts two files and says how the second is moved onto the first (scan/tools/eyes_pair.py; scan/src/eyes.js).
 * Both stand on one stage, the camera is never touched by the switch, so what jumps is what the two maps have
 * different. The numbered places are where they differ most, chosen without asking which is the better one. There a thin
 * SLICE of the yard is shown from the side, level with the ground, because a ground a few inches off cannot be seen from
 * above. What the owner says is kept (eyes-tools.js keeper), and is a word beside the measures, not a number in them.
 */
import { keeper, looksOf, readTrial } from '/eyes-tools.js';

const $ = (s) => document.querySelector(s), FT = 0.3048;
const SAYS = [['today', 'Today'], ['trial', 'On trial'], ['same', 'The same'], ['cant', "Can't tell"]];
const NAME = { a: "TODAY'S MAP", b: 'THE ONE ON TRIAL' };
const other = (k) => (k === 'a' ? 'b' : 'a');

export async function trial({ lot, THREE, stageUp, layer, gone, walkList, controlsUi, legend, readTogether, parseTogether, uni, layers, groundUp, view }) {
  const Q = new URLSearchParams(location.search), only = ['a', 'b'].includes(Q.get('only')) ? Q.get('only') : null;
  const fileOf = (file) => `/api/scan/eyes?lot=${encodeURIComponent(lot)}&file=${encodeURIComponent(file)}`, at = (file, init) => fetch(fileOf(file), { credentials: 'same-origin', ...init });
  const status = (t) => { $('#status').textContent = t; };
  document.body.classList.add('two'); document.title = 'Two maps of your yard'; $('strong').textContent = 'Two maps of your yard'; $('#walk-link').hidden = true; $('#walk-link').previousSibling.textContent = '';
  const res = await at('trial.json', { cache: 'no-store' }).catch(() => null);
  if (!res) { status('No signal. Try again in a moment.'); return; }
  const j = await res.json().catch(() => null), T = res.ok ? readTrial(j) : null;
  if (!T) { status(res.status !== 404 ? 'It could not be read.' : j?.error === 'not made yet' ? 'Nothing is waiting to be looked at here.' : 'Sign in on the first page, then open this again.'); return; }

  // everything the page had goes under "More ways to look"
  for (const el of [$('#walks'), ...document.querySelectorAll('main > .row, main > #legend, main > details')]) $('#two-more').append(el);
  $('#two').hidden = false; $('#two-what').textContent = `${T.say}${T.live ? '' : " (Today's map is made anew here and may differ a little.)"}`;
  // "Ground" stands on the stage, within the thumb's reach, and its line with the trial's own
  $('#stage').append($('#ground-box')); $('#two-what').before($('#ground-say'));
  stageUp();
  let way = '';      // how the ground is drawn: 'surface' while one surface is on, whichever map is on the stage. A word is of the one way or of the other, and each place has its own of both
  const ground = groundUp(status, () => { noted(); way = ground.on() ? 'surface' : ''; if (on !== 'b') seen.delete('b'); words(); });      // (a note begun is kept as of the way it was begun in; and the new map, when it was off the stage, was not looked at in this way yet)
  const { scene, camera, controls, renderer } = view(), have = {};
  let seen = new Set();      // which of the two were on the stage at the place that is on now
  let on = only || 'a', place = null, sliced = true, reading = false, ready = false;

  const flip = $('#flip');
  const label = () => {
    flip.className = on; flip.disabled = reading || !ready;
    flip.innerHTML = reading ? flip.innerHTML : !ready ? 'Tap to read the maps' : `${on === 'a' ? "You see today's map" : 'You see the one on trial'}<small>Tap to see ${on === 'a' ? 'the one on trial' : "today's map"}</small>`;
    $('#two-say').hidden = !have[on]; $('#two-say').innerHTML = `<b>${NAME[on]}</b>${place ? `<br>Place ${place.id}${sliced ? ': a slice, from the side' : ''}` : ''}`;
    $('#slice').hidden = !place; $('#slice').textContent = sliced ? 'Show everything' : 'Show the slice';
  };
  /** A map read and put on the stage, laid where it belongs. */
  async function read(k) {
    reading = true; label(); let over = false;      // (bytes still on their way when the reading failed must not write over what is said of it)
    try {
      const r = await at(T[k].file);
      if (!r.ok) throw new Error(r.status === 404 ? 'newer' : String(r.status));
      const say = (got, total) => { if (over) return; const t = `Reading ${(got / 1e6).toFixed(0)}${total ? ` of ${(total / 1e6).toFixed(0)}` : ''} MB…`; status(t); flip.textContent = t; if (total) $('#bar').style.width = `${Math.min(100, (100 * got) / total)}%`; };
      const M = parseTogether(await readTogether(r, say));
      if (!layers.length) { walkList(M); controlsUi(M); legend(); if (!place) whole(M.pos, k === 'b' ? T.shift : [0, 0, 0]); }
      const L = layer(M, { free: true });
      // the one surface is offered for the new map alone; its dots have gone to the graphics card, so the file is read again for it, by the address the phone kept it under
      if (k === 'b') ground.offer(L, M.hdr, { file: fileOf(T.b.file), free: gone, trial: true });
      if (k === 'b') L.group.position.set(T.shift[0], T.shift[2], -T.shift[1]);
      L.floor.visible = $('#floor').checked && !(place && sliced); L.lidar.visible = $('#lidar').checked && !(place && sliced);
      have[k] = L; status('');
      // (a walk ticked off is off in both)
      document.querySelectorAll('#walks input').forEach((b) => { const w = L.walks.find((x) => x.id === b.dataset.walk); if (w) { if (w.pts) w.pts.visible = b.checked; w.planes.visible = b.checked && $('#planes').checked; } });
      return true;
    } catch (e) {
      over = true;
      status(e.message === 'newer' ? 'A newer pair has been put here. Read the page again.' : /memory|alloc|length/i.test(e.message) || e instanceof RangeError ? '' : /fetch|network|load failed/i.test(e.message) ? 'No signal. Tap the button to try again.' : `It could not be read (${e.message}). Tap the button to try again.`);
      if (/memory|alloc|length/i.test(e.message) || e instanceof RangeError) alone('This phone has not enough memory for both at once.');
      return false;
    } finally { reading = false; $('#bar').style.width = '0'; }
  }
  /** The two one after the other, the page read anew for each: for a phone that cannot hold both. */
  const alone = (why) => { status(why); const u = new URL(location.href); u.searchParams.set('only', other(on)); if (place) u.searchParams.set('at', place.id); else u.searchParams.delete('at'); const a = document.createElement('a'); a.href = u; a.textContent = ` Open ${on === 'a' ? 'the one on trial' : "today's map"} by itself`; $('#status').append(a); };
  async function show(k) {
    if (reading) return;
    if (!have[k]) { if (only) { const u = new URL(location.href); u.searchParams.set('only', k); if (place) u.searchParams.set('at', place.id); location.href = u; return; } if (!(await read(k))) { label(); return; } }
    on = k; seen.add(k); for (const [n, L] of Object.entries(have)) L.group.visible = n === k;
    ground.show(have[k]); label(); words();
  }

  /* ---- where the camera stands: only a chip or the owner's fingers move it, never the switch ---- */
  const spot = (p) => new THREE.Vector3(p.at[0], p.at[2], -p.at[1]);
  let flying = 0;
  function fly(eye, to) {
    const from = camera.position.clone(), was = controls.target.clone(), t0 = performance.now(), me = ++flying;
    const damp = controls.enableDamping; controls.enableDamping = false;
    const go = () => { if (me !== flying) { controls.enableDamping = damp; return; } const f = Math.min(1, (performance.now() - t0) / 450), e = f * f * (3 - 2 * f); camera.position.lerpVectors(from, eye, e); controls.target.lerpVectors(was, to, e); if (f < 1) requestAnimationFrame(go); else { flying = 0; controls.enableDamping = true; } };
    go();
  }
  $('#stage').addEventListener('pointerdown', () => { if (flying) flying++; }, { capture: true });
  let home = [camera.position.clone(), controls.target.clone()];
  const ring = new THREE.Group(); scene.add(ring);
  for (const p of T.places) {
    const c = Array.from({ length: 48 }, (_, i) => new THREE.Vector3(Math.cos(i * Math.PI / 24) * 6 * FT, 0.15, Math.sin(i * Math.PI / 24) * 6 * FT));
    const l = new THREE.LineLoop(new THREE.BufferGeometry().setFromPoints(c), new THREE.LineBasicMaterial({ color: 0xffffff, depthTest: false })); l.position.copy(spot(p)); ring.add(l);
    const cv = document.createElement('canvas'); cv.width = cv.height = 64; const g = cv.getContext('2d'); g.fillStyle = '#fff'; g.beginPath(); g.arc(32, 32, 30, 0, 7); g.fill(); g.fillStyle = '#0b1220'; g.font = 'bold 40px system-ui, sans-serif'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText(p.id, 32, 34);
    const s = new THREE.Sprite(new THREE.SpriteMaterial({ map: new THREE.CanvasTexture(cv), depthTest: false, sizeAttenuation: false })); s.scale.setScalar(0.06); s.position.copy(spot(p)); s.position.y += 0.9; s.renderOrder = 9; ring.add(s);
  }
  function look() {
    const cut = !!place && sliced;
    uni.cutOn.value = cut ? 1 : 0; ring.visible = !cut;
    for (const L of Object.values(have)) { L.floor.visible = $('#floor').checked && !cut; L.lidar.visible = $('#lidar').checked && !cut; }
    if (!place) { fly(...home); return; }
    const a = place.az * Math.PI / 180, look = new THREE.Vector3(Math.sin(a), 0, -Math.cos(a)), c = spot(place);
    uni.cutAt.value.copy(c); uni.cutDir.value.set(-look.z, 0, look.x);
    // far enough off that the place fits across the stage, whichever way the phone is held
    const t = Math.tan(camera.fov * Math.PI / 360), off = Math.max(place.ft * FT / (2 * t * Math.min(1, camera.aspect)), 3), up = cut ? 0.06 : 0.7;
    const eye = c.clone().addScaledVector(look, -off * Math.cos(up)); eye.y += off * Math.sin(up);
    fly(eye, c);
  }

  /** The whole yard: from far enough off that nine tenths of its dots are on the stage, whichever way the phone is held. */
  function whole(pos, by) {
    const X = [[], [], []]; for (let i = 0; i < pos.length; i += 3 * 499) for (let c = 0; c < 3; c++) X[c].push(pos[i + c] / 100 + by[c]);
    for (const x of X) x.sort((a, b) => a - b);
    const q = (x, f) => x[Math.floor(f * (x.length - 1))] || 0, mid = X.map((x) => (q(x, 0.05) + q(x, 0.95)) / 2), wide = X.map((x) => q(x, 0.95) - q(x, 0.05));
    const t = Math.tan(camera.fov * Math.PI / 360), off = Math.max(8, 0.62 * wide[0] / (t * camera.aspect), 0.5 * wide[1] / t);
    home = [new THREE.Vector3(mid[0], mid[2] + 0.75 * off, -mid[1] + 0.66 * off), new THREE.Vector3(mid[0], mid[2], -mid[1])];
    camera.position.copy(home[0]); controls.target.copy(home[1]);
  }

  /* ---- what the owner says ---- */
  const keep = keeper({ name: `eyes-looks:${lot}`, list: 'looks', fetchIt: (init) => at('looks.json', init), tell: (t, bad = false) => { $('#two-kept').textContent = t; $('#two-kept').classList.toggle('bad', bad); }, changed: () => words() });
  const key = () => (place ? place.id : 'yard');
  const mine = () => looksOf(keep.entries(), T.id, way);
  function chips() {
    const box = $('#chips'), done = mine(); box.textContent = '';
    for (const p of [null, ...T.places]) {
      const b = document.createElement('button'), k = p ? p.id : 'yard'; b.type = 'button'; b.classList.toggle('on', p === place); b.textContent = `${p ? p.id : 'Whole yard'}${done.get(k)?.say ? ' ✓' : ''}`; b.setAttribute('aria-label', p ? `Place ${p.id}` : 'The whole yard');
      b.addEventListener('click', () => { noted(); place = p; sliced = true; seen = new Set(ready ? [on] : []); $('#note-box').hidden = true; look(); label(); words(); }); box.append(b);
    }
  }
  function words() {
    const e = mine().get(key()); chips();
    // (nothing is a comparison until both were looked at here; where the phone holds one alone, the page cannot know)
    const both = !!only || seen.size > 1;
    $('#two-ask').textContent = !ready ? 'First the maps are read.' : !both ? 'Tap the big button to see both, then say:' : place ? 'Which looks more like your yard here?' : 'Which looks more like your yard?';
    $('#said').querySelectorAll('button').forEach((b) => { b.classList.toggle('on', b.dataset.say === e?.say); b.disabled = !ready || !both && b.dataset.say !== 'cant'; });
    $('#two-undo').disabled = !e; $('#two-note').textContent = e?.note ? 'Your note' : 'Add a note';
  }
  /** The note in the box, when it is open: a word given, or another place looked at, before `Keep the note` loses nothing. */
  const typed = () => ($('#note-box').hidden ? null : $('#note').value.trim());
  const noted = () => { const t = typed(), e = mine().get(key()); $('#note-box').hidden = true; if (t !== null && t !== (e?.note || '')) put({ say: e?.say || '', note: t }); };
  const put = (o) => { keep.add({ trial: T.id, place: key(), both: only ? null : seen.size > 1, ...(way ? { ground: way } : {}), ...o }); words(); };
  for (const [k, t] of SAYS) { const b = document.createElement('button'); b.type = 'button'; b.dataset.say = k; b.textContent = t; b.addEventListener('click', () => { const e = mine().get(key()), note = typed() ?? (e?.note || ''); $('#note-box').hidden = true; if (e?.say !== k || note !== (e?.note || '')) put({ say: k, note }); }); $('#said').append(b); }
  $('#two-undo').addEventListener('click', () => { const e = mine().get(key()); if (e) { keep.add({ undo: e.id }); words(); } });
  $('#two-note').addEventListener('click', () => { const b = $('#note-box'); b.hidden = !b.hidden; if (!b.hidden) { $('#note').value = mine().get(key())?.note || ''; $('#note').focus(); b.scrollIntoView({ block: 'end' }); } });
  $('#note-keep').addEventListener('click', noted);
  flip.addEventListener('click', () => (ready ? show(other(on)) : begin()));
  $('#slice').addEventListener('click', () => { sliced = !sliced; look(); label(); });
  $('#floor').addEventListener('change', () => look()); $('#lidar').addEventListener('change', () => look());
  addEventListener('online', () => keep.save()); document.addEventListener('visibilitychange', () => keep.save());
  // the phone takes the graphics card's memory back when it needs it, and the dots are nowhere else
  renderer.domElement.addEventListener('webglcontextlost', (e) => { e.preventDefault(); $('#again').hidden = false; flip.disabled = true; });
  $('#again').addEventListener('click', () => location.reload());

  async function begin() {
    if (!(await read(on))) { label(); flip.disabled = false; return; }
    ready = true; await show(on);
    place = T.places.find((p) => p.id === Q.get('at')) || null; if (place) look();
    label(); words();
  }
  words(); label();
  keep.open().then(words, () => { $('#two-kept').textContent = 'What you said before could not be read just now. Nothing of it is lost.'; });
  await begin();
}
