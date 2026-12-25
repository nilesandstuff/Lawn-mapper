/**
 * WHAT THE WALKS' OWN WALLS AND DECKS SAY, COLUMN BY COLUMN, LAID BESIDE A MAP'S LIGHT, for tune_walls.py to ask the photos about (core session, 2026-12-24; docs/TWIN-TUNING.md 6.58). The bench only: nothing live reads it.
 *
 *   node scan/tools/tune-walls.mjs <grid dir> <light dir>=<plants record, or run folder> [<light dir>=<..> ..] [--set NAME=number,..] [--roofs out]
 *   node scan/tools/tune-walls.mjs --selftest
 *
 * The light files hold what a cell stops and not why: of a cell that stops half as much as a wall they cannot say whether the wall covers half of the column or ends half way up the cell. The record's foot squares can. Into each light dir (tune-score.mjs light):
 *   light-walls.f32        eight numbers a fused half-metre column (row by row as the grid's, noughts where the fusing put no wall and no deck):
 *                          0 the share of it that solid squares cover, 1 the tallest of their tops (metres over the ground; what fuse.js fills it to), 2 the middle one by area,
 *                          3, 4, 5 the same of open squares (a deck: its walking surface), 6 the share of the solid that the cover calls A ROOF OVER OPEN AIR (surfaces.py's kind 7: a porch's roof seen from below, handed on as solid),
 *                          7 the share of the solid that lies 2 ft and more from the nearest square that is not solid: the inside of something, seen by nobody and mostly filled by surfaces.py (its fill is not written down square by square)
 *   light-walls-base.f32   the bare light of every fused cell with the walks' walls and decks left out and all else as it was fused (their word "the lidar's building is not here" is kept)
 * --roofs out (2026-12-25; off as this file was): the walls the walks put ON A ROOF OF THE LIDAR'S are handed on too, by themselves, and counted. The fusing drops them unasked, and so did this file: nothing told how many there are.
 *   light-walls-roofed.f32 the same eight numbers, of those columns alone (nought everywhere else)
 * --set: the fusing's numbers the light dir was made with (tune-score.mjs light --set). Said, when what is fused here is not what the light dir holds.
 * Prints counts, shares and feet only.
 */
import { readFileSync, writeFileSync } from 'node:fs';
import { join } from 'node:path';
import { pathToFileURL } from 'node:url';
import { inflateSync } from 'node:zlib';
import { toMerc } from '../../public/shade/ept.js';
import { fromLocal, fusedGrid } from '../../public/shade/fuse.js';
import { readGrid, readPlants, patchedFuse, sidesOf, fuseAs } from './tune-score.mjs';

const FT = 3.28084, IN_M = 0.6, FIELDS = 8, num = (v) => Math.round(v).toLocaleString('en-US');
const un = (s) => new Uint8Array(inflateSync(Buffer.from(s, 'base64')));

/** The squares' own words -> Float32Array (columns x FIELDS). `at`: fuse.js structuresFromWalk of the same record, which the shares and the tallest tops must repeat. */
export function wallsOf(plants, origin, grid, at) {
  const st = plants.structures, out = new Float32Array(grid.w * grid.h * FIELDS); if (!st?.kinds || !st?.tops) return out;
  const K = un(st.kinds), T = un(st.tops), cm = st.cellM || 0.3048, unit = (st.unitDm ?? 1) / 10, cy = grid.cellY || grid.cell, area = grid.cell * cy, reach = Math.max(1, Math.round(IN_M / cm)), cv = plants.cover?.kinds && plants.cover.w > 0 ? { ...plants.cover, K: un(plants.cover.kinds) } : null, hold = new Map();
  const solid = (c, r) => c >= 0 && r >= 0 && c < st.w && r < st.h && K[r * st.w + c] === 4;
  const roofed = (c, r) => { if (!cv) return false; const x = Math.floor(((st.i0 + c + 0.5) * cm) / cv.cellM) - cv.i0, y = Math.floor(((st.j0 + r + 0.5) * cm) / cv.cellM) - cv.j0; return x >= 0 && y >= 0 && x < cv.w && y < cv.h && cv.K[y * cv.w + x] === 7; };
  const inside = (c, r) => { for (let y = -reach; y <= reach; y++) for (let x = -reach; x <= reach; x++) if (x * x + y * y <= reach * reach && !solid(c + x, r + y)) return false; return true; };
  for (let r = 0; r < st.h; r++) for (let c = 0; c < st.w; c++) {
    const k = K[r * st.w + c], t = T[r * st.w + c] * unit; if (!((k === 4 || k === 5) && t > 0)) continue;
    const [x0, y0] = toMerc(fromLocal(origin, [(st.i0 + c) * cm, (st.j0 + r) * cm])), [x1, y1] = toMerc(fromLocal(origin, [(st.i0 + c + 1) * cm, (st.j0 + r + 1) * cm])), over = k === 4 && roofed(c, r), deep = k === 4 && inside(c, r);
    for (let R = Math.max(0, Math.floor((grid.y1 - y1) / cy)); R <= Math.min(grid.h - 1, Math.floor((grid.y1 - y0) / cy)); R++) for (let C = Math.max(0, Math.floor((x0 - grid.x0) / grid.cell)); C <= Math.min(grid.w - 1, Math.floor((x1 - grid.x0) / grid.cell)); C++) {
      const ox = Math.min(x1, grid.x0 + (C + 1) * grid.cell) - Math.max(x0, grid.x0 + C * grid.cell), oy = Math.min(y1, grid.y1 - R * cy) - Math.max(y0, grid.y1 - (R + 1) * cy); if (!(ox > 0 && oy > 0)) continue;
      const f = R * grid.w + C, key = f * 2 + (k === 5); let a = hold.get(key); if (!a) hold.set(key, (a = [])); a.push([t, (ox * oy) / area, over, deep]);
    }
  }
  for (const [key, a] of hold) {
    const f = key >> 1, o = f * FIELDS + (key & 1 ? 3 : 0); a.sort((x, y) => x[0] - y[0]); const all = a.reduce((s, x) => s + x[1], 0); let s = 0, mid = a[a.length - 1][0]; for (const x of a) { s += x[1]; if (s >= all / 2 - 1e-9) { mid = x[0]; break; } }
    out[o] = Math.min(1, all); out[o + 1] = a[a.length - 1][0]; out[o + 2] = mid; if (!(key & 1)) { out[f * FIELDS + 6] = a.reduce((q, x) => q + (x[2] ? x[1] : 0), 0) / all; out[f * FIELDS + 7] = a.reduce((q, x) => q + (x[3] ? x[1] : 0), 0) / all; }
  }
  if (at) for (let f = 0; f < grid.w * grid.h; f++) if (Math.abs(out[f * FIELDS] - at.solid[f]) > 1e-4 || Math.abs(out[f * FIELDS + 1] - at.solidTop[f]) > 1e-4 || Math.abs(out[f * FIELDS + 3] - at.open[f]) > 1e-4 || Math.abs(out[f * FIELDS + 4] - at.openTop[f]) > 1e-4) throw new Error('the squares are not laid as fuse.js lays them');
  return out;
}

/** One map: its fields and its light without them -> { walls, base, mu, walk } */
export async function wallsAndBase(G, plants, set = {}) {
  const origin = Array.isArray(plants.origin) && plants.origin.length === 2 && plants.origin.every(Number.isFinite) ? plants.origin : G.origin, grid = fusedGrid(G.lidar.meta), F = await patchedFuse(set), F0 = await patchedFuse({ ...set, DECK_STOP: 0 }), sides = await sidesOf(plants, origin, grid);
  const all = fuseAs('all', G.lidar, plants, origin, sides, F, F), walls = wallsOf(plants, origin, grid, sides.built), bare = sides.built ? { ...sides, built: { ...sides.built, solid: new Float32Array(sides.built.solid.length) } } : sides, none = fuseAs('all', G.lidar, plants, origin, bare, F0, F0);
  const roofed = new Float32Array(walls.length), over = [];      // (the walls that are dropped for want of the lidar's leave: kept beside; over: how far each stands over what the map has there, m)
  for (let f = 0; f < grid.w * grid.h; f++) {
    const k = all.arrays.walk[f], o = f * FIELDS; if (k === 4 || k === 5) continue;
    if ((all.arrays.kind[f] === 1 || all.arrays.kind[f] === 4) && walls[o] > 0) {      // (4: a low structure of the lidar's, a shed; the fusing drops a wall there just the same)
      roofed.set(walls.subarray(o, o + FIELDS), o); const t = all.arrays.top[f]; if (Number.isFinite(t)) over.push(walls[o + 1] - t); }
    walls.fill(0, o, o + FIELDS);                                 // (a wall on a roof of the lidar's changes nothing: fuse.js)
  }
  return { walls, base: none.arrays.mu, mu: all.arrays.mu, walk: all.arrays.walk, roofed, over };
}

async function main(a) {
  const set = {}, i = a.indexOf('--set'); if (i >= 0) for (const x of a.splice(i, 2)[1].split(',').filter(Boolean)) { const [k, v] = x.split('='); set[k.toUpperCase()] = v; }
  let out = false; const ro = a.indexOf('--roofs'); if (ro >= 0) { const w = a.splice(ro, 2)[1]; if (w !== 'out' && w !== 'no') throw new Error('--roofs out'); out = w === 'out'; }
  const [dir, ...pairs] = a; if (!dir || !pairs.length || pairs.some((p) => !p.includes('='))) throw new Error('<grid dir> <light dir>=<plants record or run folder> [..] [--set NAME=number,..]');
  const G = await readGrid(dir), put = (d, name, v) => writeFileSync(join(d, name), Buffer.from(v.buffer, v.byteOffset, v.byteLength));
  for (const p of pairs) {
    const d = p.slice(0, p.indexOf('=')), { walls, base, mu, roofed, over } = await wallsAndBase(G, readPlants(p.slice(p.indexOf('=') + 1)), set), b = readFileSync(join(d, 'light-fused-bare.f32')), was = new Float32Array(b.buffer.slice(b.byteOffset, b.byteOffset + b.byteLength)); if (was.length !== mu.length) throw new Error('the light dir is of another grid');
    let n = 0, rim = 0, roof = 0, deep = 0, deck = 0, step = 0, cells = 0, off = 0; const tops = []; for (let f = 0; f < walls.length; f += FIELDS) { const [s, t, m, o, , , r, q] = walls.subarray(f, f + FIELDS); if (o > 0) deck++; if (!(s > 0)) continue; n++; tops.push(t * FT); if (s < 0.5) rim++; if (r >= 0.5) roof++; if (q >= 0.5) deep++; if ((t - m) * FT > 1) step++; }
    for (let j = 0; j < mu.length; j++) if (mu[j] !== base[j]) { cells++; if (Math.abs(was[j] - mu[j]) > 0.05 * mu[j] + 1e-3) off++; }
    tops.sort((x, y) => x - y); const at = (q) => (tops.length ? tops[Math.floor(q * (tops.length - 1))].toFixed(0) : '-'), pc = (x) => `${((100 * x) / Math.max(1, n)).toFixed(0)}%`;
    put(d, 'light-walls.f32', walls); put(d, 'light-walls-base.f32', base);
    console.log(`THE WALKS' WALLS AND DECKS: ${num(n)} half-metre columns of wall (tops ${at(0.1)} / ${at(0.5)} / ${at(0.9)} ft, 10 / 50 / 90%), ${num(deck)} of deck; of the wall's ${pc(rim)} are covered by less than half, ${pc(roof)} called a roof over open air, ${pc(deep)} 2 ft and more inside of something, ${pc(step)} hold a square a foot and more taller than their middle one; ${num(cells)} cells changed by them.`);
    if (off > 0.02 * cells) console.log(`  MIND: ${num(off)} of these cells (${((100 * off) / Math.max(1, cells)).toFixed(0)}%) are not as the light dir has them: another record, or numbers of the fusing not given (--set).`);
    if (out) {
      put(d, 'light-walls-roofed.f32', roofed); over.sort((x, y) => x - y); let m = 0; for (let f = 0; f < roofed.length; f += FIELDS) if (roofed[f] > 0) m++; const q = (v) => (over.length ? (over[Math.floor(v * (over.length - 1))] * FT).toFixed(1) : '-'), share = (g) => ((100 * over.filter(g).length) / Math.max(1, over.length)).toFixed(0);
      console.log(`  AND ON THE LIDAR'S ROOFS, where the fusing drops them: ${num(m)} half-metre columns of the walks' own wall (beside the ${num(n)} that are laid); they stand ${q(0.1)} / ${q(0.5)} / ${q(0.9)} ft over the roof the map has there (10 / 50 / 90%; less than nothing: under it), ${share((v) => v * FT > 1.5)}% more than a foot and a half over it, ${share((v) => v * FT < -1.5)}% as much under it.`);
    }
  }
}

async function selftest() {
  const assert = (await import('node:assert/strict')).default, { deflateSync } = await import('node:zlib'), { mercScale } = await import('../../public/shade/ept.js'), { SOLID_MU } = await import('../../public/shade/canopy.js');
  const W = 30, H = 24, nz = 8, cell = 1 / mercScale(41), origin = [-1, 41], [ox, oy] = toMerc(origin), n = W * H, cm = 0.3048, z0 = 99.4, u8 = (a) => deflateSync(Buffer.from(a)).toString('base64');
  const lidar = { meta: { v: 1, at: 'x', grid: { w: W, h: H, x0: ox - (W / 2) * cell, y1: oy + (H / 2) * cell, cell, cellY: cell, lat: 41 }, layers: { z0, dz: 1, nz }, fences: [] }, arrays: { ground: new Float32Array(n).fill(100), kind: new Uint8Array(n), top: new Float32Array(n).fill(NaN), mu: new Float32Array(n * nz), muOn: new Float32Array(n * nz) } };
  for (let k = 0; k < n; k++) if (k % W < 4) { lidar.arrays.kind[k] = ((k / W) | 0) % 2 ? 1 : 4; for (let l = 0; l < 5; l++) lidar.arrays.mu[k * nz + l] = lidar.arrays.muOn[k * nz + l] = SOLID_MU; }
  const w = 90, h = 70, i0 = -45, j0 = -35, K = new Uint8Array(w * h), T = new Uint8Array(w * h), C = new Uint8Array(w * h), sq = (c, r, k, t, cov = 0) => { const q = (r - j0) * w + c - i0; K[q] = k; T[q] = t; C[q] = cov; };
  for (let c = -10; c < 0; c++) for (let r = -8; r < 2; r++) sq(c, r, 4, c === -10 && r === 0 ? 45 : 22, 4); for (let c = 6; c < 12; c++) for (let r = 0; r < 5; r++) sq(c, r, 4, 27, 7); for (let c = 6; c < 12; c++) for (let r = -9; r < -4; r++) sq(c, r, 5, 9, 5); for (let r = 0; r < 6; r++) sq(-42, r, 4, 30, 4);
  const plants = { v: 1, cellM: cm, boxes: [], walk: '1796083200000', structures: { cellM: cm, i0, j0, w, h, unitDm: 1, notSeen: 255, kinds: u8(K), tops: u8(T) }, cover: { cellM: cm, i0, j0, w, h, kinds: u8(C) } }, G = { lidar, origin, w: 2 * W, h: 2 * H, nz }, { walls, base, mu, walk, roofed, over } = await wallsAndBase(G, plants);
  const at = (e, nn) => { const f = Math.floor((H / 2 - nn) * 2) * 2 * W + Math.floor((e + W / 2) * 2); return [f, walls.subarray(f * FIELDS, (f + 1) * FIELDS)]; };
  const [a, A] = at(-1.6, -0.8), [, B] = at(-2.9, 0.1), [, P] = at(2.6, 0.8), [d, D] = at(2.6, -2.1), [r] = at(-12.8, 0.8);
  assert.ok(A[0] > 0.99 && Math.abs(A[1] - 2.2) < 1e-5 && A[6] === 0 && A[7] > 0.99, `a shed's inside: ${A}`); assert.ok(B[0] > 0.99 && Math.abs(B[1] - 4.5) < 1e-5 && Math.abs(B[2] - 2.2) < 1e-5, `a corner with one tall square: ${B}`); assert.ok(P[0] > 0.99 && P[6] > 0.99, `a porch's roof: ${P}`); assert.ok(D[0] === 0 && D[3] > 0.99 && Math.abs(D[4] - 0.9) < 1e-5, `a deck: ${D}`);
  assert.ok(walk[r] !== 4 && walls[r * FIELDS] === 0, 'a wall on a roof of the lidar\'s is no wall of the walks\''); { const kinds = new Set(); let on = 0; for (let f = 0; f < 4 * n; f++) if (roofed[f * FIELDS] > 0) { on++; assert.equal(walk[f], 0); kinds.add(lidar.arrays.kind[(((f / (2 * W)) | 0) >> 1) * W + ((f % (2 * W)) >> 1)]); } assert.ok(kinds.has(1) && kinds.has(4) && on >= 4 && over.length === on && roofed[r * FIELDS] > 0.3 && Math.abs(roofed[r * FIELDS + 1] - 3) < 1e-5 && over.every((v) => Math.abs(v + 1.4) < 1e-5), `and is handed on by itself, so far under the roof: ${on}, ${over}`); } assert.ok(mu[a * nz + 1] > 4.6 && base[a * nz + 1] === 0 && mu[d * nz + 1] > 2.9 && base[d * nz + 1] === 0 && base[r * nz + 1] > 4.6, 'what stands without them');
  /* the light by the fields alone is the light fused (fuse.js 5) */
  let worst = 0; for (let f = 0; f < 4 * n; f++) { const q = walls.subarray(f * FIELDS, (f + 1) * FIELDS); for (let l = 0; l < nz; l++) { const z = z0 + l, s = q[0] * Math.max(0, Math.min(z + 1, 100 + q[1]) - Math.max(z, 100)), v = Math.min(SOLID_MU, s * SOLID_MU + (1 - s) * base[f * nz + l]) + (q[3] > 0 && l === Math.floor(100 + q[4] - 0.01 - z0) ? q[3] * -Math.log(0.05) : 0); worst = Math.max(worst, Math.abs(Math.min(SOLID_MU, v) - mu[f * nz + l])); } }
  assert.ok(worst < 1e-4, `the light by the fields: ${worst}`); console.log('tune-walls: ok');
}
if (process.argv[1] && import.meta.url === pathToFileURL(process.argv[1]).href) (process.argv[2] === '--selftest' ? selftest() : main(process.argv.slice(2))).catch((e) => { console.error(e instanceof SyntaxError ? 'a file that should be json is not' : e.message || e); process.exit(1); });
