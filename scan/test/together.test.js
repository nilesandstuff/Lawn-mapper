// THE FILE OF EVERY WALK TOGETHER (scan/public/together-file.js), read as surfaces.py write_cloud lays it out:
// odd lengths everywhere, so every 4-byte boundary is tested. node scan/test/together.test.js
import assert from 'node:assert/strict';
import { gzipSync } from 'node:zlib';
import { parseTogether, readTogether } from '../public/together-file.js';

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
console.log('together.test.js: ok');
