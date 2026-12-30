/**
 * A DOWNLOADED WALK PUT ON THE MAP THROUGH THE MAP'S REFERENCE (core session, 2026-11-26). The owner, 2026-11-25: "get
 * everything aligned right and put in mechanisms to get everything aligned right as new walks come in."
 *
 * Until now each walk's plants and ground went on the map by that walk's OWN corners: one fit for the whole walk
 * (walk-fit.mjs). Two walks so placed sit apart wherever either slid (the 21:48 walk's corners sat 6 in to 3 ft 11 in
 * from their places under one fit), and on foot squares they share little (260 of 3,073 plant squares). Here the walk
 * is put on the map's reference a stretch at a time (refkeep.js placeOnShape, held by its own agreeing corners), then
 * through the reference's own place on the map: every walk so placed is in the ONE frame of the shape the walks built.
 *
 * It rewrites the twin IN THE LOCAL FOLDER (never the bucket): the points (cloud-NNNN.bin), the camera's track
 * (track-NNNN.bin) and the pictures' poses (keys-NNNN.json) are moved into the map's metres (x east, z south, y up,
 * heights stretched by the phone's scale), and fit.json says "no turn, no shift", so plants.py and surfaces.py work
 * on it unchanged. A point in no matched stretch is moved by the walk's own corners' fit when they vouch for it; else
 * it is dropped (NaN). A walk whose corners cannot be trusted is left as it was (fit.json untouched).
 *
 * fit.json also says how much the walk's metres were stretched (castScale, the middle of its stretches), so the pictures'
 * depth, which is kept in the phone's metres, is stretched alike when it is cast (cast_plants.py, surfaces.py). And
 * ground-own.bin, one byte a point in the parts' order: 1 where the ground the phone wrote under it was a column's own
 * floor (moveTwin says how that is known; plants.py reads it).
 *
 *   node scan/tools/twin-onref.mjs <twin dir> [reference file]     (default: the map's, from the bucket)
 *   node scan/tools/twin-onref.mjs --plan <twin dir> [reference file]     where it goes, onref.json, and nothing moved
 *   node scan/tools/twin-onref.mjs --move <twin dir> [--mend <folder>]    moved by the onref.json beside it, whoever wrote it; with none
 *                                  there, all of it as the first line does (its own corners may still place it)
 *
 *   node scan/tools/twin-onref.mjs --noplace <twin dir>            would the update leave it with no place? exit 0: yes, 4: no (noPlace)
 *
 * Counts and distances only.
 */
import { copyFileSync, readFileSync, writeFileSync, readdirSync, existsSync } from 'node:fs';
import { join } from 'node:path';
import { decodeRef, place, sameFix, shapeFix, spokenFor, voxel } from '../lib/walkref.js';
import { keepPlan, placeOnShape, compose, invert, placeByShape, spokenOn, closingOf, SPOKEN, CLEAR, GROSS_M, WIN_M } from '../lib/refkeep.js';
import { twinPoints } from './reference-build.mjs';
import { BUCKET, readObject } from './twin-r2.mjs';
import { fitOf } from './walk-fit.mjs';
import { fitAt } from '../lib/align.js';
import { FLOOR_BIN } from '../lib/locate.js';
import { holdStretches, trackBreaks } from '../lib/hold.js';

const TRACK_REC = 10, FT = 3.28084;
// a tuning step turned back: its word in the environment variable TUNE_OLD (docs/TWIN-TUNING.md)
const turnedBack = (word) => (process.env.TUNE_OLD || '').split(/[\s,]+/).includes(word);
// a step not yet on: `live` is its constant below; its word in TUNE_NEW asks for it on the bench, the same word in TUNE_OLD turns it back once it is on
const stepOn = (live, word) => !turnedBack(word) && (live || (process.env.TUNE_NEW || '').split(/[\s,]+/).includes(word));
/* NO WALK LOST BECAUSE ITS CORNERS DISAGREE WITH THE LIDAR (2026-12-25; docs/LIDAR-GATES.md rows 1 and 20), three steps, each off until the bench
   has judged it on both lots:
   BY_SHAPE    a walk whose corners agree on nothing, or whose corners' place is not borne out by what the earlier walks saw there, is looked for on
               the map's reference by its own shape alone (refkeep.js placeByShape, and its bar); refused there, it goes as before. Word: byshape
   HALF_WALK   a walk of which less than half its stretches match keeps the ones that do (two at least, agreeing with each other), and what lies past
               the reach of a matched one goes by the nearest of its own part of the walk, marked loose, not left out. Word: halfwalk
   TWO_CORNERS on a map with NO reference, a walk its corners could not place at all is laid loosely by the two or three it has (a phone 6% short puts
               two corners 90 ft apart 5 ft out, which no test of inches passes): a start, that says how far out it is, so that no built thing is
               placed by it (surfaces.py BUILT_FIT_M). Never a walk the shape was asked about and refused. Word: twocorners */
/* SHAPE_FIRST (with byshape; 2026-12-25): the shape's place is taken when it is spoken for as well as the corners', not only when CLEAR of it. On the bench walks whose
               corners had been moved 10 ft and which went by their shape alone stood nearer the walks' own photo ties than with good corners (docs/TWIN-TUNING.md 6.66). Word: shapefirst */
export const BY_SHAPE = false, HALF_WALK = false, TWO_CORNERS = false, SHAPE_FIRST = false;
const readJson = (d, n) => { try { return JSON.parse(readFileSync(join(d, n), 'utf8')); } catch { return null; } };

/** The similarity (turn about the vertical, shift, scale) as a 4x4 on [x, y, z, 1] in the session's axes: (u, v) =
 *  (x, -z) goes to (e, n) = s R (u, v) + t, then x' = e, z' = -n; y' = s y + up. Column-major like WebGL.
 *  up (metres, after the size): the height a placing gives that moment beside its turn and shift (walk_graph.py, 2026-12-23);
 *  the stretches laid on the reference carry none, and the walk's one height is then the update's to set, as ever. */
export function m4Of(T) {
  const s = T.s ?? 1, c = Math.cos(T.theta) * s, n = Math.sin(T.theta) * s;
  // x' = c x + n z + tx ; z' = -(n x - c z + ty) = -n x + c z - ty ; y' = s y
  return [c, 0, -n, 0, 0, s, 0, 0, n, 0, c, 0, T.tx, T.up ?? 0, -T.ty, 1];
}
const mul = (A, B) => { const o = new Array(16).fill(0); for (let r = 0; r < 4; r++) for (let c = 0; c < 4; c++) for (let k = 0; k < 4; k++) o[c * 4 + r] += A[k * 4 + r] * B[c * 4 + k]; return o; };
function inv4(m) { // general 4x4 inverse (column-major)
  const a = m, o = new Array(16);
  o[0] = a[5] * a[10] * a[15] - a[5] * a[11] * a[14] - a[9] * a[6] * a[15] + a[9] * a[7] * a[14] + a[13] * a[6] * a[11] - a[13] * a[7] * a[10];
  o[4] = -a[4] * a[10] * a[15] + a[4] * a[11] * a[14] + a[8] * a[6] * a[15] - a[8] * a[7] * a[14] - a[12] * a[6] * a[11] + a[12] * a[7] * a[10];
  o[8] = a[4] * a[9] * a[15] - a[4] * a[11] * a[13] - a[8] * a[5] * a[15] + a[8] * a[7] * a[13] + a[12] * a[5] * a[11] - a[12] * a[7] * a[9];
  o[12] = -a[4] * a[9] * a[14] + a[4] * a[10] * a[13] + a[8] * a[5] * a[14] - a[8] * a[6] * a[13] - a[12] * a[5] * a[10] + a[12] * a[6] * a[9];
  o[1] = -a[1] * a[10] * a[15] + a[1] * a[11] * a[14] + a[9] * a[2] * a[15] - a[9] * a[3] * a[14] - a[13] * a[2] * a[11] + a[13] * a[3] * a[10];
  o[5] = a[0] * a[10] * a[15] - a[0] * a[11] * a[14] - a[8] * a[2] * a[15] + a[8] * a[3] * a[14] + a[12] * a[2] * a[11] - a[12] * a[3] * a[10];
  o[9] = -a[0] * a[9] * a[15] + a[0] * a[11] * a[13] + a[8] * a[1] * a[15] - a[8] * a[3] * a[13] - a[12] * a[1] * a[11] + a[12] * a[3] * a[9];
  o[13] = a[0] * a[9] * a[14] - a[0] * a[10] * a[13] - a[8] * a[1] * a[14] + a[8] * a[2] * a[13] + a[12] * a[1] * a[10] - a[12] * a[2] * a[9];
  o[2] = a[1] * a[6] * a[15] - a[1] * a[7] * a[14] - a[5] * a[2] * a[15] + a[5] * a[3] * a[14] + a[13] * a[2] * a[7] - a[13] * a[3] * a[6];
  o[6] = -a[0] * a[6] * a[15] + a[0] * a[7] * a[14] + a[4] * a[2] * a[15] - a[4] * a[3] * a[14] - a[12] * a[2] * a[7] + a[12] * a[3] * a[6];
  o[10] = a[0] * a[5] * a[15] - a[0] * a[7] * a[13] - a[4] * a[1] * a[15] + a[4] * a[3] * a[13] + a[12] * a[1] * a[7] - a[12] * a[3] * a[5];
  o[14] = -a[0] * a[5] * a[14] + a[0] * a[6] * a[13] + a[4] * a[1] * a[14] - a[4] * a[2] * a[13] - a[12] * a[1] * a[6] + a[12] * a[2] * a[5];
  o[3] = -a[1] * a[6] * a[11] + a[1] * a[7] * a[10] + a[5] * a[2] * a[11] - a[5] * a[3] * a[10] - a[9] * a[2] * a[7] + a[9] * a[3] * a[6];
  o[7] = a[0] * a[6] * a[11] - a[0] * a[7] * a[10] - a[4] * a[2] * a[11] + a[4] * a[3] * a[10] + a[8] * a[2] * a[7] - a[8] * a[3] * a[6];
  o[11] = -a[0] * a[5] * a[11] + a[0] * a[7] * a[9] + a[4] * a[1] * a[11] - a[4] * a[3] * a[9] - a[8] * a[1] * a[7] + a[8] * a[3] * a[5];
  o[15] = a[0] * a[5] * a[10] - a[0] * a[6] * a[9] - a[4] * a[1] * a[10] + a[4] * a[2] * a[9] + a[8] * a[1] * a[6] - a[8] * a[2] * a[5];
  const det = a[0] * o[0] + a[1] * o[4] + a[2] * o[8] + a[3] * o[12];
  return o.map((v) => v / det);
}

/** (odo) -> the map similarity for that moment of the walk, or null. wins: placeOnShape's windows; P: the reference's. */
export function placerOf(wins, P, fallback = null) {
  return nearestOf(wins.filter((w) => w.T).map((w) => ({ c: w.c, M: compose({ ...P, s: 1 }, w.T) })), fallback);
}
/** The same from stretches already on the map: [{ c, M, up }], up the height to add when the placing gives one (walk_graph.py).
 *  sd: null, which only the graph writes: a part of a laid walk nothing tied to the others, left where it was. What stands there is marked `loose`
 *  (moveTwin writes it beside the pictures and the near looks): its ground is not held by one number with the rest (walk-ground.js; docs/TWIN-TUNING.md 6.30) */
export function nearestOf(wins, fallback = null) {
  const ok = wins.map((w) => (w.none || (w.up == null && w.sd !== null) ? w : { c: w.c, M: { ...w.M, ...(w.up == null ? {} : { up: w.up }), ...(w.sd === null ? { loose: true } : {}) } }));
  return (odo) => {
    let best = null, bd = Infinity;
    for (const w of ok) { const d = Math.abs(w.c - odo); if (d < bd) { bd = d; best = w; } }
    return best && bd <= 30 && !best.none ? best.M : fallback;      // (none: the walk stands in another frame here, and nothing placed it: `carried`)
  };
}

/** Some stretches of a walk placed, [{ c, M }], and the middles of all of them: what lies past a placed one's reach goes by the nearest in its own part of
 *  the walk (never across a break of the tracking), marked loose (sd: null, as nearestOf reads it). AND ONE TO EITHER SIDE OF EACH BREAK, as hold.js has them:
 *  the readers take the nearest whatever lies between, and the 60 to 100 ft after a jump went by the part before it, up to 125 ft off (made-up yards, 2026-12-25).
 *  farM: past so much walking from a placed one nothing is carried (none).
 *  A part with no stretch placed at all has no place, and says so there (none: true; read by nearestOf, tune_prep.py on_map and cloud-view.js). -> all of them, in order */
export function carried(wins, middles, breaks = [], farM = Infinity) {
  const part = (o) => { let k = 0; while (k < breaks.length && breaks[k] <= o) k++; return k; }, out = [...wins];
  for (const c of middles) {
    let best = null, bd = Infinity; for (const w of wins) { const d = Math.abs(w.c - c); if (d < bd && part(w.c) === part(c)) { bd = d; best = w; } }
    if (best && bd > WIN_M) out.push({ c, M: best.M, ...(bd > farM ? { none: true } : { sd: null }) });
  }
  const near = (c, l) => l.reduce((a, w) => (!a || Math.abs(w.c - c) < Math.abs(a.c - c) ? w : a), null);
  if (wins.length) breaks.forEach((b, k) => {
    for (const [c, p] of [[b - 0.05, k], [b + 0.05, k + 1]]) {
      const own = near(c, wins.filter((w) => part(w.c) === p)), d = own ? Math.abs(own.c - c) : Infinity;
      if (d > 0.1) out.push({ c, M: (own || near(c, wins)).M, ...(!own ? { none: true } : d > WIN_M || own.sd === null ? { sd: null } : {}) });
    }
  });
  return out.sort((a, b) => a.c - b.c);
}

/** The track's records as hold.js takes them: [t s, metres walked, x, y, z, state], as the phone kept them (before moveTwin). */
export function trackRecs(dir) {
  const out = [];
  for (const f of readdirSync(dir).filter((x) => /^track-\d{4}\.bin$/.test(x)).sort()) {
    const b = readFileSync(join(dir, f)), a = new Float32Array(b.buffer.slice(b.byteOffset, b.byteOffset + Math.floor(b.byteLength / 4) * 4));
    for (let i = 0; i + TRACK_REC <= a.length; i += TRACK_REC) out.push([a[i], a[i + 1], a[i + 2], a[i + 3], a[i + 4], a[i + 9]]);
  }
  return out;
}

/** THE STRETCHES HELD TOGETHER over 394 ft of walking, never across a jump (hold.js; 2026-12-23, docs/TWIN-TUNING.md 6.7:
 *  placed each by itself they bent the walk). wins: [{ c, M }]. HOLD says whether the maps get it; whatever it says,
 *  TUNE_NEW=hold asks for it and TUNE_OLD=hold for the stretches as they came. */
export const HOLD = false;      // not until it has passed on the walks it was not chosen on
export function heldTogether(wins, dir) {
  const asked = (process.env.TUNE_NEW || '').split(/[\s,]+/).includes('hold');
  if (turnedBack('hold') || !(HOLD || asked)) return { windows: wins, breaks: 0, held: false };
  return { ...holdStretches(wins, trackRecs(dir)), held: true };
}

/**
 * A WALK PLACED BY ITS OWN CORNERS, A STRETCH AT A TIME (2026-12-07; docs/SCAN-PLAN.md 183). The owner, of a walk whose
 * track jumped late: "whenever i looked at a roof corner, the points In placed were still within a few inches of the
 * roof corners, there was only big jumps towards the end. It feels like there should've been something usable from
 * that". When a walk cannot be matched to the map's reference, its own corners were its only other way onto the map,
 * and that way took ONE fit for the whole walk or nothing.
 *
 * THE RULE, AS THE OWNER CORRECTED ITS FIRST FORM THE SAME DAY (which asked for two corners within 130 ft of walking,
 * every one within 2 ft): "130 feet is probably too strict... a perimeter walk around the outside of the yard or just
 * a deep backyard"; "2 strongly agreeing corners should override a 3rd off corner" (a wrong corner marked by mistake:
 * "the other corners were correct within inches"); "every corner having to agree within 2 feet penalizes using many
 * corners as references". So:
 *   - NO REACH. A stretch far from any mark is placed by the marks it has, however far back, as one fit always was.
 *   - THE MARKS ARE READ IN THE ORDER THEY WERE MADE, AS GROUPS THAT AGREE. A mark joins the group before it when it
 *     lands within `tol` of its place under that group's fit AT ITS OWN MOMENT (the fit leans on the marks nearest in
 *     the walk, so slow drift between marks far apart is not a disagreement).
 *   - A MARK THAT DOES NOT JOIN is one of two things, told apart by what comes after it. If the marks after it go on
 *     agreeing with the group, it is A WRONG MARK (the wrong corner aimed at) and is left out by itself: the others
 *     stand. If the marks after it agree with IT, the track JUMPED: the group ends at its last mark, a new one begins
 *     here, and only the stretch between the two (where the jump fell) is not placed.
 *   - A group needs two different corners to place anything. The first group also places the walk before its first
 *     mark, the last the walk after its last.
 * marks: [{ id, ar: [u, v], map: [e, n], odo }]. -> (odo) -> the fit there, or null; .groups and .left say what was made.
 */
export function cornersPlacer(marks, { tol = 0.6, ahead = 4 } = {}) {
  const M = (marks || []).filter((m) => m?.ar && m?.map && Number.isFinite(m.odo)).sort((a, b) => a.odo - b.odo);
  const distinct = (g) => new Set(g.map((m) => m.id)).size;
  const dAr = (a, b) => Math.hypot(a.ar[0] - b.ar[0], a.ar[1] - b.ar[1]), dMap = (a, b) => Math.hypot(a.map[0] - b.map[0], a.map[1] - b.map[1]);
  /** Does m agree with the group g (at m's own moment)? */
  const joins = (g, m) => {
    if (distinct(g) >= 2) {
      const T = fitAt(g, m.odo); if (!T) return false;
      const [e, n] = place(T, m.ar[0], m.ar[1]);
      return Math.hypot(e - m.map[0], n - m.map[1]) <= tol;
    }
    // one corner so far: the two marks must lie as far apart for the phone as on the map
    return g.every((q) => Math.abs(dAr(q, m) - dMap(q, m)) <= tol);
  };
  const groups = [], left = [];
  let g = [];
  for (let i = 0; i < M.length; i++) {
    const m = M[i];
    if (!g.length || joins(g, m)) { g.push(m); continue; }
    // what do the next few marks say: with the group (m is a wrong mark), or with m (the track jumped)?
    let withGroup = 0, withMark = 0, trial = [...g], fresh = [m];
    for (const q of M.slice(i + 1, i + 1 + ahead)) {
      if (joins(trial, q)) { withGroup++; trial.push(q); }
      if (joins(fresh, q)) { withMark++; fresh.push(q); }
    }
    if (withGroup > 0 && withGroup >= withMark) { left.push(m); continue; }
    if (withMark === 0 && withGroup === 0 && i + 1 < M.length) { left.push(m); continue; }   // nobody agrees with it, and the walk goes on: a wrong mark
    groups.push(g); g = [m];
  }
  if (g.length) groups.push(g);
  const good = groups.filter((x) => distinct(x) >= 2);
  const spans = good.map((x, k) => ({ g: x, from: k === 0 && groups[0] === x ? -Infinity : x[0].odo, to: k === good.length - 1 && groups[groups.length - 1] === x ? Infinity : x[x.length - 1].odo }));
  const memo = new Map();
  const at = (odo) => {
    const k = Math.round(odo);                     // a fit a metre of walking is plenty
    if (memo.has(k)) return memo.get(k);
    const sp = spans.find((x) => k >= x.from && k <= x.to);
    const T = sp ? fitAt(sp.g, k) : null;
    memo.set(k, T);
    return T;
  };
  at.groups = groups.map((x) => ({ marks: x.length, corners: distinct(x), from: x[0].odo, to: x[x.length - 1].odo }));
  at.left = left.map((m) => m.id);
  return at;
}

/** How much of a walk a placer places: the track's own records. */
function cornersPlace(dir, at) {
  let all = 0, placed = 0; const sizes = [];
  for (const f of readdirSync(dir).filter((x) => /^track-\d{4}\.bin$/.test(x))) {
    const b = readFileSync(join(dir, f)), a = new Float32Array(b.buffer.slice(b.byteOffset, b.byteOffset + Math.floor(b.byteLength / 4) * 4));
    for (let i = 0; i + TRACK_REC <= a.length; i += TRACK_REC) { all++; const T = at(a[i + 1]); if (T) { placed++; sizes.push(T.s ?? 1); } }
  }
  return { all, placed, sizes };
}
const enough = (all, placed) => all > 0 && placed >= 0.2 * all;

/** (word photoplace, docs/TWIN-TUNING.md 6.75) WOULD THE UPDATE LEAVE THIS WALK WITH NO PLACE? Asked after --plan and before the move, by what the move itself will ask; nothing is written. -> { lost, why } */
export function noPlace(dir) {
  const has = (re) => readdirSync(dir).filter((f) => re.test(f)).length, live = readJson(dir, 'live.json') || {};
  if (readJson(dir, 'onref.json')?.windows?.length) return { lost: false, why: 'it is on the map\'s reference' };
  if (readJson(dir, 'fit.json')?.ok || fitOf(live).ok) return { lost: false, why: 'its own corners\' one fit places it' };
  if (has(/^key-.*\.jpg$/) < 8 || !has(/^cloud-\d+\.bin$/) || !has(/^track-\d{4}\.bin$/)) return { lost: false, why: 'it kept no photos, points or track to look for it by (a recording)' };
  const g = keepPlan(live.marks || [], []).g;
  if (g?.ok) {
    const left = new Set(g.left || []), { all, placed } = cornersPlace(dir, cornersPlacer((live.marks || []).filter((m) => !left.has(m.id))));
    if (enough(all, placed)) return { lost: false, why: 'its own corners, a stretch at a time, place enough of it' };
  }
  return { lost: true, why: 'neither the reference nor its corners place it' };
}

/** A walk's own corners, tried a stretch at a time, when the reference could not place it. -> true when it was moved.
 *  (castScale since 2026-12-23, docs/TWIN-TUNING.md 3: the walk's places were stretched by its corners' own size and
 *  nothing said so, so its pictures' depth was cast unstretched; TUNE_OLD=castscale leaves it out again) */
export function byCorners(dir, marks, g, own, why) {
  const at = cornersPlacer(marks);
  const { all, placed, sizes } = cornersPlace(dir, at);
  if (!enough(all, placed)) { console.log(`On the reference: NOT done (${why}); its own corners, a stretch at a time, place ${all ? Math.round(100 * placed / all) : 0}% of the walk: too little, left by its own fit.`); return false; }
  const mv = moveTwin(dir, at);
  sizes.sort((a, b) => a - b);
  const size = sizes[sizes.length >> 1], old = turnedBack('castscale');
  writeFileSync(join(dir, 'fit.json'), JSON.stringify({ ok: true, T: { theta: 0, tx: 0, ty: 0, s: 1 }, n: g.n, worstM: 0.6, by: 'its corners, a stretch at a time', share: +(placed / all).toFixed(3), ...(old ? {} : { castScale: size }), closing: own.closing || null }));
  console.log(`On the reference: NOT done (${why}). PLACED BY ITS OWN CORNERS, A STRETCH AT A TIME: ${Math.round(100 * placed / all)}% of the walk placed, by ${at.groups.filter((x) => x.corners >= 2).length} group${at.groups.filter((x) => x.corners >= 2).length === 1 ? '' : 's'} of marks that agree (${at.groups.length - 1} jump${at.groups.length === 2 ? '' : 's'} found, ${at.left.length} mark${at.left.length === 1 ? '' : 's'} left out as wrong); ${mv.pts.toLocaleString()} points moved onto the map, ${mv.dropped.toLocaleString()} in the rest dropped; ${mv.keys} pictures' poses moved. Its metres stretched ${((size - 1) * 100).toFixed(1)}% in the middle (${((sizes[0] - 1) * 100).toFixed(1)} to ${((sizes[sizes.length - 1] - 1) * 100).toFixed(1)}%)${old ? '; its pictures\' depth NOT, as before 2026-12-23 (TUNE_OLD castscale)' : ', and its pictures\' depth with them'}.`);
  return true;
}

export function moveTwin(dir, at) {
  let pts = 0, dropped = 0;
  /* WHOSE GROUND A POINT CARRIES, read before anything is stretched (2026-12-23, docs/TWIN-TUNING.md 3): the page writes
     under each point either its column's own floor, which stands on 5 cm steps (scan/lib/locate.js floorOf: a bin's
     middle, FLOOR_BIN), or, past 20 ft and for the once-a-second wide look, the crosshair's running average, which stands
     anywhere. The step tells them apart (an average falls on one by luck once in thousands); once stretched it cannot.
     Kept beside the walk, a byte a point in the order of the parts (ground-own.bin), for plants.py */
  const own = [], onStep = (g) => { const k = g / FLOOR_BIN - 0.5; return Math.abs(k - Math.round(k)) < 1e-4 ? 1 : 0; };
  for (const f of readdirSync(dir).filter((x) => /^cloud-\d{4}\.bin$/.test(x)).sort()) {
    const b = readFileSync(join(dir, f)), a = new Float32Array(b.buffer.slice(b.byteOffset, b.byteOffset + Math.floor(b.byteLength / 24) * 24));
    for (let i = 0; i + 5 < a.length; i += 6) {
      own.push(onStep(a[i + 5]));
      const T = at(a[i + 1]);
      if (!T) { a[i + 2] = a[i + 3] = a[i + 4] = NaN; dropped++; continue; }
      const s = T.s ?? 1, up = T.up ?? 0, [e, n] = place(T, a[i + 2], -a[i + 4]);
      a[i + 2] = e; a[i + 4] = -n; a[i + 3] = a[i + 3] * s + up; a[i + 5] = a[i + 5] * s + up; pts++;
    }
    writeFileSync(join(dir, f), Buffer.from(a.buffer));
  }
  if (own.length) writeFileSync(join(dir, 'ground-own.bin'), Buffer.from(own));
  // the camera's track, and each picture's pose (by its own odometer reading, else the track's nearest in time)
  const track = [];
  for (const f of readdirSync(dir).filter((x) => /^track-\d{4}\.bin$/.test(x))) {
    const b = readFileSync(join(dir, f)), a = new Float32Array(b.buffer.slice(b.byteOffset, b.byteOffset + Math.floor(b.byteLength / 4) * 4));
    for (let i = 0; i + TRACK_REC <= a.length; i += TRACK_REC) {
      const T = at(a[i + 1]);
      track.push([a[i], a[i + 1], a[i + 2], a[i + 3], a[i + 4]]);   // as it was, for the pictures' convention below
      if (!T) { a[i + 2] = a[i + 3] = a[i + 4] = NaN; continue; }
      const s = T.s ?? 1, [e, n] = place(T, a[i + 2], -a[i + 4]);
      a[i + 2] = e; a[i + 4] = -n; a[i + 3] = a[i + 3] * s + (T.up ?? 0);
    }
    writeFileSync(join(dir, f), Buffer.from(a.buffer));
  }
  track.sort((p, q) => p[0] - q[0]);
  const near = (t) => { let lo = 0, hi = track.length - 1; while (hi - lo > 1) { const m = (lo + hi) >> 1; if (track[m][0] < t) lo = m; else hi = m; } return track.length ? (Math.abs(track[lo][0] - t) < Math.abs(track[hi][0] - t) ? track[lo] : track[hi]) : null; };
  let keys = 0, inverted = 0, votes = 0;
  const keyFiles = readdirSync(dir).filter((x) => /^keys-\d{4}\.json$/.test(x));
  // the pictures' convention, as segment_study.pose_keys finds it: whichever reading puts the cameras on the track
  for (const f of keyFiles) for (const k of readJson(dir, f) || []) {
    const r = near(k.t); if (!r || !k.view) continue;
    const V = k.view, I = inv4(V), dA = Math.hypot(V[12] - r[2], V[13] - r[3], V[14] - r[4]), dB = Math.hypot(I[12] - r[2], I[13] - r[3], I[14] - r[4]);
    votes++; if (dB < dA) inverted++;
  }
  const appWay = votes && inverted * 2 > votes;   // the view kept is session to camera (the app)
  for (const f of keyFiles) {
    const list = readJson(dir, f) || [];
    for (const k of list) {
      if (!k.view) continue;
      const r = near(k.t), T = at(Number.isFinite(k.odo) ? k.odo : r ? r[1] : 0);
      if (!T) { k.view = null; continue; }
      const M = m4Of(T);
      k.view = appWay ? mul(k.view, inv4(M)) : mul(M, k.view); if (T.loose) k.loose = 1;
      keys++;
    }
    writeFileSync(join(dir, f), JSON.stringify(list));
  }
  // THE NEAR LOOKS, THE FEET AND THE TRACKED POINTS (bridges 13, 11, 12; 2026-12-06): each by its own moment of the walk
  // (the track's record nearest in time gives the odometer, the odometer the stretch's place). Until now they were left
  // in the session's frame beside pictures that had been moved: on a walk put on the map through the reference they did
  // not lie where its pictures did. A near look's squares are quarter-metre squares of the SESSION, which a turn does
  // not keep square, so each is moved as its middle point and written in the map's millimetres (moved: true; the
  // reader, cloud_study.near_cells, takes either form). What falls in no placed stretch is dropped.
  // THEIR CLOCK IS NOT THE TRACK'S: these carry the frame's own clock in milliseconds, the track the seconds since the
  // twin began. The two are set on one another by PLACE: wherever a record's camera lies within 2 in of a track
  // record, the difference of their clocks is a vote; the second with the most votes is the offset (a place passed
  // twice votes twice, once wrongly, and is outvoted). No offset found: nothing of these is moved, and they are left out.
  const recs = [];
  for (const f of readdirSync(dir).filter((x) => /^(near|feet)-\d{4}\.json$/.test(x))) { const j = readJson(dir, f); if (j && !j.moved) for (const R of (j.looks || j.feet || [])) recs.push(R); }
  let off = null;
  if (recs.length && track.length) {
    const votes = [], step = Math.max(1, Math.floor(recs.length / 400));
    for (let i = 0; i < recs.length; i += step) { const R = recs[i]; for (const r of track) if (Math.abs(r[2] - R[1]) < 0.05 && Math.abs(r[4] - R[3]) < 0.05 && Math.abs(r[3] - R[2]) < 0.05) votes.push(r[0] - R[0] / 1000); }
    votes.sort((a, b) => a - b);
    let best = 0, at0 = 0;
    for (let i = 0, j = 0; i < votes.length; i++) { while (votes[i] - votes[j] > 1) j++; if (i - j + 1 > best) { best = i - j + 1; at0 = j; } }
    if (best >= 20) off = votes[at0 + (best >> 1)];
  }
  const nearMs = (ms) => (off == null ? null : near(ms / 1000 + off));
  let looks = 0, looksOut = 0;
  for (const f of readdirSync(dir).filter((x) => /^near-\d{4}\.json$/.test(x))) {
    const j = readJson(dir, f); if (!j || !Array.isArray(j.looks) || j.moved) continue;
    const cell = j.cellM || 0.25, kept = [];
    for (const L of j.looks) {
      const r = nearMs(L[0]), T = r ? at(r[1]) : null;
      if (!T) { looksOut++; continue; }
      const sc = T.s ?? 1, up = T.up ?? 0, [ce, cn] = place(T, L[1], -L[3]), sq = L[4], out = [];
      for (let i = 0; i + 3 < sq.length; i += 4) {
        const [e, n] = place(T, (sq[i] + 0.5) * cell, -((sq[i + 1] + 0.5) * cell));
        out.push(Math.round(e * 1000), Math.round(-n * 1000), Math.round(sq[i + 2] * sc + up * 1000), sq[i + 3]);
      }
      kept.push([L[0], +ce.toFixed(3), +(L[2] * sc + up).toFixed(3), +(-cn).toFixed(3), out, ...(T.loose ? [1] : [])]); looks++;
    }
    writeFileSync(join(dir, f), JSON.stringify({ ...j, moved: true, frame: "the map's metres (x east, z south, y up), a square as its middle point in millimetres", looks: kept }));
  }
  for (const f of readdirSync(dir).filter((x) => /^feet-\d{4}\.json$/.test(x))) {
    const j = readJson(dir, f); if (!j || !Array.isArray(j.feet) || j.moved) continue;
    const kept = [];
    for (const R of j.feet) {
      const r = nearMs(R[0]), T = r ? at(r[1]) : null;
      if (!T) continue;
      const sc = T.s ?? 1, up = T.up ?? 0, [ce, cn] = place(T, R[1], -R[3]);
      const hits = (R[4] || []).map((h) => { const [e, n] = place(T, h[2], -h[4]); return [h[0], h[1], +e.toFixed(3), +(h[3] * sc + up).toFixed(3), +(-n).toFixed(3), h[5], h[6], h[7] == null ? null : +(h[7] * sc + up).toFixed(3), h[8] ?? null]; });
      kept.push([R[0], +ce.toFixed(3), +(R[2] * sc + up).toFixed(3), +(-cn).toFixed(3), hits]);
    }
    writeFileSync(join(dir, f), JSON.stringify({ ...j, moved: true, feet: kept }));
  }
  for (const f of readdirSync(dir).filter((x) => /^pts-\d{4}\.json$/.test(x))) {
    const j = readJson(dir, f); if (!j || !Array.isArray(j.points) || j.moved) continue;
    const kept = [];
    for (const P of j.points) {
      const r = nearMs(P[7]), T = r ? at(r[1]) : null;      // by when it was last seen: its place then is the one kept
      if (!T) continue;
      const sc = T.s ?? 1, [e, n] = place(T, P[1], -P[3]);
      kept.push([P[0], +e.toFixed(3), +(P[2] * sc + (T.up ?? 0)).toFixed(3), +(-n).toFixed(3), P[4], P[5], P[6], P[7]]);
    }
    writeFileSync(join(dir, f), JSON.stringify({ ...j, moved: true, points: kept }));
  }
  // THE SURFACES ARCORE FOUND (planes.json, bridge 10): each plane by the moment of the walk nearest it, the track's
  // point nearest its middle (a plane has no moment of its own: ARCore keeps moving it as it sees more)
  let planes = 0;
  const pj = readJson(dir, 'planes.json');
  if (pj && Array.isArray(pj.planes) && track.length) {
    const kept = [];
    for (const pl of pj.planes) {
      const xyz = pl[3];
      if (!Array.isArray(xyz) || xyz.length < 9) continue;
      let cx = 0, cz = 0; const nv = Math.floor(xyz.length / 3);
      for (let i = 0; i < nv; i++) { cx += xyz[3 * i]; cz += xyz[3 * i + 2]; }
      cx /= nv; cz /= nv;
      let best = null, bd = Infinity;
      for (const r of track) { const d = (r[2] - cx) ** 2 + (r[4] - cz) ** 2; if (d < bd) { bd = d; best = r; } }
      const T = best ? at(best[1]) : null;
      if (!T) continue;
      const s = T.s ?? 1, out = [];
      for (let i = 0; i < nv; i++) { const [e, n] = place(T, xyz[3 * i], -xyz[3 * i + 2]); out.push(+e.toFixed(3), +(xyz[3 * i + 1] * s + (T.up ?? 0)).toFixed(3), +(-n).toFixed(3)); }
      kept.push([pl[0], pl[1], pl[2], out]);
    }
    writeFileSync(join(dir, 'planes.json'), JSON.stringify({ ...pj, moved: 'onto the map by the reference', planes: kept }));
    planes = kept.length;
  }
  return { looks, looksOut, clockOff: off, pts, dropped, keys, appWay, planes };
}

async function main() {
  const args = process.argv.slice(2), take = (w) => { const i = args.indexOf(w); return i >= 0 && !!args.splice(i, 1); }, plan = take('--plan'), move = take('--move');
  if (take('--noplace')) { const r = noPlace(args[0]); console.log(`${r.lost ? 'NO PLACE' : 'not looked for by its photos'}: ${r.why}.`); process.exitCode = r.lost ? 0 : 4; return; }
  const mi = args.indexOf('--mend'), mend = mi >= 0 ? args.splice(mi, 2)[1] : null, [dir, refFile] = args;
  // --move with an onref.json beside the walk: by that. Without one, all of it as ever (its own corners may still place it)
  if (move && readJson(dir, 'onref.json')?.windows?.length) { moveOnto(dir, mend); return; }
  const found = await placeIt(dir, refFile, plan);
  if (plan) return;
  if (found) moveOnto(dir, mend); else if (mend) layMended(dir, mend);
}

/** Where the walk goes: onref.json written (-> true), or the walk moved by its own corners a stretch at a time, or left (-> false).
 *  plan: nothing is moved, and what only its own corners can place is said and left for the move. */
async function placeIt(dir, refFile, plan) {
  const byOwn = (...a) => { if (!plan) return byCorners(...a); console.log(`On the reference: NOT done (${a[4]}); its own corners are tried at the move.`); return true; };
  const meta = readJson(dir, 'meta.json') || {}, live = readJson(dir, 'live.json') || {};
  if (!meta.map) throw new Error('the walk names no map');
  const g = keepPlan(live.marks || [], []).g;
  const byShape = stepOn(BY_SHAPE, 'byshape'), half = stepOn(HALF_WALK, 'halfwalk'), two = stepOn(TWO_CORNERS, 'twocorners');
  if (!g?.ok && !byShape && !two) { console.log(`On the reference: NOT done (its corners cannot be trusted: ${g?.why || 'none agree'}); left by its own fit.`); return false; }
  const bytes = refFile ? readFileSync(refFile) : await readObject(BUCKET, `refs/${meta.map}.bin`);      // (null: the map has none; a read the store refuses throws, and is not "none")
  const ref = bytes ? decodeRef(new Uint8Array(bytes)) : null;
  if (!ref && two && !fitOf(live).ok) { if (plan) console.log('On the reference: the map has none; its corners are tried at the move.'); else if (!g?.ok || !byCorners(dir, (live.marks || []).filter((m) => !(g.left || []).includes(m.id)), g, fitOf(live), 'the map has no reference')) weakly(dir, live); return false; }
  if (!g?.ok) {
    const why = `its corners cannot be trusted: ${g?.why || 'none agree'}`;
    if (ref && byShape && shapeAlone(dir, ref, live, why)) return true;
    console.log(`On the reference: NOT done (${why}${ref && byShape ? ', and its shape finds no place there' : ''}); left by its own fit.`); return false;
  }
  const left = new Set(g.left || []);
  const marks = (live.marks || []).filter((m) => !left.has(m.id));
  const own0 = fitOf(live);
  // (a walk its own single fit already places is left to it, as before: only a walk with NO fit is tried a stretch at a time)
  if (!ref) { if (own0.ok || !byOwn(dir, marks, g, own0, 'the map has no reference')) console.log('On the reference: NOT done (the map has no reference); left by its own fit.'); return false; }
  const res = placeOnShape(ref, twinPoints(dir), marks, [], { sized: process.env.PLAN_SIZED !== 'no' });
  const own = fitOf(live);
  let ok = res.windows.filter((w) => w.T), more = null, kept = false;
  if (byShape) {
    // (held within a metre of its corners a stretch lands whatever they say, for lawn lies on lawn: so what it lies on is asked, and only when that does not speak for it is it looked for elsewhere)
    const S = ok.length ? spokenOn(ref, res) : null, poor = !S || S.share < SPOKEN || ok.length < res.windows.length / 2;
    if (S) console.log(`    where its corners put it, both saw the same thing in ${S.yes} squares and not in ${S.no} (${Math.round(100 * S.share)}%).`);
    if (poor && shapeAlone(dir, ref, live, ok.length ? 'its corners\' place is not what the earlier walks saw there' : 'no stretch of it matched where its corners put it', S && S.share < SPOKEN ? S.share : 0)) return true;
  }
  if (half && ok.length >= 2) {
    // a stretch that no other bears out (past the walk's drift between them) is a wrong match, and carries nothing
    const fine = borneOut(ok);
    if (fine.length >= 2) { kept = true; if (ok.length < res.windows.length / 2) ok = fine; more = own.ok ? null : res.windows.map((w) => w.c); }
  }
  let said = null;
  if (stepOn(EACH_SAID, 'eachsaid') && ok.length >= res.windows.length / 2) {
    said = eachSaid(ref, ok); const good = said.filter((s) => s.ok).map((s) => s.w); console.log(countSaid(said));
    if (good.length >= 2 && good.length < ok.length) { kept = true; ok = good; more = res.windows.map((w) => w.c); }
  }
  // a walk with no stretch at all (0 of 0) was taken as placed and ranked with the well placed (2026-11-27 repool run)
  if (!ok.length) { if (own.ok || !byOwn(dir, marks, g, own, `no stretch of it could be matched: ${res.windows.length} tried`)) console.log(`On the reference: NOT done (no stretch of it could be matched: ${res.windows.length} tried); left by its own fit.`); return false; }
  if (!kept && ok.length < res.windows.length / 2) { if (own.ok || !byOwn(dir, marks, g, own, `only ${ok.length} of ${res.windows.length} stretches matched`)) console.log(`On the reference: NOT done (only ${ok.length} of ${res.windows.length} stretches matched); left by its own fit.`); return false; }
  // how far the reference puts the walk from where its own corners did, along the walk (the gap the old way left)
  const gaps = own.ok ? ok.map((w) => { const M = compose({ ...(ref.P || {}), s: 1 }, w.T); const pc = w.part.stand[Math.floor(w.part.stand.length / 2)]; if (!pc) return null; const a = place(M, pc[0], pc[1]), b = place(own.T, pc[0], pc[1]); return Math.hypot(a[0] - b[0], a[1] - b[1]); }).filter((x) => x != null).sort((a, b) => a - b) : [];
  const h = heldTogether(ok.map((w) => ({ c: w.c, M: compose({ ...(ref.P || { theta: 0, tx: 0, ty: 0 }), s: 1 }, w.T) })), dir);
  if (more) { h.windows = carried(h.windows, more, trackBreaks(trackRecs(dir))); const l = h.windows.filter((w) => w.sd === null).length; if (l) console.log(`    ${l} stretches with no match of their own go by the nearest that has one, marked loose.`); }
  // how each moment of the walk goes onto the map: read by the move below, by the 3D view of every walk of the map
  // (cloud-view.js ?all=1), and by walk_graph.py, which may put its own in its place (lay-walks.sh)
  const r4 = (v) => +(+v).toFixed(5);
  writeFileSync(join(dir, 'onref.json'), JSON.stringify({ v: 1, by: 'the reference', reachM: 30, ...(h.held ? { held: true } : {}), ...(said ? { said: saidAs(said) } : {}), windows: h.windows.map(({ c, M, sd, none }) => ({ c: +c.toFixed(2), M: { theta: r4(M.theta), tx: r4(M.tx), ty: r4(M.ty), s: r4(M.s ?? 1) }, ...(sd === null ? { sd } : {}), ...(none ? { none } : {}) })), fallback: own.ok ? own.T : null, n: g.n, worstM: g.worstM, closing: own.closing || null }));
  console.log(`On the reference: ${ok.length} of ${res.windows.length} stretches matched${h.held ? `, held together over 394 ft of walking${h.breaks ? ` and never across its ${h.breaks} jump${h.breaks === 1 ? '' : 's'} of the tracking` : ''}` : ''}. Where it puts the walk against its own corners' one fit: ${gaps.length ? `middle ${(gaps[gaps.length >> 1] * 39.37).toFixed(0)} in, the most ${(gaps[gaps.length - 1] * 39.37).toFixed(0)} in` : 'not comparable'}.`);
  return true;
}

/** Of matched stretches, those another one near by in the same part of the walk puts in the same place. */
export const borneOut = (ok) => ok.filter((w) => ok.some((x) => x !== w && x.k === w.k && Math.abs(x.c - w.c) <= 2 * WIN_M && sameFix(x.T, w.T, w.part.stand[w.part.stand.length >> 1])));

/* EACH STRETCH SPEAKS FOR ITSELF (word eachsaid, off; docs/TWIN-TUNING.md 6.69). A stretch held near its place matches whatever it lies on, for 12% of its points landing is enough and
   lawn lies on lawn; the whole walk's share hides it. Asked one by one (qo1, qo2) the stretches fall in two heaps, 30% and up and, on the second lot, one in six under 25%; and places
   more than 15 ft off get 15 to 40%. So one that says no to more than TOLD_NO of enough squares places nothing: its moments go by the nearest that does, loose. Where only its shape
   holds it, too few squares is no word for it either, and past CARRY_M of walking nothing is carried: the walk has no place there. */
export const EACH_SAID = false, TOLD_NO = 0.3, SAID_OF = 150, CARRY_M = 60;
const listed = (a) => { const o = []; for (let i = 0; i + 2 < a.length; i += 3) o.push([a[i], a[i + 1], a[i + 2]]); return o; };
export function eachSaid(ref, wins, { alone = false } = {}) {
  const had = { stand: listed(ref.stand), ground: listed(ref.ground) }, said = [];
  for (const w of wins) {
    const put = (l) => voxel(l.map((p) => { const q = place(w.T, p[0], p[1]); return [q[0], q[1], p[2] + (w.f?.tz || 0)]; })), S = spokenFor({ stand: put(w.part.stand), ground: put(w.part.ground) }, had), n = S.yes + S.no;
    said.push({ w, c: w.c, n, share: S.share, ok: n >= SAID_OF ? S.share >= TOLD_NO : !alone });
  }
  return said;
}
const saidAs = (said) => said.map((s) => ({ c: +s.c.toFixed(2), n: s.n, share: +s.share.toFixed(3), ok: s.ok }));
const countSaid = (said) => `    each stretch asked by itself: ${said.filter((s) => !s.ok).length} of ${said.length} not spoken for (${said.filter((s) => !s.ok && s.n >= SAID_OF).length} told no, ${said.filter((s) => !s.ok && s.n < SAID_OF).length} with too little to go by): they place nothing.`;

/** (word asked, the bench) EACH STRETCH ASKED BY ITSELF: where both looked, the same thing in how many of the squares, where the whole walk's place has it, where another placing
 *  has it (today's onref.json, PLAN_NOW) and in the best place anywhere. Says whether a stretch far off could have been known for one. Shares and distances alone, nothing of where. */
export function askedAll(ref, wins, breaks, today = null, log = (l) => console.log(l)) {
  const l3 = (a) => { const o = []; for (let i = 0; i + 2 < a.length; i += 3) o.push([a[i], a[i + 1], a[i + 2]]); return o; }, had = { stand: l3(ref.stand), ground: l3(ref.ground) };
  const J = (() => { try { return JSON.parse(readFileSync(today, 'utf8')); } catch { return null; } })(), at = J ? nearestOf(J.windows, J.fallback) : () => null, back = invert({ ...(ref.P || { theta: 0, tx: 0, ty: 0 }), s: 1 }), out = [];
  const said = (part, T, tz) => { const put = (l) => voxel(l.map((p) => { const q = place(T, p[0], p[1]); return [q[0], q[1], p[2] + (tz || 0)]; })), S = spokenFor({ stand: put(part.stand), ground: put(part.ground) }, had); return { n: S.yes + S.no, share: S.share }; };
  const from = (part, T) => { const f = shapeFix(ref, part, { prior: { T, searchM: 0.5, searchDeg: 1 }, step: 1, lead: 0, gate: 0, standGate: 0 }); return f.T ? { T: f.T, ...said(part, f.T, f.tz) } : null; };
  for (const w of wins) {
    const mid = w.part.stand[w.part.stand.length >> 1]; if (!mid) continue;
    const M = at(w.c), here = w.T ? { T: w.T, ...said(w.part, w.T, w.f?.tz) } : null, now = M ? from(w.part, compose(back, M)) : null, f = shapeFix(ref, w.part, { rivals: true, lead: 0, gate: 0, standGate: 0 });
    const any = (f.rivals || []).slice(0, 4).map((r) => ({ T: r.T, ...said(w.part, r.T, r.tz) })).sort((a, b) => b.share - a.share)[0] || null;
    const gap = (a, b) => { if (!a || !b) return null; const p = place(a.T, mid[0], mid[1]), q = place(b.T, mid[0], mid[1]); return { ft: Math.hypot(p[0] - q[0], p[1] - q[1]) * FT, deg: Math.abs((((a.T.theta - b.T.theta) * 180) / Math.PI + 540) % 360 - 180) }; };
    out.push({ c: w.c, k: w.k, how: w.how, here, now, any, hn: gap(here, now), an: gap(any, now) });
  }
  const s = (x) => (x ? `${Math.round(100 * x.share)}%/${x.n}` : '-'), g = (x) => (x ? `${x.ft.toFixed(0)}ft ${x.deg.toFixed(0)}d` : '-');
  log(`    EACH STRETCH ASKED (jumps at ${breaks.map((b) => Math.round(b * FT)).join(', ') || 'none'} ft): ft walked: held by | the whole's place | today's | the best anywhere | whole to today | best to today`);
  for (const o of out) log(`      ${Math.round(o.c * FT)}: ${/whole/.test(o.how) ? 'W' : /before/.test(o.how) ? 'B' : 'N'}${o.k} | ${s(o.here)} | ${s(o.now)} | ${s(o.any)} | ${g(o.hn)} | ${g(o.an)}`);
  return out;
}

/** A walk looked for on the map's reference by its shape alone (BY_SHAPE). over: how well it is spoken for where its corners have it, to be beaten. -> true: onref.json written */
function shapeAlone(dir, ref, live, why, over = 0) {
  const marks = (live.marks || []).filter((m) => m?.ar && m?.map && m.kind !== 'check' && Number.isFinite(m.odo)), breaks = trackBreaks(trackRecs(dir));
  console.log(`  LOOKED FOR BY ITS SHAPE ALONE (${why}):`);
  const res = placeByShape(ref, twinPoints(dir), { marks, breaks, log: (l) => console.log(l) });
  const ok = res.windows.filter((w) => w.T);
  if (stepOn(false, 'asked')) askedAll(ref, res.windows, breaks, process.env.PLAN_NOW);
  const told = res.parts.filter((p) => !p.why), S = { yes: told.reduce((a, p) => a + p.yes, 0), no: told.reduce((a, p) => a + p.no, 0) };
  if (!ok.length) return false;
  if (S.yes / Math.max(1, S.yes + S.no) < over + (stepOn(SHAPE_FIRST, 'shapefirst') ? 0 : CLEAR)) { console.log('    no better spoken for there than where its corners have it: left with them.'); return false; }
  /* A STRETCH THAT NO OTHER BEARS OUT carries nothing, and the rest are HELD TOGETHER as the walks by their corners are (2026-12-25: on the first lot one photo tie in
     twenty stood 11 ft or more apart by the shape and 4 ft by the corners; that lone wrong stretches did it was a guess, and the bench said no: docs/TWIN-TUNING.md 6.69) */
  const said = stepOn(EACH_SAID, 'eachsaid') ? eachSaid(ref, ok, { alone: true }) : null; if (said) console.log(countSaid(said));
  const fine = borneOut(said ? said.filter((s) => s.ok).map((s) => s.w) : ok), alone = ok.length - fine.length;
  if (fine.length < 2) { console.log('    no two stretches of it bear each other out: left.'); return false; }
  const P = { ...(ref.P || { theta: 0, tx: 0, ty: 0 }), s: 1 }, h = heldTogether(fine.map((w) => ({ c: w.c, M: compose(P, w.T) })), dir), at = nearestOf(h.windows);
  // a match of one stretch among many unmatched holds what its reach does; the rest of its part goes by it, loose (carried)
  const wins = carried(h.windows, res.windows.map((w) => w.c), breaks, said ? CARRY_M : Infinity), loose = wins.filter((w) => w.sd === null).length, r4 = (v) => +(+v).toFixed(5);
  const off = marks.map((m) => { const T = at(m.odo); if (!T) return null; const q = place(T, ...m.ar); return Math.hypot(q[0] - m.map[0], q[1] - m.map[1]) * FT; }).filter((x) => x != null).sort((a, b) => a - b);
  // n and worstM say what the corners vouch for, and here that is nothing: what reads them goes by `by` (surfaces.py BY_OTHERS)
  writeFileSync(join(dir, 'onref.json'), JSON.stringify({ v: 1, by: 'the reference', corners: 'not used', spoken: S, ...(said ? { said: saidAs(said) } : {}), reachM: 30, ...(h.held ? { held: true } : {}), windows: wins.map(({ c, M, sd, none }) => ({ c: +c.toFixed(2), M: { theta: r4(M.theta), tx: r4(M.tx), ty: r4(M.ty), s: r4(M.s ?? 1) }, ...(sd === null ? { sd } : {}), ...(none ? { none } : {}) })), fallback: null, n: 0, worstM: null, closing: fitOf(live).closing || null }));
  console.log(`On the reference: PLACED BY ITS SHAPE, ITS CORNERS NOT USED: ${ok.length} of ${res.windows.length} stretches${alone ? ` (${alone} borne out by no other, not used)` : ''}${loose ? `, ${loose} more carried from the nearest of them, loose` : ''}${wins.some((w) => w.none) ? ', and what lies past a jump of the tracking with no stretch placed is left out' : ''}. ${off.length ? `It puts the walk's ${off.length} marked corners ${off.map((x) => x.toFixed(1)).join(', ')} ft from where the lidar has them` : 'It has no marked corner to compare'}.`);
  return true;
}

/** A walk its corners could not place, on a map with no reference: laid by one loose fit of them (TWO_CORNERS), its error said, never under what a built thing may be placed by. */
function weakly(dir, live) {
  const p = keepPlan(live.marks || [], []), T = p.C, out = T ? p.use.map((m) => { const q = place(T, ...m.ar); return Math.hypot(q[0] - m.map[0], q[1] - m.map[1]); }) : [], closing = closingOf(live.marks || [], live.pins || []) || null, worst = Math.max(...out, closing?.m ?? 0);
  const n = new Set(p.use.map((m) => m.id)).size;
  if (!T || !(worst <= GROSS_M)) { console.log(`On the reference: NOT done (the map has no reference, and it is out by ${T ? `${(worst * FT).toFixed(1)} ft` : 'more than one fit can hold'}); left by its own fit.`); return; }
  writeFileSync(join(dir, 'fit.json'), JSON.stringify({ ok: true, weak: true, T: { theta: T.theta, tx: T.tx, ty: T.ty, s: T.s ?? 1 }, n, worstM: +Math.max(0.6, worst).toFixed(3), by: 'its corners, loosely', closing }));
  console.log(`On the reference: NOT done (the map has no reference). LAID LOOSELY BY ITS ${n} CORNERS, within ${(Math.max(0.6, worst) * FT).toFixed(1)} ft: a start only, and no built thing is placed by it.`);
}

export const VIDEO_PLACED = 'video-placed';      // tune_common.py's VP
/** THE MOVE ITSELF, by the walk's onref.json as it stands (2026-12-23: apart from the matching, so that the walks can be laid
 *  on one another between the two, lay-walks.sh). mend: a folder of the walk's old depth and label grids put back into their
 *  pictures' own frames (tune_lag.py --mend; the lag of before 2026-12-13), laid over the walk's. Once a walk only. */
export function moveOnto(dir, mend = null) {
  const o = readJson(dir, 'onref.json'), was = readJson(dir, 'fit.json');
  // (docs/TWIN-TUNING.md 6.92 (4) 5: a walk placed by the video's own solve is a bench print, never for a map)
  if ([o, was].some((x) => Object.values(x || {}).includes(VIDEO_PLACED))) throw new Error('placed by its own video, a bench print: REFUSED, never moved onto a map');
  if (o?.windows?.length) {
    if (was?.moved) throw new Error('the walk has been moved already');
    // (its size is that of what goes onto the map: not of a stretch the other walks say no to, apart.mjs, which can be the longer part of the walk)
    const mv = moveTwin(dir, nearestOf(o.windows, o.fallback || null)), ss = o.windows.filter((w) => !w.apart).map((w) => w.M.s ?? 1).sort((a, b) => a - b), by = o.by || 'the reference';
    writeFileSync(join(dir, 'fit.json'), JSON.stringify({ ok: true, T: { theta: 0, tx: 0, ty: 0, s: 1 }, n: o.n, worstM: o.worstM, by, castScale: ss[ss.length >> 1] || 1, closing: o.closing || null, moved: true }));
    console.log(`Moved onto the map (by ${by}, ${o.windows.length} stretches): ${mv.pts.toLocaleString()} points${mv.dropped ? `, ${mv.dropped.toLocaleString()} in no stretch and with no fit of its own dropped` : ''}; ${mv.keys} pictures' poses (${mv.appWay ? 'session to camera' : 'camera to session'}).`);
  }
  if (mend) layMended(dir, mend);
}
function layMended(dir, mend) {
  if (!existsSync(mend)) return;
  let put = 0;
  for (const f of readdirSync(mend)) if (/^key-\d+\.(rdepth|sdepth|sem|depth)$/.test(f) && existsSync(join(dir, f))) { copyFileSync(join(mend, f), join(dir, f)); put++; }
  if (put) writeFileSync(join(dir, 'grids-mended.json'), JSON.stringify({ put }));      // (said beside them: tune_lag.py must not put them right again)
  console.log(`  ${put.toLocaleString()} of its old depth and label grids put back into their pictures' own frames (docs/TWIN-TUNING.md 6.4).`);
}

if (process.argv[1] && process.argv[1].endsWith('twin-onref.mjs')) main().catch((e) => { console.log(`On the reference: ${e.message}`); process.exit(/could not be read from/.test(e.message) ? 3 : 1); });      // 3: the store would not answer
