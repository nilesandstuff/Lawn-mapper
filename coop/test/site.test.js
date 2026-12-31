// The whole site against a real SQLite, request by request.
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { DatabaseSync } from 'node:sqlite';
import { createHash } from 'node:crypto';
import worker from '../src/worker.js';
import { nextDue } from '../src/posts.js';
import { toCents, money, text, html, today, isDay } from '../src/html.js';
import { domainFor, firstInvite, wranglerFor } from '../tools/prepare.mjs';

const O = 'https://coop.example.com';
const sql = new DatabaseSync(':memory:');
sql.exec('PRAGMA foreign_keys = ON');
sql.exec(readFileSync(new URL('../schema.sql', import.meta.url), 'utf8'));
const st = (q, args = []) => ({
  bind: (...a) => st(q, a),
  first: async () => { const r = sql.prepare(q).get(...args); return r ? { ...r } : null; },
  all: async () => ({ results: sql.prepare(q).all(...args).map((r) => ({ ...r })) }),
  run: async () => ({ meta: { changes: Number(sql.prepare(q).run(...args).changes) } }),
  go: () => (/^\s*select/i.test(q) ? { results: sql.prepare(q).all(...args) } : { meta: sql.prepare(q).run(...args) }),
});
const files = new Map();
const env = {
  DB: { prepare: (q) => st(q), batch: async (list) => list.map((s) => s.go()) },
  PHOTOS: {
    put: async (k, body, o) => { files.set(k, { body, ...o }); },
    get: async (k) => files.get(k) || null,
    delete: async (k) => { files.delete(k); },
  },
};
const one = (q, ...a) => sql.prepare(q).get(...a);

/** A browser: keeps its cookie. */
function browser(ip = '1.1.1.1') {
  let jar = '';
  const call = async (path, init = {}) => {
    const headers = new Headers(init.headers);
    if (jar) headers.set('Cookie', jar);
    headers.set('CF-Connecting-IP', ip);
    const res = await worker.fetch(new Request(O + path, { ...init, headers }), env);
    const set = res.headers.get('Set-Cookie');
    if (set) jar = /Max-Age=0/.test(set) ? '' : set.split(';')[0];
    return { status: res.status, to: res.headers.get('Location'), type: res.headers.get('Content-Type'), set, headers: res.headers, body: await res.text() };
  };
  return {
    get: (p) => call(p),
    post: (p, data = {}, headers = { Origin: O }) => {
      const f = new FormData();
      for (const [k, v] of Object.entries(data)) for (const x of [v].flat()) f.append(k, x);
      return call(p, { method: 'POST', body: f, headers });
    },
  };
}

let n = 0;
const test = async (name, fn) => { try { await fn(); n++; } catch (e) { console.error(`FAIL ${name}`); throw e; } };

const TOKEN = 'first-token-first-token-1234';
const seed = firstInvite(createHash('sha256').update(TOKEN).digest('hex'));
sql.exec(seed); sql.exec(seed);

const anon = browser('9.9.9.9'), boss = browser(), res = browser('2.2.2.2'), other = browser('3.3.3.3');
const linkIn = (body) => body.match(/\/join\/[\w-]+/)[0];
const invite = async (house, who) => linkIn((await boss.post('/people/invite', { house, for: who })).body);

await test('signed out: every page is the sign in page, and nothing can be posted', async () => {
  for (const p of ['/', '/notices', '/purchases', '/chores', '/polls', '/people', '/account', '/photo/00000000-0000-0000-0000-000000000000', '/nope']) {
    const r = await anon.get(p);
    assert.match(r.body, /<h1>Sign in<\/h1>/, p);
    assert.doesNotMatch(r.body, /House 1|House Maintenance/, p);
  }
  await anon.post('/notices', { title: 'x', house: '' });
  assert.equal(one('SELECT COUNT(*) AS n FROM notices').n, 0);
});

await test('the first officer names the houses; the link works once', async () => {
  assert.equal((await anon.get('/join/not-a-real-token-at-all-1')).status, 404);
  assert.match((await boss.get(`/join/${TOKEN}`)).body, /The other house/);
  const v = { name: 'Ann', email: 'Ann@Example.com', password: 'password1', house1: 'Elm', house2: 'Oak' };
  assert.equal((await boss.post(`/join/${TOKEN}`, { ...v, password: 'short' })).status, 400);
  const r = await boss.post(`/join/${TOKEN}`, v);
  assert.equal(r.status, 303);
  assert.match(r.set, /Max-Age=34560000/); assert.match(r.set, /HttpOnly/);
  assert.match((await boss.get('/')).body, /<h1>Elm<\/h1>/);
  assert.equal((await anon.get(`/join/${TOKEN}`)).status, 404);
  sql.exec('DELETE FROM invites'); sql.exec(seed);
  assert.equal(one('SELECT COUNT(*) AS n FROM invites').n, 0, 'no new first link once there is an officer');
});

await test('invites: one person, a group, and no link outlives its cancel', async () => {
  const l = await invite(1, 'one');
  assert.equal((await res.post(l, { name: 'Bob', email: 'bob@example.com', password: 'password2' })).status, 303);
  assert.equal((await anon.get(l)).status, 404);
  const g = await invite(2, 'many');
  assert.equal((await other.post(g, { name: 'Cat', email: 'cat@example.com', password: 'password3' })).status, 303);
  assert.equal((await anon.get(g)).status, 200);
  assert.equal((await anon.post(g, { name: 'X', email: 'BOB@example.com', password: 'password3' })).status, 400);
  const id = one('SELECT id FROM invites WHERE max_uses IS NULL').id;
  await res.post(`/people/invite/${id}/cancel`);
  assert.equal((await anon.get(g)).status, 200, 'a resident cannot cancel it');
  await boss.post(`/people/invite/${id}/cancel`);
  assert.equal((await anon.get(g)).status, 404);
  assert.equal(one("SELECT officer FROM users WHERE email = 'cat@example.com'").officer, 0);
});

await test('a form from another site is refused, a sister site included', async () => {
  for (const h of [{}, { Origin: 'https://lawnmap.example.com' }, { Origin: 'null' }]) {
    assert.equal((await boss.post('/notices', { title: 'x', house: '' }, h)).status, 403);
  }
});

await test('residents read, officers write', async () => {
  for (const p of ['/people', '/notices/new', '/purchases/new', '/people/1']) assert.equal((await res.get(p)).status, 404, p);
  await res.post('/notices', { title: 'x', house: '' });
  await res.post('/people/2', { house: 1, officer: 1 });
  assert.equal(one('SELECT COUNT(*) AS n FROM notices').n, 0);
  assert.equal(one('SELECT officer FROM users WHERE id = 2').officer, 0);
});

await test('notices: escaped, linked, by house, with a photo', async () => {
  const jpg = new File([new Uint8Array([0xff, 0xd8, 0xff, 1, 2])], 'a.jpg');
  assert.equal((await boss.post('/notices', { title: '<b>Water off</b>', body: 'see https://x.com/a?b=1&c=2.', house: 1, photo: jpg })).to, '/notices');
  const page = (await res.get('/notices')).body;
  assert.match(page, /&lt;b&gt;Water off/);
  assert.match(page, /href="https:\/\/x\.com\/a\?b=1&amp;c=2"/);
  assert.doesNotMatch((await other.get('/notices')).body, /Water off/);
  assert.match((await other.get('/notices?all=1')).body, /Water off/);
  const pic = page.match(/\/photo\/[0-9a-f-]+/)[0];
  assert.equal((await res.get(pic)).type, 'image/jpeg');
  assert.match((await anon.get(pic)).body, /Sign in/);
  assert.equal((await boss.post('/notices', { title: 'x', house: 1, photo: new File(['<svg>'], 'a.jpg') })).status, 400);
  assert.equal((await boss.post('/notices', { title: '', house: 1 })).status, 400);
  assert.equal((await boss.post('/notices', { title: 'x', house: 9 })).status, 400);
  await boss.post('/notices/1', { title: 'Water on', body: '', house: '' });
  assert.equal(files.size, 1, 'an edit keeps the photo');
  await boss.post('/notices/1', { title: 'Water on', body: '', house: '', nophoto: 1 });
  assert.equal(files.size, 0);
  assert.match((await boss.get('/notices/1/edit')).body, /value="Water on"/);
  await boss.post('/notices/1/delete');
  assert.equal(one('SELECT COUNT(*) AS n FROM notices').n, 0);
});

await test('purchases add up', async () => {
  const p = { item: 'Furnace filters', store: 'Menards', cost: '$1,024.50', bought: '2025-03-02', house: 1 };
  await boss.post('/purchases', p);
  await boss.post('/purchases', { ...p, cost: '10', bought: '2025-03-20' });
  await boss.post('/purchases', { ...p, cost: '7.25', bought: '2024-01-01', house: 2 });
  assert.equal((await boss.post('/purchases', { ...p, cost: 'ten' })).status, 400);
  assert.equal((await boss.post('/purchases', { ...p, bought: '2025-02-31' })).status, 400);
  assert.match((await res.get('/purchases')).body, /Total for 2025: <b>\$1,034\.50/);
  assert.match((await res.get('/purchases?year=2024&all=1')).body, /Total for 2024: <b>\$7\.25/);
});

await test('chores: whose, done once, repeated, undone', async () => {
  await boss.post('/chores', { title: 'Salt the steps', house: 1, assignee: 2, due: '2026-01-05', repeats: 'week' });
  assert.match((await res.get('/')).body, /Your chores[^]*Salt the steps/);
  await other.post('/chores/1/done');
  assert.equal(one('SELECT done FROM chores WHERE id = 1').done, null, 'not theirs to finish');
  await res.post('/chores/1/done'); await res.post('/chores/1/done');
  assert.equal(one('SELECT COUNT(*) AS n FROM chores').n, 2);
  const next = one('SELECT * FROM chores WHERE id = 2');
  assert.ok(next.due > today()); assert.equal(next.assignee, 2);
  assert.equal(new Date(next.due).getUTCDay(), new Date('2026-01-05').getUTCDay());
  await other.post('/chores/1/undo');
  assert.ok(one('SELECT done FROM chores WHERE id = 1').done);
  await res.post('/chores/1/undo');
  assert.equal(one('SELECT COUNT(*) AS n FROM chores WHERE done IS NULL').n, 1);
  await boss.post('/chores', { title: 'Take out bins', house: 1, assignee: '', due: '', repeats: '' });
  const id = one("SELECT id FROM chores WHERE title = 'Take out bins'").id;
  await other.post(`/chores/${id}/done`);
  assert.equal(one('SELECT done FROM chores WHERE id = ?', id).done, null, 'the other house');
  await res.post(`/chores/${id}/done`);
  assert.ok(one('SELECT done FROM chores WHERE id = ?', id).done);
  for (const p of ['/', '/notices', '/purchases', '/chores', '/polls']) {
    assert.doesNotMatch((await res.get(p)).body, />0<\/|>\s*0\s*<(?!\/td)|undefined|\[object|Edit|\bnull\b/, `a stray value or an officer's link on ${p}`);
  }
  assert.equal((await boss.get('/chores/1/edit')).status, 200);
});

await test('polls: one vote each, changed not doubled, own house only, closed is closed', async () => {
  assert.equal((await boss.post('/polls', { question: 'Paint?', options: 'Blue', house: 1 })).status, 400);
  await boss.post('/polls', { question: 'Paint?', options: 'Blue\n\nGreen\nBlue', house: 1 });
  const [blue, green] = sql.prepare('SELECT id FROM poll_options ORDER BY id').all().map((o) => o.id);
  assert.match((await res.get('/')).body, /Paint\?/);
  await res.post('/polls/1/vote', { option: [blue, green] });
  assert.equal(one('SELECT COUNT(*) AS n FROM votes').n, 1);
  assert.doesNotMatch((await res.get('/')).body, /Paint\?/);
  await res.post('/polls/1/vote', { option: green });
  assert.equal(one('SELECT option_id AS o FROM votes').o, green);
  await other.post('/polls/1/vote', { option: blue });
  await res.post('/polls/1/vote', { option: 999 });
  assert.equal(one('SELECT COUNT(*) AS n FROM votes').n, 1);
  assert.doesNotMatch((await boss.get('/polls')).body, /Bob/, 'names only when the poll says so');
  await res.post('/polls/1/close');
  assert.equal(one('SELECT closed FROM polls').closed, 0);
  await boss.post('/polls/1/close');
  await boss.post('/polls/1/vote', { option: blue });
  assert.equal(one('SELECT COUNT(*) AS n FROM votes').n, 1);
  await boss.post('/polls', { question: 'Which days?', options: 'Sat\nSun', house: '', multi: 1, show_names: 1, closes: '2020-01-01' });
  await boss.post('/polls/2/reopen');
  await other.post('/polls/2/vote', { option: sql.prepare('SELECT id FROM poll_options WHERE poll_id = 2').all().map((o) => o.id) });
  assert.equal(one('SELECT COUNT(*) AS n FROM votes WHERE poll_id = 2').n, 2);
  assert.match((await other.get('/polls')).body, /Cat<\/div>[^]*1 voted|1 voted[^]*Cat<\/div>/);
  assert.match((await other.get('/polls?change=2')).body, /checked/);
  await boss.post('/polls/2/delete');
  assert.equal(one('SELECT COUNT(*) AS n FROM polls').n, 1);
});

await test('signing in: remembered, wrong tries stop, next stays here', async () => {
  const b = browser('5.5.5.5');
  assert.equal((await b.post('/signin', { email: 'bob@example.com', password: 'nope' })).status, 401);
  const r = await b.post('/signin', { email: ' BOB@example.com ', password: 'password2', next: '/polls' });
  assert.equal(r.to, '/polls');
  assert.match((await b.get('/')).set, /Max-Age=34560000/, 'every page pushes the date out');
  assert.equal((await browser('6').post('/signin', { email: 'bob@example.com', password: 'password2', next: '//evil.com' })).to, '/');
  const c = browser('7.7.7.7');
  for (let i = 0; i < 8; i++) await c.post('/signin', { email: 'bob@example.com', password: 'nope' });
  assert.equal((await c.post('/signin', { email: 'bob@example.com', password: 'password2' })).status, 429);
  assert.equal((await b.post('/signout')).to, '/');
  assert.match((await b.get('/')).body, /Sign in/);
});

await test('account, new password link, removal and coming back', async () => {
  assert.equal((await res.post('/account', { name: 'Bob', email: 'bobby@example.com' })).status, 400, 'needs the current password');
  assert.equal((await res.post('/account', { name: 'Bobby', email: 'bob@example.com' })).to, '/account?saved=1');
  const l = linkIn((await boss.post('/people/2/reset')).body);
  const b = browser('8.8.8.8');
  assert.equal((await b.post(l, { password: 'password9' })).status, 303);
  assert.match((await b.get('/')).body, /Bobby/);
  assert.match((await res.get('/')).body, /Sign in/, 'the old sign ins end');
  await boss.post('/people/1', { house: 2, officer: 0 });
  assert.equal(one('SELECT officer FROM users WHERE id = 1').officer, 1, 'not your own role');
  await boss.post('/people/1/remove');
  assert.equal(one('SELECT active FROM users WHERE id = 1').active, 1);
  await boss.post('/people/2/remove');
  assert.match((await b.get('/')).body, /Sign in/);
  assert.equal((await b.post('/signin', { email: 'bob@example.com', password: 'password9' })).status, 401);
  assert.equal((await b.post(await invite(2, 'officer'), { name: 'Bob', email: 'bob@example.com', password: 'password2' })).status, 303);
  assert.equal(one('SELECT COUNT(*) AS n FROM users').n, 3);
  assert.equal((await b.get('/people')).status, 200);
});

await test('small pieces', async () => {
  assert.equal(toCents('12.5'), 1250); assert.equal(toCents('19.99'), 1999); assert.equal(toCents('-1'), null); assert.equal(toCents(''), null);
  assert.equal(money(123456789), '$1,234,567.89');
  assert.equal(nextDue('2026-01-31', 'month'), '2026-02-28');
  assert.equal(nextDue('2026-12-15', 'month'), '2027-01-15');
  assert.equal(nextDue('2026-12-28', '2weeks'), '2027-01-11');
  assert.ok(!isDay('2026-02-30')); assert.ok(isDay('2028-02-29'));
  assert.equal(today(Date.UTC(2026, 11, 31, 3)), '2026-12-30');
  assert.equal(String(html`${text('<i> (http://a.b/c)')}`), '&lt;i&gt; (<a href="http://a.b/c" target="_blank" rel="noopener noreferrer">http://a.b/c</a>)');
  assert.equal(domainFor('lawnmap.example.com'), 'coop.example.com'); assert.equal(domainFor('example.com'), null);
  assert.doesNotMatch(wranglerFor('a', 'b', false), /r2_buckets/);
});

console.log(`coop: ${n} tests ok`);
