/**
 * A MAP WITH ITS WALLS DRAWN, FOR THE OWNER'S EYES (docs/TWIN-TUNING.md 6.127 (10)): the bench's file (scan/tools/wall-showing.mjs), what the page makes of it (scan/public/together-walls.js), the route, and the way in (eyes.sh walls=, take=walls) with stand-ins for the store. The other pages and the two maps on trial know nothing of it.
 * The page itself is driven in a browser by scan/tools/walls-page-check.mjs, by hand. node scan/test/walls-page.test.js
 */
import assert from 'node:assert/strict';
import { spawnSync } from 'node:child_process';
import { chmodSync, existsSync, mkdirSync, mkdtempSync, readFileSync, rmSync, symlinkSync, writeFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { dirname, join, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';
import { before, changes, checkedWords, outside, put, readWalls, squares, wholly } from '../public/together-walls.js';
import { RULE, fromFile, lay } from '../public/wall-faces.js';
import { eyes } from '../src/eyes.js';
import { mayDrop, mayPut, run } from '../tools/eyes-r2.mjs';
import { readDots } from '../tools/ground-sheet.mjs';
import { make } from '../tools/wall-showing.mjs';
import { write } from '../tools/wall-faces-yard.mjs';
import { madeUp, store } from '../tools/walls-page-check.mjs';

const ROOT = resolve(dirname(fileURLToPath(import.meta.url)), '../..'), src = (p) => readFileSync(join(ROOT, p), 'utf8'), ones = (s) => [...s].filter((v) => v === '1').length, d = mkdtempSync(join(tmpdir(), 'walls-'));
try {
  const Y = madeUp(d), said = [], go = (o = {}, judged = Y.judged, cloud = Y.cloud) => make(Y.kept, judged, 'm6', cloud, Y.out, { id: 'm6a', lot: 'second', run: 'x1', ...o }, (s) => said.push(s)), r = go(), J = JSON.parse(readFileSync(join(Y.out, 'walls.json')));
  // which feet were checked: never more than step 1 had
  assert.deepEqual([r.all, r.wide, r.checked], [Y.all, 3, Y.all - Y.un - 3]); assert.equal(ones(J.faces[0].seen), 0); assert.equal(ones(J.faces[1].seen), Y.feet[1].length >> 1); assert.equal(ones(J.faces[2].seen), Y.feet[2].length - 5); for (let i = 3; i < J.faces.length; i++) assert.equal(J.faces[i].seen, J.faces[i].plate);
  assert.ok(readFileSync(join(Y.out, J.file)).equals(readFileSync(Y.cloud)), 'the map is put as it was kept'); assert.ok(said.every((s) => s.length < 890 && !/17\d{11}|\/tmp|\[|1234|678/.test(s)), 'a place or a name in the log');
  assert.deepEqual(J.told, { at50: 1.9, at80: 4.2, none: .034, drawn: Y.all, checked: r.checked }, 'of every foot drawn, not of the nearest plate alone'); assert.match(checkedWords(J.told), /half stand within 2 in of its walls, 8 of 10 ft within about 5 in; 4 ft in 100 /); assert.match(checkedWords({ at50: 2, at80: 3.6, none: .03 }), /within 2 in .* about 4 in; 3 ft/);
  const other = (f) => { const j = JSON.parse(JSON.stringify(Y.J)); f(j.maps.m6); const p = join(d, 'other.json'); writeFileSync(p, JSON.stringify(j)); return p; };
  for (const f of [(m) => { m.drawn++; }, (m) => { m.faces++; }, (m) => { m.level = .5; }, (m) => { m.seen++; }, (m) => { m.where[1].from[0] += 1; }, (m) => { m.where[1].of++; }, (m) => { m.where[2].ft = 9; }, (m) => { m.every = [0]; }, (m) => { delete m.every; }]) assert.throws(() => go({}, other(f)), /^Error: NOT MADE/); assert.throws(() => go({ lot: 'first' }), /NOT MADE/);
  { const p = join(d, 'never.bin'); writeFileSync(p, write(Y.T, { planes: [], middle: [1234.5, -678.25], walks: Y.T.hdr.walks.map((w, q) => (q ? w : { ...w, id: '1798409126535' })) })); assert.throws(() => go({}, Y.judged, p), /REFUSED: this map holds the walk kept unread/); }

  // what the page makes of it
  const W = readWalls(J); assert.equal(W.faces.length, Y.F.length); for (const bad of [null, 3, {}, { ...J, file: '../x' }, { ...J, faces: [] }, { ...J, told: {} }, { ...J, faces: [{ ...J.faces[0], seen: '1' }] }, { ...J, faces: [{ ...J.faces[0], p: [1, null] }] }]) assert.equal(readWalls(bad), null);
  const T = readDots(join(Y.out, J.file)), K = fromFile({ faces: W.faces }), L = lay(T, K), was = ['pos', 'asked'].map((k) => T[k].slice()), S = squares(T, K, L, W.faces.map((f) => f.seen)), C = changes(T, K, L);
  const full = K.reduce((s, f) => s + [...f.full].filter(Boolean).length, 0); assert.equal(S.face.length, full); assert.equal(S.at.length, 12 * full); assert.ok(S.at.every(Number.isFinite)); assert.ok([0, 1].every((v) => S.ok.includes(v)) && S.face.every((q, i) => q !== 0 || !S.ok[i]), 'face 0 was not checked');
  put(T, C, C.now); let on = 0; for (let i = 0; i < T.hdr.n; i++) {
    const v = L.on[i], moved = Math.hypot(T.pos[i * 3] - was[0][i * 3], T.pos[i * 3 + 1] - was[0][i * 3 + 1]) / 2.54; assert.equal(T.pos[i * 3 + 2], was[0][i * 3 + 2]); if (v !== 1) { assert.equal(moved, 0); assert.equal(T.asked[i], v ? 0 : was[1][i]); continue; } on++; assert.equal(T.asked[i], 200); assert.ok(moved <= RULE.on + .6);
    const f = K[L.to[i]], off = (T.pos[i * 3] / 2.54 - f.p[0]) * f.t[1] - (T.pos[i * 3 + 1] / 2.54 - f.p[1]) * f.t[0] - f.lean * (T.over[i] * 10 / 2.54 - 48); assert.ok(Math.abs(off) < .35, `a dot laid ${off} in off its face`); } assert.ok(on > 10000);
  put(T, C, C.was); assert.deepEqual(T.pos, was[0]); assert.deepEqual(T.asked, was[1], 'off: every dot as the file has it');
  for (let i = 0; i < S.at.length; i += 3) { const f = K[S.face[Math.floor(i / 12)]], e = S.at[i] / .0254 - f.p[0], n = -S.at[i + 2] / .0254 - f.p[1]; assert.ok(Math.abs(e * f.t[1] - n * f.t[0]) < 48 * Math.abs(f.lean) * 2 + .1); const h = (S.at[i + 1] - S.at[i] * .05) / .3048; assert.ok(h > -.8 && h < 12.8, `a corner ${h} ft over the ground`); }
  assert.ok(outside(T, K).every((v) => Math.abs(v) === 1));
  // no square is blue over anything but checked feet of its own face's plate, on faces closed at a corner past their plate too; counted here in tenths of an inch, apart from the page's own rule
  { const f = { from: 10 }; for (const [lo, hi, y] of [[10, 22, 1], [22, 34, 1], [10.05, 22.05, 1], [5, 17, 0], [13, 25, 1], [34, 46, 0], [30, 42, 0], [46, 50, 1], [46, 58, 1], [50, 62, 0], [58, 62, 0], [-2, 10, 0]]) assert.equal(wholly(f, '1101', lo, hi), !!y, `${lo} to ${hi}`); }
  const blue = (o, W, T) => { const K = fromFile({ faces: W.faces }), L = lay(T, K), S = squares(T, K, L, W.faces.map((f) => f.seen)); let past = 0, n = 0; S.face.forEach((q, i) => { const f = K[q], u = [0, 1].map((v) => (S.at[(i * 4 + v) * 3] / .0254 - f.p[0]) * f.t[0] + (-S.at[(i * 4 + v) * 3 + 2] / .0254 - f.p[1]) * f.t[1]); if (u[1] > f.from + 12 * f.plate.length + 1 || u[0] < f.from - 1) past++; if (!S.ok[i]) return; n++; for (let x = u[0] + .2; x < u[1] - .2; x += .1) assert.equal(W.faces[q].seen[Math.floor((x - f.from) / 12)], '1', `${o}: blue where nothing was checked`); }); return { past, n, K, S }; };
  for (const seed of [5003, 5004]) { const e = join(d, `s${seed}`), Z = madeUp(e, seed); make(Z.kept, Z.judged, 'm6', Z.cloud, Z.out, { id: 'm6a', lot: 'second', run: 'x1' }, () => {}); const r = blue(seed, readWalls(JSON.parse(readFileSync(join(Z.out, 'walls.json')))), readDots(Z.cloud)); assert.ok(r.past > 5 && r.n > 300, `${seed}: ${r.past} squares past a plate, ${r.n} blue`); }
  blue(5001, W, T);
  // on ground that rises 30 in 100 the eye stands over the ground where it stands, near or far, and not in it: of the slope as it was made, not as the page reads it
  { const e = join(d, 'steep'), Z = madeUp(e, 5001, .54, { rise: .3 }), T = readDots(Z.cloud), K = fromFile(JSON.parse(readFileSync(join(Z.kept, 'faces/m6-faces.json')))), L = lay(T, K); squares(T, K, L, K.map((f) => [...f.plate].join(''))); const side = outside(T, K); let under = 0;
    K.forEach((f, q) => { for (const ft of [12, 24, 35]) { const { eye, to } = before(T, f, side[q], ft * .3048), over = (eye[1] - .3 * eye[0]) / .3048; let n = 0; for (let i = 0; i < T.hdr.n; i++) if (T.used[i] === 1 && Math.hypot(T.pos[i * 3] / 100 - eye[0], T.pos[i * 3 + 1] / 100 + eye[2]) < 1.5) n++; assert.ok(over > (n < 10 ? 1 : 5.5), `face ${q}, ${ft} ft off: the eye ${over} ft over the ground`); /* (past the yard's edge there is no ground to ask) */ assert.ok(Math.abs(eye[1] - f.floor - 6 * .3048) < 35 * .3048 * .45 && Math.abs(to[1] - f.floor - 4 * .3048) < 1e-9 && eye[1] >= f.floor + 6 * .3048 - 1e-9); if (f.floor + 6 * .3048 - .3 * eye[0] < 0) under++; } }); assert.ok(under > 0, 'by the wall\'s own foot alone some would stand in the ground');
    const no = { used: new Uint8Array(3), pos: new Int16Array(9) }; assert.ok(Math.abs(before(no, K[0], 1, 5).eye[1] - K[0].floor - 6 * .3048) < 1e-9, 'no ground there: the wall\'s own'); }

  // the route: the page's own word is kept and never lost, the rest is the bench's; nothing that waits names it
  const R2 = store({ 'eyes/second/walls.json': JSON.stringify(J) }), ask = (m, q, body, h = {}, admin = true) => { const u = `https://s.example/api/scan/eyes${q}`; return eyes(new Request(u, { method: m, headers: h, ...(body ? { body: JSON.stringify(body) } : {}) }), { TWIN: R2 }, new URL(u), { isAdmin: async () => admin }); }, Q = '?lot=second&file=walls-said.json';
  assert.equal((await ask('GET', '?lot=second&file=walls.json')).status, 200); assert.equal((await ask('GET', '?lot=second&file=walls.json', null, {}, false)).status, 404, 'the admin alone'); assert.equal((await ask('GET', '?lot=second&file=walls-m6a.bin')).status, 404); assert.equal((await ask('GET', '?lot=second&file=walls-x-a.bin')).status, 400);
  assert.equal((await ask('PUT', Q, { answers: [{ id: 'a', say: 'yes' }] }, { 'X-If-Version': 'none' })).status, 200); const v = (await ask('GET', Q)).headers.get('X-Version'); assert.equal((await ask('PUT', Q, { answers: [] }, { 'X-If-Version': v })).status, 409); assert.equal((await ask('PUT', '?lot=second&file=walls.json', {}, { 'X-If-Version': 'none' })).status, 403);
  assert.deepEqual((await (await ask('GET', '')).json()).lots, ['second', 'first'].map((lot) => ({ lot, trial: null, asks: 0 })));

  // the bench's way in: beside the two maps on trial, which neither putting it nor taking it away touches
  { const m = new Map(['trial.json', 'trial-t-a.bin', 'trial-t-b.bin', 'looks.json', 'walls-old.bin', 'walls-said.json'].map((k) => [`eyes/second/${k}`, 'x'])), order = [], s = { list: async (p) => [...m.keys()].filter((k) => k.startsWith(p)), read: async (k) => m.get(k) || null, write: async (k, b) => { order.push(k); m.set(k, b); }, drop: async (k) => { m.delete(k); } }, at = (...a) => run(a, s, () => {}), left = () => [...m.keys()].map((k) => k.slice(12)).sort().join(' '), j = join(Y.out, 'walls.json'), b = join(Y.out, 'walls-m6a.bin');
    await assert.rejects(at('put', 'second', j), /go together/); await assert.rejects(at('put', 'second', b), /go together/); await at('put', 'second', j, b); assert.equal(order.at(-1), 'eyes/second/walls.json'); assert.equal(left(), 'looks.json trial-t-a.bin trial-t-b.bin trial.json walls-m6a.bin walls-said.json walls.json');
    const all = left(); await at('drop', 'second', 'walls'); assert.equal(left(), 'looks.json trial-t-a.bin trial-t-b.bin trial.json walls-said.json'); await at('put', 'second', j, b); assert.equal(left(), all); await at('drop', 'second'); assert.equal(left(), 'looks.json walls-m6a.bin walls-said.json walls.json'); await assert.rejects(at('drop', 'second', 'all'), /drop/); assert.ok(!mayPut('walls-said.json') && !mayDrop('walls-said.json', true) && !mayDrop('walls.json')); }

  // as it is launched
  const BASH = spawnSync('sh', ['-c', 'command -v bash']).stdout.toString().trim(), way = (words, env = {}) => {
    const t = mkdtempSync(join(d, 'way-')), b = join(t, 'bin'), log = join(t, 'asked.txt'); mkdirSync(b); symlinkSync(join(ROOT, 'scan'), join(t, 'scan')); writeFileSync(log, '');
    writeFileSync(join(b, 'node'), `#!${BASH}\necho "node $*" >> "$ASKED_LOG"\ncase "$*" in\n  *"tune-r2.mjs get"*) mkdir -p "$3"; for f in "\${@:4}"; do [ "$f" != "$GONE" ] || { echo "not kept yet: $f"; exit 1; }; case "$f" in maps-*) rm -rf t; mkdir -p t/maps-m6; cp "$MADE_UP/m6.bin" t/maps-m6/mapcloud.bin; echo "$OF" > t/maps-m6/walks.txt; tar -cf "$3/$f" -C t maps-m6 ;; *judged*) cp "$MADE_UP/judged.json" "$3/$f" ;; *) tar -cf "$3/$f" -C "$MADE_UP/kept" faces ;; esac; done ;;\n  *wall-showing*) exec "$NODE" "$@" ;;\nesac\n`); chmodSync(join(b, 'node'), 0o755);
    const r = spawnSync(BASH, ['scan/tools/eyes.sh', ...words], { cwd: t, encoding: 'utf8', input: '', env: { PATH: `${b}:${process.env.PATH}`, HOME: t, ASKED_LOG: log, NODE: process.execPath, MADE_UP: d, RUN: 'ws1', PACK: '1700000000001', OF: '1700000000001', ...env } }); return { ok: r.status === 0, out: r.stdout + r.stderr, asked: readFileSync(log, 'utf8'), made: existsSync(join(t, 'out/walls.json')) }; }, A = ['walls=m6', 'from=x1', 'lot=second'], putting = /eyes-r2\.mjs put second out\/walls-m6\d+\.bin out\/walls\.json/;
  let w = way(A); assert.ok(w.ok && w.made, w.out); assert.match(w.asked, putting); assert.ok(!/trial|raw-|pack/.test(w.asked)); w = way(['take=walls', 'lot=second']); assert.ok(w.ok && /eyes-r2\.mjs drop second walls\n$/.test(w.asked)); w = way(['take=yes', 'lot=second']); assert.ok(w.ok && /eyes-r2\.mjs drop second\n$/.test(w.asked));
  for (const [x, env] of [[A, { GONE: 'wall-faces-judged-x1.json' }], [A, { GONE: 'wall-faces-x1.tar' }], [A, { GONE: 'maps-m6.tar' }], [A, { OF: '1700000000009' }], [['walls=m6', 'lot=second'], {}], [['walls=m6', 'from=x1', 'lot=first'], { PACK: '1796420902873' }], [[...A, 'take=yes'], {}], [[...A, 'show=m7'], {}], [['lot=second'], {}]]) { w = way(x, env); assert.ok(!w.ok && !putting.test(w.asked), x.join(' ')); }

  // the 3D view's coloured squares and the lidar's outline, which this page does not name, are put out; madeUp()'s file has both
  assert.ok([T.grid, T.lidar].every((g) => !g || g.some((v) => v)) && Y.under.every((u) => u.some((v) => v))); assert.match(src('scan/public/together-walls.js'), /= layer\(M\); Y\.floor\.visible = Y\.lidar\.visible = false;/); assert.match(src('scan/public/together-view.js'), /L\.floor = plane\(.*L\.lidar = plane\(/);
  // the page has what its code asks for, and no other page, nor what makes a map, names it
  const page = src('scan/public/walls.html'), js = src('scan/public/together-walls.js'); for (const id of js.matchAll(/\$\('#([a-z-]+)'\)/g)) assert.ok(page.includes(`id="${id[1]}"`), `the page has #${id[1]}`); assert.match(page, /"\/together-trial\.js": "\/together-walls\.js"/); assert.match(src('scan/public/together-view.js'), /\(await import\('\/together-trial\.js'\)\)\.trial\(\{ lot, THREE, stageUp, layer,.* readTogether, parseTogether,.*view:/);
  for (const p of ['together.html', 'together-view.js', 'together-trial.js', 'index.html', 'eyes-wait.js', 'app.js', 'ask.html', 'ask-view.js', 'twin-view.js']) assert.ok(!/together-walls|walls\.html|wall-faces/.test(src(`scan/public/${p}`)), p); assert.ok(!/together-walls|wall-showing/.test(src('scan/tools/surfaces.py')));
  console.log('the walls drawn for the owner\'s eyes: ok');
} finally { rmSync(d, { recursive: true, force: true }); }
