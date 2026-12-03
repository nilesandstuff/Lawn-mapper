// scan/lib/mappoints.js: the points ARCore tracks, each id's latest place, settled and sent once. node scan/test/mappoints.test.js
import assert from 'node:assert/strict';
import { pointsBuffer } from '../lib/mappoints.js';

const b = pointsBuffer({ chunk: 2, settleMs: 5000 });
assert.deepEqual(b.add(1000, [[7, 1, -1.4, 2, 0.5], [8, 3, -1.5, 4, 0.9], 'x', [9, NaN, 0, 0, 1]]), [], 'nothing settled yet; a malformed point is passed over');
assert.deepEqual(b.add(2000, [[7, 1.01, -1.41, 2.02, 0.7]]), [], 'the same point again: its place is refined');
// 8 is not seen again: 5 s on it is settled; 7 was seen at 2000 and is still followed
let out = b.add(6500, [[10, 0, 0, 0, 0.3]]);
assert.equal(out.length, 0, 'one settled point does not fill a chunk of two');
out = b.add(7200, [[10, 0, 0, 0, 0.3]]);
assert.equal(out.length, 1); assert.equal(out[0].name, 'pts-0000.json');
const first = JSON.parse(out[0].body).points;
assert.deepEqual(first.map((p) => p[0]).sort(), [7, 8], 'the two settled points go out together');
const seven = first.find((p) => p[0] === 7);
assert.deepEqual(seven, [7, 1.01, -1.41, 2.02, 0.7, 2, 1000, 2000], 'the latest place, the best confidence, twice seen, from when to when');
const rest = b.flush();
assert.equal(rest.length, 1); assert.equal(rest[0].name, 'pts-0001.json');
assert.deepEqual(JSON.parse(rest[0].body).points.map((p) => p[0]), [10], 'the walk\'s end sends what is still followed');
assert.deepEqual(b.flush(), [], 'and nothing twice');
assert.equal(b.count, 3);
assert.deepEqual(pointsBuffer().add(NaN, [[1, 0, 0, 0, 1]]), [], 'no clock: nothing');
console.log('mappoints: ok');
