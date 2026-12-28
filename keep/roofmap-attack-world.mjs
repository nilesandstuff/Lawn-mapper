// made-up houses, each now and as flown; the true roof edges; what the AR told of them; what photos see
import * as RC from './rc.mjs';
import { roofHeights } from '/home/user/Lawn-mapper/scan/tools/roofs.mjs';
const { rng, part, frame, gable, hip, lean, ball, gauss, between, pick, hit, T01, flown, mapped, away } = RC;
export const FT = .3048, IN = .0254, BIAS = +(process.env.BIAS || 0);        // BIAS: the names end a building so many inches short, in every photo
const lot = (parts, media, seed) => { const L = { thing: 'x', seed, base: 100, slope: [0, 0], ground: () => 100, solids: [], media: [...media], roofs: [], walls: [], posts: [], jog: [.3, .7], off: [0, 0] };
  for (const [e, n] of [[-25.5, 25.5], [25.5, 25.5]]) L.media.push(ball(e, n, 107, 4, 4, 4, .25, .5, { far: true }));
  for (const p of parts) { L.solids.push(...p.bodies.filter(Boolean)); L.roofs.push(...p.roofs); L.walls.push(...p.walls); } return L; };
export function scene(kind, seed) {
  const r = rng(seed * 6151 + 5), F = frame(between(r, -2, 2), between(r, -2, 2), 2 * Math.PI * r()), len = between(r, 9, 12), wid = between(r, 7.5, 9.5), s = pick(r, [3, 4, 6, 8, 10]) / 12, he = 100 + (r() < .7 ? between(r, 2.6, 3.2) : between(r, 5.2, 5.8)), over = between(r, .3, .6), rake = between(r, .15, .45), a = len / 2, b = wid / 2;
  const mk = (o) => ({ ...part(F, { floor: 94, over, rake, ...o }), def: { over, rake, ...o } });
  const house = mk({ u: [-a, a], v: [-b, b], planes: (kind === 'hip' ? hip : gable)(-a, a, -b, b, he, s), name: 'house', ...(kind === 'hip' ? { rake: over } : {}) });
  let now = [house], then = [house], media = [], jog = 0, wing = null, porch = null;
  if (['jog', 'newwing', 'gone'].includes(kind)) { jog = between(r, 2.5, 5) * FT; const wl = between(r, 4, 5.5); const v = [-b + jog, b - between(r, 0, 1)]; wing = mk({ u: [a, a + wl], v, planes: gable(0, 0, v[0], v[1], he, s), name: 'wing' }); }
  if (kind === 'jog') now = then = [house, wing];
  if (kind === 'upper' || kind === 'raised') { const lo = 102.7, U = a * between(r, .5, .7), V = [-b + between(r, 1, 2.2), b - between(r, .1, .8)], s2 = pick(r, [3, 4, 6]) / 12, up = mk({ u: [-U, U], v: V, planes: gable(0, 0, V[0], V[1], 105.6, s2), name: 'up', he: 105.6, s: s2 }); const low = mk({ u: [-a, a], v: [-b, b], planes: gable(0, 0, -b, b, lo, 3 / 12), name: 'house', he: lo, s: 3 / 12 }); now = then = [low, up]; if (kind === 'raised') then = [low]; }
  if (kind === 'newwing') now = [house, wing];
  if (kind === 'gone') then = [house, wing];
  if (kind === 'nohouse') then = [];
  if (kind === 'porch') { const deep = between(r, 1.8, 2.8), h = Math.min(he - over * s - .35, 103.1), l = h - deep * 1.5 / 12, w = between(r, 2, 3.5); porch = { ...part(F, { u: [-w, w], v: [-b - deep, -b], planes: lean(-b - deep, -b, l, h), over: .2, floor: 94, thick: .2, open: [[-w + .1, -b - deep + .1], [w - .1, -b - deep + .1]], name: 'porch' }), def: { u: [-w, w], v: [-b - deep, -b], over: .2, rake: .2, lean: [l, h] } }; now = then = [house, porch]; }
  if (kind === 'crown') for (let i = 0; i < 2; i++) { const [e, n] = F.at((i ? 1 : -1) * (a + between(r, -1, .8)), pick(r, [-1, 1]) * (b + between(r, -1, .8))), R = between(r, 2.5, 4), z = he + s * b + between(r, .3, 1.2) + R * .7; media.push(ball(e, n, z, R, R, R * .8, between(r, .5, 1.2), 1)); }
  const now_ = lot(now, media, seed), then_ = lot(then, media, seed);
  // the true edges
  const E = []; const add = (p, u0, v0, z0, u1, v1, z1, nu, nv, k) => { const A = F.at(u0, v0), B = F.at(u1, v1), o = F.at(0, 0), n = F.at(nu, nv); E.push({ a: [...A, z0], b: [...B, z1], n: [n[0] - o[0], n[1] - o[1]], kind: k, part: p }); };
  for (const p of now) { const d = p.def, [u0, u1] = [d.u[0] - d.rake, d.u[1] + d.rake], [v0, v1] = [d.v[0] - d.over, d.v[1] + d.over], nm = p.def.lean ? 'porch' : p === wing ? 'wing' : 'house';
    if (d.lean) { const [l, h] = d.lean, g = (h - l) / (d.v[1] - d.v[0]); add(nm, u0, v0, l - g * d.over, u1, v0, l - g * d.over, 0, -1, 'eave'); add(nm, u0, v0, l - g * d.over, u0, d.v[1], h, -1, 0, 'rake'); add(nm, u1, v0, l - g * d.over, u1, d.v[1], h, 1, 0, 'rake'); continue; }
    const he_ = d.he ?? he, s_ = d.s ?? s, ze = he_ - s_ * d.over, m = (d.v[0] + d.v[1]) / 2, zr = he_ + s_ * (d.v[1] - d.v[0]) / 2;
    add(nm, u0, v0, ze, u1, v0, ze, 0, -1, 'eave'); add(nm, u0, v1, ze, u1, v1, ze, 0, 1, 'eave');
    if (kind === 'hip') { add(nm, u0, v0, ze, u0, v1, ze, -1, 0, 'eave'); add(nm, u1, v0, ze, u1, v1, ze, 1, 0, 'eave'); } else for (const [u, q] of [[u0, -1], [u1, 1]]) { add(nm, u, v0, ze, u, m, zr, q, 0, 'rake'); add(nm, u, v1, ze, u, m, zr, q, 0, 'rake'); } }
  // of each, the part that is an edge at all (nothing built just outside it at its height)
  const out = []; for (const e of E) { const L = Math.hypot(e.b[0] - e.a[0], e.b[1] - e.a[1]), N = Math.max(1, Math.round(L / .1)); let run = null; const at = (t) => e.a.map((v, i) => v + (e.b[i] - v) * t);
    for (let i = 0; i <= N; i++) { const p = at(Math.min(1, (i + .5) / N)), clear = i < N && !now_.solids.some((B) => { const q = [p[0] + e.n[0] * .08, p[1] + e.n[1] * .08]; return hit(B, ...q, 200, 0, 0, -1) && 200 - T01[0] > p[2] - .05 && 200 - T01[1] < p[2] + .05; }); if (clear && run === null) run = i; if (!clear && run !== null) { if ((i - run) / N * L > .9) out.push({ ...e, a: at(run / N), b: at(i / N) }); run = null; } } }
  return { kind, seed, r, F, now: now_, then: then_, edges: out, he, s, over, rake, jog, wing, house, porch, a, b };
}
const line = (e) => { const d = e.b.map((v, i) => v - e.a[i]), L = Math.hypot(d[0], d[1]); return { a: e.a, d: d.map((v) => v / L), L, n: e.n }; };
const offOf = (S) => { const m = +(process.env.WALK || 0) * IN, r = rng(S.seed * 77 + 3), a = 2 * Math.PI * r(); return [m * Math.cos(a), m * Math.sin(a)]; };   // the whole walk laid so far off
/** What the AR told: by side a measured part and what was carried on; errors a line. wrong: also a line 3 to 5 ft out on the next eave (jog: the main eave's, run on along the wing; else a false one beside a true eave) */
export function told(S, { wrong = false, side = .75, cover = 1, seed = 0, clean = false } = {}) {
  const r = rng(S.seed * 9973 + 77 + seed), out = [];
  S.edges.forEach((e, j) => { const l = line(e); if (r() > side) return;
    const m = Math.max(.9, l.L * between(r, .2, .45)), m0 = between(r, 0, l.L - m), c = l.L * between(r, .1, .5) * cover, go = Math.min(l.L + (r() < .1 ? between(r, .3, 1) : 0), m0 + m + c * r() * 2), from = Math.max(0, m0 - c * r()), W = offOf(S);
    const big = r() < .25, so = clean ? 0 : big ? 8 * IN : 3 * IN, sh = clean ? 0 : r() < .3 ? 8 * IN : 3 * IN, o = gauss(r) * so - BIAS * IN, h = gauss(r) * sh, tl = clean ? 0 : gauss(r) * .6 * Math.PI / 180, th = clean ? 0 : gauss(r) * .4 * Math.PI / 180, mid = m0 + m / 2;
    const at = (t) => [0, 1].map((i) => l.a[i] + l.d[i] * t + l.n[i] * (o + (t - mid) * tl) + W[i]).concat(l.a[2] + l.d[2] * t + h + (t - mid) * th);
    const feet = []; for (let t = from + FT / 2; t < go; t += FT) feet.push({ p: at(t), cls: t >= m0 && t <= m0 + m ? 'M' : 'C', true_: t <= l.L }); if (feet.length >= 3) out.push({ feet, n: l.n, d: l.d, kind: e.kind, part: e.part, side: j, so: big ? 8 : 3, wrong: false, wall: r() < .6 ? S.over + gauss(r) * .08 : null }); });
  if (wrong) { let e, off, z; if (S.kind === 'jog') { e = S.edges.find((x) => x.part === 'wing' && x.kind === 'eave' && Math.abs(x.a[2] - (S.he - S.s * S.over)) < .01 && x.n[0] * (S.F.at(0, -1)[0] - S.F.at(0, 0)[0]) + x.n[1] * (S.F.at(0, -1)[1] - S.F.at(0, 0)[1]) > .9); off = S.jog; } else { const v = S.edges.filter((x) => x.kind === 'eave' && x.part !== 'porch'); e = v[Math.floor(r() * v.length)]; off = between(r, +(process.env.O0 || 3), 5) * FT * (process.env.IN_ ? -1 : 1); }
    if (e) { const l = line(e), len = Math.min(l.L, between(r, 2.5, 4)), t0 = S.kind === 'jog' ? (e.a[0] - S.F.at(S.a, 0)[0]) ** 2 + (e.a[1] - S.F.at(S.a, 0)[1]) ** 2 < (e.b[0] - S.F.at(S.a, 0)[0]) ** 2 + (e.b[1] - S.F.at(S.a, 0)[1]) ** 2 ? 0 : l.L - len : between(r, 0, l.L - len), o = off + gauss(r) * 3 * IN, h = gauss(r) * 3 * IN, feet = []; for (let t = t0 + FT / 2; t < t0 + len; t += FT) feet.push({ p: [0, 1].map((i) => l.a[i] + l.d[i] * t + l.n[i] * o).concat(l.a[2] + h), cls: process.env.WM ? 'M' : 'C', true_: false }); out.push({ feet, n: l.n, d: l.d, kind: 'eave', part: 'x', side: -1, so: 3, wrong: true, wall: process.env.WALLED ? S.over + off : null }); if (process.env.FOOL) S.fake = (q) => { const x = q[0] - l.a[0], y = q[1] - l.a[1], t = x * l.d[0] + y * l.d[1], s = x * l.n[0] + y * l.n[1]; return t > t0 - .2 && t < t0 + len + .2 && s > -.05 && s < off + .05; }; } }
  return out;
}
/** Photos from a walk round the house: cameras, each with what it can tell of a place in the air: 1 seen through, 2 a thing stands there, 0 nothing */
export function photos(S, seed = 0, n = 220) { const r = rng(S.seed * 31 + 991 + seed), C = [], W = offOf(S); while (C.length < n) { const a = 2 * Math.PI * r(), R = between(r, 5, 17), p = S.F.at(R * Math.cos(a) * 1.15, R * Math.sin(a)); if (S.now.walls.some((w) => away(w, ...p) < 1)) continue; C.push({ p: [...p, 100 + between(r, 1.35, 1.7)], look: Math.atan2(S.F.at(0, 0)[1] - p[1], S.F.at(0, 0)[0] - p[0]) + gauss(r) * .5, up: between(r, .05, .5), blind: r() < .35, j: [gauss(r) * 3 * IN - W[0], gauss(r) * 3 * IN - W[1], gauss(r) * 2 * IN] }); } return { C, r }; }
export function say(S, P, c, q) {
  const C = c.p, d = [q[0] + c.j[0] - C[0], q[1] + c.j[1] - C[1], q[2] + c.j[2] - C[2]], D = Math.hypot(...d); if (D > 18) return 0; const u = d.map((v) => v / D), az = Math.atan2(u[1], u[0]) - c.look; if (Math.abs(Math.atan2(Math.sin(az), Math.cos(az))) > .32 || Math.abs(Math.asin(u[2]) - c.up) > .55 || c.blind) return 0;
  let t = Infinity; for (const B of S.now.solids) if (hit(B, ...C, ...u) && T01[1] > .05 && T01[0] < t) t = Math.max(0, T01[0]); const depth = D < 8 && P.r() < +(process.env.DEEP || .35); if (S.fake && S.fake(q)) return P.r() < .35 ? 2 : 0;
  if (t < D - .25) return 0; if (t < D + .25) { if (BIAS && S.edges.some((e) => { const L = Math.hypot(e.b[0] - e.a[0], e.b[1] - e.a[1]), x = q[0] - e.a[0], y = q[1] - e.a[1], u_ = (x * (e.b[0] - e.a[0]) + y * (e.b[1] - e.a[1])) / L, o = x * e.n[0] + y * e.n[1]; return u_ > 0 && u_ < L && o < 0 && o > -BIAS * IN; })) return P.r() < .1 ? 0 : 1; return depth ? 2 : 0; } if (t === Infinity) return P.r() < 1 - +(process.env.SKYTOLD || .9) ? 0 : 1; return depth && t > D + .45 ? 1 : 0;
}
export async function lidar(S, per) { const fl = flown(S.then, per, S.seed), m = await mapped(S.then, fl, S.seed); const R = roofHeights(m.cols, m.model, m.season.built, { shift: m.shift }); const pts = []; for (let i = 0; i < m.cols.n; i++) if ((m.cols.ret[i] || 1) >= (m.cols.nret[i] || 1)) pts.push([(m.cols.x[i] - RC.OX) * RC.KM, (m.cols.y[i] - RC.OY) * RC.KM, m.cols.z[i]]); return { R, grid: m.grid, pts, kinds: m.season.built?.kind || m.file.arrays.kind, fk: m.file.arrays.kind }; }
