/** The yard walks' ground fused into the water map's ground (lib/walkground.js). A made-up flat lawn with a swale. */
import assert from 'node:assert/strict';
import { deflateSync } from 'node:zlib';
import { coverGround, fuseOnGrid } from '../lib/walkground.js';

let passed = 0;
const test = async (name, fn) => { await fn(); passed++; console.log(`ok  ${name}`); };
const LAT = 41.88, LNG = -87.63, R = 6378137, K = Math.cos((LAT * Math.PI) / 180);
const toMerc = ([lng, lat]) => [(lng * Math.PI / 180) * R, Math.log(Math.tan(Math.PI / 4 + (lat * Math.PI / 180) / 2)) * R];
// a 40 m water grid centred on the map's point, 1 m cells, flat at 200 m
const [mx, my] = toMerc([LNG, LAT]), cell = 1 / K, W = 40, H = 40, x0 = mx - 20 * cell, y1 = my + 20 * cell;
const g = { W, H, toCell: (x, y) => [(x - x0) / cell, (y1 - y) / cell] };
const z = new Float32Array(W * H).fill(200);
// the cover: a foot a square, 60 x 60 squares from 9 m west and south of the point; a swale 3 m wide, 20 cm deep,
// believed (two passes) along rows 20-29; walked but not believed (one pass, and 1 m too high) elsewhere on columns 0-9
const cellM = 0.3048, w = 60, h = 60, i0 = -30, j0 = -30;
const ground = new Uint8Array(2 * w * h).fill(255), trust = new Uint8Array(w * h);
const put = (c, r, cm) => { ground[2 * (r * w + c)] = cm & 255; ground[2 * (r * w + c) + 1] = cm >> 8; };
for (let r = 0; r < h; r++) for (let c = 0; c < w; c++) {
  if (r >= 20 && r < 30) { put(c, r, 80); trust[r * w + c] = 2; }       // 0.80 m over zeroM 199.0 = 199.8: 20 cm under the lidar
  else if (c < 10) put(c, r, 200);                                         // seen once: 201.0, not believed
}
const b64 = (u) => Buffer.from(deflateSync(u)).toString('base64');
const cover = { cellM, i0, j0, w, h, enc: 'zlib+base64', ground: b64(ground), groundTrust: b64(trust), groundNotSeen: 65535, groundFix: { v: 2, zeroM: 199.0, believed: true, n: 600 } };

await test('the cover\'s ground is read only when the core\'s rule believes it', async () => {
  assert.equal(await coverGround({ ...cover, groundFix: { v: 1, zeroM: 199, believed: false } }, [LNG, LAT]), null);
  assert.equal(await coverGround({ ...cover, groundTrust: undefined }, [LNG, LAT]), null);
  const cg = await coverGround(cover, [LNG, LAT]);
  assert.equal(cg.w, 60); assert.ok(Math.abs(cg.walk[25 * w + 5] - 0.8) < 1e-6); assert.ok(Number.isNaN(cg.walk[5 * w + 30])); assert.equal(cg.trust[25 * w + 5], 2);
});

await test('a believed swale lowers the ground there by its depth; one pass alone changes nothing; far away is the lidar\'s to the digit', async () => {
  const f = fuseOnGrid(g, z, await coverGround(cover, [LNG, LAT]));
  // the swale: rows 20-29 of the cover = 6.1 to 9.1 m north of the cover's south edge (9.14 m south of the point): about 3.0 to 0.1 m south of the point
  const cellAt = (east, north) => (Math.floor(20 - north) * W + Math.floor(20 + east));
  assert.ok(Math.abs(f.z[cellAt(0.5, -1.5)] - 199.8) < 0.02, `in the swale ${f.z[cellAt(0.5, -1.5)]}`);
  assert.equal(f.z[cellAt(15.5, 15.5)], 200, 'off the cover');
  assert.ok(Math.abs(f.z[cellAt(-8.5, -8.5)] - 200) < 0.005, `one pass, not believed, and beyond the easing: ${f.z[cellAt(-8.5, -8.5)]}`);
  assert.ok(f.z[cellAt(0.5, 0.9)] < 200 && f.z[cellAt(0.5, 0.9)] > 199.8, 'eased just outside the swale');
  assert.ok(f.cells > 30 && f.walkedM2 > 50 && f.down < -0.19 && f.up < 0.005);
  assert.equal(z[cellAt(0.5, -1.5)], 200, 'the lidar ground given is not written over');
});

console.log(`\n${passed} passed`);
