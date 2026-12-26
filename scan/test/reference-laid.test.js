// The map's reference made from walks laid on one another (scan/tools/reference-laid.mjs): the points lie where each walk's onref.json puts
// them, heights and all, counted; and a walk left out is matched back to it where it truly lies.
import assert from 'node:assert/strict';
import { mkdtempSync, mkdirSync, readFileSync, writeFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { filledFrom, joining, laidWalk, refOfLaid } from '../tools/reference-laid.mjs';
import { compose, countsOf, invert, placeOnShape } from '../lib/refkeep.js';
import { decodeRef, encodeRef, place } from '../lib/walkref.js';

let seed = 11; const rnd = () => (seed = (seed * 16807) % 2147483647) / 2147483647;
// a yard on the map: two houses, a fence and thirty trunks, on ground that falls away east
const groundAt = (e) => 1 - 0.03 * e, yard = [];
const wall = (a, b, h) => { const L = Math.hypot(b[0] - a[0], b[1] - a[1]); for (let s = 0; s < L; s += 0.12) for (let y = 0.35; y < h; y += 0.3) yard.push([a[0] + (b[0] - a[0]) * s / L, a[1] + (b[1] - a[1]) * s / L, y]); };
wall([0, 0], [11, 0], 3.2); wall([11, 0], [11, 7], 3.2); wall([11, 7], [0, 7], 3.2); wall([0, 7], [0, 0], 3.2); wall([22, 10], [30, 12], 3); wall([30, 12], [28.5, 18], 3); wall([-9, -8], [26, -10], 1.6);
for (let i = 0; i < 30; i++) { const e = -10 + 42 * rnd(), n = -8 + 30 * rnd(), r = 0.12 + 0.15 * rnd(); for (let k = 0; k < 90; k++) { const a = 6.283 * rnd(); yard.push([e + r * Math.cos(a), n + r * Math.sin(a), 0.35 + 3 * rnd()]); } }
const top = mkdtempSync(join(tmpdir(), 'laid-'));
/** A walk round the yard whose own frame is T away from the map's, `up` over it; its onref.json says so (off by `wrong` m east) */
function walk(id, T, up, wrong = 0) {
  const d = join(top, `m1-${id}`), inv = invert(T), cloud = [], lab = [], track = []; mkdirSync(d);
  for (let i = 0; i < 1300; i++) {
    const a = i / 1300 * 6.283 * 1.6 + id % 7, e = 10 + 15 * Math.cos(a), n = 5 + 11 * Math.sin(a), odo = i * 0.17, g = groundAt(e), [u, v] = place(inv, e, n);
    track.push(i / 5, odo, u, g + 1.4 - up, -v, 0, 0, 0, 1, 0);
    for (let k = 0; k < 26; k++) {
      const floor = k < 6, p = floor ? [e + 4 * rnd() - 2, n + 4 * rnd() - 2, 0] : yard[Math.floor(yard.length * rnd())];
      if (Math.hypot(p[0] - e, p[1] - n) > 9) continue;
      const q = [p[0] + 0.03 * (rnd() - 0.5), p[1] + 0.03 * (rnd() - 0.5)], [pu, pv] = place(inv, q[0], q[1]), y0 = groundAt(q[0]) - up; cloud.push(i / 5, odo, pu, y0 + p[2] / T.s, -pv, y0); lab.push(3, 200, 200, 0);
    }
  }
  writeFileSync(join(d, 'cloud-0000.bin'), Buffer.from(Float32Array.from(cloud).buffer)); writeFileSync(join(d, 'labels-0000.bin'), Buffer.from(lab)); writeFileSync(join(d, 'track-0000.bin'), Buffer.from(Float32Array.from(track).buffer));
  const corner = (cid, e, n, odo) => ({ id: cid, kind: 'ref', odo, map: [e, n], ar: place(inv, e, n) });
  writeFileSync(join(d, 'meta.json'), JSON.stringify({ walk: String(id), map: 'm' })); writeFileSync(join(d, 'live.json'), JSON.stringify({ marks: [corner('a', 0, 0, 20), corner('b', 11, 0, 60), corner('c', 11, 7, 110), corner('d', 0, 7, 170)] }));
  writeFileSync(join(d, 'onref.json'), JSON.stringify({ v: 1, by: 'the walks together', reachM: 30, windows: Array.from({ length: 24 }, (_, i) => ({ c: 10 * i, M: { ...T, tx: T.tx + wrong }, up })), fallback: null }));
  return laidWalk(d);
}
const T = [{ theta: 0.4, tx: 3, ty: -2, s: 1 }, { theta: -1.1, tx: -7, ty: 4, s: 1 }, { theta: 2.6, tx: 12, ty: 9, s: 1 }], A = walk(1700000000001, T[0], 0.7), B = walk(1700000000002, T[1], -0.4), C = walk(1700000000003, T[2], 0.1);
const ref = refOfLaid([A, B]), n = ref.stand.length / 3, c = countsOf(ref);
assert.ok(n > 3000 && ref.walks === 2 && ref.phone === 1 && ref.at === 1700000000002, `${n} standing`);
assert.ok(c.stand[1] > 0.4 * n, `two walks on one shape vouch for much of it (${c.stand[1]} of ${n})`);
let bad = 0; for (let i = 0; i < ref.ground.length; i += 3) if (Math.abs(ref.ground[i + 2] - groundAt(ref.ground[i])) > 0.02) bad++;
assert.equal(bad, 0, 'the ground at the height the map has it, both walks\' heights evened');
const back = decodeRef(encodeRef(ref)); assert.deepEqual([back.stand.length, back.walks, back.P.tx], [ref.stand.length, 2, 0]);
// the third walk, matched to the other two a stretch at a time, goes where it truly lies
const got = placeOnShape(back, C.pts, C.marks, []), ok = got.windows.filter((w) => w.T); assert.ok(ok.length >= 0.7 * got.windows.length, `${ok.length} of ${got.windows.length} stretches`);
for (const w of ok) { const p = w.part.stand[w.part.stand.length >> 1], a = place(compose(back.P, w.T), p[0], p[1]), b = place(T[2], p[0], p[1]); assert.ok(Math.hypot(a[0] - b[0], a[1] - b[1]) < 0.1, `a stretch ${Math.hypot(a[0] - b[0], a[1] - b[1]).toFixed(2)} m off`); }
// what only an older reference saw is kept, on the new one's heights; where both saw, the new one's alone
{ const far = []; for (let i = 0; i < 300; i++) far.push(200.2 + i * 0.01, 5.5, 9.3); const old = { P: { theta: 0.3, tx: 4, ty: -1 }, stand: new Float32Array(0), ground: null, at: 1 }, inv = invert({ ...old.P, s: 1 });
  const back2 = (a, up) => { const o = new Float32Array(a.length); for (let i = 0; i < a.length; i += 3) { const [u, v] = place(inv, a[i], a[i + 1]); o[i] = u; o[i + 1] = v; o[i + 2] = a[i + 2] - up; } return o; };
  old.stand = back2(Float32Array.from([...ref.stand.slice(0, 900), ...far]), 1.5); old.ground = back2(ref.ground, 1.5);
  const f = filledFrom(ref, old), k = f.ref.stand.length / 3; assert.ok(Math.abs(f.upM - 1.5) < 0.05 && f.filled === 300 && f.squares === 4, `${f.filled} points, ${f.squares} squares, ${f.upM}`);
  assert.ok(Math.abs(f.ref.stand[3 * (k - 1)] - 203.19) < 0.02 && Math.abs(f.ref.stand[3 * k - 1] - 9.3) < 0.05 && f.ref.standHits.length === k && f.ref.standMiss.length === k); assert.ok(decodeRef(encodeRef(f.ref)).standHits.length === k);
  assert.equal(filledFrom(ref, null).filled, 0); assert.equal(filledFrom(ref, { ...old, ground: new Float32Array(0) }).filled, 0, 'no ground in common: its heights cannot be set, nothing taken'); }
assert.throws(() => laidWalk(top), /no onref/);
// THE WORD join (2026-12-25): a part the laying left where it was (its windows' sd is null) gives the reference nothing; without the word all of the walk goes in, as before. One switch: walk_graph.py's own line
{ const f = join(A.dir, 'onref.json'), was = readFileSync(f, 'utf8'), o = JSON.parse(was), word = process.env.TUNE_NEW, old = process.env.TUNE_OLD, src = readFileSync(new URL('../tools/walk_graph.py', import.meta.url), 'utf8').match(/^JOIN\b[^=\n]*= (True|False)\b/gm); assert.equal(src?.length, 1);
  delete process.env.TUNE_OLD; delete process.env.TUNE_NEW; assert.equal(joining(), / True$/.test(src[0])); assert.deepEqual([joining({ TUNE_NEW: 'farties, join' }), joining({ TUNE_NEW: 'join', TUNE_OLD: 'join' }), joining({ TUNE_NEW: 'joined', TUNE_OLD: '' })], [true, false, joining()]);
  writeFileSync(f, JSON.stringify({ ...o, windows: o.windows.map((w) => ({ ...w, sd: w.c < 115 ? 0.05 : null, M: { ...w.M, tx: w.M.tx + (w.c < 115 ? 0 : 0.6) } })) }));
  const count = (w) => (w.laid.stand.length + w.laid.ground.length) / 3, first = [...A.pts.stand, ...A.pts.ground].filter((p) => p[3] < 115 - 1e-6).length;
  process.env.TUNE_OLD = 'join'; assert.deepEqual([count(laidWalk(A.dir)), laidWalk(A.dir).unlaid], [count(A), 0]); delete process.env.TUNE_OLD; process.env.TUNE_NEW = 'join'; const w = laidWalk(A.dir);
  assert.ok(Math.abs(count(w) - first) < 60 && w.unlaid === count(A) - count(w) && w.unlaid > 0.2 * count(A) && w.pts.stand.length === A.pts.stand.length, `${count(w)} of ${count(A)}, ${first} before the jump`);
  writeFileSync(f, JSON.stringify({ ...o, by: 'the reference', windows: o.windows.map((x) => ({ ...x, sd: null })) })); assert.equal(count(laidWalk(A.dir)), count(A), 'only of a walk the laying placed');
  writeFileSync(f, was); for (const [k, v] of [['TUNE_NEW', word], ['TUNE_OLD', old]]) if (v === undefined) delete process.env[k]; else process.env[k] = v; }
console.log(`reference-laid: ok (${n} standing points, ${c.stand[1]} on two walks' word; the third back on it by ${ok.length} stretches)`);
