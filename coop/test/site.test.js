// The whole site against a real SQLite, request by request.
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { DatabaseSync } from 'node:sqlite';
import { createHash } from 'node:crypto';
import worker from '../src/worker.js';
import { nextDue } from '../src/posts.js';
import { toCents, money, text, html, today, isDay } from '../src/html.js';
import { daily } from '../src/mail.js';
import { addressIn, domainFor, firstInvite, statements, wranglerFor } from '../tools/prepare.mjs';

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
// The ALTERs make the same columns the schema does.
{
  const cols = (db) => Object.fromEntries(['users', 'notices', 'chores', 'polls', 'projects'].map((n) => [n, db.prepare(`SELECT name, type, "notnull", dflt_value FROM pragma_table_info('${n}') ORDER BY name`).all().map((r) => Object.values(r).join(' '))]));
  const old = new DatabaseSync(':memory:');
  const alters = statements(readFileSync(new URL('../migrations.sql', import.meta.url), 'utf8'));
  let schema = readFileSync(new URL('../schema.sql', import.meta.url), 'utf8');
  for (const a of alters) {
    const [, tbl, col] = a.match(/^ALTER TABLE (\w+) ADD COLUMN (\w+)/);
    const at = schema.indexOf(`EXISTS ${tbl} (`);
    schema = schema.slice(0, at) + schema.slice(at).replace(new RegExp(`\\n  ${col} .*`), '');
  }
  old.exec(schema);
  assert.notDeepEqual(cols(old), cols(sql));
  for (const a of alters) old.exec(a);
  assert.deepEqual(cols(old), cols(sql));
}

const mails = []; // what Resend was asked to send
let mailUp = true;
globalThis.fetch = async (url, init) => {
  assert.equal(url, 'https://api.resend.com/emails/batch');
  if (!mailUp) return new Response('{"message":"down"}', { status: 500 });
  mails.push(...JSON.parse(init.body));
  return new Response('{}');
};
const files = new Map();
const env = {
  ORIGIN: O, RESEND_API_KEY: 'k', MAIL_ADDRESS: 'house@example.com',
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
  for (const p of ['/', '/notices', '/purchases', '/chores', '/polls', '/projects', '/people', '/account', '/photo/00000000-0000-0000-0000-000000000000', '/nope']) {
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
  for (const p of ['/', '/notices', '/purchases', '/chores', '/polls', '/problems', '/projects']) {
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

await test('problems: anyone reports, only officers fix, your own until it is fixed', async () => {
  assert.equal((await res.get('/problems/new')).status, 200);
  await res.post('/problems', { title: 'Leaky faucet', details: 'Upstairs bath', house: 1, note: 'sneaky' });
  assert.equal(one('SELECT note FROM problems').note, '');
  assert.match((await boss.get('/')).body, /Open problems[^]*Leaky faucet/);
  assert.equal((await other.get('/problems/1/edit')).status, 404);
  await other.post('/problems/1', { title: 'x', house: 1 }); await other.post('/problems/1/delete'); await res.post('/problems/1/fix');
  assert.equal(one('SELECT title || ifnull(fixed, 0) AS t FROM problems').t, 'Leaky faucet0');
  await boss.post('/problems/1', { title: 'Leaky faucet', house: 1, note: 'Part ordered' });
  await res.post('/problems/1', { title: 'Leaky faucet, upstairs', house: 1 });
  assert.match((await res.get('/problems')).body, /upstairs[^]*Part ordered/, 'the note stays through their edit');
  await boss.post('/problems/1/fix');
  assert.match((await res.get('/problems')).body, /fixed .* by Ann/);
  assert.equal((await res.get('/problems/1/edit')).status, 404);
  assert.equal(mails.length, 0);
});

await test('high priority: emailed once, to the right people, one address each', async () => {
  const to = () => mails.splice(0).map((m) => { assert.equal(m.to.length, 1); return m.to[0]; }).sort();
  assert.equal((await boss.post('/notices', { title: 'Gas\nsmell', body: 'Stay out', house: 1, urgent: 1 })).to, '/notices?mail=2');
  assert.match(mails[0].text, /Stay out[^]*coop\.example\.com\/notices/); assert.equal(mails[0].subject, 'Gas smell');
  assert.deepEqual(to(), ['ann@example.com', 'bob@example.com']);
  const id = one('SELECT MAX(id) AS id FROM notices').id;
  await boss.post(`/notices/${id}`, { title: 'Gas smell', body: 'Fixed', house: 1, urgent: 1 });
  assert.deepEqual(to(), [], 'an edit does not send it again');
  await boss.post('/polls', { question: 'Plumber?', options: 'Yes\nNo', house: '', urgent: 1 });
  assert.deepEqual(to(), ['ann@example.com', 'bob@example.com', 'cat@example.com']);
  await boss.post('/chores', { title: 'Shut the valve', house: 1, assignee: 2, repeats: '', due: '', urgent: 1 });
  assert.deepEqual(to(), ['bob@example.com']);
  await other.post('/problems', { title: 'Flood', house: 2, urgent: 1 });
  assert.deepEqual(to(), ['ann@example.com']);
  mailUp = false;
  assert.equal((await boss.post('/notices', { title: 'No heat', house: '', urgent: 1 })).to, '/notices?mail=failed');
  assert.match((await boss.get('/notices?mail=failed')).body, /didn&#39;t go out|didn't go out/);
  mailUp = true;
  const n2 = one('SELECT MAX(id) AS id FROM notices').id;
  await boss.post(`/notices/${n2}`, { title: 'No heat', house: '', urgent: 1 });
  assert.equal(to().length, 3, 'ticked again, sent again');
  await other.post('/account', { name: 'Cat', email: 'cat@example.com', mail_daily: 1 });
  await boss.post('/notices', { title: 'Hi', house: 2, urgent: 1 });
  assert.deepEqual(to(), [], 'turned off');
  await other.post('/account', { name: 'Cat', email: 'cat@example.com', mail_daily: 1, mail_urgent: 1 });
});

await test('projects: ranked lists, and what makes a project leave them', async () => {
  const add = async (who, title, cost, house) => { assert.equal((await who.post('/projects', { title, cost, house })).to, '/projects'); return one('SELECT MAX(id) AS id FROM projects').id; };
  assert.equal((await res.post('/projects', { title: 'Sauna', house: 1 })).status, 400, 'needs a cost');
  assert.equal((await res.post('/projects', { title: 'Sauna', cost: '0', house: 1 })).status, 400);
  assert.equal((await res.post('/projects', { title: 'Sauna', cost: '500' })).status, 400, 'needs a house');
  assert.match((await res.get('/projects/new')).body, /value="" selected>Pick one/);
  const [a, b, c, d] = [await add(res, 'Fence', '1000', 'both'), await add(other, 'Shelves', '80', 1), await add(res, 'Bike rack', '300', 1), await add(res, 'Oven', '900', 2)];
  const list = (u) => sql.prepare('SELECT project_id AS p FROM project_votes WHERE user_id = ? ORDER BY pos').all(u).map((r) => r.p);
  const vote = (who, p, place) => who.post(`/projects/${p}/vote?house=all&show=current&sort=newest`, { place });

  await vote(res, a, 'first'); await vote(res, b, 'last'); await vote(res, c, 'first');
  assert.deepEqual(list(2), [c, a, b]);
  await vote(res, b, '2'); assert.deepEqual(list(2), [c, b, a], 'what was there is bumped down');
  await vote(res, c, '3'); assert.deepEqual(list(2), [b, a, c]);
  await vote(res, c, '99'); await vote(res, c, '0'); await vote(res, c, 'x'); await vote(res, c, '');
  assert.deepEqual(list(2), [b, a, c]);
  assert.equal((await vote(res, b, 'first')).to, `/projects?house=all&show=current&sort=newest#project${b}`);
  await vote(res, d, 'first'); assert.deepEqual(list(2), [b, a, c], "not on the other house's");
  await vote(other, b, 'first'); assert.deepEqual(list(3), []);
  await res.post(`/projects/${a}/unvote`); assert.deepEqual(list(2), [b, c]);
  await vote(res, a, '2');

  // what is shown
  const order = (body) => [...body.matchAll(/id="project(\d+)"/g)].map((m) => Number(m[1]));
  assert.deepEqual(order((await res.get('/projects')).body), [b, a, c]);
  assert.deepEqual(order((await other.get('/projects')).body), [d, a], 'what applies to them');
  assert.deepEqual(order((await other.get('/projects?house=all')).body), [d, c, b, a]);
  assert.deepEqual(order((await other.get('/projects?house=1&sort=oldest')).body), [b, c]);
  assert.deepEqual(order((await other.get('/projects?house=both')).body), [a]);
  await vote(other, a, 'first');
  assert.deepEqual(order((await boss.get('/projects?house=all&sort=popular')).body), [a, b, c, d]);
  const live = await res.post(`/projects/${c}/vote`, { place: 'first' }, { Origin: O, 'X-Live': '1' });
  assert.doesNotMatch(live.body, /<html/); assert.deepEqual(order(live.body), [c, b, a]);
  assert.match(live.body, /Your number 1 choice/);

  // only officers revise; the price
  const cost = (v) => boss.post(`/projects/${a}`, { title: 'Fence', cost: v, house: 'both' });
  await res.post(`/projects/${a}`, { title: 'Moat', cost: '1', house: 'both' });
  assert.equal(one('SELECT title FROM projects WHERE id = ?', a).title, 'Fence');
  await cost('1200'); assert.deepEqual(list(2), [c, b, a], '20% exactly keeps them');
  await cost('1190'); await cost('1201'); assert.deepEqual(list(2), [c, b], 'small raises add up'); assert.deepEqual(list(3), []);
  assert.match((await res.get('/projects')).body, /<b>votes reset due to &gt;20% price estimate increase<\/b>/);
  await vote(res, a, 'first'); await cost('600'); await cost('700'); assert.deepEqual(list(2), [a, c, b]);
  await cost('600'); await cost('721'); assert.deepEqual(list(2), [c, b]);
  await boss.post(`/projects/${c}`, { title: 'Bike shed', cost: '300', house: 1 });
  assert.deepEqual(list(2), [c, b], 'a revision keeps them'); assert.doesNotMatch((await res.get('/projects')).body, /reset by/);
  assert.match((await boss.get(`/projects/${c}/edit`)).body, /name="reset"[^>]*data-ask="Are you sure/);
  await boss.post(`/projects/${c}`, { title: 'Bike shed', cost: '300', house: 1, reset: 1 });
  assert.deepEqual(list(2), [b]); assert.match((await res.get('/projects')).body, /votes reset by an officer/);
  await vote(other, a, 'first'); await vote(res, a, 'last');
  await boss.post(`/projects/${a}`, { title: 'Fence', cost: '721', house: 1 });
  assert.deepEqual([list(2), list(3)], [[b, a], []], "one house's now, so the other's votes go");
  await boss.post(`/projects/${a}`, { title: 'Fence', cost: '721', house: 'both' });

  // voting against
  const e = await add(res, 'Hot tub', '4000', 1), f = await add(res, 'Gutters', '600', 'both');
  await vote(res, e, 'first');
  assert.equal((await res.post(`/projects/${e}/against`, { note: ' ' })).status, 400, 'needs a note');
  assert.equal((await other.post(`/projects/${e}/against`, { note: 'x' })).status, 404, 'not their house');
  assert.match((await res.get(`/projects/${e}/against`)).body, /Only Elm&#39;s officer can see/);
  assert.equal((await res.post(`/projects/${e}/against`, { note: 'Too loud at night', anon: 1 })).to, `/projects#project${e}`);
  assert.ok(!list(2).includes(e), 'off their list');
  await other.post(`/projects/${f}/against`, { note: 'Get a second quote' });
  const mineNow = (await res.get('/projects')).body;
  assert.match(mineNow, /You voted to reject this as written/); assert.match(mineNow, /1 to reject as written/);
  const seen = (await boss.get('/projects?house=all')).body;
  assert.match(seen, /<b>Anonymous<\/b> voted to reject this as written: Too loud/); assert.match(seen, /<b>Cat<\/b> voted to reject this as written: Get a second quote/);
  for (const w of [res, other]) assert.doesNotMatch((await w.get('/projects?house=all')).body, /Too loud|second quote/);
  sql.exec('UPDATE users SET officer = 1 WHERE id = 3'); // the other house's officer
  const theirs = (await other.get('/projects?house=all')).body;
  assert.match(theirs, /second quote/); assert.doesNotMatch(theirs, /Too loud/, "another house's notes are not theirs");
  sql.exec('UPDATE users SET house_id = 2 WHERE id = 1');
  assert.match((await boss.get('/projects?house=all')).body, /Too loud/, 'no officer there, so all of them');
  sql.exec('UPDATE users SET house_id = 1 WHERE id = 1; UPDATE users SET officer = 0 WHERE id = 3');
  assert.equal(order((await boss.get('/projects?sort=popular')).body).at(-1), e);
  await vote(res, e, 'last'); assert.ok(list(2).includes(e));
  assert.equal(one('SELECT COUNT(*) AS n FROM project_against').n, 1, 'one or the other');
  await res.post(`/projects/${e}/against`, { note: 'Too loud at night', anon: 1 });
  await boss.post(`/projects/${e}`, { title: 'Hot tub', cost: '9000', house: 1 });
  assert.doesNotMatch((await res.get('/projects')).body, /You voted to reject|to reject as written,/);
  assert.match((await boss.get('/projects')).body, /before the votes were reset\): Too loud/);
  await other.post(`/projects/${f}/unagainst`); assert.equal(one('SELECT COUNT(*) AS n FROM project_against WHERE old = 0').n, 0);
  await boss.post(`/projects/${e}/delete`); await boss.post(`/projects/${f}/delete`);

  // approve, reject, reconsider
  await vote(res, c, 'last'); await vote(res, a, 'last');
  for (const w of ['approve', 'reject', 'reopen', 'delete']) assert.equal((await res.post(`/projects/${b}/${w}`, { reason: 'x' })).status, 404);
  await boss.post(`/projects/${b}/approve`); assert.deepEqual(list(2), [c, a]);
  assert.match((await res.get('/projects')).body, /<h2>Approved<\/h2>[^]*Shelves[^]*<h2>Your votes<\/h2>[^]*Bike shed[^]*number 1 choice[^]*Fence/);
  await vote(res, b, 'first'); assert.deepEqual(list(2), [c, a], 'not once it is approved');
  assert.equal((await boss.post(`/projects/${c}/reject`, { reason: ' ' })).status, 400);
  assert.equal((await boss.post(`/projects/${c}/reject`, { reason: 'No room' })).to, '/projects');
  assert.deepEqual(list(2), [a]);
  assert.doesNotMatch((await res.get('/projects')).body, /Bike shed/);
  const rejected = (await res.get('/projects?show=rejected')).body;
  assert.match(rejected, /No room[^]*I think this should be reconsidered/); assert.doesNotMatch(rejected, /Vote as/);
  assert.equal((await res.get(`/projects/${c}/reconsider`)).status, 200);
  await res.post(`/projects/${c}/reconsider`, { note: 'There is room by the shed' });
  assert.match((await boss.get('/projects?show=rejected')).body, /<b>Bobb?y?<\/b> wants this[^]*room by the shed/);
  assert.match((await boss.get('/')).body, /1 rejected project to reconsider/);
  for (const w of [res, other]) assert.doesNotMatch((await w.get('/projects?show=rejected&house=all')).body, /by the shed/, 'officers only');
  assert.equal((await other.post(`/projects/${a}/reconsider`, { note: 'x' })).status, 404, 'only when rejected');
  // completed
  assert.equal((await boss.get(`/projects/${a}/complete`)).status, 404, 'approved ones only');
  for (const w of ['complete', 'uncomplete']) assert.equal((await res.post(`/projects/${b}/${w}`, { who: 2, on: '2026-12-01' })).status, 404);
  assert.equal((await boss.post(`/projects/${b}/complete`, { who: '', on: '2026-12-01' })).status, 400);
  assert.equal((await boss.post(`/projects/${b}/complete`, { who: 2, on: '2999-12-01' })).status, 400);
  assert.equal((await boss.post(`/projects/${b}/complete`, { who: 3, others: 'Joe', on: '2020-12-01' })).to, '/projects?show=completed');
  assert.match((await res.get('/projects?show=completed')).body, /Shelves[^]*Completed<\/b> Dec 1, 2020 by Cat, Joe/);
  assert.doesNotMatch((await res.get('/projects')).body, /Shelves/);
  for (const w of ['approve', 'reopen', 'reject']) await boss.post(`/projects/${b}/${w}`, { reason: 'x' });
  assert.equal(one('SELECT status FROM projects WHERE id = ?', b).status, 'done');
  await boss.post(`/projects/${b}/uncomplete`); assert.match((await res.get('/projects')).body, /Approved[^]*Shelves/);
  await boss.post(`/projects/${b}/complete`, { who: 2, others: '', on: '2026-12-01' });
  await boss.post(`/projects/${a}/delete`); assert.deepEqual(list(2), []);

  await boss.post(`/projects/${c}/reopen`); await res.post(`/projects/${c}/against`, { note: 'secret', anon: 1 });

  // moving house
  await boss.post(`/projects/${c}/reject`, { reason: 'x' }); await vote(res, c, 'first'); assert.deepEqual(list(2), []); await boss.post(`/projects/${c}/reopen`); await vote(res, c, 'first'); assert.deepEqual(list(2), [c]);
  await boss.post('/people/2', { house: 2, officer: 0 }); assert.deepEqual(list(2), []);
  await boss.post('/people/2', { house: 1, officer: 0 });
  await res.post(`/projects/${c}/against`, { note: 'secret', anon: 1 });
});

await test('the daily summary: 7 am, once, only what is new, only your house', async () => {
  // Everything so far happened "now"; the summary is tomorrow's.
  const at = (h, plus = 1) => { const d = today(Date.now() + plus * 86400000); for (let t = Date.parse(d); ; t += 3600000) if (today(t) === d && new Intl.DateTimeFormat('en-US', { timeZone: 'America/New_York', hour: 'numeric', hourCycle: 'h23' }).format(t) === String(h).padStart(2, '0')) return t; };
  sql.exec("DELETE FROM purchases"); await boss.post('/purchases', { item: 'Valve', cost: '12', bought: today(), house: 1 });
  assert.equal(await daily(env, at(6)), 0); assert.equal(await daily(env, at(13)), 0);
  assert.equal(await daily(env, Date.now()), 0, 'not the day they joined');
  mailUp = false; await assert.rejects(daily(env, at(7))); mailUp = true;
  assert.equal(await daily(env, at(8)), 3, 'the next hour makes up for a failure');
  assert.equal(await daily(env, at(9)), 0);
  const bob = mails.find((m) => m.to[0] === 'bob@example.com'), cat = mails.find((m) => m.to[0] === 'cat@example.com');
  assert.match(bob.text, /^Notices\n- Gas smell\n- No heat\n\nPolls\n- Plumber\?\n\nChores\n[^]*- Shut the valve \(you\)[^]*- Done: Take out bins\n\nProjects\n- Bike shed, about \$300\n- Completed: Shelves \(Bob\)\n\nProblems\n- Leaky faucet, upstairs\n- Fixed: Leaky faucet, upstairs\n\nPurchases\n- Valve, \$12\.00\n\nhttps/);
  const ann = mails.find((m) => m.to[0] === 'ann@example.com');
  assert.match(ann.text, /- 1 vote to reject as written: Bike shed/); assert.doesNotMatch(ann.text, /secret/); assert.doesNotMatch(bob.text, /vote to reject/);
  assert.doesNotMatch(cat.text, /Gas smell|Valve|Purchases/); assert.match(cat.text, /Flood/);
  assert.equal(mails.length, 3); mails.length = 0;
  assert.equal(await daily(env, at(7, 2)), 0, 'nothing new, no email');
  sql.exec('UPDATE users SET digest_at = 0, mail_daily = 0');
  assert.equal(await daily(env, at(8, 2)), 0, 'turned off');
  sql.exec('UPDATE users SET mail_daily = 1');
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
  assert.equal(addressIn('Lawn Mapper <hi@mail.example.com>'), 'hi@mail.example.com'); assert.equal(addressIn(undefined), '');
});

console.log(`coop: ${n} tests ok`);
