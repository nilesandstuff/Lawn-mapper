/**
 * THE LAST STRETCH ONLY WHERE IT CLEARLY FITS BETTER THAN THE WHOLE WALK'S PLACE (core session, 2026-12-30; the rule, frozen before this was built: docs/TWIN-TUNING.md 6.96; the step: scan/lib/refkeep.js fixNow,
 * LIVE since 2026-12-30 by the last 90 m and `sure` 0.) READ ONLY: nothing is placed or kept, no point of a walk is moved, and THE LIDAR IS NOT READ.
 *
 *   node scan/tools/last-sure.mjs <out.json> <raw-<walk> folder, each with the graph's onref.json>... --on <the graph's name>
 *   node scan/tools/last-sure.mjs --read <the second lot's out.json> <the first lot's>  |  --selftest
 *
 * Asked as last-stretch.mjs asks (6.95): each laid walk taken out, the walk so far matched to the shape of the OTHERS at every twentieth of it, with its last corner (B) and with none (C), and judged by near-height.mjs's words over the last
 * 30 m walked. TODAY: the whole walk's own place. Six arms: the last 60 or 90 m matched again within 1.5 m and 2 degrees of it, and taken when 0, 5 or 10 points in 100 more of the stretch's points land by its own place than by the whole's.
 * The words are of the graph, which is no stranger to a match by shape. Walk ids, counts, feet, inches, degrees and seconds only: no placing is kept.
 */
import { createHash } from 'node:crypto';
import { readFileSync, writeFileSync } from 'node:fs';
import { fileURLToPath, pathToFileURL } from 'node:url';
import { fixNow, invert, surer } from '../lib/refkeep.js';
import { place, shapeFix } from '../lib/walkref.js';
import { nearestOf } from './twin-onref.mjs';
import { laidWalk, refOfLaid } from './reference-laid.mjs';
import { crew, cutAt, idOf, marksIn, middleOf, most, say, soFar, tally, worker } from './near-height.mjs';
import { heldBy, KEPT, MADE, madeUp, voided } from './last-stretch.mjs';

const IN = 39.37, FT = 3.28084, KINDS = ['B', 'C'], PARTS = 20, LENGTHS = [60, 90], SURE = [0, 5, 10];
export const ARMS = LENGTHS.flatMap((M) => SURE.map((g) => ({ name: `${M} m, sure ${g}`, M, g }))), WAYS = ['today', ...ARMS.map((a) => a.name)];
/* THE BARS OF 6.96 (4); 1, 3, 4 and 5 are 6.95's. ON THE LEVEL ALONE (6.96 (5), written before any run): the page puts nothing by a fix's HEIGHT, so rows 1 and 2 are to hold with the height left out as well */
const GAIN = 10, TURN_DEG = 0.5, SHAKE_IN = 2, TIME = 0.25, OFF_IN = 1, HAIR = 1e-9;
const turnOff = (a, b) => Math.abs((((a - b) * 180) / Math.PI + 540) % 360 - 180);
/** One walk against the others' shape. w: { pts, windows, all: every corner it marked } -> { B, C: an entry a twentieth, or null where it was not asked, ms } */
export function ask(w, ref, { asks = Array.from({ length: PARTS }, (_, i) => i + 1), turn = 0 } = {}) {
  const G = nearestOf(w.windows, null), end = most(w.pts.stand), out = { B: [], C: [], ms: { whole: 0, ...Object.fromEntries(LENGTHS.map((M) => [M, 0])) } }, was = {}; let n = turn;
  const timed = (f) => { const t = process.cpuUsage(), r = f(), u = process.cpuUsage(t); return [r, (u.user + u.system) / 1000]; };
  for (const i of asks) {
    const to = (i / PARTS) * end, { last, m } = soFar(w, to), walk = { stand: heldBy(w.pts.stand, to), ground: heldBy(w.pts.ground, to) }, here = middleOf(last, G);
    const judge = (f) => { const r = say(last, f?.T || null, f?.tz, G); return here && f?.T ? { ...r, turn: turnOff(f.T.theta, here.g.theta) } : r; };
    for (const k of KINDS) {
      if (k === 'B' && !m) { out.B.push(null); was.B = null; continue; }
      const opts = k === 'B' ? { prior: { pin: { ar: m.ar, map: m.map }, searchM: 1.5 } } : {}, [whole, ms] = timed(() => { try { return shapeFix(ref, walk, opts); } catch { return null; } }), ok = !!whole?.ok, T = { today: ok ? whole : null }, more = {}, took = [];
      // (which length goes first takes turns. sure -1: never refused for that, so one match answers for all three; whether it is taken is asked by the step's own `surer`)
      for (const M of n++ % 2 ? [...LENGTHS].reverse() : LENGTHS) {
        const [r, t] = ok ? timed(() => fixNow(ref, walk, opts, { on: true, arm: 'a', lengthM: M, whole, sure: -1 }).last) : [null, 0]; out.ms[M] += t; if (r?.ok) more[M] = +(100 * (r.landed - r.asIs)).toFixed(1);
        for (const a of ARMS) if (a.M === M) { const yes = !!r?.ok && surer(r, a.g / 100); if (yes) took.push(a.name); T[a.name] = yes ? r : T.today; }
      }
      if (ok) out.ms.whole += ms;
      const e = { i, full: walk.stand.length >= KEPT, more, took, ...Object.fromEntries(WAYS.map((x) => [x, judge(T[x])])) };
      // DOES IT SHAKE: last-stretch.mjs's own reading. One spot of the map, and where in the walk's frame each placing puts it, now and a twentieth ago; less what the graph has it move
      const h = was[k]; if (h && h.i === i - 1 && here && h.here && e.today.word === 'right' && h.word === 'right') { const spot = place(here.g, here.m[0], here.m[1]), at = (F) => place(invert(F), spot[0], spot[1]), g = at(here.g), g0 = at(h.here.g); e.shake = Object.fromEntries(WAYS.map((x) => { const p = at(T[x].T), q = at(h.T[x].T); return [x, Math.hypot(p[0] - q[0] - g[0] + g0[0], p[1] - q[1] - g[1] + g0[1])]; })); }
      was[k] = { i, here, word: e.today.word, T }; out[k].push(e);
    }
  }
  return out;
}
const words = (l) => { const t = tally(l); return { ...t, wrong: t.height + t.elsewhere, level: t.right + t.height }; }, inPlace = (x) => x?.flat != null && x.word !== 'elsewhere', q2 = (v) => [0.5, 0.8].map((q) => cutAt(v, q)), f1 = (v) => (v == null ? '-' : v.toFixed(1)), two = ([x, y]) => `${x.map(f1).join(' / ')} -> ${y.map(f1).join(' / ')}`;
/** Of a lot: { walks: { id: ask's } } -> what the rule reads of it, and the lines */
export function table(R) {
  const all = Object.entries(R.walks), of = (k) => all.flatMap(([, o]) => o[k].filter(Boolean)), both = KINDS.flatMap(of), sum = { arm: {}, ms: { whole: all.reduce((s, [, o]) => s + o.ms.whole, 0) } }, L = [];
  for (const k of KINDS) { const E = of(k); sum[k] = Object.fromEntries(WAYS.map((w) => [w, words(E.map((e) => e[w]))])); }
  const t0 = (k) => sum[k].today; L.push(`as today: ${KINDS.map((k) => `${k === 'B' ? 'with its last corner' : 'with no corner'} ${t0(k).right} right, ${t0(k).wrong} wrong, ${t0(k).none} no fix, ${t0(k).unsaid} not said, of ${t0(k).of}`).join('; ')}.`);
  for (const { name, M } of ARMS) {
    const P = both.filter((e) => inPlace(e.today) && inPlace(e[name])), S = both.filter((e) => e.shake), pair = (f) => ['today', name].map((w) => q2(P.map((e) => f(e[w]))));
    const s = sum.arm[name] = { n: P.length, flat: pair((x) => x.flat * IN), high: pair((x) => Math.abs(x.high) * IN), turn: pair((x) => x.turn), shakes: S.length, shake: ['today', name].map((w) => q2(S.map((e) => e.shake[w] * IN))), ms: all.reduce((t, [, o]) => t + o.ms[M], 0), took: both.filter((e) => e.took.includes(name)).length };
    L.push(`the last ${name}: right / wrong with a corner ${sum.B[name].right} / ${sum.B[name].wrong}, with none ${sum.C[name].right} / ${sum.C[name].wrong}; on the level alone ${tot(sum, name, 'level')} / ${tot(sum, name, 'elsewhere')}, today ${tot(sum, 'today', 'level')} / ${tot(sum, 'today', 'elsewhere')}; taken ${s.took} times. Of ${s.n} in place both ways, 50 / 80 in 100: off ${two(s.flat)} in, height ${two(s.high)} in, facing ${two(s.turn)} degrees; a spot between two asks (${s.shakes}) moves ${two(s.shake)} in; time ${(100 * s.ms / Math.max(1e-9, sum.ms.whole)).toFixed(0)}% of the whole's.`);
  }
  L.push('TOLD, IN NO WORD, walk by walk:');
  for (const [id, o] of all) { const E = KINDS.flatMap((k) => o[k].filter(Boolean)), S = E.filter((e) => e.shake), w = (x) => { const t = words(E.map((e) => e[x])); return `${t.right}/${t.wrong}, ${f1(cutAt(S.map((e) => e.shake[x] * IN), 0.8))}`; }; L.push(`  ${id}, right/wrong and how far a spot moves (80 in 100, in): ${WAYS.map((x) => `${x} ${w(x)}`).join('; ')}.`); }
  // what `sure` would have to tell apart: how many points in 100 more land, where the stretch's place is nearer than the whole's by 6 in and where it is farther by as much
  for (const M of LENGTHS) { const free = `${M} m, sure 0`, g = { nearer: [], farther: [], neither: [] }; for (const e of both) if (e.took.includes(free) && e.today.flat != null && e[free].flat != null) { const d = (e[free].flat - e.today.flat) * IN; g[d <= -6 ? 'nearer' : d >= 6 ? 'farther' : 'neither'].push(e.more[M]); } L.push(`  the last ${M} m, by how many points in 100 more of it land by its own place (20 / 50 / 80 in 100), where that is 6 in nearer the truth or more, 6 in farther, neither: ${Object.entries(g).map(([k, v]) => `${k} ${v.length}: ${v.length ? [0.2, 0.5, 0.8].map((q) => f1(cutAt(v, q))).join(' / ') : '-'}`).join('; ')}.`); }
  { const n = both.filter((e) => e.full).length; if (n) L.push(`  the page's store was full (40,000 standing points) at ${n} of the ${both.length}.`); }
  return { lines: L, sum };
}
/** Rows 1, 3, 4, 5 and 6 of 6.96 (4), of one lot and one arm -> why not, each */
export function rowsOf(s, arm, n) {
  const why = [], no = (c, t) => { if (c) why.push(t); }, x = s.arm[arm], over = ([a, b], i, by) => !(b[i] - a[i] <= by + HAIR);
  for (const k of KINDS) { const t = s[k].today, v = s[k][arm]; no(!t.of, `row 1, ${n}, ${k}: nothing was asked`); no(v.right < t.right, `row 1, ${n}, ${k}: fewer right (${t.right} -> ${v.right})`); no(v.wrong > t.wrong, `row 1, ${n}, ${k}: more wrong (${t.wrong} -> ${v.wrong})`); no(v.level < t.level || v.elsewhere > t.elsewhere, `row 1 on the level alone, ${n}, ${k}: in place ${t.level} -> ${v.level}, over 3 ft off ${t.elsewhere} -> ${v.elsewhere}`); }
  if (!x.n) no(true, `rows 3 and 6, ${n}: nothing both have in place`); else { no(over(x.turn, 1, TURN_DEG), `row 3, ${n}: the facing ${x.turn.map((v) => f1(v[1])).join(' -> ')} degrees at 80 in 100`); [50, 80].forEach((q, i) => no(over(x.flat, i, OFF_IN), `row 6, ${n}: ${x.flat.map((v) => f1(v[i])).join(' -> ')} in off at ${q} in 100`)); }
  no(!x.shakes || over(x.shake, 1, SHAKE_IN), `row 4, ${n}: ${x.shakes ? `a spot moves ${x.shake.map((v) => f1(v[1])).join(' -> ')} in at 80 in 100` : 'no two asks one after another right today'}`);
  no(!(s.ms.whole > 0) || x.ms > TIME * s.ms.whole, `row 5, ${n}: ${s.ms.whole > 0 ? `${(100 * x.ms / s.ms.whole).toFixed(0)}% of the whole match's time` : 'no time told'}`);
  return why;
}
const tot = (s, w, n) => KINDS.reduce((t, k) => t + s[k][w][n], 0);
/** THE RULE of 6.96 (4). The arm is the second lot's to choose; the first has no say in it */
export function ruled(second, first) {
  const no = Object.fromEntries(ARMS.map((a) => [a.name, rowsOf(second, a.name, 'second lot')])), fit = ARMS.filter((a) => !no[a.name].length);
  if (!fit.length) return { arm: null, go: false, why: ARMS.map((a) => `${a.name}: ${no[a.name].join(', ')}`) };
  const arm = fit.sort((a, b) => tot(second, b.name, 'right') - tot(second, a.name, 'right') || tot(second, a.name, 'wrong') - tot(second, b.name, 'wrong') || b.g - a.g || a.M - b.M)[0].name, gain = (w) => [second, first].reduce((g, s) => g + tot(s, arm, w) - tot(s, 'today', w), 0), more = gain('right'), level = gain('level'), why = rowsOf(first, arm, 'first lot');
  if (more < GAIN) why.push(`row 2: ${more} more right of ${GAIN}`); if (level < GAIN) why.push(`row 2 on the level alone: ${level} more in place of ${GAIN}`); return { arm, go: !why.length, why, more, level };
}
/** Why the two kept answers may not be read together, or null (last-stretch.mjs's own reasons, asked of this rule's) */
export const voids = (K) => (K.some((k) => k?.rule !== '6.96') ? 'one of the two is not a run of this rule' : voided(K.map((k) => ({ ...k, rule: '6.95' }))));
function selftest() {
  const T = (c, m) => { if (!c) { console.log(`FAILED: ${m}`); process.exit(1); } };
  for (const [name, [y, how, o, asks]] of ['steady', 'drifts', 'on a slope, drifts'].map((n) => [n, MADE[n]])) {
    const Y = madeUp(y), { sum } = table({ walks: { x: ask(Y.walk(230, how, o), Y.ref, { asks }) } });
    console.log(`  a walk that is made up, ${name}: right as today ${tot(sum, 'today', 'right')} of ${tot(sum, 'today', 'of')}, wrong ${tot(sum, 'today', 'wrong')}; ${ARMS.map((a) => `${a.name}: ${tot(sum, a.name, 'right')}, ${tot(sum, a.name, 'wrong')} (taken ${sum.arm[a.name].took}, off at 80 in 100 ${sum.arm[a.name].flat.map((v) => f1(v[1])).join(' -> ')} in)`).join('; ')}`);
    for (const a of ARMS) { T(tot(sum, a.name, 'right') >= tot(sum, 'today', 'right') && tot(sum, a.name, 'wrong') <= tot(sum, 'today', 'wrong'), `${name}, ${a.name}: no fewer right, no more wrong`); if (a.g) { const less = sum.arm[`${a.M} m, sure ${a.g === 5 ? 0 : 5}`].took; T(sum.arm[a.name].took <= less, `${name}: the more it asks, the seldomer it is taken`); } }
    if (/steady/.test(name)) for (const a of ARMS) T(a.g === 0 || sum.arm[a.name].took === 0, `${name}: a walk that lies right is left alone when it must be sure`);
    if (/drifts/.test(name)) T(tot(sum, '60 m, sure 5', 'right') > tot(sum, 'today', 'right'), `${name}: and one that drifts is mended`);
  }
  rules(T); console.log('last-sure: ok');
}
/** The rule at its bars and past them */
export function rules(T) {
  const w = (right, wrong = 1) => ({ right, wrong, height: 0, level: right, elsewhere: wrong, none: 0, unsaid: 0, of: 50 }), x = (o = {}) => ({ n: 30, took: 9, flat: [[8, 12], [9, 13]], turn: [[1, 2], [1, 2.5]], shakes: 20, shake: [[2, 4], [2, 6]], ms: 25, ...o }), N = ARMS.map((a) => a.name);
  const lot = (right = {}, arm = {}, o = {}) => ({ B: { today: w(30), ...Object.fromEntries(N.map((n) => [n, right[n] || w(30)])) }, C: { today: w(30), ...Object.fromEntries(N.map((n) => [n, w(30)])) }, arm: Object.fromEntries(N.map((n) => [n, x(arm[n] || arm.all)])), ms: { whole: 100 }, ...o }), a = '60 m, sure 5', five = lot({ [a]: w(35) });
  const r = ruled(five, five); T(r.go && r.arm === a && r.more === 10, `at every bar it passes: ${JSON.stringify(r)}`); T(!ruled(five, lot({ [a]: w(34) })).go, 'nine more are not ten');
  T(ruled(lot(), lot()).arm === '60 m, sure 10', 'even: the larger sure, then the shorter'); T(ruled(lot({ [a]: w(31), '90 m, sure 0': w(31, 0) }), lot()).arm === '90 m, sure 0', 'then fewer wrong'); T(ruled(five, lot({ '90 m, sure 0': w(50) })).arm === a, 'the first lot has no say');
  for (const [k, bad] of [['the facing', { turn: [[1, 2], [1, 2.51]] }], ['it shakes', { shake: [[2, 4], [2, 6.1]] }], ['time', { ms: 25.1 }], ['farther in the middle', { flat: [[8, 12], [9.1, 13]] }], ['farther at 80', { flat: [[8, 12], [9, 13.1]] }], ['nothing in place', { n: 0 }], ['no two asks', { shakes: 0 }]]) {
    T(ruled(lot({ [a]: w(40) }, { [a]: bad }), five).arm !== a, `an arm that fails on the second lot is not chosen: ${k}`); T(ruled(lot({}, { all: bad }), five).arm === null, `none left: ${k}`); T(!ruled(five, lot({ [a]: w(40) }, { [a]: bad })).go, `nor passes on the first: ${k}`);
  }
  T(!ruled(five, lot({ [a]: w(45, 2) })).go, 'more wrong on the first lot'); T(!ruled(five, lot({ [a]: { ...w(35), level: 34 } })).go && !ruled(five, lot({ [a]: { ...w(35), elsewhere: 2 } })).go && !ruled(five, lot({ [a]: { ...w(35), level: 29 } })).go, 'a gain in height alone is no gain'); T(ruled(lot({ [a]: w(29) }), five).arm !== a, 'fewer right on the second'); T(voids([{ rule: '6.95' }, { rule: '6.96' }]), 'VOID: another rule'); T(voids([{ rule: '6.96', walks: {}, of: 0 }, { rule: '6.96', walks: {}, of: 0 }]), 'VOID: no code');
}
const codeSum = () => { const h = createHash('sha1'); for (const f of ['./last-sure.mjs', './last-stretch.mjs', './near-height.mjs', './reference-laid.mjs', './twin-onref.mjs', './reference-build.mjs', '../lib/align.js', '../lib/hold.js', '../lib/refkeep.js', '../lib/walkref.js']) h.update(readFileSync(new URL(f, import.meta.url))); return h.digest('hex').slice(0, 12); };
async function main(a) {
  if (a[0] === '--selftest') return selftest();
  if (a[0] === '--read') {
    const K = a.slice(1).map((f) => JSON.parse(readFileSync(f, 'utf8'))), v = voids(K); if (v) throw new Error(`VOID: ${v}`);
    const S = K.map((k, i) => { console.log(`THE ${i ? 'FIRST' : 'SECOND'} LOT, on ${k.on}, ${k.of} walks:`); const t = table(k); for (const l of t.lines) console.log(`  ${l}`); return t.sum; }), r = ruled(...S);
    console.log(`6.96 (THE SECOND LOT, THEN THE FIRST), ${r.arm ? `the last ${r.arm}, as the second lot chose, ${r.more} more right, ${r.level} more in place on the level alone: ${r.go ? 'PASSES EVERY ROW' : `DOES NOT PASS: ${r.why.join('; ')}`}` : `NO ARM PASSES ON THE SECOND LOT: ${r.why.join('; ')}`}.`); return;
  }
  const dirs = []; let on = null; for (let i = 0; i < a.length; i++) if (a[i] === '--on') on = a[++i]; else dirs.push(a[i]);
  const out = dirs.shift(), t0 = Date.now(), R = { rule: '6.96', code: codeSum(), on, of: 0, passed: {}, walks: {} }; if (dirs.length < 3) throw new Error('three laid walks or more'); if (new Set(dirs.map(idOf)).size < dirs.length) throw new Error('VOID: a walk named twice would vouch for itself');
  const got = {}; await crew({ dirs }, dirs.map((d) => ({ d })), (j, v) => { if (v.why) { R.passed[v.id] = v.why; console.log(`  ${v.id}: ${v.why}.`); return; } got[v.id] = v.o; console.log(`  ${v.id}: asked on the shape of ${v.others} others. ${((Date.now() - t0) / 1000).toFixed(0)} s`); }, fileURLToPath(import.meta.url));
  for (const i of dirs.map(idOf)) if (got[i]) R.walks[i] = got[i]; R.of = dirs.length - Object.keys(R.passed).length; if (!Object.keys(R.walks).length) throw new Error('VOID: no walk could be asked');
  writeFileSync(out, JSON.stringify(R)); for (const l of table(R).lines) console.log(l);
}
/** One walk's answer, in a process that has all of them read: { id, others, o } or { id, why } */
let Z = null;
function one({ dirs }, j) {
  Z ||= dirs.map((d) => ({ ...laidWalk(d), dir: d, id: idOf(d), windows: JSON.parse(readFileSync(`${d}/onref.json`, 'utf8')).windows, all: marksIn(d) }));
  const k = Z.findIndex((w) => w.dir === j.d), w = Z[k], id = w.id, others = Z.filter((x) => /together/.test(x.by || '') && !x.held && x !== w); if (!/together/.test(w.by || '')) return { id, why: 'not laid with the others by the graph: passed over' }; if (others.length < 2) return { id, why: 'under two others to ask it of: passed over' };
  return { id, others: others.length, o: ask(w, refOfLaid(others), { turn: k }) };
}
if (process.argv[1] && import.meta.url === pathToFileURL(process.argv[1]).href) if (process.argv[2] === '--crew') worker(one); else main(process.argv.slice(2)).catch((e) => { console.log(`last-sure: ${e.message}`); process.exit(1); });
