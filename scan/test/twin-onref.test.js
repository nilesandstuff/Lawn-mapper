import assert from 'node:assert/strict';
import { mkdtempSync, writeFileSync, readFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { m4Of, moveTwin, cornersPlacer } from '../tools/twin-onref.mjs';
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
void c2w; void m4Of;
console.log('twin-onref: ok');
