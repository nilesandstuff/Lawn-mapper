// both designs on the same made-up houses, under attack. Areas in sq ft on half-metre cells (D1) and on the 0.1 m raster (D2)
import { scene, told, photos, say, lidar, FT, IN } from './world.mjs';
import * as RC from './rc.mjs';
import { asLot, compose, truth, score, RULES } from './pm.mjs';
const Q = .1, HW = 13, NQ = 260, at = (i) => -HW + (i + .5) * Q, a2 = (Q / FT) ** 2;
const kinds = (process.argv[2] || 'plain,jog').split(','), n = +(process.argv[3] || 16), wrong = process.argv[4] === 'wrong', per = +(process.argv[5] || 2);
const cells = (M) => { const k = 5, m = NQ / k, o = new Float32Array(m * m); for (let j = 0; j < NQ; j++) for (let i = 0; i < NQ; i++) o[((j / k) | 0) * m + ((i / k) | 0)] += M[j * NQ + i] / 25; return o; };
const err = (A, B) => { let s = 0; for (let i = 0; i < A.length; i++) s += Math.abs(A[i] - B[i]); return s * .25 / FT / FT; };
const asked = (S, P, x, y, z) => { let a = 0, b = 0; for (const c of P.C) { const s = say(S, P, c, [x, y, z]); if (s === 1) a++; else if (s === 2) b++; } return a >= 4 && a >= b ? 1 : a + b >= 4 ? 2 : 0; };
/** D1's value 1: from each edge foot in to the held wall's face; ask: also asked of the photos foot by foot out from the wall; shift: the lines moved */
function strips(S, T, { P = null, shift = 0, far = Infinity } = {}) { const M = new Uint8Array(NQ * NQ); for (const l of T) { if (l.wall === null || l.wall > far) continue; for (const f of l.feet) { const e = f.p[0] + l.n[0] * shift, nn = f.p[1] + l.n[1] * shift, w = Math.max(0, l.wall + shift); if (w <= 0) continue; const R = w + .3;
      let lim = w; if (P) for (let s = 0; s < w; s += FT) { const m = Math.min(s + FT / 2, w), x = e - l.n[0] * (w - m), y = nn - l.n[1] * (w - m); if (asked(S, P, x, y, f.p[2] - .1) === 1) { lim = s; break; } }
      for (let j = Math.max(0, Math.floor((nn - R + HW) / Q)); j <= Math.min(NQ - 1, (nn + R + HW) / Q); j++) for (let i = Math.max(0, Math.floor((e - R + HW) / Q)); i <= Math.min(NQ - 1, (e + R + HW) / Q); i++) { const x = at(i) - e, y = at(j) - nn, t = x * l.d[0] + y * l.d[1], s = -(x * l.n[0] + y * l.n[1]); if (Math.abs(t) <= FT / 2 + .02 && s >= w - lim && s <= w) M[j * NQ + i] = 1; } } } return M; }
for (const k of kinds) { const r = {}, add = (u, v, b) => { const q = r[u] ||= { v: 0, worse: 0 }; q.v += v / n; if (b !== undefined && v > b + 5) q.worse++; }; let tall = {}, null_ = { t: [0, 0], o: [0, 0], i: [0, 0] };
  for (let s = 1; s <= n; s++) { const S = scene(k, s), T = truth(S), A = told(S, { wrong }), LL = await lidar(S, per), L = asLot(LL), P = photos(S), g = LL.grid;
    const tm = Float32Array.from(T, (v) => (v === v ? 1 : 0)), tc = cells(tm);
    const base = new Float32Array(NQ * NQ); for (let j = 0; j < NQ; j++) for (let i = 0; i < NQ; i++) { const [gx, gy] = RC.cellAt ? RC.cellAt(g, at(i), at(j)) : [(RC.OX + at(i) / RC.KM - g.x0) / g.cell, (g.y1 - RC.OY - at(j) / RC.KM) / g.cell], q = LL.fk[Math.floor(gy) * g.w + Math.floor(gx)]; base[j * NQ + i] = q === 1 || q === 4 ? 1 : 0; }
    const bc = cells(base), lay = (M) => { const c = cells(M); return c.map((v, i) => Math.max(v, bc[i])); }, e0 = err(bc, tc); add('D1 lidar columns', e0, e0);
    for (const [u, o] of [['D1 value 1', {}], ['D1 v1, wall within 3.6 ft', { far: 3.6 * FT }], ['D1 v1 + photos asked', { P }]]) add(u, err(lay(strips(S, A, o)), tc), e0);
    const right = (M) => { const c = lay(M); let a = 0, b = 0; for (let i = 0; i < c.length; i++) { const d = c[i] - bc[i]; if (d > .02) { const w = Math.abs(bc[i] - tc[i]) - Math.abs(c[i] - tc[i]); if (w > 0) a++; else b++; } } return [a, b]; };
    for (const [u, sh] of [['t', 0], ['o', 3 * FT], ['i', -3 * FT]]) { const q = right(strips(S, A, { shift: sh })); null_[u][0] += q[0]; null_[u][1] += q[1]; }
    const b0 = compose(S, L, [], { C: [] }, { classes: '' }).out, hi = (O) => { let c = 0; for (let i = 0; i < T.length; i++) if (T[i] === T[i] && O[i] === O[i] && Math.abs(T[i] - O[i]) > .6) c++; return c * a2; }, d0 = score(T, b0).wrong + hi(b0);
    add('D2 lidar planes', d0, d0); for (const u of ['shy', 'two']) { const O = compose(S, L, A, photos(S), RULES[u]).out; add(`D2 ${u}`, score(T, O).wrong + hi(O), d0); if (u === 'shy') { let hole = 0; for (let i = 0; i < O.length; i++) if (T[i] === T[i] && b0[i] === b0[i] && O[i] !== O[i]) hole++; add('   (true roof the rule took away)', hole * a2); } } }
  console.log(`${k} (${n}):`); for (const [u, q] of Object.entries(r)) console.log(`   ${u.padEnd(34)} ${q.v.toFixed(0).padStart(5)} sq ft wrong; worse than its lidar by 5+ at ${q.worse}`); console.log(`   D1's null (e): cells put right / wrong by the true lines ${null_.t}; moved 3 ft out ${null_.o}; 3 ft in ${null_.i}`); }
