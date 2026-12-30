/**
 * WHILE WALKING, IS THE PHONE'S PLACE BETTER BY ITS LAST STRETCH, HELD BY THE WHOLE WALK? (core session, 2026-12-30; the rule, frozen before this was built: docs/TWIN-TUNING.md 6.95; the step: scan/lib/refkeep.js
 * fixNow with `sure` not asked. It did not pass and never went live; what is live is 6.96's, last-sure.mjs.) READ ONLY: nothing is placed or kept, no point of a walk is moved, and THE LIDAR IS NOT READ.
 *
 *   node scan/tools/last-stretch.mjs <out.json> <raw-<walk> folder, each with the graph's onref.json>... --on <the graph's name>
 *   node scan/tools/last-stretch.mjs --read <the second lot's out.json> <the first lot's>  |  --selftest
 *
 * Each laid walk is taken out and the walk so far matched to the shape of the OTHERS at every twentieth of it: B, held by its last corner as the phone does; C, with no corner. TODAY: the whole walk's own match (worked out
 * once). a, b: from that same match, its last 60 m matched again within 1.5 m and 2 degrees of it, or 3 m and 4 degrees, by the very function the phone's worker calls; refused, today's stands. The words are near-height.mjs's
 * (6.93): RIGHT is within 3 ft on the level AND 1.5 ft in height of where the graph has the last 30 m walked; what the graph left where it was judges nothing. The words are of the graph, which is no stranger to a match by shape.
 * HOW IT DIFFERS FROM THE PHONE, the same for all three: near-height.mjs's own list. A walk a process, as many as there are cores. Walk ids, counts, feet, inches, degrees and seconds only: no placing is kept.
 */
import { createHash } from 'node:crypto';
import { readFileSync, writeFileSync } from 'node:fs';
import { fileURLToPath, pathToFileURL } from 'node:url';
import { fixNow, invert, LAST_ARMS } from '../lib/refkeep.js';
import { place, sameFix, shapeFix, VOX } from '../lib/walkref.js';
import { trackBreaks } from '../lib/hold.js';
import { nearestOf, trackRecs } from './twin-onref.mjs';
import { laidWalk, refOfLaid } from './reference-laid.mjs';
import { RUNS } from './shape-witness.mjs';
import { crew, cutAt, idOf, marksIn, middleOf, most, say, soFar, tally, worker } from './near-height.mjs';

const LAST_M = 60, IN = 39.37,      // (6.95's own, whatever the live step has)
  FT = 3.28084, ARMS = Object.keys(LAST_ARMS), WAYS = ['today', ...ARMS], KINDS = ['B', 'C'], TOLD_M = [30, 90], ON = ['ln1', 'lv11'], PARTS = 20;
const PREV_MIN_M = 60, SOON_M = 5;      // (app.js: no ask without a corner before so much walked; two alike, so far apart at the least)
/* THE BARS OF 6.95 (4) */
const GAIN = 10, NEARER_IN = 2, TURN_DEG = 0.5, SHAKE_IN = 2, TIME = 0.25;
const turnOff = (a, b) => Math.abs((((a - b) * 180) / Math.PI + 540) % 360 - 180), plain = (why) => String(why || 'not said').replace(/\(.*?\)/g, '').replace(/\d+%?/g, 'n').replace(/\s+/g, ' ').trim();
/** THE WALK SO FAR AS THE PAGE HOLDS IT (app.js keepForPrev): one point to a 20 cm cube, a cube seen again keeps the LATER sight, and once it holds 40,000 of a kind it takes no new cube in. (near-height.mjs hands over every
 *  look, the first of a cube before the later ones, thinned evenly: so today's match would go by where things were seen at the walk's start, and the last 60 m would hold what the phone had no room for) */
export const KEPT = 40000;
export function heldBy(l, to) { const h = new Map(); for (const p of l) { if ((p[3] || 0) > to) continue; const k = `${Math.floor(p[0] / VOX)},${Math.floor(p[1] / VOX)},${Math.floor(p[2] / VOX)}`; if (h.has(k) || h.size < KEPT) h.set(k, p); } return [...h.values()]; }
/** One walk against the others' shape. w: { pts, windows, all: every corner it marked, breaks: metres walked, at: metres walked -> [u, v] of the phone }
 *  -> { B, C: an entry a twentieth, or null where it was not asked, page: what the page would show, ms } */
export function ask(w, ref, { asks = Array.from({ length: PARTS }, (_, i) => i + 1), told = true, turn = 0 } = {}) {
  const G = nearestOf(w.windows, null), end = most(w.pts.stand), out = { B: [], C: [], page: { B: [], C: [] }, ms: { whole: 0, ...Object.fromEntries(ARMS.map((a) => [a, 0])) } }, was = {}, shown = { B: null, C: null }, cand = { B: null, C: null };
  const timed = (f) => { const t = process.cpuUsage(), r = f(), u = process.cpuUsage(t); return [r, (u.user + u.system) / 1000]; }; let n = turn;
  for (const i of asks) {
    const to = (i / PARTS) * end, { last, m } = soFar(w, to), walk = { stand: heldBy(w.pts.stand, to), ground: heldBy(w.pts.ground, to) }, here = middleOf(last, G), brk = (w.breaks || []).filter((b) => b <= to).at(-1) ?? null, ans = {};
    const judge = (f) => { const r = say(last, f?.T || null, f?.tz, G); return here && f?.T ? { ...r, turn: turnOff(f.T.theta, here.g.theta) } : r; };
    for (const k of KINDS) {
      if (k === 'B' && !m) { out.B.push(null); was.B = null; continue; }
      const opts = k === 'B' ? { prior: { pin: { ar: m.ar, map: m.map }, searchM: 1.5 } } : {}, [whole, ms] = timed(() => { try { return shapeFix(ref, walk, opts); } catch { return null; } }), ok = !!whole?.ok;
      const T = { today: ok ? whole : null }, no = {}, extra = {};
      // (which arm goes first takes turns, so that neither pays for the other's start)
      const by = (arm, lengthM) => { if (!ok) return [null, 0]; const [r, t] = timed(() => fixNow(ref, walk, opts, { on: true, arm, lengthM, whole, sure: null })); return [r.last.ok ? r.last : r, t, r.last.ok ? null : plain(r.last.why)]; };
      for (const arm of n++ % 2 ? [...ARMS].reverse() : ARMS) { const [f, t, why] = by(arm, LAST_M); T[arm] = f; out.ms[arm] += t; if (why) no[arm] = why; if (told) for (const M of TOLD_M) extra[`${arm}${M}`] = judge(by(arm, M)[0]); }
      if (ok) out.ms.whole += ms;
      const e = { i, full: walk.stand.length >= KEPT, early: k === 'C' && to < PREV_MIN_M, brk: brk == null ? null : to - brk, no, ...Object.fromEntries(WAYS.map((x) => [x, judge(T[x])])), ...extra };
      // DOES IT SHAKE: one spot of the map, the middle of what the phone saw last where the graph has it, and where in the walk's own frame each placing puts it, now and a twentieth ago; less what the graph has it move
      const h = was[k]; if (h && h.i === i - 1 && here && h.here && e.today.word === 'right' && h.word === 'right') { const spot = place(here.g, here.m[0], here.m[1]), at = (F) => place(invert(F), spot[0], spot[1]), g = at(here.g), g0 = at(h.here.g); e.shake = Object.fromEntries(WAYS.map((x) => { const p = at(T[x].T), q = at(h.T[x].T); return [x, Math.hypot(p[0] - q[0] - g[0] + g0[0], p[1] - q[1] - g[1] + g0[1])]; })); }
      was[k] = { i, here, word: e.today.word, T }; ans[k] = T; out[k].push(e);
    }
    // WHAT THE PAGE WOULD SHOW (told): two alike in a row, asked of the whole walk's placing as today, and until the next the one before stands. With no corner yet it asks as C does, from 60 m on
    for (const k of KINDS) {
      const T = k === 'B' && ans.B ? ans.B : to >= PREV_MIN_M ? ans.C : null; if (T) { const c = T.today ? { T: T.today.T, odo: to } : null, p = w.at?.(to) || here?.m || [0, 0]; if (c && cand[k] && to - cand[k].odo >= SOON_M && sameFix(cand[k].T, c.T, p)) shown[k] = T; cand[k] = c; }
      out.page[k].push(WAYS.map((x) => judge(shown[k]?.[x]).word));
    }
  }
  return out;
}
const NAMES = { B: 'B. THE WHOLE WALK SO FAR, held by its last corner', C: 'C. THE WHOLE WALK SO FAR, no corner' }, SAY = { today: 'as today', a: 'a, the last 60 m within 1.5 m and 2 degrees', b: 'b, the last 60 m within 3 m and 4 degrees' };
const words = (l) => { const t = tally(l); return { ...t, wrong: t.height + t.elsewhere }; }, inPlace = (x) => x?.flat != null && x.word !== 'elsewhere', q2 = (v) => [0.5, 0.8].map((q) => cutAt(v, q)), f1 = (v) => (v == null ? '-' : v.toFixed(1));
/** Of a lot: { walks: { id: ask's } } -> the lines, and what the rule reads of it */
export function table(R) {
  const L = [], all = Object.entries(R.walks), of = (k) => all.flatMap(([, o]) => o[k].filter(Boolean)), sum = { arm: {}, ms: { whole: 0 } };
  for (const k of KINDS) {
    const E = of(k); sum[k] = Object.fromEntries(WAYS.map((w) => [w, words(E.map((e) => e[w]))])); L.push(`${NAMES[k]} (${E.length} asked):`);
    for (const w of WAYS) { const t = sum[k][w]; L.push(`    ${SAY[w]}: ${t.right} RIGHT; ${t.height} in place and wrong in HEIGHT; ${t.elsewhere} over 3 ft off; ${t.none} no fix; ${t.unsaid} where the graph does not say.`); }
  }
  const both = [...of('B'), ...of('C')]; sum.ms.whole = all.reduce((s, [, o]) => s + o.ms.whole, 0); sum.fixes = both.filter((e) => e.today.word !== 'none' && (e.today.flat != null || e.no)).length;
  for (const a of ARMS) {
    const P = both.filter((e) => inPlace(e.today) && inPlace(e[a])), S = both.filter((e) => e.shake), pair = (f) => ['today', a].map((w) => q2(P.map((e) => f(e[w])))), s = sum.arm[a] = { n: P.length, flat: pair((x) => x.flat * IN), high: pair((x) => Math.abs(x.high) * IN), turn: pair((x) => x.turn), shakes: S.length, shake: ['today', a].map((w) => q2(S.map((e) => e.shake[w] * IN))), ms: all.reduce((t, [, o]) => t + o.ms[a], 0) };
    const two = ([x, y], u) => `${x.map(f1).join(' / ')} -> ${y.map(f1).join(' / ')} ${u}`; L.push(`${a.toUpperCase()} AGAINST TODAY, B and C together (50 / 80 in 100): of the ${P.length} both have in place, off on the level ${two(s.flat, 'in')}, in height ${two(s.high, 'in')}, in the phone's facing ${two(s.turn, 'degrees')}. One spot of the map between two asks (${S.length}) moves ${two(s.shake, 'in')}. Its time: ${(100 * s.ms / Math.max(1e-9, sum.ms.whole)).toFixed(0)}% of the whole match's.`);
  }
  // ------------------------------------------------ told, in no word
  const T = []; for (const a of ARMS) { const no = both.map((e) => e.no[a]).filter(Boolean), why = {}; for (const x of no) why[x] = (why[x] || 0) + 1; T.push(`  ${a}: the last stretch was refused ${no.length} times${no.length ? ` (${Object.entries(why).sort((x, y) => y[1] - x[1]).map(([x, c]) => `${c}: ${x}`).join('; ')})` : ''}.`); }
  if (both.some((e) => e.a30)) for (const M of TOLD_M) T.push(`  the last ${M} m instead (B and C together, right / wrong): ${ARMS.map((a) => { const t = words(both.map((e) => e[`${a}${M}`]).filter(Boolean)); return `${a} ${t.right} / ${t.wrong}`; }).join(', ')}; 60 m: ${ARMS.map((a) => `${a} ${sum.B[a].right + sum.C[a].right} / ${sum.B[a].wrong + sum.C[a].wrong}`).join(', ')}; today ${sum.B.today.right + sum.C.today.right} / ${sum.B.today.wrong + sum.C.today.wrong}.`);
  { const n = both.filter((e) => e.full).length; if (n) T.push(`  the page's store was full (40,000 standing points, no new place taken in) at ${n} of the ${both.length}.`); }
  { const E = both.filter((e) => e.early); if (E.length) T.push(`  asked with no corner before 200 ft walked, as the rows count them and the phone never does, ${E.length}: ${WAYS.map((w) => { const t = words(E.map((e) => e[w])); return `${w} ${t.right} right, ${t.wrong} wrong`; }).join('; ')}.`); }
  for (const k of KINDS) { const g = all.flatMap(([, o]) => o.page[k]); T.push(`  what the page would show, two alike in a row, ${k === 'B' ? 'with its corners' : 'with no corner'} (${g.length} moments): ${WAYS.map((w, j) => { const t = words(g.map((x) => ({ word: x[j] }))); return `${w} ${t.right} right, ${t.wrong} wrong, ${t.none} nothing`; }).join('; ')}.`); }
  const bad = all.flatMap(([id, o]) => KINDS.flatMap((k) => o[k].filter((e) => e && /height|elsewhere/.test(e.today.word)).map((e) => ({ id, k, e })))), ft = (x) => (x.flat == null ? 'none' : `${(x.flat * FT).toFixed(1)} ft off and ${Math.abs(x.high * FT).toFixed(1)} ${x.high < 0 ? 'under' : 'over'}`);
  T.push(`  today's wrong ones, ${bad.length}:${bad.length ? '' : ' none.'}`); for (const { id, k, e } of bad) T.push(`    ${id} ${k} at ${e.i} of ${PARTS}: ${ft(e.today)}; a ${ft(e.a)}; b ${ft(e.b)}; ${e.brk == null ? 'no break of the tracking before it' : `the last break of the tracking ${(e.brk * FT).toFixed(0)} ft before`}.`);
  return { lines: [...L, 'TOLD, IN NO WORD:', ...T], sum };
}
/** THE RULE of 6.95 (4), of the two lots' sums. The arm is the second lot's to choose; the first has no say in it */
export function ruled(second, first) {
  const lots = [[second, 'second lot'], [first, 'first lot']], tot = (s, w, n) => s.B[w][n] + s.C[w][n], [ra, rb] = ARMS.map((w) => tot(second, w, 'right')), [wa, wb] = ARMS.map((w) => tot(second, w, 'wrong')), arm = rb > ra || (rb === ra && wb < wa) ? 'b' : 'a', why = [], no = (c, s) => { if (c) why.push(s); };
  for (const [s, n] of lots) for (const k of KINDS) { const t = s[k].today, x = s[k][arm]; no(!t.of, `row 1, ${n}, ${k}: nothing was asked`); no(x.right < t.right, `row 1, ${n}, ${k}: fewer right (${t.right} -> ${x.right})`); no(x.wrong > t.wrong, `row 1, ${n}, ${k}: more wrong (${t.wrong} -> ${x.wrong})`); }
  const more = lots.reduce((g, [s]) => g + tot(s, arm, 'right') - tot(s, 'today', 'right'), 0), near = lots.every(([s]) => { const x = s.arm[arm], [t, y] = x.flat; return x.n > 0 && t[1] - y[1] >= NEARER_IN && y[0] <= t[0]; });
  no(more < GAIN && !near, `row 2: ${more} more right of ${GAIN}, and not ${NEARER_IN} in nearer on each lot (at 80 in 100 ${lots.map(([s]) => s.arm[arm].flat.map((v) => f1(v[1])).join(' -> ')).join(', ')} in; in the middle ${lots.map(([s]) => s.arm[arm].flat.map((v) => f1(v[0])).join(' -> ')).join(', ')})`);
  for (const [s, n] of lots) {
    const x = s.arm[arm]; no(!x.n || x.turn[1][1] - x.turn[0][1] > TURN_DEG, `row 3, ${n}: ${x.n ? `the facing ${x.turn.map((v) => f1(v[1])).join(' -> ')} degrees at 80 in 100` : 'nothing both have in place'}`);
    no(!x.shakes || x.shake[1][1] - x.shake[0][1] > SHAKE_IN, `row 4, ${n}: ${x.shakes ? `a spot moves ${x.shake.map((v) => f1(v[1])).join(' -> ')} in at 80 in 100` : 'no two asks one after another right today'}`);
    no(!(s.ms.whole > 0) || x.ms > TIME * s.ms.whole, `row 5, ${n}: ${s.ms.whole > 0 ? `${(100 * x.ms / s.ms.whole).toFixed(0)}% of the whole match's time` : 'no time told'}`);
  }
  return { arm, go: !why.length, why };
}
/** Why the two kept answers may not be read together, or null */
export function voided(K) {
  if (K.length !== 2 || K.some((k) => k?.rule !== '6.95' || !k.walks)) return 'one of the two is not a run of this rule'; if (!K[0].code || K[0].code !== K[1].code) return 'they were not made by the same code';
  const [SECOND, FIRST] = Object.values(RUNS).map((l) => new Set(l)), ids = K.map((k) => Object.keys(k.walks));      // (of RUNS the first is asked by the first lot, of the second lot's walks)
  if (ids[0].some((i) => FIRST.has(i)) || ids[1].some((i) => SECOND.has(i)) || ids[0].some((i) => ids[1].includes(i))) return 'the second lot\'s run first, then the first lot\'s'; if (K.some((k, i) => k.on !== ON[i])) return `the rule is of the graphs ${ON.join(' and ')}, not of ${K.map((k) => k.on || 'one not named').join(' and ')}`;
  const n = K.findIndex((k) => !k.of || Object.keys(k.walks).length !== k.of); return n < 0 ? null : `the ${n ? 'first' : 'second'} lot's run has ${ids[n].length} walks answered of ${K[n].of ?? 'a number not said'} laid`;
}
/** A MADE-UP YARD, 28 by 17 m with a house, fences and shrubs, and walks round it. slope: how far the ground falls a metre to the east; how(o): the phone's own frame on the map after o metres, { theta, tx, ty, up }: a walk that
 *  drifts, one that jumps. The graph has each where it is */
export function madeUp({ slope = 0, seed = 7 } = {}) {
  let s = seed; const rnd = () => ((s = (s * 16807) % 2147483647) / 2147483647), hill = (x) => -slope * x, yard = []; const wall = (x0, y0, x1, y1, h) => { const l = Math.hypot(x1 - x0, y1 - y0); for (let d = 0; d < l; d += 0.15) for (let z = 0.35; z < h; z += 0.25) { const x = x0 + (x1 - x0) * d / l; yard.push([x, y0 + (y1 - y0) * d / l, hill(x) + z]); } };
  wall(9, 6, 19, 6, 3.4); wall(19, 6, 19, 11, 3.4); wall(19, 11, 12, 11, 3.4); wall(12, 11, 12, 13, 3.4); wall(12, 13, 9, 13, 3.4); wall(9, 13, 9, 6, 3.4); wall(0, 0, 28, 0, 1.8); wall(28, 0, 28, 10, 1.4); wall(0, 17, 13, 17, 1.8);
  for (let i = 0; i < 26; i++) { const x = rnd() * 27, y = rnd() * 16, h = 0.5 + rnd() * 2, w = 0.4 + rnd() * 0.8; if (x > 7 && x < 20 && y > 4 && y < 14) continue; for (let k = 0; k < 150; k++) { const a = x + rnd() * w; yard.push([a, y + rnd() * w, hill(a) + 0.3 + rnd() * h]); } }
  const M = { theta: 0.4, tx: 7, ty: -4, up: 3 }, path = (o) => { const a = o / 9.4 + 0.3; return [14 + 11.5 * Math.cos(a), 8.5 + 6.6 * Math.sin(a)]; };
  /** walked: metres; breaks: where the tracking broke; corner: metres walked when the house's corner was marked */
  const walk = (walked, how = () => ({}), { breaks = [], corner = 12, each = 60 } = {}) => {
    const at = (o) => { const d = how(o); return { theta: M.theta + (d.theta || 0), tx: M.tx + (d.tx || 0), ty: M.ty + (d.ty || 0), s: 1, up: M.up + (d.up || 0) }; }, own = (p, o) => { const T = at(o), [u, v] = place(invert(T), p[0], p[1]); return [u, v, p[2] - T.up, o]; }, stand = [], ground = [], windows = [], see = (p, c) => Math.hypot(p[0] - c[0], p[1] - c[1]) < 7;
    for (let o = 0; o <= walked; o += 0.5) { const c = path(o); for (let k = 0; k < each; k++) { const p = yard[Math.floor(rnd() * yard.length)]; if (see(p, c)) stand.push(own([p[0] + 0.05 * rnd(), p[1] + 0.05 * rnd(), p[2] + 0.05 * rnd()], o)); } for (let k = 0; k < each / 3; k++) { const x = c[0] + 9 * rnd() - 4.5, y = c[1] + 9 * rnd() - 4.5; ground.push(own([x, y, hill(x) + 0.04 * rnd()], o)); } }
    for (let c = 1; c <= walked + 2; c += 2) { const { up, ...T } = at(c); windows.push({ c, M: T, up, sd: 0.02 }); } const mark = { id: 1, kind: 'ref', ar: own([9, 6, 0], corner).slice(0, 2), map: [9, 6], odo: corner };
    return { pts: { stand, ground }, windows, marks: [mark], all: [mark], breaks, at: (o) => own([...path(o), 0], o).slice(0, 2) };
  };
  // the others' shape: two walks where they lie, a third of a metre of nothing between them
  const flat = (l) => Float32Array.from(l.flat()), g = []; for (let i = 0; i < 9000; i++) { const x = 28 * rnd(), y = 17 * rnd(); g.push([x, y, hill(x) + 0.04 * rnd()]); }
  return { ref: { stand: flat(yard), ground: flat(g), at: 1, P: { theta: 0, tx: 0, ty: 0 }, phone: null }, walk };
}
const sway = (k) => (o) => ({ tx: k * 0.009 * o, ty: -k * 0.004 * o, theta: k * 0.0001 * o }), leap = (at, m) => (o) => (o < at ? {} : { tx: m, ty: 0.4 * m, theta: 0.02 });
export const MADE = { steady: [{}, () => ({}), {}, [10, 15, 20]], drifts: [{}, sway(1.6), {}, [8, 13, 14, 19, 20]], jumps: [{}, leap(130, 1.1), { breaks: [130] }, [11, 13, 14, 16, 17, 20]], 'on a slope, steady': [{ slope: 0.15 }, () => ({}), {}, [13, 14, 20]], 'on a slope, drifts': [{ slope: 0.15 }, sway(1.2), {}, [13, 14, 19, 20]] };
function selftest() {
  const T = (c, m) => { if (!c) { console.log(`FAILED: ${m}`); process.exit(1); } }, was = [process.env.TUNE_NEW, process.env.TUNE_OLD];
  for (const [name, [y, how, o, asks]] of Object.entries(MADE)) {
    const Y = madeUp(y), r = ask(Y.walk(230, how, o), Y.ref, { asks, told: name === 'jumps' }), { sum } = table({ walks: { x: r } }), n = (w, k) => sum.B[w][k] + sum.C[w][k], A = sum.arm;
    console.log(`  a walk that is made up, ${name}: right as today ${n('today', 'right')}, a ${n('a', 'right')}, b ${n('b', 'right')} of ${sum.B.today.of + sum.C.today.of}; wrong ${WAYS.map((w) => n(w, 'wrong')).join(', ')}; at 80 in 100 ${f1(A.a.flat[0][1])} in as today, a ${f1(A.a.flat[1][1])}, b ${f1(A.b.flat[1][1])}; the facing ${f1(A.a.turn[0][1])}, ${f1(A.a.turn[1][1])}, ${f1(A.b.turn[1][1])} degrees; a spot moves ${f1(A.a.shake[0][1])}, ${f1(A.a.shake[1][1])}, ${f1(A.b.shake[1][1])} in; time ${ARMS.map((a) => `${(100 * A[a].ms / sum.ms.whole).toFixed(0)}%`).join(', ')}`);
    for (const a of ARMS) { T(n(a, 'right') >= n('today', 'right') && n(a, 'wrong') <= n('today', 'wrong'), `${name}, ${a}: no fewer right, no more wrong`); if (/drifts/.test(name)) T(n(a, 'right') > n('today', 'right') || A[a].flat[0][1] - A[a].flat[1][1] > 2, `${name}, ${a}: more right, or nearer`); }
  }
  T(process.env.TUNE_NEW === was[0] && process.env.TUNE_OLD === was[1], 'the words are left alone'); rules(T); console.log('last-stretch: ok');
}
/** The rule at its bars and past them, and what voids it */
export function rules(T) {
  const w = (right, wrong = 1) => ({ right, wrong, height: 0, elsewhere: wrong, none: 0, unsaid: 0, of: 50 }), arm = (o = {}) => ({ n: 30, flat: [[8, 12], [8, 10]], turn: [[1, 2], [1, 2.5]], shakes: 20, shake: [[2, 4], [2, 6]], ms: 25, ...o }), lot = (o = {}) => ({ B: { today: w(30), a: w(30), b: w(30) }, C: { today: w(30), a: w(30), b: w(30) }, arm: { a: arm(), b: arm() }, ms: { whole: 100 }, ...o }), same = { flat: [[8, 12], [8, 12]] };
  T(ruled(lot(), lot()).go && ruled(lot(), lot()).arm === 'a', `at every bar it passes, and a goes when they are even: ${ruled(lot(), lot()).why}`);
  const some = (n) => lot({ B: { today: w(30), a: w(30 + n), b: w(30) }, arm: { a: arm(same), b: arm(same) } }); T(ruled(some(5), some(5)).go, 'ten more right over both is a gain by itself'); T(!ruled(some(5), some(4)).go, 'nine are not');
  for (const [k, bad] of [['fewer right', lot({ C: { today: w(30), a: w(29), b: w(29) } })], ['more wrong', lot({ B: { today: w(30), a: w(30, 2), b: w(30, 2) } })], ['not nearer', lot({ arm: { a: arm({ flat: [[8, 12], [8, 10.1]] }), b: arm() } })], ['farther in the middle', lot({ arm: { a: arm({ flat: [[8, 12], [8.1, 10]] }), b: arm() } })], ['the facing', lot({ arm: { a: arm({ turn: [[1, 2], [1, 2.51]] }), b: arm() } })], ['it shakes', lot({ arm: { a: arm({ shake: [[2, 4], [2, 6.1]] }), b: arm() } })], ['time', lot({ arm: { a: arm({ ms: 25.1 }), b: arm() } })], ['nothing in place', lot({ arm: { a: arm({ n: 0 }), b: arm() } })], ['no two asks', lot({ arm: { a: arm({ shakes: 0 }), b: arm() } })], ['nothing asked', lot({ B: { today: { ...w(0, 0), of: 0 }, a: w(0, 0), b: w(0, 0) } })]]) for (const r of [ruled(bad, lot()), ruled(lot(), bad)]) T(!r.go, `the rule says no on either lot: ${k}`);
  const bee = (r, x) => lot({ B: { today: w(30), a: w(30), b: w(r, x) } }); T(ruled(bee(31, 1), lot()).arm === 'b' && ruled(bee(30, 0), lot()).arm === 'b' && ruled(bee(30, 1), lot()).arm === 'a' && ruled(bee(29, 0), lot()).arm === 'a' && ruled(lot(), bee(40, 0)).arm === 'a', 'the arm: more right, then fewer wrong, then a; the first lot has no say');
  const [S, F] = Object.values(RUNS), k = (ids, on, o = {}) => ({ rule: '6.95', code: 'x', on, of: ids.length, walks: Object.fromEntries(ids.map((i) => [i, {}])), ...o }), s = k(S.slice(0, 3), ON[0]), f = k(F.slice(0, 3), ON[1]); T(voided([s, f]) === null, `not void: ${voided([s, f])}`);
  for (const [m, l] of [['another rule', [{ ...s, rule: '6.93' }, f]], ['other code', [s, { ...f, code: 'y' }]], ['no code', [{ ...s, code: null }, { ...f, code: null }]], ['the other order', [f, s]], ['the same twice', [s, s]], ['another graph', [{ ...s, on: 'lv9' }, f]], ['a walk missing', [s, { ...f, of: 4 }]], ['one alone', [s]], ['no walks', [{ ...s, walks: {}, of: 0 }, f]]]) T(voided(l), `VOID: ${m}`);
}
const codeSum = () => { const h = createHash('sha1'); for (const f of ['./last-stretch.mjs', './near-height.mjs', './reference-laid.mjs', './twin-onref.mjs', './reference-build.mjs', '../lib/align.js', '../lib/hold.js', '../lib/refkeep.js', '../lib/walkref.js']) h.update(readFileSync(new URL(f, import.meta.url))); return h.digest('hex').slice(0, 12); };
async function main(a) {
  if (a[0] === '--selftest') return selftest();
  if (a[0] === '--read') {
    const K = a.slice(1).map((f) => JSON.parse(readFileSync(f, 'utf8'))), v = voided(K); if (v) throw new Error(`VOID: ${v}`);
    const S = K.map((k, i) => { console.log(`THE ${i ? 'FIRST' : 'SECOND'} LOT, on ${k.on}, ${k.of} walks:`); const t = table(k); for (const l of t.lines) console.log(`  ${l}`); return t.sum; }), r = ruled(...S);
    console.log(`6.95 (THE SECOND LOT, THEN THE FIRST), arm ${r.arm}, as the second lot chose: ${r.go ? 'PASSES EVERY ROW' : `DOES NOT PASS: ${r.why.join('; ')}`}.`); return;
  }
  const dirs = []; let on = null; for (let i = 0; i < a.length; i++) if (a[i] === '--on') on = a[++i]; else dirs.push(a[i]);
  const out = dirs.shift(), t0 = Date.now(), R = { rule: '6.95', code: codeSum(), on, of: 0, passed: {}, walks: {} }; if (dirs.length < 3) throw new Error('three laid walks or more'); if (new Set(dirs.map(idOf)).size < dirs.length) throw new Error('VOID: a walk named twice would vouch for itself');
  const got = {}; await crew({ dirs }, dirs.map((d) => ({ d })), (j, v) => {
    const s = `${((Date.now() - t0) / 1000).toFixed(0)} s`; if (v.why) { R.passed[v.id] = v.why; console.log(`  ${v.id}: ${v.why}.`); return; } got[v.id] = v.o; const t = table({ walks: { x: v.o } }).sum;
    console.log(`  ${v.id} on the shape of ${v.others} others: ${KINDS.map((k) => `${k === 'B' ? 'with a corner' : 'with none'} right ${WAYS.map((w) => t[k][w].right).join(', ')} of ${t[k].today.of} (today, a, b), wrong ${WAYS.map((w) => t[k][w].wrong).join(', ')}`).join('; ')}. ${s}`);
  }, fileURLToPath(import.meta.url));
  // (in the order they were named, whoever was done first)
  for (const i of dirs.map(idOf)) if (got[i]) R.walks[i] = got[i]; R.of = dirs.length - Object.keys(R.passed).length; if (!Object.keys(R.walks).length) throw new Error('VOID: no walk could be asked');
  writeFileSync(out, JSON.stringify(R)); for (const l of table(R).lines) console.log(l);
}
/** One walk's answer, in a process that has all of them read: { id, others, o } or { id, why } */
let Z = null;
function one({ dirs }, j) {
  Z ||= dirs.map((d) => ({ ...laidWalk(d), dir: d, id: idOf(d), windows: JSON.parse(readFileSync(`${d}/onref.json`, 'utf8')).windows, all: marksIn(d) }));
  const k = Z.findIndex((w) => w.dir === j.d), w = Z[k], id = w.id, others = Z.filter((x) => /together/.test(x.by || '') && !x.held && x !== w); if (!/together/.test(w.by || '')) return { id, why: 'not laid with the others by the graph: passed over' }; if (others.length < 2) return { id, why: 'under two others to ask it of: passed over' };
  const recs = trackRecs(w.dir), at = (o) => { let r = null; for (const x of recs) { if (x[1] > o) break; if ((x[5] ?? 0) < 2) r = x; } return r ? [r[2], -r[4]] : null; };
  return { id, others: others.length, o: ask({ ...w, breaks: trackBreaks(recs), at }, refOfLaid(others), { turn: k }) };
}
if (process.argv[1] && import.meta.url === pathToFileURL(process.argv[1]).href) if (process.argv[2] === '--crew') worker(one); else main(process.argv.slice(2)).catch((e) => { console.log(`last-stretch: ${e.message}`); process.exit(1); });
