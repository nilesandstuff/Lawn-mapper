// The lidar's built things on the walks' 1 ft squares (scan/tools/lidar-built.mjs): a lidar building 4 m east of the
// map's point lands 4 m east on the squares, a low structure keeps its kind and top, and trees are left out.
import assert from 'node:assert/strict';
import { lidarOnSquares, localToMerc, mercToLocal } from '../tools/lidar-built.mjs';
import { deflateSync, inflateSync } from 'node:zlib';
import { coverOf, coarserCover, withBuiltAndCover } from '../tools/surfaces-keep.mjs';
import { groundFixOf, lidarOnMapSquares } from '../tools/ground-fix.mjs';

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
// the ground a plane rising 10 cm a metre to the east from 100 m at the grid's west edge
const ground = new Float32Array(w * h); for (let r = 0; r < h; r++) for (let c = 0; c < w; c++) ground[r * w + c] = 100 + 0.1 * (c + 0.5);
const model = { meta: { grid: { w, h, x0: ox, y1: oy, cell: k, cellY: k } }, arrays: { kind, top, ground } };
const g = lidarOnSquares(model, origin);
const at = (e, n) => { const c = Math.floor(e / g.cellM) - g.i0, r = Math.floor(n / g.cellM) - g.j0; return [g.kinds[r * g.w + c], g.tops[r * g.w + c]]; };
assert.deepEqual(at(6, 0), [1, 62], 'the building, 6 m east, its top 6.2 m');
assert.deepEqual(at(3, 0)[0], 0, '3 m east: west of the building');
assert.deepEqual(at(-7.5, 7.5), [4, 11], 'the shed');
assert.equal(at(-3.5, -4.5)[0], 0, 'the tree is not a built thing');
// the lidar's ground on the squares: read between the columns' middles, so a slope has no steps a metre wide
{
  const gAt = (e, n) => { const c = Math.floor(e / g.cellM) - g.i0, r = Math.floor(n / g.cellM) - g.j0; return g.groundBaseM + g.ground[r * g.w + c] / 100; };
  assert.ok(Math.abs(g.groundBaseM - 100.05) < 1e-3, 'the base is the lowest ground');
  for (const e of [-7.3, -2.1, 0.4, 5.9]) assert.ok(Math.abs(gAt(e, 0.2) - (100 + 0.1 * (e + 10))) < 0.03, `the ground ${e} m east is on the plane`);
  assert.ok(Math.abs(gAt(0.2, 0.2) - gAt(0.5, 0.2)) > 0.01, 'two squares a foot apart inside one lidar column differ: no steps');
  assert.equal(lidarOnSquares({ meta: model.meta, arrays: { kind, top } }, origin).ground, null, 'a model with no ground: none');
}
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
  // THE RECORD'S COPY ON WIDER SQUARES: a 5 x 4 grid whose west column is odd (i0 = -3), so the wide squares start
  // one column to its west; grass with a paved 2 x 2 block, an evergreen over one square of it
  const pk = (a) => deflateSync(Buffer.from(a)).toString('base64'), un = (s2) => [...inflateSync(Buffer.from(s2, 'base64'))];
  const W5 = 5, H4 = 4, K = new Uint8Array(W5 * H4).fill(1), D = new Uint8Array(W5 * H4).fill(1), S = new Uint8Array(W5 * H4);
  for (const [c, r] of [[1, 0], [2, 0], [1, 1], [2, 1]]) { K[r * W5 + c] = 2; D[r * W5 + c] = 3; }
  K[3 * W5 + 4] = 0; D[3 * W5 + 4] = 0; S[1 * W5 + 2] = 2; S[3 * W5 + 0] = 1;
  const real = { cellM: 0.3048, i0: -3, j0: 4, w: W5, h: H4, enc: 'zlib+base64', kinds: pk(K), detail: pk(D), detailKinds: ['not known', 'turf', 'pavers', 'concrete'], standing: pk(S), standingKinds: ['not known', 'tree or shrub', 'evergreen'] };
  const half = coarserCover(real);
  assert.deepEqual([half.cellM, half.i0, half.j0, half.w, half.h], [0.6096, -2, 2, 3, 2], 'the wide grid covers the same ground, from an even column');
  assert.deepEqual(un(half.kinds), [1, 2, 1, 1, 1, 1], 'the paved block is one wide square; the lone uncalled square is outvoted');
  assert.deepEqual(un(half.detail), [1, 3, 1, 1, 1, 1], 'the finer kind of the squares of the chosen kind');
  assert.deepEqual(un(half.standing), [0, 2, 0, 1, 0, 0], 'a plant named over any of the four');
  assert.ok(!('ground' in JSON.parse(JSON.stringify(coarserCover({ ...real, ground: 'GG', groundNotSeen: 65535, groundWhat: 'w' })))), 'the ground height is left out of a coarser copy');
  assert.equal(coverOf({ ...surf, ground: 'GG', groundNotSeen: 65535 }).ground, 'GG', 'the ground height goes with the cover');
  assert.equal(coarserCover(cover), null, 'layers that cannot be read: no coarser cover');
  let seed = 7; const rnd = () => (seed = (seed * 1103515245 + 12345) % 2147483648) / 2147483648;   // squares with no pattern, so the size is the squares'
  const big = { ...real, i0: -4, w: 200, h: 200, kinds: pk(Uint8Array.from({ length: 40000 }, () => 1 + (rnd() < 0.3 ? 1 : 0))), detail: undefined, standing: undefined };
  const fullSize = Buffer.byteLength(JSON.stringify({ ...doc, cover: big, structures, at: 'now' }));
  const e = withBuiltAndCover(doc, structures, big, 'now', fullSize - 100);
  assert.ok(e.withCover && Math.abs(e.coverCellM - 0.6096) < 1e-9 && e.doc.cover.w === 100 && / ft squares/.test(e.why), 'too large a foot a square: the cover on wider squares');
}
// THE WALKS' GROUND SET ON THE LIDAR'S AT THE MAP'S UPDATE (scan/tools/ground-fix.mjs; the rule is
// public/lib/walk-ground.js): the lidar file's squares and the map file's are the same squares with different corners
{
  const pkb = (a) => deflateSync(Buffer.from(a.buffer, a.byteOffset, a.byteLength)).toString('base64');
  const lid = { cellM: 0.3048, i0: -10, j0: -10, w: 40, h: 40, groundBaseM: 150, lidarAt: 'then' }, lq = new Int16Array(40 * 40);
  for (let r = 0; r < 40; r++) for (let c = 0; c < 40; c++) lq[r * 40 + c] = c === 39 ? -32768 : 10 * c;     // 10 cm a square to the east
  lid.ground = pkb(lq);
  const map = { cellM: 0.3048, i0: 0, j0: -5, w: 20, h: 20, groundNotSeen: 65535 }, mq = new Uint16Array(20 * 20).fill(65535);
  for (let r = 2; r < 18; r++) for (let c = 2; c < 18; c++) mq[r * 20 + c] = 10 * (c - 2);                    // the same slope, from its own zero
  map.ground = pkb(mq);
  const onMap = lidarOnMapSquares(lid, map);
  assert.ok(Math.abs(onMap[0] - (150 + 0.1 * 10)) < 1e-4 && Math.abs(onMap[19] - (150 + 0.1 * 29)) < 1e-4, 'the lidar\'s ground moved onto the map\'s squares');
  const g = groundFixOf(map, lid);
  assert.ok(g.fix.ok && g.fix.n === 16 * 16 && Math.abs(g.fix.offsetM - (150 + 0.1 * 12)) < 1e-3 && g.fix.within95M < 1e-3, `the walk's zero is the lidar's height there (${g.fix.offsetM})`);
  assert.equal(groundFixOf({ ...map, ground: undefined }, lid), null, 'no walked ground: nothing to fix');
  assert.equal(groundFixOf(map, { ...lid, ground: undefined }), null, 'a lidar file with no ground: nothing to fix on');
}
console.log('lidar-built: ok');
