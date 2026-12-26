// scan/lib/nad-box.js: node scan/test/nad-box.test.js
import assert from 'node:assert/strict';
import { nadBox, yearOf } from '../lib/nad-box.js';
import { nad83Correction } from '../../public/shade/datum.js';
// at 60 north a mercator metre is half a real one: a move of 1 m west and 1 m north is 2 units, and the box goes the other way
assert.deepEqual(nadBox([0, 0, 10, 10], 60, { east: -1, north: 1 }).map((v) => +v.toFixed(6)), [2, -2, 12, 8]);
assert.ok(Math.abs(yearOf('2022-07-02') - 2022.5) < 0.01); assert.equal(yearOf('nothing'), 2015.5);
const m = nad83Correction(42.7336, -84.5555, 2022.6); assert.ok(m.east < -0.5 && m.north > 0.8);
console.log('nad-box: ok');
