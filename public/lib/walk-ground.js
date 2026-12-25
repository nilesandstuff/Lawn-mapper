/**
 * THE WALKS' GROUND, SET ON THE LIDAR'S AND FUSED WITH IT: THE ONE HOME OF THAT RULE (core session, 2026-12-02).
 *
 * The owner, 2026-12-02: "Lidar is coarse and has a tendency to smooth out sharp elevation changes or make them too
 * sudden (both of which can have huge implications for shade and water movement), that's why I want walks to be able
 * map ground slope. I do think you should standardize the ground fixing, because if we have to make tweaks to the AR
 * side, that might effect that... So I want it to be cohesive."
 *
 * So there is one way, here, and every tool that stands anything on a walk's ground imports this file (or has it
 * copied in unchanged at build time, as the scan and water sites copy the shade map's readers). A tweak to how a
 * walk's ground is fixed is made HERE and reaches the yard AR tool, the fused model, the shade map and the water map
 * together; no tool keeps a version of its own (CLAUDE.md, "One way to read lidar").
 *
 * WHAT A WALK KNOWS AND DOES NOT. A walk measures the SHAPE of the ground it stood on, finely: a bank, a step, a
 * swale a foot wide. It does not know how high above the sea that ground is, and it knows nothing where nobody
 * walked. The lidar knows the height above the sea everywhere, coarsely. The fix gives the walk's shape the lidar's
 * height; the fusing keeps the walk's shape where a walk stood and the lidar's ground everywhere else, with no step
 * where the two meet.
 *
 *   walkGroundM   the cover's `ground` layer (docs/MAPS.md plants.cover) as metres, NaN where no walk stood
 *   fixWalkGround the walk's ground set on the lidar's: ONE number, the middle of the differences over the squares
 *                 both have; and how well the two then agree
 *   holdDrift     the walk's slow wander held by the lidar: the difference averaged over a window, a square at a time
 *   fuseGround    the fused ground: the walk's, fixed, where a walk stood; just off it the lidar's ground carrying
 *                 the walk's correction, let go over `feather` squares; the lidar's elsewhere
 *
 * Both grounds are given on THE SAME SQUARES (row-major, w * h); putting them on the same squares is the caller's,
 * as it is for every other layer of the cover. Pure: no reads, no writes, nothing but numbers in and out.
 */
export const GROUND_NOT_SEEN = 65535;
export const WALK_GROUND_V = 1;      // the whole-lot fix; a pooled, square-by-square fix says v 2 (scan/tools/ground-fix.mjs)

/** The cover's `ground` bytes (two a square, little-endian, centimetres over the lowest square stood on) -> Float32Array metres, NaN where no walk stood. */
export function walkGroundM(bytes, w, h, notSeen = GROUND_NOT_SEEN) {
  const n = w * h, out = new Float32Array(n).fill(NaN);
  if (!bytes || bytes.length < 2 * n) return out;
  for (let k = 0; k < n; k++) { const v = bytes[2 * k] | (bytes[2 * k + 1] << 8); if (v !== notSeen) out[k] = v / 100; }
  return out;
}

const pct = (sorted, p) => (sorted.length ? sorted[Math.min(sorted.length - 1, Math.max(0, Math.round((sorted.length - 1) * p)))] : NaN);

/**
 * THE FIX. walk: the walk's ground, metres from any zero of its own, NaN where no walk stood; lidar: the lidar's
 * ground, absolute metres, NaN where it has none. The walk's zero is put where the MIDDLE of (lidar - walk) says,
 * over the squares both have: one number, so the walk's shape is not bent to the lidar's (a tilt or a warp fitted to
 * the lidar would hand the lidar's smoothing back to the walk).
 * -> { ok, offsetM (add to the walk's to make it absolute), n (squares both have), within50M, within80M, within95M
 *      (how far the fixed walk then lies from the lidar: the middle, 80% and 95% of the squares), why }
 * ok is false, and nothing should be fused, when fewer than minSquares squares are shared.
 */
export function fixWalkGround(walk, lidar, { minSquares = 100 } = {}) {
  const d = [];
  for (let k = 0; k < walk.length; k++) { const a = walk[k], b = lidar[k]; if (Number.isFinite(a) && Number.isFinite(b)) d.push(b - a); }
  if (d.length < minSquares) return { ok: false, offsetM: 0, n: d.length, within50M: NaN, within80M: NaN, within95M: NaN, why: `only ${d.length} squares where a walk stood and the lidar has ground (${minSquares} are needed)` };
  d.sort((x, y) => x - y);
  const offsetM = pct(d, 0.5);
  const r = d.map((v) => Math.abs(v - offsetM)).sort((x, y) => x - y);
  return { ok: true, offsetM, n: d.length, within50M: pct(r, 0.5), within80M: pct(r, 0.8), within95M: pct(r, 0.95), why: '' };
}

/**
 * THE WALK'S SLOW WANDER HELD BY THE LIDAR (2026-12-06, docs/SCAN-PLAN.md 181). Measured: one walk's near ground agrees
 * with itself to about an inch between separate stretches, yet two walks of one lot lie 10 in apart at 80%, because a
 * phone's own height drifts as it walks (inches over tens of feet). The owner, 2026-12-03: "we should treat 3dep as a
 * globally consistent reference, and remember that ar has the potential to be locally more precise." So ONE number
 * (fixWalkGround) is not enough to set a walk on the lidar: the difference (lidar - walk) is AVERAGED over a window
 * `window` squares across, wherever both have ground, and that smooth field is what is added to the walk. Whatever is
 * broader than the window follows the lidar (the height above the sea, the wander taken out); whatever is finer is the
 * walk's own (a bank, a step, a swale), untouched. The lidar's own faults finer than the window (its 1 m averaging, a
 * bird bath lifting a square) do not reach the result. A square with too little shared ground round it (under
 * `minShare` of the window) gets no correction (NaN): the walk is not believed there.
 * -> Float32Array: add it to the walk's ground, square by square.
 */
export function holdDrift(walk, lidar, w, h, { window = 20, minShare = 0.15 } = {}) {
  const n = w * h, d = new Float64Array(n), m = new Float64Array(n);
  for (let k = 0; k < n; k++) { const a = walk[k], b = lidar[k]; if (Number.isFinite(a) && Number.isFinite(b)) { d[k] = b - a; m[k] = 1; } }
  // a box average by summed-area tables: exact, and the same in every tool that fuses through here
  const r = Math.max(1, Math.floor(window / 2)), W1 = w + 1;
  const sd = new Float64Array(W1 * (h + 1)), sm = new Float64Array(W1 * (h + 1));
  for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) {
    const k = y * w + x, i = (y + 1) * W1 + (x + 1);
    sd[i] = d[k] + sd[i - 1] + sd[i - W1] - sd[i - W1 - 1];
    sm[i] = m[k] + sm[i - 1] + sm[i - W1] - sm[i - W1 - 1];
  }
  const out = new Float32Array(n).fill(NaN), need = minShare * (2 * r + 1) * (2 * r + 1);
  for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) {
    const x0 = Math.max(0, x - r), x1 = Math.min(w, x + r + 1), y0 = Math.max(0, y - r), y1 = Math.min(h, y + r + 1);
    const box = (t) => t[y1 * W1 + x1] - t[y0 * W1 + x1] - t[y1 * W1 + x0] + t[y0 * W1 + x0];
    const c = box(sm);
    if (c >= need) out[y * w + x] = box(sd) / c;
  }
  return out;
}

/**
 * For every square, how many squares (a king's moves) to the nearest square where src is 1, and which square that is.
 * -> { dist: Float32Array (0 on a source, Infinity when there is none), near: Int32Array (its index, -1 none) }
 */
function nearestSource(src, w, h) {
  const n = w * h, dist = new Float32Array(n).fill(Infinity), near = new Int32Array(n).fill(-1);
  for (let k = 0; k < n; k++) if (src[k]) { dist[k] = 0; near[k] = k; }
  const take = (k, c, r) => {
    if (c < 0 || r < 0 || c >= w || r >= h) return;
    const j = r * w + c;
    if (dist[j] + 1 < dist[k]) { dist[k] = dist[j] + 1; near[k] = near[j]; }
  };
  for (let r = 0; r < h; r++) for (let c = 0; c < w; c++) { const k = r * w + c; if (!dist[k]) continue; take(k, c - 1, r); take(k, c, r - 1); take(k, c - 1, r - 1); take(k, c + 1, r - 1); }
  for (let r = h - 1; r >= 0; r--) for (let c = w - 1; c >= 0; c--) { const k = r * w + c; if (!dist[k]) continue; take(k, c + 1, r); take(k, c, r + 1); take(k, c + 1, r + 1); take(k, c - 1, r + 1); }
  return { dist, near };
}

export const FROM = { NONE: 0, LIDAR: 1, WALK: 2, EASED: 3, WALK_ALONE: 4 };

/* HOW FAR A WALKED SQUARE'S CORRECTION CARRIES (2026-12-23, docs/TWIN-TUNING.md 6.22). Until then { gap: 0, hold: 2, feather: 6 }: whole
   for 2 squares, let go over 6 more. Held against the video twin on the second lot, what a walked square says of the ground is worth
   about half of itself on the four squares off the edge and nothing past them: eased the old way those squares stood 3.0 in off on 80%
   where the lidar alone stands 2.5. A gap among walked squares still takes its neighbours' whole (no pock in a lawn). */
export const EASE = { gap: 2, hold: 0, feather: 4 };

/**
 * THE FUSED GROUND. What is fused is the CORRECTION, the walk's ground (fixed) less the lidar's:
 *   - where a walk stood (and `trust`, if given, says the walk is to be believed there): the walk's ground, exactly;
 *   - a gap in what was walked up to 2 * `gap` squares across (walked squares on both sides of it), and the first `hold`
 *     squares off the edge: the lidar's ground with the correction of the nearest walked square, whole (so a square
 *     nobody's camera caught in the middle of a walked lawn is not a pock, and takes the lidar's own shape across the gap);
 *   - from there, over `feather` squares more, the correction is let go in proportion: the seam is a slope, never a
 *     cliff;
 *   - everywhere else, the lidar's ground as it is.
 * Where the lidar has no ground and a walk stood, the walk's alone. A fix that is not ok, or that says
 * `believed: false`, fuses nothing: the lidar's ground comes back. Neither source is written to.
 *
 * NOT BELIEVED YET (2026-12-02, docs/SCAN-PLAN.md 159): the map's update writes `believed: false` into every fix it
 * keeps. Measured on the owner's lot, eight walks in two halves: with each walk's drift taken out, the two halves'
 * differences from the lidar have next to nothing in common (+0.08 to +0.13), so what a walk's ground says against
 * the lidar is, today, the walk's own error. The day the walks agree with each other on where the lidar is wrong,
 * that one flag changes at the map's update and every tool that fuses through here follows.
 *
 * alone (2026-12-25, docs/LIDAR-GATES.md row 14; the owner: nothing is thrown out because the lidar has nothing there): where the lidar has NO ground,
 * under a house taken down since the flight or past the end of its file, and a walk stood, the walk's ground as it stands (FROM.WALK_ALONE), though one
 * pass only saw it and `trust` or `believed` says no: there is no other ground for it to be worse than. false, the default: nothing there, as it was.
 * Nothing is eased round such a square: what the lidar has beside it stays the lidar's.
 * -> { ground: Float32Array absolute metres (NaN where neither knows), from: Uint8Array of FROM, walked: the squares
 *      the walk decided, eased: the squares it leaned on }
 */
export function fuseGround(walk, lidar, w, h, fix, { feather = EASE.feather, hold = EASE.hold, gap = EASE.gap, trust = null, alone = false } = {}) {
  const n = w * h, ground = new Float32Array(n), from = new Uint8Array(n);
  const use = new Uint8Array(n), src = new Uint8Array(n);
  // fix.drift (holdDrift): the walk's wander held by the lidar, a square at a time; without it, the one number
  const drift = fix && fix.drift && fix.drift.length === n ? fix.drift : null;
  const off = (k) => (drift ? drift[k] : fix.offsetM);
  if (fix && fix.ok && fix.believed !== false) for (let k = 0; k < n; k++) {
    use[k] = Number.isFinite(walk[k]) && (!trust || trust[k]) && (!drift || Number.isFinite(drift[k])) ? 1 : 0;
    src[k] = use[k] && Number.isFinite(lidar[k]) ? 1 : 0;
  }
  const one = nearestSource(src, w, h), near = one.near; let dist = one.dist;
  if (gap > 0) {                                             // the gaps: within `gap` of a walked square on every side
    const far = new Uint8Array(n); for (let k = 0; k < n; k++) far[k] = dist[k] > gap ? 1 : 0;
    const out = nearestSource(far, w, h).dist, shut = new Uint8Array(n);
    for (let k = 0; k < n; k++) shut[k] = src[k] || (dist[k] <= gap && out[k] > gap) ? 1 : 0;
    dist = nearestSource(shut, w, h).dist;
  }
  let walked = 0, eased = 0, lone = 0;
  for (let k = 0; k < n; k++) {
    const L = lidar[k], hasL = Number.isFinite(L);
    if (use[k]) { ground[k] = walk[k] + off(k); from[k] = FROM.WALK; walked++; continue; }
    if (!hasL && alone && fix && fix.ok && Number.isFinite(walk[k] + off(k))) { ground[k] = walk[k] + off(k); from[k] = FROM.WALK_ALONE; lone++; continue; }
    if (!hasL) { ground[k] = NaN; from[k] = FROM.NONE; continue; }
    const t = near[k] < 0 ? 0 : feather > 0 ? Math.max(0, Math.min(1, 1 - (dist[k] - hold) / feather)) : dist[k] <= hold ? 1 : 0;
    if (t <= 0) { ground[k] = L; from[k] = FROM.LIDAR; continue; }
    const j = near[k];
    ground[k] = L + t * (walk[j] + off(j) - lidar[j]); from[k] = FROM.EASED; eased++;
  }
  return { ground, from, walked, eased, ...(alone ? { alone: lone } : {}) };
}

/**
 * THE WALKS HELD BY THEIR OWN CROSSINGS (2026-12-25, docs/LIDAR-GATES.md row 13; the same thing measured first in scan/tools/tune_ground.py, docs/TWIN-TUNING.md
 * 6.15: of the ground so believed 20% was over 2 in off the video twin, and 34% held in squares). A hold by PLACE cannot tell the phone's own wander from
 * ground that was dug or filled since the flight: it bends both back to the lidar. But a wander belongs to a MOMENT and a regrade to a place, and a walk that
 * comes back over its own ground, or over another's, says which it is. So every ten-second stretch of a walk gets one height; stretches that stood on the
 * same squares are tied by the middle of what parts them there, one stretch and the next a little (a phone wanders slowly), and a tie that agrees with
 * nothing is let go. Of the lidar ONE number is taken for each piece of all this that hangs together: the middle over its squares.
 * Walks laid on one another (`laid`) that agree where they share ground are one height together, and it is the walks that say so, not the lidar.
 * WHAT IT CANNOT DO: a part of a walk that never comes near its own path or another's says nothing of its own wander, and is held in squares as before (NaN
 * here); and when more than half of what hangs together was regraded, the middle is the regrade's.
 * walks: as poolPasses takes them, with ss: which stretch each of sk, sz is of (whole numbers, one more a ten seconds). One without: held as before.
 * -> { of: a list a walk, what to add to each of its passes (NaN: hold it in squares), or null; said: counts }
 */
export const TIED = { least: 4, sd: 0.025, square: 0.05, drift: 0.04, reach: 3, apart: 2, laid: 0.2 };      // least: squares shared; sd, square: a tie is good to sd and square / root of how many, m; drift: a stretch to the next, m; reach: stretches from a crossing past which nothing is known; apart: nearer in time than this a tie is no crossing; laid: m
export function heldByTime(walks, lidar, w, h, K = TIED) {
  const n = w * h, mid = (v) => { v.sort((a, b) => a - b); const m = v.length >> 1; return v.length % 2 ? v[m] : (v[m - 1] + v[m]) / 2; };
  const pass = walks.map((wk) => (wk.sk && wk.sz && wk.sk.length ? { k: wk.sk, z: wk.sz, s: wk.ss && wk.ss.length === wk.sk.length ? wk.ss : null } : { k: wk.k, z: wk.z, s: null }));
  // the laid walks that agree where they share ground: one height together
  const group = walks.map((_, i) => i), root = (i) => { while (group[i] !== i) i = group[i]; return i; }, flat = walks.map((wk, q) => { if (!wk.laid) return null; const m = new Map(); for (let i = 0; i < wk.k.length; i++) m.set(wk.k[i], wk.z[i]); return m; });
  for (let a = 0; a < walks.length; a++) for (let b = a + 1; b < walks.length; b++) if (flat[a] && flat[b]) { const d = []; for (const [k, z] of flat[a]) { const v = flat[b].get(k); if (v !== undefined && Number.isFinite(v - z)) d.push(v - z); } if (d.length >= K.least && Math.abs(mid(d)) <= K.laid) group[root(b)] = root(a); }
  const many = new Map(); walks.forEach((_, i) => many.set(root(i), (many.get(root(i)) || 0) + 1));
  // the pieces that have one height each: a group of laid walks, or a stretch
  const node = new Map(), walkOf = [], strOf = [], name = (q, s) => { const g = many.get(root(q)) > 1 ? `g${root(q)}` : `${q}.${s}`; let v = node.get(g); if (v === undefined) { v = node.size; node.set(g, v); walkOf.push(g[0] === 'g' ? -1 : q); strOf.push(s); } return v; };
  const of = pass.map((p, q) => (p.s || many.get(root(q)) > 1 ? Int32Array.from(p.k, (_, i) => name(q, p.s ? p.s[i] : 0)) : null)), at = new Map();
  pass.forEach((p, q) => { if (of[q]) for (let i = 0; i < p.k.length; i++) { const k = p.k[i]; if (!(k >= 0 && k < n) || !Number.isFinite(p.z[i])) continue; let m = at.get(k); if (!m) at.set(k, (m = new Map())); const c = m.get(of[q][i]); if (c) { c[0] += p.z[i]; c[1]++; } else m.set(of[q][i], [p.z[i], 1]); } });
  const N = node.size, pairs = new Map(); if (!N) return { of: walks.map(() => null), said: { stretches: 0, ties: 0, crossings: 0, wholes: 0, passes: 0, inSquares: pass.reduce((t, p) => t + p.k.length, 0) } };
  for (const m of at.values()) { const L = [...m]; for (let i = 0; i < L.length; i++) for (let j = 0; j < L.length; j++) if (L[i][0] < L[j][0]) { const key = L[i][0] * N + L[j][0]; let d = pairs.get(key); if (!d) pairs.set(key, (d = [])); d.push(L[i][1][0] / L[i][1][1] - L[j][1][0] / L[j][1][1]); } }
  const A = [], B = [], D = [], S = [], sure = new Uint8Array(N); let crossings = 0;
  for (const [key, d] of pairs) { if (d.length < K.least) continue; const a = Math.floor(key / N), b = key % N; A.push(a); B.push(b); D.push(mid(d)); S.push(Math.hypot(K.sd, K.square / Math.sqrt(d.length))); if (walkOf[a] !== walkOf[b] || walkOf[a] < 0 || Math.abs(strOf[a] - strOf[b]) > K.apart) { sure[a] = sure[b] = 1; crossings++; } }
  for (let i = 0; i < N; i++) if (walkOf[i] < 0) sure[i] = 1;
  const ties = A.length, line = new Map(); for (let i = 0; i < N; i++) if (walkOf[i] >= 0) { if (!line.has(walkOf[i])) line.set(walkOf[i], []); line.get(walkOf[i]).push(i); }
  const near = Uint8Array.from(sure);
  for (const L of line.values()) { L.sort((a, b) => strOf[a] - strOf[b]); for (let i = 1; i < L.length; i++) { A.push(L[i - 1]); B.push(L[i]); D.push(0); S.push(K.drift * Math.sqrt(strOf[L[i]] - strOf[L[i - 1]])); } for (const a of L) if (sure[a]) for (const b of L) if (Math.abs(strOf[a] - strOf[b]) <= K.reach) near[b] = 1; }
  // x: what each piece wants added so that z + x agrees over every tie, x[b] - x[a] = D; the least of the squares, each tie weighed again by how far off it is left (conjugate gradients)
  const E = A.length, x = new Float64Array(N), W = Float64Array.from(S, (v) => 1 / (v * v));
  for (let round = 0; round < 12; round++) {
    if (round) for (let e = 0; e < E; e++) { const r = (x[B[e]] - x[A[e]] - D[e]) / S[e]; W[e] = 1 / (S[e] * S[e] * (1 + (r * r) / 4)); }
    const dia = new Float64Array(N), mul = (v) => { const o = new Float64Array(N); for (let e = 0; e < E; e++) { const f = W[e] * (v[B[e]] - v[A[e]]); o[B[e]] += f; o[A[e]] -= f; } return o; }, dot = (a, b) => { let t = 0; for (let i = 0; i < N; i++) t += a[i] * b[i]; return t; };
    const b = new Float64Array(N); for (let e = 0; e < E; e++) { b[B[e]] += W[e] * D[e]; b[A[e]] -= W[e] * D[e]; dia[A[e]] += W[e]; dia[B[e]] += W[e]; }
    const Ax = mul(x), r = b.map((v, i) => v - Ax[i]), pre = (v) => v.map((q, i) => (dia[i] > 0 ? q / dia[i] : 0)); let zv = pre(r), p = zv.slice(), rz = dot(r, zv); const stop = 1e-14 * Math.max(1e-9, dot(b, pre(b)));
    for (let it = 0; it < 4 * N + 20 && rz > stop; it++) { const q = mul(p), a = rz / dot(p, q); if (!Number.isFinite(a)) break; for (let i = 0; i < N; i++) { x[i] += a * p[i]; r[i] -= a * q[i]; } zv = pre(r); const t = dot(r, zv), g = t / rz; rz = t; p = p.map((v, i) => zv[i] + g * v); }
  }
  // what hangs together, and the lidar's one number for it
  const own = Int32Array.from({ length: N }, (_, i) => i), top = (i) => { while (own[i] !== i) { own[i] = own[own[i]]; i = own[i]; } return i; }; for (let e = 0; e < E; e++) own[top(B[e])] = top(A[e]);
  const off = new Map(); for (const [k, m] of at) if (Number.isFinite(lidar[k])) for (const [i, [z, c]] of m) { if (!near[i]) continue; const t = top(i); if (!off.has(t)) off.set(t, []); off.get(t).push(lidar[k] - z / c - x[i]); }
  const zero = new Map(); for (const [t, v] of off) zero.set(t, mid(v));
  let passes = 0, inSquares = 0;
  const out = pass.map((p, q) => (of[q] ? Float32Array.from(p.k, (_, i) => { const j = of[q][i], z = near[j] ? zero.get(top(j)) : undefined; if (z === undefined) { inSquares++; return NaN; } passes++; return x[j] + z; }) : ((inSquares += p.k.length), null)));
  return { of: out, said: { stretches: N, ties, crossings, wholes: zero.size, passes, inSquares } };
}

/**
 * THE WALKS' GROUND, BELIEVED A SQUARE AT A TIME (2026-12-08, docs/SCAN-PLAN.md 186). The owner, 2026-12-08: "Can you
 * explain why the ground height isn't being used for the other maps? That is, after-all, the whole point of this...
 * To use the data from AR to improve the data given to the other maps." It was not used because the one switch was for
 * a whole lot, and a lot is mostly squares passed once. The owner's own rule (2026-11-22) is a square's: a walk "only
 * overwrites existing reference shapes if there's a high degree of confidence that the new info is actually better."
 *
 * walks: [{ k: Int32Array of squares, z: Float32Array, the walk's ground there in metres from a zero of ITS OWN,
 *           sk, sz: (optional) the same for every separate STRETCH of the walk that saw a square, a square once a
 *           stretch }]
 * lidar: the lidar's ground on the same squares, absolute metres, NaN none.
 *   1. each walk's slow wander is held on the lidar BY ITSELF (holdDrift), before the walks are put together: one
 *      number a walk left them 10-20 in apart at 80% on the second lot;
 *   2. a square's PASSES are then its walks, and for a walk with stretches its stretches (separate in time, so not
 *      sharing a moment's error);
 *   3. a square is BELIEVED when two passes or more, and two thirds of all its passes, lie within `agreeM` of one
 *      another; its ground is their mean. A believed square with fewer than `minNear` believed squares touching it
 *      is not believed (one lucky square would bend 8 ft of the fused ground round it);
 *      3b. (2026-12-09) or when `manyN` passes or more pin their middle down to `seM` though they scatter (see below);
 *   4. a square not believed keeps the middle of its passes, for the eye, with trust 0: fuseGround's `trust` leaves the
 *      lidar's ground there.
 * The lidar says nothing here about whether a square is believed: the walks agree with themselves or they do not.
 * held (2026-12-23, docs/TWIN-TUNING.md 6.20): how a walk is held on the lidar in step 1. 'squares', the default and all there was: its
 *   wander in 21 ft squares. 'walk': by ONE number a walk. 'all': by one number for all of them. Once the walks have been laid on one
 *   another, heights and all (scan/tools/walk_graph.py), they need the lidar only to say how high the whole stands over the sea, and
 *   holding each on it in small squares again bends them to it: against the video twin 34% of the believed ground was over 2 in off
 *   held in squares, 17% held by one number.
 *   A walk that carries `laid: true` is held by one number with the others that do, and only the rest as `held` says: a map whose newest
 *   walk could not be laid on the others keeps what the others say together.
 *   'time' (2026-12-25, docs/LIDAR-GATES.md row 13): by the walks themselves where they cross (heldByTime below); wants each pass's stretch (`ss`).
 * alone (2026-12-25, row 14): where the lidar has no ground a walk held in squares takes the correction of the nearest square it was held on, and is not
 *   dropped there; false, the default, as it was.
 * -> { ground: Float32Array absolute metres (NaN none), trust: Uint8Array (how many passes agreed; 0 not believed),
 *      passed, twice, believed (counts of squares), bandM (the agreeing passes' spread, the middle over believed squares) }
 */
export function poolPasses(walks, lidar, w, h, { agreeM = 0.05, window = 20, minShare = 0.15, minNear = 2, manyN = 4, seM = 0.025, held = 'squares', tell = false, alone = false } = {}) {
  const n = w * h, lists = new Array(n), told = tell ? new Array(n) : null;      // tell: also every pass as it was held, a square's [which walk, height, ...] (`held`)
  // the one number a walk (or all of them) stands off the lidar by: the middle over the squares both have
  const middle = (wks) => { const d = []; for (const wk of wks) for (let i = 0; i < wk.k.length; i++) { const v = lidar[wk.k[i]] - wk.z[i]; if (Number.isFinite(v)) d.push(v); } d.sort((x, y) => x - y); return d.length ? pct(d, 0.5) : NaN; };
  // `laid` on a walk: it was laid on the others that carry it, heights and all, so those are held by one number together, whatever `held` says of the rest
  // ONE WHOSE OWN NUMBER STANDS OVER 8 IN FROM THE MIDDLE OF THEIRS is held as the rest are (2026-12-23, the review): two groups laid on different
  // nights may stand over two zeros, and one number for both would put a false step in the ground, believed, since each group agrees with itself
  const all1 = (walks || []).filter((wk) => wk.laid), own1 = all1.map((wk) => middle([wk])), sure1 = own1.filter(Number.isFinite).sort((x, y) => x - y), mid1 = sure1.length ? pct(sure1, 0.5) : NaN;
  const laid = all1.filter((_, i) => Math.abs(own1[i] - mid1) <= 0.2), one1 = laid.length >= 2 ? middle(laid) : NaN;
  const whole = held === 'all' ? middle(walks || []) : NaN;
  const tied = held === 'time' ? heldByTime(walks || [], lidar, w, h) : null, how = tied ? new Uint8Array(n) : null;      // how: 1 a pass there held as before, 2 by the walks' own crossings, 3 both kinds
  for (const [q, wk] of (walks || []).entries()) {
    const g = new Float32Array(n).fill(NaN);
    for (let i = 0; i < wk.k.length; i++) { const k = wk.k[i]; if (k >= 0 && k < n) g[k] = wk.z[i]; }
    const by = held === 'all' ? whole : laid.length >= 2 && laid.includes(wk) ? one1 : held === 'walk' ? middle([wk]) : null, drift = by === null ? holdDrift(g, lidar, w, h, { window, minShare }) : null;
    if (alone && drift) { const has = nearestSource(Uint8Array.from(drift, (v) => (Number.isFinite(v) ? 1 : 0)), w, h).near, was = drift.slice(); for (let k = 0; k < n; k++) if (!Number.isFinite(lidar[k]) && !Number.isFinite(was[k]) && has[k] >= 0) drift[k] = was[has[k]]; }
    const T = tied ? tied.of[q] : null;
    const push = (k, z, i) => { const t = T ? T[i] : NaN, d = Number.isFinite(t) ? t : drift ? drift[k] : by; if (k >= 0 && k < n && Number.isFinite(d) && Number.isFinite(z)) { (lists[k] || (lists[k] = [])).push(z + d); if (how) how[k] |= Number.isFinite(t) ? 2 : 1; if (told) (told[k] || (told[k] = [])).push(q, z + d); } };
    if (wk.sk && wk.sz && wk.sk.length) for (let i = 0; i < wk.sk.length; i++) push(wk.sk[i], wk.sz[i], i);
    else for (let i = 0; i < wk.k.length; i++) push(wk.k[i], wk.z[i], i);
  }
  const ground = new Float32Array(n).fill(NaN), trust = new Uint8Array(n), band = new Float32Array(n);
  let passed = 0, twice = 0;
  const hist = new Array(12).fill(0), one = [], halves = [], many = new Uint8Array(n);
  for (let k = 0; k < n; k++) {
    const a = lists[k]; if (!a) continue;
    passed++; const asCame = a.slice(); a.sort((x, y) => x - y);
    hist[Math.min(hist.length - 1, a.length)]++;
    if (a.length >= 3) for (let i = 0; i < a.length; i++) {         // ONE PASS against the middle of the others: what a square seen once is worth
      const o = a.filter((_, j) => j !== i), m = o.length % 2 ? o[(o.length - 1) / 2] : (o[o.length / 2 - 1] + o[o.length / 2]) / 2;
      one.push(Math.abs(a[i] - m));
    }
    ground[k] = a.length % 2 ? a[(a.length - 1) / 2] : (a[a.length / 2 - 1] + a[a.length / 2]) / 2;
    if (a.length < 2) continue;
    twice++;
    let best = 0, b0 = 0, bw = Infinity;                 // the most passes within agreeM of one another; of equals, the tightest
    for (let i = 0, j = 0; i < a.length; i++) {
      if (j < i) j = i;
      while (j + 1 < a.length && a[j + 1] - a[i] <= agreeM) j++;
      const c = j - i + 1, wd = a[j] - a[i];
      if (c > best || (c === best && wd < bw)) { best = c; b0 = i; bw = wd; }
    }
    if (best >= 2 && best * 3 >= a.length * 2) {
      let s = 0; for (let i = b0; i < b0 + best; i++) s += a[i];
      ground[k] = s / best; trust[k] = Math.min(255, best); band[k] = bw;
    } else if (a.length >= manyN) {
      // MANY PASSES THAT SCATTER STILL PIN THEIR MIDDLE DOWN (2026-12-09; the owner: "I swear I walked past the same
      // spots numerous times"): a square passed manyN times or more is believed at its middle when the middle is sure
      // to seM (the passes' spread by their middle deviation, over the root of how many), though no two thirds of them
      // sit within agreeM. Two camps that disagree spread wide and are not believed.
      const med = ground[k], dev = a.map((v) => Math.abs(v - med)).sort((x, y) => x - y);
      const mad = dev.length % 2 ? dev[(dev.length - 1) / 2] : (dev[dev.length / 2 - 1] + dev[dev.length / 2]) / 2;
      const se = 1.25 * 1.4826 * mad / Math.sqrt(a.length);
      if (se <= seM) { trust[k] = Math.min(255, a.length); band[k] = 2 * se; many[k] = 1; }
    }
    if (trust[k] && asCame.length >= 4) {                             // THE WALKS AGAINST THEMSELVES: every other pass against the rest
      const mid = (v) => { v.sort((x, y) => x - y); return v.length % 2 ? v[(v.length - 1) / 2] : (v[v.length / 2 - 1] + v[v.length / 2]) / 2; };
      halves.push(Math.abs(mid(asCame.filter((_, i) => i % 2 === 0)) - mid(asCame.filter((_, i) => i % 2 === 1))));
    }
  }
  if (minNear > 0) {
    const lone = [];
    for (let r = 0; r < h; r++) for (let c = 0; c < w; c++) {
      const k = r * w + c; if (!trust[k]) continue;
      let m = 0;
      for (let dr = -1; dr <= 1; dr++) for (let dc = -1; dc <= 1; dc++) {
        if (!dr && !dc) continue;
        const rr = r + dr, cc = c + dc; if (rr >= 0 && rr < h && cc >= 0 && cc < w && trust[rr * w + cc]) m++;
      }
      if (m < minNear) lone.push(k);
    }
    for (const k of lone) trust[k] = 0;
  }
  const bands = []; let believed = 0, byMany = 0;
  for (let k = 0; k < n; k++) if (trust[k]) { believed++; if (many[k]) byMany++; bands.push(band[k]); }
  bands.sort((x, y) => x - y); one.sort((x, y) => x - y); halves.sort((x, y) => x - y);
  // passes: how many squares had 1, 2, ... 10, 11 or more passes (index = passes); onePass: one pass against the middle
  // of the others where three or more passed; halves: every other pass against the rest on believed squares of 4+
  return { ground, trust, passed, twice, believed, byMany, bandM: pct(bands, 0.5), passes: hist,
    onePass: { n: one.length, m50: pct(one, 0.5), m80: pct(one, 0.8), m95: pct(one, 0.95) },
    halves: { n: halves.length, m50: pct(halves, 0.5), m80: pct(halves, 0.8), m95: pct(halves, 0.95) }, ...(told ? { held: told } : {}), ...(how ? { how, byTime: tied.said } : {}) };
}
