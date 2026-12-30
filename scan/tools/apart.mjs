/**
 * A STRETCH NO PHOTO TIED AND THE OTHER WALKS SAY NO TO HAS NO PLACE IN THIS UPDATE (core session, 2026-12-29; the rule, written before this was built: docs/TWIN-TUNING.md 6.94;
 * the switch: lay-walks.sh's APART line, the word apart). THE LIDAR IS NOT READ, and nothing of a walk is deleted.
 *
 *   node scan/tools/apart.mjs --write <walk dir>...      the walks laid tonight or on an earlier night, each with its onref.json: a stretch that says no is marked there. Nothing says no: no file is touched
 *   node scan/tools/apart.mjs --lift <onref.json>...     the marks taken off again: the file as the laying wrote it, to the byte
 *   node scan/tools/apart.mjs <out.json> <raw-<walk> dir>... [--on <the graph's name>]      the bench (tune-measure.sh bears why=apart): the same question, nothing written into a walk; and does the phone
 *                                 find the lot's OTHER walks as well on the reference without what goes? (near-height.mjs's B and C, both with today's switches)
 *   node scan/tools/apart.mjs --read <the second lot's out.json> <the first lot's>  |  --selftest
 *
 * WHAT IS ASKED: of a walk of which some part is tied, a part (from one break of the phone's tracking to the next) every window of which the laying left loose (sd: null). OF WHOM: all the other walks laid, where they
 * lie, a walk kept out of the reference too; by stretch-why.mjs's own reading, the one that found the 16% of 6.94 (1): their points together, in the squares the part has any in or beside. A walk not laid is no witness:
 * its heights are over another zero.
 * THE MARK: { none: true, apart: true } on its windows, their place and height left beside it, and the walk's own corners' fit (fallback) put by as fallbackWas: whoever gives a moment with no window that fit would put the
 * stretch back. The laying's own file kept for the next night (onref-laid.json) is never marked: that night starts from the place it had and asks again. Walk ids, counts, shares, feet and inches only.
 */
import { existsSync, readFileSync, renameSync, writeFileSync } from 'node:fs';
import { fileURLToPath, pathToFileURL } from 'node:url';
import { place, shapeFix, spokenFor, voxel } from '../lib/walkref.js';
import { trackBreaks } from '../lib/hold.js';
import { nearestOf, SAID_OF, TOLD_NO, trackRecs } from './twin-onref.mjs';
import { pointsOf, RUNS } from './shape-witness.mjs';
import { cut, key, near, read } from './stretch-why.mjs';
import { oneZero } from './lay-pick.mjs';
import { refOfLaid, laidWalk } from './reference-laid.mjs';
import { crew, idOf, marksIn, most, say, soFar, table, worker } from './near-height.mjs';

const LAID = 'the walks together', EDGE_M = 1, HAND_M = 0.15, KEPT = 0.4, FOOT = 0.3048, pct = (v) => `${Math.round(100 * v)}%`, json = (f) => JSON.parse(readFileSync(f, 'utf8'));
const partAt = (breaks) => (c) => { let k = 0; while (k < breaks.length && breaks[k] <= c) k++; return k; };
/** How far apart two placings are, by their shift, height and turn over 30 m, and by one being tied where the other is not: only to tell which of two stretches a window at a break belongs to */
const unlike = (a, b) => Math.hypot(a.M.tx - b.M.tx, a.M.ty - b.M.ty, (a.up ?? 0) - (b.up ?? 0)) + 30 * Math.abs(Math.atan2(Math.sin(a.M.theta - b.M.theta), Math.cos(a.M.theta - b.M.theta))) + ((a.sd === null) !== (b.sd === null) ? 0.5 : 0);
/** Each window -> its part. A jump that added nothing to the count of metres puts one side's last window a hand past it (walk_graph.py windows). The windows stand in the walk's order all the same, so what is asked is
 *  between which two of those by the break the change lies: between the two most unlike. (Within a yard, and by the nearest farther off, until 2026-12-29: a part of a few feet between two breaks took its neighbour's word, tied for loose) */
export function partsOf(windows, breaks) {
  const cuts = []; for (const b of breaks) {
    let i = windows.filter((w) => w.c < b).length, d = -1; const own = i, from = cuts.at(-1) ?? 0;
    for (let k = from; k <= windows.length; k++) { const x = windows[k - 1], y = windows[k]; if ((x && x.c > b + HAND_M) || (y && y.c < b - HAND_M)) continue; const u = x && y ? unlike(x, y) : 0; if (u > d + 1e-9 || (k === own && u > d - 1e-9)) { d = u; i = k; } }
    cuts.push(Math.max(from, i)); }
  return windows.map((_, i) => cuts.filter((k) => k <= i).length);
}
/** The parts nothing tied, of a walk of which something is. (A window the laying placed and could not say how sure of is null in a part that is tied: one that is sure is enough) */
export function looseParts(windows, breaks) {
  const p = partsOf(windows, breaks), tied = new Set(p.filter((_, i) => windows[i].sd !== null && !windows[i].none)); return tied.size ? [...new Set(p)].filter((k) => !tied.has(k) && windows.some((w, i) => p[i] === k && !w.none)).sort((a, b) => a - b) : [];
}
/** The marks taken off: the file as the laying wrote it */
export function lifted(o) {
  if (!(o.windows || []).some((w) => w.apart)) return o; const { fallbackWas, ...rest } = o;
  return { ...rest, ...(fallbackWas === undefined ? {} : { fallback: fallbackWas }), windows: o.windows.filter((w) => w.apart !== 'edge').map((w) => { if (!w.apart) return w; const { none, apart, ...x } = w; return x; }) };
}
/** These parts have no place: marked on their own windows; and at each break beside one a window to either side where none stands near, as hold.js and `carried` have them, so that the nearest is always of its own part */
export function marked(o, breaks, gone) {
  if (!gone.length) return o; const G = new Set(gone), p = partsOf(o.windows, breaks), W = o.windows.map((w, i) => (G.has(p[i]) && !w.none ? { ...w, none: true, apart: true } : w)), more = [];
  breaks.forEach((b, j) => { if (!G.has(j) && !G.has(j + 1)) return; for (const k of [j, j + 1]) {
    // (past whatever of the other side's stands on this one)
    const by = k > j ? 1 : -1, c = by * Math.max(by * b, ...W.filter((x, i) => p[i] === (k > j ? j : j + 1) && Math.abs(x.c - b) <= EDGE_M).map((x) => by * x.c)) + 0.05 * by, w = W.reduce((a, x, i) => (p[i] === k && (!a || Math.abs(x.c - c) < Math.abs(a.c - c)) ? x : a), null); if (w && !(by * (w.c - b) >= 0 && Math.abs(w.c - c) <= 0.1)) more.push({ ...w, c: +c.toFixed(3), apart: 'edge' }); } });
  return { ...o, windows: [...W, ...more].sort((a, b) => a.c - b.c), ...(o.fallback == null ? {} : { fallback: null, fallbackWas: o.fallback }) };
}
/** W: [{ id, parts: [{ k, stand, ground }] (where the walk lies), loose: [k] }] -> every loose part asked, in the order it was last asked: { id, k, n (squares told), share, gone }.
 *  The worst that says no goes, and the rest are asked again without it, until none does.
 *  WHAT SPEAKS AGAINST ONE HAS TO HAVE A PLACE ITSELF: before it goes the same is asked of the stretches of the other walks that something tied, alone, by the same two numbers (tied: { n, share }). Two loose ones on ground nobody else
 *  walked say no to each other to the same share to the last square, and the first of them in the list went, the right one as often as the wrong (made-up yards, 2026-12-29). It can only leave more where it is, never take more */
export function saysNo(W) {
  const out = new Set(), name = (w, k) => `${w.id}:${k}`, had = new Map(), said = new Map();
  const all = (w, tied) => { const f = `${w.id}/${tied ? 'tied' : w.loose.filter((k) => out.has(name(w, k)))}`; if (!had.has(f)) { const P = w.parts.filter((p) => !(tied ? w.loose.includes(p.k) : out.has(name(w, p.k)))); had.set(f, { stand: voxel(P.flatMap((p) => p.stand)), ground: voxel(P.flatMap((p) => p.ground)) }); } return had.get(f); };
  for (;;) {
    let worst = null;
    for (const w of W) for (const k of w.loose) {
      const p = w.parts.find((x) => x.k === k); if (!p || out.has(name(w, k))) continue; const S = near(new Set([...p.stand, ...p.ground].map(key))), no = (r) => r.n >= SAID_OF && r.share < TOLD_NO;
      const by = (tied) => { const O = W.filter((x) => x !== w).map((x) => cut(all(x, tied), S)), r = spokenFor(p, { stand: O.flatMap((x) => x.stand), ground: O.flatMap((x) => x.ground) }); return { n: r.yes + r.no, share: r.share }; };
      const v = { id: w.id, k, ...by(false), gone: false }; if (no(v)) v.tied = by(true); said.set(name(w, k), v); if (v.tied && no(v.tied) && (!worst || v.share < worst.share)) worst = v;
    }
    if (!worst) return [...said.values()]; worst.gone = true; out.add(name(worst, worst.k));
  }
}
/** The laid walks among these folders, over one height (lay-pick.mjs): { dir, id, was (the file's own text), o (its marks off), breaks, parts, loose } */
export function readWalks(dirs) {
  const L = dirs.filter((d) => existsSync(`${d}/onref.json`)).map((dir) => { const was = readFileSync(`${dir}/onref.json`, 'utf8'); return { dir, id: idOf(dir), was, o: lifted(JSON.parse(was)) }; }).filter(({ o }) => o.by === LAID && !o.refused && o.windows?.length), one = new Set(oneZero(L.map((w) => ({ id: w.id, zero: w.o.zero }))));
  return L.filter((w) => one.has(w.id)).map((w) => { const breaks = trackBreaks(trackRecs(w.dir)).sort((a, b) => a - b), r = read(w.dir, w.o); return { ...w, breaks, parts: r.parts, loose: looseParts(w.o.windows, breaks) }; });
}
const goneOf = (S, id) => S.filter((x) => x.gone && x.id === id).map((x) => x.k);
const lineOf = (x) => `  ${x.id}, stretch ${x.k + 1}: ${x.n ? `${pct(x.share)} of ${x.n} squares agree${x.tied ? ` (${pct(x.tied.share)} of ${x.tied.n} with what is tied of them)` : ''}` : 'nothing both looked at'}${x.gone ? ': IT HAS NO PLACE in this update; the walk keeps it, and the next one asks again' : x.n < SAID_OF ? ': too few to go by, it stays' : x.tied ? (x.tied.n < SAID_OF ? ': but too little of that is tied itself to go by, it stays' : ': but what is tied of them does not say no, it stays') : ': it stays'}.`;
/** A file is there whole or as it was */
const keep = (f, o) => { writeFileSync(`${f}.part`, typeof o === 'string' ? o : JSON.stringify(o)); renameSync(`${f}.part`, f); };
export function write(dirs, out = console.log) {
  const W = readWalks(dirs), S = saysNo(W), N = W.map((w) => { const g = goneOf(S, w.id); return { f: `${w.dir}/onref.json`, was: w.was, now: g.length ? JSON.stringify(marked(w.o, w.breaks, g)) : /"apart":/.test(w.was) ? JSON.stringify(w.o) : w.was }; });
  out(`STRETCHES NO PHOTO TIED, ASKED OF THE OTHER WALKS' SHAPE: ${S.length} on ${W.length} walks, ${S.filter((x) => x.gone).length} say no.`); S.forEach((x) => out(lineOf(x)));
  for (const { f, was, now } of N) if (now !== was) keep(f, now);      // (only now that every one of them is known)
  return S;
}

// ---------------------------------------------------------------------------------- the bench
/** ONE WALK, held by its last corner and by none, at each tenth of it: on the reference as it is made today and without what goes -> near-height.mjs's own shape of an answer */
export function askBoth(w, refs, { tenths = [1, 2, 3, 4, 5, 6, 7, 8, 9, 10] } = {}) {
  const G = nearestOf(w.windows, null), end = most(w.pts.stand), out = { A: [[], []], B: [[], []], C: [[], []], ms: [0, 0] };
  for (const i of tenths) { const { S, Q, last, m } = soFar(w, (i / 10) * end), fix = (o) => refs.map((ref) => { let f = null; try { f = shapeFix(ref, { stand: S, ground: Q }, o); } catch { /* not matched */ } return say(last, f?.ok ? f.T : null, f?.tz, G); }), put = (k, r) => r.forEach((x, way) => out[k][way].push(x));
    if (m) put('B', fix({ prior: { pin: { ar: m.ar, map: m.map }, searchM: 1.5 } })); put('C', fix({})); }
  return out;
}
const NAMES = { B: 'B. THE WHOLE WALK SO FAR, held by its last corner', C: 'C. THE WHOLE WALK SO FAR, no corner' }, WAYS = ['as the reference is made today', 'without what goes'];
/** ROWS 1 AND 2 of 6.94 (3), and whether row 3 is all there is to say. K: what the bench kept of a lot */
export function ruled(K) {
  const gone = K.asked.filter((x) => x.gone), why = []; for (const x of gone) { if (!K.loose.some((y) => y.id === x.id && y.k === x.k)) why.push(`row 1: ${x.id}, stretch ${x.k + 1} is tied by photos`); if (x.share >= KEPT) why.push(`row 1: ${x.id}, stretch ${x.k + 1} has ${pct(x.share)}`); } if (!gone.length) return { none: true, go: !why.length, why };
  const s = table({ walks: K.walks }).sum; for (const k of ['B', 'C']) { const q = s[k]; if (q.right[1] < q.right[0]) why.push(`row 2, ${k}: fewer right (${q.right.join(' -> ')})`); if (q.wrong[1] > q.wrong[0]) why.push(`row 2, ${k}: more wrong (${q.wrong.join(' -> ')})`); if (q.both) { const [a, b] = q.flatIn; if (b[0] > a[0] + 0.5 || b[1] > a[1] + 1) why.push(`row 2, ${k}: farther off on the level (${a.map((v) => v.toFixed(1)).join(' / ')} -> ${b.map((v) => v.toFixed(1)).join(' / ')} in)`); } }
  for (const k of ['B', 'C']) if (!s[k].of) why.push(`row 2, ${k}: nothing was asked`); return { none: false, go: !why.length, why };
}
export function told(K, out = console.log) {
  const gone = K.asked.filter((x) => x.gone); out(`${K.laid} WALKS LAID, on ${K.on || 'a graph not named'}: ${K.asked.length} stretches no photo tied, ${gone.length} say no; ${K.tied} not asked (tied by photos, or of a walk nothing ties).`); K.asked.forEach((x) => out(lineOf(x)));
  if (gone.length) { const s = table({ walks: K.walks }).sum; for (const k of ['B', 'C']) { out(`${NAMES[k]} (${s[k].of} asked of ${Object.keys(K.walks).length} other walks):`); for (const w of [0, 1]) out(`    ${WAYS[w]}: ${s[k].right[w]} RIGHT; ${s[k].height[w]} in place and wrong in HEIGHT; ${s[k].elsewhere[w]} over 3 ft off; ${s[k].none[w]} no fix; ${s[k].unsaid[w]} where the graph does not say.${s[k].both ? ` Of the ${s[k].both} both have in place, ${s[k].flatIn[w].map((v) => v.toFixed(1)).join(' / ')} in off on the level (50 / 80%).` : ''}`); }
    for (const g of K.goes) out(`TOLD, IN NO WORD: of ${g.id}, stretch ${g.k + 1}, what stands (over 8 in up) and goes: ${Object.entries(g.by).map(([n, v]) => `${n} ${v.of} points, ${pct(v.also / Math.max(1, v.of))} with another walk's within a foot, ${v.of - v.also} it alone has`).join('; ')}.`); }
  const r = ruled(K); out(r.none ? `NO STRETCH SAYS NO: the step writes nothing, and the maps are the same to the byte (row 3 of 6.94)${r.why.length ? `; but ${r.why.join('; ')}` : ''}.` : `ROWS 1 AND 2 OF 6.94 ON THIS LOT: ${r.go ? 'MET' : `NOT MET: ${r.why.join('; ')}`}.`); return r;
}
/** What of a part stands within a foot of another walk's, where it lies, by what the phone named it (reference-build.mjs KIND) */
export function whatGoes(w, k, W, S) {
  const c = (p) => p.map((v) => Math.floor(v / FOOT)), has = new Map(), part = partAt(w.breaks), at = nearestOf(w.o.windows, null), by = Object.fromEntries(['buildings', 'plants and trees', 'other upright things', 'not named'].map((n) => [n, { of: 0, also: 0 }]));
  for (const x of W) if (x !== w) for (const p of x.parts) if (!goneOf(S, x.id).includes(p.k)) for (const q of p.stand) { const i = c(q).join(); let l = has.get(i); if (!l) has.set(i, (l = [])); l.push(q); }
  const with_ = (q) => { const [i, j, h] = c(q); for (let x = -1; x <= 1; x++) for (let y = -1; y <= 1; y++) for (let z = -1; z <= 1; z++) for (const r of has.get(`${i + x},${j + y},${h + z}`) || []) if ((r[0] - q[0]) ** 2 + (r[1] - q[1]) ** 2 + (r[2] - q[2]) ** 2 < FOOT * FOOT) return true; return false; };
  const P = pointsOf(w.dir).stand.filter((p) => part(p[3] || 0) === k).map((p) => { const T = at(p[3] || 0); return T ? [...place(T, p[0], p[1]), p[2] * (T.s ?? 1) + (T.up ?? 0), p[4] || 0] : null; }).filter(Boolean);
  for (const kind of [0, 1, 2, 3]) for (const q of voxel(P.filter((p) => p[3] === kind))) { const b = by[['not named', 'buildings', 'plants and trees', 'other upright things'][kind]]; b.of++; if (with_(q.slice(0, 3))) b.also++; }
  return { id: w.id, k, by: Object.fromEntries(Object.entries(by).filter(([, v]) => v.of)) };
}
/** One walk's answer, in a process that has all of them read (near-height.mjs's own way). A walk's points without the parts that go: its windows marked, as the update would have them */
let Z = null;
function one({ dirs, gone }, j) {
  Z ||= dirs.map((d) => { const o = lifted(json(`${d}/onref.json`)), id = idOf(d), g = gone.filter((x) => x.id === id).map((x) => x.k), w = laidWalk(d, o); return { ...w, dir: d, id, windows: o.windows, all: marksIn(d), less: g.length ? laidWalk(d, marked(o, trackBreaks(trackRecs(d)).sort((a, b) => a - b), g)) : w }; });
  const w = Z.find((x) => x.dir === j.d), O = Z.filter((x) => x !== w && !x.held); if (O.length < 2) return { id: w.id, why: 'under two others to ask it of: passed over' };
  return { id: w.id, others: O.length, o: askBoth(w, [refOfLaid(O), refOfLaid(O.map((x) => x.less))]) };
}
async function bench(a) {
  const i = a.indexOf('--on'), on = i < 0 ? null : a.splice(i, 2)[1], [out, ...dirs] = a, t0 = Date.now(); if (dirs.length < 3 || new Set(dirs.map(idOf)).size < dirs.length) throw new Error('three walks or more, none twice');
  const W = readWalks(dirs); if (W.length < 3) throw new Error('VOID: under three of them laid together'); for (const d of dirs) if (!W.some((w) => w.dir === d)) console.log(`  ${idOf(d)}: not laid with the others, or over another height: passed over.`);
  const S = saysNo(W), gone = S.filter((x) => x.gone), K = { rule: '6.94', on, laid: W.length, ids: W.map((w) => w.id), tied: W.reduce((n, w) => n + w.parts.filter((p) => !w.loose.includes(p.k)).length, 0), loose: W.flatMap((w) => w.loose.map((k) => ({ id: w.id, k }))), asked: S, walks: {}, goes: gone.map((x) => whatGoes(W.find((w) => w.id === x.id), x.k, W, S)) }, order = W.map((w) => w.id);
  // (the lot's OTHER walks: the one a part goes from is left in the reference and not asked)
  const jobs = gone.length ? W.filter((w) => !gone.some((x) => x.id === w.id)).map((w) => ({ d: w.dir })) : [], J = { dirs: W.map((w) => w.dir), gone }; W.length = 0;
  if (jobs.length) await crew(J, jobs, (_, v) => { const s = `${((Date.now() - t0) / 1000).toFixed(0)} s`; if (v.why) { console.log(`  ${v.id}: ${v.why}.`); return; } K.walks[v.id] = v.o; const t = table({ walks: { x: v.o } }).sum; console.log(`  ${v.id} on the shape of ${v.others} others: so far with a corner ${t.B.right.join(' -> ')} right of ${t.B.of} (wrong ${t.B.wrong.join(' -> ')}); with none ${t.C.right.join(' -> ')} of ${t.C.of} (wrong ${t.C.wrong.join(' -> ')}). ${s}`); }, fileURLToPath(import.meta.url));
  K.walks = Object.fromEntries(order.filter((id) => K.walks[id]).map((id) => [id, K.walks[id]])); writeFileSync(out, JSON.stringify(K)); told(K);
}
/** Of two lots, the second first (as near-height.mjs --read) */
export function together(K, out = console.log) {
  const [SECOND, FIRST] = Object.values(RUNS).map((l) => new Set(l)); if (K.some((k) => k.rule !== '6.94')) throw new Error('VOID: one of the two is not a run of this rule'); if (!K[0].ids.some((i) => SECOND.has(i)) || !K[1].ids.some((i) => FIRST.has(i)) || K[0].ids.some((i) => FIRST.has(i)) || K[1].ids.some((i) => SECOND.has(i))) throw new Error('VOID: the second lot\'s run first, then the first lot\'s');
  const r = K.map((k, i) => { out(`THE ${i ? 'FIRST' : 'SECOND'} LOT:`); return told(k, (l) => out(`  ${l}`)); }), why = r.flatMap((x, i) => x.why.map((w) => `the ${i ? 'first' : 'second'} lot, ${w}`)), go = !why.length && r.some((x) => !x.none);
  out(`6.94, THE TWO LOTS: ${why.length ? `DOES NOT PASS: ${why.join('; ')}` : go ? 'ROWS 1 TO 3 ARE MET' : 'NO STRETCH SAYS NO ON EITHER: nothing is shown'}. (Row 5 is the tests\'.)`); return go;
}

function selftest() {
  const T = (c, m) => { if (!c) { console.log(`FAILED: ${m}`); process.exit(1); } }; let s = 7; const rnd = () => ((s = (s * 16807) % 2147483647) / 2147483647);
  // WHICH WINDOW IS WHOSE: three parts, the middle one left loose and 2 m beside; one of ITS windows stands past the second break and one of the first part's past the first
  const M = (tx) => ({ theta: 0.2, tx, ty: 1, s: 1 }), W = [], J = [100, 200]; for (let c = 2; c < 300; c += 4) W.push({ c, M: M(c < 100 ? 3 : c < 200 ? 5 : 3), up: 0.4, t: c, sd: c > 100 && c < 200 ? null : 0.05 }); W.push({ c: 100.1, M: M(3), up: 0.4, t: 0, sd: 0.05 }, { c: 200.1, M: M(5), up: 0.4, t: 0, sd: null }); W.sort((a, b) => a.c - b.c);
  const o = { v: 1, by: LAID, zero: 0, windows: W, fallback: { theta: 0, tx: 9, ty: 9, s: 1 }, n: 3 }, text = JSON.stringify(o); T(looseParts(W, J).join() === '1', 'the middle part is loose, whatever stands a hand past its breaks'); T(looseParts(W.map((w) => ({ ...w, sd: null })), J).length === 0, 'a walk nothing tied is not asked'); T(looseParts(W.map((w) => (w.c === 150 ? { ...w, sd: 0.3 } : w)), J).length === 0, 'one window tied is a part tied');
  const m = marked(o, J, [1]), at = nearestOf(m.windows, m.fallback), was = nearestOf(W, null); for (let c = 0; c < 300; c += 0.02) { const k = c < 100 ? 0 : c < 200 ? 1 : 2, g = at(c); if (Math.min(...J.map((b) => Math.abs(b - c))) < 0.15) continue; T(k === 1 ? g === null : g && g.tx === 3 && (g.tx === was(c).tx || Math.min(...J.map((b) => Math.abs(b - c))) < 3), `at ${c.toFixed(2)} m: ${JSON.stringify(g)}`); }
  T(m.windows.filter((w) => w.apart === true).every((w) => w.M.tx === 5 && w.up === 0.4 && w.sd === null), 'its place is kept beside it'); T(JSON.stringify(lifted(JSON.parse(JSON.stringify(m)))) === text, 'and lifted it is the file it was, to the byte'); T(marked(o, J, []) === o && lifted(o) === o, 'nothing to mark, nothing to lift'); { const p = { ...o, fallback: null }; T(JSON.stringify(lifted(JSON.parse(JSON.stringify(marked(p, J, [1]))))) === JSON.stringify(p), 'with no fit of its corners the same'); }
  // A PART OF A FEW FEET between two breaks is its own, not its neighbour's; and a jump that added nothing to the count of metres
  { const w = (c, tx, sd) => ({ c, M: M(tx), up: 0.4, t: c, sd }), S = [w(96, 3, 0.05), w(99.9, 3, 0.05), w(100, 9, null), w(101.2, 9, null), w(101.3, 5, 0.05), w(105, 5, 0.05)]; T(partsOf(S, [100, 101.25]).join('') === '001122' && looseParts(S, [100, 101.25]).join() === '1', `a short part: ${partsOf(S, [100, 101.25]).join('')}`); T(partsOf(S, [100, 101.1]).join('') === '001122', 'the last of it a hand past the break'); }
  // WHO SAYS NO: five walks of a yard of posts and hedges; one's second part 5 ft up; another's loose part right; a third's loose part 12 ft beside and 3 ft up, a fourth's tied part wrong and so not asked, a loose one with too little seen
  const things = Array.from({ length: 90 }, () => [rnd() * 30, rnd() * 30, 0.5 + rnd() * 1.5]), see = (x0, x1, n, dx = 0, up = 0) => { const st = [], g = []; for (const [x, y, h] of things) if (x >= x0 && x < x1) for (let i = 0; i < n; i++) st.push([x + rnd() * 0.5 + dx, y + rnd() * 0.5, 0.3 + rnd() * h + up]); for (let i = 0; i < n * 250; i++) g.push([x0 + rnd() * (x1 - x0) + dx, rnd() * 30, rnd() * 0.04 + up]); return { stand: voxel(st), ground: voxel(g) }; };
  const Y = (over = {}) => [{ id: 'a', loose: [1], parts: [{ k: 0, ...see(0, 30, 40) }, { k: 1, ...see(0, 30, 40, 0, 1.52) }] }, { id: 'b', loose: [1], parts: [{ k: 0, ...see(0, 30, 40) }, { k: 1, ...see(0, 30, 40) }] }, { id: 'c', loose: [0], parts: [{ k: 0, ...see(0, 30, 40, 3.7, 0.8) }, { k: 1, ...see(0, 30, 40) }] }, { id: 'd', loose: [2], parts: [{ k: 0, ...see(0, 30, 40) }, { k: 1, ...see(8, 14, 40, 3.7) }, { k: 2, ...see(0, 1.5, 40, 3.7, 0.8) }] }, { id: 'e', loose: [], parts: [{ k: 0, ...see(0, 30, 40) }], ...over }];
  const r = saysNo(Y()), of = (id, k) => r.find((x) => x.id === id && x.k === k); T(r.length === 4 && of('a', 1).gone && of('c', 0).gone && !of('b', 1).gone && of('b', 1).share >= KEPT && !of('d', 2).gone && of('d', 2).n < SAID_OF, `who says no: ${JSON.stringify(r)}`);
  // THE WORST FIRST, AND THE REST AGAIN WITHOUT IT: a loose part that is right, asked of two walks one of which is a wrong loose part itself: with that one gone it is borne out better
  { const w = [{ id: 'a', loose: [1], parts: [{ k: 0, ...see(0, 2, 5) }, { k: 1, ...see(0, 30, 40) }] }, { id: 'b', loose: [1], parts: [{ k: 0, ...see(0, 2, 5) }, { k: 1, ...see(0, 30, 60, 0, 1.2) }] }, { id: 'c', loose: [], parts: [{ k: 0, ...see(0, 30, 25) }] }], q = saysNo(w); T(q.find((x) => x.id === 'b').gone && !q.find((x) => x.id === 'a').gone, `the worst alone goes: ${JSON.stringify(q)}`); }
  // TWO LOOSE ONES ON GROUND NOBODY ELSE WALKED, one right and one wrong: they say no to each other alike, and neither goes on the other's word; one tied walk that saw it, and the wrong one goes
  { const w = (id, ...p) => ({ id, loose: p[1]?.[0] ? [1] : [], parts: p.map(([, ...a], k) => ({ k, ...see(...a) })) }), L = [w('a', [0, 0, 6, 40], [1, 10, 30, 40]), w('b', [0, 0, 6, 40], [1, 10, 30, 40, 3.7, 0.8]), w('c', [0, 0, 6, 40])], q = saysNo(L), z = saysNo([...L, w('d', [0, 10, 30, 40])]);
    T(q.length === 2 && q.every((x) => !x.gone) && q.some((x) => x.n >= SAID_OF && x.share < TOLD_NO && x.tied.n < SAID_OF), `neither on the other's word: ${JSON.stringify(q)}`); T(z.filter((x) => x.gone).map((x) => x.id).join() === 'b', `a tied one saw it: ${JSON.stringify(z)}`); }
  // THE WORD: rows 1 and 2 at their bars, and a lot with no such part
  const w1 = (word, flat) => ({ word, ...(word === 'none' || word === 'unsaid' ? {} : { flat, high: 0 }) }), K = (x, y, asked = [{ id: 'a', k: 1, n: 900, share: 0.16, gone: true }]) => ({ asked, loose: [{ id: 'a', k: 1 }], walks: { e: { A: [[], []], B: [x, y], C: [x, y], ms: [0, 0] } } }), l = (n, f, more = []) => [...Array.from({ length: n }, () => w1('right', f)), ...more];
  { const q = K(l(5, 0.2), l(5, 0.2)); q.walks.e.B = [[], []]; T(!ruled(q).go, 'a lot with no corner marked shows nothing of B'); } T(ruled(K(l(5, 0.2), l(5, 0.2126))).go, 'half an inch more is the bar'); T(!ruled(K(l(5, 0.2), l(5, 0.2140))).go, 'and past it no'); T(!ruled(K(l(5, 0.2), l(4, 0.2, [w1('none')]))).go, 'one fewer right'); T(!ruled(K(l(5, 0.2, [w1('none')]), l(5, 0.2, [w1('elsewhere', 4)]))).go, 'one more wrong'); T(ruled(K(l(5, 0.2, [w1('none')]), l(6, 0.2))).go, 'one more right');
  for (const [q, m1] of [[{ id: 'a', k: 1, n: 900, share: 0.41, gone: true }, 'one with 40%'], [{ id: 'a', k: 0, n: 900, share: 0.1, gone: true }, 'one its photos tied']]) T(!ruled(K(l(5, 0.2), l(5, 0.2), [q])).go, m1); { const q = ruled(K([], [], [{ id: 'a', k: 1, n: 900, share: 0.5, gone: false }])); T(q.none && q.go, 'none says no'); }
  { const L = [], k = (id, x) => ({ ...x, rule: '6.94', ids: [id], laid: 5, tied: 9, goes: [] }), [b, a] = Object.values(RUNS).map((x) => x[0]), none = K([], [], []), good = K(l(5, 0.2), l(5, 0.2)); T(together([k(b, none), k(a, good)], (x) => L.push(x)) && /ROWS 1 TO 3 ARE MET/.test(L.at(-1)) && L.some((x) => /NO STRETCH SAYS NO/.test(x)), L.join('\n')); T(!together([k(b, none), k(a, none)], () => {}), 'nothing on either is no word to go live by'); let e = ''; try { together([k(a, good), k(b, none)], () => {}); } catch (x) { e = x.message; } T(/VOID/.test(e), 'the lots the wrong way round'); }
  console.log(`apart: ok (made up: the part 5 ft up agrees in ${pct(of('a', 1).share)} of ${of('a', 1).n} squares, the one 12 ft beside and 3 ft up in ${pct(of('c', 0).share)}, the loose one that is right in ${pct(of('b', 1).share)})`);
}
async function main(a) {
  if (a[0] === '--selftest') selftest(); else if (a[0] === '--write' && a.length > 1) write(a.slice(1)); else if (a[0] === '--read' && a.length === 3) together(a.slice(1).map(json));
  else if (a[0] === '--lift' && a.length > 1) { for (const f of a.slice(1)) { const o = json(f), p = lifted(o); if (p !== o) keep(f, p); } } else if (a.length > 3 && !a[0].startsWith('--')) await bench(a); else throw new Error('--write <dir>... | --lift <onref.json>... | <out.json> <dir>... | --read <second> <first> | --selftest');
}
if (process.argv[1] && import.meta.url === pathToFileURL(process.argv[1]).href) if (process.argv[2] === '--crew') worker(one); else main(process.argv.slice(2)).catch((e) => { console.log(`apart: ${e.message}`); process.exit(1); });
