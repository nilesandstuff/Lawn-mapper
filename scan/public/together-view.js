/**
 * EVERY WALK OF THE MAP TOGETHER, IN 3D (core session, 2026-11-29). The owner: "a page where I can see the 3d points
 * every (accepted and aligned) walk together. And make it so I can toggle the points on and off for individual walks.
 * Maybe that'll help me find out what's wrong", and "the 3d points page takes a while to load... Because every walk
 * together is going to take ages".
 *
 * So the map's own update makes ONE file (scan/tools/surfaces.py --cloud, kept beside the map's newest walk as
 * mapcloud.bin): the points the map was made from, every walk placed as the map places it, one a 3 in cube a walk,
 * 11 bytes a point, zipped. The page reads it in one request, unzips it as it arrives, and hands the arrays to the
 * graphics card as they are (positions stay whole centimetres; the shader turns them to metres). Each walk is a run of
 * the same arrays drawn by its own object, so ticking a walk off costs nothing. The file is fetched with the map's
 * update time in its address, so the browser keeps it until the map changes.
 *
 * TWO MAPS TO SWITCH BETWEEN (2026-12-31; ?lot=<lot>&trial=1; together-trial.js): the stage is made once, each map is a
 * layer of its own on it, and the switch shows one and hides the other. Nothing else moves, the camera least of all.
 */
import * as THREE from 'three';
import { OrbitControls } from 'https://cdn.jsdelivr.net/npm/three@0.160.0/examples/jsm/controls/OrbitControls.js';
import { parseTogether, readTogether } from '/together-file.js';
import { groundChoice } from '/together-ground.js';
import { edgeLines, along, strokes, inOrder, besides, looks, grey, edgeSays, edgeHeights, FOOT } from '/roof-edges.js';

const $ = (s) => document.querySelector(s);
const walk = new URLSearchParams(location.search).get('walk'), lot = new URLSearchParams(location.search).get('lot');
const FT = 3.281;
const WALK_COL = ['#f87171', '#60a5fa', '#facc15', '#4ade80', '#c084fc', '#fb923c', '#22d3ee', '#f472b6', '#a3e635', '#e2e8f0', '#94a3b8', '#fde68a'];
// the second labeller's kinds (ground_labels.py KIND_NAMES)
const KIND_COL = ['#64748b', '#4ade80', '#a3e635', '#c0844a', '#cbd5e1', '#a8a29e', '#14b8a6', '#f0abfc', '#ef4444', '#f59e0b', '#d946ef', '#2878ff', '#fb923c'];   // (12, in the file only: an evergreen, orange)
const USED = [['not used by the map', '#475569'], ['ground', '#22c55e'], ['built', '#ef4444'], ["built, left out (that walk not placed well enough)", '#7f1d1d'],
  ["a photo's roof past its depth, placed on the lidar", '#a855f7'], ['a tree past 13 ft that four pictures or more agree on (not used by the map)', '#38bdf8']];
// the map's squares in the start page's colours (app.js)
const SQUARE = { 1: [79, 224, 210, 1], 2: [184, 184, 204, 1], 3: [192, 132, 74, 1], 4: [132, 104, 232, 1], 5: [240, 196, 60, 1], 6: [40, 120, 255, 1], 7: [196, 180, 255, 0.8], 9: [79, 224, 210, 0.45], 10: [184, 184, 204, 0.45] };
const SQUARE_NAME = { 4: 'walls', 7: 'roof past the walls', 5: 'deck', 6: 'pool', 1: 'turf', 2: 'paving', 3: 'porous ground' };
const hex = (h) => new THREE.Color(h);
const east = (ms) => new Date(ms).toLocaleString('en-US', { timeZone: 'America/New_York', weekday: 'short', month: 'short', day: 'numeric', hour: 'numeric', minute: '2-digit' });

let renderer, scene, camera, controls, ground = null;      // ground: the choice between every dot and one surface (together-ground.js)
const layers = [];      // each map: { group, walks: [{ id, pts, planes }], floor, lidar, sheet, plates }; one, but for the switch
const uni = { size: { value: 4 }, px: { value: 1 }, mode: { value: 0 }, usedOnly: { value: 0 }, hmax: { value: 1e6 }, smin: { value: 0 }, doubt: { value: 0 }, kindCol: { value: KIND_COL.map(hex) }, cutOn: { value: 0 }, cutAt: { value: new THREE.Vector3() }, cutDir: { value: new THREE.Vector3(1, 0, 0) } };

async function main() {
  if (lot) { await (await import('/together-trial.js')).trial({ lot, THREE, stageUp, layer, gone, walkList, controlsUi, legend, readTogether, parseTogether, uni, layers, groundUp, view: () => ({ scene, camera, controls, renderer }) }); return; }
  if (!walk) { $('#status').textContent = 'Which walk? Open this from a walk\'s twin page or the map.'; return; }
  $('#walk-link').href = `/cloud.html?walk=${encodeURIComponent(walk)}`;
  const tp = (wk, name, init) => fetch(`/api/scan/twin?walk=${encodeURIComponent(wk)}&part=${encodeURIComponent(name)}`, { credentials: 'same-origin', ...init });
  const mw = await (await tp(walk, 'mapwalks.json', { cache: 'no-store' })).json().catch(() => null);
  if (!mw?.walks?.length) { $('#status').textContent = 'This walk names no map\'s walks yet: that comes with the map\'s next update.'; return; }
  const src = mw.cloudWalk || mw.walks[0];
  const t0 = performance.now();
  // the map's update time in the address: the browser keeps the file until the map is made again
  const res = await fetch(`/api/scan/twin?walk=${encodeURIComponent(src)}&part=mapcloud.bin&v=${encodeURIComponent(mw.cloudAt || mw.at || '')}`, { credentials: 'same-origin' });
  if (!res.ok) { $('#status').textContent = 'The points of every walk together are not made yet: they come with the map\'s next update.'; return; }
  const buf = await readTogether(res, (got, total) => {
    $('#status').textContent = `Reading ${(got / 1e6).toFixed(1)}${total ? ` of ${(total / 1e6).toFixed(1)}` : ''} MB…`;
    if (total) $('#bar').style.width = `${Math.min(100, (100 * got) / total)}%`;
  });
  $('#bar').style.width = '0';
  const T = parseTogether(buf);
  stageUp();
  const L = layer(T); let said = '';
  walkList(T);
  controlsUi(T);
  legend();
  groundUp((t) => { $('#status').textContent = t || said; }).offer(L, T.hdr, { file: T, free: gone }); ground.show(L);
  if (mw.edgesWalk) roofEdges(T, tp, mw.edgesWalk).catch(() => { /* the points stand without them */ });
  const zipped = Number(res.headers.get('Content-Length')) || 0;
  $('#status').textContent = said = `${T.hdr.n.toLocaleString()} points from ${T.walks.filter((w) => w.n).length} walks, made with the map's update of ${east(Date.parse(T.hdr.at))}${zipped ? `; ${(zipped / 1e6).toFixed(1)} MB` : ''}, read in ${((performance.now() - t0) / 1000).toFixed(1)} s.`;
}

const groundUp = (tell, changed) => (ground = groundChoice({ THREE, uni, tell, changed }));

/** The stage: the canvas, the camera and the fingers. Once. */
function stageUp() {
  const stage = $('#stage');
  renderer = new THREE.WebGLRenderer({ antialias: false, powerPreference: 'high-performance' });
  const dpr = Math.min(2, window.devicePixelRatio || 1);
  renderer.setPixelRatio(dpr); uni.px.value = dpr;
  stage.prepend(renderer.domElement);
  renderer.domElement.addEventListener('webglcontextlost', () => ground?.lost());
  scene = new THREE.Scene(); scene.background = new THREE.Color(0x05080f);
  camera = new THREE.PerspectiveCamera(60, 1, 0.05, 3000);
  camera.position.set(0, 28, 26);
  controls = new OrbitControls(camera, renderer.domElement);
  controls.target.set(0, 0, 0); controls.enableDamping = true; controls.dampingFactor = 0.12; controls.screenSpacePanning = true; controls.maxDistance = 600; controls.minDistance = 0.3;
  const fit = () => { const w = stage.clientWidth, h = stage.clientHeight; renderer.setSize(w, h, false); camera.aspect = w / h; camera.updateProjectionMatrix(); };
  new ResizeObserver(fit).observe(stage); fit();
  const loop = () => { controls.update(); renderer.render(scene, camera); requestAnimationFrame(loop); };
  loop();
}

// (up here and not within `layer`: a function made there would keep that map's whole file, 50 MB, for as long as its dots stand)
function gone() { this.array = null; }

/** One map on the stage. free: its arrays are let go of once they are on the graphics card (two maps at once on a phone). -> its layer, put into `layers` */
function layer(T, { free = false } = {}) {
  const group = new THREE.Group(), L = { group, walks: [], floor: null, lidar: null, sheet: { value: 0 }, plates: null };
  scene.add(group); layers.push(L);
  // ONE SET OF ARRAYS, every walk a run of it: uploaded to the card once, drawn by each walk's own object
  const pos = new THREE.BufferAttribute(T.pos, 3), col = new THREE.BufferAttribute(T.col, 4, true), used = new THREE.BufferAttribute(T.used, 1), over = new THREE.BufferAttribute(T.over, 1), seen = new THREE.BufferAttribute(T.seen, 1), asked = new THREE.BufferAttribute(T.asked, 1);
  if (free) { for (const a of [pos, col, used, over, seen, asked]) a.onUpload(gone); T.pos = T.col = T.used = T.over = T.seen = T.asked = null; }
  const shader = {
    vertexShader: `
      attribute vec4 col; attribute float used; attribute float over; attribute float seen; attribute float asked; attribute float lay;
      uniform float size, px, mode, usedOnly, hmax, smin, doubt, heard, back, cutOn, sheet; uniform vec3 wcol, cutAt, cutDir; uniform vec3 kindCol[13];
      varying vec3 vC;
      void main() {
        // THE GROUND AS ONE SURFACE (together-ground.js; never but when it is picked): a dot pressed on it stands at the surface's height, and whole, for its doubt was of its height; loose ground is left
        // to a second drawing of its own (sheet 2), in which it lies faint over whatever is behind it
        bool onIt = sheet > 0.5 && lay < 32765.5, loose = sheet > 0.5 && !onIt && lay < 32766.5;
        vec3 p = vec3(position.x, onIt ? lay : position.z, -position.y) * 0.01;   // east, height, south: centimetres to metres
        vec4 mv = modelViewMatrix * vec4(p, 1.0);
        float d = -mv.z;
        int k = int(col.a * 255.0 + 0.5);
        // "only the ground, built things and trees" (the owner, 2026-11-30: "I'm not seeing any tree points"; "Everything
        // stops about 10-15 feet off the ground"): the map uses no tree cells and no built ones over 13 ft, so the old
        // "only points the map used" hid every tree and every roof edge; kept now by their label
        bool kept = used > 0.5 || k == 6 || k == 12 || k == 8 || k == 9 || k == 10;
        // hide above: the height over the ground; seen by fewer pictures than smin (the 1 ft block's pictures, every walk)
        bool gone = (usedOnly > 0.5 && !kept) || (sheet > 1.5 ? !loose : loose) || over * 0.1 > hmax || seen < smin || d < 0.05;
        vec3 u = used < 0.5 ? vec3(0.28, 0.33, 0.41) : used < 1.5 ? vec3(0.13, 0.77, 0.37) : used < 2.5 ? vec3(0.94, 0.27, 0.27) : used < 3.5 ? vec3(0.5, 0.11, 0.11) : used < 4.5 ? vec3(0.66, 0.33, 0.97) : vec3(0.22, 0.74, 0.97);
        // TREES ONLY (2026-12-01; the owner: '"What the map used it for" doesn't have a color for trees. And "what the
        // labeller called it" tree color is too dark to make out'): a tree point with the phone's own depth bright
        // green, one past 13 ft that several pictures agree on blue (used 5), one placed along a picture's line yellow,
        // low plants a dull green, all else dark
        vec3 t = k == 12 ? vec3(0.98, 0.57, 0.24) : k == 6 ? (used > 4.5 ? vec3(0.22, 0.74, 0.97) : used > 3.5 ? vec3(0.98, 0.8, 0.08) : vec3(0.29, 1.0, 0.4)) : k == 2 ? vec3(0.3, 0.42, 0.2) : vec3(0.17, 0.19, 0.24);
        vC = mode < 0.5 ? col.rgb : mode < 1.5 ? wcol : mode < 2.5 ? kindCol[k < 13 ? k : 0] : mode < 3.5 ? u : t;
        // A DOT THE OTHER LOOKS AT ITS PLACE DO NOT BEAR OUT (scan/tools/asked.py): under half of them have anything there. Small and dark unless asked for
        // whole (doubt 1) or not at all (doubt 2). One nobody else looked at (255) is half way: neither borne out nor spoken against
        bool weak = asked < 99.5; weak = weak && !onIt; if (weak && !loose && doubt < 0.5) vC = mix(vec3(0.02, 0.031, 0.059), vC, 0.28);
        bool once = asked > 200.5 && heard > 0.5 && doubt < 0.5 && !onIt && !loose; if (once) vC = mix(vec3(0.02, 0.031, 0.059), vC, 0.62);
        gone = gone || (weak && doubt > 1.5);
        // ONLY WHAT A SECOND LOOK CONFIRMS (doubt 3; 2027-01-01, docs/TWIN-TUNING.md 6.115 (11)): of ground, walls and things also the ones nobody else looked at are left out. Walls are then less than half as thick, with holes where
        // one look alone was had. Trees and low plants stay: nine in ten of a tree's dots were only ever seen once
        gone = gone || (doubt > 2.5 && asked > 200.5 && heard > 0.5 && k != 6 && k != 12 && k != 2);
        // A SLICE (the switch's places alone): only what stands within 1.5 ft of an upright plane, 12 ft to either side
        if (cutOn > 0.5) { vec3 q = (modelMatrix * vec4(p, 1.0)).xyz - cutAt; gone = gone || abs(q.x * cutDir.z - q.z * cutDir.x) > 0.4572 || abs(dot(q, cutDir)) > 3.6576; }
        gl_Position = gone ? vec4(2.0, 2.0, 2.0, 1.0) : projectionMatrix * mv;
        // A FAINT DOT OF GROUND OR BUILT NEVER COVERS THE PLACE THAT OUTDID IT (a file with own-line alone; docs/TWIN-TUNING.md 6.115): its depth is taken as if it stood 3 ft farther off, the farthest that place can be behind it; where it is drawn stays the same. From some 40 ft every dot is
        // one pixel, and the haze in front would hide the wall. Drawn whole (doubt 1), it stands where it is
        if (weak && !loose && !gone && back > 0.0 && doubt < 0.5 && used > 0.5 && used < 3.5) { vec4 f = projectionMatrix * vec4(mv.xy, mv.z - back, 1.0); gl_Position.z = f.z / f.w * gl_Position.w; }
        gl_PointSize = clamp(size * px * (weak && doubt < 0.5 || loose && abs(doubt - 1.0) > 0.5 ? 1.0 : once ? 1.9 : 3.0) / max(d, 0.4), 1.0 * px, 14.0 * px);
      }`,
    fragmentShader: 'varying vec3 vC; void main() { gl_FragColor = vec4(vC, 1.0); }',
  };
  T.walks.forEach((w, q) => {
    const mat = new THREE.ShaderMaterial({ ...shader, uniforms: { ...uni, sheet: L.sheet, heard: { value: T.hdr.asked ? 1 : 0 }, back: { value: T.hdr.line ? 3 / FT : 0 }, wcol: { value: hex(WALK_COL[q % WALK_COL.length]) } } });
    let pts = null;
    if (w.n) {
      const geo = new THREE.BufferGeometry();
      geo.setAttribute('position', pos); geo.setAttribute('col', col); geo.setAttribute('used', used); geo.setAttribute('over', over); geo.setAttribute('seen', seen); geo.setAttribute('asked', asked);
      geo.setDrawRange(w.start, w.n); geo.boundingSphere = new THREE.Sphere();   // (never asked for: no walk is culled, and working it out reads every dot once a walk)
      pts = new THREE.Points(geo, mat); pts.frustumCulled = false; group.add(pts);
    }
    const planes = new THREE.Group(); planes.visible = false;
    for (const [pq, kind, xs] of T.hdr.planes) {
      if (pq !== q || xs.length < 9) continue;
      const v = []; for (let i = 0; i < xs.length; i += 3) v.push(new THREE.Vector3(xs[i] / 100, xs[i + 2] / 100, -xs[i + 1] / 100));
      const ln = new THREE.LineLoop(new THREE.BufferGeometry().setFromPoints(v), new THREE.LineBasicMaterial({ color: WALK_COL[q % WALK_COL.length], transparent: kind !== 2, opacity: kind === 2 ? 1 : 0.6 }));
      planes.add(ln);
    }
    group.add(planes);
    L.walks.push({ id: w.id, pts, planes });
  });
  // THE MAP'S SQUARES, flat on the ground, and the lidar's building outline over them
  const G = T.hdr.grid, [me, mn] = T.hdr.middle, cw = G.cellM;
  const plane = (rgba, y) => {
    const tex = new THREE.DataTexture(rgba, G.w, G.h, THREE.RGBAFormat); tex.magFilter = tex.minFilter = THREE.NearestFilter; tex.needsUpdate = true;
    const m = new THREE.Mesh(new THREE.PlaneGeometry(G.w * cw, G.h * cw), new THREE.MeshBasicMaterial({ map: tex, transparent: true, depthWrite: false, side: THREE.DoubleSide }));
    m.rotation.x = -Math.PI / 2;
    m.position.set((G.i0 + G.w / 2) * cw - me, y, -((G.j0 + G.h / 2) * cw - mn));
    group.add(m); return m;
  };
  const sq = new Uint8Array(G.w * G.h * 4);
  for (let i = 0; i < G.w * G.h; i++) { const c = SQUARE[T.grid[i]]; if (c) { sq[i * 4] = c[0]; sq[i * 4 + 1] = c[1]; sq[i * 4 + 2] = c[2]; sq[i * 4 + 3] = Math.round(c[3] * 150); } }
  const ol = new Uint8Array(G.w * G.h * 4);
  const lid = T.lidar, inL = (c, r) => c >= 0 && r >= 0 && c < G.w && r < G.h && lid[r * G.w + c] > 0;
  for (let r = 0; r < G.h; r++) for (let c = 0; c < G.w; c++) {
    if (!inL(c, r) || (inL(c - 1, r) && inL(c + 1, r) && inL(c, r - 1) && inL(c, r + 1))) continue;
    const i = (r * G.w + c) * 4; ol[i] = ol[i + 1] = ol[i + 2] = 255; ol[i + 3] = 230;
  }
  L.floor = plane(sq, -0.03); L.lidar = plane(ol, -0.01);
  return L;
}

/**
 * THE ROOF EDGES THE WALKS SAW, as bars (docs/TWIN-TUNING.md 6.87 (7)): roof-edges.json of the walk the map's update names
 * (mapwalks.json's edgesWalk; none named, nothing is asked for and no box is shown). The strokes are the map's
 * (roof-edges.js): whole where measured, dashes where carried on, dots over a gap, grey for a walk nobody can place for certain, a red mark
 * where another line stands beside, half as strong when kept from an earlier update; and the map's dark rim, under dashes
 * and dots too, or a white bar is lost on a white wall. A bar is 1.5 in thick, and never thinner on the screen than 2.5
 * pixels: from across the yard, where the page opens, 1.5 in is under one pixel of a phone. Drawn half a foot nearer the
 * eye than it stands, on the same spot of the screen, so that the eave's own points do not speckle it.
 */
async function roofEdges(T, tp, walk) {
  const res = await tp(walk, 'roof-edges.json', { cache: 'no-store' });
  const lines = res.ok ? edgeLines(await res.json().catch(() => null)) : [];
  if (!lines.length) return;
  const [me, mn] = T.hdr.middle, high = edgeHeights(T, lines), from = [], to = [], tint = [], thick = [], over = [];
  const bar = (p, q, l, rgb, w) => { from.push(p[0], p[2], -p[1]); to.push(q[0], q[2], -q[1]); tint.push(...rgb.map((v) => v / 255), looks(l).strong); thick.push(w); over.push(grey(l) ? 0 : l.earlier ? 1 : 2); };
  const drawn = lines.map((l, i) => high[i] && { ...l, at: [[l.a[0] - me, l.a[1] - mn, high[i][0]], [l.b[0] - me, l.b[1] - mn, high[i][1]]] }).filter(Boolean), lost = lines.length - drawn.length;
  // the rims first, then the strokes over them, then the marks (thick 2, 1 and 3: the shader's own sizes)
  for (const l of inOrder(drawn)) for (const r of l.runs) if (r.to > r.from) bar(along(l, r.from, ...l.at), along(l, r.to, ...l.at), l, [12, 16, 24], 2);
  for (const l of inOrder(drawn)) for (const s of strokes(l)) bar(along(l, s.from, ...l.at), along(l, s.to, ...l.at), l, looks(l).rgb, 1);
  for (const l of drawn) for (const ft of besides(l)) { const p = along(l, ft, ...l.at); bar(p, p, l, [255, 45, 45], 3); }
  const geo = new THREE.InstancedBufferGeometry(), box = new THREE.BoxGeometry(1, 1, 1);
  geo.index = box.index; geo.setAttribute('position', box.getAttribute('position'));
  const inst = (name, v, n) => geo.setAttribute(name, new THREE.InstancedBufferAttribute(new Float32Array(v), n));
  inst('from', from, 3); inst('to', to, 3); inst('tint', tint, 4); inst('thick', thick, 1); inst('over', over, 1); geo.instanceCount = thick.length;
  const mat = new THREE.ShaderMaterial({
    transparent: true,
    uniforms: { wide: { value: 1.5 / 12 * FOOT }, tall: { value: 1 } },
    vertexShader: `
      attribute vec3 from, to; attribute vec4 tint; attribute float thick, over; uniform float wide, tall; varying vec4 vC;
      void main() {
        vec3 mid = 0.5 * (from + to), d = to - from; float len = length(d);
        d = len > 1e-4 ? d / len : vec3(1.0, 0.0, 0.0);
        vec3 side = normalize(cross(d, vec3(0.0, 1.0, 0.0))), top = cross(side, d);
        float each = 2.0 / (projectionMatrix[1][1] * tall), px = each * max(0.05, -(viewMatrix * vec4(mid, 1.0)).z);   // metres a screen pixel there
        float w = max(wide * thick, (thick < 1.5 ? 2.5 : thick < 2.5 ? 5.0 : 5.5) * px);
        vec3 p = mid + d * position.x * max(len, w) + side * position.y * w + top * position.z * w;
        vC = tint;
        // toward the eye, by a bar's own thickness as seen there: the rim least, the stroke over it, the mark over both;
        // and a line of a laid walk over one of a walk that was not
        vec4 e = viewMatrix * vec4(p, 1.0); float far = max(0.05, length(e.xyz)), one = max(wide, 2.5 * each * far);
        e.xyz *= 1.0 - min(0.3, (0.15 + (1.5 * over + (thick < 1.5 ? 2.0 : thick < 2.5 ? 0.0 : 5.0)) * one) / far);
        gl_Position = projectionMatrix * e;
      }`,
    fragmentShader: 'varying vec4 vC; void main() { gl_FragColor = vC; }',
  });
  const mesh = new THREE.Mesh(geo, mat); mesh.frustumCulled = false; mesh.onBeforeRender = () => { mat.uniforms.tall.value = $('#stage').clientHeight || 1; };
  scene.add(mesh);
  $('#edges-box').hidden = false; $('#edges').addEventListener('change', (e) => { mesh.visible = e.target.checked; });
  $('#edges-say').hidden = false;
  $('#edges-say').textContent = edgeSays(lines) + (lost ? ` ${lost} of the ${lines.length} lines ${lost === 1 ? 'is' : 'are'} not drawn here: how high ${lost === 1 ? 'it stands' : 'they stand'} over the ground is not known.` : '');
}

function walkList(T) {
  const box = $('#walks');
  box.innerHTML = '';
  T.walks.forEach((w, q) => {
    const lab = document.createElement('label');
    const ms = Number(w.id);
    lab.innerHTML = `<input type="checkbox" ${w.n ? 'checked' : 'disabled'}> <i style="background:${WALK_COL[q % WALK_COL.length]}"></i> Walk ${q + 1} <span class="dim">${Number.isFinite(ms) && ms > 1e12 ? east(ms) : w.id} · ${w.n.toLocaleString()} points${w.built ? '' : ' · its built things left out of the map'}</span>`;
    lab.querySelector('input').addEventListener('change', (e) => show(w.id, e.target.checked));
    lab.querySelector('input').dataset.walk = w.id; box.append(lab);
  });
}
const planesOn = () => $('#planes').checked;
function show(id, on) { for (const L of layers) for (const o of L.walks) if (o.id === id) { if (o.pts) o.pts.visible = on; o.planes.visible = on && planesOn(); } ground?.refresh(); }

function controlsUi(T) {
  const each = (f) => f(uni);      // (one set for every walk of every map)
  const boxes = () => [...document.querySelectorAll('#walks input')];
  $('#all').addEventListener('click', () => boxes().forEach((b) => { if (!b.disabled) { b.checked = true; show(b.dataset.walk, true); } }));
  $('#none').addEventListener('click', () => boxes().forEach((b) => { b.checked = false; show(b.dataset.walk, false); }));
  $('#colour').addEventListener('change', (e) => { each((u) => { u.mode.value = Number(e.target.value); }); legend(); });
  $('#used').addEventListener('change', (e) => each((u) => { u.usedOnly.value = e.target.checked ? 1 : 0; }));
  $('#floor').addEventListener('change', (e) => { for (const L of layers) L.floor.visible = e.target.checked; });
  $('#lidar').addEventListener('change', (e) => { for (const L of layers) L.lidar.visible = e.target.checked; });
  $('#planes').addEventListener('change', () => boxes().forEach((b) => show(b.dataset.walk, b.checked)));
  $('#size').addEventListener('input', (e) => each((u) => { u.size.value = Number(e.target.value); }));
  const hm = () => { const v = Number($('#hmax').value); const top = v >= 61; each((u) => { u.hmax.value = top ? 1e6 : v / FT; }); $('#hmax-say').textContent = top ? 'nothing hidden' : `${v} ft up`; };
  $('#hmax').addEventListener('input', hm);
  // SEEN BY (the owner, 2026-11-30: "the consensus gets clearer the more dots accumulate in the same spot"): a point
  // stays only if at least this many pictures, of any walk, put a point in its 1 ft block
  const sm = () => { const v = Number($('#smin').value); each((u) => { u.smin.value = v; }); ground?.refresh(); $('#smin-say').textContent = v <= 1 ? 'every point' : `${v} photos or more`; };
  if (!T.hdr.seen) { $('#smin').disabled = true; $('#smin-say').textContent = 'not in this file yet'; } else $('#smin').addEventListener('input', sm);
  // what the other looks at a dot's place do not bear out (v4 of the file): only offered where the file says it
  if (T.hdr.asked) {
    $('#doubt-row').hidden = false; $('#doubt').addEventListener('change', (e) => each((u) => { u.doubt.value = Number(e.target.value); ground?.refresh(); }));
    let k = 0; for (let i = 0; i < (T.asked?.length || 0); i++) if (T.asked[i] < 100) k++;
    if (T.asked) $('#doubt-say').textContent = `${Math.round(100 * k / Math.max(1, T.asked.length))}% of the dots are ones most other looks don't agree with; the ones only one look ever saw are drawn half way, and "only confirmed dots" leaves those of walls and ground out too${T.hdr.line ? '. Faint: other looks did not see it there, or a better place stands on its own line of sight' : ''}`;
  }
}

function legend() {
  const m = Number($('#colour').value), sw = (c, t) => `<span><i style="background:${c}"></i>${t}</span>`;
  const kinds = ['none', 'turf', 'low plants', 'porous', 'paved', 'rock', 'tree', 'other', 'built', 'floor', 'roof from under', 'pool'];
  const pts = m === 0 ? 'Points: the photos\' own colour. ' : m === 1 ? 'Points: each walk its colour (the boxes above). ' : m === 2 ? `Points: ${kinds.map((k, i) => sw(KIND_COL[i], k)).join('')}` : m === 3 ? `Points: ${USED.map(([t, c]) => sw(c, t)).join('')}`
    : `Points: ${sw('#4aff66', "a tree, by the phone's own depth")}${sw('#38bdf8', 'a tree past 13 ft, by the phone\'s own depth, where four pictures or more agree')}${sw('#facc15', "a tree placed along a picture's line (none since 2 Dec)")}${sw('#fb923c', 'an evergreen, by the labeller\'s own name')}${sw('#4d6b33', 'low plants')}${sw('#2b303d', 'everything else')}`;
  const sqs = Object.entries(SQUARE_NAME).map(([k, t]) => sw(`rgb(${SQUARE[k].slice(0, 3).join(',')})`, t)).join('');
  $('#legend').innerHTML = `<div>${pts}</div><div style="margin-top:4px">Squares underneath: ${sqs}${sw('#fff', "the lidar's building outline")}</div>`;
}

main().catch((e) => { $('#status').textContent = `Could not show it: ${e.message || e}`; });
