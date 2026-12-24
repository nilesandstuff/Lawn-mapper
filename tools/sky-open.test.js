// THE AIR THE WALKS' PHOTOS SEE STRAIGHT THROUGH TO THE SKY (scan/tools/sky_open.py layer; docs/TWIN-TUNING.md 6.29): the walks' plants cut by it (plants-pool.mjs shaveBoxes)
// and the lidar's crowns and the walks' plants shaved by it in the fusing (public/shade/fuse.js skyFromPlants). Core session, 2026-12-23.
import assert from 'node:assert/strict';
import { deflateSync, inflateSync } from 'node:zlib';
import { mercScale, toMerc } from '../public/shade/ept.js';
import { fromLocal } from '../public/shade/fuse.js';
import { fusedGrid, fuseModel, PLANT_BARE_MU, PLANT_LEAF_MU, PLANT_MU, skyFromPlants } from '../public/shade/fuse.js';
import { shaveBoxes } from '../scan/tools/plants-pool.mjs';

const SQ = 0.6096, W = 40, H = 40, LAYERS = 40, by = 5;
const layer = (open, leaf = open) => { const bits = (fn) => { const a = new Uint8Array(W * H * by); for (let r = 0; r < H; r++) for (let c = 0; c < W; c++) for (let l = 0; l < LAYERS; l++) if (fn(c, r, l)) a[(r * W + c) * by + (l >> 3)] |= 1 << (l & 7); return deflateSync(Buffer.from(a)).toString('base64'); };
  return { v: 1, cellM: SQ, i0: -20, j0: -20, w: W, h: H, fromM: 2, layerM: 1, layers: LAYERS, open: bits(open), openLeaf: bits(leaf) }; };

// the pool: a box 3 to 9 m up on foot square (0, 0); the sky seen through its square (20, 20) from 5 to 7 m (layers 3 and 4)
{ const sky = layer((c, r, l) => c === 20 && r === 20 && (l === 3 || l === 4)), S = (b) => shaveBoxes(b, sky);
  const a = S([[0, 0, 30, 90], [5, 0, 30, 90], [1, 1, 52, 68], [0, 1, 48, 90]]);
  assert.deepEqual(a.boxes, [[0, 0, 30, 50], [0, 0, 70, 90], [5, 0, 30, 90], [0, 1, 70, 90]], 'cut in two; another square left; one wholly in it gone; a sliver under a foot goes with the cut');
  assert.equal(a.cut, 3); assert.equal(a.gone, 1);
  assert.deepEqual(S([[0, 0, 0, 15], [300, 0, 30, 90]]).boxes, [[0, 0, 0, 15], [300, 0, 30, 90]], 'under the layers, and off the grid: left');
  assert.deepEqual(shaveBoxes([[0, 0, 30, 90]], null).boxes, [[0, 0, 30, 90]]); }

// the fusing: a lidar crown 4 to 12 m up over the whole of a small lot, a roof beside it; the sky seen through on the east half, 6 to 9 m
{ const origin = [-80, 40], w = 16, h = 16, nz = 16, dz = 1, z0 = 100, cell = 1 / mercScale(origin[1]), [ox, oy] = toMerc(origin), n = w * h;
  const kind = new Uint8Array(n), top = new Float32Array(n), ground = new Float32Array(n).fill(100), mu = new Float32Array(n * nz), muOn = new Float32Array(n * nz);
  for (let r = 0; r < h; r++) for (let c = 0; c < w; c++) { const i = r * w + c, roof = c >= 13; kind[i] = roof ? 1 : 2; top[i] = roof ? 110 : 112; for (let l = roof ? 0 : 4; l < (roof ? 10 : 12); l++) { mu[i * nz + l] = roof ? 4.6 : 0.4; muOn[i * nz + l] = roof ? 4.6 : 0.9; } }
  const lidar = { meta: { at: '2026-01-01', grid: { w, h, x0: ox - 8 * cell, y1: oy + 8 * cell, cell, cellY: cell, lat: origin[1] }, layers: { z0, dz, nz } }, arrays: { kind, top, ground, mu, muOn } };
  const G = fusedGrid(lidar.meta), inflate = async (b) => new Uint8Array(inflateSync(Buffer.from(b))), plants = { v: 1, cellM: 0.3048, boxes: [], walk: '1796083200000', at: '2026-12-01T00:00:00Z' };
  // east of the origin, layers 6..9 m over the ground bare; in leaf only 7..8
  const sky = await skyFromPlants(layer((c, r, l) => c >= 20 && l >= 4 && l <= 6, (c, r, l) => c >= 20 && l === 5), origin, G, { inflate });
  const was = fuseModel(lidar, plants, origin, {}), now = fuseModel(lidar, plants, origin, { sky }), f = 16 * G.w + 20, west = 16 * G.w + 8, roof = 16 * G.w + 28, at = (m, k, f_, l) => m.arrays[k][f_ * nz + l];
  assert.ok(at(was, 'mu', f, 7) > 0);
  for (const l of [6, 7, 8]) assert.equal(at(now, 'mu', f, l), 0, `bare, ${l} to ${l + 1} m up: seen through`);
  for (const l of [4, 5, 9, 10, 11]) assert.equal(at(now, 'mu', f, l), at(was, 'mu', f, l), 'over and under it: as it was');
  assert.equal(at(now, 'muOn', f, 7), 0); assert.equal(at(now, 'muOn', f, 6), at(was, 'muOn', f, 6), 'in leaf only where the wider hole was');
  for (let l = 0; l < nz; l++) { assert.equal(at(now, 'mu', west, l), at(was, 'mu', west, l), 'the other half untouched'); assert.equal(at(now, 'mu', roof, l), at(was, 'mu', roof, l), 'a lidar roof is left alone'); }
  assert.ok(now.meta.fused.shaved > 0 && was.meta.fused.shaved === 0);
  assert.equal(await skyFromPlants({ open: '' }, origin, G, { inflate }), null);
  assert.deepEqual(fromLocal(origin, [0, 0]).map((v) => +v.toFixed(9)), origin); }
console.log('open sky: the walks\' plants cut and the crowns shaved by it: ok');
// A TREE IS MOVED BY WHAT A WALK SAW OF IT, A WOOD IS NOT (fuse.js SHIFT_SHARE; docs/TWIN-TUNING.md 6.36): the same few cubes of plant 1-2 m west of a crown's edge slide a small tree on to them, and leave a wood of touching crowns where the lidar has it
{ const origin = [-80, 40], w = 40, h = 40, nz = 16, dz = 1, z0 = 100, cell = 1 / mercScale(origin[1]), [ox, oy] = toMerc(origin), n = w * h;
  const lot = (inTree) => { const kind = new Uint8Array(n), top = new Float32Array(n).fill(NaN), ground = new Float32Array(n).fill(100), mu = new Float32Array(n * nz), muOn = new Float32Array(n * nz);
    for (let r = 0; r < h; r++) for (let c = 0; c < w; c++) if (inTree(c, r)) { const i = r * w + c; kind[i] = 2; top[i] = 112; for (let l = 3; l < 12; l++) { mu[i * nz + l] = 0.4; muOn[i * nz + l] = 1; } }
    return { meta: { at: '2026-01-01', grid: { w, h, x0: ox - 20 * cell, y1: oy + 20 * cell, cell, cellY: cell, lat: origin[1] }, layers: { z0, dz, nz } }, arrays: { kind, top, ground, mu, muOn } }; };
  const boxes = []; for (let i = -7; i < 0; i++) for (let j = -7; j < 0; j++) boxes.push([i, j, 30, 110]);      // plant 2.1 m wide, up to the east edge of column 19, 3-11 m up
  const plants = { v: 1, cellM: 0.3048, boxes, walk: '1796083200000', at: '2026-12-01T00:00:00Z' }, moved = (t) => fuseModel(lot(t), plants, origin, {}).meta.fused.moved;
  const small = moved((c, r) => c >= 19 && c <= 21 && r >= 20 && r <= 22), wood = moved((c) => c >= 19);
  assert.equal(small.length, 1, 'a small tree goes to where the walk saw it'); assert.ok(small[0].east < -0.4); assert.equal(wood.length, 0, `a wood stays: ${JSON.stringify(wood)}`); }
console.log('fusing: a tree moved, a wood not: ok');
// HOW DENSE PLANT ONLY THE WALKS HAVE IS (fuse.js unlent; docs/TWIN-TUNING.md 6.39): high up and with no lidar crown near it, a bare crown's in the bare copy and a leafy one's in the summer copy; low down a hedge's in both; beside a lidar crown, that crown's
{ const origin = [-80, 40], w = 40, h = 40, nz = 16, dz = 1, z0 = 100, cell = 1 / mercScale(origin[1]), [ox, oy] = toMerc(origin), n = w * h, kind = new Uint8Array(n), top = new Float32Array(n).fill(NaN), ground = new Float32Array(n).fill(100), mu = new Float32Array(n * nz), muOn = new Float32Array(n * nz);
  for (let r = 0; r < h; r++) { const i = r * w + 39; kind[i] = 2; top[i] = 112; for (let l = 3; l < 12; l++) { mu[i * nz + l] = 0.3; muOn[i * nz + l] = 0.9; } }      // a row of crowns along the east edge
  const lidar = (leaf) => ({ meta: { at: '2026-01-01', grid: { w, h, x0: ox - 20 * cell, y1: oy + 20 * cell, cell, cellY: cell, lat: origin[1] }, layers: { z0, dz, nz } }, arrays: { kind, top, ground, mu, ...(leaf ? { muOn } : {}) } });
  const boxes = []; for (let i = -4; i < 4; i++) for (let j = -4; j < 4; j++) boxes.push([i, j, 0, 60]); for (let i = 57; i < 62; i++) for (let j = -4; j < 4; j++) boxes.push([i, j, 30, 60]);      // a bush from the ground to 6 m in the middle; a branch 1 to 2 m short of the crowns
  const plants = { v: 1, cellM: 0.3048, boxes, walk: '1796083200000', at: '2026-12-01T00:00:00Z' }, a = fuseModel(lidar(true), plants, origin, {}), one = fuseModel(lidar(false), plants, origin, {}), at = (m, k, c, l) => +m.arrays[k][(40 * 80 + c) * nz + l].toFixed(3);
  for (const l of [2, 3, 4, 5]) { assert.equal(at(a, 'mu', 40, l), PLANT_BARE_MU, `bare, ${l} m up`); assert.equal(at(a, 'muOn', 40, l), PLANT_LEAF_MU); assert.equal(at(one, 'mu', 40, l), PLANT_MU, 'a file with one copy only: as it was'); }
  for (const l of [0, 1]) { assert.equal(at(a, 'mu', 40, l), PLANT_MU, 'low down: a hedge\'s'); assert.equal(at(a, 'muOn', 40, l), PLANT_MU); }
  assert.equal(at(a, 'mu', 76, 4), 0.3, 'beside a crown: its own'); assert.equal(at(a, 'muOn', 76, 4), 0.9); assert.ok(PLANT_BARE_MU < PLANT_LEAF_MU && PLANT_LEAF_MU < PLANT_MU); }
console.log('fusing: how dense plant only the walks have is: ok');
// A LIDAR CUBE A WALK SAW PARTLY OPEN (fuse.js OPEN_KEEPS, OPEN_TAKES; docs/TWIN-TUNING.md 6.41, 6.42): the open part's density is gone and what is left stands as the lidar has it; over half open it holds nothing; a cube nobody saw open is not touched
{ const origin = [-80, 40], w = 16, h = 16, nz = 8, dz = 1, z0 = 100, cell = 1 / mercScale(origin[1]), [ox, oy] = toMerc(origin), n = w * h, kind = new Uint8Array(n).fill(2), top = new Float32Array(n).fill(106), ground = new Float32Array(n).fill(100), mu = new Float32Array(n * nz), muOn = new Float32Array(n * nz);
  for (let i = 0; i < n; i++) for (let l = 1; l < 6; l++) { mu[i * nz + l] = 0.4; muOn[i * nz + l] = 0.4; }
  const lidar = { meta: { at: '2026-01-01', grid: { w, h, x0: ox - 8 * cell, y1: oy + 8 * cell, cell, cellY: cell, lat: origin[1] }, layers: { z0, dz, nz } }, arrays: { kind, top, ground, mu, muOn } }, G = fusedGrid(lidar.meta), plants = { v: 1, cellM: 0.3048, boxes: [], walk: '1796083200000', at: '2026-12-01T00:00:00Z' };
  // metres seen open from the ground: one half-metre cell of a cube to 2 m; three cells of another; none of a third
  const open = new Float32Array(G.w * G.h).fill(NaN), f = (c, r) => r * G.w + c; open[f(10, 10)] = 2; for (const [c, r] of [[14, 14], [15, 14], [14, 15]]) open[f(c, r)] = 2;
  const m = fuseModel(lidar, plants, origin, { open }), at = (c, r, l) => +m.arrays.mu[f(c, r) * nz + l].toFixed(3);
  assert.equal(at(10, 10, 1), 0, 'seen open: nothing there'); assert.equal(at(11, 10, 1), 0.4, 'the rest as it was, not denser for it'); assert.equal(at(11, 11, 1), 0.4);
  for (const [c, r] of [[14, 14], [15, 14], [14, 15], [15, 15]]) assert.equal(at(c, r, 1), 0, 'over half of it open: all of it');
  assert.equal(at(15, 15, 3), 0.4, 'over what was seen'); assert.equal(at(4, 4, 1), 0.4); }
console.log('fusing: a lidar cube seen partly open: ok');
