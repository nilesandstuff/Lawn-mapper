// THE PLANT AS DENSE AS THE WALKS' PHOTOS SHOW IT (public/shade/fuse.js asSolved, solvedFromPlants; the words made by scan/tools/plants-solved.mjs; docs/TWIN-TUNING.md 6.45, 6.46; docs/MAPS.md plants.solved).
// Core session, 2026-12-24.
import assert from 'node:assert/strict';
import { createHash } from 'node:crypto';
import { deflateSync, inflateSync } from 'node:zlib';
import { mercScale, toMerc } from '../public/shade/ept.js';
import * as F from '../public/shade/fuse.js';
import { withBuiltAndCover } from '../scan/tools/surfaces-keep.mjs';
import { HAIR, selftest, solvedWords } from '../scan/tools/plants-solved.mjs';
import { fuseWalk } from '../scan/lib/fuse-walk.js';

const inflate = async (b) => new Uint8Array(inflateSync(Buffer.from(b))), pack = (a) => deflateSync(Buffer.from(a.buffer, a.byteOffset, a.byteLength)).toString('base64'), un = (s) => new Uint8Array(inflateSync(Buffer.from(s, 'base64')));
const rng = (seed) => () => { seed = (seed + 0x6d2b79f5) | 0; let t = Math.imul(seed ^ (seed >>> 15), 1 | seed); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; };
const ORIGIN = [-80, 40], CM = 0.3048, K = mercScale(ORIGIN[1]), CELL = 1 / K, [OX, OY] = toMerc(ORIGIN);

/** A made-up lot w x h m whose grid begins `e0` m east and `n1` m north of the map's point, drawn from the things themselves, so that the same lot can be laid on another grid (calm: no roof, and crowns that change by the metre and not by the cube). In metres of the point. */
function lot({ w = 60, h = 52, e0 = -30.3, n1 = 26.2, z0 = 99, nz = 20, seed = 11, by = () => 1, build = 6, skip = null, calm = false } = {}) {
  const n = w * h, ground = new Float32Array(n), kind = new Uint8Array(n), top = new Float32Array(n).fill(NaN), mu = new Float32Array(n * nz), muOn = new Float32Array(n * nz), r = rng(seed), crowns = [];
  for (let t = 0; t < 12; t++) crowns.push([-26 + 52 * r(), -22 + 44 * r(), 2.5 + 2.5 * r(), 5 + 9 * r(), 0.08 + 0.5 * r(), r() < 0.25]);
  for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) {
    const k = y * w + x, e = e0 + x + 0.5, m = n1 - y - 0.5, g = (ground[k] = 100.4 + 0.03 * e + 0.02 * m); if (!calm && e > 12 && e < 20 && m > -6 && m < 2) { kind[k] = 1; top[k] = 6; for (let l = 0; l < nz; l++) { const z = z0 + l + 0.5 - g; if (z > 0 && z < 6) mu[k * nz + l] = muOn[k * nz + l] = 4.605170186; } }
    for (const [ce, cn, rad, tall, dens, ever] of crowns) for (let l = 0; l < nz; l++) {
      const z = z0 + l + 0.5 - g, d = Math.hypot(e - ce, m - cn, (z - tall) * 0.6); if (d > rad || z < 1.5 || kind[k] === 1) continue; const i = k * nz + l, wild = calm ? 0.7 + 0.3 * Math.sin(0.9 * e) * Math.cos(0.8 * m) : 0.6 + 0.8 * Math.abs(Math.sin(7 * ce + 3.1 * Math.floor(e) + 5.3 * Math.floor(m) + 1.7 * Math.floor(z)));
      if (skip && skip(e, m, z)) continue; kind[k] = ever ? 3 : 2; mu[i] = Math.max(mu[i], dens * wild * by(e, m, z)); muOn[i] = Math.max(muOn[i], ever ? mu[i] : 0.5); top[k] = Math.max(top[k] || 0, z);
    }
  }
  return { meta: { v: 1, at: '2026-11-27T00:00:00Z', build, lidar: { name: 'made up' }, grid: { w, h, x0: OX + e0 * CELL, y1: OY + n1 * CELL, cell: CELL, cellY: CELL, lat: ORIGIN[1] }, layers: { z0, dz: 1, nz } }, arrays: { ground, kind, top, mu, muOn } };
}
/** What the walks brought: every part a record may hold (boxes, the three kinds of open air, walls and a deck, the walks' ground, the open sky). */
function walked(seed = 21) {
  const r = rng(seed), boxes = [], at = '2026-12-20T00:00:00Z';
  for (let t = 0; t < 14; t++) { const i = Math.floor(-80 + 160 * r()), j = Math.floor(-70 + 140 * r()), lo = Math.floor(5 + 60 * r()), a = 3 + Math.floor(8 * r()); for (let x = 0; x < a; x++) for (let y = 0; y < a; y++) if (r() < 0.7) boxes.push([i + x, j + y, lo + Math.floor(6 * r()), lo + 12 + Math.floor(40 * r())]); }
  const s2 = { cellM: 2 * CM, i0: -45, j0: -40, w: 90, h: 80 }, n2 = s2.w * s2.h, clearTo = new Uint8Array(n2).map(() => (r() < 0.3 ? 5 + 19 * r() : r() < 0.5 ? 255 : 0)), band = () => new Uint8Array(2 * n2).map((_, q, a) => (q % 2 ? a[q - 1] === 255 ? 255 : a[q - 1] + 5 + 9 * r() : r() < 0.2 ? 13 + 9 * r() : 255));
  const s1 = { cellM: CM, i0: -90, j0: -80, w: 180, h: 160 }, n1 = s1.w * s1.h, kinds = new Uint8Array(n1), tops = new Uint8Array(n1), gr = new Uint16Array(n1).fill(65535), trust = new Uint8Array(n1);
  for (let q = 0; q < n1; q++) { const i = s1.i0 + (q % s1.w), j = s1.j0 + ((q / s1.w) | 0); if (i > -40 && i < -30 && j > 10 && j < 40) { kinds[q] = 4; tops[q] = 26; } if (i > -28 && i < -10 && j > 10 && j < 30) { kinds[q] = 5; tops[q] = 9; } if (i > 40 && i < 52 && j > -10 && j < 0) kinds[q] = 6; if (i > -60 && i < 0 && j > -60 && j < 0) { gr[q] = Math.round(100 * (100.4 + 0.03 * i * CM + 0.02 * j * CM + 0.09 - 95)); trust[q] = 2; } }
  const by = 5, bits = new Uint8Array(n2 * by).map(() => (r() < 0.15 ? 255 * r() : 0));
  return { v: 1, cellM: CM, boxes, walk: String(Date.UTC(2026, 11, 20)), at, seen: { ...s2, capDm: 24, notSeen: 255, clearTo: pack(clearTo) }, seenHigh: { ...s2, unitDm: 2, notSeen: 255, bands: pack(band()) }, clearHigh: { ...s2, unitDm: 2, notSeen: 255, bands: pack(band()) },
    structures: { ...s1, unitDm: 1, notSeen: 255, kinds: pack(kinds), tops: pack(tops) }, cover: { ...s1, kinds: pack(kinds), ground: pack(gr), groundNotSeen: 65535, groundTrust: pack(trust), groundFix: { v: 2, zeroM: 95, believed: true } }, skyOpen: { v: 1, ...s2, fromM: 2, layerM: 1, layers: 40, open: pack(bits), openLeaf: pack(bits) } };
}
async function fuse(lidar, plants, fz = F) {
  const g = F.fusedGrid(lidar.meta), o = { inflate };
  return fz.fuseModel(lidar, plants, ORIGIN, { open: plants.seen && await F.openFromSeen(plants.seen, ORIGIN, g, o), openHigh: plants.seenHigh && await F.openHighFromSeen(plants.seenHigh, ORIGIN, g, o), openBare: plants.clearHigh && await F.openHighFromSeen(plants.clearHigh, ORIGIN, g, o), built: plants.structures && await F.structuresFromWalk(plants.structures, ORIGIN, g, o),
    walkGround: plants.cover && await F.walkGroundFromCover(plants.cover, ORIGIN, g, o), sky: plants.skyOpen && await F.skyFromPlants(plants.skyOpen, ORIGIN, g, o), solved: plants.solved && await F.solvedFromPlants(plants.solved, ORIGIN, g, o) });
}
const digest = (m) => { const h = createHash('sha256'); for (const k of ['ground', 'kind', 'top', 'mu', 'muOn', 'walk']) { const a = m.arrays[k]; h.update(Buffer.from(a.buffer, a.byteOffset, a.byteLength)); } return h.digest('hex').slice(0, 24); };

export { lot, walked, fuse, digest, ORIGIN };
if (process.argv[2] === '--digest') { console.log(digest(await fuse(lot(), walked())), digest(await fuse(lot({ seed: 5 }), { ...walked(4), structures: undefined, cover: undefined }))); process.exit(0); }

/** a small record of words that reads well */
const wordsOf = async () => ({ v: 1, w: 1, h: 1, layers: 1, cellM: 2, layerM: 2, e0: 0, n0: 0, zM: 100, sub: [4, 2], at: pack(new Uint8Array([1])), by: pack(new Uint8Array([200])), to: pack(new Uint8Array([200])) });

async function tests() {
  // A RECORD WITHOUT THE WORDS COMES OUT AS BY FUSING 10, TO THE LAST BIT: these are what version 10 itself made of two made-up lots with every part a record may hold (2026-12-24; beside them 40 more lots were set side by side, cell for cell, before 10 was replaced).
  // They change when the fusing is changed for every record, as every version before this one did: then make them again (--digest), and say so
  const L = lot(), P = walked(), TEN = ['0588b185a42f5ebec88a4231', '64884b3c73277b906953db88'], T0 = await import('../scan/tools/tune-score.mjs'), F11 = await T0.patchedFuse({ UNBUILT_BY_LOOK: 0, BUILT_OVER_LIDAR: 0 }), old = await fuse(L, P, F11);
  assert.equal(digest(old), TEN[0]); assert.equal(digest(await fuse(lot({ seed: 5 }), { ...walked(4), structures: undefined, cover: undefined }, F11)), TEN[1]); assert.equal(old.meta.fused.solved, undefined); assert.equal(F11.FUSE_VERSION, 11); assert.equal(F.FUSE_VERSION, 13);
  // (fusing 13, 2026-12-25: a record with no built things comes out as by 11; one with a verdict "not built here" does not)
  assert.equal(digest(await fuse(lot({ seed: 5 }), { ...walked(4), structures: undefined, cover: undefined })), TEN[1]); assert.notEqual(digest(await fuse(L, P)), TEN[0]);
  // ...and words of another version, or torn ones, are no words
  for (const bad of [null, {}, { v: 2, w: 4 }, { v: 1, w: 4, h: 4, layers: 2, cellM: 2, layerM: 2, e0: 0, n0: 0, zM: 100, at: pack(new Uint8Array(1)) }, { ...(await wordsOf()), steps: 0 }]) assert.equal(await F.solvedFromPlants(bad, ORIGIN, F.fusedGrid(L.meta), { inflate }), null);
  assert.equal((await F.solvedFromPlants(await wordsOf(), ORIGIN, F.fusedGrid(L.meta), { inflate })).blocks, 1);
  console.log('plants-solved: a record without the words comes out as by fusing 10: ok');

  // THE ROAD ITSELF, and eight faults planted in the words (scan/tools/plants-solved.mjs --selftest)
  await selftest(false);
  console.log('plants-solved: made into words, into the record and fused, a solve comes out as it was, and planted faults are told: ok');

  // BY HAND: one tree of the lidar's, one bush of the walks', a wall and a roof, on a small lot whose every cell is known
  const { mkdtempSync, rmSync } = await import('node:fs'), { tmpdir } = await import('node:os'), { join } = await import('node:path'), T = await import('../scan/tools/tune-score.mjs'), log = console.log, quiet = async (fn) => { console.log = () => {}; try { return await fn(); } finally { console.log = log; } };
  const w = 24, h = 20, nz = 14, n = w * h, flat = { meta: { v: 1, at: 'x', build: 6, lidar: { name: 'made up' }, grid: { w, h, x0: OX - 12 * CELL, y1: OY + 10 * CELL, cell: CELL, cellY: CELL, lat: ORIGIN[1] }, layers: { z0: 100, dz: 1, nz } }, arrays: { ground: new Float32Array(n).fill(100), kind: new Uint8Array(n), top: new Float32Array(n).fill(NaN), mu: new Float32Array(n * nz), muOn: new Float32Array(n * nz) } };
  const cube = (e, m) => (10 - 1 - Math.floor(m)) * w + Math.floor(e) + 12, set = (e, m, z, v, on, k) => { const c = cube(e, m); flat.arrays.kind[c] = k; flat.arrays.mu[c * nz + z] = v; flat.arrays.muOn[c * nz + z] = on; };
  for (let e = -8; e < -4; e++) for (let m = -4; m < 0; m++) for (let z = 4; z < 10; z++) set(e, m, z, z === 9 ? 3 : 0.2, z === 9 ? 3 : 0.5, 2);      // the tree: 0.2 a metre bare, its top so dense that nothing may thicken it
  for (let e = 4; e < 8; e++) for (let m = -4; m < 0; m++) for (let z = 0; z < 5; z++) set(e, m, z, 4.6, 4.6, 1);
  const boxes = []; for (let i = -14; i < -1; i++) for (let j = 8; j < 21; j++) boxes.push([i, j, 0, 60]); const plain = { v: 1, cellM: CM, boxes, walk: String(Date.UTC(2026, 11, 20)), at: 'a' };
  const f = (e, m, z) => (Math.floor((10 - m) * 2) * 2 * w + Math.floor((e + 12) * 2)) * nz + z, base = await fuse(flat, plain), is = (a, i, v, why) => assert.ok(Math.abs(a[i] - v) < 0.036 * v + 1e-6, `${why}: ${a[i]}, not ${v}`);
  /** words by hand: list of [e, n, z (of any place in the block), whose, by, to], blocks of 2 m from the grid's own corner; put: [e, n, z, cells, mu] */
  const words = (list, put = [], on = { laid: F.layingOf(flat.meta), fuse: F.FUSE_VERSION }) => {
    const W = 12, H = 10, D = 7, N = W * H * D, q = (e, m, z) => (Math.floor((m + 10) / 2) * W + Math.floor((e + 12) / 2)) * D + (z >> 1), bits = (k, l) => { const a = new Uint8Array(Math.ceil(k / 8)); for (const x of l) a[x >> 3] |= 1 << (x & 7); return pack(a); }, tops = { by: 4, to: 4.6, put: 2.3 };
    const t = list.map(([e, m, z, who, by, to]) => [who * N + q(e, m, z), by === 'gone' ? 255 : F.solvedCode(by, 4), F.solvedCode(to, 4.6)]).sort((a, b) => a[0] - b[0]), u = put.map(([e, m, z, cells, v]) => [q(e, m, z), cells, F.solvedCode(v, 2.3)]).sort((a, b) => a[0] - b[0]);
    return { v: 1, cellM: 2, e0: -12, n0: -10, w: W, h: H, zM: 100, layerM: 2, layers: D, sub: [4, 2], steps: 20, tops, at: bits(2 * N, t.map((x) => x[0])), by: pack(Uint8Array.from(t, (x) => x[1])), to: pack(Uint8Array.from(t, (x) => x[2])), putAt: bits(N, u.map((x) => x[0])), putCells: pack(Uint8Array.from(u.flatMap((x) => x[1]))), putMu: pack(Uint8Array.from(u, (x) => x[2])), on };
  };
  { const all = (v) => [-7, -5].flatMap((e) => [-3, -1].flatMap((m) => [4, 6, 8].map((z) => [e, m, z, 0, v, v * 0.2])));
    const m = await fuse(flat, { ...plain, solved: words([...all(20), [5, -3, 1, 0, 0.1, 0.1], [-3, 5, 1, 1, 0.1, 0.1], [-3, 5, 5, 1, 0.1, 0.1], [-1, 5, 5, 0, 0.1, 0.1]], [[0, -5, 7, [255, 0, 0, 0], 0.4], [0, 1, 0, [255, 255, 255, 255], 0.4], [-7, -3, 4, [255, 255, 255, 255], 0.4]]) }), A = m.arrays;
    is(A.mu, f(-6.8, -2.2, 5), 0.8, 'four times and no more'); is(A.muOn, f(-6.8, -2.2, 5), 0.8, 'in leaf never less dense than bare'); is(A.mu, f(-6.8, -2.2, 9), 3, 'denser than the cap already: not thickened'); is(A.muOn, f(-6.8, -2.2, 9), 3, 'nor in leaf');
    is(A.mu, f(5.2, -2.2, 1), 4.6, 'a roof is not touched'); is(A.mu, f(-2.7, 5.2, 1), base.arrays.mu[f(-2.7, 5.2, 1)], 'the walks\' own plant under 6.6 ft is not'); is(A.mu, f(-2.7, 5.2, 5), 0.1 * base.arrays.mu[f(-2.7, 5.2, 5)], 'over it it is'); is(A.muOn, f(-2.7, 5.2, 5), base.arrays.muOn[f(-2.7, 5.2, 5)], 'in leaf as it was');
    is(A.mu, f(-0.7, 5.2, 5), base.arrays.mu[f(-0.7, 5.2, 5)], 'a word on the lidar\'s plant is none on the walks\''); assert.ok(base.arrays.mu[f(-2.7, 5.2, 1)] > 2 && base.arrays.mu[f(-0.7, 5.2, 5)] > 0.1);
    for (const [e, k] of [[0.2, 1], [0.7, 1], [1.2, 1], [1.7, 1]]) for (const z of [6, 7]) is(A.mu, f(e, -5.8, z), k * 0.4, 'plant put where nothing stood: the south row of the block'); is(A.mu, f(0.2, -5.2, 6), 0, 'and nowhere else in it'); is(A.muOn, f(0.2, -5.8, 6), 0.4, 'in leaf no less');
    is(A.mu, f(0.2, 1.2, 0), 0, 'nothing is put under 6.6 ft'); is(A.mu, f(0.2, 1.2, 1), 0, ''); is(A.mu, f(-6.8, -2.2, 4), 0.8, 'nor on what stands');
    assert.equal(A.walk[(Math.floor(15.8 * 2) * 2 * w + Math.floor(12.2 * 2))], 1); assert.equal(A.kind[(Math.floor(15.8 * 2) * 2 * w + Math.floor(12.2 * 2))], 2); assert.equal(A.top[(Math.floor(15.8 * 2) * 2 * w + Math.floor(12.2 * 2))], 8);
    assert.equal(m.meta.fused.solved.put, 8); assert.equal(m.meta.fused.solved.gone, 0); assert.equal(base.meta.fused.added, m.meta.fused.added); }
  { const m = await fuse(flat, { ...plain, solved: words([[-7, -3, 6, 0, 'gone', 0], [-7, -1, 6, 0, 0.3, 0.06], [-5, -1, 8, 0, 0.5, 0.05]]) }), A = m.arrays; is(A.mu, f(-6.8, -2.2, 6), 0, 'gone for good: bare'); is(A.muOn, f(-6.8, -2.2, 6), 0, 'and in leaf'); is(A.mu, f(-6.8, -0.2, 6), 0.06, 'thinned'); is(A.muOn, f(-6.8, -0.2, 6), 0.5, 'in leaf as it was'); is(A.muOn, f(-4.2, -0.2, 9), 3, 'an evergreen thinned bare stands in leaf as it did'); is(A.mu, f(-4.2, -0.2, 9), 1.5, ''); }
  // the same words with the constant turned back: as if there were none, and the version goes back with it
  { const old10 = await T.patchedFuse({ SOLVED_READ: 0 }); assert.equal(old10.FUSE_VERSION, 12); assert.equal(digest(await fuse(flat, { ...plain, solved: words([[-7, -3, 6, 0, 'gone', 0]]) }, old10)), digest(base)); }
  console.log('plants-solved: the scaling, the caps, the copy in leaf, what is not touched, and the way back: ok');

  // THE LIDAR LAID ANEW. A solve asked on one grid: a factor a block. The words are fused on to the same lot as it lies on other grids and by other rules, and set beside the light it should give: the lot drawn with the very same factors
  const dir = mkdtempSync(join(tmpdir(), 'solved-'));
  try {
    const none = { v: 1, cellM: CM, boxes: [[300, 300, 0, 1]], walk: String(Date.UTC(2026, 11, 20)), at: 'a' }, A = lot({ calm: true }), e0 = -30.3, n1 = 26.2, z0 = 99, field = (e, m, z, g = 100.4 + 0.03 * (Math.floor(e - e0) + e0 + 0.5) + 0.02 * (n1 - Math.floor(n1 - m) - 0.5)) => { const c = Math.floor((e - e0) / 2), r = Math.floor((n1 - m) / 2), l = Math.floor((z + g - z0) / 2); return 0.15 + 0.35 * ((c * 5 + r * 3 + l * 7) % 5); };
    const G = { w: 120, h: 104, nz: 20, z0, dz: 1, east: Float32Array.from({ length: 120 }, (_, c) => e0 + 0.25 + c / 2), north: Float32Array.from({ length: 104 }, (_, r) => n1 - 0.25 - r / 2), ground: new Float32Array(120 * 104).fill(100.4) };
    await quiet(async () => { await T.writeGrid(join(dir, 'g'), A, ORIGIN, null, none); await T.writeLight(join(dir, 'l'), { G: await T.readGrid(join(dir, 'g')), plants: none }); }); const { readFileSync } = await import('node:fs'), rd = (x) => { const b = readFileSync(join(dir, 'l', x)); return b.buffer.slice(b.byteOffset, b.byteOffset + b.byteLength); };
    const was = { bare: new Float32Array(rd('light-fused-bare.f32')), leaf: new Float32Array(rd('light-fused-leaf.f32')), kind: new Uint8Array(rd('light-fused-kind.u8')) }, to = (await fuse(lot({ by: field, calm: true }), none)).arrays, info = { ...JSON.parse(readFileSync(join(dir, 'l', 'light.json'), 'utf8')), thin: { knobs: { block: 2, common: 0 }, photos: 9, walks: 2 } };
    const { solved, stats, why } = solvedWords({ G, was, now: { bare: to.mu, leaf: was.leaf, kind: was.kind }, info }); assert.ok(solved, why); assert.ok(stats.lidars > 300 && stats.walks === 0 && solved.on.photos === 9 && solved.on.laid === F.layingOf(A.meta) && HAIR < 0.05);
    /** how far the light along the same 700 lines in the air is by one model from another's, each on its own grid: middle, 95 in 100, mean, points */
    const eye = (m) => { const g = m.meta.grid, { z0: z, nz: k } = m.meta.layers, x0 = (g.x0 - OX) * K, y1 = (g.y1 - OY) * K, mu = m.arrays.mu; return (e, y, q, u) => { let t = 0; for (let s = 0; s < 40; s += 0.05) { const c = Math.floor((e + u[0] * s - x0) * 2), j = Math.floor((y1 - y - u[1] * s) * 2), l = Math.floor(q + u[2] * s - z); if (c >= 0 && j >= 0 && c < g.w && j < g.h && l >= 0 && l < k) t += mu[(j * g.w + c) * k + l] * 0.05; } return Math.exp(-t); }; };
    const apart = (a, b, seed = 3) => { const r = rng(seed), d = [], A_ = eye(a), B_ = eye(b); while (d.length < 700) { const e = -22 + 44 * r(), y = -18 + 36 * r(), el = 0.45 + r() * 1.1, az = 6.283 * r(), u = [Math.cos(el) * Math.sin(az), Math.cos(el) * Math.cos(az), Math.sin(el)], q = 100.4 + 0.03 * e + 0.02 * y + 1.4, x = A_(e, y, q, u), z = B_(e, y, q, u); if (x < 0.03 || (x > 0.98 && z > 0.98)) continue; d.push(100 * Math.abs(x - z)); } d.sort((p, q) => p - q); return [d[350], d[665], d.reduce((p, q) => p + q, 0) / 700]; };
    /* carried on to that other grid (a calm lot, for a roof's edge or a wild crown moved by half a cube moves a line more than any solve does); beside it what the change of grid alone does to the same lines (nothing solved, on both), and what the solve does to them */
    const first = await fuse(A, none), truth = await fuse(lot({ by: field, calm: true }), none), did = apart(first, truth);
    const told = async (nm, opts) => { const L2 = lot({ ...opts, calm: true }), got = await fuse(L2, { ...none, solved }), bare = await fuse(L2, none), a = apart(truth, got), b = apart(first, bare), c = apart(truth, bare); assert.ok(a[2] < 1.2 * b[2] + 0.4 && a[2] < 0.85 * c[2] && got.meta.fused.solved, `${nm}: off by ${a.map((v) => v.toFixed(2))}, the grid alone ${b.map((v) => v.toFixed(2))}, without the words ${c.map((v) => v.toFixed(2))}`); return [nm, a, b, c]; };
    const rows = [await told('the very same grid', {}), await told('one that begins elsewhere, by whole cubes', { e0: e0 - 3, n1: n1 + 5, w: 68, h: 60, z0: 97, nz: 22 }), await told('one half a cube off', { e0: e0 + 0.5, n1: n1 - 0.5, w: 59, h: 51 }), await told('one a third of a cube off, by another build', { e0: e0 + 0.33, n1: n1 - 0.71, w: 59, h: 51, build: 7 })];
    // ...AND THE LIDAR'S OWN NUMBER CHANGED under it (a better estimate of small counts): what a block stops is what the photos said, whatever it is made of now
    const better = (e, m, z) => 0.5 + 0.9 * Math.abs(Math.sin(3 * Math.floor(e) + 2 * Math.floor(m) + Math.floor(z))), L7 = lot({ by: better, build: 7, calm: true }), got = await fuse(L7, { ...none, solved }), sums = (a) => { const o = new Map(); a.forEach((v, i) => { if (v > 0 && was.kind[i] === 1) { const c = (i / 20) | 0, k = `${((c / 120) | 0) >> 2},${(c % 120) >> 2},${(i % 20) >> 1}`; o.set(k, (o.get(k) || 0) + v); } }); return o; };
    const due = sums(to.mu), had = sums(was.bare), have = sums(got.arrays.mu), L7a = (await fuse(L7, none)).arrays.mu, before = sums(L7a); let near = 0, all = 0, off = 0; for (const [k, v] of due) { if (Math.abs(v / had.get(k) - 1) <= HAIR || v / before.get(k) > 3.9 || !(v / 32 > 0.002)) continue; all++; if (Math.abs(have.get(k) / v - 1) < 0.03) near++; if (Math.abs(before.get(k) * (v / had.get(k)) / v - 1) > 0.1) off++; }
    assert.equal(got.meta.fused.solved.laid, 'anew since'); assert.ok(all > 300 && near > 0.97 * all && off > 0.3 * all, `${near} of ${all} blocks stop what the photos said; a factor alone would miss ${off}`);
    // ...laid in half the cells, each twice as dense
    { const half = (e, m) => ((Math.floor(e) + Math.floor(m)) % 2 ? 2 : 0), H = lot({ by: half, build: 7, calm: true }); for (let i = 0; i < H.arrays.mu.length; i++) if (!(H.arrays.mu[i] > 0) && H.arrays.kind[(i / 20) | 0] !== 1) H.arrays.mu[i] = 0; const a = sums((await fuse(H, { ...none, solved })).arrays.mu); let ok = 0, m = 0; for (const [k, v] of due) if (Math.abs(v / had.get(k) - 1) > HAIR && a.get(k) && v / had.get(k) < 1.7 && had.get(k) > 6) { m++; if (Math.abs(a.get(k) / v - 1) < 0.35) ok++; } assert.ok(m > 60 && ok > 0.8 * m, `laid in half the cells: ${ok} of ${m} stop what the photos said`); }
    // SOMEBODY'S ERASER: the same lidar less a part of its crowns, half a block deep in places. What is left keeps its factor, and is not made to answer for what is gone
    { const gone = (e, m) => Math.floor(e + 30.3) % 3 === 1, E = lot({ skip: gone, calm: true }), a = (await fuse(E, { ...none, solved })), full = (await fuse(A, { ...none, solved })).arrays.mu, b = (await fuse(E, none)).arrays.mu; let n2 = 0; a.arrays.mu.forEach((v, i) => { if (b[i] > 0) { n2++; assert.ok(Math.abs(v - full[i]) < 1e-6, 'what is left of an erased crown is changed by the erasing'); } else assert.equal(v, 0, 'what was erased comes back'); }); assert.ok(n2 > 5000 && a.meta.fused.solved.laid === 'as it was asked'); }
    console.log(`plants-solved: the solve moves a line by ${did[2].toFixed(1)} points; carried on to ${rows.map(([nm, a, b, c]) => `${nm} it is off by ${a[2].toFixed(1)} (the grid alone makes ${b[2].toFixed(1)}, without the words it would be ${c[2].toFixed(1)})`).join('; ')}; with another number under it ${near} of ${all} blocks stop what the photos said; an eraser's work stays: ok`);
  } finally { rmSync(dir, { recursive: true, force: true }); }

  // THE WALKS' PLANTS EDITED AFTERWARDS: boxes taken out of the record do not come back, and what is left of a bush keeps its factor
  { const solved = words([[-3, 3, 5, 1, 0.5, 0.05], [-3, 5, 5, 1, 0.5, 0.05]]), cut = { ...plain, boxes: boxes.filter(([i]) => i < -8), solved }, a = (await fuse(flat, cut)).arrays.mu, b = (await fuse(flat, { ...cut, solved: undefined })).arrays.mu, c = (await fuse(flat, { ...plain, solved })).arrays.mu; let n2 = 0; a.forEach((v, i) => { if (!(b[i] > 0)) assert.equal(v, 0, 'an edited square comes back'); else if (Math.abs(b[i] - base.arrays.mu[i]) < 1e-9 && v !== b[i]) { n2++; assert.ok(Math.abs(v - c[i]) < 1e-6); } }); assert.ok(n2 > 40, `${n2}`);
    const G = { w: 48, h: 40, nz, z0: 100, dz: 1, east: Float32Array.from({ length: 48 }, (_, q) => -11.75 + q / 2), north: Float32Array.from({ length: 40 }, (_, q) => 9.75 - q / 2), ground: new Float32Array(1920).fill(100) }, was = { bare: new Float32Array(1920 * nz), leaf: new Float32Array(1920 * nz), kind: new Uint8Array(1920 * nz) }, bare = Float32Array.from(was.bare), info = { thin: { knobs: { block: 2, common: 0 } } };
    for (const [x, y] of [[0.25, 0.25], [4.25, 4.25]]) bare[(Math.floor((10 - y) * 2) * 48 + Math.floor((x + 12) * 2)) * nz + 6] = 0.3; const s = solvedWords({ G, was, now: { bare, leaf: bare, kind: was.kind }, info, erased: new Set(['13,13']) }); assert.deepEqual([s.stats.put, s.stats.erased], [1, 1], 'plant put on a square the owner erased'); assert.deepEqual([...un(s.solved.putCells)].reduce((q, v) => q + v.toString(2).replace(/0/g, '').length, 0), 1); }
  console.log('plants-solved: a map whose plants are edited afterwards: ok');

  // LAID THE SAME WAY, OR NOT: another corner, the same laying; another rule, flight or place on the photo, another one (then what a block stops in all holds, not its factor: the crowns stand elsewhere in the blocks)
  { const a = (o = {}, g = {}) => F.layingOf({ build: 6, layers: { dz: 1, z0: 99 }, grid: { cell: CELL, lat: ORIGIN[1], x0: 0, y1: 0, ...g }, lidar: { name: 'f', shift: [1.5 / K, -0.4 / K], ...o } }), it = a();
    assert.equal(a({}, { x0: 77.3, y1: 5 }), it); assert.equal(a({ shift: [1.501 / K, -0.4 / K] }), it); assert.notEqual(a({ shift: [2.5 / K, -0.4 / K] }), it); assert.notEqual(a({ name: 'g' }), it); assert.equal(a({ shift: [0, -0.001] }), a({ shift: [0, 0] })); assert.ok(!/NaN|undefined/.test(F.layingOf(undefined) + F.layingOf({}))); }
  // WHAT IS LOW IS TOLD FROM THE GROUND THE FUSED MODEL STANDS ON: a walks' cell 8 ft over the lidar's ground and 5 over the walks' own gets no word, for the fusing would not follow it; its neighbour, whose ground is the lidar's, does
  { const G = { w: 8, h: 4, nz: 4, z0: 100, dz: 1, east: Float32Array.from({ length: 8 }, (_, q) => q / 2), north: Float32Array.from({ length: 4 }, (_, q) => 5 - q / 2), ground: new Float32Array(32).fill(100) }, was = { bare: new Float32Array(128), leaf: new Float32Array(128), kind: new Uint8Array(128) }, bare = new Float32Array(128), info = { thin: { knobs: { block: 2, common: 0 } } };
    for (const c of [1, 5]) { const i = c * 4 + 2; was.bare[i] = was.leaf[i] = 1; was.kind[i] = 2; bare[i] = 0.5; } const now = { bare, leaf: was.leaf, kind: was.kind }, own = G.ground.slice(); for (let r = 0; r < 4; r++) own.fill(101, r * 8, r * 8 + 4);
    assert.equal(solvedWords({ G, was, now, info }).stats.walks, 2); assert.equal(solvedWords({ G, was: { ...was, ground: own }, now, info }).stats.walks, 1); }
  // AND THE MAP'S UPDATE SOLVES AS THE RECORD CAN HOLD IT: the walks' own low plant left standing (tune_thin.py --still), what no photo saw left alone, what is gone gone in leaf
  { const { readFileSync } = await import('node:fs'), fit = /tune_thin\.py fit [^|]*?&&/.exec(readFileSync(new URL('../.github/workflows/scan-after-walk.yml', import.meta.url), 'utf8'))?.[0] || ''; for (const k of ['--add 1', '--block 2', '--common 0', '--still 1']) assert.ok(fit.includes(k), `the update solves without ${k}`); assert.ok(!fit.includes('--leaf 1'), 'June is not to be changed by photos of bare trees (TWIN-TUNING 6.52)'); }
  console.log('plants-solved: laid the same way or not, what is low by which ground, and how the update solves: ok');

  // INTO THE RECORD, AND WHO HANDS IT ON: the words go in last and only when all fits; the page that makes the fused file, the shade page, the server's rebuild and the bench all read them
  { const doc = { v: 1, boxes: [[0, 0, 10, 20]], walk: '7', at: 'old' }, cover = { cellM: CM, i0: 0, j0: 0, w: 1, h: 1, kinds: 'AAAA' }, st = { kinds: 'S' }, sv = { v: 1, at: 'B'.repeat(500) }, bare = withBuiltAndCover(doc, st, cover, 'now'), a = withBuiltAndCover(doc, st, cover, 'now', Infinity, sv), size = (d) => Buffer.byteLength(JSON.stringify(d));
    assert.ok(a.withSolved && a.doc.solved === sv && a.withCover && a.doc.at === 'now'); const b = withBuiltAndCover(doc, st, cover, 'now', size(bare.doc) + 100, sv); assert.deepEqual(b.doc, bare.doc, 'too large with the words: the map as it is without them'); assert.ok(b.withSolved === false && /NOT put/.test(b.why)); assert.equal(withBuiltAndCover({ ...doc, solved: sv }, st, cover, 'now').doc.solved, sv, 'walls put in anew: the words it had stay'); assert.equal(bare.withSolved, undefined); }
  { const { readFileSync } = await import('node:fs'); for (const p of ['public/shade.js', 'public/shade/rebuild.js', 'scan/lib/fuse-walk.js', 'scan/tools/tune-score.mjs', 'scan/tools/fuse-check.mjs']) { const s = readFileSync(new URL(`../${p}`, import.meta.url), 'utf8'); assert.ok(/solvedFromPlants\(plants\.solved/.test(s), `${p} does not hand the words to the fusing`); }
    const solved = words([[-7, -3, 6, 0, 0.3, 0.06]]), { packModel, unpackModel, loadModel } = await import('../public/lib/lidar-model.js'), { modelFiles } = await import('../public/shade/model-out.js'), bytes = new Uint8Array(await packModel(flat.meta, flat.arrays)); let kept = null;
    const fetchFn = async (u, i = {}) => { if (i.method === 'PUT') { kept = new Uint8Array(i.body); return new Response('{}'); } if (/file=fused/.test(u)) return new Response(null, { status: 404 }); return new Response(i.method === 'HEAD' ? null : bytes, { headers: { 'X-Model-At': 'L' } }); };
    const r = await fuseWalk({ fetchFn, map: 'm', plants: { ...plain, solved }, origin: ORIGIN, F, loadModel, modelFiles }); assert.ok(r.made && r.madeFrom.endsWith(`|${F.FUSE_VERSION}`)); const m = await unpackModel(kept.buffer); is(m.arrays.mu, f(-6.8, -2.2, 6), 0.06, 'the scan page\'s fused file'); assert.ok(m.meta.fused.solved.thinner > 0); }
  console.log('plants-solved: into the record, and on by every page that fuses: ok');
}

if (process.argv[1] && process.argv[1].endsWith('plants-solved.test.js')) await tests();
