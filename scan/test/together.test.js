// THE FILE OF EVERY WALK TOGETHER (scan/public/together-file.js), read as surfaces.py write_cloud lays it out:
// odd lengths everywhere, so every 4-byte boundary is tested. node scan/test/together.test.js
import assert from 'node:assert/strict';
import { gzipSync } from 'node:zlib';
import { readFileSync } from 'node:fs';
import { parseTogether, readTogether } from '../public/together-file.js';
import { edgeLines, along, strokes, inOrder, besides, looks, edgeFeet, edgeSays, edgeHeights, FOOT } from '../public/roof-edges.js';
import { PART, twin, plants } from '../src/twin.js';

const pad = (b) => Buffer.concat([b, Buffer.alloc((4 - (b.length % 4)) % 4)]);
const hdr = { v: 1, n: 3, middle: [1.5, -2], walks: [{ id: '1795898565063', n: 2, built: true }, { id: '1795807963134', n: 1, built: false }], grid: { i0: -1, j0: 2, w: 3, h: 1, cellM: 0.3048 }, planes: [], at: '2026-11-29T05:00:00Z' };
const hb = Buffer.from(JSON.stringify(hdr) + ' ');           // an odd length
const len = Buffer.alloc(4); len.writeUInt32LE(hb.length);
const pos = Buffer.from(new Int16Array([100, -200, 30, 0, 0, 0, -32767, 32767, 250]).buffer);
const col = Buffer.from([10, 20, 30, 8, 40, 50, 60, 1, 70, 80, 90, 11]);
const used = Buffer.from([2, 1, 3]);
const grid = Buffer.from([4, 7, 0]), lidar = Buffer.from([1, 1, 0]);
const body = Buffer.concat([pad(Buffer.concat([Buffer.from('MCL1'), len, hb])), pad(pos), pad(col), pad(used), pad(grid), pad(lidar)]);

{
  const ab = body.buffer.slice(body.byteOffset, body.byteOffset + body.length);
  const T = parseTogether(ab);
  assert.equal(T.hdr.n, 3);
  assert.deepEqual([...T.pos], [100, -200, 30, 0, 0, 0, -32767, 32767, 250]);
  assert.deepEqual([...T.col], [...col]);
  assert.deepEqual([...T.used], [2, 1, 3]);
  assert.deepEqual([...T.grid], [4, 7, 0]);
  assert.deepEqual([...T.lidar], [1, 1, 0]);
  assert.deepEqual(T.walks.map((w) => [w.start, w.n]), [[0, 2], [2, 1]], 'each walk a run of the arrays');
  assert.throws(() => parseTogether(new ArrayBuffer(16)), /not the file/);
}
{
  // zipped, read as it arrives, with how far it has got
  const z = gzipSync(body);
  let seen = 0;
  const ab = await readTogether(new Response(z, { headers: { 'Content-Length': String(z.length) } }), (got, total) => { seen = got; assert.equal(total, z.length); });
  assert.equal(seen, z.length);
  assert.deepEqual([...parseTogether(ab).used], [2, 1, 3]);
}
{
  // v2: the height over the ground kept apart after the lidar's kinds; a v1 file's taken from its heights
  const h2 = { ...hdr, v: 2, over: true }, hb2 = Buffer.from(JSON.stringify(h2)), l2 = Buffer.alloc(4); l2.writeUInt32LE(hb2.length);
  const b2 = Buffer.concat([pad(Buffer.concat([Buffer.from('MCL1'), l2, hb2])), pad(pos), pad(col), pad(used), pad(grid), pad(lidar), pad(Buffer.from([7, 0, 255]))]);
  const T2 = parseTogether(b2.buffer.slice(b2.byteOffset, b2.byteOffset + b2.length));
  assert.deepEqual([...T2.over], [7, 0, 255]);
  assert.deepEqual([...T2.lidar], [1, 1, 0], 'the lidar\'s kinds as before');
  const ab = body.buffer.slice(body.byteOffset, body.byteOffset + body.length);
  assert.deepEqual([...parseTogether(ab).over], [3, 0, 25], 'a v1 file: over from its heights (cm to tenths of a metre, none under 0)');
}
{
  // v3: how many pictures saw each point's block, after the height over the ground; older files all seen enough
  const h3 = { ...hdr, v: 3, over: true, seen: true }, hb3 = Buffer.from(JSON.stringify(h3) + '  '), l3 = Buffer.alloc(4); l3.writeUInt32LE(hb3.length);
  const b3 = Buffer.concat([pad(Buffer.concat([Buffer.from('MCL1'), l3, hb3])), pad(pos), pad(col), pad(used), pad(grid), pad(lidar), pad(Buffer.from([7, 0, 255])), pad(Buffer.from([1, 4, 255]))]);
  const T3 = parseTogether(b3.buffer.slice(b3.byteOffset, b3.byteOffset + b3.length));
  assert.deepEqual([...T3.over], [7, 0, 255]);
  assert.deepEqual([...T3.seen], [1, 4, 255]);
  const ab = body.buffer.slice(body.byteOffset, body.byteOffset + body.length);
  assert.deepEqual([...parseTogether(ab).seen], [255, 255, 255], 'an older file: every point seen enough');
}
{
  // v4: of the other looks at a point's place, how many in 200 agree; an older file's points asked of nobody (255)
  const h4 = { ...hdr, v: 3, over: true, seen: true, asked: true }, hb4 = Buffer.from(JSON.stringify(h4) + ' '), l4 = Buffer.alloc(4); l4.writeUInt32LE(hb4.length);
  const b4 = Buffer.concat([pad(Buffer.concat([Buffer.from('MCL1'), l4, hb4])), pad(pos), pad(col), pad(used), pad(grid), pad(lidar), pad(Buffer.from([7, 0, 255])), pad(Buffer.from([1, 4, 255])), pad(Buffer.from([200, 12, 255]))]);
  const T4 = parseTogether(b4.buffer.slice(b4.byteOffset, b4.byteOffset + b4.length));
  assert.deepEqual([[...T4.seen], [...T4.asked]], [[1, 4, 255], [200, 12, 255]]);
  const ab = body.buffer.slice(body.byteOffset, body.byteOffset + body.length);
  assert.deepEqual([...parseTogether(ab).asked], [255, 255, 255]);
}
{
  // v5 (own-line): how each dot stands on its own line of sight, as the byte the page draws by; where it was not asked (3) the share stays, the file is not written over, and a reader of before stops before it
  const five = [...Array(5).keys()], h5 = { ...hdr, n: 5, v: 3, over: true, seen: true, asked: true, line: true, walks: [{ id: '1', n: 5, built: true }] }, file = (h) => { const hb5 = Buffer.from(JSON.stringify(h) + ' '), l5 = Buffer.alloc(4); l5.writeUInt32LE(hb5.length);
    const b5 = Buffer.concat([pad(Buffer.concat([Buffer.from('MCL1'), l5, hb5])), pad(Buffer.alloc(30)), pad(Buffer.alloc(20)), pad(Buffer.from([1, 2, 3, 0, 1])), pad(grid), pad(lidar), pad(Buffer.from(five)), pad(Buffer.from(five)), pad(Buffer.from([180, 255, 190, 40, 30])), pad(Buffer.from([0, 1, 2, 3, 0]))]); return b5.buffer.slice(b5.byteOffset, b5.byteOffset + b5.length); };
  const ab = file(h5), T5 = parseTogether(ab); assert.deepEqual([...T5.asked], [0, 255, 200, 40, 0]); assert.deepEqual([...T5.seen], five); assert.deepEqual([...parseTogether(ab).asked], [0, 255, 200, 40, 0], 'read twice, the same');
  assert.deepEqual([...parseTogether(file({ ...h5, line: undefined })).asked], [180, 255, 190, 40, 30], 'without the mark the share alone is read');
  const page = readFileSync(new URL('../public/together-view.js', import.meta.url), 'utf8'); assert.match(page, /back: \{ value: T\.hdr\.line \? /, 'a file without it is drawn as ever: nothing is set back');
}

// THE ROOF EDGES THE WALKS SAW (public/roof-edges.js; docs/TWIN-TUNING.md 6.87 (3), (7), (10)). A made-up line of 30 ft.
const run = (cls, from, to, more = {}) => ({ cls, from, to, photos: 9, walks: 2, past: 'sky', wall_in: null, beside: null, ...more });
const line = (more = {}) => ({ id: 'w1:1', walk: 'w1', laid: true, borne: true, a: [1.5, -2, 200], b: [1.5 + 30 * FOOT, -2, 200], over: [2.8, 2.9], runs: [run('depth', 0, 12), run('carried', 12, 27), run('between', 27, 29), run('carried', 29, 30)], ...more });
{
  // a map without the file, or with an empty one, or a line with nothing to draw: no line, so no box and nothing new
  for (const none of [undefined, null, {}, { lines: null }, { v: 1, lines: [] }, { lines: [{ runs: [run('depth', 0, 3)] }, line({ runs: [] }), line({ a: [0, null, 1] })] }]) assert.deepEqual(edgeLines(none), []);
  assert.equal(edgeLines({ lines: [line()] }).length, 1);
  const box = (page, id) => readFileSync(new URL(`../public/${page}`, import.meta.url), 'utf8').match(new RegExp(`<[a-z]+ id="${id}"[^>]*>`))[0];
  for (const [page, id] of [['index.html', 'roofedge-box'], ['together.html', 'edges-box'], ['together.html', 'edges-say']]) assert.match(box(page, id), / hidden/, `${id} is hidden until there are edges`);
}
{
  // the strokes: a measured run whole, a carried one in dashes that stay inside it, a gap in dots; every run is drawn, however short
  const s = strokes(line(), 3, 1), of = (c) => s.filter((x) => x.cls === c);
  assert.deepEqual(of('depth'), [{ cls: 'depth', from: 0, to: 12 }]);
  assert.equal(of('carried').length, 6); assert.ok(of('carried').every((x) => x.to > x.from && x.from >= 12 && x.to <= 30 && !(x.from < 29 && x.to > 27)));
  assert.deepEqual(of('between').map((x) => [x.from, x.to]), [[27.5, 27.5], [28.5, 28.5]]);
  assert.equal(strokes(line(), 500, 500).length, 4, 'far off, each run has one stroke still');
  assert.deepEqual(strokes(line({ runs: [run('depth', 0, 1, { past: 'plant' }), run('depth', 1, 12), run('depth', 13, 20)] })).map((x) => [x.from, x.to]), [[0, 12], [13, 20]], 'touching runs of a kind are one, a hole between two stays a hole');
  assert.ok(Math.abs(along(line(), 10)[0] - (1.5 + 10 * FOOT)) < 1e-9); assert.deepEqual(along(line(), 99), line().b, 'never past the end');
  // two walks' lines of one eave lie on one another: the walk not laid under, the measured on top, and no run lost by it
  const O = inOrder([line(), line({ id: 'g', laid: false }), line({ id: 'e', earlier: 'x' })]);
  assert.deepEqual(O.map((l) => `${l.id} ${l.runs[0].cls}`), ['g between', 'g carried', 'g depth', 'e between', 'e carried', 'e depth', 'w1:1 between', 'w1:1 carried', 'w1:1 depth']);
  assert.equal(O.reduce((n, l) => n + l.runs.length, 0), 12);
  // the red mark once in the middle of the stretch another line stands beside; grey, and half as strong
  assert.deepEqual(besides(line({ runs: [run('depth', 0, 4), run('depth', 4, 10, { beside: 'w2:1' }), run('carried', 10, 14, { beside: 'w2:1' }), run('carried', 14, 20, { beside: 'w3:4' })] })), [9, 17]);
  assert.deepEqual([looks(line()).strong, looks(line({ earlier: '2026-12-26T10:00:00Z' })).strong], [1, 0.5]);
  assert.notDeepEqual(looks(line({ laid: false })).rgb, looks(line()).rgb);
  // not laid, and it stands well where it is by its photos' ties (6.87 (18)): drawn and ordered as a laid one is, its feet told by themselves; any other word there leaves it grey
  { const s = line({ id: 's', walk: 'w4', laid: false, stands: 'ties', tie_in: 5.4 }), q = line({ id: 'q', laid: false }); assert.deepEqual(looks(s), looks(line())); assert.deepEqual(inOrder([s, q]).map((l) => l.id), inOrder([line({ id: 's' }), q]).map((l) => l.id));
    assert.deepEqual([edgeFeet([s, q]).ties, edgeFeet([s, q]).grey, edgeFeet([line()]).ties], [30, 30, 0]); assert.match(edgeSays([line(), s]), /^Roof edges 2 walks saw: .* 30 ft of it by walks not moved .* stand well where they are\.$/); assert.deepEqual(looks(line({ laid: false, stands: null })), looks(q)); }
}
{
  const L2 = [line(), line({ id: 'w4:1', walk: 'w4', laid: false }), line({ id: 'w1:2', earlier: 'x', runs: [run('depth', 0, 5, { beside: 'w1:1' })] })], c = edgeFeet(L2);
  assert.deepEqual([c.depth, c.carried, c.between, c.walks, c.lines, c.grey, c.beside, c.earlier], [29, 32, 4, 2, 3, 30, 5, 5]);
  assert.match(edgeSays(L2), /^Roof edges 2 walks saw: 29 ft measured .* 32 ft carried on .* 4 ft over a gap .* 30 ft .*grey.* 5 ft .*red mark.* 5 ft kept from an earlier update/);
  assert.equal(edgeSays([line()]), 'Roof edges one walk saw: 12 ft measured (full lines), 16 ft carried on by the photos (dashes), 2 ft over a gap (dots).');
}
{
  // AN END'S HEIGHT: `over` on the middle height of the ground points (used 1) within 6 ft of it, the nearest one's where
  // there is none; never the lidar's own metres (a[2] is 200). Points in cm from the file's middle [1.5, -2].
  const P = [[0, 0, 40, 1], [100, 50, 60, 1], [-120, 0, 50, 1], [30, 0, 900, 2], [10, 10, -700, 0], [150, 150, 5000, 1], [1500, 0, -30, 1], [2600, 0, 77, 1]];
  const T = { hdr: { middle: [1.5, -2] }, pos: new Int16Array(P.flatMap((p) => p.slice(0, 3))), used: new Uint8Array(P.map((p) => p[3])) };
  const near = (got, want) => got.forEach((v, i) => assert.ok(Math.abs(v - want[i]) < 1e-9, `${got} for ${want}`));
  near(edgeHeights(T, [line()])[0], [2.8 + 0.5, 2.9 - 0.3]);       // (a: 40, 60 and 50 cm; the wall's point, the one not used and the one 7 ft off do not speak. b: none in 6 ft, the nearest is 19 ft on)
  near(edgeHeights(T, [line({ over: [null, 2.9], b: [1.5 + 30 * FOOT, -2, 201] })])[0], [2.6 - 1, 2.6]);   // one end not told: by the line's own rise
  assert.deepEqual(edgeHeights(T, [line({ over: null }), line({ over: [null, null] })]), [null, null]);
  assert.equal(edgeHeights({ ...T, used: new Uint8Array(P.length) }, [line()])[0][0], 2.8, 'no ground at all: over the page\'s own zero');
}
{
  // the site keeps the part and no browser does
  assert.ok(PART.test('roof-edges.json') && !PART.test('roof-edges-1.json') && !PART.test('roof-edges.bin'));
  const kept = { body: '{}', size: 2, etag: 'e' }, env = { TWIN: { get: async (k) => (k === 'twins/w1/roof-edges.json' ? kept : null) } }, url = new URL('https://x/api/scan/twin?walk=w1&part=roof-edges.json');
  const res = await twin(new Request(url), env, url, { isAdmin: async () => true });
  assert.equal(res.status, 200); assert.match(res.headers.get('Cache-Control'), /no-store/);
  // ...and hands it to nobody who is not signed in as the admin, by the walk or with the map's plants; nor is its home (roof-edges/<map>.json) a part that can be asked for
  const seen = [], shut = { TWIN: { get: async (k) => { seen.push(k); return kept; } } }, isAdmin = async () => false;
  const no = await twin(new Request(url), shut, url, { isAdmin }), pu = new URL('https://x/api/scan/plants?map=-90,40'), np = await plants(new Request(pu), shut, pu, { isAdmin });
  for (const r of [no, np]) { assert.equal(r.status, 404); assert.match(r.headers.get('Cache-Control'), /no-store/); }
  assert.deepEqual(seen, []); assert.ok(!PART.test('roof-edges/-90,40.json'));
}
console.log('together.test.js: ok');
