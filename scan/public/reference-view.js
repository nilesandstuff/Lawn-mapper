/**
 * A WALK'S VIDEO SOLVED TOGETHER, BESIDE THE APP'S OWN POINTS, IN 3D (core session, 2026-12-16; docs/SCAN-PLAN.md 195).
 * The owner: "i need the outputs to be viewable by me in a 3d viewer... I'm not sure you'll be the best judge."
 * One file a walk and a way of making it (reference-<made>.bin beside the walk; scan/tools/video_ref.py): the
 * reference's points, the app's points as it placed them, the same points with the video's camera poses, and the
 * two camera paths, all in the walk's own frame. Each is a layer to tick on and off.
 */
import * as THREE from 'three';
import { OrbitControls } from 'https://cdn.jsdelivr.net/npm/three@0.160.0/examples/jsm/controls/OrbitControls.js';
import { parseReference, readReference } from '/reference-file.js';

const $ = (s) => document.querySelector(s);
const q = new URLSearchParams(location.search);
const walk = q.get('walk'), made = (q.get('made') || 'colmap').replace(/[^a-z0-9-]/g, '');
const LAYER_COL = { ref: '#e2e8f0', app: '#f87171', path: '#facc15' };
const uni = { size: { value: 3 }, px: { value: 1 }, mode: { value: 0 }, hmax: { value: 1e6 }, y0: { value: 0 }, far: { value: 0.3 }, reach: { value: 3 }, erasing: { value: 0 } };
let goneAttr = null;          // one byte a point: 1 = rubbed out (erasing() below)
let renderer, scene, camera, controls;
const objs = [];

async function main() {
  if (!walk) { $('#status').textContent = 'Which walk? Open this with ?walk= and the walk\'s number.'; return; }
  const res = await fetch(`/api/scan/twin?walk=${encodeURIComponent(walk)}&part=reference-${made}.bin`, { credentials: 'same-origin', cache: 'no-store' });
  if (!res.ok) { $('#status').textContent = 'No reference has been made for this walk yet.'; return; }
  const buf = await readReference(res, (got, total) => { $('#status').textContent = `Reading ${(got / 1e6).toFixed(1)}${total ? ` of ${(total / 1e6).toFixed(1)}` : ''} MB…`; });
  const T = parseReference(buf);
  build(T);
  ui(T);
  measuring(T);
  erasing(T);
  const N = T.hdr.numbers || {};
  $('#status').textContent = `${T.hdr.n.toLocaleString()} points.`;
  $('#numbers').textContent = N.wanderIn ? `The app's camera against the video's over the whole walk: ${N.wanderIn[0]} in in the middle, ${N.wanderIn[2]} in on 95%. Fifteen seconds at a time: ${N.steadyIn[0]} in. ${N.laid?.toLocaleString()} of ${N.frames?.toLocaleString()} frames solved, ${N.pathFt?.toLocaleString()} ft of path.` : '';
}

function build(T) {
  const stage = $('#stage');
  renderer = new THREE.WebGLRenderer({ antialias: false, powerPreference: 'high-performance' });
  const dpr = Math.min(2, window.devicePixelRatio || 1);
  renderer.setPixelRatio(dpr); uni.px.value = dpr;
  stage.prepend(renderer.domElement);
  scene = new THREE.Scene(); scene.background = new THREE.Color(0x05080f);
  camera = new THREE.PerspectiveCamera(60, 1, 0.05, 3000);
  camera.position.set(0, 14, 18);
  controls = new OrbitControls(camera, renderer.domElement);
  controls.enableDamping = true; controls.dampingFactor = 0.12; controls.screenSpacePanning = true; controls.maxDistance = 600; controls.minDistance = 0.2;
  const pos = new THREE.BufferAttribute(T.pos, 3), col = new THREE.BufferAttribute(T.col, 4, true);
  goneAttr = new THREE.BufferAttribute(new Uint8Array(T.hdr.n), 1);
  // the ground is about a camera's height under the path: "hide above" counts from there
  const path = T.layers.find((l) => l.kind === 'path');
  if (path?.n) {
    const xs = [], ys = [], zs = [];
    for (let i = 0; i < path.n; i += Math.max(1, Math.floor(path.n / 400))) { xs.push(T.pos[(path.start + i) * 3]); ys.push(T.pos[(path.start + i) * 3 + 1]); zs.push(T.pos[(path.start + i) * 3 + 2]); }
    const mid = (a) => { a.sort((p, q) => p - q); return a[Math.floor(a.length / 2)] / 100; };
    const cx = mid(xs), cy = mid(ys), cz = mid(zs);
    uni.y0.value = cy - 1.4;
    // the view turns about the middle of the walk, not about where the walk happened to begin
    controls.target.set(cx, cy - 1.4, cz); camera.position.set(cx, cy + 12.6, cz + 18);
  }
  const shader = {
    vertexShader: `
      attribute vec4 col; attribute float gone;
      uniform float size, px, mode, hmax, y0, far, big, reach, erasing; uniform vec3 lcol; uniform float isApp;
      varying vec3 vC;
      void main() {
        vec3 p = position * 0.01;
        vec4 mv = modelViewMatrix * vec4(p, 1.0);
        float d = -mv.z;
        float off = col.a * 255.0 * 0.02;                      // metres from the video's nearest point (the app's layers)
        float t = clamp(off / far, 0.0, 1.0);
        vec3 heat = t < 0.5 ? mix(vec3(0.13, 0.77, 0.37), vec3(0.98, 0.8, 0.08), t * 2.0) : mix(vec3(0.98, 0.8, 0.08), vec3(0.94, 0.27, 0.27), t * 2.0 - 1.0);
        vC = mode < 0.5 ? col.rgb : mode < 1.5 ? lcol : (isApp > 0.5 ? heat : vec3(0.35, 0.4, 0.48));
        if (erasing > 0.5 && d < reach && big < 1.5) vC = mix(vC, vec3(1.0, 0.2, 0.75), 0.5);   // within the rubber's reach
        bool out_ = p.y - y0 > hmax || d < 0.05 || gone > 0.5;
        gl_Position = out_ ? vec4(2.0, 2.0, 2.0, 1.0) : projectionMatrix * mv;
        gl_PointSize = clamp(size * big * px * 3.0 / max(d, 0.4), 1.0 * px, 16.0 * px);
      }`,
    fragmentShader: 'varying vec3 vC; void main() { gl_FragColor = vec4(vC, 1.0); }',
  };
  const APP_COL = ['#f87171', '#60a5fa'];
  let apps = 0;
  T.layers.forEach((l) => {
    const c = l.kind === 'app' ? APP_COL[apps++ % 2] : /by the app/.test(l.name) ? '#f87171' : LAYER_COL[l.kind] || '#e2e8f0';
    const mat = new THREE.ShaderMaterial({ ...shader, uniforms: { ...uni, lcol: { value: new THREE.Color(c) }, isApp: { value: l.kind === 'app' ? 1 : 0 }, big: { value: l.kind === 'path' ? 2 : 1 } } });
    let pts = null;
    if (l.n) {
      const geo = new THREE.BufferGeometry();
      geo.setAttribute('position', pos); geo.setAttribute('col', col); geo.setAttribute('gone', goneAttr);
      geo.setDrawRange(l.start, l.n);
      pts = new THREE.Points(geo, mat); pts.frustumCulled = false; scene.add(pts);
    }
    objs.push({ pts, mat, colour: c, layer: l });
  });
  const fit = () => { const w = stage.clientWidth, h = stage.clientHeight; renderer.setSize(w, h, false); camera.aspect = w / h; camera.updateProjectionMatrix(); };
  new ResizeObserver(fit).observe(stage); fit();
  /* NEVER STUCK (the owner, 2026-12-20: "you get locked into not being able to zoom in further or pan. It's like the
     center of the view just arbitrarily gets stuck somewhere"). The view turns about one point, and zooming only ever
     brings the eye up to that point: there it stops, and a drag pans by a share of the little distance left, which
     is nothing. So when the eye comes within 2 ft of the point, the point is pushed on ahead of it: zooming in keeps
     going forward. And a tap on a dot makes that dot the point the view turns about (measuring() below). */
  const ahead = new THREE.Vector3();
  const tick = () => {
    if (camera.position.distanceTo(controls.target) < 0.6) { camera.getWorldDirection(ahead); controls.target.copy(camera.position).addScaledVector(ahead, 0.6); }
    controls.update(); renderer.render(scene, camera); requestAnimationFrame(tick);
  };
  tick();
}

function ui(T) {
  const box = $('#layers');
  objs.forEach((o, i) => {
    const lab = document.createElement('label');
    // to begin with: the reference and the app's points as placed; the swapped ones and the paths are a tick away
    // what was taken out of a layer (strays, floating pieces) is there to be looked at, and starts unticked
    // (the matched points start unticked too, 2026-12-21, the owner: "essentially all of the noise is in that layer...
    // Including the tree noise")
    const on = (o.layer.kind === 'ref' && !/taken out|matched points/.test(o.layer.name)) || (o.layer.kind === 'app' && !/video's camera poses/.test(o.layer.name));
    lab.innerHTML = `<input type="checkbox" ${on ? 'checked' : ''}> <i style="background:${o.colour}"></i> ${o.layer.name} <span class="dim">${o.layer.n.toLocaleString()}</span>`;
    lab.title = o.layer.say || '';
    if (o.pts) o.pts.visible = on;
    lab.querySelector('input').addEventListener('change', (e) => { if (o.pts) o.pts.visible = e.target.checked; });
    box.append(lab);
  });
  $('#colour').addEventListener('change', (e) => { uni.mode.value = Number(e.target.value); $('#far-row').hidden = e.target.value !== '2'; });
  $('#size').addEventListener('input', (e) => { uni.size.value = Number(e.target.value); });
  $('#hmax').addEventListener('input', (e) => { const v = Number(e.target.value); uni.hmax.value = v >= 61 ? 1e6 : v / 3.281; $('#hmax-say').textContent = v >= 61 ? 'nothing hidden' : `${v} ft`; });
  $('#far').addEventListener('input', (e) => { const v = Number(e.target.value); uni.far.value = (v * 0.0254); $('#far-say').textContent = `red at ${v} in or more`; });
}

/* A TAPE MEASURE ON THE MODEL (2026-12-18; docs/SCAN-PLAN.md 201: the proof of a solve is a real tape. The owner
   measures between two things in the yard and between the same two here). Measuring on: a tap (not a drag) takes the
   shown point nearest the finger, the one nearest the camera among those within a finger's width; two taps give the
   distance; a third begins again. Only the layers that are ticked, and nothing hidden by "Hide above". */
function measuring(T) {
  const stage = $('#stage'), say = $('#measure-say'), btn = $('#measure');
  let on = false, picks = [], down = null;
  const marks = new THREE.Group(); scene.add(marks);
  const dot = (v, c) => { const m = new THREE.Mesh(new THREE.SphereGeometry(0.06, 12, 8), new THREE.MeshBasicMaterial({ color: c, depthTest: false })); m.position.copy(v); m.renderOrder = 9; marks.add(m); };
  const idle = 'Tap a dot to turn the view about it.';
  const clear = () => { picks = []; marks.clear(); say.textContent = on ? 'Tap the first point.' : idle; $('#tape-row').hidden = true; };
  btn.addEventListener('click', () => { on = !on; btn.setAttribute('aria-pressed', String(on)); btn.style.background = on ? '#0e7490' : '#1e293b'; if (on) document.dispatchEvent(new CustomEvent('measure-on')); clear(); });
  document.addEventListener('erase-on', () => { if (on) btn.click(); });
  say.textContent = idle;
  // where the view turns about, shown for a moment when it is moved
  const pivot = new THREE.Mesh(new THREE.SphereGeometry(0.05, 12, 8), new THREE.MeshBasicMaterial({ color: 0xfde047, depthTest: false, transparent: true, opacity: 0 }));
  pivot.renderOrder = 10; scene.add(pivot);
  let fade = 0;
  const centreOn = (v) => {
    controls.target.copy(v); pivot.position.copy(v); pivot.material.opacity = 1;
    cancelAnimationFrame(fade);
    const t0 = performance.now();
    const step = () => { const k = (performance.now() - t0) / 1800; pivot.material.opacity = Math.max(0, 1 - k); if (k < 1) fade = requestAnimationFrame(step); };
    fade = requestAnimationFrame(step);
  };
  const pick = (cx, cy) => {
    const r = renderer.domElement.getBoundingClientRect(), W = r.width, H = r.height;
    const m = new THREE.Matrix4().multiplyMatrices(camera.projectionMatrix, camera.matrixWorldInverse).elements;
    const reach = 22, hmax = uni.hmax.value, y0 = uni.y0.value;
    let best = -1, bestW = Infinity, bestD = Infinity;
    for (const o of objs) {
      if (!o.pts || !o.pts.visible || o.layer.kind === 'path') continue;
      const a = o.layer.start * 3, b = a + o.layer.n * 3, P = T.pos;
      for (let i = a; i < b; i += 3) {
        const x = P[i] * 0.01, y = P[i + 1] * 0.01, z = P[i + 2] * 0.01;
        if (y - y0 > hmax || goneAttr.array[i / 3]) continue;
        const w = m[3] * x + m[7] * y + m[11] * z + m[15];
        if (w < 0.05) continue;
        const sx = ((m[0] * x + m[4] * y + m[8] * z + m[12]) / w * 0.5 + 0.5) * W, sy = (0.5 - (m[1] * x + m[5] * y + m[9] * z + m[13]) / w * 0.5) * H;
        const d = Math.hypot(sx - cx, sy - cy);
        if (d > reach) continue;
        // the nearest thing to the eye under the finger, not something far behind it seen between its points
        if (w < bestW * 0.97 || (w < bestW * 1.03 && d < bestD)) { best = i; bestW = Math.min(bestW, w); bestD = d; }
      }
    }
    return best < 0 ? null : new THREE.Vector3(T.pos[best] * 0.01, T.pos[best + 1] * 0.01, T.pos[best + 2] * 0.01);
  };
  stage.addEventListener('pointerdown', (e) => { down = { x: e.clientX, y: e.clientY, t: performance.now() }; });
  stage.addEventListener('pointerup', (e) => {
    const d = down; down = null;
    if (uni.erasing.value > 0.5) return;               // the rubber has the finger (erasing() below)
    if (!d || Math.hypot(e.clientX - d.x, e.clientY - d.y) > 8 || performance.now() - d.t > 500) return;
    const r = renderer.domElement.getBoundingClientRect();
    const v = pick(e.clientX - r.left, e.clientY - r.top);
    if (!on) { if (v) centreOn(v); return; }          // not measuring: the tapped dot is what the view turns about
    if (!v) { say.textContent = 'No point under that tap: tap on a dot.'; return; }
    if (picks.length >= 2) clear();
    picks.push(v); dot(v, picks.length === 1 ? 0x22d3ee : 0xf472b6);
    if (picks.length === 1) { say.textContent = 'Now the second point.'; return; }
    const g = new THREE.BufferGeometry().setFromPoints(picks);
    const ln = new THREE.Line(g, new THREE.LineBasicMaterial({ color: 0xffffff, depthTest: false })); ln.renderOrder = 8; marks.add(ln);
    const mtr = picks[0].distanceTo(picks[1]), inch = mtr / 0.0254, ft = Math.floor(inch / 12);
    say.textContent = `${ft} ft ${(inch - ft * 12).toFixed(1)} in (${mtr.toFixed(3)} m). Tap again to measure something else.`;
    $('#tape-row').hidden = false; $('#tape-say').textContent = '';
  });

  /* THE OWNER'S TAPE, KEPT WITH THE TWO POINTS IT WAS LAID BETWEEN (the owner, 2026-12-20: "I'd rather enter them into
     the site so its possible to actually link the measurements to specific stretches. So a text box at the bottom when
     two points gave been measured in the view"). Kept beside the walk (the twin part tapes.json): the two points in
     the walk's own frame, what this view makes of the distance, what the tape said, which view, and a note. Every
     view of the walk shows them (they share the frame), each as a line. */
  const tapesUrl = `/api/scan/twin?walk=${encodeURIComponent(walk)}&part=tapes.json`;
  const lines = new THREE.Group(); scene.add(lines);
  const ftin = (mm) => { const i = mm / 0.0254, f = Math.floor(i / 12); return `${f} ft ${(i - f * 12).toFixed(1)} in`; };
  let tapes = [];
  /* THE POINTS ARE KEPT IN THE WALK'S OWN FRAME (w: 1), 2026-12-21. A view's file counts its points from its own
     middle (reference-file.js), and the first tapes were kept as the view gave them: right in the view they were
     measured in, a little off in any other (each view's middle is a little elsewhere). So a tape now adds the
     view's middle when kept and takes this view's away when drawn; one kept the old way is put right by the middle
     of the view it names (that view's header, reference-<made>.json). */
  const MID = (T.hdr.middle || [0, 0, 0]);
  const mids = new Map([[made, MID]]);
  // a view's middle: from its header beside it where that holds one, else from the head of the view's own file (only
  // the first of it is read: the header stands before the points). 2026-12-21: the headers beside the views held
  // no middle, so the five tapes kept the old way were drawn in tsdf7 as tsdf4 had given them, off by the distance
  // between the two views' middles.
  const midOf = async (m) => {
    if (mids.has(m)) return mids.get(m);
    let v = null;
    try { const r = await fetch(`/api/scan/twin?walk=${encodeURIComponent(walk)}&part=reference-${encodeURIComponent(m)}.json`, { credentials: 'same-origin' }); if (r.ok) v = (await r.json()).middle || null; } catch { v = null; }
    if (!v) {
      try {
        const r = await fetch(`/api/scan/twin?walk=${encodeURIComponent(walk)}&part=reference-${encodeURIComponent(m)}.bin`, { credentials: 'same-origin' });
        if (r.ok) {
          const rd = r.body.pipeThrough(new DecompressionStream('gzip')).getReader();
          let got = new Uint8Array(0);
          for (;;) {
            const { value, done } = await rd.read();
            if (value) { const n = new Uint8Array(got.length + value.length); n.set(got); n.set(value, got.length); got = n; }
            const need = got.length >= 8 ? 8 + new DataView(got.buffer, got.byteOffset).getUint32(4, true) : Infinity;
            if (got.length >= need) { v = JSON.parse(new TextDecoder().decode(got.subarray(8, need))).middle || null; break; }
            if (done || got.length > 4e6) break;
          }
          rd.cancel().catch(() => {});
        }
      } catch { v = null; }
    }
    mids.set(m, v);
    return v;
  };
  const read = async () => {
    const r = await fetch(tapesUrl, { credentials: 'same-origin', cache: 'no-store' }); if (!r.ok) return [];
    const j = await r.json().catch(() => null); const list = Array.isArray(j?.tapes) ? j.tapes : [];
    let put = 0;
    for (const t of list) {
      if (t.w) continue;
      const m = await midOf(t.made || made);
      if (m) { t.a = t.a.map((x, k) => Math.round((x + m[k]) * 1000) / 1000); t.b = t.b.map((x, k) => Math.round((x + m[k]) * 1000) / 1000); t.w = 1; put++; }
    }
    if (put) write(list).catch(() => {});          // put right once, and kept so
    return list;
  };
  const here = (p) => (new THREE.Vector3(p[0] - MID[0], p[1] - MID[1], p[2] - MID[2]));
  const write = async (list) => { const r = await fetch(tapesUrl, { method: 'PUT', credentials: 'same-origin', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ tapes: list }) }); if (!r.ok) throw new Error(`not saved (${r.status})`); };
  const show = () => {
    lines.clear();
    const box = $('#tapes'); box.textContent = '';
    tapes.forEach((t, i) => {
      if (!t.w && t.made && t.made !== made) return;      // kept the old way in another view and its middle not to be had: not drawn in the wrong place
      const a = t.w ? here(t.a) : new THREE.Vector3(...t.a), b = t.w ? here(t.b) : new THREE.Vector3(...t.b);
      const ln = new THREE.Line(new THREE.BufferGeometry().setFromPoints([a, b]), new THREE.LineBasicMaterial({ color: 0xfbbf24, depthTest: false })); ln.renderOrder = 7; lines.add(ln);
      for (const v of [a, b]) { const m = new THREE.Mesh(new THREE.SphereGeometry(0.045, 10, 6), new THREE.MeshBasicMaterial({ color: 0xfbbf24, depthTest: false })); m.position.copy(v); m.renderOrder = 7; lines.add(m); }
      const off = (t.here - t.tape) / 0.0254;
      const row = document.createElement('div'); row.className = 'row';
      const txt = document.createElement('span');
      txt.textContent = `${i + 1}. ${t.note ? `${t.note}: ` : ''}the tape ${ftin(t.tape)}; here ${ftin(t.here)} (${off >= 0 ? '+' : ''}${off.toFixed(1)} in${t.made ? `, measured in "${t.made}"` : ''}).`;
      const see = document.createElement('button'); see.type = 'button'; see.textContent = 'Show'; see.className = 'small';
      see.addEventListener('click', () => { const mid = a.clone().add(b).multiplyScalar(0.5); const dir = camera.position.clone().sub(controls.target).normalize(); controls.target.copy(mid); camera.position.copy(mid).addScaledVector(dir, Math.max(2.5, a.distanceTo(b) * 1.3)); stage.scrollIntoView({ block: 'nearest' }); });
      const del = document.createElement('button'); del.type = 'button'; del.textContent = 'Remove'; del.className = 'small';
      del.addEventListener('click', async () => {
        if (!confirm('Remove this measurement?')) return;
        try { const now = (await read()).filter((x) => x.at !== t.at); await write(now); tapes = now; show(); } catch (e) { $('#tape-say').textContent = `Could not be removed: ${e.message}`; }
      });
      row.append(txt, see, del); box.append(row);
    });
    // one size for the whole view, by the tapes: how much bigger or smaller the tape says everything is
    const sum = $('#tapes-sum');
    if (tapes.length >= 2) {
      const s = tapes.reduce((q, t) => q + t.tape * t.here, 0) / tapes.reduce((q, t) => q + t.here * t.here, 0);
      const worst = Math.max(...tapes.map((t) => Math.abs(t.here - t.tape))) / 0.0254, left = Math.max(...tapes.map((t) => Math.abs(t.here * s - t.tape))) / 0.0254;
      sum.textContent = `${tapes.length} measurements. The largest difference is ${worst.toFixed(1)} in. Taken together the tape says this view is ${Math.abs((1 / s - 1) * 100).toFixed(2)}% too ${s < 1 ? 'big' : 'small'}; with that one size put right the largest difference would be ${left.toFixed(1)} in.`;
    } else sum.textContent = tapes.length ? '1 measurement.' : '';
  };
  $('#tape-save').addEventListener('click', async () => {
    const f = Number($('#tape-ft').value || 0), i = Number($('#tape-in').value || 0), out = $('#tape-say');
    if (picks.length !== 2) { out.textContent = 'Measure between two points first.'; return; }
    if (!(f >= 0) || !(i >= 0) || f * 12 + i <= 0) { out.textContent = 'What did the tape say? Feet, inches, or both.'; return; }
    const t = { at: Date.now(), made, w: 1, a: picks[0].toArray().map((x, k) => Math.round((x + MID[k]) * 1000) / 1000), b: picks[1].toArray().map((x, k) => Math.round((x + MID[k]) * 1000) / 1000), here: Math.round(picks[0].distanceTo(picks[1]) * 1000) / 1000, tape: Math.round((f * 12 + i) * 0.0254 * 1000) / 1000, note: $('#tape-note').value.trim().slice(0, 80) };
    out.textContent = 'Saving…';
    try {
      const now = [...(await read()), t];          // read again first: another view may have added one meanwhile
      await write(now); tapes = now; show();
      out.textContent = `Saved: the tape ${ftin(t.tape)}, here ${ftin(t.here)}.`;
      $('#tape-ft').value = ''; $('#tape-in').value = ''; $('#tape-note').value = '';
    } catch (e) { out.textContent = `Could not be saved: ${e.message}`; }
  });
  read().then((l) => { tapes = l; show(); }).catch(() => {});
}

/* A RUBBER (the owner, 2026-12-21: "just give me a manual eraser tool with a depth limit slider so i can remove the
   phantom points myself"). Rubber on: one finger dragged over the picture rubs out the shown points under it, but
   only those NEARER THE EYE THAN THE REACH (the slider); what is within reach is tinted pink, so a piece of wall hung
   before the real wall is turned to face, the reach set between the two, and only the piece goes. Two fingers still
   turn, move and zoom the view. Undo takes back the last stroke; "Put everything back" all of them. What is rubbed
   out is kept beside the walk (the twin part erased-reference-<made>.json: the points themselves, in the walk's own
   frame, so it outlives the page being made again) a moment after each stroke, and rubbed out again when the page
   is next opened. Nothing is taken out of the reference's own file. */
function erasing(T) {
  const stage = $('#stage'), btn = $('#erase'), say = $('#erase-say'), gone = goneAttr.array;
  const url = `/api/scan/twin?walk=${encodeURIComponent(walk)}&part=erased-reference-${encodeURIComponent(made)}.json`;
  const MID = (T.hdr.middle || [0, 0, 0]).map((x) => Math.round(x * 100));
  let on = false, strokes = [], cand = null, stroke = null, last = null, saveT = 0, fingers = new Set();
  const count = () => { let n = 0; for (let i = 0; i < gone.length; i++) n += gone[i]; return n; };
  const reachFt = () => { const v = Number($('#reach').value); return 1.5 * (100 / 1.5) ** (v / 100); };       // 1.5 ft to 100 ft
  const setReach = () => { const f = reachFt(); uni.reach.value = f / 3.281; $('#reach-say').textContent = `only what is nearer than ${f < 10 ? f.toFixed(1) : Math.round(f)} ft (tinted pink)`; };
  $('#reach').addEventListener('input', setReach); setReach();
  const tell = (extra = '') => { const n = count(); say.textContent = `${n ? `${n.toLocaleString()} points rubbed out. ` : ''}${extra}`; $('#erase-undo').disabled = !strokes.length; $('#erase-all').disabled = !n; };
  const turn = (v) => {
    on = v; uni.erasing.value = on ? 1 : 0;
    btn.setAttribute('aria-pressed', String(on)); btn.style.background = on ? '#be185d' : '#1e293b';
    $('#erase-row').hidden = !on;
    // one finger is the rubber's; two still work the view
    controls.touches.ONE = on ? -1 : THREE.TOUCH.ROTATE; controls.mouseButtons.LEFT = on ? -1 : THREE.MOUSE.ROTATE;
    if (on) document.dispatchEvent(new CustomEvent('erase-on'));
    tell(on ? 'Drag one finger over what is to go; two fingers move the view.' : '');
  };
  btn.addEventListener('click', () => turn(!on));
  document.addEventListener('measure-on', () => { if (on) turn(false); });

  // the shown points within reach, and where each stands on the screen: found once when a stroke begins (the view
  // does not move under one finger)
  const begin = () => {
    const r = renderer.domElement.getBoundingClientRect(), W = r.width, H = r.height;
    const m = new THREE.Matrix4().multiplyMatrices(camera.projectionMatrix, camera.matrixWorldInverse).elements;
    const reach = uni.reach.value, hmax = uni.hmax.value, y0 = uni.y0.value, P = T.pos;
    const scan = (fill) => {
      let n = 0;
      for (const o of objs) {
        if (!o.pts || !o.pts.visible || o.layer.kind === 'path') continue;
        const a = o.layer.start, b = a + o.layer.n;
        for (let k = a; k < b; k++) {
          if (gone[k]) continue;
          const x = P[k * 3] * 0.01, y = P[k * 3 + 1] * 0.01, z = P[k * 3 + 2] * 0.01;
          if (y - y0 > hmax) continue;
          const w = m[3] * x + m[7] * y + m[11] * z + m[15];
          if (w < 0.05 || w >= reach) continue;
          const sx = ((m[0] * x + m[4] * y + m[8] * z + m[12]) / w * 0.5 + 0.5) * W, sy = (0.5 - (m[1] * x + m[5] * y + m[9] * z + m[13]) / w * 0.5) * H;
          if (sx < -40 || sy < -40 || sx > W + 40 || sy > H + 40) continue;
          if (fill) { fill.i[n] = k; fill.x[n] = sx; fill.y[n] = sy; }
          n++;
        }
      }
      return n;
    };
    const n = scan(null);
    cand = { i: new Uint32Array(n), x: new Float32Array(n), y: new Float32Array(n), n };
    scan(cand);
  };
  const rub = (x0, y0, x1, y1) => {
    const R = Number($('#brush').value), R2 = R * R, dx = x1 - x0, dy = y1 - y0, L2 = dx * dx + dy * dy;
    let hit = 0;
    for (let k = 0; k < cand.n; k++) {
      const px = cand.x[k], py = cand.y[k];
      if (px > 1e8) continue;
      let t = L2 ? ((px - x0) * dx + (py - y0) * dy) / L2 : 0; t = t < 0 ? 0 : t > 1 ? 1 : t;
      const ex = px - (x0 + t * dx), ey = py - (y0 + t * dy);
      if (ex * ex + ey * ey > R2) continue;
      gone[cand.i[k]] = 1; stroke.push(cand.i[k]); cand.x[k] = 1e9; hit++;
    }
    if (hit) goneAttr.needsUpdate = true;
  };
  const at = (e) => { const r = renderer.domElement.getBoundingClientRect(); return [e.clientX - r.left, e.clientY - r.top]; };
  const end = () => {
    if (stroke && stroke.length) { strokes.push(Uint32Array.from(stroke)); keepSoon(); }
    stroke = null; cand = null; last = null; tell();
  };
  stage.addEventListener('pointerdown', (e) => {
    if (!on) return;
    fingers.add(e.pointerId);
    if (fingers.size > 1) { end(); return; }                    // a second finger: the view's, not the rubber's
    begin(); stroke = []; last = at(e); rub(last[0], last[1], last[0], last[1]);
  });
  stage.addEventListener('pointermove', (e) => {
    if (!on || !stroke || fingers.size !== 1) return;
    const p = at(e); rub(last[0], last[1], p[0], p[1]); last = p;
  });
  const up = (e) => { fingers.delete(e.pointerId); if (on && stroke) end(); };
  stage.addEventListener('pointerup', up); stage.addEventListener('pointercancel', up); stage.addEventListener('pointerleave', up);
  $('#erase-undo').addEventListener('click', () => { const s = strokes.pop(); if (!s) return; for (const k of s) gone[k] = 0; goneAttr.needsUpdate = true; keepSoon(); tell('The last stroke is back.'); });
  $('#erase-all').addEventListener('click', () => { if (!confirm('Put back everything that was rubbed out in this view?')) return; gone.fill(0); strokes = []; goneAttr.needsUpdate = true; keepSoon(); tell('Everything is back.'); });

  // kept beside the walk: the rubbed-out points themselves (cm in the walk's own frame, three Int32 a point)
  const pack = () => {
    const n = count(), a = new Int32Array(n * 3); let q = 0;
    for (let k = 0; k < gone.length; k++) if (gone[k]) { a[q++] = T.pos[k * 3] + MID[0]; a[q++] = T.pos[k * 3 + 1] + MID[1]; a[q++] = T.pos[k * 3 + 2] + MID[2]; }
    const u = new Uint8Array(a.buffer); let b = '';
    for (let o = 0; o < u.length; o += 0x8000) b += String.fromCharCode.apply(null, u.subarray(o, o + 0x8000));
    return { v: 1, made, n, cm: btoa(b) };
  };
  const keep = async () => {
    try {
      const body = JSON.stringify(pack());
      if (body.length > 7.5e6) { tell('Too much is rubbed out to be kept (about 400,000 points is the most): it stays only until this page is closed.'); return; }
      const r = await fetch(url, { method: 'PUT', credentials: 'same-origin', headers: { 'Content-Type': 'application/json' }, body });
      tell(r.ok ? 'Kept.' : `Not kept (${r.status}).`);
    } catch (e) { tell(`Not kept: ${e.message}`); }
  };
  const keepSoon = () => { clearTimeout(saveT); saveT = setTimeout(keep, 1500); };
  // what was rubbed out before, rubbed out again
  (async () => {
    try {
      const r = await fetch(url, { credentials: 'same-origin', cache: 'no-store' }); if (!r.ok) return;
      const j = await r.json(); if (!j?.cm) return;
      const bin = atob(j.cm), u = new Uint8Array(bin.length); for (let k = 0; k < bin.length; k++) u[k] = bin.charCodeAt(k);
      const a = new Int32Array(u.buffer), key = (x, y, z) => ((x + 65536) * 131072 + (y + 65536)) * 131072 + (z + 65536);
      const set = new Set(); for (let k = 0; k < a.length; k += 3) set.add(key(a[k] - MID[0], a[k + 1] - MID[1], a[k + 2] - MID[2]));
      let n = 0;
      for (let k = 0; k < gone.length; k++) if (set.has(key(T.pos[k * 3], T.pos[k * 3 + 1], T.pos[k * 3 + 2]))) { gone[k] = 1; n++; }
      if (n) { goneAttr.needsUpdate = true; say.textContent = `${n.toLocaleString()} points rubbed out before are rubbed out again.`; }
    } catch { /* nothing kept, or not readable: nothing rubbed out */ }
  })();
}

main().catch((e) => { $('#status').textContent = `Could not be shown: ${e.message}`; });
