/**
 * WALL FACES FROM THE 3D FILE'S OWN DOTS, WHOLE WALLS FIRST (docs/TWIN-TUNING.md 6.127; a DRAWING, off by default: no map, no fused model, no phone reference reads it).
 * Core session, 2027-01-02. STEP 0 ONLY: no page imports this yet; its one reader is scan/tools/wall-faces.mjs. No number of RULE may be changed (6.127 (4), no second form).
 * Pure: the bench and the page are to run the same lines. Reads what together-file.js parseTogether gives. Nothing of the lidar is read, nothing is squared or snapped, no dot is dropped.
 * Lengths are inches inside; a face is { p, t, a, b, lean }: a place on it 4 ft up, the way along it, from a to b along that way, and how far it leans (in across an in of height).
 */
export const RULE = {
  low: 1, high: 9,                // ft over the ground: the dots asked
  worth: [1, .6, .5, .15],        // a dot by the other looks: half or more agree, nobody else looked, a quarter to a half, under a quarter
  cell: 3, step: 1.5,             // in, degrees: the sweep
  tau: .35, k: 2.5, top: .8, bot: -.8,      // what a foot says: the log of its 9 in band over what stands 9 to 24 in off, less tau, held between bot and top, so that length counts and one thick clump does not
  drop: 1.6, least: 2.2, feet: 6, // a run ends where it has lost `drop`; asked from `least` up; ft
  same: 36, gap: 9,               // in: beside a stronger face nothing more is drawn. ft bridged between two runs of ONE line
  named: .75, both: .5, stands: 7,
  levels: [.40, .42, .44, .46, .48, .50, .52, .54, .56, .58, .60, .62, .64, .66, .68, .70], chance: .10, draws: 99, piece: 2, // THE SIGN: how much more a foot says for one line than the same feet do with their 2 ft pieces set off sideways by lot. The level is the FILE'S OWN: the lowest at which its dots, moved by lot, draw a tenth or less of the feet
  on: 6, beside: 36, own: 4, share: .45, tall: 12, joint: 6,      // the drawing, in and dots
};
const FT = 30.48, IN = 2.54, BUILT = 8;
const lot = (s) => () => { s = (s + 0x6D2B79F5) | 0; let t = Math.imul(s ^ s >>> 15, 1 | s); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; };
const median = (a) => { const b = Float64Array.from(a).sort(), n = b.length; return n ? (b[(n - 1) >> 1] + b[n >> 1]) / 2 : 0; };
const sum = (s) => { let q = 0; for (const v of s) q += v; return q; };

/** THE DOTS ASKED, those of one 3 in column and one 2 ft of height taken as one: named built and used by the map as built (2, or 3), `low` to `high` over the ground. One the map did not use is not asked */
export function wallDots(T, R = RULE) {
  const n = T.hdr.n, { pos, col, used, over, asked } = T, lo = (R.low - .17) * FT / 10, hi = R.high * FT / 10; let m = 0, x0 = 1e9, y0 = 1e9, x1 = -1e9, y1 = -1e9; const at = new Int32Array(n);
  for (let i = 0; i < n; i++) if (col[i * 4 + 3] === BUILT && (used[i] === 2 || used[i] === 3) && over[i] >= lo && over[i] <= hi) { at[m++] = i; const x = pos[i * 3], y = pos[i * 3 + 1]; if (x < x0) x0 = x; if (x > x1) x1 = x; if (y < y0) y0 = y; if (y > y1) y1 = y; }
  const c = R.cell * IN, W = Math.floor((x1 - x0) / c) + 1, H = Math.floor((y1 - y0) / c) + 1, Z = 5; if (m < 200) return { m: 0 };      // (the file's own reach, 1,075 ft either way, is the most there can be: one dot put far out by mistake costs time and no face)
  const id = new Int32Array(W * H * Z); let k = 0; const X = new Float32Array(m), Y = new Float32Array(m), E = new Float32Array(m), w = new Float32Array(m);
  for (let j = 0; j < m; j++) { const i = at[j], x = pos[i * 3], y = pos[i * 3 + 1], z = over[i] * 10, s = asked[i], v = s === 255 ? R.worth[1] : s >= 100 ? R.worth[0] : s >= 50 ? R.worth[2] : R.worth[3], g = (Math.floor((y - y0) / c) * W + Math.floor((x - x0) / c)) * Z + Math.min(Z - 1, Math.floor(z / 61)); let q = id[g]; if (!q) q = id[g] = ++k; q--; X[q] += x * v; Y[q] += y * v; E[q] += z * v; w[q] += v; }
  for (let q = 0; q < k; q++) { X[q] /= w[q] * IN; Y[q] /= w[q] * IN; E[q] = E[q] / w[q] / IN - 48; }
  return { m: k, dots: m, x: X.subarray(0, k), y: Y.subarray(0, k), z: E.subarray(0, k), w: w.subarray(0, k), x0: x0 / IN, y0: y0 / IN, x1: x1 / IN, y1: y1 / IN };
}
/** the plan in 3 in cells */
function plan(D, R) {
  const W = Math.floor((D.x1 - D.x0) / R.cell) + 1, H = Math.floor((D.y1 - D.y0) / R.cell) + 1, g = new Float32Array(W * H); for (let i = 0; i < D.m; i++) g[Math.min(H - 1, Math.floor((D.y[i] - D.y0) / R.cell)) * W + Math.min(W - 1, Math.floor((D.x[i] - D.x0) / R.cell))] += D.w[i];
  let n = 0; for (let i = 0; i < g.length; i++) if (g[i] > 0) n++; const mx = (D.x0 + D.x1) / 2, my = (D.y0 + D.y1) / 2, x = new Float32Array(n), y = new Float32Array(n), w = new Float32Array(n); n = 0; for (let i = 0; i < g.length; i++) if (g[i] > 0) { x[n] = D.x0 + ((i % W) + .5) * R.cell - mx; y[n] = D.y0 + (Math.floor(i / W) + .5) * R.cell - my; w[n++] = g[i]; }
  return { x, y, w, n, mx, my, r: Math.hypot(D.x1 - D.x0, D.y1 - D.y0) / 2 + 40 };
}
const says = (a, side, R) => Math.max(R.bot, Math.min(R.top, Math.log((a + R.k) / (side + R.k)) - R.tau));
/** the runs of a row of feet: [from, to, score], each ended where it has lost `drop` */
function runs(s, n, R) {
  const out = []; let i = 0;
  while (i < n) { if (!(s[i] > 0)) { i++; continue; } let q = 0, best = 0, end = i; for (let j = i; j < n; j++) { q += s[j]; if (q > best) { best = q; end = j + 1; } if (q < best - R.drop || q <= 0) break; } if (best > 0) out.push([i, end, best]); i = Math.max(end, i + 1); }
  return out;
}
/** every straight run of every bearing and distance. Only rows that hold something are asked */
function sweep(P, R) {
  const V = Math.ceil(2 * P.r / R.cell) + 1, U = Math.ceil(2 * P.r / 12) + 1, H = new Float32Array(V * U), full = new Uint8Array(V), out = [], s = new Float32Array(U), cu = new Float32Array((V + 1) * U), none = -R.tau;
  for (let d = 0; d < 180 - 1e-6; d += R.step) {
    const c = Math.cos(d * Math.PI / 180), e = Math.sin(d * Math.PI / 180), ck = 1 / R.cell; H.fill(0); full.fill(0);      // along (c, e), across (e, -c)
    for (let i = 0; i < P.n; i++) { const x = P.x[i], y = P.y[i]; const v = ((x * e - y * c + P.r) * ck) | 0; full[v] = 1; H[v * U + (((x * c + y * e + P.r) / 12) | 0)] += P.w[i]; }
    for (let a = 0, z = V * U; a < z; a++) cu[a + U] = cu[a] + H[a];
    for (let v = 9; v < V - 9; v++) {
      if (!(full[v - 1] | full[v] | full[v + 1])) continue; let any = false; const p = (v + 2) * U, m = (v - 1) * U, f1 = (v + 8) * U, f0 = (v + 3) * U, b1 = (v - 2) * U, b0 = (v - 7) * U;
      for (let u = 0; u < U; u++) { const a = (cu[p + u] - cu[m + u]) / 3; if (a < 1) { s[u] = none; continue; } const f = (cu[f1 + u] - cu[f0 + u]) / 5, b = (cu[b1 + u] - cu[b0 + u]) / 5, o = (f > b ? f : b) * .5 + (f + b) * .25; if (a + R.k <= .635 * (o + R.k)) { s[u] = R.bot; continue; } s[u] = says(a, o, R); if (s[u] > 0) any = true; }
      if (any) for (const [a, b, q] of runs(s, U, R)) if (q >= R.least) out.push({ q, d, v: (v + .5) * R.cell - P.r, a: a * 12 - P.r, b: b * 12 - P.r });
    }
  }
  return out.sort((a, b) => b.q - a.q || a.d - b.d || a.v - b.v);
}
/** the dots by 2 ft plan squares, to fetch those round a line */
function buckets(D) {
  const S = 24, a = D.x0, b = D.y0, W = Math.floor((D.x1 - a) / S) + 1, H = Math.floor((D.y1 - b) / S) + 1, at = new Int32Array(W * H + 1), id = new Int32Array(D.m), key = new Int32Array(D.m); for (let i = 0; i < D.m; i++) at[(key[i] = Math.min(H - 1, Math.floor((D.y[i] - b) / S)) * W + Math.min(W - 1, Math.floor((D.x[i] - a) / S))) + 1]++; for (let i = 0; i < W * H; i++) at[i + 1] += at[i]; const to = at.slice(); for (let i = 0; i < D.m; i++) id[to[key[i]]++] = i;
  return (f, reach, more = 36) => { const out = [], r = reach + 20, sx = f.p[0] + f.t[0] * (f.a + f.b) / 2, sy = f.p[1] + f.t[1] * (f.a + f.b) / 2, hl = (f.b - f.a) / 2 + more, ex = Math.abs(f.t[0]) * hl + reach + S, ey = Math.abs(f.t[1]) * hl + reach + S;
    for (let y = Math.max(0, Math.floor((sy - ey - b) / S)); y <= Math.min(H - 1, Math.floor((sy + ey - b) / S)); y++) for (let x = Math.max(0, Math.floor((sx - ex - a) / S)); x <= Math.min(W - 1, Math.floor((sx + ex - a) / S)); x++) { const gx = a + (x + .5) * S - f.p[0], gy = b + (y + .5) * S - f.p[1]; if (Math.abs(gx * f.t[1] - gy * f.t[0]) > r) continue; for (let i = at[y * W + x]; i < at[y * W + x + 1]; i++) out.push(id[i]); } return out; };
}
const across = (f, D, i) => (D.x[i] - f.p[0]) * f.t[1] - (D.y[i] - f.p[1]) * f.t[0] - f.lean * D.z[i];      // + to its right
const along = (f, D, i) => (D.x[i] - f.p[0]) * f.t[0] + (D.y[i] - f.p[1]) * f.t[1];

/** a face set on its dots: place, turn and lean all free, each foot with one voice however many its dots */
function settle(f, D, near) {
  let g = { ...f }; const ids = near(g, 30, 0), L = (g.b - g.a) / 2, mid = (g.a + g.b) / 2, n = Math.max(1, Math.ceil((g.b - g.a) / 12)), mass = new Float32Array(n), K = new Float32Array(ids.length * 5);
  for (const h of [12, 10, 8, 7, 6, 6]) {
    mass.fill(0); let m = 0, A = 0, B = 0, C = 0, Q = 0, E = 0, F = 0, b0 = 0, b1 = 0, b2 = 0;
    for (const i of ids) { const u = along(g, D, i); if (u < g.a || u >= g.b) continue; const r = across(g, D, i); if (r >= h || r <= -h) continue; const e = 1 - (r / h) * (r / h), k = e * e * D.w[i], c = Math.min(n - 1, Math.floor((u - g.a) / 12)); mass[c] += k; K[m] = u; K[m + 1] = r; K[m + 2] = D.z[i]; K[m + 3] = k; K[m + 4] = c; m += 5; }
    if (m < 100) return null; const typical = median(mass.filter((v) => v > 0)) || 1;
    for (let j = 0; j < m; j += 5) { const k = K[j + 3] / Math.max(typical, mass[K[j + 4]]), u = (K[j] - mid) / L, z = K[j + 2] / 48, r = K[j + 1]; A += k; B += k * u; C += k * z; Q += k * u * u; E += k * u * z; F += k * z * z; b0 += k * r; b1 += k * u * r; b2 += k * z * r; }
    Q += .02 * A; F += .02 * A; const det = A * (Q * F - E * E) - B * (B * F - E * C) + C * (B * E - Q * C); if (!(Math.abs(det) > 1e-9)) return null;
    const s0 = (b0 * (Q * F - E * E) - B * (b1 * F - E * b2) + C * (b1 * E - Q * b2)) / det, s1 = (A * (b1 * F - E * b2) - b0 * (B * F - E * C) + C * (B * b2 - b1 * C)) / det, s2 = (A * (Q * b2 - E * b1) - B * (B * b2 - b1 * C) + b0 * (B * E - Q * C)) / det;
    const turn = s1 / L, nx = g.t[1], ny = -g.t[0], off = s0 - turn * mid, t0 = g.t[0] + turn * nx, t1 = g.t[1] + turn * ny, l = Math.hypot(t0, t1); g = { ...g, p: [g.p[0] + off * nx, g.p[1] + off * ny], t: [t0 / l, t1 / l], lean: g.lean + s2 / 48 };
  }
  return g;
}
/** the dots round a face, by feet along (from `more` before its start to `more` past its end) and 3 in rows across, 36 in either side */
function strip(f, D, near, more = 0) {
  const n = Math.round((f.b - f.a) / 12) + 2 * more, a = f.a - more * 12, M = new Float32Array(n * 24);
  for (const i of near(f, 36, more * 12 + 12)) { const c = Math.floor((along(f, D, i) - a) / 12); if (c < 0 || c >= n) continue; const r = across(f, D, i); if (r < -36 || r >= 36) continue; M[c * 24 + Math.floor((r + 36) / 3)] += D.w[i]; }
  return { M, n, a };
}
const rows = (M, c, p, q) => { let v = 0; for (let k = p; k < q; k++) v += M[c * 24 + k]; return v; };
function feetOf({ M, n }, R) { const s = new Float32Array(n); for (let c = 0; c < n; c++) { const A = (rows(M, c, 11, 13) + .5 * (M[c * 24 + 10] + M[c * 24 + 13])) / 3, F = rows(M, c, 15, 20) / 5, B = rows(M, c, 4, 9) / 5; s[c] = says(A, Math.max(F, B) * .5 + (F + B) * .25, R); } return s; }
const trimmed = (f, D, near, R) => { const S = strip(f, D, near, 4), g = runs(feetOf(S, R), S.n, R).sort((x, y) => y[2] - x[2])[0]; return g ? { ...f, a: S.a + g[0] * 12, b: S.a + g[1] * 12, q: g[2] } : null; };

/** which feet of f lie beside g */
function beside(f, g, R, o) {
  if (Math.abs(f.t[0] * g.t[0] + f.t[1] * g.t[1]) < .82) return;
  for (let c = 0; c < o.length; c++) { const u = f.a + (c + .5) * 12, x = f.p[0] + f.t[0] * u - g.p[0], y = f.p[1] + f.t[1] * u - g.p[1], v = x * g.t[0] + y * g.t[1]; if (v > g.a - 6 && v < g.b + 6 && Math.abs(x * g.t[1] - y * g.t[0]) < R.same) o[c] = 1; }
}
/** the longest stretch of f no stronger face has */
function free(f, F, R) {
  const n = Math.round((f.b - f.a) / 12), o = new Uint8Array(n); for (const g of F) beside(f, g, R, o);
  let best = [0, 0], i = 0; while (i < n) { if (o[i]) { i++; continue; } let j = i; while (j < n && !o[j]) j++; if (j - i > best[1] - best[0]) best = [i, j]; i = j; }
  return { ...f, a: f.a + best[0] * 12, b: f.a + best[1] * 12, cut: best[1] - best[0] < n };
}
/** one line for two runs, where it serves both about as well as their own two do */
function oneOf(f, g, D, near, R) {
  if (Math.abs(f.t[0] * g.t[0] + f.t[1] * g.t[1]) < .97) return null;
  const E = [g.a, g.b].map((u) => { const x = g.p[0] + g.t[0] * u - f.p[0], y = g.p[1] + g.t[1] * u - f.p[1]; return [x * f.t[0] + y * f.t[1], x * f.t[1] - y * f.t[0]]; }), lo = Math.min(E[0][0], E[1][0]), hi = Math.max(E[0][0], E[1][0]);
  if (Math.max(lo - f.b, f.a - hi) > R.gap * 12 || Math.max(Math.abs(E[0][1]), Math.abs(E[1][1])) > 24) return null;
  const h = settle({ ...f, a: Math.min(f.a, lo), b: Math.max(f.b, hi) }, D, near); if (!h || Math.abs(h.lean) >= .2) return null; let q = 0; for (const v of feetOf(strip(h, D, near), R)) q += Math.max(v, -.15); return q >= f.q + g.q - .9 ? { ...h, q } : null;
}
export function findWalls(D, R = RULE) {
  if (!D.m) return []; const near = buckets(D), P = plan(D, R), F = []; D.near = near;
  for (const c of sweep(P, R)) {
    const e = c.d * Math.PI / 180, t = [Math.cos(e), Math.sin(e)]; let f = free({ p: [P.mx + c.v * t[1], P.my - c.v * t[0]], t, a: c.a, b: c.b, lean: 0, q: c.q }, F, R); if (f.b - f.a < R.feet * 12 || f.cut && (f.b - f.a) / 12 * R.top < R.least) continue;
    for (let k = 0; k < 3 && f; k++) { f = settle(f, D, near); f = f && trimmed(f, D, near, R); f = f && free(f, F, R); if (f && f.b - f.a < R.feet * 12) f = null; }
    if (f && (f = settle(f, D, near)) && Math.abs(f.lean) < .2) { f.q = sum(feetOf(strip(f, D, near), R)); if (f.q >= R.least) { F.push(f); F.sort((x, y) => y.q - x.q); } }
  }
  for (let again = true; again;) { again = false; out: for (let i = 0; i < F.length; i++) for (let j = 0; j < F.length; j++) { if (i === j || F[i].b - F[i].a < F[j].b - F[j].a) continue; const g = oneOf(F[i], F[j], D, near, R); if (g) { F.splice(Math.max(i, j), 1); F.splice(Math.min(i, j), 1); F.push(g); again = true; break out; } } }
  return F.sort((x, y) => (y.b - y.a) - (x.b - x.a) || x.p[0] - y.p[0]);
}

/** DO ITS FEET FOLLOW ONE LINE? Each foot says how much more stands in each 3 in row (and half of the rows beside it) than an even spread would put there; the best line through them (any place, a turn of up to 9 in end to end)
 *  against the best line once the face's 2 ft pieces are each set off sideways by lot. -> how much more a foot says, in the middle of `draws` lots. No name, no height and no other face is asked */
export function oneLine({ M, n }, R = RULE) {
  const K = 24, S = new Float32Array(n * K), r = lot(n * 7919 + 1), sh = new Int32Array(n), at = [];
  for (let c = 0; c < n; c++) { const all = rows(M, c, 0, K), g = (i) => M[c * K + (i + K) % K]; for (let j = 0; j < K; j++) S[c * K + j] = Math.max(-.5, Math.min(1, Math.log((g(j) + .5 * (g(j - 1) + g(j + 1)) + 1) / ((all + 6) * 2 / K + 1)))); }
  for (let e = -3; e <= 3; e++) at.push(Int32Array.from({ length: n }, (_, c) => Math.round(e * ((c + .5) / n - .5))));
  const best = () => { let m = -1e9; for (const o of at) for (let j = 0; j < K; j++) { let s = 0; for (let c = 0; c < n; c++) s += S[c * K + (j + o[c] + sh[c] + 4 * K) % K]; if (s > m) m = s; } return m; };
  const real = best(); let z = 0, zz = 0; for (let i = 0; i < R.draws; i++) { const o = Math.floor(r() * R.piece); let v = 0; for (let c = 0; c < n; c++) { if (!c || (c + o) % R.piece === 0) v = Math.floor(r() * K); sh[c] = v; } const q = best(); z += q; zz += q * q; }
  if (R.all) return [(real - z / R.draws) / n, Math.sqrt(Math.max(0, zz / R.draws - (z / R.draws) ** 2)) / n, real / n]; return (real - z / R.draws) / n;
}

/** what every other dot of the file, but those that stand on the lidar, says of each face: how many at it, 1 to 7 ft up, carry another name; ground close on both sides; how high its dots stand */
function beyond(T, F) {
  const { pos, col, used, over } = T, N = F.map(() => ({ built: 0, other: 0, l: 0, r: 0, on: new Float32Array(15) })), S = 120, G = new Map();
  F.forEach((f, k) => { for (let u = f.a - 30; u <= f.b + 30; u += 30) for (let v = -90; v <= 90; v += 30) { const key = Math.floor((f.p[0] + f.t[0] * u + f.t[1] * v) / S) * 4096 + Math.floor((f.p[1] + f.t[1] * u - f.t[0] * v) / S); let s = G.get(key); if (!s) G.set(key, s = []); if (!s.includes(k)) s.push(k); } });
  const g0 = -130, gw = 260, grid = new Array(gw * gw); for (const [key, v] of G) { const a = Math.floor((key + 2048) / 4096), b = key - a * 4096; if (a >= g0 && a < g0 + gw && b >= g0 && b < g0 + gw) grid[(a - g0) * gw + b - g0] = v; }
  for (let i = 0; i < T.hdr.n; i++) { if (used[i] === 4) continue; const x = pos[i * 3] / IN, y = pos[i * 3 + 1] / IN, a = Math.floor(x / S) - g0, b = Math.floor(y / S) - g0; if (a < 0 || b < 0 || a >= gw || b >= gw) continue; const L = grid[a * gw + b]; if (!L) continue; const h = over[i] * 10 / FT, kd = col[i * 4 + 3];
    for (const k of L) { const f = F[k], dx = x - f.p[0], dy = y - f.p[1], u = dx * f.t[0] + dy * f.t[1]; if (u < f.a || u >= f.b) continue; const r = dx * f.t[1] - dy * f.t[0] - f.lean * (h * 12 - 48), q = N[k];
      if (used[i] === 1 && kd !== BUILT) { if (r > 18 && r < 60) q.r++; else if (r < -18 && r > -60) q.l++; continue; } if (r > 9 || r < -9) continue;
      if (h > 1 && h < 7) { if (kd === BUILT) q.built++; else if (kd === 2 || kd === 6 || kd === 12 || kd === 7) q.other++; } if (kd === BUILT && used[i] > 1 && h < 15 && r <= 6 && r >= -6) q.on[Math.floor(h)]++; } }
  return N.map((q, k) => { const n = Math.round((F[k].b - F[k].a) / 12) * 3.5, hi = Math.max(q.l, q.r), m = (q.on[2] + q.on[3] + q.on[4] + q.on[5]) / 4; let top = 2; while (top < 15 && q.on[top] >= m / 3) top++; return { named: q.built / Math.max(1, q.built + q.other), both: hi >= n ? Math.min(q.l, q.r) / hi : 0, top }; });
}
/** each no has its word; the dots of such a face stay as they are today */
export const word = (f, level, R = RULE) => (f.named < R.named ? 'named something else' : f.both > R.both ? 'ground close on both sides' : f.top < R.stands ? 'not seen to stand 7 ft' : !(f.gain >= level) ? 'no more one line than chance' : '');

/** ALL FACES found in a file, each with its signs. plate: the feet that may be drawn */
export function findFaces(T, R = RULE) {
  const D = wallDots(T, R), F = findWalls(D, R), N = beyond(T, F);
  F.forEach((f, k) => {
    const S = strip(f, D, D.near), s = feetOf(S, R); Object.assign(f, N[k], { gain: oneLine(S, R), from: f.a }); if (R.keepStrip) f.strip = S; f.plate = new Uint8Array(S.n);
    for (let c = 0; c < S.n; c++) {      // a foot is drawn where the 3 ft round it speak for the wall and no other sheet 11 in or more off, over 4 ft, holds as much
      let q = 0; for (let j = Math.max(0, c - 1); j < Math.min(S.n, c + 2); j++) q += s[j]; const V = new Float32Array(24), c0 = Math.max(0, Math.min(c - 1, S.n - 4)); for (let j = c0; j < Math.min(S.n, c0 + 4); j++) for (let v = 0; v < 24; v++) V[v] += S.M[j * 24 + v];
      const mine = V[11] + V[12] + .5 * (V[10] + V[13]); let riv = 0; for (let v = 0; v + 3 <= 24; v++) if (Math.abs((v + 1.5) * 3 - 36) >= 11) riv = Math.max(riv, V[v] + V[v + 1] + V[v + 2]); f.plate[c] = q > 0 && riv < mine ? 1 : 0;
    }
  });
  return F;
}
export const feetAt = (F, level, R = RULE) => F.reduce((s, f) => s + (word(f, level, R) ? 0 : sum(f.plate)), 0);
/** THE FILE'S OWN LEVEL. real: its faces; chances: for each way of moving the dots, the faces of each draw. The lowest level at which every way draws `chance` of the real feet or less in the mean; none: null, and no face is drawn for this file */
export function levelOf(real, chances, R = RULE) { for (const l of R.levels) { const n = feetAt(real, l, R); if (n > 0 && chances.every((C) => C.reduce((s, F) => s + feetAt(F, l, R), 0) / C.length <= R.chance * n)) return l; } return null; }
/** THE FACES DRAWN at a level, as copies: corners closed, joints that step left open. alone: it meets no other drawn face within 4 ft of an end (a wall, a fence or a hedge: a look, never a no) */
export function drawnFaces(F, level, R = RULE) {
  const K = level == null ? [] : F.filter((f) => !word(f, level, R)).map((f) => ({ ...f, plate: f.plate.slice() })); corners(K); joints(K, R);
  for (const f of K) f.alone = !f.met && !K.some((g) => g !== f && Math.abs(f.t[0] * g.t[1] - f.t[1] * g.t[0]) > .3 && ends(f).some((e) => ends(g).some((h) => Math.hypot(e[0] - h[0], e[1] - h[1]) < 48)));
  return K;
}
const ends = (f) => [f.a, f.b].map((u) => [f.p[0] + f.t[0] * u, f.p[1] + f.t[1] * u]);
/** two drawn faces that cross near an end of each are ended there, at any angle over some 17 degrees: carried on 12 in at most, cut back 18 at most; a wider gap stays open */
function corners(F, on = 12, off = 18) {
  for (let i = 0; i < F.length; i++) for (let j = i + 1; j < F.length; j++) {
    const f = F[i], g = F[j], det = f.t[0] * g.t[1] - f.t[1] * g.t[0]; if (Math.abs(det) < .3) continue; const dx = g.p[0] - f.p[0], dy = g.p[1] - f.p[1], u = (dx * g.t[1] - dy * g.t[0]) / det, v = (dx * f.t[1] - dy * f.t[0]) / det;
    const by = (h, w) => { const e = Math.abs(w - h.a) < Math.abs(w - h.b) ? 'a' : 'b', more = e === 'a' ? h.a - w : w - h.b; return more <= on && more >= -off ? e : ''; }, a = by(f, u), b = by(g, v); if (a && b) { f[a] = u; g[b] = v; f.met = (f.met || 0) + 1; g.met = (g.met || 0) + 1; }
  }
}
/** two faces end to end along one wall that do not stand in one line there: where they step more than `joint`, the last foot of each stays dots, so that no two plates are butted that do not meet. f.step: how far, in */
function joints(F, R) {
  for (let i = 0; i < F.length; i++) for (let j = i + 1; j < F.length; j++) { const f = F[i], g = F[j], d = f.t[0] * g.t[0] + f.t[1] * g.t[1]; if (Math.abs(d) < .94) continue;
    for (const e of ['a', 'b']) for (const h of ['a', 'b']) { const x = g.p[0] + g.t[0] * g[h] - f.p[0] - f.t[0] * f[e], y = g.p[1] + g.t[1] * g[h] - f.p[1] - f.t[1] * f[e], u = x * f.t[0] + y * f.t[1], v = Math.abs(x * f.t[1] - y * f.t[0]); if (Math.abs(u) > 30 || v > R.same || v <= R.joint || (e === 'a') === (h === 'a' === d > 0)) continue;
      for (const [s, q] of [[f, e], [g, h]]) { s.step = Math.max(s.step || 0, v); if (q === 'a') s.plate[0] = 0; else s.plate[s.plate.length - 1] = 0; } } }
}

/** HOW IT IS DRAWN. Squares of a foot on each face: full where it holds 4 dots within 6 in of the face and 45 in 100 of what the face's middle square holds, so an unseen spot stays open, as does a square with fewer than two full ones at its sides; each in the middle colour of ITS OWN dots, so a window or a door keeps its colour.
 *  on[i], each dot: 0 as today; 1 laid on face to[i] (a full square's dot, within 6 in); 2 small and faint (within 36 in of a full square's foot, and NO other look bears it out). A dot another look bears out is never dimmed and never moved over 6 in */
export function lay(T, K, R = RULE) {
  const sq = new Map(), key = (a, b) => (a + 4096) * 8192 + b + 4096, { pos, col, used, over, asked } = T, n = T.hdr.n, on = new Uint8Array(n), to = new Int16Array(n).fill(-1), cell = new Int32Array(n), far = new Float32Array(n), H = R.tall;
  K.forEach((f, q) => { f.u0 = f.a; f.nt = Math.max(1, Math.ceil((f.b - f.a) / 12)); f.n = new Uint16Array(f.nt * H); f.rgb = new Float32Array(f.nt * H * 3); for (let t = f.a; t <= f.b; t += 4) for (let d = -R.beside - 6; d <= R.beside + 6; d += 4) { const k = key(Math.floor((f.p[0] + f.t[0] * t + f.t[1] * d) / 12), Math.floor((f.p[1] + f.t[1] * t - f.t[0] * d) / 12)), s = sq.get(k); if (!s) sq.set(k, [q]); else if (!s.includes(q)) s.push(q); } });
  for (let i = 0; i < n; i++) { if (col[i * 4 + 3] !== BUILT || used[i] === 4) continue; const x = pos[i * 3] / IN, y = pos[i * 3 + 1] / IN, s = sq.get(key(Math.floor(x / 12), Math.floor(y / 12))); if (!s) continue; const z = over[i] * 10 / IN, h = Math.floor(z / 12); if (h >= H) continue; let b = R.beside, bq = -1, bu = 0; for (const q of s) { const f = K[q], X = x - f.p[0], Y = y - f.p[1], u = X * f.t[0] + Y * f.t[1], d = Math.abs(X * f.t[1] - Y * f.t[0] - f.lean * (z - 48)); if (u >= f.a && u <= f.b && d < b) { b = d; bq = q; bu = u; } } if (bq < 0) continue; to[i] = bq; far[i] = b; cell[i] = Math.min(K[bq].nt - 1, Math.floor((bu - K[bq].a) / 12)) * H + h; if (b <= R.on) { const f = K[bq], c = cell[i]; f.n[c]++; for (let j = 0; j < 3; j++) f.rgb[c * 3 + j] += (col[i * 4 + j] - f.rgb[c * 3 + j]) / f.n[c]; } }
  for (const f of K) { const v = [...f.n].filter((x) => x >= R.own), least = Math.max(R.own, R.share * median(v)); f.full = Uint8Array.from(f.n, (x, i) => { const c = Math.floor((f.a + (Math.floor(i / H) + .5) * 12 - f.from) / 12); return x >= least && f.plate[Math.max(0, Math.min(f.plate.length - 1, c))] ? 1 : 0; }); { const g = f.full.slice(), on = (c, h) => (c >= 0 && h >= 0 && c < f.nt && h < H ? g[c * H + h] : 0); for (let i = 0; i < g.length; i++) { const c = Math.floor(i / H), h = i % H; if (g[i] && on(c - 1, h) + on(c + 1, h) + on(c, h - 1) + on(c, h + 1) < 2) f.full[i] = 0; } } f.any = Uint8Array.from({ length: f.nt }, (_, c) => (f.full.subarray(c * H, c * H + H).some((x) => x) ? 1 : 0)); }
  for (let i = 0; i < n; i++) { if (to[i] < 0) continue; const f = K[to[i]]; if (far[i] <= R.on && f.full[cell[i]]) on[i] = 1; else if (f.any[Math.floor(cell[i] / H)] && !(asked[i] >= 100 && asked[i] <= 200)) on[i] = 2; }
  return { on, to };
}

/** CHANCE, two kinds. whole: the built dots cut in columns `size` cm square, each turned about itself and set 1 to 3 ft aside by lot, all walks together. by walk: every `size` of every walk set 2 to 6 ft aside its own way */
export function turned(T, seed, size = 61) { const r = lot(seed), pos = T.pos.slice(), M = new Map(); for (let i = 0; i < T.hdr.n; i++) { if (T.col[i * 4 + 3] !== BUILT) continue; const X = pos[i * 3], Y = pos[i * 3 + 1], c = Math.floor(X / size), d = Math.floor(Y / size), k = c * 9999 + d; let m = M.get(k); if (!m) { const g = r() * 6.283, h = r() * 6.283, v = 30 + 61 * r(); M.set(k, m = [Math.cos(g), Math.sin(g), v * Math.cos(h), v * Math.sin(h)]); } const x = X - (c + .5) * size, y = Y - (d + .5) * size; pos[i * 3] = (c + .5) * size + x * m[0] - y * m[1] + m[2]; pos[i * 3 + 1] = (d + .5) * size + x * m[1] + y * m[0] + m[3]; } return { ...T, pos }; }
export function strewn(T, seed, size = 122) { const r = lot(seed), pos = T.pos.slice(); for (const w of T.walks) { const M = new Map(); for (let i = w.start; i < w.start + w.n; i++) { if (T.used[i] < 2) continue; const k = Math.floor(pos[i * 3] / size) * 9999 + Math.floor(pos[i * 3 + 1] / size); let m = M.get(k); if (!m) { const h = r() * 6.283, v = 61 + 122 * r(); M.set(k, m = [v * Math.cos(h), v * Math.sin(h)]); } pos[i * 3] += m[0]; pos[i * 3 + 1] += m[1]; } } return { ...T, pos }; }

/** WHAT A PAGE WOULD FETCH BESIDE THE 3D FILE: the faces, not one dot; and back, as lay() wants them */
export const asFile = (K, level) => JSON.stringify({ v: 1, level, faces: K.map((f) => ({ p: f.p.map((v) => +v.toFixed(1)), t: f.t.map((v) => +v.toFixed(5)), a: +f.a.toFixed(1), b: +f.b.toFixed(1), from: +f.from.toFixed(1), lean: +f.lean.toFixed(4), plate: [...f.plate].join(''), alone: f.alone ? 1 : 0 })) });
export const fromFile = (o) => o.faces.map((f) => ({ ...f, plate: Uint8Array.from(f.plate, Number), alone: !!f.alone }));
