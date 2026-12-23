// What the owner rubbed out of a view, as it is kept (public/reference-erased.js).
import assert from 'node:assert/strict';
import { packErased, unpackErased } from '../public/reference-erased.js';

// a patch of ground and a piece of wall, 1.2 in apart, as a rubbed-out set is: 600,000 points
const n = 600000, a = new Int32Array(n * 3);
for (let k = 0; k < n; k++) {
  const wall = k >= 400000, i = wall ? k - 400000 : k;
  a[k * 3] = (wall ? 2500 : -1800) + (i % 700) * 3 + ((k * 7) % 3);
  a[k * 3 + 1] = wall ? -140 + Math.floor(i / 700) * 3 : -150 + ((k * 13) % 4);
  a[k * 3 + 2] = wall ? 900 + ((k * 5) % 3) : 300 + Math.floor(i / 700) * 3;
}
const j = await packErased(a, 'fill15');
assert.equal(j.v, 2); assert.equal(j.n, n); assert.equal(j.made, 'fill15');
const body = JSON.stringify(j);
// the old way: 16 letters a point (9.6 MB for these, over the 8 MB a part may be); the new: a few
assert.ok(body.length < n * 6, `kept small: ${(body.length / n).toFixed(1)} letters a point`);
const back = await unpackErased(JSON.parse(body));
assert.equal(back.length, a.length);
for (let k = 0; k < a.length; k += 997) assert.equal(back[k], a[k]);
assert.deepEqual(Array.from(back.subarray(a.length - 6)), Array.from(a.subarray(a.length - 6)));

// one kept the old way is still read
{ const t = Int32Array.from([1, -2, 3, 40000, -50000, 60000]); let s = ''; for (const b of new Uint8Array(t.buffer)) s += String.fromCharCode(b);
  assert.deepEqual(Array.from(await unpackErased({ v: 1, made: 'x', n: 2, cm: btoa(s) })), Array.from(t)); }
// nothing kept, or not a part: none
assert.equal((await unpackErased(null)).length, 0);
assert.equal((await unpackErased({ v: 2 })).length, 0);
assert.equal((await packErased(new Int32Array(0), 'x')).n, 0);
assert.equal((await unpackErased(await packErased(new Int32Array(0), 'x'))).length, 0);
console.log('reference-erased: ok');
