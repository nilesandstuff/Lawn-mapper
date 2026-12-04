import assert from 'node:assert/strict';
import { nearRecord, nearBuffer } from '../lib/near.js';
import { PART } from '../src/twin.js';

const ok = { c: [1.2, 1.4, -3], s: [4, -12, -120, 9, 5, -12, -118, 14] };
assert.deepEqual(nearRecord(1000.004, ok), [1000, 1.2, 1.4, -3, ok.s]);
// what is not a look is dropped, never kept half
for (const bad of [null, {}, { c: [1, 2], s: [1, 2, 3, 4] }, { c: [1, 2, 3], s: [] }, { c: [1, 2, 3], s: [1, 2, 3] }, { c: [1, 2, 3], s: [1, 2, 3.5, 4] }, { c: [1, NaN, 3], s: [1, 2, 3, 4] }]) assert.equal(nearRecord(1, bad), null);
assert.equal(nearRecord(NaN, ok), null);

// chunks go once each, numbered, and the rest at the walk's end
const b = nearBuffer(2);
assert.equal(b.add(nearRecord(1, ok)), null);
assert.equal(b.add(null), null);
const p = b.add(nearRecord(2, ok));
assert.equal(p.name, 'near-0000.json'); assert.ok(PART.test(p.name), 'the twin takes the part');
const j = JSON.parse(p.body); assert.equal(j.looks.length, 2); assert.equal(j.cellM, 0.25);
assert.equal(b.flush(), null);
b.add(nearRecord(3, ok));
assert.equal(b.flush().name, 'near-0001.json'); assert.equal(b.count, 3);
console.log('near: ok');
