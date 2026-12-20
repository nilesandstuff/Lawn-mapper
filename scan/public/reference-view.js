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
  if (path?.n) { const ys = []; for (let i = 0; i < path.n; i += Math.max(1, Math.floor(path.n / 400))) ys.push(T.pos[(path.start + i) * 3 + 1]); ys.sort((a, b) => a - b); uni.y0.value = ys[Math.floor(ys.length / 2)] / 100 - 1.4; }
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
  const tick = () => { controls.update(); renderer.render(scene, camera); requestAnimationFrame(tick); };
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
  const clear = () => { picks = []; marks.clear(); say.textContent = on ? 'Tap the first point.' : ''; };
  btn.addEventListener('click', () => { on = !on; btn.setAttribute('aria-pressed', String(on)); btn.style.background = on ? '#0e7490' : '#1e293b'; clear(); });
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
    if (!on || !d || Math.hypot(e.clientX - d.x, e.clientY - d.y) > 8 || performance.now() - d.t > 500) return;
    const r = renderer.domElement.getBoundingClientRect();
    const v = pick(e.clientX - r.left, e.clientY - r.top);
    if (!v) { say.textContent = 'No point under that tap: tap on a dot.'; return; }
    if (picks.length >= 2) clear();
    picks.push(v); dot(v, picks.length === 1 ? 0x22d3ee : 0xf472b6);
    if (picks.length === 1) { say.textContent = 'Now the second point.'; return; }
    const g = new THREE.BufferGeometry().setFromPoints(picks);
    const ln = new THREE.Line(g, new THREE.LineBasicMaterial({ color: 0xffffff, depthTest: false })); ln.renderOrder = 8; marks.add(ln);
    const mtr = picks[0].distanceTo(picks[1]), inch = mtr / 0.0254, ft = Math.floor(inch / 12);
    say.textContent = `${ft} ft ${(inch - ft * 12).toFixed(1)} in (${mtr.toFixed(3)} m). Tap again to measure something else.`;
  });
}

main().catch((e) => { $('#status').textContent = `Could not be shown: ${e.message}`; });
