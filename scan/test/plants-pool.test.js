import assert from 'node:assert/strict';
import { createHash } from 'node:crypto';
import { deflateSync, inflateSync } from 'node:zlib';
import { poolPlants } from '../tools/plants-pool.mjs';

const seen = (i0, j0, w, h, vals) => ({ cellM: 0.6096, i0, j0, w, h, capDm: 24, notSeen: 255, enc: 'zlib+base64', clearTo: deflateSync(Buffer.from(Uint8Array.from(vals))).toString('base64') });
// walk A: plant at (0,0) 10-30 dm, (4,0) 10-20, (8,0) 10-20; it looked at square (0,0) of 2 ft and saw 5 dm open
const A = { v: 1, cellM: 0.3048, boxes: [[0, 0, 10, 30], [4, 0, 10, 20], [8, 0, 10, 20]], seen: seen(0, 0, 5, 1, [5, 255, 8, 255, 9]), seenHigh: { a: 1 } };
// walk B: plant at (0,0) 12-34 too; at (4,0) it saw the air open to 24 dm (over A's top); it never looked at (8,0)
const B = { v: 1, cellM: 0.3048, boxes: [[0, 0, 12, 34]], seen: seen(-1, 0, 4, 1, [255, 20, 255, 24]) };
const { doc, stats } = poolPlants([A, B]);
assert.deepEqual(doc.boxes, [[0, 0, 10, 34], [8, 0, 10, 20]], 'both walks: the widest; one walk gainsaid: out; one walk not looked at by the other: kept');
assert.equal(stats.two, 1); assert.equal(stats.one, 1); assert.equal(stats.dropped, 1);
const a = new Uint8Array(inflateSync(Buffer.from(doc.seen.clearTo, 'base64')));
assert.deepEqual([doc.seen.i0, doc.seen.w], [-1, 6]);
assert.equal(a[0], 255, 'never looked'); assert.equal(a[1], 10, 'the most seen (20), but not over the kept plant\'s low (10)');
assert.equal(a[3], 24, 'the gainsaid square: open as walk B saw it'); assert.equal(a[5], 9);
assert.deepEqual(doc.seenHigh, { a: 1 }); assert.equal(doc.walks, 2);
assert.equal(poolPlants([null, {}]).doc, null);
assert.deepEqual(poolPlants([A]).doc.boxes, A.boxes, 'one walk: itself');
console.log('plants-pool: ok');
// the open air above 8 ft, one band a square: the longest any walk claimed, cut where a kept plant stands in it
{ const { joinBands } = await import('../tools/plants-pool.mjs');
  const band = (i0, w, pairs) => ({ cellM: 0.6096, i0, j0: 0, w, h: 1, unitDm: 2, notSeen: 255, enc: 'zlib+base64', bands: deflateSync(Buffer.from(Uint8Array.from(pairs.flat()))).toString('base64') });
  const A = band(0, 3, [[20, 30], [255, 255], [15, 40]]), B = band(1, 3, [[20, 60], [0, 0], [255, 255]]);
  // a plant kept in square 1 (feet 2-3) from 70 to 90 dm (35-45 units): B's band 20-60 cut to its longer part (above on a tie)
  const j = joinBands([A, B], [[2, 0, 70, 90]], 0.3048);
  const a = [...inflateSync(Buffer.from(j.bands, 'base64'))];
  assert.deepEqual([j.i0, j.w], [0, 4]);
  assert.deepEqual(a, [20, 30, 45, 60, 15, 40, 255, 255], 'the longest, cut at the plant (the part above it, the parts being equal); never looked stays');
  assert.equal(joinBands([], [], 0.3048), null); }
console.log('plants-pool (the bands): ok');
// the owner's erasures: a plant square erased is not kept; one erased on 2 ft squares covers the four foot squares under it
{ const { poolPlants: pool, erasedOf } = await import('../tools/plants-pool.mjs');
  const er = erasedOf({ v: 1, plantsCellM: 0.6096, erased: [['p', 0, 0, 'plant'], ['g', 5, 5, 'turf']] });
  assert.deepEqual([...er].sort(), ['0,0', '0,1', '1,0', '1,1']);
  const D = { v: 1, cellM: 0.3048, boxes: [[1, 1, 10, 30], [4, 4, 10, 30]] };
  const r = pool([D], { erased: er });
  assert.deepEqual(r.doc.boxes, [[4, 4, 10, 30]]); assert.equal(r.stats.erasedOut, 1);
  assert.equal(erasedOf({ v: 1, erased: [['p', 3, 3, 'plant']] }).size, 1, 'no size kept and not of that morning: as it is'); }
console.log('plants-pool (the owner\'s erasures): ok');
// as walks add up, stray plant is outvoted by the walks that saw the air open through it (a third or more must see
// plant), and the air empty above 8 ft in any season (clearHigh) speaks against a plant as the ground-up air does
{ const { poolPlants: pool } = await import('../tools/plants-pool.mjs');
  const open = (vals) => ({ seen: seen(0, 0, 4, 1, vals) });
  const hb = (pairs) => ({ cellM: 0.6096, i0: 0, j0: 0, w: 4, h: 1, unitDm: 1, notSeen: 255, enc: 'zlib+base64', bands: deflateSync(Buffer.from(Uint8Array.from(pairs.flat()))).toString('base64') });
  const P = (b) => ({ v: 1, cellM: 0.3048, boxes: b });
  const W = [
    { ...P([[0, 0, 10, 30], [2, 0, 10, 30], [6, 0, 100, 140]]) },
    { ...P([[0, 0, 10, 30], [2, 0, 10, 30]]), clearHigh: hb([[0, 0], [0, 0], [0, 0], [90, 150]]) },
    { ...P([[2, 0, 10, 30]]), ...open([255, 255, 255, 255]) },
    ...[0, 1, 2, 3, 4].map(() => ({ ...P([]), ...open([24, 24, 255, 255]) })),
  ];
  const r = pool(W);
  assert.deepEqual(r.doc.boxes.map((b) => b.slice(0, 2)), [[2, 0]], 'two of seven speaking: out; three of eight: kept; one gainsaid above 8 ft: out');
  assert.equal(r.stats.outvoted, 1); assert.equal(r.stats.dropped, 1); assert.equal(r.stats.two, 1);
  // the same two walks alone still keep it: a share, not a count
  assert.equal(pool(W.slice(0, 2)).doc.boxes.filter((b) => b[0] === 0).length, 1); }
console.log('plants-pool (outvoted as walks add up): ok');
// how far the squares one walk saw stand from those two walks kept
{ const { poolPlants: pool } = await import('../tools/plants-pool.mjs');
  const P = (b) => ({ v: 1, cellM: 0.3048, boxes: b });
  const r = pool([P([[0, 0, 10, 30], [1, 0, 10, 30], [3, 0, 10, 30], [20, 0, 10, 30]]), P([[0, 0, 10, 30]])]);
  assert.deepEqual(r.stats.fringe, [1, 1, 0, 1], 'next to it, 3 ft off, alone'); }
console.log('plants-pool (the fringe): ok');
// RUNS, NOT ONE COLUMN (2026-12-23, docs/TWIN-TUNING.md 3): a shrub with a limb over it stays two boxes with air between
{ const { poolPlants: pool, joinBands, runsOf } = await import('../tools/plants-pool.mjs');
  const P = (b, more = {}) => ({ v: 1, cellM: 0.3048, boxes: b, ...more });
  const inf = (s) => [...inflateSync(Buffer.from(s, 'base64'))];
  const hb = (pairs, unitDm = 1) => ({ cellM: 0.6096, i0: 0, j0: 0, w: pairs.length, h: 1, unitDm, notSeen: 255, enc: 'zlib+base64', bands: deflateSync(Buffer.from(Uint8Array.from(pairs.flat()))).toString('base64') });
  // one walk, a shrub 2-4 ft and a limb 13-16 ft: as it came, and the open air above 8 ft keeps the longer piece free of the limb
  const one = pool([P([[0, 0, 6, 12], [0, 0, 40, 50]], { clearHigh: hb([[24, 90]]) })]);
  assert.deepEqual(one.doc.boxes, [[0, 0, 6, 12], [0, 0, 40, 50]], 'one walk: its two boxes');
  assert.deepEqual(inf(one.doc.clearHigh.bands), [50, 90], 'the longer part of the band beside the limb');
  assert.deepEqual([one.stats.boxes, one.stats.squares, one.stats.manyRuns, one.stats.betweenDm], [2, 1, 1, 28]);
  // the air UNDER the limb, down to the shrub, when that is the longer: the old column rubbed it out
  const under = [P([[0, 0, 6, 12], [0, 0, 60, 70]], { seenHigh: hb([[13, 40]], 2) })];
  assert.deepEqual(inf(pool(under).doc.seenHigh.bands), [13, 30], 'the air between the shrub and the limb is kept');
  process.env.TUNE_OLD = 'pool'; assert.deepEqual(inf(pool(under).doc.seenHigh.bands), [35, 40], 'and it was not'); delete process.env.TUNE_OLD;
  // two walks: runs that overlap or lie 2 ft (6 dm) or less apart are one, seen by both; the rest stand each on its own
  const r = pool([P([[0, 0, 10, 20], [1, 0, 10, 20], [2, 0, 6, 12]]), P([[0, 0, 26, 40], [1, 0, 27, 40], [2, 0, 40, 50]])]);
  assert.deepEqual(r.doc.boxes, [[0, 0, 10, 40], [1, 0, 10, 20], [1, 0, 27, 40], [2, 0, 6, 12], [2, 0, 40, 50]]);
  assert.deepEqual([r.stats.two, r.stats.one, r.stats.squares], [1, 4, 3]);
  // voted run by run: walk B saw the limb, and the air open to 24 dm under it: the shrub A saw there is gainsaid, the limb is both walks'
  const v = pool([P([[0, 0, 6, 12], [0, 0, 40, 50]]), P([[0, 0, 42, 52]], { seen: seen(0, 0, 1, 1, [24]) })]);
  assert.deepEqual(v.doc.boxes, [[0, 0, 40, 52]]); assert.deepEqual([v.stats.two, v.stats.dropped], [1, 1]);
  assert.deepEqual(inf(v.doc.seen.clearTo), [24], 'and the air it saw open there stands');
  // several plants in one 2 ft square: the longest stretch free of all of them, not what cutting one by one leaves
  assert.deepEqual(inf(joinBands([hb([[24, 124]])], [[0, 0, 60, 64], [1, 0, 70, 120]], 0.3048).bands), [24, 60]);
  // a third walk's box bridging two runs makes them one, and each walk votes once
  const b = runsOf([[10, 20, 0], [40, 50, 0], [18, 42, 1]]);
  assert.equal(b.length, 1); assert.deepEqual([b[0].lo, b[0].hi, b[0].by.size], [10, 50, 2]); }
console.log('plants-pool (runs with air between them): ok');
// TURNED BACK (TUNE_OLD=pool), what came out is to the byte what the code before 2026-12-23 made: the digest was taken
// from that code (commit c097baa) on these same made-up walks
{ const { poolPlants: pool } = await import('../tools/plants-pool.mjs');
  let q = 11; const rnd = (n) => { q = (q * 1103515245 + 12345) % 2147483648; return Math.floor((q / 2147483648) * n); };
  const pack = (a) => deflateSync(Buffer.from(Uint8Array.from(a))).toString('base64');
  const walk = () => { const boxes = []; for (let i = -9; i < 9; i++) for (let j = -9; j < 9; j++) { let z = 3 + rnd(12); for (let k = rnd(4); k > 0; k--) { const t = z + 4 + rnd(25); boxes.push([i, j, z, t]); z = t + 1 + rnd(30); } }
    const g = { cellM: 0.6096, i0: -5, j0: -5, w: 10, h: 10, notSeen: 255, enc: 'zlib+base64' }, many = (f) => pack(Array.from({ length: 100 }, f).flat());
    const band = () => { if (!rnd(6)) return [255, 255]; if (!rnd(4)) return [0, 0]; const lo = 24 + rnd(30); return [lo, lo + 5 + rnd(120)]; };
    return { v: 1, cellM: 0.3048, boxes, seen: { ...g, capDm: 24, clearTo: many(() => (rnd(5) ? rnd(25) : 255)) }, seenHigh: { ...g, unitDm: 2, bands: many(band) }, clearHigh: { ...g, unitDm: 1, bands: many(band) } }; };
  const walks = [walk(), walk(), walk(), walk()];
  const said = () => { const h = createHash('sha256'); for (const n of [1, 2, 4]) { const { doc: d, stats: s } = pool(walks.slice(0, n)); const un = (x) => [...inflateSync(Buffer.from(x, 'base64'))];
    h.update(JSON.stringify([d.boxes, d.pooled, un(d.seen.clearTo), un(d.seenHigh.bands), un(d.clearHigh.bands), s.two, s.one, s.dropped, s.outvoted, s.fringe, s.steps, s.each])); } return h.digest('hex').slice(0, 16); };
  const now = said(); process.env.TUNE_OLD = 'castscale, pool'; const then = said(); delete process.env.TUNE_OLD;
  assert.equal(then, '577d04ca9ca5325f', 'the old way, exactly'); assert.notEqual(now, then); }
console.log('plants-pool (turned back): ok');
// THE COARSER COPY FOR THE MAP'S RECORD keeps the air between a shrub and the limb over it as well (plants-keep.mjs)
{ const { recordCopy } = await import('../tools/plants-keep.mjs');
  const doc = { v: 1, cellM: 0.3048, boxes: [[0, 0, 2, 12], [1, 1, 4, 14], [0, 1, 40, 80], [6, 6, 3, 9]] }, small = Buffer.byteLength(JSON.stringify(doc)) - 5;
  assert.deepEqual(recordCopy(doc, small).doc.boxes, [[0, 0, 2, 14], [0, 0, 40, 80], [3, 3, 3, 9]]);
  process.env.TUNE_OLD = 'pool'; assert.deepEqual(recordCopy(doc, small).doc.boxes, [[0, 0, 2, 80], [3, 3, 3, 9]]); delete process.env.TUNE_OLD; }
console.log('plants-keep (the coarser copy, run by run): ok');
// FAR PLANT (on trial): kept only where two walks have plant there or a foot beside it; joined to what stands; nothing kept is lost, and air a third walk saw open speaks against it
{ const { poolPlants: pool, farAgreed } = await import('../tools/plants-pool.mjs');
  const D = (boxes, more) => ({ v: 1, cellM: 0.3048, boxes, ...more }), near = [D([[0, 0, 10, 20]]), D([])];
  const far = [D([[0, 0, 10, 20], [5, 5, 40, 60], [9, 9, 40, 60], [0, 0, 24, 30]]), D([[6, 5, 50, 70], [9, 9, 80, 90], [1, 0, 26, 30]])];
  assert.deepEqual(farAgreed(far, { wide: 0 }), [], 'side by side is not agreeing when no width is given');
  assert.deepEqual(farAgreed(far).sort((a, b) => a[0] - b[0]), [[0, 0, 10, 30], [1, 0, 26, 30], [5, 5, 40, 60], [6, 5, 50, 70]], 'one walk alone (9,9, at two heights) is out');
  const r = pool(near, { far });
  assert.deepEqual(r.doc.boxes, [[0, 0, 10, 30], [1, 0, 26, 30], [5, 5, 40, 60], [6, 5, 50, 70]]); assert.equal(r.stats.farRuns, 4);
  assert.deepEqual(pool(near).doc.boxes, [[0, 0, 10, 20]], 'without it, as it was');
  assert.deepEqual(pool(near, { far, erased: new Set(['5,5']) }).doc.boxes.some((b) => b[0] === 5), false, 'an erased square stays empty'); }
console.log('plants-pool (far plant two walks agree on): ok');
// AND ONLY WHERE NO PHOTO EVER SEES CLEAR SKY: a far box is cut to the cubes marked `never`; a foot under the first layer, over the last and off the grid nothing is kept
{ const { poolPlants: pool, onlyNever } = await import('../tools/plants-pool.mjs'), bits = new Uint8Array(4); bits[0] = 0b0110;      // 2 x 2 squares of 2 ft, 8 metre layers from 2 m: square 0 never clear at 3-5 m
  const sky = { cellM: 0.6096, i0: 0, j0: 0, w: 2, h: 2, fromM: 2, layerM: 1, layers: 8, open: deflateSync(Buffer.from(new Uint8Array(4))).toString('base64'), never: deflateSync(Buffer.from(bits)).toString('base64') };
  assert.deepEqual(onlyNever([[0, 0, 5, 120], [1, 1, 32, 45], [2, 0, 25, 60], [9, 9, 30, 50]], sky), [[0, 0, 30, 50], [1, 1, 32, 45]]);
  assert.deepEqual(onlyNever([[0, 0, 5, 120]], {}), [], 'nothing known of the sky: nothing far is kept');
  const D = (boxes) => ({ v: 1, cellM: 0.3048, boxes });
  assert.deepEqual(pool([D([[0, 0, 5, 15]]), D([])], { far: [D([[0, 0, 5, 120]]), D([])], farWide: -1, farSky: sky }).doc.boxes, [[0, 0, 5, 15], [0, 0, 30, 50]]); }
console.log('plants-pool (far plant only where no photo sees clear sky): ok');
// AND WHERE NOBODY LOOKED (on trial, `unasked`; docs/LIDAR-GATES.md row 11): a tree past the lidar's edge two walks saw is kept, one walk's is not; one where the sky was seen is cut as ever; nothing under 15 ft
{ const { poolPlants: pool, onlyUnasked } = await import('../tools/plants-pool.mjs'), pack = (a) => deflateSync(Buffer.from(Uint8Array.from(a))).toString('base64');
  // 3 x 1 squares of 2 ft, 8 metre layers from 2 m: square 0 nobody looked at, square 1 seen through to the sky, square 2 never clear at 5-7 m and not asked at 7-9
  const sky = { cellM: 0.6096, i0: 0, j0: 0, w: 3, h: 1, fromM: 2, layerM: 1, layers: 8, open: pack([0, 255, 0]), never: pack([0, 0, 0b00011000]) }, asked = { ...sky, unasked: pack([0b11111000, 0, 0b01100000]), unaskedFrom: 4.6 };
  const D = (boxes) => ({ v: 1, cellM: 0.3048, boxes }), tree = [[0, 0, 30, 100], [2, 0, 30, 100], [4, 0, 30, 100], [30, 0, 30, 100]], near = [D([[9, 9, 5, 15]]), D([])];
  const got = (walks, s, farWide = 0) => pool(near, { far: walks, farWide, farSky: s }).doc.boxes.filter((b) => b[0] !== 9);
  assert.deepEqual(got([D(tree), D(tree)], sky), [[4, 0, 50, 70]], 'as it was: only what no photo ever saw clear, inside the layer');
  assert.deepEqual(got([D(tree), D(tree)], asked), [[0, 0, 50, 100], [4, 0, 50, 90], [30, 0, 46, 100]], 'two walks: kept where nobody looked and past the edge, cut where the sky was seen');
  assert.deepEqual(got([D(tree), D([])], asked), [], 'one walk alone, two asked for');
  assert.deepEqual(got([D(tree), D([])], asked, -1), [[4, 0, 50, 70]], 'one walk\'s word taken where the photos looked is still not enough where nobody did');
  assert.deepEqual(onlyUnasked(tree, sky), []); assert.equal(pool(near, { far: [D(tree), D(tree)], farWide: 0, farSky: asked }).stats.farUnasked, 3); }
console.log('plants-pool (far plant where nobody looked): ok');
