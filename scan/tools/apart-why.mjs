/**
 * WHY THE PHONE'S FIX STANDS OTHERWISE WITHOUT A STRETCH THAT SAYS NO (core session, 2026-12-30; docs/TWIN-TUNING.md 6.94 (5)). A reading for causes, in no rule: nothing is judged live or not live by it.
 *
 *   node scan/tools/apart-why.mjs <walk dir>... | --selftest        (tune-measure.sh bears why=apart graph=<..> causes=yes)
 *
 * The lot's other walks asked with no corner at each tenth, as apart.mjs's C, on: the reference as today; without what goes; and, ONE AT A TIME, WITHOUT ANY OTHER STRETCH of any other walk (a walk of one stretch: without the
 * walk): what leaving out a part that stands right does to the fix, beside which what leaving out the wrong one does is read. (Its first run, apw, asked other things: the size kept with the reference, the same to the fourth place
 * with it and without, so not the cause; and three "nulls" of the search's squares elsewhere, WHICH SAID NOTHING: shapeFix lays its squares from the reference's own edge, so they moved with it.)
 * Walk ids, counts and how far off (no direction) only.
 */
import { readFileSync } from 'node:fs';
import { fileURLToPath, pathToFileURL } from 'node:url';
import { shapeFix } from '../lib/walkref.js';
import { trackBreaks } from '../lib/hold.js';
import { marked, lifted, readWalks, saysNo } from './apart.mjs';
import { crew, idOf, most, say, soFar, worker } from './near-height.mjs';
import { laidWalk, refOfLaid } from './reference-laid.mjs';
import { nearestOf, trackRecs } from './twin-onref.mjs';

const IN = 39.37, q = (v, p) => (v.length ? [...v].sort((a, b) => a - b)[Math.min(v.length - 1, Math.floor(p * v.length))] : NaN), f1 = (v) => (Number.isFinite(v) ? v.toFixed(1) : '-');
const asked = (ref, walk) => { try { const f = shapeFix(ref, walk, {}); return f?.ok ? f : null; } catch { return null; } };
let Z = null;
function one({ dirs, gone, others }, j) {
  Z ||= dirs.map((d) => { const o = lifted(JSON.parse(readFileSync(`${d}/onref.json`, 'utf8'))), id = idOf(d), B = trackBreaks(trackRecs(d)).sort((a, b) => a - b), w = laidWalk(d, o), less = (k) => laidWalk(d, marked(o, B, k)), g = gone.filter((x) => x.id === id).map((x) => x.k), n = others.filter((x) => x.id === id);
    return { ...w, dir: d, id, windows: o.windows, all: [], less: g.length ? less(g) : w, parts: n.map((x) => ({ k: x.k, w: x.only ? null : less([x.k]) })) }; });
  const w = Z.find((x) => x.dir === j.d), O = Z.filter((x) => x !== w && !x.held), G = nearestOf(w.windows, null), end = most(w.pts.stand), R = [{ n: 'today', ref: refOfLaid(O) }, { n: 'gone', ref: refOfLaid(O.map((x) => x.less)) }];
  for (const x of O) for (const p of x.parts) { const L = p.w ? O.map((y) => (y === x ? p.w : y)) : O.filter((y) => y !== x); if (L.length > 1) R.push({ n: `${x.id}, stretch ${p.k + 1}`, ref: refOfLaid(L) }); }
  const rows = [1, 2, 3, 4, 5, 6, 7, 8, 9, 10].map((i) => { const { S, Q, last } = soFar(w, (i / 10) * end); return R.map((r) => { const f = asked(r.ref, { stand: S, ground: Q }), s = say(last, f?.T || null, f?.tz, G); return { word: s.word, in: s.flat == null ? null : +(s.flat * IN).toFixed(1) }; }); });
  return { id: w.id, names: R.map((r) => r.n), pts: R.map((r) => r.ref.stand.length / 3), rows };
}
export function told(V, out = console.log) {
  const names = [...new Set(V.flatMap((v) => v.names))].filter((n) => n !== 'today');
  for (const n of names) {
    const P = [], less = []; for (const v of V) { const a = v.names.indexOf(n); if (a < 0) continue; less.push(v.pts[0] - v.pts[a]); for (const r of v.rows) P.push([r[0], r[a]]); }
    const c = (k) => [0, 1].map((x) => P.filter((p) => k(p[x].word)).length).join(' -> '), ok = P.filter((p) => p.every((x) => x.word === 'right')), off = (x) => [0.5, 0.8].map((z) => f1(q(ok.map((p) => p[x].in), z))).join(' / ');
    out(`WITHOUT ${n === 'gone' ? 'WHAT GOES' : n} (${q(less, 0.5)} standing points fewer in the middle; ${P.length} asked): right ${c((w) => w === 'right')}; wrong ${c((w) => w === 'height' || w === 'elsewhere')}; of ${ok.length} right both ways ${off(0)} -> ${off(1)} in off (50 / 80%); ask by ask ${f1(q(ok.map((p) => Math.abs(p[1].in - p[0].in)), 0.5))} in otherwise in the middle, nearer by over half an inch ${ok.filter((p) => p[1].in < p[0].in - 0.5).length}, farther ${ok.filter((p) => p[1].in > p[0].in + 0.5).length}.`);
  }
}
async function main(dirs) {
  if (dirs[0] === '--selftest') { const r = (v) => ({ word: v == null ? 'none' : 'right', in: v }), L = []; told([{ id: 'a', names: ['today', 'gone', 'b, stretch 1'], pts: [10, 7, 9], rows: [[r(4), r(6), r(4)], [r(5), r(null), r(3)], [r(9), r(8), r(9)]] }], (x) => L.push(x)); if (L.length !== 2 || !/right 3 -> 2; wrong 0 -> 0; of 2 right both ways 9.0 \/ 9.0 -> 8.0 \/ 8.0/.test(L[0]) || !/nearer by over half an inch 1, farther 1/.test(L[0]) || !/WITHOUT b, stretch 1 \(1 standing/.test(L[1])) throw new Error(L.join('\n')); console.log('apart-why: ok'); return; }
  const W = readWalks(dirs), S = saysNo(W), gone = S.filter((x) => x.gone).map(({ id, k }) => ({ id, k })), others = W.flatMap((w) => w.parts.filter((p) => !gone.some((x) => x.id === w.id && x.k === p.k)).map((p) => ({ id: w.id, k: p.k, only: w.parts.length < 2 }))), J = { dirs: W.map((w) => w.dir), gone, others }, jobs = W.filter((w) => !gone.some((x) => x.id === w.id)).map((w) => ({ d: w.dir })), V = []; W.length = 0;
  if (!gone.length) { console.log('No stretch says no: nothing to ask the causes of.'); return; } console.log(`What goes: ${gone.map((x) => `${x.id}, stretch ${x.k + 1}`).join('; ')}.`);
  await crew(J, jobs, (_, v) => V.push(v), fileURLToPath(import.meta.url)); told(V.sort((a, b) => (a.id < b.id ? 1 : -1)));
}
if (process.argv[1] && import.meta.url === pathToFileURL(process.argv[1]).href) if (process.argv[2] === '--crew') worker(one); else main(process.argv.slice(2)).catch((e) => { console.log(`apart-why: ${e.message}`); process.exit(1); });
