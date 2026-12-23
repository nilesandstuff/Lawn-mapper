// A WALK'S PACK (tools/twin-r2.mjs PACKS): the parts the phone sent, read out of one file, and never on trust. The bucket is a map in memory.
import assert from 'node:assert/strict';
import { mkdtempSync, readdirSync, readFileSync, writeFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
process.env.CLOUDFLARE_API_TOKEN = 'x'; process.env.CLOUDFLARE_ACCOUNT_ID = 'a'; process.env.RUNNER_TEMP = mkdtempSync(join(tmpdir(), 'pk-'));
const store = new Map(); let gets = 0, clock = Date.parse('2026-12-20T00:00:00Z');
const put = (k, b) => { clock += 1000; store.set(k, { b: Buffer.from(b), at: new Date(clock).toISOString() }); };
globalThis.fetch = async (url, o = {}) => { const u = new URL(url), key = decodeURIComponent((/\/objects\/?(.*)$/.exec(u.pathname) || [])[1] || '');
  if (!key) { const pre = u.searchParams.get('prefix') || ''; return new Response(JSON.stringify({ success: true, result: [...store].filter(([k]) => k.startsWith(pre)).map(([k, v]) => ({ key: k, size: v.b.length, last_modified: v.at })), result_info: {} })); }
  if (o.method === 'PUT') { store.set(key, { b: Buffer.from(o.body), at: new Date().toISOString() }); return new Response('{}'); }
  gets++; return store.has(key) ? new Response(store.get(key).b) : new Response('', { status: 404 }); };
const { fromPack, packWalk, list, PACKABLE, API } = await import('../tools/twin-r2.mjs');

const W = '1700000000009', base = `${API}/accounts/a/r2/buckets/b`, src = mkdtempSync(join(tmpdir(), 'pk-src-'));
for (let i = 0; i < 150; i++) { const n = `key-${String(i).padStart(4, '0')}.sem`, b = Buffer.alloc(200 + i, i); put(`twins/${W}/${n}`, b); writeFileSync(join(src, n), b); }
for (const n of ['live.json', 'onref.json', 'segments-masks.npz', 'key-0001.yk']) { put(`twins/${W}/${n}`, 'kept beside it'); writeFileSync(join(src, n), 'kept beside it'); }
writeFileSync(join(src, 'key-0149.sem'), 'cut short');           // (one that is not here as the bucket has it)
const r = await packWalk(base, 'x', W, src); assert.equal(r.files, 149, 'only what is here whole'); assert.equal(r.of, 150, 'and nothing the tools or the owner write');
assert.equal(await packWalk(base, 'x', W, src), null, 'packed already');
const want = async () => (await list(base, 'x', `twins/${W}/`)).map((o) => ({ n: o.key.split('/').pop(), size: o.size, at: o.last_modified }));
// one part sent again since (newer, the same size), one of another size
store.set(`twins/${W}/key-0003.sem`, { b: Buffer.alloc(203, 99), at: new Date(Date.now() + 60000).toISOString() }); store.set(`twins/${W}/key-0004.sem`, { b: Buffer.alloc(77, 1), at: store.get(`twins/${W}/key-0004.sem`).at });
const out = mkdtempSync(join(tmpdir(), 'pk-out-')); gets = 0; const got = await fromPack(W, out, await want());
assert.equal(got.size, 147); assert.ok(!got.has('key-0003.sem') && !got.has('key-0004.sem') && !got.has('key-0149.sem') && !got.has('live.json')); assert.ok(gets <= 2, `the pack and what it holds, no more (${gets})`);
for (const n of got) assert.deepEqual(readFileSync(join(out, n)), store.get(`twins/${W}/${n}`).b); assert.equal(readdirSync(out).length, 147, 'and nothing else is laid there');
gets = 0; assert.equal((await fromPack(W, mkdtempSync(join(tmpdir(), 'pk-o2-')), await want())).size, 147); assert.equal(gets, 1, 'a second asking has the file here');
assert.equal((await fromPack('1700000000010', out, (await want()))).size, 0, 'a walk with no pack: read as ever'); assert.equal((await fromPack(W, out, (await want()).slice(0, 20))).size, 0, 'a few parts are read by themselves');
for (const n of ['cloud-0001.bin', 'key-0012.jpg', 'weaklabels-0003.bin', 'keys-0002.json']) assert.ok(PACKABLE.test(n)); for (const n of ['key-0001.yk', 'live.json', 'mapcloud.bin', 'view-kind.bin', 'planes.json', 'start.json', 'key-0001.ade']) assert.ok(!PACKABLE.test(n));
console.log('a walk\'s pack (its parts in one file, checked against the listing): ok');
