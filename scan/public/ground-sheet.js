/**
 * THE GROUND OF THE 3D VIEW DRAWN AS ONE SURFACE (core session, 2027-01-01; docs/TWIN-TUNING.md 6.122). The rule of that
 * surface has its one home here: the bench (scan/tools/ground-sheet.mjs, ground_sheet_judge.py) asks it, and the page
 * draws by it (together-ground.js) where the file was made with the truer ground. Pure: what together-file.js read goes in, arrays come out.
 *
 * IT IS A DRAWING, NOT A GROUND. The walk's ground has its one home in public/lib/walk-ground.js. Nothing of this may be
 * read by a map, the fused model, the phone's reference, the shade map or the water map.
 *
 * Every dot of ground keeps its place and its colour and takes the height of its square foot, if it lies within a foot
 * of it. That height is the middle one of the square's dots, joined to its neighbours'. A dot farther off stays where it
 * is, and so does everything that is not ground. Heights in and out are centimetres, as the file has them.
 */
const IN = 2.54;      // cm
/** Every number of the surface, in inches where it is a length */
export const RULE = Object.freeze({
  least: 5,           // ground dots a square foot must have for a piece
  most: 2 / 3,        // and that share of them
  near: 12,           // within this much of their middle; a dot this near the surface is pressed on it
  join: 8,            // neighbours this near in height are joined; past it the surface breaks, as a small cliff
  plate: 0.5,         // a piece's plate lies this much under it
  under: 5,           // and there is none where so many ground dots lie past `near` under the piece
});
/** What a dot is here. LEFT: of a walk that is not asked */
export const OTHER = 0, MAKES = 1, NAMED = 2, LEFT = 255;
const THINGS = new Set([6, 12, 8, 10, 11]);      // tree, evergreen, built, roof from under, pool: the foot of a thing, not ground
const GROUNDS = new Set([1, 3, 4]);      // turf, porous, paved

/**
 * Which dots are ground. The file's used = 1 is not a name: it is every dot within 7.9 in of its own walk's ground,
 * whatever it was called, a trunk's foot and a wall's lowest inches among them; and a dot of plain ground farther off
 * than that is used = 0. So MAKES: used for ground and not named a thing; these alone make the pieces. NAMED: not used,
 * and named turf, porous or paved; it makes no piece, and is pressed on one like the others.
 * out: numbers of walks (in the file's order) that are not asked at all.
 */
export function sortDots(T, out = []) {
  const n = T.hdr.n, sort = new Uint8Array(n);
  const makes = new Uint8Array(256).fill(1), named = new Uint8Array(256); for (const k of THINGS) makes[k] = 0; for (const k of GROUNDS) named[k] = NAMED;
  const { col, used } = T; for (let i = 0; i < n; i++) { const k = col[i * 4 + 3], u = used[i]; sort[i] = u === 1 ? makes[k] : u === 0 ? named[k] : OTHER; }
  for (const q of out) { const w = T.walks[q]; sort.fill(LEFT, w.start, w.start + w.n); }
  return sort;
}

/** Each ground dot's square foot in the file's own grid (-1: outside it, or no ground dot), and where in it the dot lies: u east, v north, 0 to 1 */
export function squaresOf(T, sort) {
  const n = sort.length, { i0, j0, w, h, cellM } = T.hdr.grid, [me, mn] = T.hdr.middle, sq = new Int32Array(n).fill(-1), u = new Float32Array(n), v = new Float32Array(n), P = T.pos;
  for (let i = 0; i < n; i++) {
    const s = sort[i]; if (s !== MAKES && s !== NAMED) continue;
    const e = (P[i * 3] / 100 + me) / cellM - i0, r = (P[i * 3 + 1] / 100 + mn) / cellM - j0, c = Math.floor(e), q = Math.floor(r);
    if (c < 0 || q < 0 || c >= w || q >= h) continue;
    sq[i] = q * w + c; u[i] = e - c; v[i] = r - q;
  }
  return { sq, u, v };
}

const COUNT = new Int32Array(4096);
/** v from a to b in order, by counting: a square's dots lie within a few hundred whole centimetres, and a phone counts them in a third of the time it takes to sort them one against another */
function inOrder(v, a, b) {
  let low = v[a], top = low; for (let i = a + 1; i < b; i++) { const x = v[i]; if (x < low) low = x; else if (x > top) top = x; }
  if (top - low >= COUNT.length) { v.subarray(a, b).sort(); return; }
  for (let i = a; i < b; i++) COUNT[v[i] - low]++;
  for (let i = a, x = 0; i < b; x++) { let k = COUNT[x]; if (!k) continue; COUNT[x] = 0; while (k--) v[i++] = x + low; }
}
/** The heights of the dots that make pieces, a square at a time and sorted in it: `v` from at[c] to at[c + 1] */
function bySquare(T, sq, sort, cells, runs, voters) {
  const P = T.pos, at = new Int32Array(cells + 1); let n = 0;
  for (const [a, b] of runs) for (let i = a; i < b; i++) if (sort[i] === MAKES && sq[i] >= 0 && (!voters || voters[i])) { at[sq[i] + 1]++; n++; }
  for (let c = 0; c < cells; c++) at[c + 1] += at[c];
  const v = new Int16Array(n), to = at.slice(0, cells);
  for (const [a, b] of runs) for (let i = a; i < b; i++) if (sort[i] === MAKES && sq[i] >= 0 && (!voters || voters[i])) v[to[sq[i]]++] = P[i * 3 + 2];
  for (let c = 0; c < cells; c++) if (at[c + 1] - at[c] > 1) inOrder(v, at[c], at[c + 1]);
  return { v, at };
}
const middleOf = (v, a, b) => (v[a + ((b - a - 1) >> 1)] + v[a + ((b - a) >> 1)]) / 2;

/**
 * THE PIECES. A square foot has one where `least` dots make it and `most` of them lie within `near` of their middle height:
 * two floors well apart make none, for no height between them is true (how near they may be: docs/TWIN-TUNING.md 6.122 (2)).
 * runs: [[from, to], ...], the dots asked (every one, if not said). wide: the second form of 6.122 (2), the middle over 3 x 3 ft; the square's own dots must still be enough.
 * S.voters: a byte a dot, 0 where a dot of MAKES has no say in any piece's height (docs/TWIN-TUNING.md 6.128: the faint ones, tried on the bench; the page names none, and then each has one).
 * -> mid (cm, NaN where there is no piece), many (its own dots that make pieces), thick (cm, its dots' 10th to 90th in 100; NaN under `least`)
 */
export function middles(T, S, { runs = [[0, S.sort.length]], wide = false } = {}) {
  const { w, h } = T.hdr.grid, cells = w * h, B = bySquare(T, S.sq, S.sort, cells, runs, S.voters), mid = new Float32Array(cells).fill(NaN), thick = new Float32Array(cells).fill(NaN), many = new Int32Array(cells), near = RULE.near * IN;
  const piece = (v, a, b) => { const m = middleOf(v, a, b); let k = 0; for (let i = a; i < b; i++) if (Math.abs(v[i] - m) <= near) k++; return k >= RULE.most * (b - a) - 1e-9 ? m : NaN; };
  for (let c = 0; c < cells; c++) {
    const a = B.at[c], b = B.at[c + 1], n = many[c] = b - a;
    if (n < RULE.least) continue;
    thick[c] = B.v[a + Math.round(0.9 * (n - 1))] - B.v[a + Math.round(0.1 * (n - 1))];
    if (!wide) { mid[c] = piece(B.v, a, b); continue; }
    const r = Math.floor(c / w), q = c % w, parts = [];
    for (let y = Math.max(0, r - 1); y <= Math.min(h - 1, r + 1); y++) parts.push(B.v.subarray(B.at[y * w + Math.max(0, q - 1)], B.at[y * w + Math.min(w - 1, q + 1) + 1]));
    const all = new Int16Array(parts.reduce((s, p) => s + p.length, 0)); let o = 0; for (const p of parts) { all.set(p, o); o += p.length; }
    mid[c] = piece(all.sort(), 0, all.length);
  }
  return { mid, many, thick };
}

/**
 * JOINED. Each of a piece's four corners (south west, south east, north west, north east) is the mean of the middles of
 * those pieces touching it there that lie within `join` of its own middle, or of the height its own LEAN gives there. A
 * piece's lean, along each way of the grid, is the smaller of its two sides' falls; none where the two fall opposite ways
 * or one neighbour is missing. So a fall that goes on is a bank and is joined, and one that stands alone is a step and
 * breaks. Gaps are not bridged.
 * -> cm, four a square, NaN where there is no piece
 */
export function joined(mid, w, h, join = RULE.join) {
  const out = new Float32Array(w * h * 4).fill(NaN), tol = join * IN, at = (r, c) => (r < 0 || c < 0 || r >= h || c >= w ? NaN : mid[r * w + c]), lean = (a, b) => (a * b > 0 ? Math.sign(a) * Math.min(Math.abs(a), Math.abs(b)) : 0);      // (a neighbour missing: NaN, so 0)
  for (let r = 0; r < h; r++) for (let c = 0; c < w; c++) {
    const m = mid[r * w + c]; if (Number.isNaN(m)) continue;
    const lx = lean(at(r, c + 1) - m, m - at(r, c - 1)), ly = lean(at(r + 1, c) - m, m - at(r - 1, c));
    for (let k = 0; k < 4; k++) {
      const dx = k & 1 ? 1 : -1, dy = k & 2 ? 1 : -1; let s = m, n = 1;
      for (const [y, x] of [[0, dx], [dy, 0], [dy, dx]]) { const z = at(r + y, c + x); if (Math.abs(z - m) <= tol || Math.abs(z - m - x * lx - y * ly) <= tol) { s += z; n++; } }
      out[(r * w + c) * 4 + k] = s / n;
    }
  }
  return out;
}

/** The surface's height (cm) at a place in square c */
export const heightAt = (corner, c, u, v) => (corner[c * 4] * (1 - u) + corner[c * 4 + 1] * u) * (1 - v) + (corner[c * 4 + 2] * (1 - u) + corner[c * 4 + 3] * u) * v;

/** The height each dot is drawn at, whole cm as the page holds it: of a pressed one (on) the surface's, of any other its own */
export function drawn(T, S, on, corner) {
  const z = new Int16Array(on.length); for (let i = 0; i < z.length; i++) z[i] = on[i] ? Math.round(heightAt(corner, S.sq[i], S.u[i], S.v[i])) : T.pos[i * 3 + 2];
  return z;
}

/** Which ground dots are pressed on a surface: those within `near` of IT at their own place. Asked of each surface afresh: dots picked by one and laid on another could move farther than `near` */
export function pressed(T, S, corner) {
  const on = new Uint8Array(S.sort.length), near = RULE.near * IN;
  for (let i = 0; i < on.length; i++) if (S.sq[i] >= 0 && Math.abs(T.pos[i * 3 + 2] - heightAt(corner, S.sq[i], S.u[i], S.v[i])) <= near) on[i] = 1;      // (no piece: NaN, never near)
  return on;
}

/** THE SHEET: the pieces, joined, and which ground dots are pressed on it. out: walks that are not asked; join: another than the rule's; wide: the second form; voters: `middles`' */
export function groundSheet(T, { out = [], join = RULE.join, wide = false, voters = null } = {}) {
  const sort = sortDots(T, out), S = { sort, ...squaresOf(T, sort), voters }, { w, h } = T.hdr.grid, M = middles(T, S, { wide }), corner = joined(M.mid, w, h, join);
  // (`pressed` and `drawn` in one going over the dots: the height is the dear part, and both ask it)
  const n = sort.length, on = new Uint8Array(n), z = new Int16Array(n), near = RULE.near * IN, { sq, u, v } = S, P = T.pos;
  for (let i = 0; i < n; i++) { const y = P[i * 3 + 2]; if (sq[i] >= 0) { const t = heightAt(corner, sq[i], u[i], v[i]); if (Math.abs(y - t) <= near) { on[i] = 1; z[i] = Math.round(t); continue; } } z[i] = y; }
  return { ...S, ...M, w, h, corner, on, z };
}

/** Which pieces have a plate under them, so that no black shows through: none where `under` ground dots of the square lie past `near` beneath the surface, for a plate would hide them, and a walk that stands too high must not cover the true ground */
export function plates(T, G) {
  const low = new Int32Array(G.w * G.h), near = RULE.near * IN, out = new Uint8Array(low.length);
  for (let i = 0; i < G.sq.length; i++) { const c = G.sq[i]; if (c >= 0 && !G.on[i] && heightAt(G.corner, c, G.u[i], G.v[i]) - T.pos[i * 3 + 2] > near) low[c]++; }
  for (let c = 0; c < out.length; c++) out[c] = !Number.isNaN(G.mid[c]) && low[c] < RULE.under ? 1 : 0;
  return out;
}

/**
 * The plates' colour: the middle red, green and blue of the dots that made each piece, three bytes a square. only: a byte a square, the ones
 * asked (every piece, if not said). Counted and not sorted, for a byte has 256 values, and the three in one going over the dots: under a third of the time, and the same bytes (6.122 (14))
 */
export function tints(T, G, only = null) {
  const cells = G.w * G.h, out = new Uint8Array(cells * 3), { sq, sort, mid, many, voters } = G, col = T.col, to = new Int32Array(cells).fill(-1); let n = 0;
  for (let c = 0; c < cells; c++) if (!Number.isNaN(mid[c]) && (!only || only[c])) { to[c] = n * 3; n += many[c]; }
  const v = new Uint8Array(n * 3), count = new Int32Array(257);
  for (let i = 0; i < sq.length; i++) { if (sort[i] !== MAKES || (voters && !voters[i])) continue; const c = sq[i]; if (c < 0) continue; const o = to[c]; if (o < 0) continue; to[c] = o + 3; v[o] = col[i * 4]; v[o + 1] = col[i * 4 + 1]; v[o + 2] = col[i * 4 + 2]; }
  for (let c = 0; c < cells; c++) {
    if (to[c] < 0) continue;
    const m = many[c], b = to[c], a = b - m * 3;      // (`to` stands at the square's end now)
    for (let k = 0; k < 3; k++) {
      let x = 255; for (let i = a + k; i < b; i += 3) { const y = v[i]; count[y]++; if (y < x) x = y; }
      let s = count[x]; while (s <= (m - 1) >> 1) s += count[++x]; const low = x; while (s <= m >> 1) s += count[++x];
      out[c * 3 + k] = (low + x) / 2; for (let i = a + k; i < b; i += 3) count[v[i]] = 0;
    }
  }
  return out;
}
