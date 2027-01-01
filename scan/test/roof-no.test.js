// WHAT THE OWNER SAYS HAS NO ROOF EDGE IS NOT DRAWN (scan/tools/roof-no.mjs; docs/TWIN-TUNING.md 6.121 (4)). Core session, 2027-01-01. Made-up lines; the update's own road with the switch: tools/roof-edges.test.js.
import assert from 'node:assert/strict';
import { answersOf, shown, struck } from '../tools/roof-no.mjs';

const FT = 0.3048, run = (cls, from, to, m = {}) => ({ cls, from, to, photos: 5, walks: 1, past: 'sky', wall_in: null, beside: null, ...m });
const line = (id, runs, m = {}) => ({ id, walk: id.split(':')[0], laid: true, borne: true, a: [0, 0, 100], b: [30 * FT, 0, 100], over: [2.6, 2.6], out: [0, 1], slope: 0, ends: ['ends', 'reach'], doubt_in: [3, 3], runs, ...m });
let k = 0; const at = (say, from, to, m = {}) => ({ id: `s${k++}`, ask: `q${k}`, kind: 'line', say, line: { a: [from * FT, 0, 100], b: [to * FT, 0, 100], n: [0, 1] }, ft: to - from, of: '11:0', cls: 'depth', ...m });
const doc = (...lines) => ({ v: 1, at: 'x', lines }), runs = (r) => r.doc.lines.map((l) => l.runs.map((q) => `${q.cls} ${q.from}-${q.to}`).join(', '));
const L = line('11:0', [run('depth', 0, 5), run('depth', 5, 10, { past: 'tree' }), run('between', 10, 12), run('depth', 12, 16), run('carried', 16, 30)]), D = doc(L), was = JSON.stringify(D);

// nothing said, or nothing it speaks of: the very file
for (const A of [[], [at('here', 0, 5), at('off', 16, 21), at('cant', 16, 21)], [at('none', 31, 36)]]) assert.equal(struck(D, A).doc, D);
// A CARRIED PLACE: the feet asked, and what then hangs on no measured foot; what lies on the measured side stays
{ const r = struck(D, [at('none', 20, 25, { cls: 'carried' })]); assert.deepEqual(runs(r), ['depth 0-5, depth 5-10, between 10-12, depth 12-16, carried 16-20']); assert.deepEqual([r.ft, r.lines], [{ depth: 0, carried: 10, between: 0 }, 1]); assert.deepEqual([r.doc.lines[0].a, r.doc.lines[0].b], [L.a, L.b], 'its feet are counted from the same end'); }
// A MEASURED PLACE: the whole stretch whatever lies past it, the bridge that lost an end, and no more
{ const r = struck(D, [at('none', 2, 7)]); assert.deepEqual(runs(r), ['depth 12-16, carried 16-30']); assert.deepEqual(r.ft, { depth: 10, carried: 0, between: 2 }); }
{ const r = struck(D, [at('none', 12, 16)]); assert.deepEqual(runs(r), ['depth 0-5, depth 5-10']); assert.deepEqual(r.ft, { depth: 4, carried: 14, between: 2 }, 'and what was carried on from it'); }
{ const r = struck(D, [at('none', 15, 20)]); assert.deepEqual(runs(r), ['depth 0-5, depth 5-10, between 10-12, depth 12-15'], 'one foot of five on it: that foot alone'); }
assert.deepEqual(struck(doc(line('11:0', [run('depth', 0, 5)])), [at('none', 0, 5)]).doc.lines, [], 'nothing left of a line: no line');
{ const r = struck(D, [at('none', 2, 7, { cls: 'carried' })]); assert.deepEqual(runs(r), ['depth 0-2, depth 7-10, between 10-12, depth 12-16, carried 16-30'], "a carried place asked about, and another walk's measured line there: the feet the owner was shown, no more"); }
// BY PLACE: another walk's line there, and one numbered anew; not one over it, farther in, or facing the other way
{ const M = [line('12:4', [run('depth', 0, 10)], { a: [0, 1.4 * FT, 100.2], b: [30 * FT, 1.4 * FT, 100.2] }), line('11:7', [run('depth', 0, 10)], { a: [30 * FT, 0, 100], b: [0, 0, 100] }), line('11:8', [run('depth', 0, 10)], { a: [0, 0, 100.4], b: [30 * FT, 0, 100.4] }), line('11:9', [run('depth', 0, 10)], { a: [0, 0.5, 100], b: [30 * FT, 0.5, 100] }), line('11:5', [run('depth', 0, 10)], { out: [0, -1] })];
  assert.deepEqual(struck(doc(...M), [at('none', 0, 10)]).doc.lines.map((l) => l.id), ['11:7', '11:8', '11:9', '11:5']); assert.deepEqual(struck(doc(...M), [at('none', 20, 30)]).doc.lines.map((l) => l.id), ['12:4', '11:8', '11:9', '11:5']); }
// THE CARRIED AS A KIND: all go but where the owner said "here"; the measured stay
{ const A = [at('here', 24, 29), at('none', 16, 21)], r = struck(D, A, 'measured'); assert.deepEqual(runs(r), ['depth 0-5, depth 5-10, depth 12-16, carried 24-29']); assert.deepEqual(runs(struck(doc(line('11:0', [run('carried', 0, 9)])), A, 'measured')), []); assert.deepEqual(struck(D, [], 'measured').ft, { depth: 0, carried: 14, between: 2 }); }
// A line that had no measured foot before loses only what was asked
assert.deepEqual(runs(struck(doc(line('11:0', [run('carried', 0, 12)])), [at('none', 0, 5)])), ['carried 5-12']);
// A YES KEEPS ITS FEET, whatever they hung on, by either word; only a "no" of those very feet takes them
{ const M = doc(line('11:0', [run('depth', 0, 8), run('carried', 8, 30)])), A = [at('none', 0, 5), at('here', 15, 20, { cls: 'carried' })]; assert.deepEqual(runs(struck(M, A)), ['carried 15-20']); assert.deepEqual(runs(struck(M, A, 'measured')), ['carried 15-20']); assert.deepEqual(runs(struck(M, [...A, at('none', 15, 17, { cls: 'carried' })])), ['carried 17-20']);
  assert.deepEqual(runs(struck(doc(line('11:0', [run('depth', 0, 30)])), [at('none', 0, 5), at('here', 20, 25)])), ['depth 20-25']);
  assert.deepEqual(runs(struck(doc(line('11:0', [run('depth', 0, 20), run('carried', 20, 30)])), [at('none', 0, 5), at('here', 15, 20)])), ['depth 15-20, carried 20-30'], 'and what hangs on them hangs on'); }
// WHOSE ANSWERS: the last word that stands, of this map's lot; of no other lot, no other kind of question, nor a line put wrong on purpose
{ const a = at('none', 0, 5), b = { ...at('here', 0, 5), ask: a.ask }, u = { id: 'u', undo: b.id }, p = at('none', 0, 5, { cls: 'planted' }), o = at('none', 0, 5, { of: '91:0' }), e = at('none', 0, 5, { kind: 'eave' }), lot = (x, asked = null) => ({ asked, said: { answers: x } }), says = (...x) => answersOf([lot(x), lot([o]), { asked: null, said: null }], ['11', 12]).A.map((v) => v.id);
  assert.deepEqual(says(a, p, e), [a.id]); assert.deepEqual(says(a, b), [b.id]); assert.deepEqual(says(a, b, u), [a.id]); const log = [], tell = (s) => log.push(s); assert.equal(shown(D, [lot([o]), lot([p, e])], 'said', tell), D); assert.match(log[0], /0 places .*0 ft measured/);
  shown(D, [null, lot([a])], 'said', tell); assert.match(log[1], /1 place with no roof edge; not drawn: 10 ft measured, 0 carried on, 2 over a gap, of 1 lines/); shown(D, [lot([o])], 'said', tell); assert.match(log[2], /No question was asked of this map/);
  // THE WALK WHOSE LINE IT WAS HAS NO LINE ANY MORE: the "no" is of the place, and goes for whoever's line lies there; its lot is known by the walks asked of, or by tonight's pool
  const N = doc(line('12:1', [run('depth', 0, 10)])), asked = { walks: ['11', '12'], open: ['11'] }; assert.deepEqual(shown(N, [lot([a], asked)], 'said', tell).lines, []); assert.match(log[3], /1 place with no roof edge; not drawn: 10 ft measured/); assert.deepEqual(shown(N, [lot([a])], 'said', tell, ['11', '12']).lines, []); assert.equal(shown(N, [lot([a])], 'said', tell), N);
  assert.equal(shown(doc(line('12:1', [run('depth', 20, 30)])), [lot([a], asked)], 'said', tell).lines.length, 1); assert.match(log.at(-1), /at 1 of them no line lies now/);
  // A YES TO A LINE PUT WRONG ON PURPOSE, on either lot: no yes keeps anything; the noes stand
  const y = at('here', 16, 21, { cls: 'carried' }), f = at('here', 0, 5, { cls: 'planted', of: '91:0' }); assert.deepEqual(runs({ doc: shown(D, [lot([a, y]), lot([])], 'measured', tell) }), ['depth 12-16, carried 16-21']); assert.deepEqual(runs({ doc: shown(D, [lot([a, y]), lot([f])], 'measured', tell) }), ['depth 12-16']);
  // THE CARRIED AS A KIND: how much of it nobody was asked about is told
  shown(doc(L, line('13:0', [run('depth', 0, 4), run('carried', 4, 13)], { b: [30 * FT, 9, 100], a: [0, 9, 100] }), line('11:3', [run('carried', 0, 6)], { laid: false, a: [0, 20, 100], b: [30 * FT, 20, 100] })), [lot([], { walks: ['11', '13'], open: ['11'] })], 'measured', tell); assert.match(log.at(-1), /29 carried on, 2 over a gap, of 3 lines; 15 ft of it on lines nobody was asked about/);
  assert.ok(log.every((s) => s.length < 890 && !/11:0|100/.test(s))); }
assert.equal(JSON.stringify(D), was, 'what is handed in is not written');
console.log('roof-no: what the owner says is not there goes, found by its place, with what hung on it; nothing else does: ok');
