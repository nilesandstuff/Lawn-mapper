import assert from 'node:assert/strict';
import { cleanState, emptyState, keepGuesses, kindFor, lessonOf, tally, LEAVE_OUT } from '../lib/lessons.js';

const sets = { rugd: { classes: ['void', 'grass', 'tree', 'fence'], suggest: { grass: 'grass', fence: 'fence' } } };
const item = { id: 'rugd-1', set: 'rugd', has: [[1, 60], [2, 30], [3, 10]] };
const s = emptyState();

// a guess colours the picture and is not a decision
assert.deepEqual(kindFor(s, sets, item, 'grass'), { kind: 'grass', from: 'guess' });
assert.deepEqual(kindFor(s, sets, item, 'tree'), { kind: '', from: '' });
assert.equal(lessonOf(s, sets, item), null, 'no lesson before the picture is approved');
s.pics[item.id] = { ok: 1 };
assert.deepEqual(lessonOf(s, sets, item), [null, null, null, null], 'a guess nobody kept teaches nothing');

// approving keeps the guesses the picture shows, for that picture only; nothing is ever set for a whole source
assert.equal(keepGuesses(s, sets, item), 2);
assert.deepEqual(s.map, {});
assert.deepEqual(lessonOf(s, sets, item), [null, 'grass', null, 'fence']);
s.pics[item.id].over.tree = 'evergreen'; s.pics[item.id].over.fence = LEAVE_OUT;
assert.deepEqual(lessonOf(s, sets, item), [null, 'grass', 'evergreen', null]);
assert.deepEqual(kindFor(s, sets, { id: 'rugd-2', set: 'rugd' }, 'tree'), { kind: '', from: '' }, 'one picture\'s answer stays on that picture');
// an answer given "for every picture" before the rule is a guess now
s.map.rugd = { tree: 'tree' };
assert.deepEqual(kindFor(s, sets, { id: 'rugd-2', set: 'rugd' }, 'tree'), { kind: 'tree', from: 'guess' });

// what the Worker keeps is only what a state may hold
const c = cleanState({ v: 1, at: 'now', kinds: ['trampoline', 'x'.repeat(50), LEAVE_OUT, 'trampoline'], map: { rugd: { tree: 'tree', bad: 7 }, 'NOT A SET': {} },
  pics: { 'rugd-1': { ok: 1, over: { tree: 'evergreen' }, extra: 1 }, 'rugd-2': { ok: 5 }, '../x': { ok: 1 } }, more: 1 });
assert.deepEqual(c, { v: 1, at: 'now', kinds: ['trampoline'], map: { rugd: { tree: 'tree' } }, pics: { 'rugd-1': { ok: 1, over: { tree: 'evergreen' } } } });
assert.equal(cleanState({ v: 2 }), null);
assert.equal(cleanState(null), null);

assert.deepEqual(tally({ pics: { a: { ok: 1 }, b: { ok: 0 } } }, [{ id: 'a' }, { id: 'b' }, { id: 'c' }]), { yes: 1, no: 1, todo: 1 });
console.log('lessons: ok');
