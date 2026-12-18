// A walk's ARCore recording (src/recording.js): sent in pieces into the private bucket, fetched back whole, listed;
// the admin only.
import assert from 'node:assert/strict';
import { isAdmin } from '../src/index.js';
import { recording, PIECE, keyOf } from '../src/recording.js';

const objs = new Map(), uploads = new Map();
const R2 = {
  list: async ({ prefix }) => ({ objects: [...objs.entries()].filter(([k]) => k.startsWith(prefix)).map(([key, o]) => ({ key, size: o.byteLength, uploaded: '2026-11-08T00:00:00Z' })), truncated: false }),
  get: async (k) => (objs.has(k) ? { body: objs.get(k), size: objs.get(k).byteLength } : null),
  head: async (k) => (objs.has(k) ? { size: objs.get(k).byteLength } : null),
  put: async (k, body) => { objs.set(k, new TextEncoder().encode(String(body))); },
  delete: async (k) => { objs.delete(k); },
  createMultipartUpload: async (key) => { const id = `u${uploads.size + 1}`; uploads.set(id, { key, parts: new Map() }); return { uploadId: id }; },
  resumeMultipartUpload: (key, id) => ({
    abort: async () => { uploads.delete(id); },
    uploadPart: async (n, body) => { uploads.get(id).parts.set(n, new Uint8Array(body)); return { etag: `e${n}` }; },
    complete: async (parts) => { const u = uploads.get(id); const bufs = parts.map((p) => { assert.equal(p.etag, `e${p.partNumber}`); return u.parts.get(p.partNumber); }); const all = new Uint8Array(bufs.reduce((a, b) => a + b.length, 0)); let o = 0; for (const b of bufs) { all.set(b, o); o += b.length; } objs.set(key, all); return { size: all.length }; },
  }),
};
const lawnmap = (who) => ({ fetch: async () => new Response(JSON.stringify({ user: { admin: who === 'admin' } }), { headers: { 'Content-Type': 'application/json' } }) });
const env = (who) => ({ LAWNMAP_HOST: 'lawnmap.example.com', LAWNMAP: lawnmap(who), TWIN: R2 });
const call = (e, method, path, body) => recording(new Request(`https://scan.example.com${path}`, { method, headers: { Cookie: 'lm_session=x' }, body }), e, new URL(`https://scan.example.com${path}`), { isAdmin });

assert.equal(await call(env('admin'), 'GET', '/api/scan/twins'), null, 'not its route');
assert.equal((await call(env('user'), 'GET', '/api/scan/recordings')).status, 404, 'not the admin: nothing');
assert.equal((await call(env('admin'), 'POST', '/api/scan/recording/start?walk=../x')).status, 400, 'a walk named strictly');
const { upload, piece } = await (await call(env('admin'), 'POST', '/api/scan/recording/start?walk=w1')).json();
assert.equal(piece, PIECE);
const a = new Uint8Array(PIECE).fill(1), b = new Uint8Array(1000).fill(2);
const p1 = await (await call(env('admin'), 'PUT', `/api/scan/recording/part?walk=w1&upload=${upload}&n=1`, a)).json();
const p2 = await (await call(env('admin'), 'PUT', `/api/scan/recording/part?walk=w1&upload=${upload}&n=2`, b)).json();
assert.equal((await call(env('admin'), 'PUT', `/api/scan/recording/part?walk=w1&upload=${upload}&n=3`, new Uint8Array(PIECE + 1))).status, 413, 'a piece too big');
const done = await (await call(env('admin'), 'POST', `/api/scan/recording/done?walk=w1&upload=${upload}`, JSON.stringify({ parts: [{ n: p2.n, etag: p2.etag }, { n: p1.n, etag: p1.etag }] }))).json();
assert.equal(done.bytes, PIECE + 1000, 'the pieces in order, whole');
assert.ok(objs.has(keyOf('w1')), 'beside the twin');
const got = await call(env('admin'), 'GET', '/api/scan/recording?walk=w1');
assert.equal(got.headers.get('Content-Type'), 'video/mp4');
assert.equal((await got.arrayBuffer()).byteLength, PIECE + 1000);
assert.deepEqual((await (await call(env('admin'), 'GET', '/api/scan/recordings')).json()).recordings.map((r) => r.walk), ['w1']);
assert.equal((await call(env('admin'), 'GET', '/api/scan/recording?walk=w2')).status, 404);

// the thermal camera's file (dev only) goes the same way, under its own name; nothing else may be named
assert.equal((await call(env('admin'), 'POST', '/api/scan/recording/start?walk=w1&file=../meta.json')).status, 400, 'only the files it knows');
const t = await (await call(env('admin'), 'POST', '/api/scan/recording/start?walk=w1&file=thermal')).json();
const tp = await (await call(env('admin'), 'PUT', `/api/scan/recording/part?walk=w1&file=thermal&upload=${t.upload}&n=1`, b)).json();
await call(env('admin'), 'POST', `/api/scan/recording/done?walk=w1&file=thermal&upload=${t.upload}`, JSON.stringify({ parts: [tp] }));
assert.ok(objs.has('twins/w1/thermal.bin'), 'beside the twin');
assert.equal((await (await call(env('admin'), 'GET', '/api/scan/recording?walk=w1&file=thermal')).arrayBuffer()).byteLength, 1000);
assert.equal((await (await call(env('admin'), 'GET', '/api/scan/recording?walk=w1')).arrayBuffer()).byteLength, PIECE + 1000, 'the recording untouched');
// a recording not wanted (the owner, 2026-12-18): the one on the site goes, and the rest of an upload is refused
{
  const s3 = await (await call(env('admin'), 'POST', '/api/scan/recording/start?walk=w3')).json();
  await call(env('admin'), 'PUT', `/api/scan/recording/part?walk=w3&upload=${s3.upload}&n=1`, new Uint8Array(PIECE));
  assert.equal((await call(env('user'), 'POST', '/api/scan/recording/abandon?walk=w3')).status, 404, 'not the admin: nothing');
  assert.equal((await call(env('admin'), 'GET', '/api/scan/recording/abandon?walk=w3')).status, 405);
  let r = await (await call(env('admin'), 'POST', '/api/scan/recording/abandon?walk=w3')).json();
  assert.deepEqual(r, { ok: true, walk: 'w3', deleted: 0 }, 'nothing whole on the site yet');
  assert.ok(uploads.has(s3.upload), 'the unfinished upload is still R2\'s until the app next asks');
  const next = await call(env('admin'), 'PUT', `/api/scan/recording/part?walk=w3&upload=${s3.upload}&n=2`, new Uint8Array(1000));
  assert.equal(next.status, 404, 'the app meets a 404 at its next piece and stops');
  assert.ok(!uploads.has(s3.upload), 'and what R2 held of it is let go');
  assert.equal((await call(env('admin'), 'POST', '/api/scan/recording/start?walk=w3')).status, 404, 'nor begun afresh');
  assert.equal((await call(env('admin'), 'POST', `/api/scan/recording/done?walk=w3&upload=${s3.upload}`, JSON.stringify({ parts: [{ n: 1, etag: 'e1' }] }))).status, 404);
  assert.ok(!objs.has(keyOf('w3')));
  // one already whole on the site: deleted; another walk's untouched
  r = await (await call(env('admin'), 'POST', '/api/scan/recording/abandon?walk=w1')).json();
  assert.equal(r.deleted, PIECE + 1000);
  assert.equal((await call(env('admin'), 'GET', '/api/scan/recording?walk=w1')).status, 404);
  assert.equal((await (await call(env('admin'), 'GET', '/api/scan/recording?walk=w1&file=thermal')).arrayBuffer()).byteLength, 1000, 'the other file beside it is not the recording');
  const s4 = await call(env('admin'), 'POST', '/api/scan/recording/start?walk=w4');
  assert.equal(s4.status, 200, 'another walk records as before');
}
console.log('recording: ok');
