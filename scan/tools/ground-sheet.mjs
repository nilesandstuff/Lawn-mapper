/**
 * THE GROUND OF THE 3D VIEW AS ONE SURFACE: STEP 0, by the kept maps' dot files alone (core session, 2027-01-01; the rule,
 * frozen before any run: docs/TWIN-TUNING.md 6.122 (3)). Bench only. The rule of the surface itself is scan/public/ground-sheet.js's
 * and is not said again here; no lidar is read, and no map's file is written.
 *
 *   node scan/tools/ground-sheet.mjs <folder for what is drawn> [--alone] [--level] [--leave <walk>[+<walk>..]] <name>=<mapcloud.bin> [...]
 *
 * The first map named stands for the live one, the second for the bundle, any after them are told and decide nothing.
 * Of a map that holds, the heights its dots are drawn at are written out for the twin to be asked of (ground_sheet_judge.py), with
 * said.json. --level (6.128): of such a map the surface besides whose pieces are made by the dots drawn whole alone, the faint ones pressed but
 * without a say, asked the same bars and written out as <map>-bold, for ground_sheet_level.py; no word of the map hangs on it. --alone: the lot has no twin, so step 0 is all it is asked, and whether a page is built hangs on the other lot. Printed: counts, shares and inches; no place, no walk's name.
 */
import { mkdirSync, readFileSync, writeFileSync } from 'node:fs';
import { join as path } from 'node:path';
import { gunzipSync } from 'node:zlib';
import { parseTogether } from '../public/together-file.js';
import { RULE, MAKES, NAMED, LEFT, sortDots, squaresOf, middles, joined, heightAt, pressed, drawn, groundSheet, plates } from '../public/ground-sheet.js';

const IN = 2.54;
// 6.122 (3)
export const BARS = Object.freeze({
  pressed: 0.85, squares: 0.75,          // S1: of the dots that make pieces; of the square feet holding one
  bump80: 1.5, bump95: 4,                // S2: in
  crack: 2, cracks: 0.05,                // S2: a side drawn so far apart (in) is a crack; the share of the sides two pieces share
  left: 0.75, each: 300, walks: 2 / 3, least: 2,      // S3: of the single dots; squares a walk must share to be counted; the share of the walks that must hold, and how many there must be
  enough: 1000,                          // squares with a ground dot, for S1 and S2 to be told
  narrow: 4, seed: 6121,                 // (4): D3's one second try, in; the lot by which the null's one dot is drawn
});
const UNREAD = '1798409126535';          // the walk kept unread (docs/TWIN-TUNING.md 6.118 (8)): a file that holds it is not read without leave=
const FAINT = 100;                       // under this share (of 200) the page draws a dot small and dark (together-view.js `weak`)
const num = (v) => Math.round(v).toLocaleString('en-US'), pc = (v) => (Number.isFinite(v) ? `${(100 * v).toFixed(1)}%` : 'none'), rate = (a, b) => (b ? a / b : NaN);

/** A number beside its bar: one figure more, and again, where the figures shown would say other than the bar does */
export function beside(x, must, up = false, d = 2, by = 1) {
  const ok = up ? x >= must - 1e-9 : x <= must + 1e-9; let s;
  for (let k = d; k <= d + 5; k++) { s = (x * by).toFixed(k); const y = Number(s) / by; if ((up ? y >= must - 1e-9 : y <= must + 1e-9) === ok) break; }
  return s;
}
export function quantiles(v, qs) {
  const a = Float64Array.from(v).sort(), n = a.length;
  return qs.map((q) => { if (!n) return NaN; const t = q * (n - 1), i = Math.floor(t); return a[i] + (a[Math.min(n - 1, i + 1)] - a[i]) * (t - i); });
}
/** Millions of lengths told by how many fall in each two hundredth of an inch, to 300 in */
class Bins {
  constructor() { this.b = new Float64Array(60001); this.n = 0; }
  add(x) { this.b[Math.min(60000, Math.floor(x * 200))]++; this.n++; }
  take(o) { for (let i = 0; i < this.b.length; i++) this.b[i] += o.b[i]; this.n += o.n; }
  at(q) { if (!this.n) return NaN; let s = 0; for (let i = 0; i < this.b.length; i++) { const t = s + this.b[i]; if (t >= q * this.n && this.b[i]) return (i + (q * this.n - s) / this.b[i]) / 200; s = t; } return 300; }
}
const word = (ok, enough = true) => (!enough ? 'NOT TOLD' : ok ? 'HOLDS' : 'FAILS');

/** How a surface lies, in inches: each piece's height (the mean of its corners) off the mean of its neighbours' by opposite pairs; and the share of the sides two pieces share that are drawn `crack` apart or more at their middle */
export function rough(corner, w, h) {
  const mean = (c) => (corner[c * 4] + corner[c * 4 + 1] + corner[c * 4 + 2] + corner[c * 4 + 3]) / 4, z = (r, c) => (r < 0 || c < 0 || r >= h || c >= w ? NaN : mean(r * w + c)), off = []; let sides = 0, cracks = 0;
  const side = (a, i, j, b, k, l) => { const d = Math.abs(corner[a * 4 + i] + corner[a * 4 + j] - corner[b * 4 + k] - corner[b * 4 + l]) / 2; if (Number.isNaN(d)) return; sides++; if (d > BARS.crack * IN) cracks++; };
  for (let r = 0; r < h; r++) for (let c = 0; c < w; c++) {
    const m = z(r, c), a = r * w + c; if (Number.isNaN(m)) continue;
    if (c + 1 < w) side(a, 1, 3, a + 1, 0, 2); if (r + 1 < h) side(a, 2, 3, a + w, 0, 1);
    const p = [(z(r, c - 1) + z(r, c + 1)) / 2, (z(r - 1, c) + z(r + 1, c)) / 2].filter((v) => !Number.isNaN(v));
    if (p.length) off.push(Math.abs(m - p.reduce((s, v) => s + v, 0) / p.length) / IN);
  }
  const [b80, b95] = quantiles(off, [0.8, 0.95]); return { b80, b95, cracks: rate(cracks, sides), sides, asked: off.length };
}
/** The pieces as loose tiles at their middles, nothing joined */
const flat = (mid) => { const o = new Float32Array(mid.length * 4); for (let i = 0; i < o.length; i++) o[i] = mid[i >> 2]; return o; };

/** S3, A WALK LEFT OUT: in every square foot where that walk has a piece of its own and the others have one, how far the others' surface stands off that walk's middle, and how far the others' single dots do. Only dots that would be pressed are asked (one that stays is drawn as it was, and a walk 5 ft too high would make the single dots look bad by itself); each is taken to the square's middle by the surface's own fall, so that a bank is not held against it. The walk's own middles are of ALL its dots, whoever has a say in the surface (6.128): made of those the other walks bear out alone, they would agree with the others by how they were picked */
export function leftOut(T, S, asked, wide = false) {
  const { w, h } = T.hdr.grid, run = asked.map((q) => [T.walks[q].start, T.walks[q].start + T.walks[q].n]), all = { surf: new Bins(), dots: new Bins(), bold: new Bins() }, each = [];
  for (let k = 0; k < run.length && run.length > 1; k++) {
    const own = middles(T, { ...S, voters: null }, { runs: [run[k]], wide }).mid, rest = run.filter((_, j) => j !== k), co = joined(middles(T, S, { runs: rest, wide }).mid, w, h), surf = new Bins(), dots = new Bins(), bold = new Bins(), mid = new Float32Array(w * h).fill(NaN);
    for (let c = 0; c < mid.length; c++) { const m = heightAt(co, c, 0.5, 0.5); if (Number.isNaN(m) || Number.isNaN(own[c])) continue; mid[c] = m; surf.add(Math.abs(m - own[c]) / IN); }
    for (const [a, b] of rest) for (let i = a; i < b; i++) { const c = S.sq[i]; if (S.sort[i] !== MAKES || c < 0 || Number.isNaN(mid[c])) continue; const e = T.pos[i * 3 + 2] - heightAt(co, c, S.u[i], S.v[i]), d = Math.abs(e + mid[c] - own[c]) / IN; if (Math.abs(e) > RULE.near * IN) continue; dots.add(d); if (T.asked[i] >= FAINT) bold.add(d); }
    all.surf.take(surf); all.dots.take(dots); all.bold.take(bold); each.push({ squares: surf.n, ratio: surf.at(0.8) / dots.at(0.8) });
  }
  const has = each.filter((e) => e.squares >= BARS.each), good = has.filter((e) => e.ratio <= BARS.left + 1e-9).length;
  return { surf: all.surf.at(0.8), dots: all.dots.at(0.8), bold: all.bold.at(0.8), ratio: all.surf.at(0.8) / all.dots.at(0.8), each, has: has.length, good, word: word(all.surf.at(0.8) <= BARS.left * all.dots.at(0.8) + 1e-9 && good >= BARS.walks * has.length - 1e-9, has.length >= BARS.least) };
}

/** STEP 0 of one map by one form. out: numbers of the walks that are not asked */
export function stepZero(T, out = [], wide = false, voters = null) {
  const G = groundSheet(T, { out, wide, voters }), { w, h } = G, n = G.sort.length, C = w * h, asked = T.walks.map((_, q) => q).filter((q) => !out.includes(q) && T.walks[q].n), N = { kept: 0, makes: 0, named: 0, outside: 0, pressed: 0, namedPressed: 0, near: 0, nearPressed: 0, over: 0, under: 0, none: 0, faint: 0 }, had = new Uint8Array(C), seen = [[1, 2], [3, 9], [10, 255]].map(([a, b]) => ({ a, b, n: 0, on: 0 }));
  for (let i = 0; i < n; i++) {
    const s = G.sort[i]; if (s === LEFT) continue; N.kept++;
    const c = G.sq[i], d = c < 0 ? NaN : (T.pos[i * 3 + 2] - heightAt(G.corner, c, G.u[i], G.v[i])) / IN;
    if (s === MAKES) { N.makes++; if (c >= 0) had[c] = 1; if (T.asked[i] < FAINT) N.faint++; if (c < 0) N.outside++; if (G.on[i]) N.pressed++; else if (Number.isNaN(d)) N.none++; else if (d > 0) N.over++; else N.under++; for (const b of seen) if (T.seen[i] >= b.a && T.seen[i] <= b.b) { b.n++; b.on += G.on[i]; } }
    else if (s === NAMED) { N.named++; N.namedPressed += G.on[i]; }
    if ((s === MAKES || s === NAMED) && [1, 3, 4].includes(T.col[i * 4 + 3]) && Math.abs(d) <= 24) { N.near++; N.nearPressed += G.on[i]; }
  }
  let holds = 0, pieces = 0, two = 0; const thick = [];
  for (let c = 0; c < C; c++) { if (had[c]) holds++; if (!Number.isNaN(G.mid[c])) pieces++; else if (G.many[c] >= RULE.least) two++; if (!Number.isNaN(G.thick[c])) thick.push(G.thick[c] / IN); }
  const P = plates(T, G), R = rough(G.corner, w, h), plain = rough(flat(G.mid), w, h), L = leftOut(T, G, asked, wide), enough = holds >= BARS.enough, a = rate(N.pressed, N.makes), b = rate(pieces, holds);
  const S1 = word(a >= BARS.pressed - 1e-9 && b >= BARS.squares - 1e-9, enough), S2 = word(R.b80 <= BARS.bump80 + 1e-9 && R.b95 <= BARS.bump95 + 1e-9 && R.cracks <= BARS.cracks + 1e-9, enough && R.asked > 0), W = { S1, S2, S3: L.word }, v = Object.values(W);
  return { G, N, seen, holds, pieces, two, bare: pieces - P.reduce((s, x) => s + x, 0), thick: quantiles(thick, [0.5])[0], a, b, R, plain, L, W, walks: asked.length, wide, word: v.includes('FAILS') ? 'FAILS' : S1 === 'NOT TOLD' ? 'NOT TOLD' : 'HOLDS' };
}

/** THE NULL of D2: every piece at the height of ONE of its square's dots, drawn by lot, joined alike; the same dots pressed on it (on: those of the surface it stands beside) */
export function byLot(T, G, join, on) {
  let s = BARS.seed >>> 0; const lot = () => { s = (s + 0x6d2b79f5) | 0; let t = Math.imul(s ^ (s >>> 15), 1 | s); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; };
  const one = new Float32Array(G.mid.length).fill(NaN), k = new Int32Array(G.mid.length);
  for (let i = 0; i < G.sort.length; i++) { const c = G.sq[i]; if (G.sort[i] === MAKES && c >= 0 && !Number.isNaN(G.mid[c]) && (!G.voters || G.voters[i]) && lot() * ++k[c] < 1) one[c] = T.pos[i * 3 + 2]; }
  return drawn(T, G, on, joined(one, G.w, G.h, join));
}

/** A file of dots, or why it cannot be read, in plain words */
export function readDots(file) {
  let T; const no = (why) => { throw new Error(`NOT A FILE THIS CAN READ: ${why}`); };
  let b; try { b = gunzipSync(readFileSync(file)); } catch { no('not there, or not zipped as the map writes it'); }
  let hdr; try { hdr = JSON.parse(b.subarray(8, 8 + b.readUInt32LE(4)).toString()); } catch { no('no header'); }
  if (b.subarray(0, 4).toString() !== 'MCL1' || !(hdr.n > 0) || !hdr.grid || !hdr.middle) no('another shape than the file of every walk together');
  if (!Array.isArray(hdr.walks) || !hdr.walks.length || !hdr.walks.every((w) => w.id && Number.isInteger(w.n)) || hdr.walks.reduce((s, w) => s + w.n, 0) !== hdr.n) no('its header does not say which dots are which walk\'s');
  if (!hdr.asked || !hdr.over || !hdr.seen) no('its dots were never asked of the other looks (made without asked-share), so what the page draws faint is not known');
  if (Math.abs(hdr.grid.cellM - 0.3048) > 1e-6) no('its grid is not in feet');
  const up = (k) => k + ((4 - (k % 4)) % 4), cells = hdr.grid.w * hdr.grid.h; if (b.length < up(8 + b.readUInt32LE(4)) + up(hdr.n * 6) + 2 * up(cells) + 4 * up(hdr.n) + hdr.n * 4) no('it ends too soon');
  try { T = parseTogether(b.buffer.slice(b.byteOffset, b.byteOffset + b.length)); } catch { no('another shape than the file of every walk together'); }
  return T;
}
/** Which walks are not asked -> their numbers. The walk kept unread stops a file that holds it, unless it is named */
export function leftWalks(T, leave) {
  if (T.walks.some((w) => String(w.id) === UNREAD) && !leave.includes(UNREAD)) throw new Error('REFUSED: this map holds the walk kept unread (docs/TWIN-TUNING.md 6.118 (8)), and leave= does not name it: nothing counted');
  return T.walks.flatMap((w, q) => (leave.includes(String(w.id)) ? [q] : []));
}

const npy = (file, a, shape = [a.length]) => { const kind = { Uint8Array: '|u1', Int16Array: '<i2', Int32Array: '<i4', Float32Array: '<f4' }[a.constructor.name]; let t = `{'descr': '${kind}', 'fortran_order': False, 'shape': (${shape.join(', ')},), }`; t += ' '.repeat((64 - ((10 + t.length + 1) % 64)) % 64) + '\n'; const l = Buffer.alloc(2); l.writeUInt16LE(t.length); writeFileSync(file, Buffer.concat([Buffer.from([0x93]), Buffer.from('NUMPY'), Buffer.from([1, 0]), l, Buffer.from(t, 'latin1'), Buffer.from(a.buffer, a.byteOffset, a.byteLength)])); };

/** The lines of one map's step 0 */
export function told(name, role, r, say) {
  const { N, R, plain: p, L, W } = r, at = `  ${name}, ${r.wide ? 'THE SECOND FORM (3 x 3 ft)' : role}`, f = (x) => (Number.isFinite(x) ? x.toFixed(2) : 'none');
  say(`${at}: ${num(N.kept)} dots of ${r.walks} walks. GROUND DOTS: used as ground and not named a thing ${num(N.makes)}; not used, and named turf, porous or paved ${num(N.named)}. Square feet holding one of the first ${num(r.holds)}, with a piece ${num(r.pieces)}; a square's dots are ${f(r.thick)} in thick (10th to 90th, the usual square).`);
  say(`${at}: S1 REACH: ${beside(r.a, BARS.pressed, true, 1, 100)}% of the ground dots that make pieces are pressed (must: ${100 * BARS.pressed} or more), a piece on ${beside(r.b, BARS.squares, true, 1, 100)}% of the square feet holding one (must: ${100 * BARS.squares} or more; ${num(r.holds)} squares, ${num(BARS.enough)} asked): ${W.S1}`);
  say(`${at}: S2 SMOOTH, as drawn: a piece off its neighbours ${beside(R.b80, BARS.bump80)} in at 80 (must: ${BARS.bump80} or less) and ${beside(R.b95, BARS.bump95)} at 95 (must: ${BARS.bump95} or less), ${num(R.asked)} pieces; sides drawn over ${BARS.crack} in apart ${beside(R.cracks, BARS.cracks, false, 1, 100)}% of ${num(R.sides)} (must: ${100 * BARS.cracks} or less): ${W.S2}. In no rule, the same before joining: ${f(p.b80)}, ${f(p.b95)}, ${pc(p.cracks)}.`);
  say(`${at}: S3 A WALK LEFT OUT: the others' surface ${f(L.surf)} in off that walk's own middles at 80, their single dots, those the surface would move, ${f(L.dots)}: ${beside(L.ratio, BARS.left)} of it (must: ${BARS.left} or less); walks with ${BARS.each} shared squares that hold by themselves ${L.good} of ${L.has} (must: two thirds, of ${BARS.least} or more): ${W.S3}. By walk, in the file's order: ${L.each.map((e) => (e.squares >= BARS.each ? e.ratio.toFixed(2) : `(${e.squares} squares)`)).join(', ') || 'one walk alone'}. In no rule: against those of them that are not faint (${f(L.bold)} in) ${f(L.surf / L.bold)}.`);
  say(`${at}: TOLD, in no rule: squares with dots enough and no piece, for they lie on two floors or scatter too widely ${num(r.two)} (${pc(rate(r.two, r.holds))}); ground dots left as they lie: over ${RULE.near} in above a piece ${num(N.over)}, below ${num(N.under)}, in a square with no piece ${num(N.none)} (${num(N.outside)} of them off the grid). Pressed, by how many pictures saw the foot round it: ${r.seen.map((b) => `${b.a}${b.b === 255 ? ' or more' : ` to ${b.b}`} ${pc(rate(b.on, b.n))} of ${num(b.n)}`).join('; ')}. Pieces with no plate, for 5 ground dots or more lie a foot under them: ${num(r.bare)}.`);
  say(`${at}: TOLD, in no rule: of the dots named ground and not used, pressed ${pc(rate(N.namedPressed, N.named))}; of all dots named turf, porous or paved within 24 in over or under a piece, pressed ${pc(rate(N.nearPressed, N.near))} of ${num(N.near)}: the rest hang over the clean floor or lie under it.`);
  say(`${at}: STEP 0: ${r.word}${W.S3 === 'NOT TOLD' && r.word === 'HOLDS' ? ' (S3 not told: it neither passes nor stops, and is said beside the choice)' : ''}.`);
}

/** What a surface is, written out for the twin to be asked of -> how it stands joined each way. at: the surface's own height at each dot besides (cm, NaN where there is none) */
function laidOut(d, T, r, at = false) {
  const { G } = r, C = G.w * G.h, join = {}; mkdirSync(d, { recursive: true }); const put = (nm, a, s) => npy(path(d, `${nm}.npy`), a, s), faint = new Uint8Array(G.sort.length); for (let i = 0; i < faint.length; i++) faint[i] = T.asked[i] < FAINT ? 1 : 0;
  put('sort', G.sort); put('faint', faint);
  put('mid', r.wide ? middles(T, G).mid : G.mid, [G.h, G.w]);      // (D3's plain middles are those of the single square foot in BOTH forms: the 3 x 3 ft ones have smoothed a step away already, and held to them no form could be seen to swallow one)
  for (const j of [RULE.join, BARS.narrow]) {
    const co = j === RULE.join ? G.corner : joined(G.mid, G.w, G.h, j), on = j === RULE.join ? G.on : pressed(T, G, co), ce = new Float32Array(C); for (let c = 0; c < C; c++) ce[c] = heightAt(co, c, 0.5, 0.5);
    let makes = 0, laid = 0; for (let i = 0; i < on.length; i++) if (G.sort[i] === MAKES) { makes++; laid += on[i]; }
    const q = rough(co, G.w, G.h), reach = rate(laid, makes); join[`join${j}`] = { b80: q.b80, b95: q.b95, cracks: q.cracks, reach, holds: reach >= BARS.pressed - 1e-9 && q.b80 <= BARS.bump80 + 1e-9 && q.b95 <= BARS.bump95 + 1e-9 && q.cracks <= BARS.cracks + 1e-9 };
    put(`on${j}`, on); put(`z${j}`, j === RULE.join ? G.z : drawn(T, G, on, co)); put(`null${j}`, byLot(T, G, j, on)); put(`centre${j}`, ce, [G.h, G.w]);
  }
  if (at) { const a = new Float32Array(G.sort.length).fill(NaN); for (let i = 0; i < a.length; i++) if (G.sq[i] >= 0) a[i] = heightAt(G.corner, G.sq[i], G.u[i], G.v[i]); put('at', a); put('sq', G.sq); }
  return join;
}

/** The whole of step 0 -> what it says, map by map */
export function main(dir, leave, maps, say = console.log, alone = false, level = false) {
  say('THE GROUND DRAWN AS ONE SURFACE, STEP 0, by the dot files alone (docs/TWIN-TUNING.md 6.122 (3), frozen before this run; no lidar and no twin is read, and no map changes):');
  if (new Set(maps.map((m) => m[0])).size < maps.length) throw new Error('REFUSED: a map is named twice');
  // every header before any count
  const files = maps.map(([name, file]) => { const T = readDots(file); return { name, file, out: leftWalks(T, leave), truer: Boolean(T.hdr.under || T.hdr.heights) }; }), said = []; mkdirSync(dir, { recursive: true });
  files.forEach(({ name, file, out, truer }, k) => {
    const T = readDots(file), role = k === 0 ? 'AS LIVE' : k === 1 ? 'THE BUNDLE' : 'TOLD ALONE';
    say(`  ${name}: taken ${k === 0 ? 'as the live map' : k === 1 ? 'as the bundle' : 'as told alone'}; its header says it was made with ${truer ? 'the truer ground' : 'today\'s ground'}${(k === 0 && truer) || (k === 1 && !truer) ? ', WHICH IS NOT WHAT THAT PLACE IS FOR: are the maps named in their order?' : ''}. Left out before anything is counted: ${out.length} of ${T.walks.length} walks${leave.length > out.length ? ' (a walk named in leave= is not in this map)' : ''}.`);
    let r = stepZero(T, out); told(name, role, r, say);
    if (r.W.S2 === 'FAILS' && r.W.S1 !== 'FAILS' && r.W.S3 !== 'FAILS') { r = stepZero(T, out, true); told(name, role, r, say); }
    const o = { name, role, truer, word: r.word, wide: r.wide, bars: r.W, grid: T.hdr.grid, middle: T.hdr.middle }; said.push(o);
    if (r.word === 'FAILS' || r.word === 'NOT TOLD') return;
    const d = path(dir, name); Object.assign(o, laidOut(d, T, r, level));
    if (!level) return;
    const V = new Uint8Array(T.hdr.n); for (let i = 0; i < V.length; i++) V[i] = T.asked[i] >= FAINT ? 1 : 0;
    const b = stepZero(T, out, r.wide, V), nm = `${name}-bold`; say(`  ${name}: BESIDE IT (docs/TWIN-TUNING.md 6.128), in no word of this map: the surface whose pieces the dots drawn whole make alone; the faint ones are pressed on it and have no say.`); told(nm, 'THE BOLD ALONE', b, say);
    o.bold = { name: nm, role: 'THE BOLD ALONE', truer, word: b.word, wide: b.wide, bars: b.W, grid: T.hdr.grid, middle: T.hdr.middle, ...laidOut(path(dir, nm), T, b, true) };
  });
  const two = said.slice(0, 2), ask = two.some((o) => o.word === 'HOLDS'), f = (x) => two.find((o) => o.role === x)?.word;
  const here = two.filter((o) => o.word === 'HOLDS').map((o) => (o.role === 'AS LIVE' ? 'a file made as the live map is' : 'a file made with the truer ground')).join(' and for ');
  say(`STEP 0, THE WORD: as live ${f('AS LIVE')}${two[1] ? `, the bundle ${f('THE BUNDLE')}` : ', no bundle named'}. ${alone ? `NO TWIN IS NAMED, so this is read as the lot that has none: whether a page is built hangs on the other lot's run alone. ${here ? `If that run lets it, the choice shows on this lot for ${here}` : 'This lot does not get the choice'} (6.122 (6)).` : ask ? 'A map that holds goes on.' : two.every((o) => o.word === 'FAILS') ? 'CLOSED (6.122 (3)): the twin is not asked and no page is built.' : 'NOTHING GOES ON: the twin is not asked.'}`);
  writeFileSync(path(dir, 'said.json'), JSON.stringify({ rule: '6.122', alone, ask, join: RULE.join, narrow: BARS.narrow, maps: said }));
  return { ask, said };
}

if (process.argv[1] && import.meta.url === new URL(`file://${process.argv[1]}`).href) {
  const [dir, ...a] = process.argv.slice(2), leave = [], maps = []; let alone = false, level = false; for (let i = 0; i < a.length; i++) { if (a[i] === '--leave') leave.push(...a[++i].split('+')); else if (a[i] === '--alone') alone = true; else if (a[i] === '--level') level = true; else maps.push([a[i].slice(0, a[i].indexOf('=')), a[i].slice(a[i].indexOf('=') + 1)]); }
  if (!dir || !maps.length) { console.log('ground-sheet.mjs <folder> [--alone] [--level] [--leave <walk>] <name>=<mapcloud.bin> ...'); process.exit(1); }
  try { main(dir, leave, maps, console.log, alone, level); } catch (e) { console.log(/^(NOT A FILE|REFUSED)/.test(e.message) ? e.message : `IT STOPPED: ${e.name}, line ${(e.stack.match(/ground-sheet\.mjs:(\d+)/) || [])[1] || '?'}`); process.exit(1); }
}
