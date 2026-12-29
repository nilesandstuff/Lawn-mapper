// A walk's ARCore recording (src/recording.js): sent in pieces into the private bucket, fetched back whole, listed;
// the admin only.
import assert from 'node:assert/strict';
import { isAdmin } from '../src/index.js';
import { recording, PIECE, keyOf } from '../src/recording.js';
import { OF_CAPTURE, captureRow, notReady, runningLine, endLine } from '../lib/replay.js';
import { newTwin, metaOf, KEY_EVERY, KEY_MAX_REPLAY } from '../lib/twin.js';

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
// THE REPLAY OF A CAPTURE (lib/replay.js): what the list says, when it may start, what is said while it runs and after
{
  const cap = { captureOnly: true, seconds: 1201, app: { image: '1920x1080' } }, rec = { walk: '1', bytes: 5.405e9 };
  const walks = [{ id: '1', summary: cap }];
  assert.equal(captureRow(rec, cap, walks, true), 'video capture, 20 min, 5.4 GB, on this phone, not replayed yet');
  assert.match(captureRow(rec, cap, walks, false), /NOT on this phone: 5\.4 GB are fetched first, over wifi/);
  assert.ok(!/replayed/.test(captureRow(rec, cap, [], true)), 'nothing claimed when the list does not reach back to it');
  const rep = (errors, leftFront = 0) => [...walks, { id: '2', summary: { replayOf: '1', errors, leftFront } }];
  assert.match(captureRow(rec, cap, rep(['replay ended: FINISHED']), true), /replayed already, to its end$/);
  assert.match(captureRow(rec, cap, rep(['replay ended: FINISHED'], 1), true), /cut short or left$/);
  assert.match(captureRow(rec, cap, rep(['replay ended: IO_ERROR']), true), /cut short or left$/);
  assert.equal(notReady({ summary: cap, map: 'M', openMap: 'M' }), null);
  assert.match(notReady({ summary: null, map: 'M', openMap: 'M' }), /could not say how/);
  assert.equal(notReady({ summary: null, none: true }), null, 'the site has no results of it: replayed as before');
  assert.match(notReady({ summary: cap, map: null, openMap: 'N' }), /could not be read/);
  assert.match(notReady({ summary: cap, map: 'M', openMap: 'N' }), /could not be opened/);
  assert.equal(notReady({ summary: { app: null }, map: null }), null, 'an ordinary walk starts as before');
  assert.match(runningLine(3.5 * 60e3, 1201), /: 3 of about 20 min\. Leave the phone plugged in/);
  assert.deepEqual([endLine({ status: 'FINISHED' }, 0, true).warn, endLine({ status: null }, 0, true).warn, endLine({ status: 'FINISHED', left: 2 }, 0, true).warn], [false, true, true]);
  assert.match(endLine({ status: 'FINISHED' }, 0, true).text, /Nothing more to do/);
  assert.match(endLine({ status: 'FINISHED', lost: 3 }, 0, true).text, /3 of its parts could not be kept/);
  assert.match(endLine({ status: 'FINISHED' }, 5500, true).text, /Keep this app open and in front: 5,500 parts still to hand over/);
  // a capture of 24 minutes fits the pictures a replay keeps, at the most one a second; and the twin says what it is
  assert.ok((24.5 * 60e3) / KEY_EVERY < KEY_MAX_REPLAY);
  assert.equal(metaOf(newTwin({ walk: '2', replayOf: '1', kind: OF_CAPTURE })).kind, 'replay of a capture');
  assert.ok(!('kind' in metaOf(newTwin({ walk: '2', replayOf: '1' }))) && !('kind' in metaOf(newTwin({ walk: '2' }))));
}
console.log('recording: ok');
