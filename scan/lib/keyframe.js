/**
 * A PICTURE'S DEPTH AND LABELS, PUT INTO THE PICTURE'S OWN FRAME (core session, 2026-12-13).
 *
 * The owner, 2026-12-13, of a picture's points sitting "about a degree" off the picture: "Are you sure it's not that
 * the photos and the AR at the same moment are suffering some sort of lag?" It was. A kept picture carries the pose of
 * the camera frame it came from, but the depth and label grids kept with it (key-NNNN.rdepth, .depth, .sdepth, .sem)
 * were read from the latest DEPTH snapshot, a different camera frame, and written cell for cell as though the two
 * were one. Measured on the walk of 2026-12-09 (scan/tools/lag_study.py; docs/SCAN-PLAN.md 193): the phone had turned
 * 4.8 degrees in the middle between the two (10.6 on a fifth of pictures) and moved 9 in.
 *
 * Here the depth snapshot's cells are moved into the picture's frame: a cell with a depth is a point in the world,
 * and goes to the picture's cell it is seen in, with its distance from the PICTURE'S camera; a cell with no depth
 * (the sky) is a direction, and is turned. Matrices are column-major, as WebGL and ARCore give them; a view matrix
 * takes the session's frame to the camera's.
 */


/** The inverse of a 4 x 4 (column-major), or null. */
export function invert(m) {
  const a = Array.from(m), n = 4, I = [1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1];
  const A = (r, c) => a[c * 4 + r], B = (r, c) => I[c * 4 + r];
  const setA = (r, c, v) => { a[c * 4 + r] = v; }, setB = (r, c, v) => { I[c * 4 + r] = v; };
  for (let c = 0; c < n; c++) {
    let p = c;
    for (let r = c + 1; r < n; r++) if (Math.abs(A(r, c)) > Math.abs(A(p, c))) p = r;
    if (Math.abs(A(p, c)) < 1e-12) return null;
    if (p !== c) for (let k = 0; k < n; k++) { const t = A(c, k); setA(c, k, A(p, k)); setA(p, k, t); const u = B(c, k); setB(c, k, B(p, k)); setB(p, k, u); }
    const d = A(c, c);
    for (let k = 0; k < n; k++) { setA(c, k, A(c, k) / d); setB(c, k, B(c, k) / d); }
    for (let r = 0; r < n; r++) if (r !== c) { const f = A(r, c); if (f) for (let k = 0; k < n; k++) { setA(r, k, A(r, k) - f * A(c, k)); setB(r, k, B(r, k) - f * B(c, k)); } }
  }
  return I;
}

/** A camera's place in the session's frame, from its view matrix. */
export function centreOf(view) {
  const v = view;
  return { x: -(v[0] * v[12] + v[1] * v[13] + v[2] * v[14]), y: -(v[4] * v[12] + v[5] * v[13] + v[6] * v[14]), z: -(v[8] * v[12] + v[9] * v[13] + v[10] * v[14]) };
}

/** The angle between two view matrices' pointing, degrees. */
export function turnBetween(va, vb) {
  let tr = 0;
  for (let r = 0; r < 3; r++) for (let c = 0; c < 3; c++) tr += va[c * 4 + r] * vb[c * 4 + r];
  return (Math.acos(Math.min(1, Math.max(-1, (tr - 1) / 2))) * 180) / Math.PI;
}

/**
 * src: { at(x, y) -> {x, y, z} | null, conf?(x, y), label?(x, y) -> any, labelConf?(x, y) } over the DEPTH frame's
 *      screen (x, y in 0..1, y down).
 * from: { view, proj } of the depth frame; to: { view, proj } of the picture's frame.
 * -> { dist: Float32Array (m from the picture's camera; 0 none), conf: Float32Array | null, label: Array | null,
 *      labelConf: Float32Array | null, n (cells with a distance), lost (source points that fell outside the picture) }
 */
export function intoPicture(src, from, to, nx, ny, { far = 65, near = 0 } = {}) {
  const N = nx * ny, dist = new Float32Array(N), conf = src.conf ? new Float32Array(N) : null;
  const label = src.label ? new Array(N).fill(null) : null, labelConf = src.labelConf ? new Float32Array(N) : null;
  const iPt = invert(to.proj), iVt = invert(to.view), C = centreOf(to.view);
  if (!iPt || !iVt) return null;
  /* No small lists are made for each cell (2026-12-30; docs/SCAN-PLAN.md 214): four a cell, 9,216 cells and three grids a
     picture were a large part of what this cost the phone. The sums and their order are what they were, so the
     answers are the same to the last bit (scan/test/keyframe.test.js). A place is left in pu, pv. */
  const V = Array.from(to.view), P = Array.from(to.proj), FV = Array.from(from.view), FP = Array.from(from.proj);
  let pu = 0, pv = 0;
  const VP = (p) => {
    const { x, y, z } = p;
    const c0 = V[0] * x + V[4] * y + V[8] * z + V[12] * 1, c1 = V[1] * x + V[5] * y + V[9] * z + V[13] * 1, c2 = V[2] * x + V[6] * y + V[10] * z + V[14] * 1, c3 = V[3] * x + V[7] * y + V[11] * z + V[15] * 1;
    const q3 = P[3] * c0 + P[7] * c1 + P[11] * c2 + P[15] * c3;
    if (!(q3 > 1e-6)) return false;
    pu = ((P[0] * c0 + P[4] * c1 + P[8] * c2 + P[12] * c3) / q3 + 1) / 2;
    pv = (1 - (P[1] * c0 + P[5] * c1 + P[9] * c2 + P[13] * c3) / q3) / 2;
    return true;
  };
  // 1. THE DIRECTIONS (labels, and where to look for a point when none lands in a cell): each cell of the picture,
  //    as a direction in the world, seen in the depth frame as though both cameras stood in one place
  const back = new Int32Array(N).fill(-1), sx = new Float32Array(N), sy = new Float32Array(N);
  for (let j = 0; j < ny; j++) for (let i = 0; i < nx; i++) {
    const u = (2 * (i + 0.5)) / nx - 1, v = 1 - (2 * (j + 0.5)) / ny;
    const a3 = iPt[3] * u + iPt[7] * v + iPt[11] * -1 + iPt[15] * 1, b3 = iPt[3] * u + iPt[7] * v + iPt[11] * 1 + iPt[15] * 1;
    const d0 = (iPt[0] * u + iPt[4] * v + iPt[8] * 1 + iPt[12] * 1) / b3 - (iPt[0] * u + iPt[4] * v + iPt[8] * -1 + iPt[12] * 1) / a3;
    const d1 = (iPt[1] * u + iPt[5] * v + iPt[9] * 1 + iPt[13] * 1) / b3 - (iPt[1] * u + iPt[5] * v + iPt[9] * -1 + iPt[13] * 1) / a3;
    const d2 = (iPt[2] * u + iPt[6] * v + iPt[10] * 1 + iPt[14] * 1) / b3 - (iPt[2] * u + iPt[6] * v + iPt[10] * -1 + iPt[14] * 1) / a3;
    const w0 = iVt[0] * d0 + iVt[4] * d1 + iVt[8] * d2 + iVt[12] * 0, w1 = iVt[1] * d0 + iVt[5] * d1 + iVt[9] * d2 + iVt[13] * 0, w2 = iVt[2] * d0 + iVt[6] * d1 + iVt[10] * d2 + iVt[14] * 0;
    const e0 = FV[0] * w0 + FV[4] * w1 + FV[8] * w2 + FV[12] * 0, e1 = FV[1] * w0 + FV[5] * w1 + FV[9] * w2 + FV[13] * 0, e2 = FV[2] * w0 + FV[6] * w1 + FV[10] * w2 + FV[14] * 0;
    const q3 = FP[3] * e0 + FP[7] * e1 + FP[11] * e2 + FP[15] * 0;
    if (!(q3 > 1e-6)) continue;
    const x = ((FP[0] * e0 + FP[4] * e1 + FP[8] * e2 + FP[12] * 0) / q3 + 1) / 2, y = (1 - (FP[1] * e0 + FP[5] * e1 + FP[9] * e2 + FP[13] * 0) / q3) / 2;
    if (x < 0 || y < 0 || x >= 1 || y >= 1) continue;
    const k = j * nx + i;
    back[k] = 1; sx[k] = x; sy[k] = y;
    if (label) label[k] = src.label(x, y);
    if (labelConf) labelConf[k] = src.labelConf(x, y) ?? 0;
  }
  // 2. THE POINTS: each cell of the depth frame with a depth, to the picture's cell it is seen in; the nearest wins
  let lost = 0;
  const put = (k, d, x, y) => {
    if (dist[k] && dist[k] <= d) return;
    dist[k] = d;
    if (conf) conf[k] = src.conf(x, y) ?? 0;
    if (label) label[k] = src.label(x, y);
    if (labelConf) labelConf[k] = src.labelConf(x, y) ?? 0;
  };
  const dOf = (p) => Math.hypot(p.x - C.x, p.y - C.y, p.z - C.z);
  for (let j = 0; j < ny; j++) for (let i = 0; i < nx; i++) {
    const x = (i + 0.5) / nx, y = (j + 0.5) / ny, p = src.at(x, y);
    if (!p) continue;
    const d = dOf(p);
    if (!VP(p) || pu < 0 || pv < 0 || pu >= 1 || pv >= 1) { lost++; continue; }
    if (!(d > near && d < far)) continue;
    put(Math.floor(pv * ny) * nx + Math.floor(pu * nx), d, x, y);
  }
  // 3. THE GAPS a turn leaves between the cells points landed in: the point the cell's own direction looks at, kept
  //    only if it is seen within a cell of there from the picture's camera (a near thing moves with the step too)
  for (let k = 0; k < N; k++) {
    if (dist[k] || back[k] < 0) continue;
    const p = src.at(sx[k], sy[k]);
    if (!p) continue;
    const d = dOf(p);
    if (!VP(p) || !(d > near && d < far)) continue;
    const i = k % nx, j = (k - i) / nx;
    if (Math.abs(pu * nx - (i + 0.5)) <= 1 && Math.abs(pv * ny - (j + 0.5)) <= 1) put(k, d, sx[k], sy[k]);
  }
  let n = 0;
  for (let k = 0; k < N; k++) if (dist[k]) n++;
  return { dist, conf, label, labelConf, n, lost };
}

/** A short memory of the camera frames the page was given, by their time: the frame a depth snapshot came from is
 *  looked up in it. */
export function frameRing(size = 90) {
  const ring = [];
  return {
    add(t, view, proj) { if (t == null || !view || !proj) return; ring.push({ t, view: Float32Array.from(view), proj: Float32Array.from(proj) }); if (ring.length > size) ring.shift(); },
    /** The frame at time t (within tol, the units of t), or null. */
    at(t, tol = 1) { if (t == null) return null; let best = null, bd = Infinity; for (const r of ring) { const d = Math.abs(r.t - t); if (d < bd) { bd = d; best = r; } } return best && bd <= tol ? best : null; },
  };
}
