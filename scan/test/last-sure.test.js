// THE LAST STRETCH ONLY WHERE IT CLEARLY FITS BETTER THAN THE WHOLE WALK'S PLACE (docs/TWIN-TUNING.md 6.96): the step's own number (scan/lib/refkeep.js fixNow, `sure`), live, and the rule's rows (scan/tools/last-sure.mjs).
import assert from 'node:assert/strict';
import { fixNow, LAST_ARM, LAST_M, LAST_STRETCH, LAST_SURE, surer } from '../lib/refkeep.js';
import { place, shapeFix } from '../lib/walkref.js';
import { MADE, madeUp } from '../tools/last-stretch.mjs';
import { ARMS, ask, rules, table } from '../tools/last-sure.mjs';

assert.deepEqual([LAST_STRETCH, LAST_ARM, LAST_M, LAST_SURE], [true, 'a', 90, 0], 'live: the arm the rule chose (6.96 (6))');
assert.deepEqual(ARMS.map((a) => [a.M, a.g]), [[60, 0], [60, 5], [60, 10], [90, 0], [90, 5], [90, 10]], 'the rule\'s six arms, and no other');
rules((c, m) => assert.ok(c, m));
const at = (name, k = 1) => { const [y, how, o] = MADE[name], Y = madeUp(y), w = Y.walk(230, how, o), opts = { prior: { pin: { ar: w.all[0].ar, map: w.all[0].map }, searchM: 1.5 } }, ref = k === 1 ? Y.ref : { ...Y.ref, phone: k }, W = k === 1 ? w.pts : Object.fromEntries(['stand', 'ground'].map((n) => [n, w.pts[n].map((p) => [p[0] / k, p[1] / k, p[2], p[3]])])); if (k !== 1) opts.prior.pin.ar = w.all[0].ar.map((v) => v / k); return { ref, W, opts, whole: shapeFix(ref, W, opts) }; };
const now = (x, sure) => fixNow(x.ref, x.W, x.opts, { on: true, lengthM: 60, whole: x.whole, sure }).last;
// one that drifts: far more of its last 60 m lands by its own place, and it is taken; asked for more than that, the whole walk's stands and it says why
const d = at('drifts'), f = now(d, 0.05), plain = now(d, null); assert.ok(f.ok && f.landed - f.asIs > 0.05, `${f.landed} against ${f.asIs}`); assert.equal(plain.asIs, undefined, 'not asked: 6.95\'s way');
assert.deepEqual([f.T, f.tz, f.landed, f.standLanded], [plain.T, plain.tz, plain.landed, plain.standLanded], 'where the stretch lies does not change by asking');
{ const g = f.landed - f.asIs, no = now(d, g + 0.001), yes = now(d, g); assert.ok(yes.ok && !no.ok && /suits the last stretch as well/.test(no.why), no.why); assert.ok(surer({ landed: 0.35, asIs: 0.3 }, 0.05), 'five in 100 are five, whatever the machine makes of it'); }
// one that lies right is left alone
const s = at('steady'), r = now(s, 0.05); assert.ok(s.whole.ok && !r.ok && Math.abs(r.landed - r.asIs) < 0.05, `${r.landed} against ${r.asIs}`);
// the size of the phone's metres: laid by the whole walk's place, the stretch lands as much whether the walk was stretched before or not
{ const k = 1.06, z = at('steady', k), q = now(z, 0.05); assert.ok(z.whole.ok && z.whole.T.s === k && Math.abs(q.asIs - r.asIs) < 0.05, `${q.asIs} with its size, ${r.asIs} without`); assert.ok(place(z.whole.T, 1, 1).every(Number.isFinite)); }
// and the bench hands on what the step says
{ const [y, how, o] = MADE.drifts, Y = madeUp(y), A = ask(Y.walk(230, how, o), Y.ref, { asks: [20] }), e = A.B[0]; assert.ok(e.took.includes('60 m, sure 0') && e['60 m, sure 5'].word === 'right' && e.today.word !== 'right', JSON.stringify(e)); assert.ok(table({ walks: { x: A } }).lines.length > 7); }
console.log('last-sure: ok'); process.exit(0);
