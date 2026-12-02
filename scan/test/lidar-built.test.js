// The lidar's built things on the walks' 1 ft squares (scan/tools/lidar-built.mjs): a lidar building 4 m east of the
// map's point lands 4 m east on the squares, a low structure keeps its kind and top, and trees are left out.
import assert from 'node:assert/strict';
import { lidarOnSquares, localToMerc, mercToLocal } from '../tools/lidar-built.mjs';
import { coverOf, withBuiltAndCover } from '../tools/surfaces-keep.mjs';

const origin = [-80, 35];
for (const p of [[0, 0], [12.5, -40], [-200, 150]]) {
  const back = mercToLocal(origin, localToMerc(origin, p));
  assert.ok(Math.abs(back[0] - p[0]) < 1e-6 && Math.abs(back[1] - p[1]) < 1e-6, 'local to 3857 and back');
}
// a 20 x 20 grid of 1 m (in 3857 units, scaled by 1/cos lat) whose corner is 10 m west and 10 m north of the point
const k = 1 / Math.cos((origin[1] * Math.PI) / 180);
const [ox, oy] = localToMerc(origin, [-10, 10]);
const w = 20, h = 20, kind = new Uint8Array(w * h), top = new Float32Array(w * h).fill(NaN);
for (let r = 0; r < h; r++) for (let c = 0; c < w; c++) {
  if (c >= 14 && c < 18 && r >= 8 && r < 12) { kind[r * w + c] = 1; top[r * w + c] = 6.2; }   // a building 4-8 m east, 2 m south to 2 m north
  if (c >= 2 && c < 4 && r >= 2 && r < 4) { kind[r * w + c] = 4; top[r * w + c] = 1.1; }    // a shed
  if (c >= 6 && c < 8 && r >= 14 && r < 16) kind[r * w + c] = 2;                          // a tree
}
const model = { meta: { grid: { w, h, x0: ox, y1: oy, cell: k, cellY: k } }, arrays: { kind, top } };
const g = lidarOnSquares(model, origin);
const at = (e, n) => { const c = Math.floor(e / g.cellM) - g.i0, r = Math.floor(n / g.cellM) - g.j0; return [g.kinds[r * g.w + c], g.tops[r * g.w + c]]; };
assert.deepEqual(at(6, 0), [1, 62], 'the building, 6 m east, its top 6.2 m');
assert.deepEqual(at(3, 0)[0], 0, '3 m east: west of the building');
assert.deepEqual(at(-7.5, 7.5), [4, 11], 'the shed');
assert.equal(at(-3.5, -4.5)[0], 0, 'the tree is not a built thing');
// THE BUILT THINGS AND THE GROUND'S COVER KEPT WITH THE MAP'S PLANTS (scan/tools/surfaces-keep.mjs; docs/MAPS.md
// plants.structures, plants.cover): the cover is the map's squares and their layers and nothing else of the file; the
// record's copy leaves the cover out before it goes over its size, and is not written at all when the rest is over.
{
  const surf = { v: 1, cellM: 0.3048, i0: -3, j0: 4, w: 2, h: 2, from: 'x', what: 'w', enc: 'zlib+base64', kinds: 'AAAA', detail: 'BBBB', detailKinds: ['not known', 'turf'], standing: 'CCCC', standingKinds: ['not known', 'tree or shrub', 'evergreen'], walk: '1', at: 'then' };
  const cover = coverOf(surf);
  assert.deepEqual(Object.keys(cover).sort(), ['cellM', 'detail', 'detailKinds', 'enc', 'h', 'i0', 'j0', 'kinds', 'standing', 'standingKinds', 'w', 'what'], 'the grid and the layers only');
  assert.equal(coverOf({ ...surf, kinds: undefined }), null, 'no squares, no cover');
  const doc = { v: 1, boxes: [[0, 0, 10, 20]], walk: '7', at: 'old', cover: { kinds: 'stale' } }, structures = { kinds: 'S' };
  const a = withBuiltAndCover(doc, structures, cover, 'now');
  assert.ok(a.withCover && a.doc.cover.kinds === 'AAAA' && a.doc.structures.kinds === 'S' && a.doc.at === 'now' && a.doc.boxes.length === 1, 'both put in, the plants kept');
  const bare = Buffer.byteLength(JSON.stringify({ ...doc, cover: undefined, structures, at: 'now' }));
  const b = withBuiltAndCover(doc, structures, cover, 'now', bare + 5);
  assert.ok(b.doc && !b.withCover && !('cover' in b.doc) && b.doc.structures && /NOT put/.test(b.why), 'too large with the cover: the built things alone, and a stale cover is not left behind');
  const c = withBuiltAndCover(doc, structures, cover, 'now', 20);
  assert.ok(c.doc === null && /NOT put/.test(c.why), 'too large either way: nothing written');
  const d = withBuiltAndCover({ ...doc, structures: { kinds: 'before' } }, null, cover, 'now');
  assert.equal(d.doc.structures.kinds, 'before', 'no new built things: the ones it had stay');
}
console.log('lidar-built: ok');
