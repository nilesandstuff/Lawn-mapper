/**
 * THE HEIGHT A PLACE IS TRIED AT, AS IT WAS AND BY THE GROUND THERE: which finds the walks where they lie? (core session, 2026-12-29; the rule, written before any run:
 * docs/TWIN-TUNING.md 6.93; the switch: scan/lib/walkref.js NEAR_HEIGHT, word nearheight.) READ ONLY: nothing is placed or kept.
 *
 *   node scan/tools/near-height.mjs <out.json> <raw-<walk> folder, each with the graph's onref.json>... [--far <raw folder of another lot's walk>...] [--on <the graph's name>]
 *   node scan/tools/near-height.mjs --selftest | --read <the second lot's out.json> <the first lot's>
 *
 * Each laid walk is taken out and matched to the shape of the OTHERS, both ways:
 *   A. a stretch at a time, held by its corners (refkeep.js placeOnShape as the map's update calls it);      B. the whole walk so far, at every tenth of it, held by its last corner
 *      as the phone does;      C. the same with no corner at all;      D. walks of ANOTHER lot, whole and at each quarter, no corner: any fix given is a wrong one.
 *   E. (told, in no word) A again with every corner 20 ft off.
 * RIGHT: within 3 ft on the level AND 1.5 ft in height of where the graph has it. Judged only where the graph says how sure it is (a part it left where it was judges nothing).
 * HOW IT DIFFERS FROM WHAT IS LIVE, the same for both ways: the reference is of the laid walks alone, at the graph's places (the phone's is filled out from the one before it, and lies by its own P); a fix is judged by
 * itself (the phone waits for two alike in a row, asks every 15 s and not at tenths, and with no corner not under 200 ft and held loosely by GPS where it has it); S4 weighs its stretches against each other afterwards
 * and does not cut a walk's start. In B the corner is the last one marked, good or bad, as on the phone; in A only corners that agree hold, and a walk with none is not asked, as S4 leaves it.
 * A WALK A PROCESS, four at once: a whole fix on a lot of 130 by 90 m takes some 17 s, 40 a walk. The time told is each process's own work (cpu), and which way goes first takes turns, so that neither pays for the other's start.
 * Walk ids, counts, feet, inches and seconds only.
 */
import { fork } from 'node:child_process';
import { createHash } from 'node:crypto';
import { readFileSync, writeFileSync } from 'node:fs';
import { availableParallelism } from 'node:os';
import { fileURLToPath, pathToFileURL } from 'node:url';
import { place, shapeFix } from '../lib/walkref.js';
import { placeOnShape } from '../lib/refkeep.js';
import { nearestOf } from './twin-onref.mjs';
import { laidWalk, refOfLaid } from './reference-laid.mjs';
import { pointsOf, RUNS } from './shape-witness.mjs';

const IN = 39.37, FLAT_M = 0.914, HIGH_M = 0.457, WAYS = ['as it was', 'by the ground there'], md = (v) => (v.length ? [...v].sort((a, b) => a - b)[v.length >> 1] : null);
export const cutAt = (v, q) => (v.length ? [...v].sort((a, b) => a - b)[Math.min(v.length - 1, Math.floor(q * v.length))] : null);
export const most = (l) => { let m = 0; for (const p of l) if ((p[3] || 0) > m) m = p[3]; return m; };      // (not a spread: a walk of 144,550 standing points ran out of stack)
/** One question both ways, `first` the way that goes first; the way as it was stays so when NEAR_HEIGHT is on. -> [as it was, by the ground there]; ms: each way's own time is added to it */
const both = (first, f, ms = null) => {
  const out = [], { TUNE_NEW: n, TUNE_OLD: o } = process.env, set = (k, v) => { if (v == null) delete process.env[k]; else process.env[k] = v; };
  try { for (const way of [first, 1 - first]) { set('TUNE_NEW', way ? 'nearheight' : null); set('TUNE_OLD', way ? null : 'nearheight'); const t = process.cpuUsage(); out[way] = f(way); const u = process.cpuUsage(t); if (ms) ms[way] += (u.user + u.system) / 1000; } } finally { set('TUNE_NEW', n); set('TUNE_OLD', o); }
  return out;
};
/** Where the graph has the middle of these points: { m: the middle in the walk's own frame, g: its placing }, or null where it does not say (nothing there, left where it was, or no height given) */
export function middleOf(part, G) { const l = part.stand.length ? part.stand : part.ground; if (!l.length) return null; const g = G(md(l.map((p) => p[3] || 0))); return !g || g.loose || g.up == null ? null : { m: [0, 1, 2].map((k) => md(l.map((p) => p[k]))), g }; }
/** How far a fit has the middle of these points from where the graph has it: { flat, high } in m (high: over it), or null where the graph does not say */
export function offOf(part, T, tz, G) {
  const w = middleOf(part, G); if (!w || !T) return null; const { m, g } = w, a = place(T, m[0], m[1]), b = place(g, m[0], m[1]);      // (a fit's tz is on the walk's own heights; the graph's on them stretched, as laidWalk puts them)
  return { flat: Math.hypot(a[0] - b[0], a[1] - b[1]), high: m[2] + tz - (m[2] * (g.s ?? 1) + g.up) };
}
const word = (o) => (o.flat > FLAT_M ? 'elsewhere' : Math.abs(o.high) > HIGH_M ? 'height' : 'right');
/** Where the graph does not say, that is the word whether a fix came or not */
export const say = (part, T, tz, G) => { const o = offOf(part, T, tz || 0, G); return o ? { word: word(o), ...o } : { word: middleOf(part, G) ? 'none' : 'unsaid' }; };
/** The walk up to `to` metres as the phone would match it: its points (40,000 of a kind at the most), the last 30 m of them, and the last corner marked by then */
export function soFar(w, to) {
  const upto = (l) => { const v = l.filter((p) => (p[3] || 0) <= to), k = Math.max(1, Math.ceil(v.length / 40000)); return v.filter((_, j) => j % k === 0); }, S = upto(w.pts.stand), Q = upto(w.pts.ground), late = (p) => (p[3] || 0) > to - 30;
  return { S, Q, last: { stand: S.filter(late), ground: Q.filter(late) }, m: (w.all || w.marks).filter((x) => x.kind === 'ref' && x.ar && x.map && x.odo <= to).at(-1) };
}
/** One walk against the others' shape, both ways -> { A, B, C: [each asked, as it was; the same by the ground there], ms }. w.marks: its corners that agree (S4's); w.all: all it marked (the phone's) */
export function ask(w, ref, { tenths = [1, 2, 3, 4, 5, 6, 7, 8, 9, 10], turn = 0 } = {}) {
  const G = nearestOf(w.windows, null), out = { A: [[], []], B: [[], []], C: [[], []], ms: [0, 0] }, end = most(w.pts.stand), put = (k, r) => r.forEach((x, way) => out[k][way].push(x)); let n = turn; const next = () => n++ % 2;
  if (w.marks.length) both(next(), () => placeOnShape(ref, w.pts, w.marks, []).windows, out.ms).forEach((l, way) => { out.A[way] = l.map((x) => say(x.part, x.T, x.f.tz, G)); });
  // (E, told in no word: the same stretches held by corners WRONGLY marked, 20 ft off: a stretch taken there is a wrong one; its time is not counted)
  if (w.marks.length) out.E = both(next(), () => placeOnShape(ref, w.pts, w.marks.map((m) => ({ ...m, map: [m.map[0] + 4.31, m.map[1] + 4.31] })), []).windows, [0, 0]).map((l) => ({ of: l.length, n: l.filter((x) => x.T).length }));
  for (const i of tenths) {
    const { S, Q, last, m } = soFar(w, (i / 10) * end), fix = (o) => both(next(), () => { try { return shapeFix(ref, { stand: S, ground: Q }, o); } catch { return null; } }, out.ms).map((f) => say(last, f?.ok ? f.T : null, f?.tz, G));
    if (m) put('B', fix({ prior: { pin: { ar: m.ar, map: m.map }, searchM: 1.5 } })); put('C', fix({}));
  }
  return out;
}
export function askFar(pts, ref) {
  const end = most(pts.stand), n = [0, 0]; let of = 0;
  for (const i of [1, 2, 3, 4]) { const f = (l) => l.filter((p) => (p[3] || 0) <= (i / 4) * end), P = { stand: f(pts.stand), ground: f(pts.ground) }; of++; both(i % 2, () => { try { return shapeFix(ref, P, {}).ok; } catch { return false; } }).forEach((ok, way) => { if (ok) n[way]++; }); } return { of, n };
}
export const tally = (l) => { const n = { right: 0, height: 0, elsewhere: 0, unsaid: 0, none: 0, of: l.length }; for (const x of l) n[x.word]++; return n; };
const NAMES = { A: 'A. A STRETCH AT A TIME, held by its corners', B: 'B. THE WHOLE WALK SO FAR, held by its last corner', C: 'C. THE WHOLE WALK SO FAR, no corner' };
/** Of a lot: { walks: { id: ask's }, far: { id: askFar's } } -> the lines and what the rule reads */
export function table(R) {
  const L = [], sum = {}, all = Object.values(R.walks);
  for (const k of ['A', 'B', 'C']) {
    const T = [0, 1].map((w) => tally(all.flatMap((o) => o[k][w]))), pairs = all.flatMap((o) => o[k][0].map((x, i) => [x, o[k][1][i]]).filter(([x, y]) => x.flat != null && y.flat != null && x.word !== 'elsewhere' && y.word !== 'elsewhere')), f = [0, 1].map((w) => [0.5, 0.8].map((q) => cutAt(pairs.map((x) => x[w].flat * IN), q)));
    sum[k] = { ...Object.fromEntries(['right', 'height', 'elsewhere', 'unsaid', 'none'].map((n) => [n, T.map((t) => t[n])])), wrong: T.map((t) => t.height + t.elsewhere), flatIn: f, both: pairs.length, of: T[0].of };
    L.push(`${NAMES[k]} (${T[0].of} asked):`); for (const w of [0, 1]) L.push(`    ${WAYS[w]}: ${T[w].right} RIGHT; ${T[w].height} in place and wrong in HEIGHT; ${T[w].elsewhere} over 3 ft off; ${T[w].none} no fix; ${T[w].unsaid} where the graph does not say.${pairs.length ? ` Of the ${pairs.length} both have in place, ${f[w].map((v) => v.toFixed(1)).join(' / ')} in off on the level (50 / 80%).` : ''}`);
  }
  const F = Object.values(R.far || {}), far = [0, 1].map((w) => F.reduce((a, x) => a + x.n[w], 0)), of = F.reduce((a, x) => a + x.of, 0), ms = [0, 1].map((w) => all.reduce((a, x) => a + x.ms[w], 0)); sum.far = { of, n: far }; sum.ms = ms;
  const E = [0, 1].map((w) => all.filter((o) => o.E).reduce((a, o) => ({ of: a.of + o.E[w].of, n: a.n + o.E[w].n }), { of: 0, n: 0 }));
  L.push(`D. WALKS OF ANOTHER LOT, no corner: a fix given ${far[0]} of ${of} times as it was, ${far[1]} by the ground there.`, `E. (told, in no word) A STRETCH AT A TIME, HELD BY CORNERS 20 FT OFF: taken ${E[0].n} of ${E[0].of} as it was, ${E[1].n} by the ground there.`, `TIME: ${(ms[0] / 1000).toFixed(0)} s as it was, ${(ms[1] / 1000).toFixed(0)} s by the ground there.`); return { lines: L, sum };
}
/** THE RULE of 6.93, of the two lots' sums (sloped: the second lot's) */
export function ruled(sloped, other) {
  const why = [], no = (c, s) => { if (c) why.push(s); }, name = [[sloped, 'second lot'], [other, 'first lot']];
  for (const [s, n] of name) {
    for (const k of ['A', 'B', 'C']) { no(s[k].right[1] < s[k].right[0], `${n}, ${k}: fewer right (${s[k].right.join(' -> ')})`); no(s[k].wrong[1] > s[k].wrong[0], `${n}, ${k}: more wrong (${s[k].wrong.join(' -> ')})`); if (s[k].both) { const [a, b] = s[k].flatIn; no(b[0] > a[0] + 0.5 || b[1] > a[1] + 1, `${n}, ${k}: farther off on the level (${a.map((v) => v.toFixed(1)).join(' / ')} -> ${b.map((v) => v.toFixed(1)).join(' / ')} in)`); } }
    no(!s.far.of, `${n}: no walk of another lot was asked`); no(!s.C.of || !s.A.of, `${n}: nothing was asked`); no(s.far.n[1] > s.far.n[0], `${n}: more fixes given to another lot's walks (${s.far.n.join(' -> ')})`); no(s.ms[1] > 1.1 * s.ms[0], `${n}: over a tenth more time`);
  }
  const A = sloped.A; no(A.right[1] - A.right[0] < 0.05 * A.of, `second lot, A: ${A.right.join(' -> ')} right of ${A.of}: under one in twenty more`);      // (of ALL asked, those the graph is silent on too: the stricter reading)
  return { go: !why.length, why };
}
function selftest() {
  let s = 11; const rnd = () => ((s = (s * 16807) % 2147483647) / 2147483647), T = (c, m) => { if (!c) { console.log(`FAILED: ${m}`); process.exit(1); } };
  // HOW FAR OFF IT SAYS A FIT IS: a stretch on a slope, its phone's metres 6% short, the graph's place for it, and fits put a known way off
  { const near = (a, b) => Math.abs(a - b) < 1e-6, g = { theta: 0.7, tx: 12, ty: -5, s: 1.06 }, up = 3.2, part = { stand: Array.from({ length: 41 }, (_, i) => [i, 0.5 * i, -4 - 0.1 * i, i]), ground: [] }, G = nearestOf([{ c: 20, M: g, up, sd: 0.1 }], null), mid = -6 * 1.06 + up + 6, at = (d, h) => offOf(part, { ...g, tx: g.tx + d }, mid + h, G);
    T(near(at(0, 0).flat, 0) && near(at(0, 0).high, 0), 'where the graph has it: nothing off'); T(near(at(0, 0.61).high, 0.61) && near(at(0, -0.61).high, -0.61) && near(at(0, 0.61).flat, 0), '2 ft over is 2 ft over, 2 under 2 under'); T(near(at(1.22, 0).flat, 1.22) && near(at(1.22, 0).high, 0), '4 ft beside is 4 ft beside');
    const w = (d, h) => say(part, { ...g, tx: g.tx + d }, mid + h, G).word; T([w(0.9, 0.45), w(0.9, -0.47), w(0, 0.47), w(0.93, 0), w(0.93, 2), say(part, null, 0, G).word].join() === 'right,height,height,elsewhere,elsewhere,none', 'the words'); 
    for (const [o, m] of [[{ c: 20, M: g, up, sd: null }, 'left where it was'], [{ c: 20, M: g, sd: 0.1 }, 'no height'], [{ c: 90, M: g, up, sd: 0.1 }, 'out of reach']]) T([{ ...g }, null].every((f) => say(part, f, mid, nearestOf([o], null)).word === 'unsaid'), `the graph does not say, whether a fix came or not: ${m}`); T(say({ stand: [], ground: [] }, null, 0, G).word === 'unsaid', 'nothing there'); }
  { const e = (k) => (process.env[k] || ''), was = [e('TUNE_NEW'), e('TUNE_OLD')], q = []; for (const f of [0, 1]) q.push(both(f, (way) => `${way}${e('TUNE_NEW')}/${e('TUNE_OLD')}`).join(' ')); T(q[0] === '0/nearheight 1nearheight/' && q[0] === q[1] && e('TUNE_NEW') === was[0] && e('TUNE_OLD') === was[1], `both ways, whichever goes first: ${q}`); }
  // a hillside 80 m long falling 12 m, posts and hedges on it; the walk goes from its top to its foot. Its own heights are 3 m less, and it lies turned and shifted
  const hill = (x) => -0.15 * x, things = []; for (let i = 0; i < 70; i++) things.push([rnd() * 80, rnd() * 24, 0.4 + rnd() * 2.2, 0.3 + rnd() * 1.4]);
  const yard = (n) => { const st = [], g = []; for (const [x, y, h, w] of things) for (let k = 0; k < n; k++) { const a = x + rnd() * w, b = y + rnd() * 0.5; st.push([a, b, hill(a) + 0.3 + rnd() * h]); } for (let i = 0; i < 14000; i++) { const x = rnd() * 82, y = rnd() * 26; g.push([x, y, hill(x) + rnd() * 0.05]); } return { st, g }; };
  const A = yard(70), c = Math.cos(0.4), z = Math.sin(0.4), own = (p) => { const [e, n] = [p[0] - 7, p[1] + 4]; return [c * e + z * n, -z * e + c * n, p[2] - 3, Math.max(0, p[0])]; }, B = yard(60), w = { pts: { stand: B.st.map(own), ground: B.g.map(own) }, marks: [], windows: [] };
  for (let o = 5; o < 90; o += 5) w.windows.push({ c: o, sd: 0.02, up: 3, M: { theta: 0.4, tx: 7, ty: -4, s: 1 } });
  const flat = (l) => Float32Array.from(l.flat()), ref = { stand: flat(A.st), ground: flat(A.g), at: 1, P: { theta: 0, tx: 0, ty: 0 }, phone: null }; w.marks = [[6, 3], [70, 20]].map(([x, y], i) => ({ id: i, kind: 'ref', ar: own([x, y, 0]).slice(0, 2), map: [x, y], odo: x }));
  const r = ask(w, ref, { tenths: [3] }), t = table({ walks: { one: r }, far: { x: { of: 4, n: [0, 0] } } }).sum;
  T(t.A.right[1] > t.A.right[0] && t.A.right[1] >= 0.8 * r.A[1].length, `on a hillside more stretches are right: ${JSON.stringify(t.A)}`); T(t.C.right[1] >= t.C.right[0] && t.B.right[1] >= t.B.right[0], `and the whole walk no fewer: ${JSON.stringify([t.B, t.C])}`);
  const good = JSON.parse(JSON.stringify(t)); good.ms = [100, 105]; good.A = { ...good.A, right: [10, 20], height: [9, 0], wrong: [9, 0], elsewhere: [0, 0], none: [2, 1], both: 0, of: 100 }; for (const k of ['B', 'C']) good[k] = { ...good[k], right: [5, 5], wrong: [1, 1], both: 0, of: 10 };
  T(ruled({ ...good, A: { ...good.A, right: [10, 15], both: 9, flatIn: [[3, 5], [3.5, 6]] } }, { ...good, A: { ...good.A, right: [10, 10] } }).go, 'at the bars it passes, and the first lot need gain nothing'); T(ruled(good, good).go, `the rule says go: ${ruled(good, good).why}`); for (const [k, v] of [['A', { right: [10, 9] }], ['A', { right: [10, 14] }], ['A', { of: 0 }], ['C', { both: 9, flatIn: [[3, 5], [3.6, 5]] }], ['C', { both: 9, flatIn: [[3, 5], [3, 6.1]] }], ['B', { wrong: [1, 2] }], ['far', { of: 4, n: [0, 1] }], ['far', { of: 0, n: [0, 0] }]]) T(!ruled({ ...good, [k]: { ...good[k], ...v } }, good).go, `the rule says no: ${k}`); T(!ruled({ ...good, ms: [100, 130] }, good).go, 'time'); T(!ruled({ ...good, A: { ...good.A, right: [10, 10] } }, good).go, 'no gain is no go');
  console.log(`near-height: ok (a made-up hillside, a stretch at a time: ${t.A.right.join(' -> ')} of ${r.A[0].length} right; the whole walk so far, no corner: ${t.C.right.join(' -> ')} of ${r.C[0].length})`);
}
async function main(a) {
  if (a[0] === '--selftest') return selftest();
  if (a[0] === '--read' && a.length === 3) {
    const K = a.slice(1).map((f) => JSON.parse(readFileSync(f, 'utf8'))), [SECOND, FIRST] = Object.values(RUNS).map((l) => new Set(l)), ids = K.map((k) => Object.keys(k.walks));      // (of RUNS the first is asked by the first lot, of the second lot's walks)
    if (K.some((k) => k.rule !== '6.93') || K[0].code !== K[1].code) throw new Error('VOID: one of the two is not a run of this rule, or they were not made by the same code'); if (ids[0].some((i) => FIRST.has(i)) || ids[1].some((i) => SECOND.has(i))) throw new Error('VOID: the second lot\'s run first, then the first lot\'s');
    const S = K.map((k, i) => { console.log(`THE ${i ? 'FIRST' : 'SECOND'} LOT, on ${k.on || 'a graph not named'}, ${ids[i].length} walks:`); const t = table(k); for (const l of t.lines) console.log(`  ${l}`); return t.sum; }), r = ruled(...S); console.log(`6.93 (THE SECOND LOT, THEN THE FIRST): ${r.go ? 'PASSES EVERY ROW' : `DOES NOT PASS: ${r.why.join('; ')}`}.`); return;
  }
  const J = { dirs: [], far: [] }; let to = J.dirs, on = null; for (let i = 0; i < a.length; i++) if (a[i] === '--far') to = J.far; else if (a[i] === '--on') on = a[++i]; else to.push(a[i]);
  const out = J.dirs.shift(), t0 = Date.now(), R = { rule: '6.93', code: codeSum(), on, walks: {}, far: {} }; if (J.dirs.length < 3) throw new Error('three laid walks or more'); for (const l of [J.dirs, J.far]) if (new Set(l.map(idOf)).size < l.length) throw new Error('VOID: a walk named twice would vouch for itself');
  await crew(J, [...J.dirs.map((d) => ({ d })), ...J.far.map((d) => ({ d, far: true }))], (j, v) => {
    const s = `${((Date.now() - t0) / 1000).toFixed(0)} s`; if (v.why) { console.log(`  ${v.id}: ${v.why}.`); return; } if (j.far) { R.far[v.id] = v.o; console.log(`  ${v.id}, of another lot: a fix given ${v.o.n.join(' -> ')} of ${v.o.of} times. ${s}`); return; }
    R.walks[v.id] = v.o; const t = table({ walks: { x: v.o } }).sum; console.log(`  ${v.id} on the shape of ${v.others} others: right a stretch at a time ${v.o.A[0].length ? `${t.A.right.join(' -> ')} of ${t.A.of} (height wrong ${t.A.height.join(' -> ')}, elsewhere ${t.A.elsewhere.join(' -> ')}, no fix ${t.A.none.join(' -> ')}, not said ${t.A.unsaid[0]})` : 'not asked, no corners of it agree'}; so far with a corner ${t.B.right.join(' -> ')} of ${t.B.of} (wrong ${t.B.wrong.join(' -> ')}); with none ${t.C.right.join(' -> ')} of ${t.C.of} (wrong ${t.C.wrong.join(' -> ')}). ${s}`);
  });
  // (in the order they were named, whoever was done first)
  const order = (o, l) => Object.fromEntries(l.map(idOf).filter((i) => o[i]).map((i) => [i, o[i]])); R.walks = order(R.walks, J.dirs); R.far = order(R.far, J.far); if (!Object.keys(R.walks).length) throw new Error('VOID: no walk could be asked');
  writeFileSync(out, JSON.stringify(R)); for (const l of table(R).lines) console.log(l);
}
export const idOf = (d) => d.replace(/\/+$/, '').replace(/^.*-/, ''); const codeSum = () => { const h = createHash('sha1'); for (const f of ['./near-height.mjs', './reference-laid.mjs', '../lib/refkeep.js', '../lib/walkref.js']) h.update(readFileSync(new URL(f, import.meta.url))); return h.digest('hex').slice(0, 12); };
export const marksIn = (d) => { try { return JSON.parse(readFileSync(`${d}/live.json`, 'utf8')).marks || []; } catch { return []; } };
/** One walk's answer, in a process that has all of them read: { id, others, o } or { id, why } */
let Z = null;
function one({ dirs }, j) {
  Z ||= dirs.map((d) => { const w = laidWalk(d); return { ...w, dir: d, id: idOf(d), windows: JSON.parse(readFileSync(`${d}/onref.json`, 'utf8')).windows, all: marksIn(d) }; });
  const id = idOf(j.d), W = Z.filter((w) => /together/.test(w.by || '') && !w.held); if (j.far) return W.length < 2 ? { id, why: 'too few walks laid together to ask it of' } : { id, o: askFar(pointsOf(j.d), refOfLaid(W)) };
  const k = Z.findIndex((w) => w.dir === j.d), w = Z[k], others = W.filter((x) => x !== w); if (!/together/.test(w.by || '')) return { id, why: 'not laid with the others by the graph: passed over' }; if (others.length < 2) return { id, why: 'under two others to ask it of: passed over' };
  return { id, others: others.length, o: ask(w, refOfLaid(others), { turn: k }) };
}
/** The jobs, a walk each, done by as many processes as there are cores (four at the most); a process that ends or fails ends the run. file: the tool they run (apart.mjs has its own) */
export function crew(J, jobs, done, file = fileURLToPath(import.meta.url)) {
  const kids = Array.from({ length: Math.min(4, availableParallelism(), jobs.length) }, () => fork(file, ['--crew'], { serialization: 'advanced', execArgv: ['--max-old-space-size=3000'] })), end = () => { for (const c of kids) { c.removeAllListeners('exit'); c.kill(); } };
  return new Promise((yes, no) => { let next = 0, left = jobs.length; for (const c of kids) { const give = () => { if (next < jobs.length) c.send({ J, i: next, j: jobs[next++] }); };
    c.on('exit', (n) => no(new Error(`a process of the crew ended (${n})`))); c.on('message', (m) => { if (m.error) { no(new Error(m.error)); return; } done(jobs[m.i], m.v); if (--left) give(); else yes(); }); give(); } }).finally(end);
}
export function worker(one) { process.on('message', (m) => { try { process.send({ i: m.i, v: one(m.J, m.j) }); } catch (e) { process.send({ error: `${idOf(m.j.d)}: ${e.message}` }); } }); process.on('disconnect', () => process.exit(0)); }
if (process.argv[1] && import.meta.url === pathToFileURL(process.argv[1]).href) if (process.argv[2] === '--crew') worker(one); else main(process.argv.slice(2)).catch((e) => { console.log(`near-height: ${e.message}`); process.exit(1); });
