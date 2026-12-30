/**
 * WHY THE PHONE'S FIX STANDS OTHERWISE WITHOUT A STRETCH THAT SAYS NO (core session, 2026-12-30; docs/TWIN-TUNING.md 6.94 (5)). A reading for causes, in no rule: nothing is judged live or not live by it.
 *
 *   node scan/tools/apart-why.mjs <walk dir>... | --selftest        (tune-measure.sh bears why=apart graph=<..> causes=yes)
 *
 * The lot's other walks asked with no corner at each tenth, as apart.mjs's C, on: the reference as today; without what goes; without it but with today's SIZE (the reference's `phone`, by which every walk is stretched before
 * it is matched); as today but with the size it has without; and THREE NULLS, today's own reference moved by a part of a cell and the answer moved back: the same yard, only the search's squares fall elsewhere. What the nulls
 * differ by is the search's own noise. Walk ids, counts, sizes and how far off (no direction) only.
 */
import { readFileSync } from 'node:fs';
import { fileURLToPath, pathToFileURL } from 'node:url';
import { shapeFix } from '../lib/walkref.js';
import { trackBreaks } from '../lib/hold.js';
import { marked, lifted, readWalks, saysNo } from './apart.mjs';
import { crew, idOf, most, say, soFar, worker } from './near-height.mjs';
import { laidWalk, refOfLaid } from './reference-laid.mjs';
import { nearestOf, trackRecs } from './twin-onref.mjs';

const IN = 39.37, SHIFTS = [[0.17, 0.31], [-0.11, 0.23], [0.25, -0.05]], NAMES = ['as today', 'without what goes', "without it, today's size", 'as today, the size without it', ...SHIFTS.map((_, i) => `null ${i + 1}: today's, its squares elsewhere`)];
const q = (v, p) => (v.length ? [...v].sort((a, b) => a - b)[Math.min(v.length - 1, Math.floor(p * v.length))] : NaN), f1 = (v) => (Number.isFinite(v) ? v.toFixed(1) : '-');
/** The same reference a little to one side, and the way back for what is found on it */
export const aside = (ref, [dx, dy]) => { const to = (a) => { const o = Float32Array.from(a); for (let i = 0; i + 2 < o.length; i += 3) { o[i] += dx; o[i + 1] += dy; } return o; }; return { ...ref, stand: to(ref.stand), ground: to(ref.ground), back: [dx, dy] }; };
const asked = (ref, walk) => { let f = null; try { f = shapeFix(ref, walk, {}); } catch { /* not matched */ } if (!f?.ok) return null; const [dx, dy] = ref.back || [0, 0]; return { T: { ...f.T, tx: f.T.tx - dx, ty: f.T.ty - dy }, tz: f.tz }; };
let Z = null;
function one({ dirs, gone }, j) {
  Z ||= dirs.map((d) => { const o = lifted(JSON.parse(readFileSync(`${d}/onref.json`, 'utf8'))), id = idOf(d), g = gone.filter((x) => x.id === id).map((x) => x.k), w = laidWalk(d, o); return { ...w, dir: d, id, windows: o.windows, all: [], less: g.length ? laidWalk(d, marked(o, trackBreaks(trackRecs(d)).sort((a, b) => a - b), g)) : w }; });
  const w = Z.find((x) => x.dir === j.d), O = Z.filter((x) => x !== w && !x.held), A = refOfLaid(O), B = refOfLaid(O.map((x) => x.less)), R = [A, B, { ...B, phone: A.phone }, { ...A, phone: B.phone }, ...SHIFTS.map((s) => aside(A, s))], G = nearestOf(w.windows, null), end = most(w.pts.stand);
  return { id: w.id, own: w.size, size: [A.phone, B.phone], pts: [A.stand.length / 3, B.stand.length / 3], rows: [1, 2, 3, 4, 5, 6, 7, 8, 9, 10].map((i) => { const { S, Q, last } = soFar(w, (i / 10) * end); return R.map((r) => { const f = asked(r, { stand: S, ground: Q }), s = say(last, f?.T || null, f?.tz, G); return { word: s.word, in: s.flat == null ? null : +(s.flat * IN).toFixed(1) }; }); }) };
}
export function told(V, out = console.log) {
  for (const v of V) { out(`${v.id}: its own size ${v.own.toFixed(4)}; the reference's size ${v.size.map((x) => (x ? x.toFixed(4) : 'none')).join(' today, ')} without; standing points ${v.pts.join(' and ')}. Off on the level at each tenth, in (x: over 3 ft or no fix, ?: the graph does not say):`); NAMES.forEach((n, a) => out(`    ${n}: ${v.rows.map((r) => (r[a].word === 'unsaid' ? '?' : r[a].word === 'right' || r[a].word === 'height' ? f1(r[a].in) : 'x')).join(', ')}`)); }
  const all = V.flatMap((v) => v.rows), ok = all.filter((r) => r.every((x) => x.word === 'right')); out(`ALL WALKS, the ${ok.length} asks right in every way (of ${all.length}):`);
  NAMES.forEach((n, a) => out(`    ${n}: right ${all.filter((r) => r[a].word === 'right').length} of ${all.length}; ${[0.5, 0.8].map((p) => f1(q(ok.map((r) => r[a].in), p))).join(' / ')} in off (50 / 80%)${a ? `; against today's, ask by ask: ${f1(q(ok.map((r) => Math.abs(r[a].in - r[0].in)), 0.5))} in otherwise in the middle, nearer in ${ok.filter((r) => r[a].in < r[0].in - 0.5).length}, farther in ${ok.filter((r) => r[a].in > r[0].in + 0.5).length}` : ''}.`));
}
async function main(dirs) {
  if (dirs[0] === '--selftest') { const r = { stand: Float32Array.from([1, 2, 3]), ground: Float32Array.from([4, 5, 6]) }, s = aside(r, [0.5, -1]); if (s.stand.join() !== '1.5,1,3' || r.stand[0] !== 1 || s.ground[2] !== 6) throw new Error('aside'); const L = []; told([{ id: 'a', own: 1, size: [1, null], pts: [1, 1], rows: [NAMES.map((_, i) => ({ word: i === 1 ? 'none' : 'right', in: i === 1 ? null : 3 + i })), NAMES.map((_, i) => ({ word: 'right', in: 4 + i }))] }], (x) => L.push(x)); if (!/the 1 asks right/.test(L.join('\n')) || !/: x, 5.0/.test(L.join('\n'))) throw new Error(L.join('\n')); console.log('apart-why: ok'); return; }
  const W = readWalks(dirs), S = saysNo(W), gone = S.filter((x) => x.gone).map(({ id, k }) => ({ id, k })), J = { dirs: W.map((w) => w.dir), gone }, jobs = W.filter((w) => !gone.some((x) => x.id === w.id)).map((w) => ({ d: w.dir })), V = []; W.length = 0;
  if (!gone.length) { console.log('No stretch says no: nothing to ask the causes of.'); return; } console.log(`What goes: ${gone.map((x) => `${x.id}, stretch ${x.k + 1}`).join('; ')}.`);
  await crew(J, jobs, (_, v) => V.push(v), fileURLToPath(import.meta.url)); told(V.sort((a, b) => (a.id < b.id ? 1 : -1)));
}
if (process.argv[1] && import.meta.url === pathToFileURL(process.argv[1]).href) if (process.argv[2] === '--crew') worker(one); else main(process.argv.slice(2)).catch((e) => { console.log(`apart-why: ${e.message}`); process.exit(1); });
