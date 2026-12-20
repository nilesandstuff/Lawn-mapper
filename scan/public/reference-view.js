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
const uni = { size: { value: 3 }, px: { value: 1 }, mode: { value: 0 }, hmax: { value: 1e6 }, y0: { value: 0 }, far: { value: 0.3 } };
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
      attribute vec4 col;
      uniform float size, px, mode, hmax, y0, far, big; uniform vec3 lcol; uniform float isApp;
      varying vec3 vC;
      void main() {
        vec3 p = position * 0.01;
        vec4 mv = modelViewMatrix * vec4(p, 1.0);
        float d = -mv.z;
        float off = col.a * 255.0 * 0.02;                      // metres from the video's nearest point (the app's layers)
        float t = clamp(off / far, 0.0, 1.0);
        vec3 heat = t < 0.5 ? mix(vec3(0.13, 0.77, 0.37), vec3(0.98, 0.8, 0.08), t * 2.0) : mix(vec3(0.98, 0.8, 0.08), vec3(0.94, 0.27, 0.27), t * 2.0 - 1.0);
        vC = mode < 0.5 ? col.rgb : mode < 1.5 ? lcol : (isApp > 0.5 ? heat : vec3(0.35, 0.4, 0.48));
        bool gone = p.y - y0 > hmax || d < 0.05;
        gl_Position = gone ? vec4(2.0, 2.0, 2.0, 1.0) : projectionMatrix * mv;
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
      geo.setAttribute('position', pos); geo.setAttribute('col', col);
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
    const on = (o.layer.kind === 'ref' && !/taken out/.test(o.layer.name)) || (o.layer.kind === 'app' && !/video's camera poses/.test(o.layer.name));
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
  btn.addEventListener('click', () => { on = !on; btn.setAttribute('aria-pressed', String(on)); btn.style.background = on ? '#0e7490' : '#1e293b'; clear(); });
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
        if (y - y0 > hmax) continue;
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
  const read = async () => { const r = await fetch(tapesUrl, { credentials: 'same-origin', cache: 'no-store' }); if (!r.ok) return []; const j = await r.json().catch(() => null); return Array.isArray(j?.tapes) ? j.tapes : []; };
  const write = async (list) => { const r = await fetch(tapesUrl, { method: 'PUT', credentials: 'same-origin', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ tapes: list }) }); if (!r.ok) throw new Error(`not saved (${r.status})`); };
  const show = () => {
    lines.clear();
    const box = $('#tapes'); box.textContent = '';
    tapes.forEach((t, i) => {
      const a = new THREE.Vector3(...t.a), b = new THREE.Vector3(...t.b);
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
    const t = { at: Date.now(), made, a: picks[0].toArray().map((x) => Math.round(x * 1000) / 1000), b: picks[1].toArray().map((x) => Math.round(x * 1000) / 1000), here: Math.round(picks[0].distanceTo(picks[1]) * 1000) / 1000, tape: Math.round((f * 12 + i) * 0.0254 * 1000) / 1000, note: $('#tape-note').value.trim().slice(0, 80) };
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

main().catch((e) => { $('#status').textContent = `Could not be shown: ${e.message}`; });
