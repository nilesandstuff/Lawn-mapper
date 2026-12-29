import assert from 'node:assert/strict';
import { afterWalks } from '../src/after.js';

// a bucket in memory: two walks of one map, one settled and not yet taken up
const now = Date.UTC(2026, 10, 26, 4, 0);
const objs = new Map([
  ['twins/1795651200000/meta.json', { body: JSON.stringify({ map: 'M' }), uploaded: new Date(now - 3600e3) }],
  ['twins/1795651200000/cloud-0000.bin', { body: '', uploaded: new Date(now - 3600e3) }],
  ['twins/1795651200000/live.json', { body: JSON.stringify({ ended: true }), uploaded: new Date(now - 3600e3) }],
  ['twins/1795658400000/meta.json', { body: JSON.stringify({ map: 'M' }), uploaded: new Date(now - 60e3) }],   // still being sent
  ['auto/M.json', { body: JSON.stringify({ walks: [] }), uploaded: new Date(now) }],
]);
const bucket = {
  async list({ prefix }) { return { objects: [...objs].filter(([k]) => k.startsWith(prefix)).map(([key, o]) => ({ key, uploaded: o.uploaded })), truncated: false }; },
  async get(k) { const o = objs.get(k); return o ? { text: async () => o.body } : null; },
  async put(k, body) { objs.set(k, { body, uploaded: new Date(now) }); },
};
const calls = [];
let running = 0;
const fetcher = async (url, init) => {
  if (/\/runs\?status=/.test(url)) return { ok: true, json: async () => ({ total_count: /in_progress/.test(url) ? running : 0 }) };
  calls.push({ url, init }); return { status: 204 };
};
const r = await afterWalks({ TWIN: bucket, GH_DISPATCH_TOKEN: 't', GH_REPO: 'o/r', GH_REF: 'b' }, now, fetcher);
assert.equal(r.due, 1); assert.equal(r.dispatched, true);
assert.match(calls[0].url, /repos\/o\/r\/actions\/workflows\/scan-after-walk\.yml\/dispatches$/);
assert.deepEqual(JSON.parse(calls[0].init.body), { ref: 'b' });
// not again within 50 minutes
const r2 = await afterWalks({ TWIN: bucket, GH_DISPATCH_TOKEN: 't', GH_REPO: 'o/r' }, now + 60e3, fetcher);
assert.equal(r2.dispatched, false); assert.equal(calls.length, 1);
// no token: said, nothing sent
objs.delete('auto/_dispatch.json');
const r3 = await afterWalks({ TWIN: bucket, GH_REPO: 'o/r' }, now, fetcher);
assert.equal(r3.why, 'no token'); assert.equal(calls.length, 1);
// not while a run is going (it names the walk only at its end, and a second start throws out a waiting run)
objs.delete('auto/_dispatch.json'); running = 1;
const r4 = await afterWalks({ TWIN: bucket, GH_DISPATCH_TOKEN: 't', GH_REPO: 'o/r' }, now, fetcher);
assert.equal(r4.why, 'one is running or waiting'); assert.equal(calls.length, 1);
running = 0;
// a walk that has not said it ended is not all here, however quiet (its parts are sent after the walk), until six hours
objs.set('twins/1795651200000/live.json', { body: JSON.stringify({}), uploaded: new Date(now - 3600e3) });
const r5 = await afterWalks({ TWIN: bucket, GH_DISPATCH_TOKEN: 't', GH_REPO: 'o/r' }, now, fetcher);
assert.equal(r5.due, 0); assert.equal(calls.length, 1);
const r6 = await afterWalks({ TWIN: bucket, GH_DISPATCH_TOKEN: 't', GH_REPO: 'o/r' }, now + 6 * 3600e3, fetcher);
assert.equal(r6.dispatched, true);
// a replay is not a walk of its map (afterplan.js): settled and in no marker, it starts nothing, now or an hour on
objs.set('twins/1795651200000/meta.json', { body: JSON.stringify({ map: 'M', replayOf: '1795500000000', kind: 'replay of a capture' }), uploaded: new Date(now - 3600e3) });
objs.set('twins/1795651200000/live.json', { body: JSON.stringify({ ended: true }), uploaded: new Date(now - 3600e3) });
objs.delete('twins/1795658400000/meta.json'); objs.delete('auto/_dispatch.json');
const n7 = calls.length;
for (const t of [now, now + 3600e3]) { const r7 = await afterWalks({ TWIN: bucket, GH_DISPATCH_TOKEN: 't', GH_REPO: 'o/r' }, t, fetcher); assert.equal(r7.walks, 1); assert.equal(r7.due, 0); assert.equal(calls.length, n7); }
console.log('after (the site starts S3): ok');
