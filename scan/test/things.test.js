// The things a person places in a yard (lib/things.js).
import assert from 'node:assert/strict';
import { addSightings, placeOf, takeAway, putBack, standing, decodeThings, encodeThings, KINDS, kindOf, pairGutters, forRecord } from '../lib/things.js';

const S = (kind, at, grade, walk = 'w1', h = 0) => ({ kind, at, h, walk, grade, t: 1 });

// a first walk places two sprinkler heads and a gutter outlet
let r = addSightings([], [S('sprinkler', [3, 4], 'corners3'), S('sprinkler', [9, 4], 'corners3'), S('gutter-out', [0, 0], 'corners3', 'w1', 0.1), S('nonsense', [1, 1], 'corners3')]);
assert.equal(r.added, 3); assert.equal(r.things.length, 3); assert.deepEqual(r.things.map((t) => t.id), ['t1', 't2', 't3']);

// walk 2 aims at the first head again, 0.4 m off, vouched for only by the earlier walk's shape: the same thing, one
// more sighting, and it does NOT move (three agreeing corners outrank the shape match)
r = addSightings(r.things, [S('sprinkler', [3.4, 4], 'earlier', 'w2')]);
assert.equal(r.added, 0); assert.equal(r.again, 1);
assert.deepEqual(r.things[0].at, [3, 4]); assert.equal(r.things[0].seen.length, 2); assert.equal(r.moved.length, 0);

// two more of the best grade: the middle of the best-vouched sightings
r = addSightings(r.things, [S('sprinkler', [3.2, 4.1], 'corners3', 'w3'), S('sprinkler', [3.1, 3.9], 'corners3', 'w4')]);
assert.deepEqual(r.things[0].at, [3.1, 4]); assert.equal(r.things[0].seen.length, 4);

// a thing first placed loosely is taken over by a better-vouched sighting
let q = addSightings([], [S('gutter-top', [10, 10], 'corners2', 'w1', 2.6)]);
q = addSightings(q.things, [S('gutter-top', [10.6, 10.2], 'corners3', 'w2', 2.8)]);
assert.deepEqual(q.things[0].at, [10.6, 10.2]); assert.equal(q.things[0].grade, 'corners3'); assert.equal(q.moved.length, 1);

// another kind at the same place is another thing; the same kind over a metre away is another thing
q = addSightings(q.things, [S('gutter-out', [10.6, 10.2], 'corners3', 'w2'), S('gutter-top', [12, 10.2], 'corners3', 'w2')]);
assert.equal(q.things.length, 3);

// taken away: marked, not deleted; sighted again it is back
let g = takeAway(r.things, 't2', 'w5');
assert.equal(standing(g).length, 2); assert.equal(g.length, 3);
assert.equal(standing(putBack(g, 't2')).length, 3); assert.equal(putBack(g, 't1')[0], g[0], 'one not taken away is left as it is');
g = addSightings(g, [S('sprinkler', [9.1, 4], 'corners3', 'w6')]).things;
assert.equal(standing(g).length, 3);

// what is kept reads back; rubbish reads as nothing
assert.deepEqual(decodeThings(encodeThings(g)).map((t) => t.id), ['t1', 't2', 't3']);
assert.deepEqual(decodeThings('{"v":2,"things":[]}'), []); assert.deepEqual(decodeThings('not json'), []);
assert.equal(placeOf([]), null); assert.ok(kindOf('sprinkler') && !kindOf('nope') && KINDS.length === 4);
// A DOWNSPOUT IS A PAIR: an outlet takes the nearest top within 4 m that has none; the pair stays; an outlet alone stays alone
{ let d = addSightings([], [S('gutter-top', [0, 0], 'corners3', 'w1', 2.7), S('gutter-top', [10, 0], 'corners3', 'w1', 2.7), S('gutter-out', [0.4, 0.5], 'corners3', 'w1', 0.1), S('gutter-out', [10.2, 3], 'corners3', 'w1', 0.1), S('gutter-out', [30, 30], 'corners3', 'w1', 0.1)]).things;
  d = pairGutters(d);
  const by = Object.fromEntries(d.map((t) => [t.id, t.pair || null]));
  assert.equal(by.t1, by.t3); assert.equal(by.t2, by.t4); assert.notEqual(by.t1, by.t2); assert.equal(by.t5, null);
  assert.deepEqual(pairGutters(d).map((t) => t.pair || null), d.map((t) => t.pair || null), 'made again, the pairs stay');
  // the top of the first pair taken away: its outlet is alone again, and takes a new top placed there later
  let e = pairGutters(takeAway(d, 't1', 'w2'));
  assert.equal(e.find((t) => t.id === 't3').pair, undefined);
  e = pairGutters(addSightings(e, [S('gutter-top', [0.1, 2.5], 'corners3', 'w3', 2.7)]).things);
  assert.ok(e.find((t) => t.id === 't3').pair && e.find((t) => t.id === 't3').pair === e.find((t) => t.id === 't6').pair);
  // as the map's record holds them: the present place only, in degrees and in the map's metres
  const rec = forRecord(d, ([east, north]) => [-80 + east / 85000, 40 + north / 111000]);
  assert.equal(rec.length, 5);
  const one = rec.find((t) => t.id === 't4');
  assert.deepEqual(Object.keys(one).sort(), ['e', 'grade', 'h', 'id', 'kind', 'last', 'lat', 'lng', 'n', 'pair', 'seen']);
  assert.equal(one.e, 10.2); assert.equal(one.seen, 1); assert.ok(Math.abs(one.lat - (40 + 3 / 111000)) < 1e-6);
  assert.ok(JSON.stringify(forRecord(takeAway(d, 't5', 'w9'), (p) => p)).includes('"gone":true')); }
// a walk that did not close: of two of one kind within 3 m, both seen on that walk alone, the later is the doubled one
{ const { doubled } = await import('../tools/things-fix.mjs');
  const one = (w) => [{ at: [0, 0], walk: w, grade: 'corners3', t: 1 }];
  const T = [{ id: 't1', kind: 'gutter-out', at: [0, 0], seen: one('w') }, { id: 't2', kind: 'gutter-top', at: [1, 0], seen: one('w') }, { id: 't3', kind: 'other', at: [9, 9], seen: one('w') },
    { id: 't4', kind: 'gutter-out', at: [2.1, 0.5], seen: one('w') }, { id: 't5', kind: 'gutter-top', at: [2.7, 0], seen: one('w') },
    { id: 't6', kind: 'gutter-out', at: [0.5, 0], seen: one('v') }, { id: 't7', kind: 'gutter-out', at: [20, 0], seen: one('w') }];
  assert.deepEqual(doubled(T, 'w').map((x) => [x.id, x.of]), [['t4', 't1'], ['t5', 't2']], 'another walk\'s thing, a far one and another kind are left');
  assert.deepEqual(doubled(T, 'v'), []); }
// PUT RIGHT ONCE THE WALKS ARE LAID (2026-12-23): two walks pinned the same head 28 in apart; laid, both say one place. The way back gives all of it back
{ const { resight, joinSame, unlaid, GRADES } = await import('../lib/things.js');
  const S = (kind, at, grade, walk, t) => ({ kind, at, h: 0, walk, grade, t });
  const a = addSightings([], [S('sprinkler', [0, 0], 'earlier', 'w1', 1), S('sprinkler', [5, 0], 'corners3', 'w1', 1)]).things, b = addSightings(a, [S('sprinkler', [1.2, 0.3], 'corners3', 'w2', 2), S('other', [5, 0.1], 'corners3', 'w2', 2)]).things;
  assert.equal(b.length, 4, 'the same head kept twice');
  const put1 = [{ kind: 'sprinkler', was: [0.004, 0], at: [0.61, 0.2] }, { kind: 'sprinkler', was: [5, 0], at: [5.5, 0.1] }], r1 = resight(b, 'w1', put1);
  assert.equal(r1.put, 2); assert.deepEqual(r1.things[0].at, [0.61, 0.2]); assert.equal(r1.things[0].grade, 'laid'); assert.deepEqual(r1.things[0].seen[0].own, [0, 0]); assert.equal(r1.moved.length, 2);
  const r2_ = resight(r1.things, 'w2', [{ kind: 'sprinkler', was: [1.2, 0.3], at: [0.63, 0.22] }]); assert.equal(r2_.put, 1);
  const j = joinSame(r2_.things); assert.equal(j.joined.length, 1); assert.equal(j.things.length, 3); assert.equal(j.things[0].seen.length, 2, 'one head, seen on two walks'); assert.equal(j.things[0].id, 't1');
  // the next update finds the same sightings again by the phone's own place, and moves nothing twice
  const again = resight(j.things, 'w1', put1); assert.equal(again.put, 2); assert.equal(again.moved.length, 0);
  // two heads a foot and a half apart pinned on ONE walk are two heads
  const two = resight(addSightings([], [S('sprinkler', [0, 0], 'earlier', 'w1', 1), S('sprinkler', [1.1, 0], 'earlier', 'w1', 1)]).things, 'w1', [{ kind: 'sprinkler', was: [0, 0], at: [0, 0.1] }, { kind: 'sprinkler', was: [1.1, 0], at: [0.4, 0.1] }]).things;
  assert.equal(joinSame(two).joined.length, 0);
  // what was not laid is left, and a better-vouched sighting is never moved by a looser one after it
  const later = addSightings(j.things, [S('sprinkler', [1.1, 0.5], 'corners3', 'w3', 3)]).things; assert.deepEqual(later[0].at, j.things[0].at, 'a new walk\'s own fix does not move a laid one');
  const back = unlaid(resight(a, 'w1', put1).things).things; assert.deepEqual(back.map((t) => [t.at, t.grade]), a.map((t) => [t.at, t.grade]), 'given back'); assert.ok(!('own' in back[0].seen[0]));
  assert.equal(GRADES[0], 'laid'); assert.equal(forRecord(j.things, (p) => p)[0].grade, 'corners3', 'the water map is told in the words it knows'); }
// and the pins themselves, from what a walk kept (tools/things-laid.mjs)
{ const { pinsOf } = await import('../tools/things-laid.mjs'), { mkdtempSync, writeFileSync } = await import('node:fs'), { tmpdir } = await import('node:os'), { join } = await import('node:path');
  const d = mkdtempSync(join(tmpdir(), 'tl-')), T = { theta: 0, tx: 10, ty: 5, s: 1 };
  writeFileSync(join(d, 'live.json'), JSON.stringify({ marks: [], holds: [], prev: { fix: { T: { ...T, tx: 10.7 } } }, pins: [{ kind: 'sprinkler', at: { x: 1, y: 0, z: -2 }, anchorAt: { x: 1.1, y: 0, z: -2 }, odo: 12 }, { kind: null, at: { x: 0, y: 0, z: 0 }, odo: 1 }] }));
  writeFileSync(join(d, 'onref.json'), JSON.stringify({ by: 'the walks together', windows: [{ c: 10, M: T, up: 0.2 }, { c: 40, M: { ...T, tx: 99 }, up: 0.2 }] }));
  const P = pinsOf(d); assert.equal(P.length, 1); assert.ok(Math.abs(P[0].was[0] - 11.8) < 1e-9 && Math.abs(P[0].at[0] - 11.1) < 1e-9 && Math.abs(P[0].at[1] - 7) < 1e-9, 'by the moment it was pinned at, and where its anchor has it');
  writeFileSync(join(d, 'onref.json'), JSON.stringify({ by: 'the reference', windows: [{ c: 10, M: T }] })); assert.equal(pinsOf(d).length, 0, 'a walk not laid puts nothing right'); }
console.log('things: ok');
