/**
 * WHAT IS PUT BEFORE THE OWNER'S EYES, AND WHAT THEY SAY OF IT (core session, 2026-12-31): the route (scan/src/eyes.js), the
 * pure parts of the pages (scan/public/eyes-tools.js), the first page's line and the bench's way in (scan/tools/eyes-r2.mjs).
 * The one thing that matters above all: nothing the owner said is ever lost. node scan/test/eyes.test.js
 */
import assert from 'node:assert/strict';
import { mkdtempSync, writeFileSync, readFileSync, rmSync, existsSync } from 'node:fs';
import { join } from 'node:path';
import { tmpdir } from 'node:os';
import { eyes, same, whyNot, standing, FILE, MAX_SAID } from '../src/eyes.js';
import { ANSWERS, answerOf, entryOf, joined, keeper, latest, looksOf, readAsks, readTrial, standing as kept_ } from '../public/eyes-tools.js';
import { waiting } from '../public/eyes-wait.js';
import { run, mayPut, mayDrop } from '../tools/eyes-r2.mjs';

const made = () => {
  const m = new Map(); let n = 0;
  return { m, get: async (k) => { const o = m.get(k); return o ? { ...o, body: new Response(o.bytes).body, size: o.bytes.length } : null; },
    put: async (k, v, opt = {}) => { const c = opt.onlyIf, had = m.get(k); if (c instanceof Headers ? had : c?.etagMatches && c.etagMatches !== had?.etag) return null; const o = { bytes: Buffer.from(typeof v === 'string' ? v : new Uint8Array(v)), etag: `e${++n}` }; m.set(k, o); return o; } };
};
const asker = (R2, admin = true) => (method, q, body, h = {}) => { const u = `https://s.example/api/scan/eyes${q}`; return eyes(new Request(u, { method, headers: h, ...(body === undefined ? {} : { body: typeof body === 'string' ? body : JSON.stringify(body) }) }), { TWIN: R2 }, new URL(u), { isAdmin: async () => admin }); };

/* ---- the route ---- */
{
  const R2 = made(), ask = asker(R2), A = '?lot=second&file=answers.json';
  assert.equal(await eyes(new Request('https://s.example/api/scan/twin'), {}, new URL('https://s.example/api/scan/twin'), {}), null, 'another route is not its');
  for (const [m, q] of [['GET', ''], ['GET', A], ['PUT', A], ['DELETE', A]]) { const r = await asker(R2, false)(m, q); assert.equal(r.status, 404, 'the admin alone, whatever is asked'); assert.deepEqual(await r.json(), { error: 'Not found' }); }
  const none = await ask('GET', A); assert.equal(none.status, 404); assert.deepEqual(await none.json(), { error: 'not made yet' }, 'nothing said yet is told apart from signed out, or an empty file would be written over a full one');
  assert.equal((await ask('PUT', A, { answers: [] })).status, 428, 'no writing without saying what was read');
  const e1 = { id: 'a', ask: 'x-1', say: 'deck', sq: [[1, 2]] }, e2 = { id: 'b', ask: 'x-2', say: 'lawn', sq: [[3, 4]] };
  assert.equal((await ask('PUT', A, { v: 1, answers: [e1] }, { 'X-If-Version': 'none' })).status, 200);
  const v = (await ask('GET', A)).headers.get('X-Version'); assert.ok(v);
  assert.equal((await ask('PUT', A, { answers: [e1, e2] }, { 'X-If-Version': 'none' })).status, 412, 'two pages at once: the second reads again');
  for (const [l, why] of [[[e2], 'one left out'], [[{ ...e1, say: 'lawn' }], 'one altered'], [[{ ...e1, sq: [[1, 3]] }], 'one altered inside'], [[e1, e1], 'one twice'], [[e1, { say: 'x' }], 'one with no id'], [undefined, 'no list']]) assert.equal((await ask('PUT', A, { answers: l }, { 'X-If-Version': v })).status, 409, why);
  assert.equal((await ask('PUT', A, '{"answers":', { 'X-If-Version': v })).status, 400); assert.equal((await ask('PUT', A, 'x'.repeat(MAX_SAID + 1), { 'X-If-Version': v })).status, 413);
  assert.equal(R2.m.size, 1, 'nothing of all that was kept');
  assert.equal((await ask('PUT', A, { v: 1, answers: [{ sq: [[1, 2]], say: 'deck', ask: 'x-1', id: 'a' }, e2] }, { 'X-If-Version': v })).status, 200, 'the order of an entry\'s fields is no change');
  const back = [...R2.m.keys()].filter((k) => k.startsWith('eyes-backup/second/answers-')); assert.equal(back.length, 1); assert.deepEqual(JSON.parse(R2.m.get(back[0]).bytes).answers, [e1], 'the one replaced is kept');
  for (const f of ['trial.json', 'questions.json', 'trial-x-a.bin']) assert.equal((await ask('PUT', `?lot=second&file=${f}`, {}, { 'X-If-Version': 'none' })).status, 403, 'the bench\'s files are not a page\'s to write');
  for (const q of ['?lot=third&file=answers.json', '?lot=second&file=../x', '?lot=second&file=owner-edges.json', '?lot=second']) assert.equal((await ask('GET', q)).status, 400);
  for (const m of ['DELETE', 'POST', 'PATCH']) assert.equal((await ask(m, A)).status, 405, 'nothing can be deleted');
  await R2.put('eyes/first/looks.json', '{damaged'); assert.equal((await ask('PUT', '?lot=first&file=looks.json', { looks: [] }, { 'X-If-Version': R2.m.get('eyes/first/looks.json').etag })).status, 409, 'a damaged file is left as it is'); R2.m.delete('eyes/first/looks.json');
  // what waits
  await R2.put('eyes/second/questions.json', JSON.stringify({ asks: ['x-1', 'x-2', 'x-3'].map((id) => ({ id, photos: [{}] })).concat({ id: 'x-4', photos: [] }) })); await R2.put('eyes/second/trial.json', JSON.stringify({ id: 't1' })); await R2.put('eyes/first/trial.json', JSON.stringify({ id: 't2', hard: true }));
  await R2.put('eyes/second/looks.json', JSON.stringify({ looks: [{ id: '1', trial: 't1' }, { id: '2', trial: 't1' }, { id: '3', undo: '1' }, { id: '4', trial: 't0' }] }));
  const w = (await (await ask('GET', '')).json()).lots; assert.deepEqual(w, [{ lot: 'second', trial: { id: 't1', said: 1 }, asks: 1 }, { lot: 'first', trial: null, asks: 0 }], 'a trial too small to see is not named');
  // the lines along a roof's edge: files of their own, held to the same rules, and waiting beside the others
  const E = '?lot=first&file=eaves-said.json'; await R2.put('eyes/first/eaves.json', JSON.stringify({ asks: ['e-1', 'e-2'].map((id) => ({ id, photos: [{}] })) })); assert.equal((await ask('PUT', E, { answers: [{ id: 'z', ask: 'e-1', say: 'here' }] }, { 'X-If-Version': 'none' })).status, 200); assert.equal((await ask('PUT', E, { answers: [] }, { 'X-If-Version': (await ask('GET', E)).headers.get('X-Version') })).status, 409, 'nothing said of them is lost either');
  assert.equal((await ask('PUT', '?lot=first&file=eaves.json', {}, { 'X-If-Version': 'none' })).status, 403); assert.deepEqual((await (await ask('GET', '')).json()).lots.map((l) => l.asks), [1, 1]); assert.ok(!R2.m.has('eyes/first/answers.json'));
  // the lines the map shows today (6.121): a third pair of files, which leaves the other two as they are
  { const l = '?lot=first&file=lines-said.json', was = R2.m.get('eyes/first/eaves-said.json'); await R2.put('eyes/first/lines.json', JSON.stringify({ asks: ['l-1', 'l-2'].map((id) => ({ id, photos: [{}] })) })); assert.deepEqual((await (await ask('GET', '')).json()).lots.map((x) => x.asks), [1, 3]); assert.equal((await ask('PUT', l, { answers: [{ id: 'y', ask: 'l-1', say: 'none' }] }, { 'X-If-Version': 'none' })).status, 200); assert.deepEqual((await (await ask('GET', '')).json()).lots.map((x) => x.asks), [1, 2]);
    assert.equal((await ask('PUT', l, { answers: [] }, { 'X-If-Version': (await ask('GET', l)).headers.get('X-Version') })).status, 409); assert.equal((await ask('PUT', '?lot=first&file=lines.json', {}, { 'X-If-Version': 'none' })).status, 403); assert.equal(R2.m.get('eyes/first/eaves-said.json'), was); }
  // the crowns (6.125): a fourth pair
  { const l = '?lot=second&file=pines-said.json'; await R2.put('eyes/second/pines.json', JSON.stringify({ asks: ['p-1', 'p-2'].map((id) => ({ id, photos: [{}] })) })); assert.deepEqual((await (await ask('GET', '')).json()).lots.map((x) => x.asks), [3, 2]); assert.equal((await ask('PUT', l, { answers: [{ id: 'y', ask: 'p-1', say: 'bare' }] }, { 'X-If-Version': 'none' })).status, 200); assert.deepEqual((await (await ask('GET', '')).json()).lots.map((x) => x.asks), [2, 2]);
    assert.equal((await ask('PUT', l, { answers: [] }, { 'X-If-Version': (await ask('GET', l)).headers.get('X-Version') })).status, 409); assert.equal((await ask('PUT', '?lot=second&file=pines.json', {}, { 'X-If-Version': 'none' })).status, 403); }
  await R2.put('eyes/second/trial-t1-a.bin', 'abcd'); const b = await ask('GET', '?lot=second&file=trial-t1-a.bin'); assert.equal(b.headers.get('Content-Length'), '4'); assert.match(b.headers.get('Cache-Control'), /private/);
  assert.ok(FILE.test('trial-nm3gabc-b.bin') && !FILE.test('trial-a.bin') && !FILE.test('xtrial.json'));
  assert.ok(same({ a: [1, { b: null }] }, { a: [1, { b: null }] }) && !same({ a: 1 }, { a: 1, b: undefined }) && !same([1], { 0: 1 }) && !same(null, {})); assert.equal(whyNot(null, { l: [{ id: '1' }] }, 'l'), ''); assert.deepEqual(standing([{ id: '1' }, { id: '2', undo: '1' }]), []);
}
/* ---- the first page's line ---- */
{
  assert.deepEqual(waiting(null), []); assert.deepEqual(waiting({ lots: [{ lot: 'second', trial: { id: 't', said: 2 }, asks: 0 }, { lot: 'elsewhere', asks: 4 }] }), []);
  assert.deepEqual(waiting({ lots: [{ lot: 'second', trial: { id: 't', said: 0 }, asks: 2 }, { lot: 'first', trial: null, asks: 1 }] }).map((x) => x[1]), ['/ask.html', '/together.html?lot=second&trial=1']); assert.match(waiting({ lots: [{ lot: 'first', asks: 1 }] })[0][0], /^one place /);
}
/* ---- what is said, put together ---- */
{
  const e = entryOf({ say: 'deck' }, 5); assert.ok(e.id && e.at === '1970-01-01T00:00:00.005Z'); assert.notEqual(entryOf({}, 5).id, e.id);
  const f = joined({ v: 1, other: 7, l: [{ id: 'a' }] }, 'l', [{ id: 'a', x: 1 }, { id: 'b' }]); assert.deepEqual(f, { v: 1, other: 7, l: [{ id: 'a' }, { id: 'b' }] }, 'what is there stays as it is'); assert.deepEqual(joined(null, 'l', []), { v: 1, l: [] });
  const L = [{ id: '1', k: 'p', s: 1 }, { id: '2', k: 'p', s: 2 }, { id: '3', k: 'q', s: 3 }, { id: '4', undo: '2' }, null]; const m = latest(L, (x) => x.k); assert.equal(m.get('p').s, 1, 'the last taken back, the one before it stands'); assert.equal(m.get('q').s, 3); assert.equal(latest(null, String).size, 0);
  // a look with the ground drawn as one surface is of that drawing: neither way hides or takes back the other's word, whichever was said last (docs/TWIN-TUNING.md 6.122 (14))
  const W = [{ id: 'a', trial: 't', place: '1', say: 'today' }, { id: 'b', trial: 't', place: '1', say: 'trial', ground: 'surface' }, { id: 'c', trial: 't', place: '2', say: 'same', ground: 'surface' }, { id: 'd', trial: 'older', place: '2', say: 'same' }], of = (e, w) => [...looksOf(e, 't', w)].map(([k, v]) => k + v.say).join();
  assert.equal(of(W), '1today'); assert.equal(of(W, 'surface'), '1trial,2same'); assert.equal(of([...W, { id: 'e', undo: 'b' }]), '1today'); assert.equal(of([...W, { id: 'e', undo: 'b' }], 'surface'), '2same'); assert.equal(of([...W, { id: 'e', trial: 't', place: '1', say: 'trial' }]), '1trial'); assert.equal(looksOf(null, 't').size, 0);
}
/* ---- held on the phone until the site has it ---- */
{
  const R2 = made(), ask = asker(R2), box = () => { const m = new Map(); return { get length() { return m.size; }, key: (i) => [...m.keys()][i], getItem: (k) => m.get(k) ?? null, setItem: (k, v) => m.set(k, String(v)), removeItem: (k) => m.delete(k), m }; };
  let down = false, out = false; const fetchIt = (init = {}) => { if (down) return Promise.reject(new TypeError('Failed to fetch')); return asker(R2, !out)(init.method || 'GET', '?lot=second&file=answers.json', init.body, init.headers); };
  const words = [], store = box(), T = { v: 1e9 }, K = (s = store) => keeper({ name: 'n', list: 'answers', fetchIt, tell: (t) => words.push(t), store: s, later: () => 1, now: () => ++T.v }), kept = () => JSON.parse(R2.m.get('eyes/second/answers.json').bytes).answers;
  const a = K(); await a.open(); a.add({ ask: '1', say: 'deck' }); await a.save(); assert.equal(kept().length, 1); assert.equal(words.at(-1), 'Saved.'); assert.equal(a.waits(), 0);
  down = true; a.add({ ask: '2', say: 'lawn' }); await a.save(); assert.match(words.at(-1), /No signal/); assert.equal(a.waits(), 1); assert.equal(a.entries().length, 2, 'the page knows it all the same');
  await assert.rejects(K().open(), /fetch/); down = false; const b = K(); await b.open(); assert.equal(b.waits(), 1, 'a page opened later finds what waited'); await b.save(); assert.deepEqual(kept().map((e) => e.ask), ['1', '2']); await a.save(); assert.equal(kept().length, 2, 'and the first page does not send it twice'); assert.equal(a.waits(), 0);
  // two phones at once
  const c = K(box()), d = K(box()); await c.open(); await d.open(); c.add({ ask: '3', say: 'deck' }); d.add({ ask: '4', say: 'steps' }); await Promise.all([c.save(), d.save()]); for (const k of [c, d]) while (k.waits()) await k.save(); assert.deepEqual(kept().map((e) => e.ask).sort(), ['1', '2', '3', '4'], 'neither writes over the other');
  // signed out: told so, held, and never an empty file
  out = true; await assert.rejects(K(box()).open(), /signed in/); c.add({ ask: '5', say: 'cant' }); await c.save(); assert.match(words.at(-1), /signed in/); assert.equal(c.waits(), 1); out = false; await c.save(); assert.equal(kept().length, 5);
  c.add({ undo: kept()[0].id }); await c.save(); assert.equal(kept().length, 6, 'taking back is an entry too'); assert.equal(latest(c.entries(), (e) => e.ask).has('1'), false);
  const full = K({ get length() { throw new Error('no'); }, getItem() { throw new Error('no'); }, setItem() { throw new Error('no'); } }); await full.open(); full.add({ ask: '6', say: 'deck' }); await full.save(); assert.equal(kept().length, 7, 'a phone with no room for it still sends it');
}
/* ---- the bench's files, read with care ---- */
{
  const t = { id: 't', say: 's', a: { file: 'trial-t-a.bin', n: 2 }, b: { file: 'trial-t-b.bin' }, shift: [0, 1, 2], places: [{ id: '1', at: [1, 2, 3], az: 90, ft: 14 }, { id: '2', at: [1, 2], az: 0 }, null, { id: '3', at: [1, 2, 3], az: 0, ft: 900 }] };
  assert.equal(readTrial(t).live, true); assert.equal(readTrial({ ...t, live: false }).live, false, 'a pair whose first map is not the live one says so on the page');
  const T = readTrial(t); assert.deepEqual(T.places.map((p) => [p.id, p.ft]), [['1', 14], ['3', 60]]); for (const bad of [null, 3, {}, { ...t, shift: [0, 1] }, { ...t, a: { file: '../x' } }, { ...t, b: null }, { ...t, id: 4 }]) assert.equal(readTrial(bad), null); assert.deepEqual(readTrial({ ...t, places: 'x' }).places, []);
  const p = { walk: '1', key: 'key-0001.jpg', out: [[[0, 0], [1, 0], [1, 1]]], cam: [1] }, q = { id: 'r-1', kind: 'floor', sq: [[1, 2]], up: [3], photos: [p, { ...p, key: 'x.jpg' }, { ...p, out: [] }, { ...p, out: [[[0, null], [1, 1]]] }] };
  assert.deepEqual(kept_([{ id: '1', ask: 'a' }, { id: '2', ask: 'a' }, { id: '3', undo: '1' }, null]).map((e) => e.id), ['2']); const A = readAsks({ asks: [q, { ...q, id: '' }, { ...q, kind: 'constructor' }, { ...q, photos: [] }, null] }); assert.equal(A.length, 1); assert.equal(A[0].photos.length, 1); assert.deepEqual(readAsks(null), []); assert.deepEqual(readAsks({ asks: 4 }), []);
  assert.deepEqual(answerOf({ run: 'r', cellM: 0.3048, graph: 'g', asks: [1] }, A[0], 'deck', 'n'), { ask: 'r-1', run: 'r', kind: 'floor', say: 'deck', note: 'n', sq: [[1, 2]], up: [3], cellM: 0.3048, graph: 'g', photos: [{ walk: '1', key: 'key-0001.jpg', cam: [1] }] }); assert.equal(ANSWERS.floor.length, 9);
  const ln = { a: [1, 2, 3], b: [2, 2, 3], n: [0, 1] }, ep = { walk: '1', key: 'key-0002.jpg', line: [[0.1, 0.2], [0.3, 0.2]], band: [[0.1, 0.1], [0.3, 0.1], [0.3, 0.3], [0.1, 0.3]], cam: [2] }, eq = { id: 'e-1', kind: 'eave', line: ln, doubt: 9, ft: 5, of: 'p1', graph: 'g1', photos: [ep, { ...ep, line: [[0, 1]] }, { ...ep, band: null }, p] };
  const B = readAsks({ asks: [eq, { ...eq, line: null }, { ...eq, doubt: undefined }, { ...eq, photos: [p] }, { ...eq, kind: 'floor' }] }); assert.equal(B.length, 1); assert.equal(B[0].photos.length, 1);
  assert.deepEqual(answerOf({ run: 'r' }, B[0], 'off', ''), { ask: 'e-1', run: 'r', kind: 'eave', say: 'off', line: ln, doubt: 9, ft: 5, of: 'p1', graph: 'g1', photos: [{ walk: '1', key: 'key-0002.jpg', cam: [2] }] }, 'no squares: what reads the floor answers (owner_truth.py) never takes one of these');
  const lq = { ...eq, kind: 'line', cls: 'planted', doubts: [4, 7], of: '1:2', graph: 'live' }, C = readAsks({ asks: [lq, { ...lq, line: null }] }); assert.equal(C.length, 1); assert.deepEqual(answerOf({ run: 'r' }, C[0], 'none'), { ask: 'e-1', run: 'r', kind: 'line', say: 'none', line: ln, doubt: 9, ft: 5, of: '1:2', graph: 'live', cls: 'planted', doubts: [4, 7], photos: [{ walk: '1', key: 'key-0002.jpg', cam: [2] }] }, 'what it was is kept with the answer, so the next batch takes nothing from it');
  const nr = { ...p, near: [[[0.1, 0.1], [0.2, 0.1], [0.2, 0.2]]] }, pq = { id: 'p-1', kind: 'pine', crown: 7, of: 'pn1', photos: [p, nr, { ...p, near: [] }, ep] }, D = readAsks({ asks: [pq, { ...pq, crown: '7' }, { ...pq, of: null }] }); assert.equal(D.length, 1); assert.equal(D[0].photos.length, 2); assert.deepEqual(answerOf({ run: 'r' }, D[0], 'ivy'), { ask: 'p-1', run: 'r', kind: 'pine', say: 'ivy', crown: 7, of: 'pn1', photos: [1, 1].map(() => ({ walk: '1', key: 'key-0001.jpg', cam: [1] })) }, 'the crown goes back with the word (owner_pines.py)');
}
/* ---- the bench's way in ---- */
{
  const d = mkdtempSync(join(tmpdir(), 'eyes-')), m = new Map([['eyes/second/looks.json', 'L'], ['eyes/second/answers.json', 'A'], ['eyes/second/trial-old-a.bin', '1'], ['eyes/second/trial-old-b.bin', '1'], ['eyes/second/questions.json', 'Q1'], ['eyes/first/trial-old-a.bin', '1']]), order = [], said = [];
  const store = { list: async (p) => [...m.keys()].filter((k) => k.startsWith(p)), read: async (k) => (m.has(k) ? Buffer.from(m.get(k)) : null), write: async (k, b) => { order.push(k); m.set(k, String(b)); }, drop: async (k) => { order.push(`-${k}`); m.delete(k); } }, go = (...a) => run(a, store, (s) => said.push(s));
  const f = (n, t) => { writeFileSync(join(d, n), t); return join(d, n); }, T = f('trial.json', JSON.stringify({ id: 'n', a: { file: 'trial-n-a.bin' }, b: { file: 'trial-n-b.bin' } })), a = f('trial-n-a.bin', 'x'), b = f('trial-n-b.bin', 'y');
  await go('put', 'second', T, a, b); assert.equal(order[2], 'eyes/second/trial.json', 'the file that names the others goes last'); assert.ok(!m.has('eyes/second/trial-old-a.bin') && m.has('eyes/first/trial-old-a.bin') && m.get('eyes/second/looks.json') === 'L');
  await assert.rejects(go('put', 'second', T, a), /not put with it/); await assert.rejects(go('put', 'second', a, b), /trial\.json/); await assert.rejects(go('put', 'third', T), /which lot/); for (const n of ['answers.json', 'looks.json']) await assert.rejects(go('put', 'second', f(n, '{}')), /never written from here/); for (const n of ['x.json', 'mapcloud.bin', 'mapcloud-trial.bin', 'structures.json']) await assert.rejects(go('put', 'second', f(n, '{}')), /not a file of these/, 'the live map\'s own files least of all');
  await go('put', 'second', f('questions.json', 'Q2')); assert.equal(m.get('eyes/second/questions.json'), 'Q2'); assert.ok([...m].some(([k, v]) => k.startsWith('eyes-backup/second/questions-') && v === 'Q1'));
  await go('put', 'second', f('eaves.json', 'E1')); await go('put', 'second', f('eaves.json', 'E2')); assert.ok([...m].some(([k, v]) => k.startsWith('eyes-backup/second/eaves-') && v === 'E1') && m.get('eyes/second/questions.json') === 'Q2', 'neither batch takes the place of the other'); await assert.rejects(go('put', 'second', f('eaves-said.json', '{}')), /never written from here/); m.delete('eyes/second/eaves.json'); await go('put', 'second', f('lines.json', 'L1')); await go('put', 'second', f('lines.json', 'L2')); assert.ok([...m].some(([k, v]) => k.startsWith('eyes-backup/second/lines-') && v === 'L1') && m.get('eyes/second/questions.json') === 'Q2'); await assert.rejects(go('put', 'second', f('lines-said.json', '{}')), /never written from here/); m.delete('eyes/second/lines.json'); await go('put', 'second', f('pines.json', 'P1')); await go('put', 'second', f('pines.json', 'P2')); assert.ok([...m].some(([k, v]) => k.startsWith('eyes-backup/second/pines-') && v === 'P1')); await assert.rejects(go('put', 'second', f('pines-said.json', '{}')), /never written from here/); m.delete('eyes/second/pines.json');
  await go('get', 'second', join(d, 'got'), 'answers.json', 'trial-zz-a.bin'); assert.equal(readFileSync(join(d, 'got', 'answers.json'), 'utf8'), 'A'); assert.ok(!existsSync(join(d, 'got', 'trial-zz-a.bin')) && said.includes('  not there: trial-zz-a.bin'));
  await go('drop', 'second'); assert.deepEqual([...m.keys()].filter((k) => k.startsWith('eyes/second/')).sort(), ['eyes/second/answers.json', 'eyes/second/looks.json', 'eyes/second/questions.json']); assert.ok(!mayDrop('answers.json') && !mayDrop('looks.json') && !mayDrop('questions.json') && !mayPut('answers.json') && mayPut('trial-n-a.bin'));
  await assert.rejects(go('wipe', 'second'), /put\|get\|drop/); rmSync(d, { recursive: true });
}
console.log('the owner\'s eyes: ok');
