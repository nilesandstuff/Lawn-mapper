// scan/lib/feet.js: the ground under the feet as ARCore held it, kept in chunks. node scan/test/feet.test.js
import assert from 'node:assert/strict';
import { feetRecord, feetBuffer } from '../lib/feet.js';

const hit = [0.5, 0.84, 1.234567, -1.4, 2.5, 7, 1.9, -1.31, 1.85];
const r = feetRecord(12.3456, { x: 1.00049, y: 0.2, z: -3 }, [hit, [0.5, 0.9, NaN, 0, 0, 1, 1], 'x', [0.25, 0.94, 0, -1.4, 1, 7, 1.2, null, null]]);
assert.deepEqual(r.slice(0, 4), [12.35, 1, 0.2, -3], 'the moment and the camera, rounded');
assert.equal(r[4].length, 2, 'a malformed hit is left out');
assert.deepEqual(r[4][1].slice(7), [null, null], 'no depth on that line: said so');
assert.equal(feetRecord(1, { x: 0, y: 0, z: 0 }, []), null, 'no hits: no record');
assert.equal(feetRecord(1, null, [hit]), null, 'no camera: no record');
const b = feetBuffer(3);
assert.equal(b.add(r), null); assert.equal(b.add(null), null); assert.equal(b.add(r), null);
const c = b.add(r);
assert.equal(c.name, 'feet-0000.json'); assert.equal(JSON.parse(c.body).feet.length, 3, 'a chunk when it is full');
assert.equal(b.flush(), null, 'nothing held: nothing to flush');
b.add(r);
const d = b.flush();
assert.equal(d.name, 'feet-0001.json'); assert.equal(JSON.parse(d.body).feet.length, 1, 'the rest at the end, under the next name');
assert.equal(b.count, 4);
console.log('feet: ok');
