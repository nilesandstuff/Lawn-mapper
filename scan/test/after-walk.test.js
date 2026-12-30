import assert from 'node:assert/strict';
import { planOf, prefixesOf } from '../tools/after-walk.mjs';
import { byHand, leftByHand } from '../lib/afterplan.js';
import { heldIn, snowWaits, SAID, UNSAID } from '../lib/snow.js';
import { mergedEdges } from '../tools/surfaces-keep.mjs';
assert.deepEqual(prefixesOf(1795556910374, 1795657888788), ['17955', '17956']);
const W = (id, map, settled = true) => ({ id, map, settled });
// a map with a new walk is due, with the marker's walks behind it, newest first; a map all marked is not; a walk still
// being sent, or naming no map, sets nothing going
const P = (plan) => plan.map(([pool, left]) => [pool.join(','), left.join(',')]);
assert.deepEqual(P(planOf([W('3', 'a'), W('2', 'a'), W('9', 'b'), W('8', 'c', false), W('7', null)], new Map([['a', ['2', '1']], ['b', ['9']]]))), [['3,2,1', '']]);
assert.deepEqual(P(planOf([W('5', 'a')], new Map())), [['5', '']]);
// a replay is left out of its map's update: it would vouch for the walk it replays a second time
assert.deepEqual(P(planOf([W('5', 'a'), { ...W('6', 'a'), replayOf: '5' }], new Map())), [['5', '']]);
assert.deepEqual(P(planOf([{ ...W('6', 'a'), replayOf: '5' }], new Map())), []);
// nor when it is named by hand; a walk with no record of its own goes on as before
assert.deepEqual(byHand(['6', '5', '4'], new Map([['6', { replayOf: '5' }], ['5', { map: 'a' }], ['4', null]])), { ids: ['5', '4'], replays: ['6'] });
// ten at the most (six until 2026-11-27); the rest named as left out
const many = ['20', '19', '18', '17', '16', '15', '14', '13', '12', '11'];
assert.deepEqual(P(planOf([W('21', 'a'), W('3', 'a')], new Map([['a', { walks: many, left: ['3'], placed: {} }]]))), [['21,20,19,18,17,16,15,14,13,12', '11,3']]);
// left out walks do not make the map due again (a full pool's older walks did, every hour, 2026-11-27)
assert.deepEqual(planOf([W('20', 'a'), W('3', 'a')], new Map([['a', { walks: many, left: ['3'], placed: {} }]])), []);
// an old marker (the list alone): by itself only a walk newer than its oldest is new; asked to repool, all it lacks
assert.deepEqual(planOf([W('9', 'a'), W('2', 'a')], new Map([['a', ['9', '8']]])), []);
assert.deepEqual(P(planOf([W('10', 'a'), W('2', 'a')], new Map([['a', ['9', '8']]]))), [['10,9,8,2', '']]);
assert.deepEqual(P(planOf([W('9', 'a'), W('2', 'a')], new Map([['a', ['9', '8']]]), { repool: true })), [['9,8,2', '']]);
// the well placed first: through the reference, then untried, then by their own corners; never placed, out
{
  const walks = many.map((id) => W(id, 'a')).concat([W('22', 'a')]);
  const placed = { 20: 'none', 19: 'own', 18: 'own', 17: 'ref', 16: 'ref', 15: 'ref', 14: 'ref', 13: 'ref', 12: 'ref', 11: 'ref', 5: 'ref' };
  const [[pool, left]] = planOf(walks, new Map([['a', { walks: many, left: ['5'], placed }]]));
  assert.deepEqual(pool, ['22', '19', '17', '16', '15', '14', '13', '12', '11', '5'], 'new first, then reference-placed, then own-fit');
  assert.deepEqual(left, ['20', '18']);
}
// a new walk is pooled even when nothing could place it before it was tried
assert.deepEqual(P(planOf([W('30', 'a')], new Map([['a', { walks: ['9'], left: [], placed: { 30: 'none' } }]]))), [['30,9', '']]);
// A WALK ONCE REFUSED IS TRIED AGAIN (2026-12-25): when the map is asked to pool anew, or was refused under older rules than today's; last of all, and it
// makes no map due by itself. A map with no such walk: the plan as it was, whatever the rule
{
  const mk = (x = {}) => new Map([['a', { walks: ['9', '8'], left: ['7'], placed: { 9: 'ref', 8: 'own', 7: 'none' }, ...x }]]), old = [W('9', 'a'), W('7', 'a')], one = [W('10', 'a'), ...old];
  assert.deepEqual(P(planOf(one, mk())), [['10,9,8', '7']], 'refused under the rules as they are: left out');
  assert.deepEqual(P(planOf(old, mk(), { repool: true })), [['9,8,7', '']], 'asked to pool anew: tried again');
  assert.deepEqual(P(planOf(one, mk(), { rule: 2 })), [['10,9,8,7', '']], 'refused under the first rules (no number kept): tried again under the second');
  assert.deepEqual(P(planOf(one, mk({ refused: { 7: 2 } }), { rule: 2 })), [['10,9,8', '7']], 'refused under the second: not again');
  assert.deepEqual(planOf(old, mk(), { rule: 2 }), [], 'and no map is due for it alone');
  const full = new Map([['a', { walks: many, left: ['7'], placed: { 7: 'none' } }]]);
  assert.deepEqual(P(planOf([W('7', 'a')], full, { repool: true })), [[many.join(','), '7']], 'a full pool of placed walks comes first');
}
// A WALK ON SNOW WAITS (docs/SCAN-PLAN.md 217): in no pool and no left-out list; the map it is in is made once more, without it; the word taken back, it is new
{
  const M = (walks, left = []) => new Map([['a', { walks, left, placed: {} }]]), w = (...x) => ({ waits: (i) => x.includes(i) });
  assert.deepEqual(P(planOf([W('4', 'a')], M(['3', '2'], ['1']), w('4'))), [], 'it makes no map due');
  assert.deepEqual(P(planOf([W('5', 'a'), W('4', 'a')], M(['3', '2'], ['1']), w('4'))), [['5,3,2,1', '']], 'the next walk goes without it');
  assert.deepEqual(P(planOf([W('4', 'a')], M(['3', '2'], ['1']))), [['4,3,2,1', '']], 'the word taken back');
  assert.deepEqual(P(planOf([W('3', 'a')], M(['3', '2'], ['1']), w('3'))), [['2,1', '']], 'told of it afterwards: made again without it');
  assert.deepEqual(P(planOf([W('3', 'a')], M(['2', '1']), w('3'))), [], 'and not every hour');
  assert.deepEqual(P(planOf([W('3', 'a')], M(['3']), w('3'))), [], 'the only walk: nothing is made');
  assert.deepEqual(byHand(['4', '3'], new Map(), (i) => i === '4'), { ids: ['3'], replays: [], snow: ['4'] });
  assert.deepEqual(leftByHand({ walks: ['3', '2'], left: ['1', '4'] }, ['3'], (i) => i === '4'), ['1', '2'], 'not among the left out, or "no" would be deaf');
  assert.deepEqual(leftByHand({ walks: ['3', '2'], left: ['1'] }, ['3'], () => false), ['1', '2']);
  const e = { v: 1, at: 'x', lines: [{ walk: '3', z: 1 }, { walk: '2', z: 2 }] };
  assert.deepEqual(mergedEdges(e, null, ['2'], (i) => i === '3')?.lines.map((l) => l.walk), ['2'], 'its low eaves are not carried over');
  assert.deepEqual(mergedEdges(e, null, ['2'], () => false)?.lines.map((l) => l.walk), ['3', '2']);
  const o = { unsaid: [1000, 2e12], said: {} };
  assert(snowWaits('1500', o) && !snowWaits('999', o) && !snowWaits('1500', { ...o, said: { 1500: 'no' } }) && !snowWaits('1500', { ...o, on: false }) && !snowWaits('1500', { ...o, unsaid: null }) && snowWaits('5', { ...o, said: { 5: 'snow' } }));
  // a reference holds it by the walks it was laid from, or by a time the phone wrote in it at that walk's end; another walk of the day already laid is not it
  const T = 1.7e12, H = 3.6e6, q = { unsaid: null, said: { [T]: 'snow' } };
  assert(heldIn([T], [], q) && heldIn(['1'], [T + H], q) && !heldIn(['1'], [T - H], q) && !heldIn(['1', String(T + H)], [T + H], q) && !heldIn(undefined, [T + 9 * H], q));
  // as it stands: nothing waits that the owner has not spoken of, and each word is one of the two
  assert(UNSAID === null && Object.entries(SAID).every(([k, v]) => /^\d{13}$/.test(k) && ['snow', 'no'].includes(v)) && !snowWaits('1899999999999'));
}
console.log('after-walk: ok');
