// THE GROUND OF THE 3D VIEW DRAWN AS ONE SURFACE (docs/TWIN-TUNING.md 6.122): the rule of the surface (public/ground-sheet.js) and step 0
// of its bench (tools/ground-sheet.mjs), on a made-up yard. Step 1, by a made-up twin, is tried by tools/ground_sheet_yard.py.
//   node scan/test/ground-sheet.test.js
import assert from 'node:assert/strict';
import { mkdtempSync, readFileSync, rmSync, writeFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { gzipSync } from 'node:zlib';
import { RULE, groundSheet, heightAt, joined, plates, tints } from '../public/ground-sheet.js';
import { BARS, beside, leftWalks, main, quantiles, readDots, rough, stepZero } from '../tools/ground-sheet.mjs';

const N = 48, FT = 0.3048, IN = 2.54;      // squares each way; cm an inch
let seed = 1; const rnd = () => { seed = (seed + 0x6d2b79f5) | 0; let t = Math.imul(seed ^ (seed >>> 15), 1 | seed); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; }, bell = () => Math.sqrt(-2 * Math.log(1 - rnd())) * Math.cos(2 * Math.PI * rnd());
const made = (D, walks, more = {}) => {      // D: [east ft, north ft, height in, kind, used, share, seen], walk by walk
  const n = D.length, T = { hdr: { n, middle: [0.37, -1.11], grid: { i0: -5, j0: 9, w: N, h: N, cellM: FT }, walks: walks.map(([id, k]) => ({ id, n: k })), ...more }, walks: [], pos: new Int16Array(n * 3), col: new Uint8Array(n * 4), used: new Uint8Array(n), over: new Uint8Array(n), seen: new Uint8Array(n), asked: new Uint8Array(n) };
  let at = 0; for (const [id, k] of walks) { T.walks.push({ id, n: k, start: at }); at += k; }
  D.forEach(([x, y, z, kind = 1, used = 1, share = 180, seen = 5], i) => { T.pos.set([Math.round(100 * ((x - 5) * FT - 0.37)), Math.round(100 * ((y + 9) * FT + 1.11)), Math.round(z * IN)], i * 3); T.col.set([90, 120, i % 2 ? 40 : 60, kind], i * 4); T.used[i] = used; T.asked[i] = share; T.seen[i] = seen; });
  return T;
};
const wave = (sd) => { const k = Array.from({ length: 6 }, () => [rnd() * 0.5 - 0.25, rnd() * 0.5 - 0.25, rnd() * 7]); return (x, y) => sd * 0.58 * k.reduce((s, [a, b, c]) => s + Math.sin(a * x + b * y + c), 0); };
const lot = (truth, { walks = 6, per = 3, s = 3, own = 1.5, lift = () => 0, cut = () => true } = {}) => { const D = [], W = []; for (let w = 0; w < walks; w++) { const f = wave(own), a = D.length; for (let i = 0; i < per * N * N; i++) { const x = rnd() * N, y = rnd() * N, e = f(x, y) + s * bell(); if (Math.abs(e) < 7.9 && cut(w, x, y)) D.push([x, y, truth(x, y) + e + lift(w, x, y)]); } W.push([String(101 + w), D.length - a]); } return [D, W]; };
/** The surface's height (in) at the middle of each square of a row, one row a line, and whether it holds to the truth there */
const at = (G, r, c) => heightAt(G.corner, r * N + c, 0.5, 0.5) / IN;
const off = (G, truth, where = () => true) => { const v = []; for (let r = 1; r < N - 1; r++) for (let c = 1; c < N - 1; c++) if (where(c, r)) v.push(Math.abs(at(G, r, c) - truth(c + 0.5, r + 0.5))); return quantiles(v.filter((x) => !Number.isNaN(x)), [0.8, 1]); };

{
  // LEVEL LAWN AND BANKS of 20 and 60%: a piece nearly everywhere, near the truth, joined (a side torn open is a crack); no dot moves over a foot, or sideways
  for (const [lean, torn] of [[0, 0.01], [0.2, 0.01], [0.6, 0.06]]) {
    const t = (x) => x * 12 * lean, T = made(...lot(t)), G = groundSheet(T), R = rough(G.corner, N, N), mid = off(G, t);
    assert.ok(G.mid.filter((v) => !Number.isNaN(v)).length > 0.99 * N * N && mid[0] < 1.8, `${lean}: ${mid}`); assert.ok(R.b80 < 1.5 && R.b95 < 4 && R.cracks < torn, `${lean}: ${JSON.stringify(R)}`);
    for (let i = 0; i < T.hdr.n; i++) { const d = Math.abs(G.z[i] - T.pos[i * 3 + 2]); assert.ok(G.on[i] ? d <= RULE.near * IN + 0.5 : d === 0); }
  }
  // on a steep bank it is the lean that joins: with it taken away (each piece asked by its own middle alone) far more sides are torn
  const steep = (x) => x * 12 * 0.6, G = groundSheet(made(...lot(steep))), worse = new Float32Array(N * N * 4); for (let r = 0; r < N; r++) for (let c = 0; c < N; c++) for (let k = 0; k < 4; k++) { const m = G.mid[r * N + c], v = [m]; for (const [y, x] of [[0, k & 1 ? 1 : -1], [k & 2 ? 1 : -1, 0], [k & 2 ? 1 : -1, k & 1 ? 1 : -1]]) { const z = r + y < 0 || c + x < 0 || r + y >= N || c + x >= N ? NaN : G.mid[(r + y) * N + c + x]; if (Math.abs(z - m) <= 8 * IN) v.push(z); } worse[(r * N + c) * 4 + k] = v.reduce((a, b) => a + b, 0) / v.length; }
  assert.ok(rough(worse, N, N).cracks > 4 * rough(G.corner, N, N).cracks && rough(worse, N, N).cracks > 0.15);
}
{
  // STEPS. A 12 in step on the grid's own line, and a terrace of 2.5 ft between lines: the surface breaks, no height between the two floors. A kerb of 5 in is drawn over three feet
  const flat = { s: 0.5, own: 0 }, row = (G) => Array.from({ length: 6 }, (_, k) => at(G, 20, 21 + k));
  const a = row(groundSheet(made(...lot((x) => (x >= 24 ? 12 : 0), flat)))); a.forEach((z, k) => assert.ok(Math.abs(z - (k < 3 ? 0 : 12)) < 0.5, `${a}`));
  const b = groundSheet(made(...lot((x) => (x >= 24.5 ? 30 : 0), flat))); for (let r = 1; r < N - 1; r++) for (const c of [22, 23, 24, 25, 26]) { const z = at(b, r, c); assert.ok(Number.isNaN(z) || Math.min(Math.abs(z), Math.abs(z - 30)) < 2, `${z}`); }
  const k = row(groundSheet(made(...lot((x) => (x >= 24 ? 5 : 0), flat)))); assert.ok(k[0] < 0.5 && k[2] > 0.5 && k[2] < 2 && k[3] > 3 && k[3] < 4.5 && k[5] > 4.5, `${k}`);
  // within 4 in (D3's second try) the same kerb breaks
  const T = made(...lot((x) => (x >= 24 ? 5 : 0), flat)); row(groundSheet(T, { join: 4 })).forEach((z, i) => assert.ok(Math.abs(z - (i < 3 ? 0 : 5)) < 0.5));
  // gaps are not bridged, and a square under five dots has no piece
  const g = groundSheet(made(...lot(() => 0, { ...flat, cut: (w, x) => x < 20 || x >= 23 }))); assert.ok([20, 21, 22].every((c) => Number.isNaN(at(g, 20, c)))); const four = groundSheet(made([...Array(4)].map(() => [3.5, 3.5, 0]).concat([...Array(5)].map(() => [9.5, 9.5, 0])), [['1', 9]])); assert.deepEqual([at(four, 3, 3), at(four, 9, 9)], [NaN, 0]);
}
{
  // A WALK 5 FT TOO HIGH, one of six: pieces at the right floor, its own dots left where they are. Half the dots on each of two floors 2.5 ft apart: no piece
  const T = made(...lot(() => 0, { lift: (w) => (w === 3 ? 60 : 0) })), G = groundSheet(T), w = T.walks[3]; assert.ok(off(G, () => 0)[0] < 1.8 && !G.on.subarray(w.start, w.start + w.n).some(Boolean)); assert.ok(G.on.filter(Boolean).length > 0.9 * (T.hdr.n - w.n));
  const two = groundSheet(made(...lot(() => 0, { lift: (q) => (q % 2 ? 30 : 0) }))); { const p = [...two.mid].filter((v) => !Number.isNaN(v)).map((v) => v / IN); assert.ok(p.length < 0.35 * N * N && p.filter((v) => Math.min(Math.abs(v), Math.abs(v - 30)) < 8).length > 0.97 * p.length, 'by chance one floor has two thirds of the dots; then it is that floor'); }
  // NO PLATE OVER A LOWER FLOOR: a walk 5 ft too high that has most of a square's dots makes the piece; the true ground under it is not to be covered. Elsewhere there is one, in the middle colour of its dots
  const H = made(...lot(() => 0, { walks: 2, per: 15, lift: (q, x) => (q === 1 && x < 10 ? 60 : 0), cut: (q, x) => q === 1 || x >= 10 || rnd() < 0.4 })), F = groundSheet(H), P = plates(H, F), high = [], low = []; for (let r = 0; r < N; r++) for (let c = 0; c < N; c++) if (!Number.isNaN(F.mid[r * N + c])) (F.mid[r * N + c] > 100 ? high : low).push(r * N + c);
  const under = (c) => { let k = 0; for (let i = 0; i < H.hdr.n; i++) if (F.sq[i] === c && !F.on[i] && H.pos[i * 3 + 2] < 60) k++; return k; }; assert.ok(high.length > 200 && high.filter((c) => !P[c]).length > 20); for (const c of high.slice(0, 120)) assert.equal(P[c], under(c) >= 5 ? 0 : 1); assert.ok(low.every((c) => P[c] === 1));
  const col = tints(H, F), c = low[40]; assert.deepEqual([...col.subarray(c * 3, c * 3 + 2)], [90, 120]); assert.ok(col[c * 3 + 2] >= 40 && col[c * 3 + 2] <= 60);
}
{
  // WHICH DOTS. A trunk's foot, a wall's, a roof from under, a pool and an evergreen used as ground stay as they lie and make no piece; a rock and low plants do; a dot not used but named turf, porous or paved makes none and is pressed; one named plants, or used as built, is not touched
  const lawn = [...Array(6)].map(() => [5.5, 5.5, 0]), foot = [6, 12, 8, 10, 11].flatMap((k) => [[5.5, 5.5, 4, k], ...[...Array(6)].map(() => [9.5, 9.5, 3, k])]), loose = [[5.5, 5.5, 9, 1, 0], [5.5, 5.5, -9, 3, 0], [5.5, 5.5, 13, 4, 0], [5.5, 5.5, 9, 2, 0], [5.5, 5.5, 2, 1, 2], [5.5, 5.5, 2, 1, 5]], named = [...Array(7)].map(() => [14.5, 5.5, 3, 1, 0]), rock = [...Array(6)].map(() => [20.5, 5.5, 7, 5]), D = [...lawn, ...foot, ...loose, ...named, ...rock], T = made(D, [['1', D.length]]), G = groundSheet(T);
  const z = [...G.z].map((v) => Math.round(v / IN)); D.forEach((d, i) => assert.equal(z[i], i < 6 || i >= D.length - 6 ? d[2] : i >= 6 + foot.length && i < 8 + foot.length ? 0 : d[2], `${i}: ${d}`));
  assert.deepEqual([[5, 5], [9, 9], [5, 14], [5, 20]].map(([r, c]) => Number.isNaN(at(G, r, c))), [false, true, true, false]); assert.equal(T.pos[2], 0, 'the file\'s own arrays are not written over');
}
{
  // STEP 0. The usual yard holds all three; each bar fails alone when it should
  const good = stepZero(made(...lot((x) => x * 1.2))); assert.deepEqual([good.W, good.word], [{ S1: 'HOLDS', S2: 'HOLDS', S3: 'HOLDS' }, 'HOLDS']); assert.equal(good.L.has, 6);
  const thin = stepZero(made(...lot(() => 0, { per: 6, cut: (w, x) => x < N / 2 || rnd() < 0.05 }))); assert.ok(thin.W.S1 === 'FAILS' && thin.a > BARS.pressed && thin.b < BARS.squares, `reach by the squares alone: ${thin.a}, ${thin.b}`);
  const high = stepZero(made(...lot(() => 0, { lift: (w) => (w > 4 ? 60 : 0) }))); assert.ok(high.W.S1 === 'FAILS' && high.N.over > 0.1 * high.N.makes && high.N.under === 0 && high.b > BARS.squares, 'reach by the dots alone');
  const own = stepZero(made(...lot(() => 0, { walks: 3, per: 5, s: 0.7, own: 4 }))); assert.deepEqual(own.W, { S1: 'HOLDS', S2: 'HOLDS', S3: 'FAILS' });
  // bumps: every foot at a height of its own; the second form then lies smooth by itself, its squares sharing most of their dots
  const j = Array.from({ length: N * N }, () => 9 * bell() * 0.6), jumble = made(...lot((x, y) => j[Math.floor(y) * N + Math.floor(x)], { s: 1, own: 0.5 })), J = stepZero(jumble); assert.ok(J.W.S2 === 'FAILS' && J.R.b80 > 1.5 && J.W.S1 === 'HOLDS', JSON.stringify(J.R)); assert.ok(stepZero(jumble, [], true).R.b80 < J.R.b80 / 2);
  // cracks alone: paths two feet wide with a 12 in step along their middle. No piece has both its neighbours across, so none is called a bump, and every side between the two rows is torn
  const torn = stepZero(made(...lot((x) => (Math.floor(x) % 3 === 1 ? 12 : 0), { s: 0.5, own: 0.2, cut: (w, x) => Math.floor(x) % 3 !== 2 }))); assert.ok(torn.R.cracks > 0.3 && torn.R.b95 < 1 && torn.W.S2 === 'FAILS' && torn.W.S1 === 'HOLDS', JSON.stringify(torn.R));
  // too few squares, or one walk: not told, and neither passes
  assert.deepEqual(stepZero(made([...Array(9)].map(() => [5.5, 5.5, 0]), [['1', 9]])).W, { S1: 'NOT TOLD', S2: 'NOT TOLD', S3: 'NOT TOLD' });
  // S3 asks only of dots the surface would move: a walk 5 ft too high does not make the others' single dots look bad
  const a = stepZero(made(...lot(() => 0))), b = stepZero(made(...lot(() => 0, { lift: (w, x) => (w === 2 && x < 16 ? 60 : 0) }))); assert.ok(b.L.each[0].ratio > a.L.each[0].ratio - 0.1, `${a.L.each[0].ratio} ${b.L.each[0].ratio}`);
  // a slope is not held against the single dots: the ratio on a 60% bank is no easier than on the level
  assert.ok(stepZero(made(...lot((x) => x * 7.2))).L.ratio > a.L.ratio - 0.05);
  // the numbers beside their bars, and the quantile as numpy has it
  assert.deepEqual([beside(0.7004, 0.7), beside(0.7, 0.7), beside(0.84996, 0.85, true, 1, 100), beside(4.001, 4)], ['0.7004', '0.70', '84.996', '4.001']); assert.deepEqual(quantiles([4, 1, 3, 2], [0.5, 0.8]).map((v) => +v.toFixed(6)), [2.5, 3.4]);
}
const pad = (b) => Buffer.concat([b, Buffer.alloc((4 - (b.length % 4)) % 4)]), file = (T, more = {}, cut = 0) => { const h = Buffer.from(JSON.stringify({ ...T.hdr, v: 3, over: true, seen: true, asked: true, ...more })), l = Buffer.alloc(4); l.writeUInt32LE(h.length); const b = Buffer.concat([pad(Buffer.concat([Buffer.from('MCL1'), l, h])), ...[Buffer.from(T.pos.buffer), T.col, T.used, new Uint8Array(N * N), new Uint8Array(N * N), T.over, T.seen, T.asked].map((a) => pad(Buffer.from(a)))]); return gzipSync(b.subarray(0, b.length - cut), { level: 1 }); };
const d = mkdtempSync(join(tmpdir(), 'sheet-'));
try {
  // THE WHOLE OF STEP 0, from files. One walk left out is as if it had never been there; the walk kept unread stops a file unless it is named; what is no such file is refused in one plain line
  const [D, W] = lot((x) => x * 1.2, { lift: (w) => (w === 5 ? 60 : 0) }), ids = W.map(([, n], i) => [i === 5 ? '1798409126535' : String(101 + i), n]), T = made(D, ids), k = D.length - W[5][1], U = made(D.slice(0, k), ids.slice(0, 5)), put = (nm, b) => { writeFileSync(join(d, nm), b); return join(d, nm); };
  const all = put('all.bin', file(T)), less = put('less.bin', file(U, { under: 'at24' })); assert.deepEqual(readDots(all).walks.map((w) => w.n), ids.map((w) => w[1]));
  assert.throws(() => main(join(d, 'x'), [], [['a', less], ['b', all]], () => {}), /^Error: REFUSED: this map holds the walk kept unread/); assert.deepEqual(leftWalks(T, ['1798409126535']), [5]);
  const say = [], R = main(join(d, 'o'), ['1798409126535'], [['a', all], ['b', less]], (v) => say.push(v)), strip = (v) => v.replace(/^ {2}[ab](, [A-Z ]+)?: /, ''); assert.deepEqual(R.said.map((o) => o.word), ['HOLDS', 'HOLDS']); assert.ok(R.ask && Math.max(...say.map((v) => v.length)) < 890 && !/\d{13}/.test(say.join(' ')));
  const lines = (nm) => say.filter((v) => v.startsWith(`  ${nm}, `)).map(strip); assert.deepEqual(lines('a'), lines('b'), 'left out, or never there: the same to the last figure');
  const npy = (nm, f) => { const b = readFileSync(join(d, 'o', nm, `${f}.npy`)), h = b.readUInt16LE(8); assert.equal((10 + h) % 64, 0); return b.subarray(10 + h); }, z = (nm, f) => { const b = npy(nm, f); return new Int16Array(b.buffer.slice(b.byteOffset, b.byteOffset + b.length)); };
  assert.ok(npy('a', 'sort').subarray(k).every((v) => v === 255) && !npy('a', 'on8').subarray(k).some(Boolean)); assert.deepEqual(z('a', 'z8').subarray(0, k), z('b', 'z8')); assert.deepEqual(z('a', 'null8').subarray(0, k), z('b', 'null8')); assert.deepEqual([...z('b', 'z8')], [...groundSheet(readDots(less)).z], 'what the page would draw');
  // the second try within 4 in is the module's own surface too, its dots picked afresh: none moved over a foot, and not the same ones as within 8 in
  { const V = readDots(less), G = groundSheet(V, { join: BARS.narrow }), y = z('b', 'z4'), on = npy('b', 'on4'); assert.deepEqual([...y], [...G.z]); assert.deepEqual([...on], [...G.on]); assert.ok(y.every((v, i) => Math.abs(v - V.pos[i * 3 + 2]) <= RULE.near * IN)); assert.ok(z('b', 'null4').every((v, i) => on[i] || v === V.pos[i * 3 + 2])); assert.equal(R.said[1].join4.reach, G.on.reduce((s, v, i) => s + (G.sort[i] === 1 ? v : 0), 0) / G.sort.filter((v) => v === 1).length); }
  // --level (6.128): the surface the dots drawn whole make alone is told and written beside, and nothing of the map's own word, lines or files is another
  { const W = made(...lot(() => 0, { per: 4 })); for (let i = 0; i < W.hdr.n; i += 7) { W.asked[i] = 40; W.pos[i * 3 + 2] += 10; } const f = put('faint.bin', file(W)), go = (o, level) => { const s = []; return [main(join(d, o), [], [['b', f]], (v) => s.push(v), false, level), s]; }, [, plain] = go('pl', false), [L, s5] = go('lv', true), V = readDots(f), G = groundSheet(V, { voters: Uint8Array.from(V.asked, (v) => (v >= 100 ? 1 : 0)) });
    assert.deepEqual(s5.filter((v) => !/^ {2}b(-bold, |: BESIDE IT)/.test(v)), plain); assert.ok(s5.length > plain.length + 5 && L.said[0].bold.word === 'HOLDS' && Math.max(...s5.map((v) => v.length)) < 890);
    const rd = (o, nm, k) => { const b = readFileSync(join(d, o, nm, `${k}.npy`)); return b.subarray(10 + b.readUInt16LE(8)); }, same = (x, y) => assert.ok(x.equals(Buffer.from(y.buffer, y.byteOffset, y.byteLength))); same(rd('lv', 'b-bold', 'z8'), G.z); same(rd('lv', 'b-bold', 'mid'), G.mid); for (const k of ['z8', 'on8', 'mid', 'null8', 'z4']) assert.ok(rd('lv', 'b', k).equals(rd('pl', 'b', k)), k); same(rd('lv', 'b', 'sq'), G.sq); assert.ok(quantiles([...groundSheet(V).mid].map((v, c) => v - G.mid[c]).filter((v) => !Number.isNaN(v)), [0.5])[0] > 0.3, 'the faint ones pull the floor up'); }
  // a map that fails is not written out, and both failing closes it
  const bad = put('bad.bin', file(made(...lot(() => 0, { per: 0.5 })))), s2 = [], Q = main(join(d, 'q'), [], [['a', bad], ['b', bad]], (v) => s2.push(v)); assert.ok(!Q.ask && /CLOSED \(6\.122 \(3\)\): the twin is not asked/.test(s2.at(-1))); assert.throws(() => readFileSync(join(d, 'q', 'a', 'on8.npy')));
  // A LOT WITH NO TWIN: two maps that fail close nothing, for the page hangs on the other lot; one that holds is named by the kind of file it is
  const s3 = [], lone = (a, b) => { s3.length = 0; main(join(d, 'l'), [], [['a', a], ['b', b]], (v) => s3.push(v), true); return s3.at(-1); }; assert.ok(/This lot does not get the choice/.test(lone(bad, bad)) && !/CLOSED|no page is built/.test(s3.at(-1)) && /hangs on the other lot's run alone/.test(s3.at(-1))); assert.match(lone(bad, less), /the choice shows on this lot for a file made with the truer ground \(/);
  // S2 FAILING BESIDE S3: that map is ended, and the second form is not asked. S2 failing alone: it is, and D3's plain middles are still those of the single square foot
  const J = Array.from({ length: N * N }, () => bell()), rough1 = (own, sd, s) => lot((x, y) => J[Math.floor(y) * N + Math.floor(x)] * sd, { s, own, per: 5 }), two = (L) => { const f = put('j.bin', file(made(...L))), s = []; const q = main(join(d, 'j'), [], [['a', f]], (v) => s.push(v)).said[0]; return [q, s.filter((v) => / S2 SMOOTH/.test(v)).length, f]; };
  { const [q, n] = two(rough1(4.5, 6, 0.7)); assert.ok(q.bars.S2 === 'FAILS' && q.bars.S3 === 'FAILS' && q.word === 'FAILS' && n === 1, JSON.stringify(q.bars)); }
  { const [q, n, f] = two(rough1(0.3, 4, 4)), g = readDots(f), b = readFileSync(join(d, 'j', 'a', 'mid.npy')), h = 10 + b.readUInt16LE(8), m = new Float32Array(b.buffer.slice(b.byteOffset + h, b.byteOffset + b.length)); assert.ok(q.wide && q.word === 'HOLDS' && n === 2, JSON.stringify(q.bars)); assert.deepEqual([...m], [...groundSheet(g).mid]); assert.notDeepEqual([...m], [...groundSheet(g, { wide: true }).mid]); }
  for (const [b, why] of [[file(U, { walks: U.hdr.walks.map((w) => ({ n: w.n })) }), /which walk's|which dots are/], [file(U, { walks: [] }), /which dots are/], [file(U, { walks: [{ id: '1', n: 3 }] }), /which dots are/], [file(U, { asked: undefined }), /never asked of the other looks/], [file(U, { grid: { ...U.hdr.grid, cellM: 0.1 } }), /not in feet/], [file(U, {}, 9000), /ends too soon/], [gzipSync(Buffer.from('MCL1, and then nothing that is right')), /no header/], [Buffer.from('not zipped'), /not there, or not zipped/]]) assert.throws(() => readDots(put('no.bin', b)), (e) => e.message.startsWith('NOT A FILE THIS CAN READ') && why.test(e.message), String(why));
  assert.throws(() => readDots(join(d, 'none.bin')), /not there/);
} finally { rmSync(d, { recursive: true, force: true }); }
{
  // one home: the module is pure and the bench asks it; the page's own word for a faint dot is the one the bench takes; nothing that makes or keeps a map reads it
  const src = (p) => readFileSync(new URL(p, import.meta.url), 'utf8'), mod = src('../public/ground-sheet.js'); assert.ok(!/\b(document|window|fetch|THREE)\b|^import/m.test(mod.replace(/\/\*[\s\S]*?\*\//g, ''))); assert.match(src('../public/together-view.js'), /bool weak = asked < 99\.5;/); assert.match(src('../tools/ground-sheet.mjs'), /const FAINT = 100;/);
  for (const p of ['../tools/surfaces.py', '../public/app.js', '../../public/lib/walk-ground.js', '../../public/shade/fuse.js']) assert.ok(!/ground-sheet/.test(src(p)), p); assert.ok(!/RULE|12 \* IN|\bjoin(ed)?\(mid/.test(src('../tools/ground_sheet_judge.py')), 'no second copy of the surface in Python (D5 reads anew which dots are ground, and how far one may move, as a check)');
}
{
  // WHO HAS A SAY (6.128): a dot without one is pressed like the rest and moves no piece's height or colour; a square of none but such has no piece, and is still counted among those that hold a ground dot
  const D = [...[...Array(6)].map(() => [5.5, 5.5, 0]), ...[...Array(5)].map(() => [5.5, 5.5, 6, 1, 1, 40]), ...[...Array(6)].map(() => [9.5, 9.5, 3, 1, 1, 40])], T = made(D, [['1', D.length]]), v = Uint8Array.from(T.asked, (a) => (a >= 100 ? 1 : 0)), at5 = (o) => { const G = groundSheet(T, o); return [G.mid[5 * N + 5], G.mid[9 * N + 9], ...G.on.subarray(4, 8)]; };
  // and S3 holds such a surface to the left-out walk's own middle of ALL its dots: two walks whose bold lie at 0 and whose faint, more of them, lie 6 in up have their own middles there, and the others' surface at 0 is as far off
  { const E = [[], []]; for (let c = 2; c < 40; c++) for (let r = 2; r < 12; r++) for (const w of E) for (let i = 0; i < 12; i++) w.push([c + .5, r + .5, i < 5 ? 0 : 6, 1, 1, i < 5 ? 180 : 40]); const X = made(E.flat(), [['1', E[0].length], ['2', E[1].length]]), a = Uint8Array.from(X.asked, (q) => (q >= 100 ? 1 : 0)); assert.ok(stepZero(X, [], false, a).L.surf > 5.5); assert.ok(stepZero(X).L.surf < .5); }
  T.hdr.n = D.length; assert.deepEqual(at5({ voters: v }), [0, NaN, 1, 1, 1, 1]); assert.deepEqual(at5({}), at5({ voters: new Uint8Array(D.length).fill(1) })); assert.equal(stepZero(T, [], false, v).holds, stepZero(T).holds); assert.equal(stepZero(T, [], false, v).holds, 2); assert.equal(tints(T, groundSheet(T, { voters: v }))[(5 * N + 5) * 3 + 2], 50);
}
assert.deepEqual([...joined(Float32Array.of(0, 20, NaN, 10), 2, 2, 8)].slice(0, 8).map((v) => +v.toFixed(3)), [0, 10, 0, 10, 10, 20, 10, 15], 'corners by hand');
console.log('ground-sheet.test.js: ok');
