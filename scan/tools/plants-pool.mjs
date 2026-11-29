/**
 * THE PLANTS OF EVERY WALK ON A MAP, AS ONE (core session, 2026-11-26). The owner, 2026-11-25: "Each walk should be an
 * update to both the reference (when it's a good walk) and the fused map", and the reference is "the accumulation of
 * every walk without the uncertain parts". Until now the newest walk's plants REPLACED the last walk's
 * (plants-keep.mjs). Here several walks' plants-map.json (scan/tools/plants.py: each on the map's own square feet, by
 * its own agreeing corners) become one of the same shape, so the page, the map's record and the fusing read it as
 * they read one walk's:
 *
 *   boxes     a square foot's plant is KEPT when the walks that saw plant there are a third or more of the walks that
 *             spoke about it (OUTVOTE, below), two of them at the least, or when one walk did and no other walk saw
 *             open air through it (the lowest low, the highest high); the rest is the uncertain part and is left out.
 *             A walk speaks against a plant when the air it saw open (`seen` from the ground, `clearHigh` above 8 ft,
 *             the air empty in any season) holds the plant's middle height.
 *   seen      the open air from the ground up, per 2 ft square: the most any walk saw, but never claimed higher than
 *             the lowest plant kept in that square.
 *   seenHigh, clearHigh   one band a square: the longest any walk claimed, cut so it never passes through a kept plant.
 *
 *   node scan/tools/plants-pool.mjs <out dir> <walk dir> <walk dir>...   (newest walk first)
 *
 * Counts only: no places.
 */
import { readFileSync, writeFileSync, existsSync } from 'node:fs';
import { join } from 'node:path';
import { inflateSync, deflateSync } from 'node:zlib';

const grid = (s) => (s?.clearTo ? { ...s, a: new Uint8Array(inflateSync(Buffer.from(s.clearTo, 'base64'))) } : null);

/* ONE BAND OF OPEN AIR A SQUARE, FROM SEVERAL WALKS (seenHigh, clearHigh: plants.py; per square lo then hi in units of
   unitDm over the ground, 0 0 no claim, 255 255 never looked). Each square takes the longest band any walk claimed
   (the newest on a tie); then no band may pass through a plant kept in that square (a box, decimetres): it is cut to
   its longer part above or below the plant, and dropped when nothing of it is left. Never looked only when no walk
   looked. -> the grid in the same shape, or null */
export function joinBands(grids, boxes, cellM) {
  if (!grids.length) return null;
  const real = grids.filter((g) => typeof g.bands === 'string');
  if (!real.length) return grids[0];      // not in the shape known: the newest as it was
  grids = real;
  if (grids.length === 1 && !boxes.length) return grids[0];
  const c = grids[0].cellM, unit = grids[0].unitDm || 1, NS = grids[0].notSeen ?? 255;
  const G = grids.map((g) => ({ ...g, a: new Uint8Array(inflateSync(Buffer.from(g.bands, 'base64'))) }));
  const i0 = Math.min(...G.map((g) => g.i0)), j0 = Math.min(...G.map((g) => g.j0));
  const w = Math.max(...G.map((g) => g.i0 + g.w)) - i0, h = Math.max(...G.map((g) => g.j0 + g.h)) - j0;
  const out = new Uint8Array(w * h * 2).fill(NS);
  for (const g of G) for (let q = 0; q < g.h; q++) for (let x = 0; x < g.w; x++) {
    const k = (q * g.w + x) * 2, lo = g.a[k], hi = g.a[k + 1];
    if (lo === NS && hi === NS) continue;
    const t = ((q + g.j0 - j0) * w + (x + g.i0 - i0)) * 2;
    const had = out[t] === NS && out[t + 1] === NS ? null : [out[t], out[t + 1]];
    if (!had || (hi - lo) > (had[1] - had[0])) { out[t] = lo; out[t + 1] = hi; }
  }
  const r = Math.round(c / cellM);
  for (const [i, j, blo, bhi] of boxes) {
    const x = Math.floor(i / r) - i0, q = Math.floor(j / r) - j0;
    if (x < 0 || q < 0 || x >= w || q >= h) continue;
    const t = (q * w + x) * 2, lo = out[t], hi = out[t + 1];
    if ((lo === NS && hi === NS) || hi <= lo) continue;
    const plo = Math.floor(blo / unit), phi = Math.ceil(bhi / unit);
    if (phi <= lo || plo >= hi) continue;                         // the plant is not in the band
    const below = Math.max(0, plo - lo), above = Math.max(0, hi - phi);
    if (!below && !above) { out[t] = 0; out[t + 1] = 0; continue; }
    if (above >= below) out[t] = phi; else out[t + 1] = plo;
  }
  return { ...grids[0], i0, j0, w, h, bands: deflateSync(Buffer.from(out), { level: 9 }).toString('base64'), walks: grids.length };
}

/** docs: plants-map.json objects, newest first. -> { doc, stats } */
/* THE OWNER'S ERASURES (2026-11-26; the owner: "I erased some squares. Only the squares I'm highly confident are
   incorrect... There could a margin of error of 1-2 feet on my erases"): a plant square the owner erased is not kept,
   whatever the walks saw; each erased square, at the size it was erased at, covers the foot squares under it. Not
   widened by the margin: an erasure a foot off would take away a right square. -> Set of 'i,j' at cellM */
export function erasedOf(edits, cellM = 0.3048) {
  const out = new Set();
  if (!edits || !Array.isArray(edits.erased)) return out;
  const then = Number(edits.plantsCellM) || (edits.plantsAt && edits.plantsAt >= '2026-11-26T15:20' && edits.plantsAt < '2026-11-26T18:30' ? 0.6096 : cellM);
  const f = Math.max(1, Math.round(then / cellM));
  for (const [layer, i, j] of edits.erased) if (layer === 'p') for (let a = 0; a < f; a++) for (let b = 0; b < f; b++) out.add(`${i * f + a},${j * f + b}`);
  return out;
}

/* NOISE OFF A TREE IS NOT A TREE, AS WALKS ADD UP (2026-11-29; the owner, on every walk together: "as more walks add
   more noise points, it adds a false consensus... I actually noticed this same thing with trees... As more walks
   accumulate, the squares for trees are slowly swallowing the whole lawn"). "Two walks saw plant" is passed by
   stray plant more often the more walks there are; a share of the walks that looked is not. A third, not a half: a
   line through a bare crown misses its twigs more often than not (plants.py clear_of), so in leaf-off months the
   walks that see a real crown are often fewer than those that see past it. */
export const OUTVOTE = 1 / 3;

/* the air walk w saw open over the square foot (i, j): [[lo, hi] in decimetres], [] when it said nothing there */
function airOf(seen, high, cellM) {
  return (i, j) => {
    const out = [];
    if (seen) {
      const r = Math.round(seen.cellM / cellM), c = Math.floor(i / r) - seen.i0, q = Math.floor(j / r) - seen.j0;
      if (c >= 0 && q >= 0 && c < seen.w && q < seen.h) { const v = seen.a[q * seen.w + c]; if (v !== (seen.notSeen ?? 255)) out.push([0, v]); }
    }
    if (high) {
      const r = Math.round(high.cellM / cellM), c = Math.floor(i / r) - high.i0, q = Math.floor(j / r) - high.j0, NS = high.notSeen ?? 255, u = high.unitDm || 1;
      if (c >= 0 && q >= 0 && c < high.w && q < high.h) { const k = (q * high.w + c) * 2, lo = high.a[k], hi = high.a[k + 1]; if (!(lo === NS && hi === NS) && hi > lo) out.push([lo * u, hi * u]); }
    }
    return out;
  };
}

export function poolPlants(docs, { erased = new Set() } = {}) {
  const use = docs.filter((d) => d && Array.isArray(d.boxes));
  if (!use.length) return { doc: null, stats: { walks: 0 } };
  const cellM = use[0].cellM, per = use.map((d) => { const m = new Map(); for (const [i, j, lo, hi] of d.boxes) { const k = `${i},${j}`, o = m.get(k); if (o) { o[0] = Math.min(o[0], lo); o[1] = Math.max(o[1], hi); } else m.set(k, [lo, hi]); } return m; });
  const seens = use.map((d) => grid(d.seen));
  const highs = use.map((d) => (typeof d.clearHigh?.bands === 'string' ? { ...d.clearHigh, a: new Uint8Array(inflateSync(Buffer.from(d.clearHigh.bands, 'base64'))) } : null));
  const airs = use.map((d, w) => airOf(seens[w], highs[w], cellM));
  const keys = new Set(); for (const m of per) for (const k of m.keys()) keys.add(k);
  const boxes = []; let two = 0, one = 0, dropped = 0, outvoted = 0; const twoSet = new Set(), oneList = [];
  let erasedOut = 0;
  for (const k of keys) {
    if (erased.has(k)) { erasedOut++; continue; }
    const [i, j] = k.split(',').map(Number);
    let n = 0, lo = Infinity, hi = -Infinity; const mids = [];
    per.forEach((m) => { const o = m.get(k); if (o) { n++; lo = Math.min(lo, o[0]); hi = Math.max(hi, o[1]); mids.push((o[0] + o[1]) / 2); } });
    // the walks that saw the air open through the plant's middle height there
    mids.sort((a, b) => a - b);
    const mid = mids[(mids.length - 1) >> 1];
    let no = 0;
    per.forEach((m, w) => { if (!m.has(k) && airs[w](i, j).some(([a, b]) => a <= mid && mid <= b)) no++; });
    if (n >= 2 && n >= OUTVOTE * (n + no)) { two++; twoSet.add(k); }
    else if (n === 1 && !no) { one++; oneList.push([i, j]); }
    else { if (n >= 2) outvoted++; else dropped++; continue; }
    boxes.push([i, j, lo, hi]);
  }
  /* A CREEP IS A FRINGE (section 121): how far each square only one walk saw stands from the nearest square two walks
     kept, in feet (Chebyshev, on the map's squares): next to one, a few feet out, or alone. Counts only. */
  const fringe = [0, 0, 0, 0];             // within 1 ft, 2-3 ft, 4-6 ft, farther or alone
  for (const [i, j] of oneList) {
    let d = 99;
    for (let r = 1; r <= 6 && d === 99; r++) for (let a = -r; a <= r && d === 99; a++) for (let b = -r; b <= r; b++) {
      if (Math.max(Math.abs(a), Math.abs(b)) !== r) continue;
      if (twoSet.has(`${i + a},${j + b}`)) { d = r; break; }
    }
    fringe[d <= 1 ? 0 : d <= 3 ? 1 : d <= 6 ? 2 : 3]++;
  }
  boxes.sort((a, b) => a[0] - b[0] || a[1] - b[1]);
  const doc = { ...use[0], boxes, walks: use.length, pooled: { walks: use.length, twoOrMore: two, oneWalk: one, leftOut: dropped, outvoted } };
  // the open air: the union of the walks' squares, the most any saw, under the lowest plant kept
  const S = seens.filter(Boolean);
  if (S.length) {
    const c = S[0].cellM, i0 = Math.min(...S.map((s) => s.i0)), j0 = Math.min(...S.map((s) => s.j0));
    const w = Math.max(...S.map((s) => s.i0 + s.w)) - i0, h = Math.max(...S.map((s) => s.j0 + s.h)) - j0, NS = S[0].notSeen ?? 255;
    const a = new Uint8Array(w * h).fill(NS);
    for (const s of S) for (let q = 0; q < s.h; q++) for (let x = 0; x < s.w; x++) {
      const v = s.a[q * s.w + x]; if (v === NS) continue;
      const t = (q + s.j0 - j0) * w + (x + s.i0 - i0);
      a[t] = a[t] === NS ? v : Math.max(a[t], v);
    }
    const r = Math.round(c / cellM);
    for (const [i, j, lo] of boxes) {
      const x = Math.floor(i / r) - i0, q = Math.floor(j / r) - j0;
      if (x < 0 || q < 0 || x >= w || q >= h) continue;
      const t = q * w + x; if (a[t] !== NS && a[t] > lo) a[t] = Math.max(0, lo);
    }
    doc.seen = { ...use.find((d) => d.seen).seen, i0, j0, w, h, clearTo: deflateSync(Buffer.from(a), { level: 9 }).toString('base64') };
  } else delete doc.seen;
  // the open air above 8 ft and the air empty in any season: one band a square, joined (joinBands)
  for (const f of ['seenHigh', 'clearHigh']) { const j = joinBands(use.map((d) => d[f]).filter(Boolean), boxes, cellM); if (j) doc[f] = j; else delete doc[f]; }
  /* ARE THE WALKS IN STEP? (2026-11-26: of 3,073 squares only 260 were seen by both walks of 2026-11-24.) Each later
     walk's squares shifted against the newest's, a foot at a time up to 6 ft each way: how many they share unshifted
     and at the best shift. A best shift of a foot or more that shares many more says the walks are put a little apart. */
  const steps = per.slice(1).map((m) => {
    const ref = per[0]; let best = { dx: 0, dy: 0, n: -1 }, at0 = 0;
    for (let dx = -6; dx <= 6; dx++) for (let dy = -6; dy <= 6; dy++) {
      let n = 0; for (const k of m.keys()) { const [i, j] = k.split(',').map(Number); if (ref.has(`${i + dx},${j + dy}`)) n++; }
      if (!dx && !dy) at0 = n;
      if (n > best.n) best = { dx, dy, n };
    }
    return { at0, ...best, of: m.size };
  });
  return { doc, stats: { walks: use.length, boxes: boxes.length, two, one, dropped, outvoted, fringe, erasedOut, each: use.map((d) => d.boxes.length), steps } };
}

if (process.argv[1] && process.argv[1].endsWith('plants-pool.mjs')) {
  let [out, ...dirs] = process.argv.slice(2);
  let edits = null;
  const ei = dirs.indexOf('--edits'); if (ei >= 0) { try { edits = JSON.parse(readFileSync(dirs[ei + 1], 'utf8')); } catch { edits = null; } dirs = [...dirs.slice(0, ei), ...dirs.slice(ei + 2)]; }
  const docs = dirs.map((d) => { const f = join(d, 'plants-map.json'); return existsSync(f) ? JSON.parse(readFileSync(f, 'utf8')) : null; });
  const { doc, stats } = poolPlants(docs, { erased: erasedOf(edits, docs.find(Boolean)?.cellM || 0.3048) });
  if (!doc) { console.log(`The walks' plants as one: none of the ${dirs.length} walks has plants on the map (no fit by agreeing corners).`); process.exit(0); }
  writeFileSync(join(out, 'plants-map.json'), JSON.stringify(doc));
  console.log(`THE WALKS' PLANTS AS ONE: ${stats.walks} of ${dirs.length} walks have plants on the map (${stats.each.map((n) => n.toLocaleString()).join(', ')} squares each). Kept ${stats.boxes.toLocaleString()} squares: ${stats.two.toLocaleString()} seen by two walks or more and a third or more of the walks that spoke there, ${stats.one.toLocaleString()} by one and not gainsaid; LEFT OUT ${stats.dropped.toLocaleString()} that one walk saw where another saw the air open through its middle, and ${stats.outvoted.toLocaleString()} that two walks or more saw but more than twice as many saw the air open through (outvoted: noise that adds up as walks do). The ones one walk saw, from the nearest square two walks kept: within 1 ft ${stats.fringe[0].toLocaleString()}, 2-3 ft ${stats.fringe[1].toLocaleString()}, 4-6 ft ${stats.fringe[2].toLocaleString()}, farther ${stats.fringe[3].toLocaleString()}.${stats.erasedOut ? ` Left out as the owner erased them: ${stats.erasedOut.toLocaleString()}.` : ''} The air seen open: joined, from the ground and above 8 ft, and the air empty in any season, never through a plant kept.`);
  stats.steps.forEach((x, q) => console.log(`  ARE THE WALKS IN STEP? walk ${q + 2}'s ${x.of.toLocaleString()} squares against the newest's: ${x.at0.toLocaleString()} shared as placed; shifted ${x.dx} ft east, ${x.dy} ft north, ${x.n.toLocaleString()} shared.`));
}
