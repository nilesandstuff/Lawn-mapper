// THE FILE OF EVERY WALK TOGETHER (scan/public/together-file.js), read as surfaces.py write_cloud lays it out:
// odd lengths everywhere, so every 4-byte boundary is tested. node scan/test/together.test.js
import assert from 'node:assert/strict';
import { gzipSync } from 'node:zlib';
import { readFileSync } from 'node:fs';
import { parseTogether, readTogether } from '../public/together-file.js';
import { edgeLines, along, strokes, inOrder, besides, looks, edgeFeet, edgeSays, edgeHeights, FOOT } from '../public/roof-edges.js';
import { AS_IS, LOOSE, OFFERED, WORDS, groundChoice, laid, standing, truerGround } from '../public/together-ground.js';
import { MAKES, drawn, groundSheet, heightAt, plates, pressed, tints } from '../public/ground-sheet.js';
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

// THE GROUND AS ONE SURFACE, ON THE PAGE (public/together-ground.js; docs/TWIN-TUNING.md 6.122 (5), (13), (14)). A made-up yard of 20 x 20 ft, two walks
{
  // the file's own two words, both of them, and no other: the bench's nulls and a file of today's ground get no choice
  assert.ok(truerGround({ under: 'sheet', heights: 'own-heights' })); for (const h of [null, {}, { under: 'sheet' }, { heights: 'own-heights' }, { under: 'half', heights: 'own-heights' }, { under: 'at44', heights: 'own-heights' }, { under: 'sheet', heights: 'own-heights=against' }]) assert.ok(!truerGround(h), JSON.stringify(h));
  // ...as the maker of the file writes them, and the bench's pair is the map's own file, byte for byte
  const py = (f) => readFileSync(new URL(`../tools/${f}`, import.meta.url), 'utf8'); assert.match(py('surfaces.py'), /hdr\["heights"\] = sorted\(HEIGHT_WORDS\)\[0\]/); assert.match(py('surfaces.py'), /hdr\["under"\] = u_\[0\]/); assert.match(py('eyes_pair.py'), /shutil\.copyfile\(f, os\.path\.join\(out, J\[k\]\["file"\]\)\)/);
}
{
  const N = 20, F = 0.3048, D = [], walks = []; let s = 7; const rnd = () => (s = (s * 48271) % 2147483647) / 2147483647, dot = (x, y, inch, kind = 1, used = 1, asked = 180, seen = 5) => D.push([x, y, inch, kind, used, asked, seen]);
  const walk = (id, f) => { const a = D.length; f(); walks.push({ id, start: a, n: D.length - a }); };
  walk('1', () => { for (let i = 0; i < 9000; i++) dot(0.05 + rnd() * 9.9, rnd() * N, rnd() * 10 - 5, 1, 1, i % 3 ? 180 : 40); for (let k = 0; k < 3; k++) dot(3.5, 3.5, 30, [1, 3, 4][k], 0); dot(3.5, 3.5, 30, 2, 0); dot(3.5, 3.5, 2, 6); dot(3.5, 3.5, -6, 4, 0); dot(3.5, 3.5, 40, 1, 1); for (let k = 0; k < 5; k++) dot(6.5, 6.5, -20, 1, 0); });      // named ground 30 in up; a low plant there; a trunk's foot; paving not used 6 in under; ground used and far off; a lower floor under one square
  walk('2', () => { for (let i = 0; i < 3000; i++) dot(6.05 + rnd() * 7.9, rnd() * N, rnd() * 10 - 5, 1, 1, 255, 2); });      // (its own side: nobody else looked)
  const n = D.length, grid = { i0: 3, j0: -4, w: N, h: N, cellM: F }, middle = [0.21, -0.37], T = { hdr: { n, grid, middle }, walks, pos: new Int16Array(n * 3), col: new Uint8Array(n * 4), used: new Uint8Array(n), seen: new Uint8Array(n), asked: new Uint8Array(n) };
  D.forEach(([x, y, z, k, u, a, e], i) => { T.pos.set([Math.round(100 * ((x + 3) * F - 0.21)), Math.round(100 * ((y - 4) * F + 0.37)), Math.round(z * 2.54)], i * 3); T.col.set([80 + (i % 9), 110 + (i % 4), i % 2 ? 50 : 61, k], i * 4); T.used[i] = u; T.asked[i] = a; T.seen[i] = e; });
  const G = groundSheet(T), P = plates(T, G), R = laid(T), m = R.tint.length / 3, a1 = walks[0].start + 9000;
  // P4: what the page draws is what the module says, and that is what the bench judged (its two steps, now taken in one going over the dots)
  const on = pressed(T, G, G.corner); assert.deepEqual([...G.on], [...on]); assert.deepEqual([...G.z], [...drawn(T, G, on, G.corner)]); for (let i = 0; i < n; i++) assert.ok(G.on[i] ? R.lay[i] === G.z[i] : R.lay[i] >= LOOSE);
  assert.deepEqual([0, 1, 2, 3, 4, 6].map((k) => R.lay[a1 + k]), [LOOSE, LOOSE, LOOSE, AS_IS, AS_IS, LOOSE], 'ground off the surface is loose; a plant and a trunk stay as they were'); assert.ok(G.on[a1 + 5], 'not used, named paving and near: pressed'); assert.deepEqual([...R.loose], [...R.lay.keys()].filter((i) => R.lay[i] === LOOSE));
  // the plates: one a piece but over the lower floor, half an inch under it, five corners each, in the middle colour of the dots that made it
  const has = [...P.keys()].filter((c) => P[c]), at = (k, j) => [...R.at.subarray(k * 15 + j * 3, k * 15 + j * 3 + 3)]; assert.equal(m, has.length); assert.ok(!P[6 * N + 6] && !Number.isNaN(G.mid[6 * N + 6]) && m > 250);
  has.forEach((c, k) => { const u = (c % N) + 3, v = Math.floor(c / N) - 4; for (const [j, du, dv] of [[0, 0, 0], [1, 1, 0], [2, 0, 1], [3, 1, 1], [4, 0.5, 0.5]]) { const [x, y, z] = at(k, j); assert.ok(Math.abs(x - ((u + du) * F - 0.21)) < 1e-5 && Math.abs(z + (v + dv) * F + 0.37) < 1e-5 && Math.abs(y * 100 + 1.27 - heightAt(G.corner, c, du, dv)) < 1e-3, `${c} ${j}`); } });
  const C = tints(T, G), only = tints(T, G, P), mid = (v) => { v.sort((a, b) => a - b); return Math.floor((v[(v.length - 1) >> 1] + v[v.length >> 1]) / 2); };
  for (const c of [0, 25, 6 * N + 6, 130, 218, 399]) { const d = [...Array(n).keys()].filter((i) => G.sort[i] === MAKES && G.sq[i] === c); for (let k = 0; k < 3; k++) { assert.equal(C[c * 3 + k], Number.isNaN(G.mid[c]) ? 0 : mid(d.map((i) => T.col[i * 4 + k])), `${c}`); assert.equal(only[c * 3 + k], P[c] ? C[c * 3 + k] : 0); } } has.forEach((c, k) => assert.deepEqual([...R.tint.subarray(k * 3, k * 3 + 3)], [...C.subarray(c * 3, c * 3 + 3)]));
  // a plate stands while a dot on it is drawn: with its walks ticked, its dots seen often enough, and for "only confirmed dots" one of them looked at by somebody else
  const count = (ticked, least = 0, sure = false) => standing(R, ticked, least, sure).length / 12, cols = (lo, hi) => has.filter((c) => c % N >= lo && c % N < hi).length;
  assert.equal(count([true, true]), m); assert.equal(count([false, false]), 0); assert.equal(count([true, false]), cols(0, 10)); assert.equal(count([false, true]), cols(6, 14)); assert.equal(count([true, true], 3), cols(0, 10)); assert.equal(count([true, true], 9), 0); assert.equal(count([true, true], 0, true), cols(0, 10), 'the other side was seen by one look alone');
  assert.deepEqual([...standing(R, [true, true], 0, false).subarray(0, 12)], [0, 1, 4, 1, 3, 4, 3, 2, 4, 2, 0, 4]);
}
{
  // off by default, and then nothing of it is there: the box is hidden until a file of that kind is on the stage, and the shader asks `lay` only when it is picked
  const src = (f) => readFileSync(new URL(`../public/${f}`, import.meta.url), 'utf8'), html = src('together.html'), view = src('together-view.js'), trial = src('together-trial.js'), g = src('together-ground.js');
  assert.match(html, /<div class="row" id="ground-row" hidden>/); assert.match(html, /<select id="ground">\s*<option value="dots">every dot<\/option>/); assert.match(view, /sheet: \{ value: 0 \}/); for (const l of view.split('\n')) if (/\blay\b/.test(l.replace(/\/\/.*$/, '').replace(/attribute float lay;/, ''))) assert.match(l, /sheet > 0\.5|onIt \? lay/, l);
  // of two maps the new one alone is offered it; a word given while it is on says so; and its file is read again by the very address it had
  assert.match(trial, /if \(k === 'b'\) ground\.offer\(/); assert.equal(trial.match(/ground\.offer\(/g).length, 1); assert.match(trial, /way = ground\.on\(\) \? 'surface' : ''/); assert.match(trial, /\.\.\.\(way \? \{ ground: way \} : \{\}\)/); assert.equal(trial.match(/\/api\/scan\/eyes\?/g).length, 1);
  // only the page's own two files know of it, and the worker's files are there
  for (const m of src('ground-worker.js').matchAll(/from '\/([a-z-]+\.js)'/g)) assert.ok(src(m[1]).length); assert.match(g, /from '\.\/ground-sheet\.js'/); assert.ok(g.includes("new Worker('/ground-worker.js', { type: 'module' })"));
}
// THE CHOICE ITSELF, on a page of nothing but its own boxes: who is offered it, what stands when nothing was picked, what the worker is handed, and what is left when it fails
{
  const page = () => { const M = new Map(), el = () => ({ hidden: true, textContent: '', value: 'dots', kids: [], on: {}, addEventListener(t, f) { this.on[t] = f; }, replaceChildren(...k) { this.kids = k; } }); return { q: (s) => { if (!M.has(s)) M.set(s, el()); return M.get(s); } }; };
  class Attr { constructor(a) { this.array = a; } onUpload() {} } class Geo { constructor() { this.attributes = {}; } setAttribute(k, v) { this.attributes[k] = v; } setIndex(v) { this.index = v; } setDrawRange() {} } class Thing { constructor(g, m) { this.geometry = g; this.material = m; this.kids = []; this.visible = true; } add(o) { this.kids.push(o); } }
  const THREE = { BufferAttribute: Attr, BufferGeometry: Geo, Points: Thing, Mesh: Thing, Sphere: class {}, ShaderMaterial: class { constructor(o) { Object.assign(this, o); } clone() { return { ...this }; } } };
  const was = { document: globalThis.document, Worker: globalThis.Worker }, truer = { n: 3, under: 'sheet', heights: 'own-heights', grid: 'the grid', middle: 'the middle' }, tick = (ms = 0) => new Promise((ok) => setTimeout(ok, ms));
  const made = (offered = true) => { const P = page(), jobs = [], said = [], ways = [], uni = { smin: { value: 0 }, doubt: { value: 0 } }; globalThis.document = { querySelector: P.q, createElement: () => ({}) }; globalThis.Worker = class { constructor(u) { assert.equal(u, '/ground-worker.js'); jobs.push(this); } postMessage(m) { this.got = m; } terminate() { this.ended = true; } };
    const C = groundChoice({ offered, THREE, uni, tell: (t) => { said.push(t); P.q('#status').textContent = t || 'the page\'s own words'; }, changed: () => ways.push(C.on()) }), pick = (v) => { P.q('#ground').value = v; P.q('#ground').on.change({ target: { value: v } }); };
    const map = () => ({ sheet: { value: 0 }, plates: null, group: new Thing(), walks: [0, 1].map(() => ({ pts: new Thing(new Geo(), new THREE.ShaderMaterial({ uniforms: {} })) })) }), seen = () => P.q('#ground-say').kids.filter((k) => k.className === 'on').map((k) => k.textContent).join(); return { P, C, jobs, said, ways, pick, map, seen }; };
  const out = () => ({ lay: new Int16Array(3), loose: new Uint32Array([0]), at: new Float32Array(30), tint: new Uint8Array(6), seen: new Uint8Array([5, 0, 0, 5]), sure: new Uint8Array([5, 0, 0, 0]), many: 2, walks: [{ start: 0, n: 2 }, { start: 2, n: 1 }] });
  try {
    // a file without the two words: no box, no line, nothing worked out whatever is picked
    for (const h of [{}, { ...truer, under: 'at44' }, { ...truer, heights: undefined }]) { const { P, C, jobs, pick, map } = made(), L = map(); C.offer(L, h, { file: 'u', trial: true }); C.show(L); for (const b of ['#ground-box', '#ground-row', '#ground-say', '#ground-more']) assert.equal(P.q(b).hidden, true, b); pick('one'); assert.equal(jobs.length, 0); assert.equal(C.on(), false); assert.equal(L.sheet.value, 0); }
    // held back (OFFERED, 6.126 (12)): as the page calls it, no file is offered the choice, whatever its header says
    { const { P, C, jobs, pick, map } = made(OFFERED), L = map(); assert.equal(OFFERED, false); C.offer(L, truer, { file: 'u', trial: true }); C.show(L); assert.equal(P.q('#ground-box').hidden, true); pick('one'); assert.equal(jobs.length, 0); assert.equal(C.on(), false); }
    assert.ok(!/offered/.test(readFileSync(new URL('../public/together-view.js', import.meta.url), 'utf8').split('\n').find((l) => l.includes('groundChoice({'))), 'the page takes it as it stands there');
    // of two maps: the box on the new one alone; off, and nothing asked of the phone, until it is picked; the worker gets that map's own address
    const { P, C, jobs, said, ways, pick, map, seen } = made(), a = map(), b = map(); C.show(a); assert.equal(P.q('#ground-box').hidden, true); C.offer(b, truer, { file: 'the new map', free: () => {}, trial: true }); C.show(b); assert.equal(P.q('#ground-box').hidden, false); assert.equal(P.q('#ground-say').hidden, true); await tick(); assert.deepEqual([jobs.length, C.on(), b.sheet.value, ways.length], [0, false, 0, 0]);
    // it fails before it began: the signal is named and not the phone; while it works: the phone. Either way every dot again
    pick('one'); assert.deepEqual(jobs[0].got, { url: 'the new map' }); assert.equal(C.on(), false, 'not before it is worked out'); jobs[0].onerror({}); await tick(); assert.deepEqual([said.at(-1), P.q('#ground').value, C.on(), b.sheet.value], [WORDS.notCome, 'dots', false, 0]); assert.match(WORDS.notCome, /no signal/); assert.equal(P.q('#ground-say').hidden, true, 'not picked any more');
    pick('one'); assert.equal(said.at(-1), '', 'what was said of the failure goes with the next try'); jobs[1].onmessage({ data: { begun: true } }); jobs[1].onerror({}); await tick(); assert.match(said.at(-1), /the phone stopped it/); assert.equal(C.on(), false); pick('one'); jobs[2].onmessage({ data: { error: 'no such thing' } }); await tick(); assert.match(said.at(-1), /\(no such thing\)/);
    // it comes at last: nothing of the failure or the waiting is left standing
    pick('one'); await tick(300); assert.deepEqual([said.at(-1), seen()], [WORDS.work, WORDS.work], 'it is long about it, and says so'); jobs[3].onmessage({ data: { begun: true } }); jobs[3].onmessage({ data: out() }); await tick(); assert.equal(P.q('#status').textContent, 'the page\'s own words'); assert.deepEqual([C.on(), b.sheet.value, a.sheet.value, b.plates.visible, ways.join(), jobs.every((j) => j.ended)], [true, 1, 0, true, 'true', true]);
    // two maps: every text stands in the line on either, one of them seen, so it is as high on both; and both say what a word given now is kept as
    const texts = () => P.q('#ground-say').kids.map((k) => k.textContent).join('|'), t = texts(); assert.equal(seen(), WORDS.whatTrial); C.show(a); assert.equal(seen(), WORDS.other); assert.equal(texts(), t); assert.equal(P.q('#ground-say').hidden, false); assert.equal(P.q('#ground-box').hidden, true); assert.ok(C.on(), 'still on while today\'s map is looked at'); for (const w of [WORDS.whatTrial, WORDS.other]) assert.match(w, /What you say now is kept as said of/); C.show(b);
    // the plates: counted once a tap, and not at all while every dot is drawn; but right again when it is picked anew
    const plates = () => b.plates.geometry.index.array.length / 12; assert.equal(plates(), 2); let i0 = b.plates.geometry.index, n = 0; const now = () => { if (b.plates.geometry.index !== i0) n++; i0 = b.plates.geometry.index; }; for (const w of b.walks) { w.pts.visible = false; C.refresh(); now(); } assert.equal(n, 0); await tick(); now(); assert.deepEqual([n, plates()], [1, 0]);
    b.walks[0].pts.visible = true; C.refresh(); await tick(); assert.equal(plates(), 1); now(); pick('dots'); assert.deepEqual([C.on(), b.sheet.value, b.plates.visible, ways.join()], [false, 0, false, 'true,false']); n = 0; b.walks[1].pts.visible = true; C.refresh(); await tick(); now(); assert.equal(n, 0, 'not counted while it is not seen'); pick('one'); assert.equal(plates(), 2); assert.equal(jobs.length, 4, 'worked out once');
    // the page's words are true of every faint dot: also of ground that got no surface
    assert.match(WORDS.more, /too few dots or too scattered/); assert.match(WORDS.more, /whatever "Doubtful dots" says/);
  } finally { Object.assign(globalThis, was); }
}
{
  // WHICH DOTS EACH OF THE TWO DRAWINGS SHOWS, AND HOW HIGH: the shader's own lines, read out of the page and reckoned here (`sheet` 0 off, 1 the surface's drawing, 2 the loose dots')
  const view = readFileSync(new URL('../public/together-view.js', import.meta.url), 'utf8'), one = (re) => { const m = view.match(re); assert.ok(m, String(re)); return m[1]; };
  const on = one(/bool (onIt = [^;]+);/), at = one(/vec3 p = vec3\(position\.x, ([^;]+), -position\.y\) \* 0\.01;/), gone = one(/bool gone = ([^;]+);/), big = one(/gl_PointSize = clamp\(size \* px \* \(([^;]+)\) \/ max\(d, 0\.4\)/);
  const f = new Function('sheet', 'lay', 'asked', 'doubt', `const ${on}; const position = { z: 777 }, usedOnly = 0, kept = true, over = 0, hmax = 1e6, seen = 5, smin = 0, d = 9, heard = 1; const weak = asked < 99.5 && !onIt, once = asked > 200.5 && heard > 0.5 && doubt < 0.5 && !onIt && !loose; return [!(${gone}), ${at}, ${big}];`), abs = Math.abs; globalThis.abs = abs;
  try {
    for (const lay of [-50, 120, LOOSE, AS_IS]) assert.deepEqual(f(0, lay, 180, 0), [true, 777, 3], `off: every dot, where it lies (${lay})`);
    assert.deepEqual(f(1, 120, 180, 0), [true, 120, 3]); assert.deepEqual(f(1, 120, 20, 0), [true, 120, 3], 'pressed: whole, its doubt was of its height'); assert.deepEqual(f(1, LOOSE, 180, 0)[0], false, 'loose ground is left to the other drawing'); assert.deepEqual(f(1, AS_IS, 180, 0), [true, 777, 3], 'a tree or a wall: as ever');
    assert.deepEqual([f(2, 120, 180, 0)[0], f(2, AS_IS, 180, 0)[0]], [false, false]); assert.deepEqual(f(2, LOOSE, 180, 0), [true, 777, 1], 'loose: where it lies, and small'); assert.deepEqual(f(2, LOOSE, 180, 1), [true, 777, 3]);
  } finally { delete globalThis.abs; }
  // the trial hands over the new map's own file, and keeps a word with the way the ground was drawn
  const trial = readFileSync(new URL('../public/together-trial.js', import.meta.url), 'utf8'); assert.match(trial, /ground\.offer\(L, M\.hdr, \{ file: fileOf\(T\.b\.file\), free: gone, trial: true \}\)/); assert.match(trial, /looksOf\(keep\.entries\(\), T\.id, way\)/);
}
console.log('together.test.js: ok');
