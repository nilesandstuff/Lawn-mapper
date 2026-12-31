/**
 * A WALK PLACED BY AN EARLIER WALK, BY ITS SHAPE (core session, 2026-11-09; SCAN-H32). The owner: "it should be much
 * easier to match the 3d points taken from a phone to the 3d points taken on the same phone." On the three walks of
 * SCAN-H30 the shapes placed four of six pairs at 2.1-3.7 ft with no lidar and no marks, and the share of points
 * landed told the good from the bad on all six (0.37-0.46 against 0.22-0.25).
 *
 * THE REFERENCE: a walk placed by its marks, its depth points carried onto the map (east, north metres round the map's
 * origin, and the walk's own height), the standing things (0.3-4 m over its ground: walls, fences, shrubs, trunks)
 * apart from the ground. Kept per map on the scan site (GET /api/scan/reference?map=), made by
 * scan/tools/reference-build.mjs from a twin.
 *
 * THE FIX: the standing things of this walk so far as a plan, matched against the reference's at every turn (TURN_STEP
 * degrees) by correlation, so no start is needed; the best few refined by ICP in 3D with the ground (four degrees of
 * freedom); the one that lands the most points within LAND_M of the reference's kept, and used only when that share
 * is GATE or more. The same steps as scan/tools/walk_fix_study.py's shapes (small_gicp's GICP there, plain
 * point-to-point ICP here, which a phone can run).
 *
 * Pure: no DOM, no fetch. Points are [u, v, y]: the session's plan (x, -z) and its height y.
 */

export const STAND = [0.3, 4.0];        // m over the phone's ground: standing things
export const SEARCH_CELL = 0.5;          // m: the correlation's cells (run 224: 0.5 m placed 5 of 6 pairs at 1.9-4.3 ft,
                                         // 1 m put one at 7.4 ft; 3-11 s a match on the runner's CPU)
export const TURN_STEP = 4;              // degrees between turns tried
export const MARGIN = 30;                // m round the reference the walk may fall
export const CANDIDATES = 8;             // the best turns refined
/* THE NEXT BEST MUST BE CLEARLY WORSE (2026-11-22, runs 490-491). Of the placements the page would have used, the
   right ones landed 0.10-0.20 more of the walk than the next best place; the wrong ones (50-95 ft out) 0.001-0.05,
   bar one. A fix is used only with this much of a lead. */
export const LEAD = 0.1;
export const LAND_M = 0.3;               // m: a point this near the reference's has landed
export const GATE = 0.3;                 // the landed share a fix needs (SCAN-H32: 0.37-0.46 good, 0.22-0.25 wrong)
export const STAND_GATE = 0.12;          // and of the standing things alone: flat ground lands anywhere on a flat lot
                                         // (run 224, the five good: all 0.33-0.41, standing 0.13-0.24; the one refused 0.24)
export const MIN_STAND = 600;            // standing cells (20 cm) the walk needs before a match is tried
export const VOX = 0.2;                  // m: points kept one to a cell this size
const MAX_STAND = 60000, MAX_GROUND = 30000;

const MAGIC = 0x46455257;                // 'WREF'

/* ------------------------------------------------------------- geometry */
export const place = (T, u, v) => {
  const k = T.s ?? 1, c = Math.cos(T.theta) * k, s = Math.sin(T.theta) * k;
  return [c * u - s * v + T.tx, s * u + c * v + T.ty];
};

/** One turn and shift taking a onto b (both [[x, y]]), least squares. */
export function fitRigid(a, b) {
  const n = a.length;
  let ax = 0, ay = 0, bx = 0, by = 0;
  for (let i = 0; i < n; i++) { ax += a[i][0]; ay += a[i][1]; bx += b[i][0]; by += b[i][1]; }
  ax /= n; ay /= n; bx /= n; by /= n;
  let sxx = 0, sxy = 0;
  for (let i = 0; i < n; i++) {
    const p = a[i][0] - ax, q = a[i][1] - ay, r = b[i][0] - bx, t = b[i][1] - by;
    sxx += p * r + q * t; sxy += p * t - q * r;
  }
  const th = Math.atan2(sxy, sxx), c = Math.cos(th), s = Math.sin(th);
  return { theta: th, tx: bx - (c * ax - s * ay), ty: by - (s * ax + c * ay), s: 1 };
}

/* THE PHONE'S OWN SCALE (2026-11-16, the owner's walk at home: three roof corners 70 to 172 ft apart all came out
   2-4% SHORTER as walked than on the lidar outline, -3.0, -5.3 and -2.8 ft; a phone with no depth sensor under-measures
   distance by a few per cent, and a fit that may only turn and shift turned that into 5 ft of disagreement and threw
   good corners out). One turn, shift and SCALE taking a onto b, the scale held within 1 +/- MAX_SCALE, and only when
   the points are spread SCALE_SPREAD_M or more (closer, the scale is noise): else the rigid fit. */
export const MAX_SCALE = 0.07, SCALE_SPREAD_M = 15;
export function fitSimilar(a, b) {
  const n = a.length;
  let spread = 0;
  for (let i = 0; i < n; i++) for (let j = i + 1; j < n; j++) spread = Math.max(spread, Math.hypot(b[i][0] - b[j][0], b[i][1] - b[j][1]));
  if (n < 3 || spread < SCALE_SPREAD_M) return fitRigid(a, b);
  let ax = 0, ay = 0, bx = 0, by = 0;
  for (let i = 0; i < n; i++) { ax += a[i][0]; ay += a[i][1]; bx += b[i][0]; by += b[i][1]; }
  ax /= n; ay /= n; bx /= n; by /= n;
  let sxx = 0, sxy = 0, sa = 0;
  for (let i = 0; i < n; i++) {
    const p = a[i][0] - ax, q = a[i][1] - ay, r = b[i][0] - bx, t = b[i][1] - by;
    sxx += p * r + q * t; sxy += p * t - q * r; sa += p * p + q * q;
  }
  const th = Math.atan2(sxy, sxx), k = Math.min(1 + MAX_SCALE, Math.max(1 - MAX_SCALE, Math.hypot(sxx, sxy) / (sa || 1)));
  const c = Math.cos(th) * k, s = Math.sin(th) * k;
  return { theta: th, tx: bx - (c * ax - s * ay), ty: by - (s * ax + c * ay), s: k };
}

const thinTo = (a, n) => (a.length <= n ? a : a.filter((_, i) => i % Math.ceil(a.length / n) === 0));
const median = (a) => { if (!a.length) return NaN; const s = Float64Array.from(a).sort(); return s[s.length >> 1]; };

/** Points kept one to a VOX cell (the first), as [u, v, y]. */
export function voxel(points, vox = VOX) {
  const seen = new Set(), out = [];
  for (const p of points) {
    const k = `${Math.floor(p[0] / vox)},${Math.floor(p[1] / vox)},${Math.floor(p[2] / vox)}`;
    if (seen.has(k)) continue;
    seen.add(k); out.push(p);
  }
  return out;
}

/* ------------------------------------------------------------- may this walk be a reference? */
export const REF_AGREE_M = 0.3;          // 1 ft: how well a walk's marks must agree with the map for it to be kept

/**
 * THE WALK'S OWN PLACEMENT, GOOD ENOUGH TO PLACE THE NEXT WALK? (the owner, 2026-11-11: a first walk makes the
 * reference by itself, with nobody looking at it first, so this is the only gate.) marks: locate.js L.marks. Roof
 * corners (by: 'ROOF') alone when there are two or more of them, their place being the lidar's own; otherwise every
 * mark, three or more. The latest mark of each point.
 *   three or more: one turn and shift through them; every mark within REF_AGREE_M of its place.
 *   two: nothing to spare, so the one thing that can be checked is: the distance between the two as marked against
 *        the distance between them on the map, within REF_AGREE_M.
 * -> { ok, T, n, roof, worstM, why }
 */
export function referenceFit(marks) {
  const last = new Map(); for (const m of marks || []) if (m.ar && m.map) last.set(m.id, m);
  const all = [...last.values()], roofs = all.filter((m) => m.by === 'ROOF');
  const use = roofs.length >= 2 ? roofs : all, roof = roofs.length >= 2;
  if (use.length < 2 || (!roof && use.length < 3)) return { ok: false, n: use.length, roof, why: roof ? 'fewer than two roof corners marked' : `only ${use.length} mark${use.length === 1 ? '' : 's'}: two roof corners or three marks are needed` };
  const T = fitRigid(use.map((m) => m.ar), use.map((m) => m.map));
  let worst = 0;
  if (use.length === 2) worst = Math.abs(Math.hypot(use[0].ar[0] - use[1].ar[0], use[0].ar[1] - use[1].ar[1]) - Math.hypot(use[0].map[0] - use[1].map[0], use[0].map[1] - use[1].map[1]));
  else for (const m of use) { const p = place(T, m.ar[0], m.ar[1]); worst = Math.max(worst, Math.hypot(p[0] - m.map[0], p[1] - m.map[1])); }
  const apart = Math.max(...use.flatMap((a) => use.map((b) => Math.hypot(a.map[0] - b.map[0], a.map[1] - b.map[1]))));
  if (apart < 3) return { ok: false, T, n: use.length, roof, worstM: worst, why: 'the marks are within 10 ft of each other: too close together to turn the walk by' };
  if (worst > REF_AGREE_M) return { ok: false, T, n: use.length, roof, worstM: worst, why: use.length === 2 ? `the two corners are ${(worst * 3.281).toFixed(1)} ft further apart or nearer as marked than on the lidar` : `a mark is ${(worst * 3.281).toFixed(1)} ft from its place after the best fit` };
  return { ok: true, T, n: use.length, roof, worstM: worst, why: null };
}

/* ------------------------------------------------------------- the reference */
/**
 * A reference from a walk placed by its marks: stand and ground [[u, v, y]] in its session, T its marks' turn and
 * shift. -> { stand: Float32Array [e, n, y, ...], ground: Float32Array, at }
 */
export function buildRef({ stand, ground }, T, at = Date.now()) {
  const out = (pts, max) => {
    const kept = thinTo(voxel(pts), max), a = new Float32Array(kept.length * 3);
    kept.forEach((p, i) => { const [e, n] = place(T, p[0], p[1]); a[i * 3] = e; a[i * 3 + 1] = n; a[i * 3 + 2] = p[2]; });
    return a;
  };
  return { stand: out(stand, MAX_STAND), ground: out(ground, MAX_GROUND), at };
}

/**
 * The reference as bytes: 'WREF', u32 version, u32 stand count, u32 ground count, f64 at, then (version 2) u32 the
 * length of a JSON note and the note padded to 4 bytes, then the points.
 *
 * VERSION 2: THE SHAPE AND WHERE IT IS ARE KEPT APART (the owner, 2026-11-16: "The shape of a lawn (the mesh) and the
 * literal position of the lawn in the world are 2 different things. The uncertainty lies in the intersection of
 * those 2. So we should treat them as separate things, so error in one doesn't poison the other"). The points are the
 * yard's SHAPE, in a frame of their own; the note carries P, the turn and shift that puts that shape on the map, and
 * `seen`, every reading of P a walk's roof corners have given (refkeep.js). A later walk is matched to the shape
 * (shapeFix), which never moves the shape on the map; its roof corners give one more reading of P, which never bends
 * the shape. Version 1 files (the points already on the map) read as P = no turn, no shift.
 */
/* VERSION 3: HOW MANY WALKS VOUCH FOR EACH POINT (2026-11-25; the owner: the reference is "the accumulation of every
   walk without the uncertain parts"). After the points, one byte a point (standing, then ground): the walks that put a
   point within LAND_M of it (refkeep.js mergeCounted); then one byte a point: the walks that looked where it is and
   saw nothing there. A file without them (versions 1 and 2) reads as every point on one walk's word, none missed. */
export const hitsOf = (ref) => ({ stand: ref.standHits || new Uint8Array(ref.stand.length / 3).fill(1), ground: ref.groundHits || new Uint8Array(ref.ground.length / 3).fill(1) });
/** The reference with only the points `min` walks or more vouch for, when that leaves `minStand` standing points or
 *  more; else the reference as it is. -> { ...ref, trusted: true | false } */
export function trustedRef(ref, min = 2, minStand = 3000) {
  if (!ref?.standHits) return { ...ref, trusted: false };
  const pick = (a, h) => { const out = []; for (let i = 0; i < h.length; i++) if (h[i] >= min) out.push(a[i * 3], a[i * 3 + 1], a[i * 3 + 2]); return Float32Array.from(out); };
  const stand = pick(ref.stand, ref.standHits);
  if (stand.length / 3 < minStand) return { ...ref, trusted: false };
  const ground = pick(ref.ground, ref.groundHits);
  return { ...ref, stand, ground, standHits: null, groundHits: null, standMiss: null, groundMiss: null, trusted: true };
}
export function encodeRef(ref) {
  const ns = ref.stand.length / 3, ng = ref.ground.length / 3;
  const counted = !!(ref.standHits && ref.groundHits && ref.standHits.length === ns && ref.groundHits.length === ng);
  const note = new TextEncoder().encode(JSON.stringify({ P: ref.P || { theta: 0, tx: 0, ty: 0 }, seen: ref.seen || [], pivot: ref.pivot || null, walks: ref.walks || 1, phone: Number.isFinite(ref.phone) ? ref.phone : null }));
  const pad = (4 - (note.length % 4)) % 4, off = 28 + note.length + pad;
  const buf = new ArrayBuffer(off + (ns + ng) * 12 + (counted ? 2 * (ns + ng) : 0)), dv = new DataView(buf);
  dv.setUint32(0, MAGIC, true); dv.setUint32(4, counted ? 3 : 2, true); dv.setUint32(8, ns, true); dv.setUint32(12, ng, true);
  dv.setFloat64(16, ref.at || 0, true);
  dv.setUint32(24, note.length, true);
  new Uint8Array(buf, 28, note.length).set(note);
  const f = new Float32Array(buf, off, (ns + ng) * 3);
  f.set(ref.stand, 0); f.set(ref.ground, ns * 3);
  if (counted) {
    const c = new Uint8Array(buf, off + (ns + ng) * 12);
    c.set(ref.standHits, 0); c.set(ref.groundHits, ns);
    c.set(ref.standMiss || new Uint8Array(ns), ns + ng); c.set(ref.groundMiss || new Uint8Array(ng), 2 * ns + ng);
  }
  return new Uint8Array(buf);
}
export function decodeRef(bytes) {
  const u0 = bytes instanceof Uint8Array ? bytes : new Uint8Array(bytes);
  const u = u0.byteOffset % 4 === 0 ? u0 : u0.slice();
  const dv = new DataView(u.buffer, u.byteOffset, u.byteLength);
  if (u.length < 24 || dv.getUint32(0, true) !== MAGIC) return null;
  const ver = dv.getUint32(4, true), ns = dv.getUint32(8, true), ng = dv.getUint32(12, true);
  let off = 24, note = {};
  if (ver >= 2) {
    if (u.length < 28) return null;
    const n = dv.getUint32(24, true);
    if (u.length < 28 + n) return null;
    try { note = JSON.parse(new TextDecoder().decode(u.subarray(28, 28 + n))); } catch { return null; }
    off = 28 + n + ((4 - (n % 4)) % 4);
  }
  if (u.length < off + (ns + ng) * 12) return null;
  const f = new Float32Array(u.buffer, u.byteOffset + off, (ns + ng) * 3);
  let counts = {};
  if (ver >= 3 && u.length >= off + (ns + ng) * 14) {
    const c = u.subarray(off + (ns + ng) * 12, off + (ns + ng) * 14);
    counts = { standHits: c.slice(0, ns), groundHits: c.slice(ns, ns + ng), standMiss: c.slice(ns + ng, 2 * ns + ng), groundMiss: c.slice(2 * ns + ng) };
  }
  return { ...counts, stand: f.slice(0, ns * 3), ground: f.slice(ns * 3), at: dv.getFloat64(16, true), P: note.P || { theta: 0, tx: 0, ty: 0 }, seen: note.seen || [], pivot: note.pivot || null, walks: note.walks || 1, phone: Number.isFinite(note.phone) ? note.phone : null };
}

/* TWO IN A ROW (2026-11-22, run 493). Even stretched, with a lead and a GPS bound, a short walk was once called PLACED
   78 ft from the truth (landed 0.43 against 0.30). A wrong answer does not last: matched again with more of the walk
   it lands somewhere else, while a right one stays put (8, 15, 30 in; then 4, 17, 27; then 7, 13, 26). So a fix is
   USED only when the one before it, made with less of the walk, put the walk in the same place. sameFix: two fits
   put `at` (a point in the walk's own frame: where the phone is) within `m` of each other and turn alike. */
export const SAME_M = 1.5, SAME_DEG = 4;
export function sameFix(A, B, at = [0, 0], { m = SAME_M, deg = SAME_DEG } = {}) {
  if (!A || !B) return false;
  const a = place(A, at[0], at[1]), b = place(B, at[0], at[1]);
  const turn = Math.abs((((A.theta - B.theta) * 180) / Math.PI + 540) % 360 - 180);
  return Math.hypot(a[0] - b[0], a[1] - b[1]) <= m && turn <= deg;
}

/* WHERE BOTH LOOKED, DID THEY SEE THE SAME THING? (2026-12-25.) What a placement is asked when nothing else vouches for it: half a metre at a time,
   refkeep.js placeByShape says why, and what these numbers were measured on. */
export const SPOKEN = 0.8, ENOUGH = 80, CLEAR = 0.1;
const SQUARE_M = 0.5;
/** a, b: { stand, ground } [[e, n, y]] in one frame. -> { yes, no, blind, share } */
export function spokenFor(a, b) {
  const L = LAND_M, sq = (p) => `${Math.floor(p[0] / SQUARE_M)},${Math.floor(p[1] / SQUARE_M)}`, out = { yes: 0, no: 0, blind: 0 };
  for (const [X, Y] of [[a, b], [b, a]]) {
    const near3 = new Map(), looked = new Map(), squares = new Map();
    for (const p of Y.stand) { const k = `${Math.floor(p[0] / L)},${Math.floor(p[1] / L)},${Math.floor(p[2] / L)}`; let l = near3.get(k); if (!l) near3.set(k, (l = [])); l.push(p); }
    for (const l of [Y.stand, Y.ground]) for (const p of l) looked.set(sq(p), (looked.get(sq(p)) || 0) + 1);
    const lands = (p) => {
      const [i, j, h] = p.map((v) => Math.floor(v / L));
      for (let x = -1; x <= 1; x++) for (let y = -1; y <= 1; y++) for (let z = -1; z <= 1; z++) for (const q of near3.get(`${i + x},${j + y},${h + z}`) || []) if ((q[0] - p[0]) ** 2 + (q[1] - p[1]) ** 2 + (q[2] - p[2]) ** 2 < L * L) return true;
      return false;
    };
    for (const p of X.stand) { const k = sq(p); let s = squares.get(k); if (!s) squares.set(k, (s = [0, 0])); s[0]++; if (lands(p)) s[1]++; }
    for (const [k, [n, on]] of squares) { if (n < 3) continue; if ((looked.get(k) || 0) < 2) out.blind++; else if (on >= n / 2) out.yes++; else out.no++; }
  }
  return { ...out, share: out.yes / Math.max(1, out.yes + out.no) };
}

/* ------------------------------------------------------------- FFT (radix 2) */
function fft1(re, im, inverse) {
  const n = re.length;
  for (let i = 1, j = 0; i < n; i++) {
    let bit = n >> 1;
    for (; j & bit; bit >>= 1) j ^= bit;
    j ^= bit;
    if (i < j) { let t = re[i]; re[i] = re[j]; re[j] = t; t = im[i]; im[i] = im[j]; im[j] = t; }
  }
  for (let len = 2; len <= n; len <<= 1) {
    const ang = (2 * Math.PI / len) * (inverse ? 1 : -1), wr = Math.cos(ang), wi = Math.sin(ang);
    for (let i = 0; i < n; i += len) {
      let cr = 1, ci = 0;
      for (let k = 0; k < len / 2; k++) {
        const a = i + k, b = a + len / 2;
        const xr = re[b] * cr - im[b] * ci, xi = re[b] * ci + im[b] * cr;
        re[b] = re[a] - xr; im[b] = im[a] - xi; re[a] += xr; im[a] += xi;
        const t = cr * wr - ci * wi; ci = cr * wi + ci * wr; cr = t;
      }
    }
  }
}
/** In place 2D FFT of an N x N grid (rows of N), N a power of two. */
function fft2(re, im, N, inverse = false) {
  const r = new Float64Array(N), i_ = new Float64Array(N);
  for (let y = 0; y < N; y++) {
    const o = y * N;
    for (let x = 0; x < N; x++) { r[x] = re[o + x]; i_[x] = im[o + x]; }
    fft1(r, i_, inverse);
    for (let x = 0; x < N; x++) { re[o + x] = r[x]; im[o + x] = i_[x]; }
  }
  for (let x = 0; x < N; x++) {
    for (let y = 0; y < N; y++) { r[y] = re[y * N + x]; i_[y] = im[y * N + x]; }
    fft1(r, i_, inverse);
    for (let y = 0; y < N; y++) { re[y * N + x] = r[y]; im[y * N + x] = i_[y]; }
  }
}

/** The same score as the two FFTs give, for one placement at a time. A: the reference's plan less its mean, nxA by nyA in rows of N, nothing outside it.
 *  -> (W, nW, meanW) => (row, column) => the sum over the walk's nW by nW plan of (W - meanW) x A, the walk's corner at that row and column. */
export const AT_MOST = 60;      // times N x N: where a score at a time costs as much as the FFTs (about 130 by the clock here)
function placesNear(A, N, nxA, nyA) {
  // the sum of A over any box, from its corners
  const n1 = nxA + 1, S = new Float64Array(n1 * (nyA + 1));
  for (let r = 0; r < nyA; r++) { let row = 0; for (let c = 0; c < nxA; c++) { row += A[r * N + c]; S[(r + 1) * n1 + c + 1] = S[r * n1 + c + 1] + row; } }
  const X = (c) => Math.max(0, Math.min(nxA, c)), Y = (r) => Math.max(0, Math.min(nyA, r)) * n1;
  return (W, nW, meanW) => {
    const rs = [], cs = [], vs = [];
    for (let r = 0; r < nW; r++) for (let c = 0; c < nW; c++) if (W[r * nW + c]) { rs.push(r); cs.push(c); vs.push(W[r * nW + c]); }
    return (r0, c0) => {
      let v = 0;
      for (let i = 0; i < vs.length; i++) { const r = rs[i] + r0, c = cs[i] + c0; if (r >= 0 && c >= 0 && r < nyA && c < nxA) v += vs[i] * A[r * N + c]; }
      const a = X(c0), b = X(c0 + nW), p = Y(r0), q = Y(r0 + nW);
      return v - meanW * (S[q + b] - S[p + b] - S[q + a] + S[p + a]);
    };
  };
}

/* ------------------------------------------------------------- a 3D nearest-point lookup */
/* Cells as wide as the search distance, so a lookup reads only the 27 round the point; numeric keys (a string key
   per lookup cost two thirds of the fix's time). */
const KEY = (x, y, z) => (x + 2048) * 16777216 + (y + 2048) * 4096 + (z + 2048);
function hashOf(points3, cell) {
  const map = new Map();
  for (let i = 0; i < points3.length; i += 3) {
    const k = KEY(Math.floor(points3[i] / cell), Math.floor(points3[i + 1] / cell), Math.floor(points3[i + 2] / cell));
    let a = map.get(k); if (!a) map.set(k, (a = [])); a.push(i);
  }
  return {
    nearest(x, y, z, maxD) {
      const cx = Math.floor(x / cell), cy = Math.floor(y / cell), cz = Math.floor(z / cell);
      let best = -1, bd = maxD * maxD;
      for (let a = -1; a <= 1; a++) for (let b = -1; b <= 1; b++) for (let c = -1; c <= 1; c++) {
        const list = map.get(KEY(cx + a, cy + b, cz + c));
        if (!list) continue;
        for (const i of list) {
          const d = (points3[i] - x) ** 2 + (points3[i + 1] - y) ** 2 + (points3[i + 2] - z) ** 2;
          if (d < bd) { bd = d; best = i; }
        }
      }
      return best;
    },
  };
}
/** One lookup per search distance, made when first asked for. */
function lookups(points3) {
  const by = new Map();
  return (d) => { if (!by.has(d)) by.set(d, hashOf(points3, d)); return by.get(d); };
}

/* ------------------------------------------------------------- the fix */
/* THE HEIGHT A PLACE IS TRIED AT (word nearheight, 2026-12-29; docs/TWIN-TUNING.md 6.93). A match is looked for on the level and then made good in 3D from a
   first height: the middle of ALL the reference's ground less the middle of the walk's. On a lot that slopes that is wrong by as much as the ground under this
   stretch lies over or under the yard's middle, and the refining sees 5 ft at most: real stretches stood in the right place 3 to 8 ft too high or too low.
   true: the first height is the reference's own ground where this place puts the walk's, square metre by square metre (NEAR_LEAST of the walk's ground points
   on ground the reference has; fewer, and it is as before). The way back: false, and a scan deploy. */
export const NEAR_HEIGHT = false, NEAR_LEAST = 30;
/* THE SAME FOR A STRETCH ALONE (word nearstretch; 6.93 (7)): only where refkeep.js placeOnShape puts a walk on the shape a stretch at a time. A whole walk's ground has about
   the yard's own middle and was never wrong in height; a stretch's has not. The way back: false, and a scan deploy. */
export const NEAR_STRETCH = true;
const nearHeight = (stretch) => { const e = globalThis.process?.env, has = (k, w) => (e?.[k] || '').split(/[, ]+/).includes(w); return !has('TUNE_OLD', 'nearheight') && (NEAR_HEIGHT || has('TUNE_NEW', 'nearheight') || (stretch && !has('TUNE_OLD', 'nearstretch') && (NEAR_STRETCH || has('TUNE_NEW', 'nearstretch')))); };
const floors = new WeakMap();      // (of a reference's ground, once: a walk is matched to one reference many times)
/** How far these ground points ([x, y, z] flat, in the reference's frame) must rise to lie on the reference's ground: the middle over the square metres both have; null: fewer than NEAR_LEAST */
export function riseOnto(refGround, ground) { const F = floorOf(refGround), d = []; for (let i = 0; i + 2 < ground.length; i += 3) { const z = F.get(`${Math.floor(ground[i])},${Math.floor(ground[i + 1])}`); if (z != null) d.push(z - ground[i + 2]); } return d.length < NEAR_LEAST ? null : median(d); }
function floorOf(g) {
  let F = floors.get(g); if (F) return F; const by = new Map();
  for (let i = 0; i + 2 < g.length; i += 3) { const k = `${Math.floor(g[i])},${Math.floor(g[i + 1])}`; let l = by.get(k); if (!l) by.set(k, (l = [])); l.push(g[i + 2]); }
  F = new Map(); for (const [k, l] of by) F.set(k, median(l)); floors.set(g, F); return F;
}
/* A CORNER THAT IS WRONG MUST NOT HIDE THE YARD (2026-12-25; docs/LIDAR-GATES.md row 19). With a marked corner as the pin the search is only a circle round
   the lidar's place for it: a corner marked 20 ft off, or one the lidar has wrong, and the walk was "nowhere on the earlier walk" for good. true: when the
   circle gives no fix, one more look without the corner, by the whole yard, at the gates of a walk with no corner AND spoken for where both looked
   (spokenFor), which a walk of another yard is not. It costs the phone a second search of a second or more each time the first fails. The way back: false,
   and a scan deploy. */
export const PIN_SECOND_LOOK = false;
function byShapeAlone(ref, walk, opts) {
  const f = shapeFix(ref, walk, { ...opts, gate: Math.max(opts.gate, GATE), standGate: Math.max(opts.standGate, STAND_GATE), lead: 0, rivals: true });
  if (!f.ok) return f;
  const lay = (T, tz, l) => voxel(l || []).map((p) => { const q = place(T, p[0], p[1]); return [q[0], q[1], p[2] + tz]; }), of = (a) => { const o = []; for (let i = 0; i + 2 < a.length; i += 3) o.push([a[i], a[i + 1], a[i + 2]]); return o; };
  const had = { stand: of(ref.stand), ground: of(ref.ground) }, at = (walk.stand || [])[(walk.stand || []).length >> 1] || [0, 0];
  const told = f.rivals.slice(0, 4).map((r) => ({ ...r, S: spokenFor({ stand: lay(r.T, r.tz, walk.stand), ground: lay(r.T, r.tz, walk.ground) }, had) })).sort((a, b) => b.S.share - a.S.share);
  const [best] = told, other = told.find((r) => r !== best && !sameFix(r.T, best.T, at, { m: 1 })), { rivals, ...said } = f; void rivals;
  const ok = best.S.yes >= ENOUGH && best.S.share >= SPOKEN && !(other && best.S.share - other.S.share < CLEAR);
  return { ...said, T: best.T, tz: best.tz, landed: +best.landed.toFixed(3), standLanded: +best.standLanded.toFixed(3), spoken: +best.S.share.toFixed(2), without: 'the corner', ok, why: ok ? null : 'no place in the yard is spoken for' };
}
/**
 * This walk placed on the reference. walk: { stand: [[u, v, y]], ground: [[u, v, y]] } in its session.
 * -> { ok, T: { theta, tx, ty, s }, tz, landed, second, stand, ms, why }
 * rivals: every place that was tried with it, the best first (`rivals`: [{ T, tz, landed, standLanded }]), for a caller that
 * asks more of a place than how much lands on it (refkeep.js placeByShape, 2026-12-25).
 */
/* A PRIOR (2026-11-22). Run 490: the walk's first 100 ft matched by shape alone was called PLACED at 50-95 ft from the
   truth on three walks of three (landed 0.41-0.52, the next best 0.40-0.49): a yard's first few walls fit many places.
   `prior` { T, searchM, searchDeg } (walkfix.js walkPrior: where GPS or Street View has the phone's trail) keeps the
   search to turns within searchDeg of it and to placements that put the walk's middle within searchM of where the
   prior does. Without it the search is the whole reference, as before. */
export function shapeFix(ref, walk, { cell = SEARCH_CELL, step = TURN_STEP, margin = MARGIN, gate = GATE, standGate = STAND_GATE, minStand = MIN_STAND, prior = null, lead = LEAD, scale = null, rivals = false, secondLook = PIN_SECOND_LOOK, stretch = false, asIs = null, atMost = AT_MOST } = {}) {
  const t0 = Date.now();
  /* THE WALK IN THE REFERENCE'S METRES (2026-11-22, run 491). The reference lies in the map's metres; the phone's
     are shorter (5-7% at the owner's lot, steady: docs/SCAN-PLAN.md 50). Matched as walked, a whole walk landed
     2-7.5 ft out; stretched 6% first, 6-25 in. `scale` (the reference's own `phone`, kept when it was made) stretches
     the walk on the level before the match; the answer's T carries it (T.s), so T still takes the walk AS WALKED. */
  const K = Number.isFinite(scale) && scale > 0 ? scale : Number.isFinite(ref?.phone) && ref.phone > 0 ? ref.phone : 1;
  const stretched = (pts) => (K === 1 ? pts : pts.map((p) => [p[0] * K, p[1] * K, p[2]]));
  const stand = voxel(stretched(walk.stand || [])), ground = voxel(stretched(walk.ground || []));
  if (!ref || ref.stand.length < 300) return { ok: false, why: 'no reference for this map yet' };
  if (stand.length < minStand) return { ok: false, why: `${stand.length} standing points so far (${minStand} wanted): walk on, looking at walls, fences and shrubs`, stand: stand.length };
  // the reference's plan
  const A = ref.stand;
  let x0 = Infinity, y0 = Infinity, x1 = -Infinity, y1 = -Infinity;
  for (let i = 0; i < A.length; i += 3) { x0 = Math.min(x0, A[i]); x1 = Math.max(x1, A[i]); y0 = Math.min(y0, A[i + 1]); y1 = Math.max(y1, A[i + 1]); }
  x0 -= margin; y0 -= margin; x1 += margin; y1 += margin;
  const nxA = Math.ceil((x1 - x0) / cell) + 1, nyA = Math.ceil((y1 - y0) / cell) + 1;
  const ws = thinTo(stand, 8000);
  // the walk's grid is at most this wide at any turn (its points lie within wr of its session's origin... but it
  // need not be centred there: measured from its own centre)
  let mx = 0, my = 0; for (const p of ws) { mx += p[0]; my += p[1]; } mx /= ws.length; my /= ws.length;
  let rad = 0; for (const p of ws) rad = Math.max(rad, Math.hypot(p[0] - mx, p[1] - my));
  const nW = Math.ceil((2 * rad) / cell) + 2;
  let N = 1; while (N < Math.max(nxA, nyA) + nW) N <<= 1;
  if (N > 1024) return { ok: false, why: 'the reference is too large to search at once' };
  // the reference's plan (in the frequency domain further down, once, when it is wanted)
  const Are = new Float64Array(N * N);
  for (let i = 0; i < A.length; i += 3) {
    const c = Math.floor((A[i] - x0) / cell), r = Math.floor((A[i + 1] - y0) / cell);
    Are[r * N + c] += 1;
  }
  let meanA = 0;
  for (let r = 0; r < nyA; r++) for (let c = 0; c < nxA; c++) { const k = r * N + c; Are[k] = Math.log1p(Are[k]); meanA += Are[k]; }
  meanA /= nxA * nyA;
  for (let r = 0; r < nyA; r++) for (let c = 0; c < nxA; c++) Are[r * N + c] -= meanA;
  const cands = [];
  const turnOff = (a, b) => Math.abs((((a - b) * 180) / Math.PI + 540) % 360 - 180);
  /* ONE ROOF CORNER (2026-11-22; the owner: "Asks for no fix before 200 ft walked. That's actually a bit of a problem.
     Would 1 corner reference fix that?"). `prior.pin` { ar: [u, v], map: [e, n] }: a corner the walker has marked, in
     the walk's frame and in the reference's. It says where one point of the walk is and nothing of how the walk is
     turned, so the search is every turn but only the placements that put that corner within searchM (1.5 m unless
     given) of its place: a circle of answers instead of the whole yard. */
  const pin = prior?.pin?.ar && prior?.pin?.map ? prior.pin : null;
  const bx = pin ? pin.ar[0] * K : mx, by = pin ? pin.ar[1] * K : my;   // the point of the walk whose landing is bounded
  const pc = pin ? pin.map : prior?.T ? place({ s: 1, ...prior.T }, mx / K, my / K) : null;
  // which way the walk is turned: the prior's own T when there is no pin; with a pin, `prior.theta` when the page has
  // the phone's heading (Street View's, geo.js: run 502 showed a corner alone brings the first fix only 50 ft earlier,
  // because it says nothing of the turn); else every turn
  const pTheta = pin ? (Number.isFinite(prior.theta) ? prior.theta : null) : prior?.T ? prior.T.theta : null;
  const pR = prior ? Math.max(cell, prior.searchM || (pin ? 1.5 : 8)) : Infinity, pDeg = pTheta != null ? Math.max(step, prior.searchDeg || 15) : Infinity;
  /* ONLY THE PLACES ASKED ABOUT (2026-12-31; docs/SCAN-PLAN.md 214). Every turn went through the frequency domain, which scores EVERY placement in the yard,
     and with a marked corner 29 of its million were looked at. Its cost goes up four times in one step when the walk has spread so far that the grid doubles
     (512 to 1,024 cells): 4 to 6 s a match becomes 16 to 19 (on the computer here), asked for every 15 s, so from then on the phone matched without a rest. With
     few placements asked about (AT_MOST), each is now summed by itself over the walk's own cells. The same sums, so the same answer (walkref.test.js, both ways), but between placements
     that score the same to a million-millionth (a walk mostly outside the reference), where the FFTs' rounding used to choose.
     The way back: AT_MOST 0, and a scan deploy. */
  const reach = pc ? Math.ceil(pR / cell) : 0, few = !!pc && Math.PI * (reach + 1) ** 2 * (ws.length + 8) < atMost * N * N;
  let Aim = null, Wre = null, Wim = null, near = null;
  if (few) near = placesNear(Are, N, nxA, nyA);
  else { Aim = new Float64Array(N * N); fft2(Are, Aim, N); Wre = new Float64Array(N * N); Wim = new Float64Array(N * N); }
  const Wn = few ? new Float64Array(nW * nW) : null;
  for (let deg = 0; deg < 360; deg += step) {
    const th = (deg * Math.PI) / 180, c = Math.cos(th), s = Math.sin(th);
    if (pc && pTheta != null && turnOff(th, pTheta) > pDeg + step) continue;
    let qx0 = Infinity, qy0 = Infinity;
    const Q = ws.map((p) => { const q = [c * p[0] - s * p[1], s * p[0] + c * p[1]]; qx0 = Math.min(qx0, q[0]); qy0 = Math.min(qy0, q[1]); return q; });
    const W = few ? Wn : Wre, wN = few ? nW : N;      // the walk's own plan at this turn
    W.fill(0); if (!few) Wim.fill(0);
    for (const q of Q) {
      const cc = Math.floor((q[0] - qx0) / cell), rr = Math.floor((q[1] - qy0) / cell);
      if (cc < nW && rr < nW) W[rr * wN + cc] += 1;
    }
    let meanW = 0;
    for (let r = 0; r < nW; r++) for (let cc = 0; cc < nW; cc++) { const k = r * wN + cc; if (W[k]) { W[k] = Math.log1p(W[k]); meanW += W[k]; } }
    meanW /= nW * nW;
    const at = few ? near(W, nW, meanW) : null;      // (row, column) -> the score of the walk's corner put there
    if (!few) {
    for (let r = 0; r < nW; r++) for (let cc = 0; cc < nW; cc++) Wre[r * N + cc] -= meanW;
    fft2(Wre, Wim, N);
    // A times the conjugate of W, back: the score of each offset of W's corner in A's grid
    for (let k = 0; k < N * N; k++) {
      const ar = Are[k], ai = Aim[k], br = Wre[k], bi = -Wim[k];
      Wre[k] = ar * br - ai * bi; Wim[k] = ar * bi + ai * br;
    }
    fft2(Wre, Wim, N, true);
    }
    let best = -Infinity, bk = 0;
    if (!pc) { for (let k = 0; k < N * N; k++) if (Wre[k] > best) { best = Wre[k]; bk = k; } }
    else {
      // only the offsets that put the walk's middle within pR of where the prior puts it
      const cqx = c * bx - s * by, cqy = s * bx + c * by;
      const cc0 = Math.round((pc[0] - cqx - x0 + qx0) / cell), r0 = Math.round((pc[1] - cqy - y0 + qy0) / cell), R = Math.ceil(pR / cell);
      for (let dr = -R; dr <= R; dr++) for (let dc = -R; dc <= R; dc++) {
        if (dr * dr + dc * dc > R * R) continue;
        const rr = r0 + dr, cc2 = cc0 + dc;
        if (rr <= -nW || cc2 <= -nW || rr > N - nW || cc2 > N - nW) continue;
        const k = ((rr + N) % N) * N + ((cc2 + N) % N), v = few ? at(rr, cc2) : Wre[k];
        if (v > best) { best = v; bk = k; }
      }
      if (best === -Infinity) continue;
    }
    let r = Math.floor(bk / N), cc = bk % N;
    if (r > N - nW) r -= N;
    if (cc > N - nW) cc -= N;
    cands.push({ score: best, th, tx: x0 + cc * cell - qx0, ty: y0 + r * cell - qy0 });
  }
  cands.sort((a, b) => b.score - a.score);
  const picked = [];
  for (const k of cands) {
    if (picked.every((p) => Math.abs((((k.th - p.th) * 180) / Math.PI + 540) % 360 - 180) > 10 || Math.hypot(k.tx - p.tx, k.ty - p.ty) > 3)) picked.push(k);
    if (picked.length >= CANDIDATES) break;
  }
  // ICP in 3D (the turn about the vertical, the shift, the height), standing things and ground together
  const tgt = new Float32Array(ref.stand.length + ref.ground.length);
  tgt.set(ref.stand, 0); tgt.set(ref.ground, ref.stand.length);
  const H = lookups(tgt);
  const src = [...thinTo(stand, 5000), ...thinTo(ground, 2500)];
  const gy = [];
  for (let i = 2; i < ref.ground.length; i += 3) gy.push(ref.ground[i]);
  const tz0 = ground.length && gy.length ? median(gy) - median(ground.map((p) => p[2])) : 0;
  /* The landed share on all the walk's points in their own proportions, ground and standing things alike, as the
     study measured it (SCAN-H32's gate): run 222 scored the ICP's sample (two standing points to one ground) and read
     0.23-0.30 where the study read 0.22-0.46 for the same placements. */
  const all = [...thinTo(stand, 20000), ...thinTo(ground, 10000)];
  const ns = Math.min(stand.length, 20000);
  /* THE PHONE'S OWN LABELS AS A SECOND WITNESS (2026-11-25, a STUDY until measured; the owner: "the reference can also
     use the arcore scene semantics as another signal to match for a fix"). When the reference keeps a kind for each
     standing point (ref.standK) and the walk's standing points carry one (p[4]; 0 = not known), a standing point has
     landed only when the reference's point it lands on is of the same kind, or either is not known. */
  const kinds = ref.standK && ref.standK.length === ref.stand.length / 3 ? ref.standK : null;
  const landedOf = (T, tz) => {
    let n = 0, nst = 0;
    const h = H(LAND_M);
    all.forEach((p, i) => {
      const [e, nn] = place(T, p[0], p[1]); const j = h.nearest(e, nn, p[2] + tz, LAND_M);
      if (j < 0) return;
      if (kinds && i < ns && p[4] && j < ref.stand.length && kinds[j / 3] && kinds[j / 3] !== p[4]) return;
      n++; if (i < ns) nst++;
    });
    return { all: n / all.length, stand: ns ? nst / ns : 0 };
  };
  // (nearheight: where this place puts the walk's ground, how far the reference's lies over it)
  const some = nearHeight(stretch) ? thinTo(ground, 2500) : null, startOf = (T) => { if (!some) return tz0; const F = floorOf(ref.ground), d = []; for (const p of some) { const [e, nn] = place(T, p[0], p[1]), z = F.get(`${Math.floor(e)},${Math.floor(nn)}`); if (z != null) d.push(z - p[2]); } return d.length < NEAR_LEAST ? tz0 : median(d); };
  const results = [];
  for (const k of picked) {
    let T = { theta: k.th, tx: k.tx, ty: k.ty, s: 1 }, tz = startOf(T);
    for (const d of [1.5, 1.5, 0.8, 0.8, 0.5, 0.5, 0.4, 0.3, 0.3]) {
      const a = [], b = [], dz = [], h = H(d);
      for (const p of src) {
        const [e, nn] = place(T, p[0], p[1]);
        const j = h.nearest(e, nn, p[2] + tz, d);
        if (j < 0) continue;
        a.push([p[0], p[1]]); b.push([tgt[j], tgt[j + 1]]); dz.push(tgt[j + 2] - p[2]);
      }
      if (a.length < 30) break;
      T = fitRigid(a, b); tz = median(dz);
    }
    const L = landedOf(T, tz);
    results.push({ T, tz, landed: L.all, standLanded: L.stand });
  }
  if (pc) {
    // what the refining did with it must still lie by the prior
    for (let i = results.length - 1; i >= 0; i--) { const q = place(results[i].T, bx, by); if (Math.hypot(q[0] - pc[0], q[1] - pc[1]) > 1.5 * pR || (pTheta != null && turnOff(results[i].T.theta, pTheta) > pDeg + 5)) results.splice(i, 1); }
  }
  // (the second look: the walk without its corner, by what it saw alone; PIN_SECOND_LOOK)
  const again = (r) => { const f = pin && secondLook ? byShapeAlone(ref, walk, { cell, step, margin, gate, standGate, minStand, scale }) : null; return f?.ok ? { ...f, ms: Date.now() - t0 } : r; };
  if (!results.length) return again({ ok: false, why: pin ? 'nothing of the earlier walk matches with that corner where it should be' : 'nothing of the earlier walk matches near where GPS has this one', stand: stand.length, ms: Date.now() - t0 });
  results.sort((a, b) => b.landed - a.landed);
  const best = results[0];
  const other = results.find((r) => Math.hypot(r.T.tx - best.T.tx, r.T.ty - best.T.ty) > 2
    || Math.abs((((r.T.theta - best.T.theta) * 180) / Math.PI + 540) % 360 - 180) > 5);
  const out = { T: K === 1 ? best.T : { theta: best.T.theta, tx: best.T.tx, ty: best.T.ty, s: K }, tz: best.tz, landed: +best.landed.toFixed(3), standLanded: +best.standLanded.toFixed(3), second: other ? +other.landed.toFixed(3) : null, stand: stand.length, ms: Date.now() - t0, ...(rivals ? { rivals: results.map((r) => ({ ...r, T: K === 1 ? r.T : { ...r.T, s: K } })) } : {}) };
  if (asIs?.T) { out.asIs = +landedOf({ ...asIs.T, s: 1 }, asIs.tz || 0).all.toFixed(3); out.ms = Date.now() - t0; }      // (asked by fixNow, refkeep.js: the share that lands under a place already given, height and all; its size is the walk's stretching above)
  if (best.landed < gate) return again({ ...out, ok: false, why: `only ${Math.round(best.landed * 100)}% of the walk's points land on the earlier walk's (${Math.round(gate * 100)}% wanted)` });
  if (best.standLanded < standGate) return again({ ...out, ok: false, why: `the ground lines up but only ${Math.round(best.standLanded * 100)}% of the walls, fences and shrubs do (${Math.round(standGate * 100)}% wanted)` });
  /* WITH A CORNER AS THE PIN THE LEAD ASKED IS 15% OF THE BEST, NOT TEN POINTS FLAT (2026-11-25, runs 593 and 595, one
     walk of 1,259 ft): as a walk grows past what the reference holds the best falls (61% to 35%) and its rivals with
     it, so ten points flat refused every match from 443 ft to the end (35% against 26%) while the walk's other
     corners sat 1-24 in from their places under those very fits. The rival there is the same place turned a little
     about the corner. Without a pin a rival can be across the yard, and the flat ten points stand. */
  const need = pin ? Math.min(lead, 0.15 * best.landed) : lead;
  if (other && best.landed - other.landed < need) return again({ ...out, ok: false, why: `another place fits nearly as well (${Math.round(best.landed * 100)}% against ${Math.round(other.landed * 100)}%): walk on` });
  return { ...out, ok: true, why: null };
}
