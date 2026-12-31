// Why the app closed by itself (lib/closings.js, src/closings.js, tools/closings.mjs): told on the page, kept on the site, printed in a public log; and the
// lighter replay after one that closed the app. The admin only; no links, no places.
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { isAdmin } from '../src/index.js';
import site from '../src/index.js';
import { closings, MOST } from '../src/closings.js';
import { WITHOUT, cleanClosings, cleanEntry, closingLine, where, noteDied, noteEnded, isLight, lightLine } from '../lib/closings.js';
import { newest, linesOf } from '../tools/closings.mjs';
import { newTwin, metaOf } from '../lib/twin.js';

const T = 1798700000000, W = '1700000000001';
const run = { what: 'replay', walk: W, light: false, depth: true, labels: true, street: true, grabW: 1080, file: '5400 MB: ftyp mdat(5390 MB) moov(8.1 MB)', pid: 7, from: T - 9000, at: T - 1000, arcore: '1.57.253',
  steps: [['ARCore made', 3], ['its settings', 210], ['the recording opened', 260], ['ARCore started', 900]], frames: 0, tracked: 0, status: '', caught: {}, javaMb: 20, javaMostMb: 512, nativeMb: 90, heldMb: 400, freeMb: 2100, low: false };
const crash = { id: `x${T}-7`, at: T, whose: 'app', reason: 'native crash', status: 11, said: 'crash', importance: 100, pssMb: 612, rssMb: 700, run,
  native: { signal: 'SIGSEGV SEGV_MAPERR', abort: 'no place 41.1234567,-70.7654321 https://a.example/b?key=1', cause: 'null pointer', thread: 'GLThread', upS: 40, frames: ['com.google.ar.core libarcore_c.so 0x12ab (build 0123456789ab)', 'libc.so __start_thread+64'] } };
const from = (list) => ({ v: 1, app: '1.37', code: 137, android: 34, device: 'a phone', arcore: '1.57.253', list });

/* ---- what is kept of one ---- */
const c = cleanClosings(from([crash, { id: '../x', at: T }, null, { id: 'x1-1', at: 5 }]));
assert.equal(c.list.length, 1, 'only what is an entry');
assert.equal(c.list[0].native.abort, 'no place #,# <link>', 'no places, no links');
assert.equal(c.list[0].run.seconds, 8);
assert.equal(cleanClosings(from([])), null); assert.equal(cleanClosings(null), null); assert.equal(cleanClosings({ list: 'x' }), null);
assert.deepEqual(cleanEntry(JSON.parse(JSON.stringify(c.list[0]))).native, c.list[0].native, 'cleaned twice is cleaned once');
assert.equal(cleanEntry({ ...crash, lat: 41.5, run: { ...run, geo: { lat: 41.5 }, walk: 'a b/c' } }).lat, undefined);
assert.ok(!JSON.stringify(cleanEntry({ ...crash, lat: 41.5, run: { ...run, geo: { lat: 41.5 }, walk: 'a b/c' } })).includes('41.5'), 'nothing not named is kept');
{ const odd = cleanClosings(from([{ ...crash, run: { ...run, caught: { 'update: X': 3 } }, java: { thread: 'main', stack: ['a', 'b'] }, main: ['at x'] }])); assert.deepEqual(cleanClosings(odd), odd, 'the site and the print clean what the page cleaned: the same'); assert.deepEqual(odd.list[0].run.caught, [['update: X', 3]]); }

assert.deepEqual(cleanClosings(from([{ ...crash, id: `p${T - 5000}-7`, at: T - 5000 }, crash])).list.map((e) => e.at), [T, T - 5000], 'the newest first, whichever the app put first');

/* ---- the line on the page ---- */
const when = (ms) => (ms === +W ? 'THEN' : 'NOW');
assert.equal(closingLine(c.list[0], when), 'The app closed by itself while replaying the walk of THEN, about 8 s in (NOW): it crashed inside Google\'s AR software.');
assert.equal(closingLine(cleanEntry({ id: `x${T}-8`, at: T, whose: 'app', reason: 'native crash' }), when), 'The app closed by itself (NOW): it crashed inside some native code.');
assert.equal(closingLine(cleanEntry({ id: `p${T}-8`, at: T, whose: 'page', reason: 'page taken back', run: { ...run, what: 'walk', at: run.from } }), when), 'The app\'s page stopped by itself while a walk was under way, at its start (NOW): the phone took the page\'s memory back.');
assert.match(closingLine(cleanEntry({ id: `f${T}-8`, at: T, whose: 'app', reason: 'not said by Android', run }), when), /did not say why/);
assert.equal(where({ frames: ['libc.so abort+1', 'libstagefright_codecbase.so x+1'] }), 'the phone\'s video player');
assert.equal(where({ frames: ['libc.so abort+1', 'libodd.so x+1'] }), 'the phone\'s own software (libodd.so)');

/* ---- the lighter replay ---- */
let memo = noteDied(null, c.list);
assert.ok(isLight(memo, W)); assert.ok(!isLight(memo, '1700000000002')); assert.ok(!isLight(null, W));
assert.equal(noteDied(memo, c.list).walks[W], 1, 'told again before the site had it: counted once');
assert.equal(noteDied(memo, [{ ...c.list[0], id: 'x1798700009999-9' }]).walks[W], 2);
for (const other of [{ whose: 'page', reason: 'page crash' }, { reason: 'java crash' }, { importance: 400 }, { reason: 'not said by Android' }, { run: { ...c.list[0].run, what: 'walk' } }, { run: undefined }]) assert.ok(!isLight(noteDied(null, [{ ...c.list[0], ...other }]), W), `not for ${JSON.stringify(other).slice(0, 40)}`);
assert.match(lightLine(memo, W), /closed the app once.*without Google.*Depth, pictures and points are kept/); assert.equal(lightLine(memo, 'z'), '');
assert.ok(isLight(noteEnded(memo, W, true), W), 'a lighter one that ended says nothing of the whole one');
assert.ok(!isLight(noteEnded(memo, W, false), W), 'a whole one that ended does'); assert.equal(noteEnded(null, W, false), null);
assert.deepEqual(metaOf(newTwin({ walk: 'w', without: WITHOUT })).without, ['semantics', 'geospatial'], 'what is kept says so'); assert.equal('without' in metaOf(newTwin({ walk: 'w' })), false);

/* ---- the site ---- */
const objs = new Map(), TWIN = { put: async (k, b) => { objs.set(k, String(b)); } };
const lawnmap = (who) => ({ fetch: async () => new Response(JSON.stringify({ user: { admin: who === 'admin' } }), { headers: { 'Content-Type': 'application/json' } }) });
const env = (who) => ({ LAWNMAP_HOST: 'lawnmap.example.com', LAWNMAP: lawnmap(who), TWIN });
const U = 'https://scan.example.com/api/scan/closings';
const call = (who, method, body) => closings(new Request(U, { method, headers: { Cookie: 'lm_session=x' }, body }), env(who), new URL(U), { isAdmin });
assert.equal(await closings(new Request('https://scan.example.com/api/scan/closing'), env('admin'), new URL('https://scan.example.com/api/scan/closing'), { isAdmin }), null, 'not its route');
assert.equal((await call('user', 'POST', '{}')).status, 404); assert.equal((await call('admin', 'GET')).status, 405);
assert.equal((await call('admin', 'POST', '{no')).status, 400); assert.equal((await call('admin', 'POST', 'x'.repeat(MOST + 1))).status, 413);
assert.deepEqual(await (await call('admin', 'POST', '{}')).json(), { ok: true, kept: [] }); assert.equal(objs.size, 0);
const sent = JSON.stringify(c);
assert.deepEqual(await (await call('admin', 'POST', sent)).json(), { ok: true, kept: [crash.id] }); await call('admin', 'POST', sent);
assert.deepEqual([...objs.keys()], [`closings/${T}-${crash.id}.json`], 'sent twice, kept once');
assert.equal((await site.fetch(new Request(U, { method: 'POST', headers: { Cookie: 'x' }, body: sent }), env('admin'))).status, 200, 'the Worker has the route');

/* ---- the log ---- */
const lines = linesOf(objs.values().next().value).join('\n');
assert.match(lines, /app native crash \(11\) \| app 1\.37, Android 34, ARCore 1\.57\.253/); assert.match(lines, /last written 8 s in, 0 frames/); assert.match(lines, /ARCore started 900/); assert.match(lines, /#0 com\.google\.ar\.core libarcore_c\.so 0x12ab/);
assert.ok(!/a phone|41\.12|https?:/.test(lines), 'no phone, place or link in a public log');
assert.deepEqual(newest([`closings/5-x5-1.json`, 'closings/90-x90-1.json', 'closings/odd.json'], 1), ['closings/90-x90-1.json']);

/* ---- the app's half says what this one reads ---- */
const kt = (f) => readFileSync(new URL(`../../android/app/src/main/java/app/lawnmapper/ar/${f}.kt`, import.meta.url), 'utf8');
for (const k of ['whose', 'reason', 'status', 'said', 'importance', 'pssMb', 'rssMb', 'noTrace', 'main', 'native', 'signal', 'abort', 'cause', 'thread', 'upS', 'frames', 'stack', 'steps', 'tracked', 'caught', 'javaMb', 'javaMostMb', 'nativeMb', 'heldMb', 'freeMb', 'low', 'arcore']) assert.ok(kt('Closings').includes(`put("${k}"`), k);
for (const k of ['what', 'walk', 'light', 'depth', 'labels', 'street', 'grabW']) assert.ok(kt('MainActivity').includes(`put("${k}"`), k);
for (const r of ['native crash', 'java crash', 'freeze', 'low memory', 'signal', 'page crash', 'page taken back']) assert.ok(kt('Closings').includes(`"${r}"`), r);
assert.ok(kt('Bridge').includes('fun closings(): String') && kt('Bridge').includes('fun closingsTold(ids: String)'));
console.log('closings: ok');
