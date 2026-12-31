// A walk's ARCore recording (src/recording.js): sent in pieces into the private bucket, fetched back whole, listed;
// the admin only.
import assert from 'node:assert/strict';
import { isAdmin } from '../src/index.js';
import { recording, pieceOf, PIECE, keyOf } from '../src/recording.js';
import { OF_CAPTURE, captureRow, downloadRow, notReady, runningLine, endLine } from '../lib/replay.js';
import { newTwin, metaOf, KEY_EVERY, KEY_MAX_REPLAY } from '../lib/twin.js';

const objs = new Map(), uploads = new Map();
const R2 = {
  list: async ({ prefix }) => ({ objects: [...objs.entries()].filter(([k]) => k.startsWith(prefix)).map(([key, o]) => ({ key, size: o.byteLength, uploaded: '2026-11-08T00:00:00Z' })), truncated: false }),
  // as R2 answers: size is the whole object's, whatever piece of it was asked for; a range past the end throws
  get: async (k, { range } = {}) => {
    if (!objs.has(k)) return null;
    const all = objs.get(k);
    if (range && range.offset >= all.byteLength) throw new Error('get: The requested range is not satisfiable (10039)');
    return { body: range ? all.slice(range.offset, range.offset + range.length) : all, size: all.byteLength, httpEtag: `"tag-${all.byteLength}"` };
  },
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
const call = (e, method, path, body, headers = {}) => recording(new Request(`https://scan.example.com${path}`, { method, headers: { Cookie: 'lm_session=x', ...headers }, body }), e, new URL(`https://scan.example.com${path}`), { isAdmin });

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
// A PIECE OF IT (2026-12-30): the app fetches a long recording in pieces and carries on after a break
{
  const ask = (range, who = 'admin', walk = 'w1') => call(env(who), 'GET', `/api/scan/recording?walk=${walk}`, undefined, { Range: range });
  const total = PIECE + 1000, bytes = async (r) => new Uint8Array(await r.arrayBuffer());
  const first = await ask('bytes=0-4095'), f = await bytes(first);
  assert.deepEqual([first.status, first.headers.get('Content-Range'), first.headers.get('Content-Length'), first.headers.get('Accept-Ranges'), first.headers.get('Content-Type')], [206, `bytes 0-4095/${total}`, '4096', 'bytes', 'video/mp4']);
  assert.equal(first.headers.get('ETag'), `"tag-${total}"`, 'which recording it is a piece of');
  assert.ok(f.length === 4096 && f.every((v) => v === 1));
  const mid = await ask(`bytes=${PIECE - 10}-${PIECE + 9}`);
  assert.equal(mid.headers.get('Content-Range'), `bytes ${PIECE - 10}-${PIECE + 9}/${total}`);
  assert.deepEqual([...await bytes(mid)], [...Array(10).fill(1), ...Array(10).fill(2)], 'the very bytes asked for');
  const last = await ask(`bytes=${PIECE}-${2 * PIECE - 1}`);
  assert.deepEqual([last.status, last.headers.get('Content-Range'), last.headers.get('Content-Length')], [206, `bytes ${PIECE}-${total - 1}/${total}`, '1000'], 'the last piece, shorter than asked');
  assert.equal((await bytes(last)).length, 1000);
  const rest = await ask('bytes=100-');
  assert.deepEqual([rest.status, rest.headers.get('Content-Range'), (await bytes(rest)).length], [206, `bytes 100-${total - 1}/${total}`, total - 100], 'open-ended');
  for (const bad of [`bytes=${total}-`, 'bytes=9-2', 'bytes=-500', 'bytes=0-1,5-6', 'rows=0-1', '']) {
    const r = await ask(bad);
    assert.deepEqual([r.status, r.headers.get('Content-Range')], [416, `bytes */${total}`], `"${bad}" is not answered`);
  }
  assert.equal((await ask('bytes=0-9', 'user')).status, 404, 'not the admin: nothing');
  assert.equal((await ask('bytes=0-9', 'admin', 'w2')).status, 404, 'no such recording');
  const whole = await call(env('admin'), 'GET', '/api/scan/recording?walk=w1');
  assert.deepEqual([whole.status, whole.headers.get('Content-Length'), whole.headers.get('Content-Range')], [200, String(total), null], 'without Range: as it was');
  assert.deepEqual([pieceOf('bytes=0-', 5.4e9), pieceOf('bytes=5399999999-', 5.4e9), pieceOf('bytes=0-0', 0)], [{ from: 0, to: 5.4e9 - 1 }, { from: 5.4e9 - 1, to: 5.4e9 - 1 }, null], 'past four gigabytes; an empty file');
}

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
  // an app that brings a recording by itself (bridge 16): the row says what it is, the button where it is
  assert.equal(captureRow(rec, cap, walks, false, true), 'video capture, 20 min, 5.4 GB, not replayed yet');
  const row = (d, keep) => downloadRow(rec.bytes, d, keep), half = { got: 2.3e9, total: 5.405e9, error: null };
  assert.equal(row(null).text, 'Download to this phone (5.4 GB)');
  assert.match(row(null).note, /Wifi is best.*screen off or this app left.*one tap carries on\.$/);
  assert.match(row(null, false).note, /leaves the phone again after its replay/);
  assert.deepEqual([row(null).can, row(null).pause, row(null).drop], [true, false, false]);
  assert.equal(row({ ...half, state: 'going' }).text, '42%, 2.3 of 5.4 GB');
  assert.deepEqual([row({ ...half, state: 'going' }).can, row({ ...half, state: 'going' }).pause], [false, true], 'not begun twice; may be paused');
  assert.equal(row({ got: 0, total: 0, state: 'going', error: null }).text, 'Starting…');
  assert.equal(row({ got: 5.404999e9, total: 5.405e9, state: 'going' }).text, '99%, 5.4 of 5.4 GB', 'never 100% before it is here');
  assert.equal(row({ got: 0, total: 0, state: 'waiting' }).text, 'Waiting its turn');
  const cut = row({ ...half, state: 'stopped', error: 'the connection was lost' });
  assert.equal(cut.text, 'Stopped at 42%, 2.3 of 5.4 GB: tap to carry on');
  assert.match(cut.note, /^It stopped because the connection was lost\. What has come is kept on this phone/);
  assert.ok(cut.can && cut.drop && cut.warn && !cut.pause);
  assert.ok(!row({ ...half, state: 'stopped' }).warn, 'paused by hand: no warning');
  assert.equal(row({ got: 0, total: 0, state: 'stopped', error: 'there is not enough room on this phone' }).text, 'Not begun: tap to try again');
  assert.match(row({ got: 0, total: 0, state: 'stopped', error: 'there is not enough room on this phone' }).note, /^There is not enough room/);
  assert.equal(row({ got: 0, total: 0, state: 'stopped', error: null }).text, row(null).text, 'an older app\'s leavings: as if never begun');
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

// A LIGHTER COPY for replays (2026-12-31, SCAN-PLAN 219): served and sized in the place of the big one, which stays and can be asked for
{
  const { slimOf } = await import('../src/recording.js'); const { isOld, slimLine } = await import('../lib/replay.js');
  const A = env('admin'); objs.set(keyOf('w9'), new Uint8Array(900).fill(9)); objs.set(slimOf('w9'), new Uint8Array(300).fill(3));
  const row = (await (await call(A, 'GET', '/api/scan/recordings')).json()).recordings.filter((r) => r.walk === 'w9');
  assert.deepEqual(row.map(({ bytes, whole, slim }) => ({ bytes, whole, slim })), [{ bytes: 300, whole: 900, slim: true }], 'one row, the lighter size');
  const g = await call(A, 'GET', '/api/scan/recording?walk=w9', undefined, { Range: 'bytes=0-9' });
  assert.equal(g.headers.get('Content-Range'), 'bytes 0-9/300'); assert.equal(new Uint8Array(await g.arrayBuffer())[0], 3);
  assert.equal((await (await call(A, 'GET', '/api/scan/recording?walk=w9&whole=1')).arrayBuffer()).byteLength, 900);
  assert.equal((await call(env('user'), 'GET', '/api/scan/recording?walk=w9')).status, 404);
  const r = row[0];
  assert.ok(isOld(r, { bytes: 900, sent: true })); assert.ok(!isOld(r, { bytes: 300, sent: true })); assert.ok(!isOld(r, { bytes: 900, sent: false }), 'one the site does not have is never to be changed');
  assert.ok(!isOld({ ...r, slim: undefined }, { bytes: 900, sent: true })); assert.ok(!isOld(r, undefined));
  assert.match(slimLine({ slim: true, bytes: 1.7e9, whole: 5.4e9 }, { bytes: 5.4e9, sent: true }), /too big for a replay.*1\.7 GB/);
  await call(A, 'POST', '/api/scan/recording/abandon?walk=w9'); assert.ok(!objs.has(keyOf('w9')) && !objs.has(slimOf('w9')));
}
