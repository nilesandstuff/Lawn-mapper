// the roof put together from the lidar's planes and the walks' edges, against the true one
import { scene, told, photos, say, lidar, FT, IN } from './world.mjs';
import * as RC from './rc.mjs';
const CAMS = +(process.env.CAMS || 220), { hit, T01, KM } = RC, Q = .1, HW = 13, NQ = Math.round(2 * HW / Q);
const at = (i) => -HW + (i + .5) * Q;
export function truth(S) { const T = new Float32Array(NQ * NQ).fill(NaN); for (let j = 0; j < NQ; j++) for (let i = 0; i < NQ; i++) { let t = Infinity; for (const B of S.now.solids) { const dx = B.c[0] - at(i), dy = B.c[1] - at(j); if (dx * dx + dy * dy < B.r * B.r && hit(B, at(i), at(j), 200, 0, 0, -1) && T01[0] < t) t = T01[0]; } if (t < Infinity) T[j * NQ + i] = 200 - t; } return T; }
/** the lidar's roof as places and planes of the lot: top(e, n), planes z = p0 e + p1 n + p2 */
export function asLot({ R, grid, pts }) {
  const g = grid, E = (gx) => (g.x0 + gx * g.cell - RC.OX) * KM, N = (gy) => (g.y1 - gy * g.cell - RC.OY) * KM, e0 = E(0), n0 = N(0), cm = g.cell * KM;
  const top = (e, n) => { const c = Math.floor((e - e0) / cm * 2), r = Math.floor((n0 - n) / cm * 2); return c >= 0 && r >= 0 && c < R.w && r < R.h ? R.top[r * R.w + c] : NaN; };
  return { top, pts, planes: R.planes.map(([a, b, c]) => [a, -b, c - a * e0 + b * n0]) };                        // (x = e - e0, y = n0 - n)
}
const zp = (p, e, n) => p[0] * e + p[1] * n + p[2];
/** K: pair (the plane must pass through the line, in height), looks, classes, fade: how the AR's part passes to the lidar's */
export function compose(S, L, T, P, K) {
  const out = new Float32Array(NQ * NQ); for (let j = 0; j < NQ; j++) for (let i = 0; i < NQ; i++) out[j * NQ + i] = L.top(at(i), at(j)); const base = Float32Array.from(out), did = { feet: 0, paired: 0, add: 0, cut: 0, refused: 0, alone: 0, corner: 0, strips: [] };
  const lines = T.filter((l) => l.feet.length);
  const jobs = [];
  for (const l of lines) { let feet = l.feet.filter((f) => K.classes.includes(f.cls)); if (!feet.length) continue; did.feet += feet.length;
    for (const f of feet) { const [e, n, z] = f.p; let p = null, sl = 0;
      const sa = (f.cls === 'M' ? 4 : 5) * IN;
      if (L.planes.length) { let best = Infinity; for (const q of L.planes) {
          // squares of the lidar's roof lying on this plane, from 10 ft inboard to 5 ft outboard, beside this foot
          let hits = 0; const run = []; for (const t of [-.6, 0, .6]) { let s0 = null, end = null; for (let s = -3; s <= (K.far || 1.7); s += .1) { const x = e + l.n[0] * s + l.d[0] * t, y = n + l.n[1] * s + l.d[1] * t, h = L.top(x, y), on = Math.abs(h - zp(q, x, y)) < .2; if (on) { hits++; if (s0 === null) s0 = s; end = s; } } if (end !== null) run.push(end); }
          if (hits < 10) continue; const slope = Math.abs(q[0] * l.n[0] + q[1] * l.n[1]), dz = Math.abs(zp(q, e, n) - z), tol = K.pair ? 2 * Math.hypot(4 * IN, slope * sa, 2 * IN) : Infinity; if (dz <= tol && dz < best) { best = dz; p = q; run.sort((a, b) => a - b); sl = run.reduce((a, b) => a + b, 0) / run.length + .05; } } }
      if (p && K.pair !== undefined) { did.paired++; jobs.push({ l, f, p, sl }); } else jobs.push({ l, f, p: null }); } }
  // a side smoothed: the lidar's edge beside a line is one number a foot, the mean of 5 feet
  for (const l of lines) { const J = jobs.filter((j) => j.l === l && j.p); J.forEach((j, i) => { const w = J.slice(Math.max(0, i - 2), i + 3).map((x) => x.sl); j.sm = w.reduce((a, b) => a + b, 0) / w.length; }); }
  const asked = (x, y, z) => { let a = 0, b = 0, x0 = [1e9, 1e9, -1e9, -1e9]; for (const c of P.C) { const s = say(S, P, c, [x, y, z]); if (s === 1) { a++; x0 = [Math.min(x0[0], c.p[0]), Math.min(x0[1], c.p[1]), Math.max(x0[2], c.p[0]), Math.max(x0[3], c.p[1])]; } else if (s === 2) b++; } return a >= 4 && Math.hypot(x0[2] - x0[0], x0[3] - x0[1]) > .9 && a >= b ? 1 : a + b >= 4 ? 2 : 0; };
  // a foot's strip, across its line: put or taken in pieces of 1 ft
  const strip = (f, l, s0, s1, fn) => { const [e, n] = f.p, m = FT / 2 + .02; const R = Math.hypot(m, Math.max(Math.abs(s0), Math.abs(s1))) + .1; for (let j = Math.max(0, Math.floor((n - R + HW) / Q)); j <= Math.min(NQ - 1, (n + R + HW) / Q); j++) for (let i = Math.max(0, Math.floor((e - R + HW) / Q)); i <= Math.min(NQ - 1, (e + R + HW) / Q); i++) { const x = at(i) - e, y = at(j) - n, t = x * l.d[0] + y * l.d[1], s = x * l.n[0] + y * l.n[1]; if (Math.abs(t) <= m && s >= s0 && s < s1) fn(j * NQ + i, x + e, y + n, s); } };
  const lower = (X, Y, z) => { let best = NaN; for (const q of L.planes) { const h = zp(q, X, Y); if (h > z - .45 || h < 101.5 || h <= best) continue; let hits = 0; for (let a = 0; a < 16; a++) for (const R of [.5, .9, 1.3]) { const x = X + R * Math.cos(a * Math.PI / 8), y = Y + R * Math.sin(a * Math.PI / 8); if (Math.abs(L.top(x, y) - zp(q, x, y)) < .2) hits++; } if (hits >= 12) best = h; } return best; };
  const put = (f, l, p, sl, tag) => { // the roof on plane p ends at the line and not at sl (metres out of the line)
    if (sl < 0) for (let s = sl - .3; s < 0; s += FT) { const a = Math.max(s, sl - .3), b = Math.min(0, s + FT), m = (Math.max(a, sl) + b) / 2, x = f.p[0] + l.n[0] * m, y = f.p[1] + l.n[1] * m; const h = K.looks && b - Math.max(a, sl) > .1 ? asked(x, y, zp(p, x, y) - .1) : -1; if (h === 1 || (K.shy && (h === 0 || K.meek) && f.cls !== 'M' && (a - sl) > FT * .9) || (K.gap && f.cls !== 'M' && -sl > K.gap * FT)) { did.refused++; continue; } strip(f, l, a, b, (k, X, Y) => { if (Number.isNaN(out[k]) || (K.two && out[k] < zp(p, X, Y) - .45)) { out[k] = zp(p, X, Y); did.add++; } }); }
    else for (let s = 0; s < sl + .3; s += FT) { const b = s + FT, m = s + Math.min(FT / 2, .15), x = f.p[0] + l.n[0] * m, y = f.p[1] + l.n[1] * m; if (K.looks && asked(x, y, zp(p, x, y) - .1) !== 1) { did.refused++; break; } strip(f, l, s, b, (k, X, Y) => { if (Math.abs(out[k] - zp(p, X, Y)) < .25) { out[k] = K.two ? lower(X, Y, zp(p, X, Y)) : NaN; did.cut++; } }); } };
  if (K.mix) for (const j of jobs) if (j.p) { const sa = j.f.cls === 'M' ? 4 : 5, w = Math.abs(j.sm) < 2 * Math.hypot(sa, K.mix) * IN ? sa * sa / (sa * sa + K.mix * K.mix) : 0, m = j.sm * w; j.f = { ...j.f, p: [j.f.p[0] + j.l.n[0] * m, j.f.p[1] + j.l.n[1] * m, j.f.p[2]] }; j.sm -= m; }
  for (const { l, f, p, sm } of jobs) if (p) put(f, l, p, sm);
  // past the ends of what was told: the same side goes on
  if (K.fade) for (const l of lines) { const J = jobs.filter((j) => j.l === l && j.p); if (J.length < 3) continue; for (const [end, dir] of [[J[0], -1], [J[J.length - 1], 1]]) { const p = end.p; let from = end.sm; for (let q = 1; q <= 60; q++) { const f = { p: [end.f.p[0] + l.d[0] * dir * q * FT, end.f.p[1] + l.d[1] * dir * q * FT, 0] };
        if (jobs.some((j) => j.l !== l && Math.hypot(j.f.p[0] - f.p[0], j.f.p[1] - f.p[1]) < .2 && Math.abs(j.l.d[0] * l.d[0] + j.l.d[1] * l.d[1]) > .9)) break;
        const run = []; for (const t of [-.3, 0, .3]) { let e_ = null; for (let s = -2; s <= 1.7; s += .1) { const x = f.p[0] + l.n[0] * s + l.d[0] * t, y = f.p[1] + l.n[1] * s + l.d[1] * t; if (Math.abs(L.top(x, y) - zp(p, x, y)) < .2) e_ = s; } if (e_ !== null) run.push(e_ + .05); } if (run.length < 2) break; const sl = run.reduce((a, b) => a + b, 0) / run.length; if (Math.abs(sl - from) > (K.turn || .6)) break; from += (sl - from) / 4;      // (the lidar's own side steps aside or ends: so does this)
        const w = K.fade === 'side' ? 1 : Math.max(0, 1 - q * FT / K.fade); if (!(w > 0)) break; const g = { p: [f.p[0] + l.n[0] * from * (1 - w), f.p[1] + l.n[1] * from * (1 - w), 0] }; put(g, l, p, from * w); } } }
  // a line no roof of the lidar's passes through asks the lidar's own last echoes: does a plane hinged on the line hold them? (a roof under a crown, that no rule called a building)
  if (K.hinge) for (const l of lines) { const J = jobs.filter((j) => j.l === l && !j.p); if (J.length < 4) continue; const F = J.map((j) => j.f.p), o = F[0], len = Math.hypot(F.at(-1)[0] - o[0], F.at(-1)[1] - o[1]), gl = (F.at(-1)[2] - o[2]) / len, near = [];
    for (const [x, y, z] of L.pts) { const dx = x - o[0], dy = y - o[1], t = dx * l.d[0] + dy * l.d[1], s = -(dx * l.n[0] + dy * l.n[1]); if (t > -.5 && t < len + .5 && s > .2 && s < 6 && z > 102) near.push([t, s, z - o[2] - gl * t, x, y]); }
    let best = 0, g = 0; for (let q = -.1; q <= 1.2; q += .02) { const n = near.filter((v) => Math.abs(v[2] - q * v[1]) < .15).length; if (n > best) { best = n; g = q; } }
    const on = near.filter((v) => Math.abs(v[2] - g * v[1]) < .15), far = on.filter((v) => v[1] > 1); const mid = [J[J.length >> 2], J[J.length >> 1], J[(3 * J.length) >> 2]].filter((j) => asked(j.f.p[0] - l.n[0] * .15, j.f.p[1] - l.n[1] * .15, j.f.p[2] - .1) === 1).length; if (K.hinge === 'asked' && (mid > 1 || on.filter((v) => v[1] < .9).length < 3)) continue; if (far.length < 8 || on.length < .5 * near.filter((v) => v[1] <= Math.max(...on.map((u) => u[1]))).length) continue; did.hinged = (did.hinged || 0) + 1;
    for (let j = 0; j < NQ; j++) for (let i = 0; i < NQ; i++) { const k = j * NQ + i, x = at(i), y = at(j), dx = x - o[0], dy = y - o[1], t = dx * l.d[0] + dy * l.d[1], s = -(dx * l.n[0] + dy * l.n[1]); if (t < -.15 || t > len + .15 || s < 0 || s > 6 || !Number.isNaN(out[k])) continue; if (s < 1 || on.filter((v) => (v[3] - x) ** 2 + (v[4] - y) ** 2 < .64).length >= 1) out[k] = o[2] + gl * t + g * s; } }
  // no roof of the lidar's passes through the line: the roof hangs from the line to the wall under it (or as far in as it was seen to hang), at the line's height; with a rake and an eave that meet, a plane
  if (K.alone) { const A = jobs.filter((j) => !j.p), by = new Map(); for (const j of A) { if (!by.has(j.l)) by.set(j.l, []); by.get(j.l).push(j.f); }
    for (const [l, F] of by) for (const f of F) { let w = Math.max(5 * IN, Math.min(l.wall ?? 5 * IN, 1)); const said = K.looks ? asked(f.p[0] - l.n[0] * w / 2, f.p[1] - l.n[1] * w / 2, f.p[2] - .1) : -1; if (said === 1) { did.refused++; continue; } if (K.two && (said === 0 || K.meek) && f.cls !== 'M') w = Math.min(w, FT); if (K.bare && f.cls !== 'M' && !(K.held && l.wall !== null && l.wall <= 3.6 * FT)) { did.refused++; continue; } did.alone++; strip(f, l, -w, 0, (k) => { if (Number.isNaN(out[k]) || (K.two && out[k] < f.p[2] - .45)) out[k] = f.p[2] + (K.up || 0); }); }
    if (K.corner) for (const [l, F] of by) if (l.kind === 'eave') for (const [m, G] of by) if (m.kind === 'rake') { // each with 3 ft and more; meeting within 2 ft of both ends
          const c = Math.abs(l.d[0] * m.d[0] + l.d[1] * m.d[1]); if (c > .94 || F.length < 3 || G.length < 3) continue; const P0 = F[0].p, R0 = G[0].p, det = l.d[0] * -m.d[1] + m.d[0] * l.d[1]; const dx = R0[0] - P0[0], dy = R0[1] - P0[1], t = (dx * -m.d[1] + m.d[0] * dy) / det, u = (l.d[0] * dy - l.d[1] * dx) / det;
          const tl = F.map((f) => (f.p[0] - P0[0]) * l.d[0] + (f.p[1] - P0[1]) * l.d[1]), ul = G.map((f) => (f.p[0] - R0[0]) * m.d[0] + (f.p[1] - R0[1]) * m.d[1]), gap = (v, a) => Math.max(0, Math.min(...a) - v, v - Math.max(...a)); const e1 = Math.min(Math.abs(t - Math.min(...tl)), Math.abs(t - Math.max(...tl))), e2 = Math.min(Math.abs(u - Math.min(...ul)), Math.abs(u - Math.max(...ul))); if (gap(t, tl) > 1.3 || gap(u, ul) > 1.3 || e1 > 1.3 || e2 > 1.3) continue;
          const zr = G.map((f) => f.p[2]), gr = (zr[zr.length - 1] - zr[0]) / (ul[ul.length - 1] - ul[0]), ze = F.reduce((a, f) => a + f.p[2], 0) / F.length, zR = R0[2] + gr * u; if (Math.abs(zR - ze) > .35) continue; did.corner++;
          const z0 = (ze + zR) / 2, X = P0[0] + l.d[0] * t, Y = P0[1] + l.d[1] * t, sg = Math.sign(ul.reduce((a, v) => a + v - u, 0)), st = Math.sign(tl.reduce((a, v) => a + v - t, 0)), Lm = Math.max(...ul.map((v) => sg * (v - u))) + FT / 2, Le = Math.max(...tl.map((v) => st * (v - t))) + FT / 2; if (sg * gr < 0) continue;
          for (let j = 0; j < NQ; j++) for (let i = 0; i < NQ; i++) { const k = j * NQ + i, x = at(i) - X, y = at(j) - Y, a = st * (x * -m.d[1] + m.d[0] * y) / det, b = -sg * (l.d[0] * y - l.d[1] * x) / det; if (a >= 0 && b >= 0 && a <= Le && b <= Lm && (Number.isNaN(out[k]) || Number.isNaN(base[k]))) out[k] = z0 + b * Math.abs(gr); } } }
  return { out, did };
}
export function score(T, O) { let miss = 0, extra = 0, both = 0, dz = 0, off = 0, vol = 0; const a = (Q / FT) ** 2; for (let k = 0; k < T.length; k++) { const t = T[k], o = O[k]; if (t === t && o === o) { both++; const d = Math.abs(t - o); dz += d; if (d > .1524) off++; vol += d; } else if (t === t) { miss++; } else if (o === o) extra++; } return { miss: miss * a, extra: extra * a, wrong: (miss + extra) * a, tall: off * a, dz: both ? dz / both / IN : 0, roof: (both + miss) * a }; }
export const RULES = {
  lidar: null,
  naive: { classes: 'MC', pair: false, looks: false, fade: 0 },                       // the line wins, whatever plane is near, asked nothing
  height: { classes: 'MC', pair: true, looks: false, fade: 0, alone: true, corner: true },
  design: { classes: 'MC', pair: true, looks: true, fade: 0, alone: true, corner: true },
  measured: { classes: 'M', pair: true, looks: true, fade: 0, alone: true, corner: true },
  fade8: { classes: 'MC', pair: true, looks: true, fade: 8 * FT, alone: true, corner: true },
  mix: { classes: 'MC', pair: true, looks: true, fade: 8 * FT, alone: true, corner: true, mix: 5 },
  nocorner: { classes: 'MC', pair: true, looks: true, fade: 8 * FT, alone: true, corner: false },
  shy: { classes: 'MC', pair: true, looks: true, fade: 8 * FT, alone: true, corner: true, shy: true },
  two: { classes: 'MC', pair: true, looks: true, fade: 8 * FT, alone: true, corner: true, shy: true, two: true },
  twoN: { classes: 'MC', pair: true, looks: true, fade: 8 * FT, alone: true, corner: false, shy: true, two: true },
  meek: { classes: 'MC', pair: true, looks: true, fade: 8 * FT, alone: true, corner: false, shy: true, two: true, meek: true },
  gap: { classes: 'MC', pair: true, looks: true, fade: 8 * FT, alone: true, corner: false, shy: true, two: true, meek: true, gap: 1.5 },
  bare: { classes: 'MC', pair: true, looks: true, fade: 8 * FT, alone: true, corner: false, shy: true, two: true, meek: true, gap: 1.5, bare: true },
  onlyM: { classes: 'M', pair: true, looks: true, fade: 8 * FT, alone: true, corner: false, shy: true, two: true },
  r: { classes: 'MC', pair: true, looks: true, fade: 8 * FT, alone: true, corner: false, shy: true, two: true, meek: true, bare: true },
  rc: { classes: 'MC', pair: true, looks: true, fade: 8 * FT, alone: true, corner: true, shy: true, two: true, meek: true, bare: true },
  w: { classes: 'MC', pair: true, looks: true, fade: 8 * FT, alone: true, corner: false, shy: true, two: true, meek: true, bare: true, held: true },
  wc: { classes: 'MC', pair: true, looks: true, fade: 8 * FT, alone: true, corner: true, shy: true, two: true, meek: true, bare: true, held: true },
  hinge: { classes: 'MC', pair: true, looks: true, fade: 8 * FT, alone: true, corner: true, hinge: true },
  hinge2: { classes: 'MC', pair: true, looks: true, fade: 8 * FT, alone: true, corner: true, hinge: 'asked' },
  far: { classes: 'MC', pair: true, looks: true, fade: 8 * FT, alone: true, corner: true, far: 7 },
  side: { classes: 'MC', pair: true, looks: true, fade: 'side', alone: true, corner: true },
};
/** what a map of squares `m` metres wide can hold of it: a square is roof when half of it is, at the middle height */
export function squares(O, m) { const n = Math.round(m / Q), out = new Float32Array(NQ * NQ).fill(NaN); for (let J = 0; J < NQ; J += n) for (let I = 0; I < NQ; I += n) { const z = []; let a = 0; for (let j = J; j < Math.min(NQ, J + n); j++) for (let i = I; i < Math.min(NQ, I + n); i++) { a++; const v = O[j * NQ + i]; if (v === v) z.push(v); } if (2 * z.length < a) continue; const h = z.reduce((p, q) => p + q, 0) / z.length; for (let j = J; j < Math.min(NQ, J + n); j++) for (let i = I; i < Math.min(NQ, I + n); i++) out[j * NQ + i] = h; } return out; }
if (process.argv[1].endsWith('pm.mjs')) {
  const kinds = (process.argv[2] || 'plain,jog,porch,crown,newwing,gone,nohouse,hip').split(','), n = +(process.argv[3] || 10), per = +(process.argv[4] || 2), wrong = process.argv[5] === 'wrong', rules = (process.argv[6] || Object.keys(RULES).join(',')).split(','), s0 = +(process.argv[7] || 1);
  console.log(`${n} houses a kind, ${per} pulses a sq m, ${wrong ? 'WITH a wrong line 3 to 5 ft out' : 'no wrong line'}; sq ft: missing / past the true roof / their sum | sq ft over 6 in off in height, mean in off`);
  const all = {}; for (const k of kinds) { const sum = {}; let roof = 0; for (let s = s0; s < s0 + n; s++) { const S = scene(k, s), T = truth(S), A = told(S, { wrong }), L = asLot(await lidar(S, per)); for (const u of rules) { const { out, did } = RULES[u] ? compose(S, L, A, photos(S, 0, CAMS), RULES[u]) : compose(S, L, [], { C: [] }, { classes: '' }); const c = score(T, process.env.SQ ? squares(out, +process.env.SQ) : out), q = sum[u] ||= { miss: 0, extra: 0, wrong: 0, tall: 0, dz: 0, did: {}, worse: 0, w0: [] }; for (const x of ['miss', 'extra', 'wrong', 'tall', 'dz']) q[x] += c[x] / n; for (const x of ['feet', 'paired', 'refused', 'alone', 'corner']) q.did[x] = (q.did[x] || 0) + did[x] / n; q.w0.push(c.wrong); roof = roof + c.roof / n / rules.length; } }
    console.log(`${k}: true roof ${roof.toFixed(0)} sq ft`); for (const u of rules) { const q = sum[u], w = sum.lidar ? q.w0.filter((v, i) => v > sum.lidar.w0[i] + 5).length : '-'; console.log(`   ${u.padEnd(9)} ${q.miss.toFixed(0).padStart(5)} /${q.extra.toFixed(0).padStart(4)} /${q.wrong.toFixed(0).padStart(5)} | ${q.tall.toFixed(0).padStart(5)}, ${q.dz.toFixed(1).padStart(5)} in; worse than the lidar at ${w} of ${n}; ${Object.entries(q.did).map(([a, b]) => `${a} ${b.toFixed(0)}`).join(' ')}`); } }
}
