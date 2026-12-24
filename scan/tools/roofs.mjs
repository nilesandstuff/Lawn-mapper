/**
 * A ROOF BY ITS HEIGHT, ON HALF-METRE SQUARES (core session, 2026-12-24; docs/TWIN-TUNING.md 6.54, 6.56). NOT YET READ BY ANYTHING LIVE: it is on trial in scan/tools/roof-cubes.mjs, and is to
 * move to public/shade/ as it is once it is believed (then `../../public/shade/` in the import lines becomes `./`). Pure: no page, no file, no node.
 *
 * WHY. The shade map's canopy is cubes a metre wide and a metre tall (canopy.js). That suits a crown, which light passes through; a roof stops light AT a height, and a cube with a little of a
 * roof in it stops nearly all the light over its whole height, or part of it, or none. On made-up houses roofs came out some 1.5 ft too tall, their rims smeared over a metre and more, and the
 * walls under a thin column's roof partly open. Thinning the top cube by how full it is does not cure it: half as dense, it still stops nine tenths of the light in a metre.
 *
 * WHAT IT MAKES (the form is shared with the photos' tool and the bench's light files, light-roofs.f32 and light-roofs-under.u8): on the FUSED grid's half-metre columns (fuse.js fusedGrid: twice the
 * lidar grid's columns each way, row r from the north, column c, index f = r * w + c)
 *   top    Float32  the roof's top there, in the grid's own height (absolute metres, as z0 + l * dz and ground are), NaN where there is no roof
 *   under  Uint8    1: solid from the grass to that top (inside the walls); 0: an overhang, only the roof's own thickness (SLAB_M) under its top is solid and the air below is open
 * A ray is stopped by roofStops. Where a column has a roof by height, its built and part-built cubes stop nothing by themselves any more (roofCubes says which, and what is left in them); what
 * stands higher over the roof, a crown, stays as it is.
 *
 * WHERE THE HEIGHTS COME FROM: the lidar's own returns in and beside the columns structures.js calls a building or a low structure. A roof is planes, and at 2 pulses a square metre a half-metre
 * square has a return of its own one time in two, so a square's height is not its own returns' but that of the plane they lie on, found from all the returns round it that lie on it (planesOf).
 *   - A CROWN OVER THE ROOF: only a pulse's LAST echo is asked for a plane (the branches answer first), and a roof's plane is where many last echoes agree to a hand's width.
 *   - A RIDGE, A VALLEY: where two planes meet, the lower of the two over a ridge, the higher in a valley. A STEP between two roofs: whichever plane the returns nearest the square lie on.
 *   - A SMALL DORMER, too small for a plane: a square where most returns are lone echoes over the plane takes their own height. They never bend the plane (it is made only of what lies on it). A CHIMNEY
 *     is too small even for that (two or three squares, their returns mixed with the roof's): it keeps the cubes it has today, as anything standing over the roof does.
 *   - A FLIGHT'S RETURNS FROM A WALL lie on no roof plane and count for nothing; neither do they raise anything.
 *   - A PATCH THAT DOES NOT LIE ON PLANES KEEPS ITS CUBES, exactly as canopy.js laid them: a roof too broken for this, a ragged evergreen that structures.js calls a building. A clipped hedge or a smooth
 *     yew so called does lie on planes, near enough, and is given a top like a roof's (as solid as canopy.js makes it today; roof-cubes.mjs evergreen says what that does to the light).
 * WHERE THE ROOF ENDS: where half the pulses round a square (nearer ones counting more) came back from the roof and half went on past it (KNOBS.half). A pulse that went past is put where it passed
 * the roof's height, not where it landed: the laser leans, by as much as its own split echoes say (leaning). Where nothing came back at all beside it (water), it ends where the returns do.
 * WHERE THE WALLS ARE: structures.js wallsOf, the owner's number (2 ft in from the roof's edge), on this outline. A thing too narrow to have an inside by that rule (a garden wall, a truck) is solid.
 *
 * WHAT IT CANNOT KNOW: whether a roof stands on walls or on posts (a porch, a carport): it is taken as walls, as canopy.js takes it. How far a roof hangs over: 2 ft always (none, on a shop with a
 * parapet or a tank: too light beside it). Which returns at a roof's height, or under it, are a tree's: of a tree that touches the wall a tenth to a third of the returns are counted the house's (a
 * smooth, dense crown over a whole roof may be taken for the roof), which costs the light next to nothing (roof-cubes.mjs bytree).
 */
import { GRASS_M, MAX_OVER_M } from '../../public/shade/canopy.js';
import { mercScale } from '../../public/shade/ept.js';
import { BUILDING, STRUCTURE, STRUCTURE_FLOOR_M, NOISE, wallsOf, WALL_INSET_M } from '../../public/shade/structures.js';

export const ROOF_SUB = 2;          // half-metre squares to the lidar's metre, each way (fuse.js FUSE_SUB)
const BRIDGE = 17;                  // the survey's class for a bridge's deck: open under it, so it is no roof here and keeps its cubes
export const SLAB_M = 0.3;          // how thick a roof is where it hangs over (the common form)
/** The numbers of this file. Chosen on one set of made-up houses, reported on another (roof-cubes.mjs choose, run), but for `half` and `inset`, which mean what they say. */
export const KNOBS = {
  tol: 0.12,                        // a return lies on a plane when it is no farther from it than this, up or down (a flight's noise is 3 to 5 cm, and a beam on a slope adds)
  on: 0.3,                          // ...and is the roof's, once the plane is known, when no farther than this
  seek: 2,                          // how far round a return its first plane is looked for, metres
  join: 2.2,                        // how far apart two returns of one plane may lie
  least: 6,                         // returns a plane needs
  agree: 0.6,                       // of the last echoes among a plane's own, the share that must lie on it, or it is no roof
  steep: 2.5,                       // rise over run past which a plane is a wall's (68 degrees)
  sigma: 0.45,                      // how near a return must be to speak for a square, metres
  half: 0.5,                        // the roof's share of the pulses at which a square is roof
  own: 0.35,                        // a lone echo so far over the plane is a chimney's or a dormer's
  grow: 6,                          // how many columns past those structures.js names a roof's plane is followed
  lean: 1,                          // 1: pulses that went past the roof are put back along the laser's lean
  inset: WALL_INSET_M,              // how far in from the roof's edge its walls stand: the owner's number (structures.js), not chosen here
  specks: 8,                        // squares a roof needs (2 square metres)
};

/** The least-squares plane z = a x + b y + c of the points `ids`, about their own middle: [a, b, c, how far they lie from it (rms)]. null when they lie on a line. */
function fit(ids, X, Y, Z) {
  const n = ids.length; if (n < 3) return null;
  let mx = 0, my = 0, mz = 0; for (const i of ids) { mx += X[i]; my += Y[i]; mz += Z[i]; } mx /= n; my /= n; mz /= n;
  let xx = 0, xy = 0, yy = 0, xz = 0, yz = 0; for (const i of ids) { const x = X[i] - mx, y = Y[i] - my, z = Z[i] - mz; xx += x * x; xy += x * y; yy += y * y; xz += x * z; yz += y * z; }
  const det = xx * yy - xy * xy; if (!(det > 1e-3 * (xx + yy) ** 2)) return null;
  const a = (xz * yy - yz * xy) / det, b = (yz * xx - xz * xy) / det, c = mz - a * mx - b * my;
  let s = 0; for (const i of ids) s += (Z[i] - a * X[i] - b * Y[i] - c) ** 2;
  return [a, b, c, Math.sqrt(s / n)];
}

/** Points in square bins of `side` metres, to be asked for those within reach of a place. */
function binned(ids, X, Y, side) {
  let x0 = Infinity, y0 = Infinity, x1 = -Infinity, y1 = -Infinity; for (const i of ids) { x0 = Math.min(x0, X[i]); y0 = Math.min(y0, Y[i]); x1 = Math.max(x1, X[i]); y1 = Math.max(y1, Y[i]); }
  if (!ids.length) return { near() {} };
  const w = Math.floor((x1 - x0) / side) + 1, h = Math.floor((y1 - y0) / side) + 1, start = new Int32Array(w * h + 1), bin = (i) => Math.floor((Y[i] - y0) / side) * w + Math.floor((X[i] - x0) / side);
  for (const i of ids) start[bin(i) + 1]++; for (let q = 0; q < w * h; q++) start[q + 1] += start[q];
  const put = start.slice(0, w * h), list = new Int32Array(ids.length); for (const i of ids) list[put[bin(i)]++] = i;
  return { near(x, y, R, f) {
    const c0 = Math.max(0, Math.floor((x - R - x0) / side)), c1 = Math.min(w - 1, Math.floor((x + R - x0) / side)), r0 = Math.max(0, Math.floor((y - R - y0) / side)), r1 = Math.min(h - 1, Math.floor((y + R - y0) / side));
    for (let r = r0; r <= r1; r++) for (let c = c0; c <= c1; c++) for (let q = start[r * w + c]; q < start[r * w + c + 1]; q++) { const i = list[q], d2 = (X[i] - x) ** 2 + (Y[i] - y) ** 2; if (d2 <= R * R) f(i, d2); }
  } };
}

/** The planes the last echoes `S` lie on. -> { planes: [[a, b, c, rms]], of: Int32Array over all returns (which plane, -1 none), n: returns each } */
export function planesOf(S, X, Y, Z, K = KNOBS) {
  const of = new Int32Array(X.length).fill(-1), B = binned(S, X, Y, 1), first = [];
  for (const i of S) {
    const nb = []; B.near(X[i], Y[i], K.seek, (j, d2) => { if (j !== i) nb.push([d2, j]); });
    nb.sort((p, q) => p[0] - q[0] || p[1] - q[1]); if (nb.length > 28) nb.length = 28;
    const m = Math.min(nb.length, 11); let best = null, most = 3;
    for (let p = 0; p < m; p++) for (let q = p + 1; q < m; q++) {
      const j = nb[p][1], k = nb[q][1], x1 = X[j] - X[i], y1 = Y[j] - Y[i], z1 = Z[j] - Z[i], x2 = X[k] - X[i], y2 = Y[k] - Y[i], z2 = Z[k] - Z[i], det = x1 * y2 - x2 * y1;
      if (Math.abs(det) < 0.3) continue;
      const a = (z1 * y2 - z2 * y1) / det, b = (x1 * z2 - x2 * z1) / det; if (a * a + b * b > K.steep * K.steep) continue;
      let n = 1; for (const [, o] of nb) if (Math.abs(Z[o] - Z[i] - a * (X[o] - X[i]) - b * (Y[o] - Y[i])) <= K.tol) n++;
      if (n > most) { most = n; best = [a, b]; }
    }
    if (best) first.push([most / (nb.length + 1), most, i, best]);
  }
  first.sort((p, q) => q[1] * q[0] - p[1] * p[0] || p[2] - q[2]);
  const planes = [], n = [];
  for (const [, , i, [a, b]] of first) {
    if (of[i] >= 0) continue;
    const id = planes.length, on = (P, j, t) => Math.abs(Z[j] - P[0] * X[j] - P[1] * Y[j] - P[2]) <= t;
    let P = [a, b, Z[i] - a * X[i] - b * Y[i]], mine = [i], next = 8; of[i] = id;
    B.near(X[i], Y[i], K.seek, (j) => { if (of[j] < 0 && on(P, j, K.tol)) { of[j] = id; mine.push(j); } });
    P = fit(mine, X, Y, Z) || P;
    for (let q = 0; q < mine.length; q++) { B.near(X[mine[q]], Y[mine[q]], K.join, (j) => { if (of[j] < 0 && on(P, j, K.tol)) { of[j] = id; mine.push(j); } }); if (mine.length >= next) { P = fit(mine, X, Y, Z) || P; next = Math.ceil(mine.length * 1.4); } }
    /* once more with the plane the whole of them say, and whoever does not lie on it let go */
    for (let k = 0; k < 2; k++) { P = fit(mine, X, Y, Z) || P; const keep = mine.filter((j) => on(P, j, K.tol)); for (const j of mine) of[j] = -1; mine = keep; for (const j of mine) of[j] = id; }
    const F = fit(mine, X, Y, Z);
    let round = 0, lie = 0; if (F && mine.length >= K.least) { const said = new Set(); for (const j of mine) B.near(X[j], Y[j], 0.7, (o) => said.add(o)); for (const o of said) { round++; if (on(F, o, K.on)) lie++; } }
    if (!F || mine.length < K.least || F[0] ** 2 + F[1] ** 2 > K.steep ** 2 || lie < K.agree * round) { for (const j of mine) of[j] = -1; continue; }
    planes.push(F); n.push(mine.length);
  }
  return { planes, of, n };
}

/**
 * The roofs by height. `cols` the readers' columns (las.js), `model` canopy.js buildCanopy's over the same grid, `built` structures.js structuresOf's answer (seasonal.js keeps it as season.built),
 * `shift` the one the model was built with. Neither `cols` nor season.built knows what a person has erased: for a map with erasures ask roofsOf, of the finished file.
 * -> { w, h, top, under, roofs (Uint8 a return: 1 it is a roof's or the wall's under it), near (Uint8 a lidar column: 1 a roof in it or beside it), max, planes, why: counts }
 */
export function roofHeights(cols, model, built, { shift = null, set = null } = {}) {
  const K = { ...KNOBS, ...(set || {}) }, { grid, w: W, h: H, ground } = model, U = ROOF_SUB, w = W * U, h = H * U, cm = grid.cell * mercScale(grid.lat), fm = cm / U, cy = grid.cellY || grid.cell, sx = shift ? shift[0] : 0, sy = shift ? shift[1] : 0;
  const top = new Float32Array(w * h).fill(NaN), under = new Uint8Array(w * h), roofs = new Uint8Array(cols.n), near = new Uint8Array(W * H), why = { building: 0, squares: 0, planes: 0, own: 0, filled: 0, leftAsCubes: 0, overhang: 0 };
  const out = { w, h, top, under, roofs, near, max: -Infinity, planes: [], why };
  const hard = new Uint8Array(W * H); for (let k = 0; k < W * H; k++) if (built.kind[k] === BUILDING || built.kind[k] === STRUCTURE) { hard[k] = 1; why.building++; }
  if (!why.building) return out;
  const wider = (a) => { const b = Uint8Array.from(a); for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) if (a[y * W + x]) for (let v = Math.max(0, y - 1); v <= Math.min(H - 1, y + 1); v++) for (let u = Math.max(0, x - 1); u <= Math.min(W - 1, x + 1); u++) b[v * W + u] = 1; return b; };
  const reach = wider(hard); let wide = reach; for (let e = 0; e < Math.max(2, K.grow); e++) wide = wider(wide);
  /* the returns in and about the buildings, in metres from the grid's corner (x east, y SOUTH) */
  const X = new Float32Array(cols.n), Y = new Float32Array(cols.n), Z = cols.z, C = new Int32Array(cols.n).fill(-1), all = [], S = [], more = [];
  for (let i = 0; i < cols.n; i++) {
    if (NOISE.has(cols.cls[i]) || cols.cls[i] === BRIDGE) continue;
    const u = (cols.x[i] + sx - grid.x0) / grid.cell, v = (grid.y1 - cols.y[i] - sy) / cy, c = Math.floor(u), r = Math.floor(v); if (c < 0 || r < 0 || c >= W || r >= H) continue;
    const k = r * W + c, over = Z[i] - ground[k]; if (!wide[k] || over > MAX_OVER_M) continue;
    X[i] = u * cm; Y[i] = v * cm; C[i] = k; all.push(i);
    if (over >= STRUCTURE_FLOOR_M && (cols.ret[i] || 1) >= (cols.nret[i] || 1)) (reach[k] ? S : more).push(i);
  }
  const { planes, of } = planesOf(S, X, Y, Z, K); out.planes = planes; why.planes = planes.length;
  if (!planes.length) { why.leftAsCubes = why.building; return out; }
  /* a roof goes on where structures.js has lost it under a crown: last echoes on the same plane, each within reach of the one before (whether the squares there are roof is asked below, as everywhere) */
  if (K.grow && more.length) {
    const T = binned(more, X, Y, 1), go = S.filter((i) => of[i] >= 0), gone = new Uint8Array(W * H);
    for (let q = 0; q < go.length; q++) { const p = of[go[q]]; T.near(X[go[q]], Y[go[q]], K.join, (j) => { if (of[j] < 0 && Math.abs(Z[j] - planes[p][0] * X[j] - planes[p][1] * Y[j] - planes[p][2]) <= K.tol) { of[j] = p; go.push(j); gone[C[j]] = 1; S.push(j); } }); }
    const g = wider(gone); for (let k = 0; k < W * H; k++) if (g[k] && !reach[k]) { reach[k] = 1; why.grown = (why.grown || 0) + 1; }
  }
  const on = S.filter((i) => of[i] >= 0), P = binned(on, X, Y, 1), at = (p, x, y) => planes[p][0] * x + planes[p][1] * y + planes[p][2];
  /* every return that lies on a plane, near returns of it: a roof's (a pulse split on its edge among them, by its first echo) */
  const mine = new Int32Array(cols.n).fill(-1);
  for (const i of all) {
    if (of[i] >= 0) { mine[i] = of[i]; roofs[i] = 1; continue; }
    let best = K.on, who = -1; P.near(X[i], Y[i], 1.2, (j) => { const d = Math.abs(Z[i] - at(of[j], X[i], Y[i])); if (d < best || (d === best && of[j] < who)) { best = d; who = of[j]; } });
    if (who >= 0) { mine[i] = who; roofs[i] = 1; }
  }
  /* lone last echoes on no plane, over a building's column: a chimney, a dormer too small for a plane, or branches */
  const lone = new Uint8Array(cols.n); for (const i of S) if (mine[i] < 0 && hard[C[i]]) lone[i] = (cols.nret[i] || 1) === 1 ? 1 : 2;
  /* a pulse that went on past the roof is put where it passed the roof's height, not where it landed (leaning, below) */
  const lean = leaning(all, cols, X, Y, Z, mine, K); why.leans = lean.length; why.lean = lean.map(([a, b]) => Math.hypot(a, b));
  const PX = [], PY = [], PG = [], passed = [];
  for (const i of all) {
    if (mine[i] >= 0 || lone[i]) continue;
    let p = -1, bd = 9; P.near(X[i], Y[i], 2.5, (j, d2) => { if (d2 < bd) { bd = d2; p = of[j]; } }); if (p < 0) continue;
    const g = 1 / Math.max(1, cols.nret[i] || 1); if (Z[i] > at(p, X[i], Y[i])) continue;
    if (!lean.length || !K.lean) { passed.push(PX.length); PX.push(X[i]); PY.push(Y[i]); PG.push(g); continue; }
    for (const [a, b, share] of lean) { let x = X[i], y = Y[i]; for (let e = 0; e < 2; e++) { const d = Math.max(0, at(p, x, y) - Z[i]); x = X[i] - a * d; y = Y[i] - b * d; } passed.push(PX.length); PX.push(x); PY.push(y); PG.push(g * share); }
  }
  const rim = binned(passed, PX, PY, 1);
  const A = binned(all, X, Y, 1), R = 3 * K.sigma, inv = 1 / (2 * K.sigma * K.sigma), nP = planes.length, votes = new Float32Array(nP);
  for (let r = 0; r < h; r++) for (let c = 0; c < w; c++) {
    const k = ((r / U) | 0) * W + ((c / U) | 0); if (!reach[k]) continue;
    const x = (c + 0.5) * fm, y = (r + 0.5) * fm, got = [], seen = []; let roof = 0, ax = 0, ay = 0, an = 0;
    A.near(x, y, R, (i, d2) => { ax += X[i] - x; ay += Y[i] - y; an++; const g = Math.exp(-d2 * inv) / Math.max(1, cols.nret[i] || 1); got.push(i, g); if (mine[i] >= 0) { const p = mine[i]; if (!votes[p]) seen.push(p); votes[p] += g; roof += g; } });
    if (!seen.length) continue;
    /* all that came back lies to one side (half a disc's middle is 0.42 of its reach off), and nothing at all across from it for 3 m (water, wet blacktop, a gap between flights): no pulse is there to say it went past, so the roof ends where the returns do */
    if (Math.hypot(ax, ay) > 0.424 * R * an) { let other = false; const m = 0.5 * Math.hypot(ax, ay); A.near(x, y, 3, (i, d2) => { if ((X[i] - x) * ax + (Y[i] - y) * ay < -m * Math.sqrt(d2)) other = true; }); if (!other) { for (const q of seen) votes[q] = 0; continue; } }
    seen.sort((p, q) => votes[q] - votes[p] || p - q);
    const p = seen[0], q = seen[1] ?? -1, zp = at(p, x, y); let z = zp;
    if (q >= 0 && votes[q] > 0.15 * votes[p]) {      // where two planes meet near by
      const zq = at(q, x, y); let a = 0, b = 0, na = 0, nb = 0;
      for (let e = 0; e < got.length; e += 2) { const i = got[e], m = mine[i]; if (m === p) { a += at(q, X[i], Y[i]) - at(p, X[i], Y[i]); na++; } else if (m === q) { b += at(p, X[i], Y[i]) - at(q, X[i], Y[i]); nb++; } }
      a /= na || 1; b /= nb || 1;
      if (a > 0 && b > 0) z = Math.min(zp, zq); else if (a < 0 && b < 0) z = Math.max(zp, zq);
    }
    /* what else came down here: past the roof, or on something by itself (what came back from over it, a crown's, says nothing of it) */
    let past = 0, own = 0, rough = 0; const zs = [];
    for (let e = 0; e < got.length; e += 2) {
      const i = got[e], g = got[e + 1]; if (mine[i] >= 0) continue;
      const up = Z[i] - at(p, X[i], Y[i]);
      if (lone[i] === 1 && up > K.own) { own += g; zs.push(Z[i], g); } else if (lone[i] && Math.abs(up) <= 1.5) rough += g;
    }
    rim.near(x, y, R, (i, d2) => { past += Math.exp(-d2 * inv) * PG[i]; });
    for (const s of seen) votes[s] = 0;
    if (roof + own < K.half * (roof + own + past + rough)) continue;
    if (own > roof) { let a = 0, b = 0; for (let e = 0; e < zs.length; e += 2) { a += zs[e] * zs[e + 1]; b += zs[e + 1]; } z = Math.max(z, a / b); why.own++; }
    if (z - ground[k] < GRASS_M) continue;
    top[r * w + c] = z;
  }
  tidy(top, w, h, K, why);
  walls(out, fm, K.inset);
  /* the wall's own returns, and whatever else came back from under the roof: the building's too (the cubes they made are not a plant's) */
  for (const i of all) {
    if (roofs[i]) continue;
    const c = Math.floor(X[i] / fm), r = Math.floor(Y[i] / fm); if (c < 0 || r < 0 || c >= w || r >= h) continue;
    const t = top[r * w + c]; if (t === t && Z[i] > ground[C[i]] + GRASS_M && Z[i] < t + K.on) roofs[i] = 1;
  }
  for (const i of all) if (roofs[i] === 1 && mine[i] >= 0) { const c = Math.floor(X[i] / fm), r = Math.floor(Y[i] / fm); let by = false; for (let v = Math.max(0, r - 2); v <= Math.min(h - 1, r + 2) && !by; v++) for (let u = Math.max(0, c - 2); u <= Math.min(w - 1, c + 2); u++) if (top[v * w + u] === top[v * w + u]) { by = true; break; } if (!by) roofs[i] = 0; }
  const has = new Uint8Array(W * H); for (let f = 0; f < w * h; f++) { const t = top[f]; if (t !== t) continue; why.squares++; if (t > out.max) out.max = t; has[(((f / w) | 0) / U | 0) * W + (((f % w) / U) | 0)] = 1; if (!under[f]) why.overhang++; }
  near.set(wider(has)); for (let k = 0; k < W * H; k++) if (hard[k] && !has[k]) why.leftAsCubes++;
  return out;
}

/**
 * HOW THE LASER LEANED, read off its own echoes: a pulse split on a roof's edge answers from the roof and again from the ground beneath, and leaning by so much a metre of fall the two lie so far
 * apart. Every first echo on a roof is set against the last echoes under it near by; false pairs lie anywhere, true ones all alike. -> [[east of x a metre of fall, the same in y, its share]], a
 * swath each, three at most; none where the pairs do not agree (then nothing is moved).
 */
function leaning(all, cols, X, Y, Z, mine, K) {
  const last = all.filter((i) => mine[i] < 0 && (cols.nret[i] || 1) > 1 && cols.ret[i] >= cols.nret[i]), edge = all.filter((i) => mine[i] >= 0 && (cols.nret[i] || 1) > 1 && cols.ret[i] < cols.nret[i]), B = binned(last, X, Y, 1); let pairs = [];
  for (const i of edge) B.near(X[i], Y[i], 3.5, (j) => { const d = Z[i] - Z[j]; if (d < 1.5 || cols.nret[j] !== cols.nret[i]) return; const a = (X[j] - X[i]) / d, b = (Y[j] - Y[i]) / d; if (a * a + b * b < 0.14) pairs.push([a, b, i]); });
  const out = [];
  while (out.length < 3 && pairs.length) {
    /* by the lean's own bins, and of very many pairs some 2,000 asked as the middle: one against all is seconds on a dense lot */
    let most = 0, at = null; const cell = (v) => Math.floor(v / 0.035) + 16, bins = new Map(), each = Math.ceil(pairs.length / 2000); for (const p of pairs) { const q = cell(p[1]) * 32 + cell(p[0]); if (bins.has(q)) bins.get(q).push(p); else bins.set(q, [p]); }
    for (let e = 0; e < pairs.length; e += each) { const [a, b] = pairs[e], who = new Set(); let x = 0, y = 0, n = 0; for (let v = -1; v <= 1; v++) for (let u = -1; u <= 1; u++) for (const [c, d, i] of bins.get((cell(b) + v) * 32 + cell(a) + u) || []) if ((c - a) ** 2 + (d - b) ** 2 < 0.035 ** 2) { who.add(i); x += c; y += d; n++; } if (who.size > most) { most = who.size; at = [x / n, y / n, who]; } }
    if (!(most >= 5 && most >= 0.25 * edge.length)) break;
    out.push([at[0], at[1], most]); const w = at[2]; pairs = pairs.filter((p) => !w.has(p[2]));
  }
  const sum = out.reduce((s, p) => s + p[2], 0); for (const p of out) p[2] /= sum; return out;
}

/** A square with roof on five of its eight sides or more, and no height of its own, is roof at their middle height; a speck of a roof is none. In place. */
function tidy(top, w, h, K, why) {
  const set = []; for (let r = 1; r < h - 1; r++) for (let c = 1; c < w - 1; c++) { const f = r * w + c; if (top[f] === top[f]) continue; const z = []; for (let v = -1; v <= 1; v++) for (let u = -1; u <= 1; u++) { const t = top[f + v * w + u]; if (t === t) z.push(t); } if (z.length >= 6) { z.sort((a, b) => a - b); set.push(f, (z[(z.length - 1) >> 1] + z[z.length >> 1]) / 2); } }
  for (let q = 0; q < set.length; q += 2) { top[set[q]] = set[q + 1]; why.filled++; }
  const seen = new Uint8Array(w * h);
  for (let s = 0; s < w * h; s++) {
    if (seen[s] || top[s] !== top[s]) continue;
    const g = [s]; seen[s] = 1; for (let q = 0; q < g.length; q++) { const f = g[q], x = f % w; for (const j of [x > 0 ? f - 1 : -1, x < w - 1 ? f + 1 : -1, f - w, f + w]) if (j >= 0 && j < w * h && !seen[j] && top[j] === top[j]) { seen[j] = 1; g.push(j); } }
    if (g.length < K.specks) for (const f of g) top[f] = NaN;
  }
}

/** Inside the walls, or hanging over: structures.js wallsOf on the roofs' outline. In place. */
function walls(out, fm, insetM) {
  const { w, h, top, under } = out, mask = Uint8Array.from(top, (t) => (t === t ? 1 : 0)), W2 = wallsOf(mask, w, h, { cellM: fm, fineM: fm / 2, insetM }), q = W2.w / w, inside = new Uint8Array(w * h);
  for (let f = 0; f < w * h; f++) if (mask[f]) { let n = 0; const r = ((f / w) | 0) * q, c = (f % w) * q; for (let v = 0; v < q; v++) for (let u = 0; u < q; u++) n += W2.walls[(r + v) * W2.w + c + u]; if (2 * n >= q * q) inside[f] = 1; }
  /* an overhang hangs on a wall: a square with no inside within reach belongs to a thing too narrow to have one, and is solid */
  const R = Math.ceil((2 * insetM) / fm);
  for (let r = 0; r < h; r++) for (let c = 0; c < w; c++) { const f = r * w + c; if (!mask[f]) continue; if (inside[f]) { under[f] = 1; continue; } let by = false; for (let v = Math.max(0, r - R); v <= Math.min(h - 1, r + R) && !by; v++) for (let u = Math.max(0, c - R); u <= Math.min(w - 1, c + R); u++) if (inside[v * w + u] && Math.hypot(u - c, v - r) * fm <= 2 * insetM) { by = true; break; } under[f] = by ? 0 : 1; }
}

/**
 * THE ONE TEST A RAY NEEDS: is the piece of it from (xa, ya, za) to (xb, yb, zb) stopped by a roof? x, y in the roofs' own squares (twice the lidar grid's columns; the fused grid's own), z absolute,
 * rising, and the piece no longer than a square each way (rays.js's half-metre step is not). Exact on the squares: each square it crosses is asked over the very heights it crosses it at, so a
 * roof's thickness is never stepped over.
 */
export function roofStops(roofs, xa, ya, za, xb, yb, zb) {
  const { w, h, top, under } = roofs, ca = Math.floor(xa), ra = Math.floor(ya), cb = Math.floor(xb), rb = Math.floor(yb);
  let tx = 2, ty = 2;
  if (ca !== cb) tx = ((cb > ca ? cb : ca) - xa) / (xb - xa);
  if (ra !== rb) ty = ((rb > ra ? rb : ra) - ya) / (yb - ya);
  let c = ca, r = ra, t0 = 0;
  for (;;) {
    const x = tx <= ty, t1 = Math.min(1, x ? tx : ty);
    if (c >= 0 && r >= 0 && c < w && r < h) { const f = r * w + c, z = top[f]; if (z === z) { const lo = za + t0 * (zb - za); if (lo < z && (under[f] || za + t1 * (zb - za) > z - SLAB_M)) return true; } }
    if (t1 >= 1) return false;
    if (x) { c = cb; tx = 2; } else { r = rb; ty = 2; }
    t0 = t1;
  }
}

/**
 * WHAT THE CUBES STOP ONCE THE ROOFS STOP BY THEMSELVES: every cube of `season` (seasonal.js: muOff bare, muOn in leaf) that a roof's or a wall's returns made, or that canopy.js filled under them, by
 * itself or by the pooling of a thin column with its 3 x 3, gets what the OTHER returns there say: nothing, where there are none. No cube over the roof beside it is touched, nor any cube of a column with
 * no roof's return in or beside it: with no building on a lot, not one. -> { i (cube k * nz + l), off, on (the new numbers) }, for the caller to put into copies of his own.
 */
export function roofCubes(roofs, cols, model, season, { shift = null, minPulses = 4 } = {}) {
  const { grid, w: W, h: H, nz, dz, z0, ground } = model, U = ROOF_SUB, w = roofs.w, cy = grid.cellY || grid.cell, sx = shift ? shift[0] : 0, sy = shift ? shift[1] : 0, I = [], Off = [], On = [];
  /* the highest cube of a roof in or beside each column */
  const lid = new Int32Array(W * H).fill(-1); for (let f = 0; f < roofs.top.length; f++) { const t = roofs.top[f]; if (t === t) { const k = (((f / w) | 0) / U | 0) * W + (((f % w) / U) | 0), l = Math.min(nz - 1, Math.floor((t + KNOBS.on - z0) / dz)); if (l > lid[k]) lid[k] = l; } }
  const own = new Map(), at = (k) => { let a = own.get(k); if (!a) own.set(k, (a = { n: 0, roof: new Float32Array(nz), rest: new Float32Array(nz), floor: 0, any: 0, crown: 0 })); return a; };
  for (let i = 0; i < cols.n; i++) {
    if (NOISE.has(cols.cls[i])) continue;
    const c = Math.floor((cols.x[i] + sx - grid.x0) / grid.cell), r = Math.floor((grid.y1 - cols.y[i] - sy) / cy); if (c < 0 || r < 0 || c >= W || r >= H) continue;
    const k = r * W + c; if (!roofs.near[k] && !beside(roofs.near, k, W, H)) continue;
    const over = cols.z[i] - ground[k], wt = 1 / Math.max(1, cols.nret[i] || 1), a = at(k); if (over > MAX_OVER_M) continue;
    a.n += wt; if (over <= GRASS_M) { a.floor += wt; continue; }
    const l = Math.min(nz - 1, Math.max(0, Math.floor((cols.z[i] - z0) / dz)));
    if (roofs.roofs[i]) { a.roof[l] += wt; a.any = 1; } else { a.rest[l] += wt; if (over > 2) a.crown = 1; }
  }
  const none = { n: 0, roof: new Float32Array(nz), rest: new Float32Array(nz), floor: 0, any: 0, crown: 0 };
  for (let k = 0; k < W * H; k++) {
    if (!roofs.near[k]) continue;
    const x = k % W, y = (k / W) | 0, me = own.get(k) || none, pool = me.n < minPulses - 1e-4; let lim = -1, any = me.any, here = lid[k] >= 0;
    const list = []; for (let v = Math.max(0, y - 1); v <= Math.min(H - 1, y + 1); v++) for (let u = Math.max(0, x - 1); u <= Math.min(W - 1, x + 1); u++) { const j = v * W + u, a = own.get(j); if (lid[j] > lim) lim = lid[j]; if (a) { if (pool || j === k) list.push(a); if (pool && a.any) any = 1; } }
    if (lim < 0 || !(any || here)) continue;
    let rest = 0; for (const a of list) rest += a.floor;
    /* canopy.js's own fill, asked of the plant's returns alone: under a layer of plant nothing got through, what stands stays (a spruce against the wall) */
    let all = rest, below, shut = -1; for (const a of list) for (let l = 0; l < nz; l++) all += a.rest[l]; below = all;
    if (all >= minPulses * 0.5) for (let l = nz - 1; l >= 0 && shut < 0; l--) { let t = 0; for (const a of list) t += a.rest[l]; below -= t; if (t > 0 && below / all < 0.03) shut = l; }
    const tree = !here && !me.any, leafy = me.crown || !me.any; // its leaves stay where its own returns are, some of them, a crown's; or where none of its own are a roof's (a gap in a crown, closed by seasonal.js)
    for (let l = 0; l < nz; l++) {
      let t = 0, b = 0; for (const a of list) { t += a.rest[l]; b += a.roof[l]; } rest += t;
      if (l > lim) break;
      const q = k * nz + l, m0 = season.muOff[q], m1 = season.muOn[q]; if (!(m0 > 0) && !(m1 > 0)) continue;
      if ((tree && !b && t > 0) || l <= shut) continue; // plant's alone
      const mu = t > 0 && rest > 0 ? Math.min(m0, -Math.log(Math.max(0.01, 1 - t / rest)) / dz) : 0, leaf = leafy && m1 > m0 ? Math.max(mu, m1) : mu;
      if (mu !== m0 || leaf !== m1) { I.push(q); Off.push(mu); On.push(leaf); }
    }
  }
  return { i: Int32Array.from(I), off: Float32Array.from(Off), on: Float32Array.from(On) };
}
const beside = (near, k, W, H) => { const x = k % W, y = (k / W) | 0; for (let v = Math.max(0, y - 1); v <= Math.min(H - 1, y + 1); v++) for (let u = Math.max(0, x - 1); u <= Math.min(W - 1, x + 1); u++) if (near[v * W + u]) return true; return false; };

/**
 * The same two from a FINISHED model file alone (model-out.js finishedModel, or one unpacked: { meta, arrays }), which keeps every return it was made of (ptX .. ptRet): a map already saved needs no
 * lidar fetched again. `points`: the returns, when they are held apart from the file (tune-score.mjs readGrid). Erasures are in it already: an erased column's returns are not kept.
 * -> { roofs, cubes }, or null where the file has no returns or no kinds.
 */
export function roofsOf(file, { points = file.arrays, set = null } = {}) {
  const { meta, arrays: a } = file, n = points?.ptX?.length || 0, g = meta?.grid; if (!n || !a.kind || !g || !a.mu) return null;
  const grid = { w: g.w, h: g.h, x0: g.x0, y1: g.y1, cell: g.cell, cellY: g.cellY || g.cell, lat: g.lat }, x = new Float64Array(n), y = new Float64Array(n), z = new Float32Array(n), ret = new Uint8Array(n), nret = new Uint8Array(n);
  for (let i = 0; i < n; i++) { x[i] = g.x0 + points.ptX[i] / 100; y[i] = g.y1 - points.ptY[i] / 100; z[i] = points.ptZ[i] / 100; ret[i] = points.ptRet[i] >> 4; nret[i] = points.ptRet[i] & 15; }
  const cols = { n, x, y, z, ret, nret, cls: points.ptCls }, model = { grid, w: g.w, h: g.h, nz: meta.layers.nz, dz: meta.layers.dz, z0: meta.layers.z0, ground: a.ground }, roofs = roofHeights(cols, model, { kind: a.kind }, { set });
  return { roofs, cubes: roofCubes(roofs, cols, model, { muOff: a.mu, muOn: a.muOn || a.mu }) };
}
