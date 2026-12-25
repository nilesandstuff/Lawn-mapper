/**
 * THE PLANTS OF EVERY WALK ON A MAP, AS ONE (core session, 2026-11-26). The owner, 2026-11-25: "Each walk should be an
 * update to both the reference (when it's a good walk) and the fused map", and the reference is "the accumulation of
 * every walk without the uncertain parts". Until now the newest walk's plants REPLACED the last walk's
 * (plants-keep.mjs). Here several walks' plants-map.json (scan/tools/plants.py: each on the map's own square feet, by
 * its own agreeing corners) become one of the same shape, so the page, the map's record and the fusing read it as
 * they read one walk's:
 *
 *   boxes     a square foot's plant is taken RUN BY RUN (a run: plant seen without a break; runsOf, below). A run is
 *             KEPT when the walks that saw plant in it are a third or more of the walks that spoke about it (OUTVOTE,
 *             below), two of them at the least, or when one walk did and no other walk saw open air through it (the
 *             lowest low, the highest high); the rest is the uncertain part and is left out. A walk speaks against a
 *             run when the air it saw open (`seen` from the ground, `clearHigh` above 8 ft, the air empty in any
 *             season) holds the run's middle height. A square may keep several runs: several boxes with its i, j.
 *   seen      the open air from the ground up, per 2 ft square: the most any walk saw, but never claimed higher than
 *             the lowest plant kept in that square.
 *   seenHigh, clearHigh   one band a square: the longest any walk claimed, cut so it never passes through a kept plant
 *             (the longest stretch of it free of every plant kept there).
 *
 * RUNS, NOT ONE COLUMN (2026-12-23, docs/TWIN-TUNING.md 3): until then every plant a square foot held, in one walk and
 * across the walks, was joined into one box from the lowest to the highest, so a shrub and a limb over it came out as a
 * solid column and the open air a walk had seen between them was rubbed out. TUNE_OLD=pool brings that back exactly.
 *
 *   node scan/tools/plants-pool.mjs <out dir> <walk dir> <walk dir>... [--edits <json>] [--sky <sky_open.py layer's json>]   (newest walk first)
 *
 *   --far <name>[:<feet>]   (ON TRIAL, the bench only; docs/TWIN-TUNING.md 6.29) each walk dir also holds <name>, its plants read with the photos' depth
 *             taken much farther. A run of those is kept only when TWO walks have plant there or within <feet> of it (1 unless said), and a third of those
 *             that spoke; it is added to the runs kept by the rule above, and none of those is lost by it.
 *
 *             <feet> of -1: one walk's word is enough there. A third number, <name>:<feet>:never, and what is kept of a far run is only what stands
 *             in cubes no photo ever sees clear sky through (sky_open.py layer's `never`, so --sky is asked for too).
 *
 * Counts only: no places.
 */
import { readFileSync, writeFileSync, existsSync } from 'node:fs';
import { join } from 'node:path';
import { inflateSync, deflateSync } from 'node:zlib';

// a tuning step turned back: its word in the environment variable TUNE_OLD (docs/TWIN-TUNING.md)
const turnedBack = (word) => (process.env.TUNE_OLD || '').split(/[\s,]+/).includes(word);

/* A RUN ENDS AT A BREAK OF OVER 2 FT, plants.py's own rule (GAP_FT) for a square foot's points, so two boxes that
   overlap or lie 2 ft or less apart are one run. The same all the way up: plants.py's looser 6 ft (HIGH_GAP_FT) is only
   for the points above 8 ft that no run took, read on 3 ft squares, and two boxes it has already drawn over 2 ft apart
   up there are two it found with air between them. */
export const JOIN_DM = 0.6096 * 10;

/** One square's boxes [[lo, hi, walk], ...] (decimetres) joined into runs. -> [{ lo, hi, by: Map(walk -> [lo, hi]) }], the lowest first */
export function runsOf(list, join = JOIN_DM) {
  const out = []; let r = null;
  for (const [lo, hi, w] of [...list].sort((a, b) => a[0] - b[0] || a[1] - b[1])) {
    if (!r || lo - r.hi > join) { r = { lo, hi, by: new Map() }; out.push(r); }
    r.hi = Math.max(r.hi, hi);
    const o = r.by.get(w); if (o) { o[0] = Math.min(o[0], lo); o[1] = Math.max(o[1], hi); } else r.by.set(w, [lo, hi]);
  }
  return out;
}

const grid = (s) => (s?.clearTo ? { ...s, a: new Uint8Array(inflateSync(Buffer.from(s.clearTo, 'base64'))) } : null);

/* ONE BAND OF OPEN AIR A SQUARE, FROM SEVERAL WALKS (seenHigh, clearHigh: plants.py; per square lo then hi in units of
   unitDm over the ground, 0 0 no claim, 255 255 never looked). Each square takes the longest band any walk claimed
   (the newest on a tie); then no band may pass through a plant kept in that square (a box, decimetres): it is cut to
   the longest part of it that no kept plant stands in (the higher one on a tie), and dropped when nothing of it is
   left. Never looked only when no walk looked. -> the grid in the same shape, or null */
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
  const r = Math.round(c / cellM), old = turnedBack('pool'), stand = new Map();
  for (const [i, j, blo, bhi] of boxes) {
    const x = Math.floor(i / r) - i0, q = Math.floor(j / r) - j0;
    if (x < 0 || q < 0 || x >= w || q >= h) continue;
    const t = (q * w + x) * 2, lo = out[t], hi = out[t + 1];
    if ((lo === NS && hi === NS) || hi <= lo) continue;
    const plo = Math.floor(blo / unit), phi = Math.ceil(bhi / unit);
    if (!old) { if (!stand.has(t)) stand.set(t, []); stand.get(t).push([plo, phi]); continue; }
    if (phi <= lo || plo >= hi) continue;                         // the plant is not in the band
    const below = Math.max(0, plo - lo), above = Math.max(0, hi - phi);
    if (!below && !above) { out[t] = 0; out[t + 1] = 0; continue; }
    if (above >= below) out[t] = phi; else out[t + 1] = plo;
  }
  // (cut by all of a square's plants at once: one after another, a short piece could be kept and a longer one lost)
  for (const [t, list] of stand) {
    const lo = out[t]; let top = out[t + 1], best = [0, 0];
    for (const [plo, phi] of [...list.sort((a, b) => b[1] - a[1]), [-Infinity, lo]]) {
      const from = Math.max(phi, lo);
      if (top - from > best[1] - best[0]) best = [from, top];
      top = Math.min(top, plo);
    }
    [out[t], out[t + 1]] = best;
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

/* THE WALKS' PLANTS SHAVED BY THE SKY (2026-12-23, docs/TWIN-TUNING.md 6.29; the owner: "use the unreliable distant depth points of trees to make rough shapes, then shave them down with
   the rays"): what of a box stands in a metre layer the photos see straight through to the sky (sky_open.py layer) is cut out of it; a piece under a foot high left between two cuts goes too.
   boxes: [[i, j, lo, hi]] decimetres over the ground on cellM squares. -> { boxes, cut: boxes touched, gone: boxes wholly gone, dm: how much height went } */
export function shaveBoxes(boxes, sky, cellM = 0.3048) {
  if (!sky?.open || !(sky.layers > 0)) return { boxes, cut: 0, gone: 0, dm: 0 };
  const bits = new Uint8Array(inflateSync(Buffer.from(sky.open, 'base64'))), by = Math.ceil(sky.layers / 8), k = Math.round(sky.cellM / cellM), from = sky.fromM * 10, lm = sky.layerM * 10, out = []; let cut = 0, gone = 0, dm = 0;
  for (const b of boxes) {
    const [i, j, lo, hi, ...rest] = b, c = Math.floor((i + 0.5) / k) - sky.i0, r = Math.floor((j + 0.5) / k) - sky.j0;
    if (c < 0 || r < 0 || c >= sky.w || r >= sky.h) { out.push(b); continue; }
    const q = (r * sky.w + c) * by, left = []; let a = lo;
    for (let l = Math.max(0, Math.floor((lo - from) / lm)); l < sky.layers && from + l * lm < hi; l++) {
      if (!(bits[q + (l >> 3)] & (1 << (l & 7)))) continue;
      const z0 = from + l * lm, z1 = z0 + lm; if (z0 > a) left.push([a, Math.min(z0, hi)]); a = Math.max(a, z1);
    }
    if (a === lo && !left.length) { out.push(b); continue; }
    if (a < hi) left.push([a, hi]);
    const keep = left.filter(([x, y]) => y - x >= Math.min(3, hi - lo)); cut++; if (!keep.length) gone++;
    dm += hi - lo - keep.reduce((s, [x, y]) => s + y - x, 0); for (const [x, y] of keep) out.push([i, j, Math.round(x), Math.round(y), ...rest]);
  }
  return { boxes: out, cut, gone, dm };
}

/* FAR PLANT TWO WALKS AGREE ON (2026-12-23, on trial; the owner: "we can use the unreliable distant depth points of trees to make rough shapes, then shave them
   down with the rays"). One walk's far points are wrong half the time (6.29); two walks look from different places, so what their wrong points have in common is little.
   far: plants-map.json objects read with the far depth. -> [[i, j, lo, hi], ...] */
export function farAgreed(far, { wide = 1, erased = new Set() } = {}) {
  const least = wide < 0 ? 1 : 2, use = far.filter((d) => d && Array.isArray(d.boxes)), at = new Map(), out = []; if (use.length < least) return out;
  const cellM = use[0].cellM, highs = use.map((d) => (typeof d.clearHigh?.bands === 'string' ? { ...d.clearHigh, a: new Uint8Array(inflateSync(Buffer.from(d.clearHigh.bands, 'base64'))) } : null)), airs = use.map((d, w) => airOf(grid(d.seen), highs[w], cellM));
  use.forEach((d, w) => { for (const [i, j, lo, hi] of d.boxes) { const k = `${i},${j}`; if (!at.has(k)) at.set(k, []); at.get(k).push([lo, hi, w]); } });
  for (const [k, list] of at) {
    if (erased.has(k)) continue; const [i, j] = k.split(',').map(Number);
    for (const { lo, hi, by } of runsOf(list)) {
      const say = new Set(by.keys()), mid = (lo + hi) / 2; let no = 0;
      for (let a = -wide; a <= wide; a++) for (let b = -wide; b <= wide; b++) for (const [l, h, w] of (a || b) && at.get(`${i + a},${j + b}`) || []) if (h >= lo - JOIN_DM / 2 && l <= hi + JOIN_DM / 2) say.add(w);
      for (let w = 0; w < use.length; w++) if (!say.has(w) && airs[w](i, j).some(([a, b]) => a <= mid && mid <= b)) no++;
      if (say.size >= least && (say.size > 1 || !no) && say.size >= OUTVOTE * (say.size + no)) out.push([i, j, lo, hi]);
    }
  }
  return out;
}

/* WHAT OF THE BOXES STANDS IN CUBES NO PHOTO EVER SEES CLEAR SKY THROUGH (`never`; docs/TWIN-TUNING.md 6.32): the shaving the other way about. Under the layers' first metre nothing is known, so nothing is kept */
export function onlyNever(boxes, sky, cellM = 0.3048) {
  if (!sky?.never) return [];
  const no = new Uint8Array(inflateSync(Buffer.from(sky.never, 'base64'))).map((x) => 255 - x), inside = ([i, j]) => { const k = Math.round(sky.cellM / cellM), c = Math.floor((i + 0.5) / k) - sky.i0, r = Math.floor((j + 0.5) / k) - sky.j0; return c >= 0 && r >= 0 && c < sky.w && r < sky.h; };
  const from = Math.round(sky.fromM * 10), top = Math.round((sky.fromM + sky.layers * sky.layerM) * 10), use = boxes.filter(inside).map(([i, j, lo, hi]) => [i, j, Math.max(lo, from), Math.min(hi, top)]).filter(([, , lo, hi]) => hi > lo);
  return shaveBoxes(use, { ...sky, open: deflateSync(Buffer.from(no)).toString('base64') }, cellM).boxes;
}

/* AND WHERE NOBODY LOOKED (`unasked`, on trial; docs/LIDAR-GATES.md row 11; sky_open.py, TUNE_NEW=neverasked, is what writes it): cubes no photo, or too few, had before them, past the lidar's edge among them, are no word against
   a tree. What two walks agree on stands there as near plant does; one walk's word is not enough where no picture can gainsay it. Off the layer altogether nobody looked either; under `unaskedFrom` (m) far plant is not to be had anywhere (6.32) */
export function onlyUnasked(boxes, sky, cellM = 0.3048) {
  if (!sky?.unasked) return [];
  const from = Math.round(sky.unaskedFrom * 10), k = Math.round(sky.cellM / cellM), off = ([i, j]) => { const c = Math.floor((i + 0.5) / k) - sky.i0, r = Math.floor((j + 0.5) / k) - sky.j0; return c < 0 || r < 0 || c >= sky.w || r >= sky.h; };
  return [...onlyNever(boxes, { ...sky, never: sky.unasked }, cellM), ...boxes.filter(off).map(([i, j, lo, hi]) => [i, j, Math.max(lo, from), hi]).filter(([, , lo, hi]) => hi - lo >= 3)];
}

export function poolPlants(docs, { erased = new Set(), far = null, farWide = 1, farSky = null } = {}) {
  const use = docs.filter((d) => d && Array.isArray(d.boxes));
  if (!use.length) return { doc: null, stats: { walks: 0 } };
  const old = turnedBack('pool'), join = old ? Infinity : JOIN_DM;   // (joined over any break: one box a square, as it was)
  const cellM = use[0].cellM, per = use.map((d) => new Set(d.boxes.map(([i, j]) => `${i},${j}`)));
  const at = new Map();                    // square -> every walk's boxes there, [lo, hi, walk]
  use.forEach((d, w) => { for (const [i, j, lo, hi] of d.boxes) { const k = `${i},${j}`; if (!at.has(k)) at.set(k, []); at.get(k).push([lo, hi, w]); } });
  const seens = use.map((d) => grid(d.seen));
  const highs = use.map((d) => (typeof d.clearHigh?.bands === 'string' ? { ...d.clearHigh, a: new Uint8Array(inflateSync(Buffer.from(d.clearHigh.bands, 'base64'))) } : null));
  const airs = use.map((d, w) => airOf(seens[w], highs[w], cellM));
  const boxes = []; let two = 0, one = 0, dropped = 0, outvoted = 0; const twoSet = new Set(), oneSet = new Map();
  let erasedOut = 0, squares = 0, manyRuns = 0; const between = [];
  for (const [k, list] of at) {
    if (erased.has(k)) { erasedOut++; continue; }
    const [i, j] = k.split(',').map(Number), kept = [];
    for (const { lo, hi, by } of runsOf(list, join)) {
      const n = by.size, mids = [...by.values()].map(([a, b]) => (a + b) / 2).sort((a, b) => a - b);
      // the walks that saw the air open through the run's middle height there, and no plant in it
      const mid = mids[(mids.length - 1) >> 1];
      let no = 0;
      for (let w = 0; w < use.length; w++) if (!by.has(w) && airs[w](i, j).some(([a, b]) => a <= mid && mid <= b)) no++;
      if (n >= 2 && n >= OUTVOTE * (n + no)) { two++; twoSet.add(k); }
      else if (n === 1 && !no) { one++; oneSet.set(k, [i, j]); }
      else { if (n >= 2) outvoted++; else dropped++; continue; }
      kept.push([i, j, lo, hi]);
    }
    if (kept.length) squares++;
    if (kept.length > 1) { manyRuns++; for (let q = 1; q < kept.length; q++) between.push(kept[q][2] - kept[q - 1][3]); }
    boxes.push(...kept);
  }
  // (a square with a run two walks saw is no fringe, whatever else stands in it)
  const oneList = [...oneSet].filter(([k]) => !twoSet.has(k)).map(([, ij]) => ij);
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
  let farRuns = 0, farUnasked = 0;
  if (far) {                                // what two walks agree on from far, joined to what stands already
    const by = new Map(); for (const [i, j, lo, hi] of boxes.splice(0)) { const k = `${i},${j}`; if (!by.has(k)) by.set(k, []); by.get(k).push([lo, hi, 0]); }
    const runs = farAgreed(far, { wide: farWide, erased });
    for (const [i, j, lo, hi] of farSky ? onlyNever(runs, farSky, cellM) : runs) { const k = `${i},${j}`; farRuns++; if (!by.has(k)) by.set(k, []); by.get(k).push([lo, hi, 1]); }
    if (farSky?.unasked) for (const [i, j, lo, hi] of onlyUnasked(farWide < 0 ? farAgreed(far, { erased }) : runs, farSky, cellM)) { const k = `${i},${j}`; farUnasked++; if (!by.has(k)) by.set(k, []); by.get(k).push([lo, hi, 1]); }
    for (const [k, list] of by) { const [i, j] = k.split(',').map(Number); for (const r of runsOf(list, join)) boxes.push([i, j, r.lo, r.hi]); }
  }
  boxes.sort((a, b) => a[0] - b[0] || a[1] - b[1] || a[2] - b[2]);
  const doc = { ...use[0], boxes, walks: use.length, pooled: { walks: use.length, twoOrMore: two, oneWalk: one, leftOut: dropped, outvoted, ...(old ? {} : { squares }) } };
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
  between.sort((a, b) => a - b);
  const steps = per.slice(1).map((m) => {
    const ref = per[0]; let best = { dx: 0, dy: 0, n: -1 }, at0 = 0;
    for (let dx = -6; dx <= 6; dx++) for (let dy = -6; dy <= 6; dy++) {
      let n = 0; for (const k of m) { const [i, j] = k.split(',').map(Number); if (ref.has(`${i + dx},${j + dy}`)) n++; }
      if (!dx && !dy) at0 = n;
      if (n > best.n) best = { dx, dy, n };
    }
    return { at0, ...best, of: m.size };
  });
  return { doc, stats: { walks: use.length, boxes: boxes.length, squares, manyRuns, betweenDm: between.length ? between[between.length >> 1] : 0, two, one, dropped, outvoted, farRuns, farUnasked, fringe, erasedOut, each: use.map((d) => d.boxes.length), eachSquares: per.map((m) => m.size), steps } };
}

if (process.argv[1] && process.argv[1].endsWith('plants-pool.mjs')) {
  let [out, ...dirs] = process.argv.slice(2);
  let edits = null;
  const ei = dirs.indexOf('--edits'); if (ei >= 0) { try { edits = JSON.parse(readFileSync(dirs[ei + 1], 'utf8')); } catch { edits = null; } dirs = [...dirs.slice(0, ei), ...dirs.slice(ei + 2)]; }
  let farName = null, farWide = 1, farNever = false; const fi = dirs.indexOf('--far'); if (fi >= 0) { const [f, w, v] = dirs[fi + 1].split(':'); farName = f; if (w) farWide = Number(w); farNever = v === 'never'; dirs = [...dirs.slice(0, fi), ...dirs.slice(fi + 2)]; }
  let sky = null, crown = null; const si = dirs.indexOf('--sky');
  if (si >= 0) { const f = dirs[si + 1]; dirs = [...dirs.slice(0, si), ...dirs.slice(si + 2)]; if (!turnedBack('sky')) try { sky = JSON.parse(readFileSync(f, 'utf8')); crown = JSON.parse(readFileSync(`${f}.crown`, 'utf8')); } catch { sky = crown = null; } }
  const docs = dirs.map((d) => { const f = join(d, 'plants-map.json'); return existsSync(f) ? JSON.parse(readFileSync(f, 'utf8')) : null; });
  const { doc, stats } = poolPlants(docs, { erased: erasedOf(edits, docs.find(Boolean)?.cellM || 0.3048), far: farName ? dirs.map((d) => { const f = join(d, farName); return existsSync(f) ? JSON.parse(readFileSync(f, 'utf8')) : null; }) : null, farWide, farSky: farNever ? sky || {} : null });
  if (!doc) { console.log(`The walks' plants as one: none of the ${dirs.length} walks has plants on the map (no fit by agreeing corners).`); process.exit(0); }
  const shaved = sky ? shaveBoxes(doc.boxes, sky, doc.cellM || 0.3048) : null;
  if (shaved) { doc.boxes = shaved.boxes; doc.skyOpen = crown; } else delete doc.skyOpen;
  writeFileSync(join(out, 'plants-map.json'), JSON.stringify(doc));
  const n = (x) => x.toLocaleString();
  console.log(`THE WALKS' PLANTS AS ONE: ${stats.walks} of ${dirs.length} walks have plants on the map (${stats.each.map((x, q) => `${n(x)} boxes on ${n(stats.eachSquares[q])}`).join(', ')} square feet).${turnedBack('pool') ? ' (TUNE_OLD pool: one box a square, lowest to highest.)' : ''} Kept ${n(stats.boxes)} runs of plant on ${n(stats.squares)} square feet: ${n(stats.two)} seen by two walks or more and a third or more of the walks that spoke there, ${n(stats.one)} by one and not gainsaid; LEFT OUT ${n(stats.dropped)} that one walk saw where another saw the air open through its middle, and ${n(stats.outvoted)} that two walks or more saw but more than twice as many saw the air open through.`);
  console.log(`  RUNS WITH AIR BETWEEN THEM: ${n(stats.manyRuns)} square feet hold two or more, ${(stats.betweenDm * 0.32808).toFixed(1)} ft of air between them in the middle (it was filled until 2026-12-23). Squares only one walk saw, from the nearest square two walks kept: within 1 ft ${n(stats.fringe[0])}, 2-3 ft ${n(stats.fringe[1])}, 4-6 ft ${n(stats.fringe[2])}, farther ${n(stats.fringe[3])}.${stats.erasedOut ? ` Left out as the owner erased them: ${n(stats.erasedOut)}.` : ''} The air seen open: joined, from the ground and above 8 ft, and the air empty in any season, never through a plant kept. The file is ${(JSON.stringify(doc).length / 1e3).toFixed(0)} KB.`);
  if (farName) console.log(`  FAR PLANT ${farWide < 0 ? 'ON ONE WALK\'S WORD' : 'TWO WALKS AGREE ON'}${farNever ? ', ONLY WHERE NO PHOTO EVER SEES CLEAR SKY' : ''} (on trial): ${n(stats.farRuns)} runs added to or joined with the rest.${farNever && sky?.unasked ? ` WHERE NOBODY LOOKED (on trial, neverasked), two walks agreeing: ${n(stats.farUnasked)} more.` : ''}`);
  if (shaved) console.log(`  SHAVED BY THE SKY (what the photos see straight through; docs/TWIN-TUNING.md 6.29): ${n(shaved.cut)} boxes cut, ${n(shaved.gone)} of them gone, ${n(Math.round(shaved.dm * 0.32808))} ft of height in all; the same air goes with the map for the lidar's crowns.`);
  stats.steps.forEach((x, q) => console.log(`  ARE THE WALKS IN STEP? walk ${q + 2}'s ${x.of.toLocaleString()} squares against the newest's: ${x.at0.toLocaleString()} shared as placed; shifted ${x.dx} ft east, ${x.dy} ft north, ${x.n.toLocaleString()} shared.`));
}
