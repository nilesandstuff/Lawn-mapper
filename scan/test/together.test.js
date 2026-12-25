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
console.log('together.test.js: ok');
