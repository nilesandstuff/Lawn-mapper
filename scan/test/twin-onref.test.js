import assert from 'node:assert/strict';
import { mkdirSync, mkdtempSync, writeFileSync, readFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { borneOut, eachSaid, m4Of, moveTwin, nearestOf, cornersPlacer, byCorners } from '../tools/twin-onref.mjs';
import { place } from '../lib/walkref.js';

const T = { theta: 0.6, tx: 4, ty: -3, s: 1.04 };
// a point and the camera at (1, 1.5, -2) in the session; a picture there, kept the app's way (session to camera)
const d = mkdtempSync(join(tmpdir(), 'onref-'));
writeFileSync(join(d, 'cloud-0000.bin'), Buffer.from(Float32Array.from([0, 5, 2, 0.8, -6, -1.2]).buffer));
writeFileSync(join(d, 'track-0000.bin'), Buffer.from(Float32Array.from([1, 5, 1, 1.5, -2, 0, 0, 0, 1, 0]).buffer));
const c2w = [1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1, 0, 1, 1.5, -2, 1];                 // facing -z, at the camera's place
const view = [1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1, 0, -1, -1.5, 2, 1];               // its inverse: what the app keeps
writeFileSync(join(d, 'keys-0000.json'), JSON.stringify([{ t: 1, odo: 5, view }]));
// a wall ARCore found (planes.json, bridge 10): moved like the points
writeFileSync(join(d, 'planes.json'), JSON.stringify({ v: 1, planes: [[7, 2, 0, [2, 0, -6, 3, 0, -6, 3, 2, -6]]] }));
// THE NEAR LOOKS (bridge 13) have the frame's own clock (ms), not the track's seconds: set on it by place, then moved
// with their moment's stretch. A track of 40 records along a line, the looks 500 s off on their own clock.
{
  const tr = [], looks = [];
  for (let i = 0; i < 40; i++) tr.push(10 + i * 0.2, 5 + i * 0.1, 1 + i * 0.1, 1.5, -2, 0, 0, 0, 1, 0);
  writeFileSync(join(d, 'track-0001.bin'), Buffer.from(Float32Array.from(tr).buffer));
  for (let i = 0; i < 40; i++) looks.push([(10 + i * 0.2 + 500) * 1000, 1 + i * 0.1, 1.5, -2, [8, -24, 250, 9]]);   // a square at x 2.125, z -5.875, 0.25 m up
  writeFileSync(join(d, 'near-0000.json'), JSON.stringify({ v: 1, cellM: 0.25, looks }));
}
const r = moveTwin(d, () => T);
{
  const j = JSON.parse(readFileSync(join(d, 'near-0000.json'), 'utf8'));
  assert.equal(j.moved, true); assert.equal(r.looks, 40); assert.ok(Math.abs(r.clockOff + 500) < 0.3, `the clocks set on one another (${r.clockOff})`);
  const [se, sn] = place(T, 2.125, 5.875), q = j.looks[0][4];
  assert.ok(Math.abs(q[0] / 1000 - se) < 2e-3 && Math.abs(-q[1] / 1000 - sn) < 2e-3 && q[2] === Math.round(250 * 1.04) && q[3] === 9, `a look's square on the map (${q})`);
}
assert.equal(r.planes, 1, 'the plane moved');
{ const pl = JSON.parse(readFileSync(join(d, 'planes.json'), 'utf8')).planes[0]; const [pe, pn] = place(T, 2, 6); assert.ok(pl[0] === 7 && pl[1] === 2 && Math.abs(pl[3][0] - pe) < 1e-3 && Math.abs(-pl[3][2] - pn) < 1e-3 && Math.abs(pl[3][7] - 2 * 1.04) < 1e-3, `the plane on the map (${pl[3]})`); }
assert.equal(r.pts, 1); assert.equal(r.keys, 1); assert.equal(r.appWay, true, 'the app\'s way found from the track');
const f32 = (f) => { const b = readFileSync(join(d, f)); return new Float32Array(b.buffer.slice(b.byteOffset, b.byteOffset + b.byteLength)); };
const a = f32('cloud-0000.bin');
const [e, n] = place(T, 2, 6);
assert.ok(Math.abs(a[2] - e) < 1e-4 && Math.abs(-a[4] - n) < 1e-4, `the point on the map (${a[2]}, ${-a[4]} against ${e}, ${n})`);
assert.ok(Math.abs(a[3] - 0.8 * 1.04) < 1e-5 && Math.abs(a[5] + 1.2 * 1.04) < 1e-5, 'its height and its ground stretched alike');
const tr = f32('track-0000.bin');
const k = JSON.parse(readFileSync(join(d, 'keys-0000.json'), 'utf8'))[0];
// the picture's camera, read back the app's way (the inverse of its view), sits where the moved track says
const inv = (m) => { // rigid-with-scale inverse is enough to read the place: solve V * p = 0
  const A = [[m[0], m[4], m[8]], [m[1], m[5], m[9]], [m[2], m[6], m[10]]], b = [-m[12], -m[13], -m[14]];
  const det = (M) => M[0][0] * (M[1][1] * M[2][2] - M[1][2] * M[2][1]) - M[0][1] * (M[1][0] * M[2][2] - M[1][2] * M[2][0]) + M[0][2] * (M[1][0] * M[2][1] - M[1][1] * M[2][0]);
  const D = det(A); return [0, 1, 2].map((c) => det(A.map((row, i) => row.map((v, j) => (j === c ? b[i] : v)))) / D); };
const cam = inv(k.view);
assert.ok(Math.hypot(cam[0] - tr[2], cam[1] - tr[3], cam[2] - tr[4]) < 1e-4, `the picture's camera on the moved track (${cam} vs ${[tr[2], tr[3], tr[4]]})`);
// A PLACING THAT CARRIES A HEIGHT (up, 2026-12-23): every height of the walk by so much more, nothing else moved
{
  const go = (up) => {
    const q = mkdtempSync(join(tmpdir(), 'onref-'));
    writeFileSync(join(q, 'cloud-0000.bin'), Buffer.from(Float32Array.from([0, 5, 2, 0.8, -6, -1.2]).buffer));
    const tr = [], looks = [], feet = [];
    for (let i = 0; i < 40; i++) { tr.push(1 + i * 0.2, 5 + i * 0.1, 1 + i * 0.1, 1.5, -2, 0, 0, 0, 1, 0); looks.push([(1 + i * 0.2) * 1000, 1 + i * 0.1, 1.5, -2, [8, -24, 250, 9]]); feet.push([(1 + i * 0.2) * 1000, 1 + i * 0.1, 1.5, -2, [[0.5, 0.5, 1, 0.1, -3, 4, 1.4, 0.12, null]]]); }
    writeFileSync(join(q, 'track-0000.bin'), Buffer.from(Float32Array.from(tr).buffer));
    writeFileSync(join(q, 'near-0000.json'), JSON.stringify({ v: 1, cellM: 0.25, looks }));
    writeFileSync(join(q, 'feet-0000.json'), JSON.stringify({ v: 1, feet }));
    writeFileSync(join(q, 'pts-0000.json'), JSON.stringify({ v: 1, points: [[3, 1, 0.4, -2, 0.9, 5, 0, 2000]] }));
    writeFileSync(join(q, 'keys-0000.json'), JSON.stringify([{ t: 1, odo: 5, view }]));
    writeFileSync(join(q, 'planes.json'), JSON.stringify({ v: 1, planes: [[7, 2, 0, [2, 0, -6, 3, 0, -6, 3, 2, -6]]] }));
    moveTwin(q, () => (up == null ? T : { ...T, up }));
    const read = (f) => readFileSync(join(q, f)), bin = (f) => { const b = read(f); return [...new Float32Array(b.buffer.slice(b.byteOffset, b.byteOffset + b.byteLength))]; }, js = (f) => JSON.parse(String(read(f)));
    const c = bin('cloud-0000.bin'), t = bin('track-0000.bin'), l = js('near-0000.json').looks[0], f = js('feet-0000.json').feet[0], p = js('pts-0000.json').points[0], pl = js('planes.json').planes[0][3], cam = inv(js('keys-0000.json')[0].view);
    return { high: [c[3], c[5], t[3], l[2], l[4][2] / 1000, f[2], f[4][0][3], f[4][0][7], p[2], pl[1], pl[7], cam[1]], wide: [c[2], c[4], t[2], t[4], l[1], l[3], l[4][0], l[4][1], f[1], f[4][0][2], f[4][0][6], p[1], pl[0], pl[2], cam[0], cam[2]] };
  };
  const a0 = go(null), a1 = go(0.5), az = go(0);
  assert.deepEqual(az, a0, 'none and nought are the same');
  a1.high.forEach((v, i) => assert.ok(Math.abs(v - a0.high[i] - 0.5) < 1.1e-3, `height ${i} up by the placing's own (${a0.high[i]} to ${v})`));
  // the stretch nearest in metres walked brings its own height with it; one without any brings none
  const at = nearestOf([{ c: 10, M: T, up: 0.2 }, { c: 20, M: T }]);
  assert.equal(at(12).up, 0.2); assert.equal(at(19).up, undefined); assert.equal(at(19), T); assert.equal(at(60), null);
  a1.wide.forEach((v, i) => assert.ok(Math.abs(v - a0.wide[i]) < 1e-6, `place ${i} not moved by a height`));
}
// A WALK PLACED BY ITS OWN CORNERS, A STRETCH AT A TIME (the owner's rule of 2026-12-07)
{
  const corner = { a: [0, 0], b: [10, 0], c: [10, 8], d: [0, 8], e: [5, 12] };
  const mk = (id, odo, shift = 0, off = [0, 0]) => ({ id, odo, map: corner[id], ar: [corner[id][0] + shift + off[0], corner[id][1] + off[1]] });
  const near = (T, u, v, e, n) => { const [x, y] = place(T, u, v); return Math.hypot(x - e, y - n) < 0.05; };
  // 1. THE TRACK JUMPS 12 m LATE: the corners marked again say so. Before the jump by the early marks, after it by the
  //    late ones; only the stretch between the last early mark and the first late one is not placed.
  {
    const at = cornersPlacer([mk('a', 5), mk('b', 20), mk('c', 35), mk('a', 205, 12), mk('b', 220, 12), mk('c', 235, 12)]);
    assert.ok(near(at(20), 5, 4, 5, 4) && near(at(220), 17, 4, 5, 4), 'each side of the jump by its own marks');
    assert.equal(at(120), null, 'between the last mark before the jump and the first after it: not placed');
    assert.ok(at(0) && at(600), 'before the first mark and after the last: placed');
    assert.equal(at.groups.length, 2); assert.deepEqual(at.left, []);
  }
  // 2. NO REACH: a deep back yard, the corners all marked in the first 40 m, then 300 m of walking. All of it is placed.
  {
    const at = cornersPlacer([mk('a', 5), mk('b', 20), mk('c', 35)]);
    assert.ok(near(at(340), 3, 30, 3, 30), 'far from every mark, the walk is still placed by the marks it has');
  }
  // 3. A WRONG CORNER AIMED AT: one mark 3 m off among four that agree within inches. It is left out by itself.
  {
    const at = cornersPlacer([mk('a', 5), mk('b', 20), mk('c', 35, 0, [3, 0]), mk('d', 50), mk('e', 65), mk('a', 90)]);
    assert.deepEqual(at.left, ['c']); assert.equal(at.groups.length, 1);
    assert.ok(near(at(35), 5, 4, 5, 4), 'the others stand, and place the walk where the wrong mark was made');
  }
  // 4. MANY CORNERS, EACH A LITTLE OFF, AND SLOW DRIFT: five corners marked twice round, the phone's track sliding 4 cm
  //    a mark (0.36 m by the last): no single mark vetoes; one group, nothing left out.
  {
    const ids = ['a', 'b', 'c', 'd', 'e', 'a', 'b', 'c', 'd', 'e'];
    const at = cornersPlacer(ids.map((id, i) => mk(id, 10 + 25 * i, 0.04 * i, [0.05 * ((i % 3) - 1), 0.05 * ((i % 2) ? 1 : -1)])));
    assert.equal(at.groups.length, 1); assert.deepEqual(at.left, []);
  }
  // 5. the last mark of a walk far off, with nothing after it to say which: taken as a jump somewhere since the last
  //    mark that agreed; the walk up to that mark is kept, the rest (one mark cannot place it) is not
  {
    const at = cornersPlacer([mk('a', 5), mk('b', 20), mk('c', 35), mk('a', 300, 12)]);
    assert.ok(at(0) && at(35), 'up to the last mark that agrees: placed'); assert.equal(at(100), null, 'where the jump fell between the two is not known: not placed'); assert.equal(at(400), null);
  }
}
// A WALK SO PLACED SAYS HOW MUCH IT WAS STRETCHED (2026-12-23, docs/TWIN-TUNING.md 3): the phone 4% short, a jump late. The
// scale is kept for the pictures' depth, which is cast in the phone's metres: a thing 4 m before a camera must land where
// the walk's own point of it does. TUNE_OLD=castscale: the file to the byte as it was
{
  const corner = { a: [0, 0], b: [12, 0], c: [12, 10], d: [0, 10] }, s = 1.04;
  const mk = (id, odo, shift = 0) => ({ id, kind: 'ref', odo, map: corner[id], ar: [corner[id][0] / s + shift, corner[id][1] / s] });
  const marks = [mk('a', 5), mk('b', 30), mk('c', 55), mk('d', 80), mk('a', 305, 12), mk('b', 330, 12), mk('c', 355, 12), mk('d', 380, 12)];
  const make = () => {
    const x = mkdtempSync(join(tmpdir(), 'bycorners-')), tr = [];
    for (let i = 0; i < 400; i++) tr.push(i * 0.5, i, 3, 1.5, -3, 0, 0, 0, 1, 0);
    writeFileSync(join(x, 'track-0000.bin'), Buffer.from(Float32Array.from(tr).buffer));
    // a point 4 m ahead (north) of the camera at (3, 1.5, -3), 20 m into the walk: its ground a column's (5 cm steps); then
    // the same with the crosshair's average under it
    writeFileSync(join(x, 'cloud-0000.bin'), Buffer.from(Float32Array.from([10, 20, 3, 1.5, -7, 0.075, 10, 20, 3, 1.5, -7, 0.0813]).buffer));
    writeFileSync(join(x, 'keys-0000.json'), JSON.stringify([{ name: 'key-0000.jpg', t: 10, odo: 20, view: [1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1, 0, -3, -1.5, 3, 1] }]));
    return x;
  };
  const x = make(), say = console.log; let line = '';
  console.log = (l) => { line += l; };
  try { assert.equal(byCorners(x, marks, { n: 4 }, { closing: null }, 'a test'), true); } finally { console.log = say; }
  const fit = JSON.parse(readFileSync(join(x, 'fit.json'), 'utf8'));
  assert.ok(Math.abs(fit.castScale - s) < 1e-3, `the stretch is said (${fit.castScale})`); assert.ok(/stretched 4\.0%/.test(line) && !/-?\d+\.\d{3,}/.test(line), line);
  const b = readFileSync(join(x, 'cloud-0000.bin')), p = new Float32Array(b.buffer.slice(b.byteOffset, b.byteOffset + 24));
  const cam = inv(JSON.parse(readFileSync(join(x, 'keys-0000.json'), 'utf8'))[0].view);
  assert.ok(Math.abs(Math.hypot(p[2] - cam[0], p[3] - cam[1], p[4] - cam[2]) - 4 * fit.castScale) < 2e-3, 'the picture\'s own 4 m, stretched, reach the walk\'s own point');
  assert.deepEqual([...readFileSync(join(x, 'ground-own.bin'))], [1, 0], 'whose ground each point carries, told by the 5 cm steps');
  const y = make(); process.env.TUNE_OLD = 'castscale'; console.log = () => {};
  try { byCorners(y, marks, { n: 4 }, { closing: null }, 'a test'); } finally { console.log = say; delete process.env.TUNE_OLD; }
  const { castScale, ...rest } = fit; void castScale;
  assert.equal(readFileSync(join(y, 'fit.json'), 'utf8'), JSON.stringify(rest), 'turned back: no stretch said, the rest the same');
  for (const f of ['cloud-0000.bin', 'track-0000.bin', 'keys-0000.json']) assert.ok(readFileSync(join(x, f)).equals(readFileSync(join(y, f))), `${f} the same either way`);
}
// WHOSE GROUND A POINT CARRIES, ON POINTS THE APP'S OWN CODE WROTE (locate.js addDepth, twin.js addPoints), 58 m under the
// session's zero, where a stored height is coarsest: every column's floor is told from the crosshair's average
{
  const { newLocate, noteGround, addDepth } = await import('../lib/locate.js'), { newTwin, addPoints, flush } = await import('../lib/twin.js');
  const L = newLocate(), tw = newTwin({ walk: '1', started: 0 }), dir = mkdtempSync(join(tmpdir(), 'own-')), want = []; let q = 7;
  const rnd = () => (q = (q * 16807) % 2147483647) / 2147483647, G = (x, z) => -58.2 + 0.1 * x - 0.05 * z;
  for (let k = 0; k < 60; k++) {
    const cam = { x: k / 5, y: G(k / 5, 0) + 1.4, z: 0 }; noteGround(L, G(cam.x + 1.5, 0) + 0.03 * (rnd() - 0.5));
    const some = (n) => Array.from({ length: n }, () => { const r = 1 + 14 * rnd(), a = 6.283 * rnd(), x = cam.x + r * Math.cos(a), z = r * Math.sin(a); return { x, z, y: G(x, z) + (rnd() < 0.5 ? 0 : 5 * rnd()) }; });
    const live = some(150), wide = some(50), n0 = tw.cloud.length; addDepth(L, live, k, cam, { standing: false }); addPoints(tw, k * 330, k, live, L.groundY, cam); addPoints(tw, k * 330, k, wide, L.groundY, cam);
    const of = new Map([...live, ...wide].map((p) => [`${p.x},${p.y}`, p]));
    for (let i = n0; i < tw.cloud.length; i += 6) { const p = of.get(`${tw.cloud[i + 2]},${tw.cloud[i + 3]}`); want.push(p.g != null && Math.abs(p.g - L.groundY) > 1e-9 ? 1 : 0); }
  }
  for (const f of flush(tw, 20000)) if (/^cloud/.test(f.name)) writeFileSync(join(dir, f.name), Buffer.from(f.body));
  moveTwin(dir, () => ({ theta: 0.4, tx: 90, ty: -30, s: 1.0437 }));
  const own = [...readFileSync(join(dir, 'ground-own.bin'))], floors = want.filter((v) => v).length;
  assert.equal(own.length, want.length); assert.ok(floors > 2000 && want.length - floors > 3000, 'both kinds are there');
  assert.equal(want.filter((v, i) => v && !own[i]).length, 0, 'no floor missed'); assert.ok(own.filter((v, i) => v && !want[i]).length <= 5, 'an average on a step by luck is rare');
}
void c2w; void m4Of;
console.log('twin-onref: ok');
// HELD TOGETHER only when it is on or on trial, and turned back by its word (hold.js; docs/TWIN-TUNING.md 6.7)
{ const { heldTogether, HOLD } = await import('../tools/twin-onref.mjs'), { mkdtempSync, writeFileSync } = await import('node:fs'), { tmpdir } = await import('node:os'), { join } = await import('node:path');
  const d = mkdtempSync(join(tmpdir(), 'hold-')), a = []; for (let i = 0; i < 1500; i++) { const h = i / 60; a.push(i / 5, i * 0.14, 10 * Math.sin(h), 1.4, 10 * Math.cos(h), 0, 0, 0, 1, 0); }
  writeFileSync(join(d, 'track-0000.bin'), Buffer.from(Float32Array.from(a).buffer));
  const w = Array.from({ length: 13 }, (_, i) => ({ c: 15 * (i + 1), M: { theta: 0, tx: i % 2 ? 0.3 : -0.3, ty: 0, s: 1 } }));
  assert.equal(heldTogether(w, d).held, HOLD);
  process.env.TUNE_NEW = 'hold'; const h = heldTogether(w, d); assert.ok(h.held && h.breaks === 0 && h.windows.every((x) => Math.abs(x.M.tx) < 0.15 && Math.abs(x.M.theta) < 0.02));
  process.env.TUNE_OLD = 'pool,hold'; assert.deepEqual(heldTogether(w, d).windows, w); delete process.env.TUNE_OLD; delete process.env.TUNE_NEW; }
console.log('twin-onref (stretches held together, on trial): ok');
// THE MOVE APART FROM THE MATCHING (--plan, --move; lay-walks.sh between them): the walk goes where the onref.json beside it says, heights
// and all, whoever wrote it; its size is said; the mended grids are laid over the old ones and nothing new is put in; and it is moved once
{ const { moveOnto } = await import('../tools/twin-onref.mjs'), { mkdtempSync, writeFileSync, readFileSync, existsSync } = await import('node:fs'), { tmpdir } = await import('node:os'), { join } = await import('node:path');
  const d = mkdtempSync(join(tmpdir(), 'onto-')), m = mkdtempSync(join(tmpdir(), 'mend-')), tr = [], say = console.log, said = [];
  for (let i = 0; i < 300; i++) tr.push(i / 5, i * 0.2, i * 0.2, 1.4, 0, 0, 0, 0, 1, 0);
  writeFileSync(join(d, 'track-0000.bin'), Buffer.from(Float32Array.from(tr).buffer));
  writeFileSync(join(d, 'cloud-0000.bin'), Buffer.from(Float32Array.from([2, 5, 1, 2, -3, 0, 40, 55, 1, 2, -3, 0]).buffer));
  writeFileSync(join(d, 'onref.json'), JSON.stringify({ v: 1, by: 'a test', reachM: 30, windows: [{ c: 5, M: { theta: 0, tx: 10, ty: 20, s: 1.02 }, up: 0.5 }, { c: 50, M: { theta: Math.PI / 2, tx: 0, ty: 0, s: 1.02 } }], fallback: null, n: 3, worstM: 0.1 }));
  writeFileSync(join(d, 'key-0001.rdepth'), 'old'); writeFileSync(join(d, 'key-0001.jpg'), 'photo'); writeFileSync(join(m, 'key-0001.rdepth'), 'mended'); writeFileSync(join(m, 'key-0002.rdepth'), 'not the walk\'s'); writeFileSync(join(m, 'key-0001.jpg'), 'no');
  console.log = (l) => said.push(l); try { moveOnto(d, m); } finally { console.log = say; }
  const b = readFileSync(join(d, 'cloud-0000.bin')), p = [...new Float32Array(b.buffer.slice(b.byteOffset, b.byteOffset + 48))], near = (a, e) => Math.abs(a - e) < 1e-4;
  assert.ok(near(p[2], 11.02) && near(p[3], 2.54) && near(p[4], -23.06) && near(p[5], 0.5), 'the first stretch: its shift, its size and its height');
  assert.ok(near(p[8], -3.06) && near(p[9], 2.04) && near(p[10], -1.02), 'the second: its turn, and no height of its own');
  const fit = JSON.parse(readFileSync(join(d, 'fit.json'), 'utf8')); assert.ok(fit.ok && fit.moved && fit.by === 'a test' && fit.castScale === 1.02 && fit.n === 3 && fit.T.s === 1);
  assert.equal(readFileSync(join(d, 'key-0001.rdepth'), 'utf8'), 'mended'); assert.equal(readFileSync(join(d, 'key-0001.jpg'), 'utf8'), 'photo'); assert.ok(!existsSync(join(d, 'key-0002.rdepth')));
  assert.ok(/2 stretches/.test(said[0]) && /^ {2}1 of its old/.test(said[1])); assert.throws(() => moveOnto(d), /moved already/); }
// WOULD THE UPDATE LEAVE IT WITH NO PLACE (--noplace, the word photoplace, 2026-12-26): asked by what the move itself asks, and nothing is written
{ const { noPlace } = await import('../tools/twin-onref.mjs'), { readdirSync } = await import('node:fs'), corner = { a: [0, 0], b: [12, 0], c: [12, 10], d: [0, 10] }, mk = (id, odo, shift = 0) => ({ id, kind: 'ref', odo, map: corner[id], ar: [corner[id][0] + shift, corner[id][1]] });
  const make = (marks, more = {}) => { const x = mkdtempSync(join(tmpdir(), 'noplace-')), tr = []; for (let i = 0; i < 400; i++) tr.push(i * 0.5, i, 3, 1.5, -3, 0, 0, 0, 1, 0); writeFileSync(join(x, 'track-0000.bin'), Buffer.from(Float32Array.from(tr).buffer)); writeFileSync(join(x, 'cloud-0000.bin'), 'x');
    for (let i = 0; i < 8; i++) writeFileSync(join(x, `key-000${i}.jpg`), 'x'); writeFileSync(join(x, 'live.json'), JSON.stringify({ marks })); for (const [f, o] of Object.entries(more)) writeFileSync(join(x, f), JSON.stringify(o)); return x; };
  const stretches = [mk('a', 5), mk('b', 30), mk('c', 55), mk('d', 80), mk('a', 305, 12), mk('b', 330, 12), mk('c', 355, 12), mk('d', 380, 12)], say = console.log, lost = make([]), own = make(stretches);
  assert.equal(noPlace(lost).lost, true); assert.equal(noPlace(make([mk('a', 5), mk('a', 30)])).lost, true, 'one corner places nothing'); assert.equal(noPlace(make([mk('a', 5), mk('b', 30)])).lost, false, 'two that agree do, today'); assert.deepEqual(readdirSync(lost).length, 11);
  assert.match(noPlace(own).why, /its own corners/); console.log = () => {}; try { assert.equal(byCorners(own, stretches, { n: 4 }, { closing: null }, 'a test'), true, 'and so the move does'); } finally { console.log = say; }
  assert.match(noPlace(make([], { 'onref.json': { windows: [{}] } })).why, /reference/); assert.match(noPlace(make([], { 'fit.json': { ok: true } })).why, /one fit/); const bare = mkdtempSync(join(tmpdir(), 'noplace-')); writeFileSync(join(bare, 'live.json'), '{}'); assert.match(noPlace(bare).why, /no photos/); }
console.log('twin-onref (the move apart from the matching): ok');
// a part of a laid walk nothing tied to the others (sd: null, which only the graph writes) is marked, and its height kept; a stretch of the reference (no sd at all) is not
{ const { nearestOf: near } = await import('../tools/twin-onref.mjs'), M = { theta: 0, tx: 1, ty: 2, s: 1 }, f = near([{ c: 10, M, up: 0.2, sd: 0.1 }, { c: 20, M, up: 0.3, sd: null }, { c: 30, M }]);
  assert.deepEqual([f(10).loose, f(20).loose, f(20).up, f(30).loose], [undefined, true, 0.3, undefined]); }
// NO WALK LOST BECAUSE ITS CORNERS DISAGREE WITH THE LIDAR (2026-12-25; docs/LIDAR-GATES.md rows 1 and 20), on made-up yards, the tool itself run on a
// walk's folder with its switches off and on (TUNE_NEW)
{
  const { spawnSync } = await import('node:child_process'), { existsSync } = await import('node:fs'), { buildRef, encodeRef, decodeRef } = await import('../lib/walkref.js'), { invert, compose } = await import('../lib/refkeep.js'), { carried } = await import('../tools/twin-onref.mjs');
  const rngOf = (seed) => { let q = seed * 7919 + 13; const r = () => (q = (q * 16807) % 2147483647) / 2147483647; r(); r(); return r; };
  /** A house, a fence, plants, sloping ground, 40 m across; another number, another yard */
  const yard = (seed) => {
    const r = rngOf(seed), g = () => Math.sqrt(-2 * Math.log(r() + 1e-12)) * Math.cos(6.283 * r()), S = [], G = [], sx = (r() - 0.5) * 0.08, sy = (r() - 0.5) * 0.08, H = (x, y) => sx * x + sy * y;
    const wall = (a, b, h) => { const L = Math.hypot(b[0] - a[0], b[1] - a[1]); for (let i = 0; i < L * 30; i++) { const f = r(), x = a[0] + (b[0] - a[0]) * f, y = a[1] + (b[1] - a[1]) * f; S.push([x, y, H(x, y) + 0.3 + r() * (h - 0.3)]); } };
    const w = 9 + r() * 7, d = 7 + r() * 5, x = 10 + r() * 6, y = 13 + r() * 6, ew = 3 + r() * 3, ed = 2 + r() * 3, P = [[x, y], [x + w, y], [x + w, y + d], [x + ew, y + d], [x + ew, y + d + ed], [x, y + d + ed]];
    P.forEach((p, i) => wall(p, P[(i + 1) % 6], 2.6)); wall([1, 39], [39, 39], 1.6); if (r() < 0.7) wall([1, 39], [1, 16], 1.6); if (r() < 0.7) wall([39, 39], [39, 20], 1.6);
    const inside = (a, b) => a > x && a < x + w && b > y && b < y + d;
    for (let k = 0; k < 14; k++) { let a, b; do { a = r() * 40; b = r() * 40; } while (inside(a, b)); const tree = r() < 0.4, s = tree ? 0.15 : 0.4 + r() * 0.5, t = tree ? 4 : 0.6 + r() * 1.2; for (let i = 0; i < 250; i++) { const u = a + g() * s, v = b + g() * s; S.push([u, v, H(u, v) + 0.3 + r() * Math.max(0.1, t - 0.3)]); } }
    while (G.length < 20000) { const a = r() * 40, b = r() * 40; if (!inside(a, b)) G.push([a, b, H(a, b) + g() * 0.02]); }
    return { S, G, P, x, y, w, d };
  };
  /** Walked once round and half round again, what lies within 7 m of the path; it wanders by `slide` metres on the way */
  const walked = (Y, T, seed, { slide = 0, share = 0.5 } = {}) => {
    const r = rngOf(seed + 500), g = () => Math.sqrt(-2 * Math.log(r() + 1e-12)) * Math.cos(6.283 * r()), q = [[Y.x - 5, Y.y - 4], [Y.x + Y.w + 5, Y.y - 4], [Y.x + Y.w + 5, Y.y + Y.d + 7], [Y.x - 5, Y.y + Y.d + 7], [Y.x - 5, Y.y - 4], [Y.x + Y.w + 5, Y.y - 4]], path = []; let odo = 0;
    for (let i = 0; i < 5; i++) { const L = Math.hypot(q[i + 1][0] - q[i][0], q[i + 1][1] - q[i][1]); for (let s = 0; s < L; s += 0.5) path.push([q[i][0] + (q[i + 1][0] - q[i][0]) * s / L, q[i][1] + (q[i + 1][1] - q[i][1]) * s / L, odo + s]); odo += L; }
    const I = invert(T), slid = (o) => [slide * Math.sin(3 * o / odo), slide * (Math.cos(4 * o / odo) - 1)], own = (p, o) => { const s = slid(o); return place(I, p[0] + s[0], p[1] + s[1]); };
    const see = (l) => { const out = []; for (const p of l) { const at = Math.floor(r() * path.length); for (let k = 0; k < path.length; k++) { const c = path[(at + k) % path.length]; if (Math.hypot(c[0] - p[0], c[1] - p[1]) >= 7) continue; if (r() < share) { const u = own([p[0] + g() * 0.05, p[1] + g() * 0.05], c[2]); out.push([u[0], u[1], p[2] - 1.4 + g() * 0.05, c[2]]); } break; } } return out; };
    return { stand: see(Y.S), ground: see(Y.G), path, own, odo };
  };
  const T = { theta: 1.1, tx: 9, ty: -5, s: 1 }, still = { theta: 0, tx: 0, ty: 0, s: 1 }, tool = new URL('../tools/twin-onref.mjs', import.meta.url).pathname, root = mkdtempSync(join(tmpdir(), 'byshape-'));
  const A = yard(3), wA = walked(A, T, 3, { slide: 0.2 }), refFile = (n, w) => { const f = join(root, `${n}.bin`); writeFileSync(f, w ? encodeRef({ ...buildRef(w, still, 1), P: still }) : ''); return f; };
  const whole = walked(A, still, 80, { share: 0.7 }), onA = refFile('A', whole), onB = refFile('B', walked(yard(103), still, 81, { share: 0.7 })), none = refFile('none', null);
  let made = 0;
  const run = (w, ref, off, words, { move = false } = {}) => {
    const d = join(root, `w${++made}`), rec = [], tr = []; mkdirSync(d);
    for (const p of w.stand) rec.push(p[3], p[3], p[0], p[2], -p[1], -1.4); for (const p of w.ground) rec.push(p[3], p[3], p[0], p[2], -p[1], p[2]);
    w.path.forEach((c, i) => { const u = w.own(c, c[2]); tr.push(i * 0.5, c[2], u[0], 0, -u[1], 0, 0, 0, 1, 0); });
    writeFileSync(join(d, 'cloud-0000.bin'), Buffer.from(Float32Array.from(rec).buffer)); writeFileSync(join(d, 'track-0000.bin'), Buffer.from(Float32Array.from(tr).buffer)); writeFileSync(join(d, 'meta.json'), '{"map":"made up"}');
    const marks = off.map((o, i) => { const odo = 8 + 18 * i; return { id: `R${i + 1}`, kind: 'ref', by: 'ROOF', odo, ar: w.own(A.P[i], odo), map: [A.P[i][0] + o[0], A.P[i][1] + o[1]] }; });
    writeFileSync(join(d, 'live.json'), JSON.stringify({ marks, pins: [] })); writeFileSync(join(d, 'fit.json'), '{"ok":false}');
    const q = spawnSync('node', [tool, ...(move ? [] : ['--plan']), d, ref], { env: { ...process.env, TUNE_OLD: '', TUNE_NEW: words } }), j = existsSync(join(d, 'onref.json')) ? JSON.parse(readFileSync(join(d, 'onref.json'), 'utf8')) : null;
    const at = j && nearestOf(j.windows, j.fallback), miss = at ? w.path.map((c) => { const M = at(c[2]), u = w.own(c, c[2]); if (!M) return Infinity; const p = place(M, ...u); return Math.hypot(p[0] - c[0], p[1] - c[1]) * 39.37; }) : null;
    assert.equal(q.status, 0, String(q.stderr)); assert.ok(!/-?\d+\.\d{3,}/.test(String(q.stdout)), 'no place in the log');
    return { said: String(q.stdout), j, miss, mid: miss && [...miss].sort((a, b) => a - b)[miss.length >> 1], fit: JSON.parse(readFileSync(join(d, 'fit.json'), 'utf8')) };
  };
  const apart = [[3.05, 0], [-1.5, 2.65], [-1.5, -2.65]], along = [[3.05, 0], [3.05, 0], [3.05, 0]];
  // 1. EACH OF ITS THREE CORNERS 10 ft FROM WHERE THE LIDAR HAS IT: refused whole as it was; by its shape, on its place
  const was = run(wA, onA, apart, ''), now = run(wA, onA, apart, 'byshape');
  assert.ok(!was.j && /its corners cannot be trusted/.test(was.said) && !/SHAPE/.test(was.said));
  assert.ok(now.j && now.j.corners === 'not used' && now.j.by === 'the reference' && now.mid < 6 && Math.max(...now.miss) < 12, `by its shape: middle ${now.mid} in, worst ${now.miss && Math.max(...now.miss)}\n${now.said}`);
  // 1b. EACH STRETCH ASKED BY ITSELF (eachsaid, off): the right place still stands, and the same stretches laid 10 ft and 15 degrees off are told no
  { const q = run(wA, onA, apart, 'byshape eachsaid'), ref = decodeRef(new Uint8Array(readFileSync(onA))), W = q.j.said;
    assert.ok(q.j.corners === 'not used' && q.mid < 6 && W.length >= 4 && W.filter((s) => s.ok).length >= W.length - 1, q.said);
    const right = (o) => { const p = nearestOf(q.j.windows)(o); return { theta: p.theta, tx: p.tx, ty: p.ty, s: 1 }; }, cut = (l, c) => l.filter((p) => Math.abs(p[3] - c) < 30);
    const at = (off) => eachSaid(ref, W.map((s) => ({ c: s.c, T: off(right(s.c)), f: { tz: 0 }, part: { stand: cut(wA.stand, s.c), ground: cut(wA.ground, s.c) } })), { alone: true });
    assert.ok(at((T0) => T0).filter((s) => s.ok).length >= W.length - 1); const bad = at((T0) => compose({ theta: 0.26, tx: 3, ty: 0, s: 1 }, T0)); assert.ok(bad.every((s) => !s.ok), JSON.stringify(bad.map((s) => [s.n, s.share])));
    assert.deepEqual(carried([{ c: 15, M: still }], [15, 60, 90], [], 60).map((x) => [x.c, x.sd, x.none]), [[15, undefined, undefined], [60, null, undefined], [90, undefined, true]]); }
  // 2. ALL THREE 10 ft THE SAME WAY: they agree with each other, and held to them it was put on the lawn beside its place
  const w2 = run(wA, onA, along, ''), n2 = run(wA, onA, along, 'byshape');
  assert.ok(n2.j?.corners === 'not used' && n2.mid < 6, `middle ${n2.mid} in\n${n2.said}`);
  // 3. THE SAME WALK ON ANOTHER YARD'S REFERENCE: refused, whatever its corners say
  const other = run(wA, onB, apart, 'byshape'), good = run(wA, onB, [[0, 0], [0, 0], [0, 0]], 'byshape');
  assert.ok(!other.j && /NOT PLACED/.test(other.said) && !/PLACED BY ITS SHAPE/.test(other.said), other.said); assert.ok(!good.j || !good.j.corners, 'its corners agreeing changes nothing');
  // 4. LESS THAN HALF OF IT ON WHAT THE EARLIER WALKS SAW, and two corners alone: the part that matches is kept, the rest goes with it, loose
  const seen = (l) => l.filter((p) => p[1] < A.y - 1), part = refFile('part', { stand: seen(whole.stand), ground: seen(whole.ground) }), good2 = [[0, 0], [0, 0]];
  const h0 = run(wA, part, good2, ''), h1 = run(wA, part, good2, 'halfwalk'), M1 = h1.j?.windows.filter((x) => x.sd === undefined) || [], L1 = h1.j?.windows.filter((x) => x.sd === null) || [];
  console.log(`  half a walk: before, ${h0.j ? `${h0.j.windows.length} stretches` : 'none'}; now ${M1.length} matched and ${L1.length} loose, middle ${h1.mid?.toFixed(1)} in; ${h0.said.split('\n').filter((x) => /On the ref/.test(x))[0]}`);
  assert.ok(!h0.j && h1.j && M1.length < 4 && Math.max(...h1.miss) < Infinity && h1.mid < 12, h1.said);
  // (never across a break of the tracking, and nothing added within a matched one's reach)
  const M = still, C = carried([{ c: 15, M }, { c: 30, M }], [15, 30, 45, 60, 75, 90, 105, 120], [100]);
  assert.deepEqual(C.map((x) => [x.c, x.sd, x.none]), [[15, undefined, undefined], [30, undefined, undefined], [75, null, undefined], [90, null, undefined], [99.95, null, undefined], [100.05, undefined, true]]);
  // THE NEAREST STRETCH IS ALWAYS OF THE SAME PART OF THE WALK (review of 2026-12-25: 60 to 100 ft of walking after a jump went by the part before it, up to 125 ft off): a jump
  // 10 ft after a placed stretch: past it the walk has no place, or its own part's, and never the other's
  { const N = { ...still, tx: 50 }, one = nearestOf(carried([{ c: 45, M }], [15, 30, 45, 60, 75], [48])), two = nearestOf(carried([{ c: 45, M }, { c: 75, M: N }], [45, 60, 75], [48]));
    assert.deepEqual([one(47.9)?.tx, one(48.1), one(60), two(47.9).tx, two(48.1).tx, two(60).tx], [0, null, null, 0, 50, 50]);
    assert.equal(nearestOf([{ c: 48, M, none: true }], N)(50).tx, 50, 'and the walk\'s own fit serves there, when it has one'); }
  // A STRETCH ITS NEIGHBOURS DO NOT BEAR OUT carries nothing: one 20 ft off between four that agree, and one alone past a jump
  { const st = (c, k, tx) => ({ c, k, T: { ...still, tx }, part: { stand: [[0, 0, 0, c]] } }), l = [st(15, 0, 0), st(30, 0, 0.3), st(45, 0, 6), st(60, 0, 0.5), st(75, 0, 0.6), st(90, 1, 0.6)];
    assert.deepEqual(borneOut(l).map((w) => w.c), [15, 30, 60, 75]); }
  // 5. A MAP WITH NO REFERENCE, AND TWO CORNERS A PHONE 6% SHORT PUTS TOO NEAR: laid loosely, and never so that a built thing is placed by it
  const short = [[0, 0], [1.0, 0]], t0 = run(wA, none, short, '', { move: true }), t1 = run(wA, none, short, 'twocorners', { move: true });
  assert.ok(t0.fit.ok === false && t1.fit.ok === true && t1.fit.weak === true && t1.fit.worstM > 0.3, `${t0.said}${t1.said}`);
  assert.equal(run(wA, onB, short, 'twocorners', { move: true }).fit.weak, undefined, 'a map with a reference: its shape is asked, not its two corners');
  console.log(`twin-onref (no walk lost for its corners): by its shape ${now.mid.toFixed(1)} in off in the middle (three corners 10 ft out each its own way), ${n2.mid.toFixed(1)} (all one way; before: ${w2.j ? `put ${w2.mid.toFixed(0)} in off` : 'not placed'}); another yard refused: ok`);
}
console.log('twin-onref (a part nothing tied to the others, marked): ok');
