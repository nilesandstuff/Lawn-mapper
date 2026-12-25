// The lidar's built things on the walks' 1 ft squares (scan/tools/lidar-built.mjs): a lidar building 4 m east of the
// map's point lands 4 m east on the squares, a low structure keeps its kind and top, and trees are left out.
import assert from 'node:assert/strict';
import { lidarOnSquares, localToMerc, mercToLocal } from '../tools/lidar-built.mjs';
import { deflateSync, inflateSync } from 'node:zlib';
import { coverOf, coarserCover, withBuiltAndCover } from '../tools/surfaces-keep.mjs';
import { groundFixOf, aloneOf, heldBy, laidOf, lidarOnMapSquares } from '../tools/ground-fix.mjs';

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
// A BUILDING IS AS HIGH AS ITS ROOF, NOT AS A TREE OVER IT (2026-12-23, docs/TWIN-TUNING.md 3): a 5.6 m house with a 16 m
// crown over its west half; a tree beside it; a shed. In the squares' file (lidar-built) and the studies' surface
// (skyline-prep) alike; TUNE_OLD=rooftop, or a model made before the roofs' own heights, gives the highest return
{
  const { surfaceOf } = await import('../tools/skyline-prep.mjs');
  const kd = new Uint8Array(w * h), tp = new Float32Array(w * h).fill(NaN), roof = new Float32Array(w * h).fill(NaN), gr2 = new Float32Array(w * h).fill(100);
  for (let r = 8; r < 12; r++) for (let c = 10; c < 18; c++) { kd[r * w + c] = 1; roof[r * w + c] = 5.6; tp[r * w + c] = c < 14 ? 16 : 5.6; }
  for (let r = 8; r < 12; r++) for (let c = 6; c < 10; c++) { kd[r * w + c] = 2; tp[r * w + c] = 16; }
  kd[2 * w + 2] = 4; tp[2 * w + 2] = 1.1;
  const A = { kind: kd, top: tp, roof, ground: gr2 }, read = (arrays) => {
    const q = lidarOnSquares({ meta: model.meta, arrays }, origin), S = surfaceOf(arrays, w * h);
    const sq = (e, n) => { const i = (Math.floor(n / q.cellM) - q.j0) * q.w + Math.floor(e / q.cellM) - q.i0; return [q.kinds[i], q.tops[i], q.vtops[i]]; };
    const col = (e, n) => S.surf[Math.floor(10 - n) * w + Math.floor(e + 10)];
    return { q, S, under: sq(2, 0), clear: sq(6, 0), tree: sq(-2, 0), shed: sq(-7.5, 7.5), surf: [col(2, 0), col(6, 0), col(-2, 0), col(-7.5, 7.5), col(0, -8)].map((v) => +v.toFixed(2)) };
  };
  const now = read(A);
  assert.deepEqual([now.under, now.clear, now.tree, now.shed], [[1, 56, 0], [1, 56, 0], [0, 0, 160], [4, 11, 0]], 'the house 5.6 m all over, the tree beside it 16 m, the shed as it was');
  assert.deepEqual(now.surf, [105.6, 105.6, 116, 101.1, 100], 'the same in the studies\' surface');
  assert.ok(now.q.crowned.n > 100 && Math.abs(now.q.crowned.m - 10.4) < 0.01, `the roof under the tree is counted (${now.q.crowned.n} squares, ${now.q.crowned.m} m)`);
  process.env.TUNE_OLD = 'pool rooftop'; const old = read(A); delete process.env.TUNE_OLD;
  const before = read({ kind: kd, top: tp, ground: gr2 });
  for (const o of [old, before]) { assert.deepEqual(o.under, [1, 160, 0], 'as it was: the tree\'s height'); assert.deepEqual(o.clear, now.clear); assert.equal(o.surf[0], 116); assert.equal(o.q.crowned.n, 0); }
  // to the byte what the code before made of it: a building's square and column took `top`, whatever stood over it
  const was = new Uint8Array(old.q.w * old.q.h);
  for (let r = 0; r < old.q.h; r++) for (let c = 0; c < old.q.w; c++) { const cc = Math.floor((old.q.i0 + c + 0.5) * old.q.cellM + 10), rr = Math.floor(10 - (old.q.j0 + r + 0.5) * old.q.cellM), i = rr * w + cc; if (cc >= 0 && rr >= 0 && cc < w && rr < h && (kd[i] === 1 || kd[i] === 4)) was[r * old.q.w + c] = Math.round(tp[i] * 10); }
  assert.deepEqual(old.q.tops, was, 'every square'); assert.deepEqual([...old.S.surf], [...tp].map((t) => Math.fround(100 + (Number.isFinite(t) ? t : 0))), 'every column'); assert.deepEqual(old.S, before.S);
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
// how the walks are held before they are pooled: in squares as ever, or as a trial asks; and which were laid on one another (lay-walks.sh's list)
assert.equal(heldBy(''), 'squares'); assert.equal(heldBy('oneheight'), 'walk'); assert.equal(heldBy('hold allheight'), 'all');
{ const { mkdtempSync, writeFileSync } = await import('node:fs'), { tmpdir } = await import('node:os'), { join } = await import('node:path'), f = join(mkdtempSync(join(tmpdir(), 'laid-')), 'laid.txt');
  writeFileSync(f, '1700000000001\n1700000000002\n'); assert.deepEqual([...laidOf(f, '')], ['1700000000001', '1700000000002']); assert.equal(laidOf(f, 'pool,groundsquares').size, 0); assert.equal(laidOf(null, '').size, 0); assert.equal(laidOf(`${f}x`, '').size, 0); }
// OF A LAID WALK, THE PASSES OF A PART NOTHING TIED TO THE OTHERS are held by themselves (6.30): two laid walks agree but for walk 1's last part, a foot too high; as one it scatters, split it is put right
{ const { splitLoose, pooledGround } = await import('../tools/ground-fix.mjs'), b = (a) => deflateSync(Buffer.from(a.buffer, a.byteOffset, a.byteLength)).toString('base64'), W = 60, sq = Array.from({ length: W * W }, (_, k) => k), at = (k) => 0.02 * (k % W);
  const all = Int32Array.from(sq), hi = (k) => (k >= W * 40 ? 0.3 : 0), z1 = Float32Array.from(sq, (k) => at(k) + hi(k)), z2 = Float32Array.from(sq, at), L = Uint8Array.from(sq, (k) => (k >= W * 40 ? 1 : 0));
  const one = { walk: '1700000000001', k: b(all), z: b(z1), sk: b(all), sz: b(z1), loose: b(L) }, two = { walk: '1700000000002', k: b(all), z: b(z2), sk: b(all), sz: b(z2) }, laid = new Set([one.walk, two.walk]);
  const s = splitLoose(one, laid, ''); assert.deepEqual(s.map((x) => [!!x.laid, !!x.loose, x.k.length, x.sk.length]), [[true, false, W * 40, W * 40], [false, true, W * 20, W * 20]]); assert.ok(Math.abs(s[1].z[0] - z1[W * 40]) < 1e-6);
  assert.equal(splitLoose(one, laid, 'groundparts').length, 1); assert.equal(splitLoose(one, new Set(), '').length, 1); assert.equal(splitLoose(two, laid, '').length, 1);
  const lq = Int16Array.from({ length: W * W }, (_, k) => Math.round(100 * at(k))), lid = { cellM: 0.3048, i0: 0, j0: 0, w: W, h: W, groundBaseM: 150, ground: b(lq) }, map = { cellM: 0.3048, i0: 0, j0: 0, w: W, h: W }, P = { ...map, walks: [one, two] };
  const now = pooledGround(P, map, lid, laid); process.env.TUNE_OLD = 'groundparts'; const was = pooledGround(P, map, lid, laid); delete process.env.TUNE_OLD;
  assert.ok(was.onePass && now.believed > 1.3 * was.believed && now.walks === 2 && now.laid === 2 && now.loose === 1, `${now.believed} believed, ${was.believed} with the part held by the others' number`);
  assert.ok(Math.abs(was.against[0].m80 - 0.3) < 0.02 && now.against.length === 3 && now.against.every((x) => Math.abs(x.mid) < 0.03 && x.m80 < 0.03), JSON.stringify(now.against)); }
// ON TRIAL (2026-12-25, docs/LIDAR-GATES.md rows 13, 14): TUNE_NEW=groundalone keeps a walk's ground where the lidar has none, and says how many squares; without it nothing of it is in what comes out. bytime: the stretch each pass is of (ss) goes with it, a loose part's too
assert.equal(heldBy('groundalone,bytime'), 'time'); assert.ok(aloneOf('hold groundalone') && !aloneOf('') && !aloneOf('alone'));
{ const { splitLoose, pooledGround } = await import('../tools/ground-fix.mjs'), b = (a) => deflateSync(Buffer.from(a.buffer, a.byteOffset, a.byteLength)).toString('base64'), W = 60, all = Int32Array.from({ length: W * W }, (_, k) => k), z = Float32Array.from(all, (k) => 0.02 * (k % W)), gone = (k) => k % W >= 15 && k % W < 45 && k >= W * 15 && k < W * 45;
  const lid = { cellM: 0.3048, i0: 0, j0: 0, w: W, h: W, groundBaseM: 150, ground: b(Int16Array.from(all, (k) => (gone(k) ? -32768 : 2 * (k % W)))) }, map = { cellM: 0.3048, i0: 0, j0: 0, w: W, h: W }, one = { walk: '1700000000001', k: b(all), z: b(z), sk: b(all), sz: b(z) }, P = { ...map, walks: [one] }, mid = 30 * W + 30;
  const was = pooledGround(P, map, lid); process.env.TUNE_NEW = 'groundalone'; const now = pooledGround(P, map, lid); delete process.env.TUNE_NEW;
  assert.ok(!('alone' in was) && was.cm[mid] === 65535 && now.alone === 900 && Math.abs(now.baseM + now.cm[mid] / 100 - 150.6) < 0.02 && now.trust[mid] === 0, `${was.cm[mid]} ${now.alone} ${now.baseM + now.cm[mid] / 100}`);
  const s = splitLoose({ ...one, ss: b(Int32Array.from(all, (k) => k % 7)), loose: b(Uint8Array.from(all, (k) => (k < 100 ? 1 : 0))) }, new Set([one.walk]), ''); assert.deepEqual(s.map((x) => [x.ss.length, x.ss[9]]), [[W * W - 100, (100 + 9) % 7], [100, 2]]); assert.ok(!('ss' in splitLoose(one, new Set(), '')[0])); }
// A FILE THAT COULD NOT BE READ IS NOT "NO LIDAR" (2026-12-25): the update made the map without its lidar and kept it over the good one
{
  const { lidarOf, flownOf } = await import('../tools/lidar-built.mjs'), { packModel } = await import('../../public/lib/lidar-model.js');
  const whole = { meta: { grid: { w, h, x0: ox, y1: oy, cell: k, cellY: k } }, arrays: { kind, top, ground } }, bytes = (m) => packModel(m.meta, m.arrays).then((b) => Buffer.from(b));
  const good = await bytes(whole), split = await bytes({ meta: { ...whole.meta, overflow: [{ part: 1, arrays: ['ground'] }] }, arrays: { kind, top } });
  const rowOf = async () => ({ user_id: 1, lng: origin[0], lat: origin[1] }), from = (o) => async (name) => { const v = o[/\.1\.bin$/.test(name) ? 'part' : 'main']; if (v instanceof Error) throw v; return v ?? null; }, down = new Error('asked six times');
  const m = await lidarOf('a', { rowOf, read: from({ main: good }) });
  assert.deepEqual([...m.model.arrays.kind], [...kind]); assert.equal(m.row.lng, origin[0]);
  assert.match((await lidarOf(null, { rowOf, read: from({}) })).none, /names no map/);
  assert.match((await lidarOf('a', { rowOf: async () => undefined, read: from({}) })).none, /not a signed-in map/);
  assert.match((await lidarOf('a', { rowOf, read: from({}) })).none, /no lidar model/, 'truly none');
  await assert.rejects(lidarOf('a', { rowOf, read: from({ main: down }) }), 'the file refused');
  await assert.rejects(lidarOf('a', { rowOf: async () => { throw down; }, read: from({}) }), 'the database refused');
  await assert.rejects(lidarOf('a', { rowOf, read: from({ main: split, part: down }) }), 'a part refused');
  await assert.rejects(lidarOf('a', { rowOf, read: from({ main: split }) }), 'a part that is not there');
  await assert.rejects(lidarOf('a', { rowOf, read: from({ main: Buffer.from('cut short') }) }), 'a file that does not open');
  assert.equal(flownOf({ lidar: { flown: { start: Date.UTC(2015, 3, 2), mid: Date.UTC(2015, 3, 9), end: null } } }), '2015-04'); assert.equal(flownOf({ at: '2026-01-01' }), null);
}
// THE BENCH'S PRETENDED LOTS (2026-12-25): the lidar's houses taken out and nothing else; the judge, on made-up maps good and bad; and no lidar at all writes no ground anybody could believe
{
  const { withoutHouses } = await import('../tools/lidar-built.mjs'), { judge, said } = await import('../tools/inside-judge.mjs'), enc = (a) => deflateSync(Buffer.from(a)).toString('base64'), un = (x) => new Uint8Array(inflateSync(Buffer.from(x, 'base64')));
  const W = 60, H = 50, fill = (m, x0, x1, y0, y1, v) => { for (let r = y0; r < y1; r++) for (let c = x0; c < x1; c++) m[r * W + c] = v; return m; }, zero = () => new Uint8Array(W * H);
  // a house of 30 x 24 and one of 12 x 12, a shed of 6 x 6
  const lk = fill(fill(fill(zero(), 5, 35, 5, 29, 1), 45, 57, 5, 17, 1), 45, 51, 40, 46, 4), lt = lk.map((k) => (k === 1 ? 50 : k ? 22 : 0)), lid = { cellM: 0.3048, i0: 0, j0: 0, w: W, h: H, kinds: enc(lk), tops: enc(lt), vtops: enc(fill(zero(), 0, 60, 0, 50, 90)), ground: 'the ground', groundBaseM: 7 };
  const { file, gone } = withoutHouses(lid); assert.equal(gone, 30 * 24 + 144); assert.deepEqual([file.vtops, file.ground, file.groundBaseM, file.w], [lid.vtops, lid.ground, 7, W], 'its ground and its plants stay');
  assert.deepEqual([un(file.kinds).filter((k) => k === 1).length, un(file.kinds).filter((k) => k === 4).length, un(file.tops).filter((t) => t > 0).length], [0, 36, 36], 'the shed stays, with its top'); assert.equal(un(lid.kinds)[10 * W + 10], 1, 'the true file is not touched');
  const str = (k, b) => ({ i0: 0, j0: 0, w: W, h: H, kinds: enc(k), tops: enc(k.map((v) => (v === 4 ? 26 : 0))), ...(b ? { builtNotSeen: enc(b) } : {}) });
  // a ring of wall alone; the same filled; the same with a yard of 100 sq ft filled outside; a map of nothing
  const ring = fill(fill(zero(), 7, 33, 7, 27, 4), 8, 32, 8, 26, 0), whole = fill(zero(), 7, 33, 7, 27, 4), by = fill(zero(), 8, 32, 8, 26, 1);
  const a = judge(str(ring), lid), b = judge(str(whole, by), lid), c = judge(str(fill(whole.slice(), 45, 55, 25, 35, 4), fill(by.slice(), 45, 55, 25, 35, 1)), lid), d = judge(str(zero()), lid);
  assert.deepEqual([a.within, a.withinSolid, a.houses.map((x) => x.sqft)], [26 * 20 + 64, 26 * 20 - 24 * 18, [520, 64]]); assert.ok(b.withinSolid === 520 && b.withinByWalls === 432 && b.houses[0].solid === 1 && b.houses[1].solid === 0 && b.outside === 0 && Math.abs(b.topsUnderM - 2.4) < 1e-9);
  assert.deepEqual([c.outside, c.outsideByWalls, d.withinSolid, d.outside], [100, 100, 0, 0], 'a yard filled in shows, and so does a map of nothing'); assert.match(said(c, 'none'), /SOLID MORE THAN 2 FT OUTSIDE THEM 100 sq ft, of it filled by the walls round it 100/);
  // walls seen: the ring has them along its house, the map of nothing nowhere, and the house nobody walked round (the 12 x 12) none
  assert.ok(a.houses[0].walled === 1 && a.houses[1].walled === 0 && d.houses[0].walled === 0, 'walls seen along a house'); const half = fill(zero(), 7, 33, 7, 8, 4); assert.ok(judge(str(half), lid).houses[0].walled > .25 && judge(str(half), lid).houses[0].walled < .45);
  // THE STRIP BETWEEN TWO HOUSES filled whole, its eaves over it from both sides: the 2 ft let go hid it (0 sq ft of an 8 ft strip with 2 ft eaves), so it is counted by itself; the same past one house alone is not between two
  for (const [gap, eave, n] of [[6, 1, 4], [6, 2, 2], [8, 2, 4], [12, 2, 8]]) {
    const lk2 = fill(fill(zero(), 2, 18 + eave, 5, 35, 1), 18 + gap - eave, 50, 5, 35, 1), o = judge(str(fill(zero(), 4, 48, 7, 33, 4), fill(zero(), 18, 18 + gap, 7, 33, 1)), { ...lid, kinds: enc(lk2), tops: enc(lk2.map((v) => v * 50)) });
    assert.deepEqual([o.byWallsBetween, o.byWallsPast], [n * 26, n * 26], `a strip of ${gap} ft, eaves of ${eave}`); if (gap === 8) assert.equal(o.outsideByWalls, 0, 'what the first judge said of it');
  }
  assert.deepEqual([c.byWallsPast, c.byWallsBetween, b.byWallsPast], [100, 0, 0], 'a yard past one house'); assert.match(said(c), /FILLED BY THE WALLS PAST THEIR EAVES, no 2 ft let go: 100 sq ft, between two of them 0/);
  // the map's own corner elsewhere: the same squares
  const off = str(whole, by); off.i0 = 0; const lid2 = { ...lid, i0: 100, j0: -7 }; assert.deepEqual({ ...judge({ ...off, i0: 100, j0: -7 }, lid2) }, { ...b });
  // ground-fix with no lidar: said, and the file left byte for byte
  const { mkdtempSync, writeFileSync, readFileSync } = await import('node:fs'), { tmpdir } = await import('node:os'), { join } = await import('node:path'), { execFileSync } = await import('node:child_process'), { fileURLToPath } = await import('node:url');
  const f = join(mkdtempSync(join(tmpdir(), 'nolidar-')), 'surfaces-map.json'), was = JSON.stringify({ cellM: 0.3048, i0: 0, j0: 0, w: 2, h: 1, ground: enc(new Uint8Array([1, 0, 2, 0])), groundNotSeen: 65535 }); writeFileSync(f, was);
  const out = execFileSync(process.execPath, [fileURLToPath(new URL('../tools/ground-fix.mjs', import.meta.url)), f, '-'], { encoding: 'utf8', env: { ...process.env, TUNE_NEW: 'groundalone neverasked' } });
  assert.match(out, /no lidar here/); assert.equal(readFileSync(f, 'utf8'), was, 'no ground anybody could believe');
}
{ // RUN THROUGH A LINKED FOLDER, as the bench runs them: they do their work (until 2026-12-25 they ended well having done nothing)
  const { mkdtempSync, symlinkSync, writeFileSync } = await import('node:fs'), { tmpdir } = await import('node:os'), { join } = await import('node:path'), { spawnSync } = await import('node:child_process'), { fileURLToPath } = await import('node:url');
  const d = mkdtempSync(join(tmpdir(), 'linked-')), z = deflateSync(Buffer.alloc(1)).toString('base64'); symlinkSync(fileURLToPath(new URL('..', import.meta.url)), join(d, 'scan'));
  writeFileSync(join(d, 'l.json'), JSON.stringify({ v: 1, i0: 0, j0: 0, w: 1, h: 1, kinds: z, tops: z, vtops: z })); const run = (...a) => spawnSync(process.execPath, a, { cwd: d, encoding: 'utf8' });
  assert.match(run('scan/tools/lidar-built.mjs', '--without-houses', 'l.json', 'n.json').stdout, /PRETENDED/); assert.match(run('scan/tools/inside-judge.mjs', 'l.json', 'n.json', 'x').stdout, /ONLY TO JUDGE BY \(x\)/);
  assert.notEqual(run('scan/tools/lidar-built.mjs').status, 0, 'and asked for nothing it says so');
}
console.log('lidar-built: ok');
