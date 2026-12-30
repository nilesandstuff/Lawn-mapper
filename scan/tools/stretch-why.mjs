/**
 * WHERE THE WALKS LIE, DO THEY SEE THE SAME THINGS? Every stretch of every laid walk against every other walk, one by one (core session, 2026-12-29).
 * A READING FOR CAUSES, IN NO RULE: docs/TWIN-TUNING.md 6.91 (13) left one stretch read at 11% by the shape though its photos have it in the right place. This says which
 * side is odd (the stretch against each other walk, and those among themselves over the same squares), whether a shift up, down or sideways would mend it, and which way the
 * no's go (it saw a thing where the other saw only ground, or the other way round). READ ONLY: nothing is placed, moved, dropped or kept.
 *
 *   node scan/tools/stretch-why.mjs <raw-<walk> folder, each with the graph's onref.json>...      | --selftest
 *   node scan/tools/stretch-why.mjs --placed <folder of <walk>/onref.json by their photos> <walk> <raw folders>...    ONE walk: where its photos put each stretch against where the graph has it: how far
 *                                      apart, how much agrees at each, with whose HEIGHT (a placing by photos has none; the witness takes one from the ground it lands on, a window at a time)
 *
 * Walk ids, counts, shares, feet up or down; a shift sideways only by how far, never which way.
 */
import { existsSync, readFileSync } from 'node:fs';
import { pathToFileURL } from 'node:url';
import { place, spokenFor, voxel } from '../lib/walkref.js';
import { trackBreaks } from '../lib/hold.js';
import { nearestOf, trackRecs } from './twin-onref.mjs';
import { pointsOf, putBy, WRONG_M } from './shape-witness.mjs';
import { laidWalk, refOfLaid } from './reference-laid.mjs';
import { AS_IS, placeOnShape } from '../lib/refkeep.js';

const FT = 3.28084, SQ = 0.5, TOLD = 60, pct = (v) => `${Math.round(100 * v)}%`;
export const key = (p) => `${Math.floor(p[0] / SQ)},${Math.floor(p[1] / SQ)}`;
export const near = (set) => { const o = new Set(); for (const k of set) { const [x, y] = k.split(',').map(Number); for (let i = -1; i <= 1; i++) for (let j = -1; j <= 1; j++) o.add(`${x + i},${y + j}`); } return o; };
export const cut = (a, set) => ({ stand: a.stand.filter((p) => set.has(key(p))), ground: a.ground.filter((p) => set.has(key(p))) });
const shift = (a, x, y, z) => { const f = (l) => l.map((p) => [p[0] + x, p[1] + y, p[2] + z]); return { stand: f(a.stand), ground: f(a.ground) }; };
const told = (r) => r.yes + r.no;
/** Which way the no's go: a's things where b saw only ground (or other things), and b's where a did */
export function ways(a, b) {
  const one = (X, Y) => { const s = new Map(); for (const p of Y.stand) s.set(key(p), (s.get(key(p)) || 0) + 1); const g = new Set(Y.ground.map(key)), n = new Map(); for (const p of X.stand) n.set(key(p), (n.get(key(p)) || 0) + 1);
    let bare = 0, other = 0; for (const [k, v] of n) { if (v < 3) continue; const st = s.get(k) || 0; if (st >= 2) other++; else if (g.has(k)) bare++; } return { bare, both: other }; };
  return { a: one(a, b), b: one(b, a) };
}
/** The best the share gets by moving a: up or down to 4 ft; sideways to 6 ft at the best of those heights. The LEAST move within 3 points of the best */
export function best(a, b) {
  const s0 = spokenFor(a, b), ups = []; for (let z = -4; z <= 4; z += 0.5) ups.push({ z, r: spokenFor(shift(a, 0, 0, z / FT), b) });
  const ok = (l) => { const v = l.filter((x) => told(x.r) >= TOLD), m = Math.max(...v.map((x) => x.r.share)); return v.filter((x) => x.r.share >= m - 0.03).sort((p, q) => Math.abs(p.z ?? p.d) - Math.abs(q.z ?? q.d))[0] || null; }, up = ok(ups), side = []; if (!up) return { s0, up: null, side: null };
  for (const d of [1, 2, 3, 4.5, 6]) for (let k = 0; k < 8; k++) side.push({ d, r: spokenFor(shift(a, (d / FT) * Math.cos((k * Math.PI) / 4), (d / FT) * Math.sin((k * Math.PI) / 4), up.z / FT), b) });
  return { s0, up, side: ok(side) };
}
/** The middle difference of the ground where both saw it (a over b), ft */
export function groundOff(a, b) {
  const m = (l) => { const o = new Map(); for (const p of l) { const k = key(p); let v = o.get(k); if (!v) o.set(k, (v = [])); v.push(p[2]); } return o; }, md = (v) => [...v].sort((x, y) => x - y)[v.length >> 1], A = m(a.ground), B = m(b.ground), d = [];
  for (const [k, v] of A) if (B.has(k)) d.push((md(v) - md(B.get(k))) * FT); d.sort((x, y) => x - y); return d.length < 20 ? null : { n: d.length, mid: d[d.length >> 1], lo: d[Math.floor(d.length * 0.1)], hi: d[Math.floor(d.length * 0.9)] };
}
/** How high over its own ground nearby (2 m) the standing points are: shares up to 1, 3, 8 ft and over; and those with no ground of its own near */
export function heights(a) {
  const c = (p) => `${Math.floor(p[0] / 2)},${Math.floor(p[1] / 2)}`, g = new Map(); for (const p of a.ground) { const k = c(p); let v = g.get(k); if (!v) g.set(k, (v = [])); v.push(p[2]); }
  const n = [0, 0, 0, 0, 0]; for (const p of a.stand) { const v = g.get(c(p)); if (!v) { n[4]++; continue; } const h = (p[2] - [...v].sort((x, y) => x - y)[v.length >> 1]) * FT; n[h < 1 ? 0 : h < 3 ? 1 : h < 8 ? 2 : 3]++; } return n.map((v) => v / Math.max(1, a.stand.length));
}
/** A walk's stretches where its onref.json (or `other`, one of the same shape) puts them */
export function read(dir, other = null) {
  const o = other?.windows ? other : JSON.parse(readFileSync(`${dir}/onref.json`, 'utf8')), at = nearestOf(o.windows, null), P = pointsOf(dir), J = [...trackBreaks(trackRecs(dir))].sort((a, b) => a - b), part = (m) => { let k = 0; while (k < J.length && J[k] <= m) k++; return k; }, by = new Map();
  for (const n of ['stand', 'ground']) for (const p of P[n]) { const T = at(p[3] || 0); if (!T) continue; const k = part(p[3] || 0), [e, q] = place(T, p[0], p[1]); if (!by.has(k)) by.set(k, { stand: [], ground: [], loose: 0 }); const w = by.get(k); w[n].push([e, q, p[2] * (T.s ?? 1) + (T.up ?? 0)]); if (T.loose) w.loose++; }
  const parts = [...by.entries()].sort((a, b) => a[0] - b[0]).map(([k, w]) => ({ k, stand: voxel(w.stand), ground: voxel(w.ground), loose: w.loose / Math.max(1, w.stand.length + w.ground.length) }));
  return { id: dir.replace(/\/+$/, '').replace(/^.*-/, ''), parts, stand: voxel(parts.flatMap((p) => p.stand)), ground: voxel(parts.flatMap((p) => p.ground)) };
}
export function say(W, out = console.log) {
  for (const w of W) for (const p of w.parts) {
    if (p.stand.length < 150) { out(`WALK ${w.id}, STRETCH ${p.k + 1}: only ${p.stand.length} standing points: passed over.`); continue; }
    const S = near(new Set([...p.stand, ...p.ground].map(key))), O = W.filter((x) => x !== w).map((x) => ({ id: x.id, ...cut(x, S) })), all = { stand: O.flatMap((x) => x.stand), ground: O.flatMap((x) => x.ground) }, r = spokenFor(p, all), h = heights(p);
    out(`WALK ${w.id}, STRETCH ${p.k + 1}: ${pct(r.share)} of ${told(r)} squares agree with all the others together (${r.blind} blind)${p.loose > 0.5 ? '; THE LAYING LEFT IT WHERE IT WAS' : ''}. Its points over its own ground: ${pct(h[0])} under 1 ft, ${pct(h[1])} 1 to 3, ${pct(h[2])} 3 to 8, ${pct(h[3])} over, ${pct(h[4])} with no ground near.`);
    for (const x of O) {
      const b = best(p, x), g = groundOff(p, x), v = ways(p, x); if (told(b.s0) < TOLD) { out(`    on ${x.id}: ${told(b.s0)} squares told: too few.`); continue; }
      out(`    on ${x.id}: ${pct(b.s0.share)} of ${told(b.s0)}. At its best up or down ${b.up ? `${pct(b.up.r.share)} at ${b.up.z} ft` : '-'}, then sideways ${b.side ? `${pct(b.side.r.share)} at ${b.side.d} ft` : '-'}. Its ground over that one's: ${g ? `${g.mid.toFixed(1)} ft (${g.lo.toFixed(1)} to ${g.hi.toFixed(1)}, ${g.n} squares)` : 'too little'}. Its things where that one has only ground ${v.a.bare}, has things too ${v.a.both}; that one's where it has only ground ${v.b.bare}, things too ${v.b.both}.`);
    }
    const am = []; for (let i = 0; i < O.length; i++) for (let j = i + 1; j < O.length; j++) { const q = spokenFor({ stand: voxel(O[i].stand), ground: O[i].ground }, O[j]); if (told(q) >= TOLD) am.push(`${O[i].id.slice(-4)} and ${O[j].id.slice(-4)} ${pct(q.share)} of ${told(q)}`); }
    out(`    THE OTHERS AMONG THEMSELVES in the same squares: ${am.join('; ') || 'too little to tell'}.`);
  }
}
/** One walk's stretches where its photos put them (P) against where the graph has them (G): the place and the height told apart */
export function twoPlaces({ pts, P, G, breaks, ref, out = console.log, id = '' }) {
  const J = [...breaks].sort((a, b) => a - b), part = (m) => { let k = 0; while (k < J.length && J[k] <= m) k++; return k; }, md = (v) => (v.length ? [...v].sort((x, y) => x - y)[v.length >> 1] : null), had = { stand: [], ground: [] };
  for (const n of ['stand', 'ground']) for (let i = 0; i + 2 < ref[n].length; i += 3) had[n].push([ref[n][i], ref[n][i + 1], ref[n][i + 2]]);
  const at = nearestOf(P.windows, null), as = nearestOf(G.windows, null), put = putBy(pts, P), R = { ...ref, P: AS_IS, phone: null }, res = placeOnShape(R, put, [], breaks, { T0: AS_IS }), byK = new Map(), said = [];
  const lay = (p, T, up) => { const [e, n] = place(T, p[0], p[1]); return [e, n, p[2] * (T.s ?? 1) + up]; };
  for (const n of ['stand', 'ground']) for (const p of pts[n]) { const o = p[3] || 0, a = at(o), g = as(o); if (!a || !g) continue; const k = part(o); let w = byK.get(k); if (!w) byK.set(k, (w = { g: { stand: [], ground: [] }, p: { stand: [], ground: [] }, raw: { stand: [], ground: [] }, d: [], t: [] }));
    const x = lay(p, g, g.up ?? 0), y = lay(p, a, g.up ?? 0); w.g[n].push(x); w.p[n].push(y); w.raw[n].push(lay(p, a, 0)); if (n === 'stand') { w.d.push(Math.hypot(x[0] - y[0], x[1] - y[1]) * FT); w.t.push(Math.abs((((a.theta - g.theta) * 180) / Math.PI + 540) % 360 - 180)); } }
  for (const [k, w] of [...byK.entries()].sort((a, b) => a[0] - b[0])) {
    const v = (a) => ({ stand: voxel(a.stand), ground: voxel(a.ground) }), g = spokenFor(v(w.g), had), p = v(w.p), b = best(p, had), go = groundOff(p, had), wins = res.windows.filter((x) => x.k === k && x.part.stand.length);
    // the height each window was given by the ground it landed on, against the graph's own there
    const h = wins.map((x) => { const T = as(x.c); return x.T && T ? ((x.f.tz || 0) - (T.up ?? 0)) * FT : null; }).filter((x) => x != null), mv = wins.filter((x) => x.T).map((x) => { const m = [md(x.part.stand.map((q) => q[0])), md(x.part.stand.map((q) => q[1]))], q = place(x.T, ...m); return Math.hypot(q[0] - m[0], q[1] - m[1]) * FT; }), d = md(w.d) ?? 0;
    said.push({ k, ft: d, graph: g.share, photos: b.s0.share, h }); out(`  ${id} STRETCH ${k + 1}: its photos put it ${d.toFixed(1)} ft (${(Math.max(...[0.1, 0.9].map((q) => [...w.d].sort((x, y) => x - y)[Math.floor(q * w.d.length)] ?? 0))).toFixed(1)} on 90%) and ${(md(w.t) ?? 0).toFixed(1)} degrees from where the graph has it${d > WRONG_M * FT ? ': TWO PLACES' : ''}. With the graph's heights at both: ${pct(g.share)} of ${told(g)} squares agree where the graph has it, ${pct(b.s0.share)} of ${told(b.s0)} where its photos do (its best there up or down ${b.up ? `${pct(b.up.r.share)} at ${b.up.z} ft` : '-'}, then sideways ${b.side ? `${pct(b.side.r.share)} at ${b.side.d} ft` : '-'}); its ground there over theirs ${go ? `${go.mid.toFixed(1)} ft (${go.lo.toFixed(1)} to ${go.hi.toFixed(1)}, ${go.n} squares)` : 'too little'}.`);
    out(`      As the witness makes it good: ${mv.length} of ${wins.length} windows matched, moved ${mv.length ? md(mv).toFixed(1) : '-'} ft; the height the ground gave them over the graph's: ${h.map((x) => x.toFixed(1)).join(', ') || '-'} ft.`);
  }
  return said;
}
function selftest() {
  let s = 7; const rnd = () => ((s = (s * 16807) % 2147483647) / 2147483647), yard = (n) => { const st = [], g = []; for (let i = 0; i < 60; i++) { const x = (i % 10) * 3.1, y = Math.floor(i / 10) * 3.1; for (let k = 0; k < n; k++) st.push([x + rnd() * 0.4, y + rnd() * 0.4, rnd() * 0.7]); } for (let i = 0; i < 9000; i++) g.push([rnd() * 32, rnd() * 20, rnd() * 0.05]); return { stand: voxel(st), ground: voxel(g) }; };
  const A = yard(40); s = 99; const B = yard(40), b = best(shift(A, 0, 0, 2 / FT), B), g = groundOff(shift(A, 0, 0, 2 / FT), B), off = best(shift(A, 3 / FT, 0, 0), B), v = ways(A, { stand: [], ground: B.ground });
  const t = (c, m) => { if (!c) { console.log(`FAILED: ${m}`); process.exit(1); } }; t(spokenFor(A, B).share > 0.8, 'the same yard agrees'); t(Math.abs(b.up.z + 2) <= 1 && b.up.r.share > 0.8 && b.s0.share < b.up.r.share - 0.1, `2 ft up is found: ${b.up.z}`); t(Math.abs(g.mid - 2) < 0.2, 'the ground says 2 ft'); t(Math.abs(off.side.d - 3) <= 1 && off.side.r.share > off.s0.share + 0.3, `3 ft sideways is found: ${off.side.d}, ${off.side.r.share} from ${off.s0.share}`); t(v.a.bare > 50 && v.a.both === 0 && v.b.bare === 0, 'which way the no goes');
  const L = []; say([{ id: 'one', parts: [{ k: 0, ...A, loose: 0 }], ...A }, { id: 'two', parts: [{ k: 0, ...B, loose: 0 }], ...B }], (l) => L.push(l)); t(L.length === 6 && /on two: /.test(L[1]), 'the lines'); 
  // (one walk of two stretches, the second put 12 ft off by its photos: told so, and the graph's place is the one that agrees)
  const on = (a) => ({ stand: a.stand.map((p) => [...p, p[1] < 9 ? 10 : 80]), ground: a.ground.map((p) => [...p, p[1] < 9 ? 10 : 80]) }), I = { theta: 0, tx: 0, ty: 0, s: 1 }, flat3 = (l) => Float32Array.from(l.flat()), Q = []; const two = twoPlaces({ pts: on(A), breaks: [45], ref: { stand: flat3(B.stand), ground: flat3(B.ground) }, G: { windows: [{ c: 10, M: I, up: 0 }, { c: 80, M: I, up: 0 }] }, P: { windows: [{ c: 10, M: I }, { c: 80, M: { ...I, tx: 5 / FT, ty: 4 / FT } }] }, out: (l) => Q.push(l) });
  t(two.length === 2 && two[0].ft < 0.1 && two[0].photos > 0.7 && Math.abs(two[1].ft - Math.hypot(5, 4)) < 0.1 && two[1].photos < two[1].graph - 0.3 && /TWO PLACES/.test(Q[2]), `two places: ${JSON.stringify(two)}`);
  console.log('stretch-why: ok');
}
if (process.argv[1] && import.meta.url === pathToFileURL(process.argv[1]).href) { const d = process.argv.slice(2); if (d[0] === '--selftest') selftest(); else if (d[0] === '--placed' && d.length > 5) {
    const [, from, id, ...dirs] = d, own = dirs.find((x) => x.endsWith(`raw-${id}`)), W = dirs.filter((x) => x !== own).map(laidWalk).filter((w) => !w.held), P = JSON.parse(readFileSync(`${from}/${id}/onref.json`, 'utf8')), G = JSON.parse(readFileSync(`${own}/onref.json`, 'utf8'));
    console.log(`WALK ${id}, on the shape of ${W.length} others:`); twoPlaces({ pts: pointsOf(own), P, G, breaks: trackBreaks(trackRecs(own)), ref: refOfLaid(W), id });
  } else if (d.length < 3 || !d.every((x) => existsSync(`${x}/onref.json`))) { console.log('stretch-why: three walks or more, each with its onref.json'); process.exit(1); } else { const W = d.map(read); for (const w of W) console.log(`${w.id}: ${w.parts.length} stretches, ${w.stand.length} standing points, ${w.ground.length} of ground.`); say(W); } }
