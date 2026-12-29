/**
 * THE SHAPE BEARS IT OUT: MAY A WALK'S OWN SHAPE STAND WHERE ITS TRAIL IS MISSING? (core session, 2026-12-29; the rule, frozen: docs/TWIN-TUNING.md 6.91.)
 * READ ONLY: it places nothing, moves nothing, and no map, home or reference gets anything of it.
 *
 * The look by photos (photo_place.py) refuses a walk that only the bent way can place and no GPS trail of its own bears out. What a walk always has is
 * its shape: does what it saw stand where the OTHER walks saw it? Asked here of placings already kept (study/twin-tune/later-<run>.tar): no photo is
 * matched. The walk is put on the map by its placing file, stretch by stretch; from there it is asked by the live functions (refkeep.js placeOnShape, then
 * spokenOn), at that place and at the best other places its shape has. BORNE OUT wants four things: ENOUGH squares that agree (twice as many of a piece),
 * SPOKEN_WITH of the squares both looked at, CLEAR_WITH over the best other place, and the place moved WRONG_M or less when made good. AND STRETCH BY STRETCH
 * (between two losses of the phone's place), so that a good one does not carry a wrong one in: one keeps its place only if SAID_OF squares are told of it by itself,
 * SPOKEN_WITH of them agree and it moved WRONG_M or less; and the stretches kept must hold half of the feet the photos placed. One too thin to be told gets no place.
 *
 *   node scan/tools/shape-witness.mjs whole <out.bin> <raw-<walk> folder>...      the reference of ALL the walks laid together (for the strangers), as reference-laid.mjs makes it
 *   node scan/tools/shape-witness.mjs ask <out.json> <ref-<walk>.bin> <raw-<walk> folder> <its placing's onref.json> [--within <onref.json>] [--piece] [--told] [--until <s since 1970>] [--cores <n>]
 *                                      --within: only the feet that file gives a place; --piece: only a piece of a walk is asked (160 squares); --told: its nulls are not asked, and it is in no word; --cores: so many processes over the askings (the answer is the same)
 *   node scan/tools/shape-witness.mjs stranger <out.json> <the whole reference> <raw-<walk> folder> [--until <s>]     a walk of ANOTHER lot at its best place here, whole and in pieces
 *   node scan/tools/shape-witness.mjs read <run's kept json> <folder of the above's .json> <walks asked, commas> <strangers, commas or -> [told] [--of <which placings on which graph, for the word's line>]
 *   node scan/tools/shape-witness.mjs together <kept json> <kept json>            the one word of the rule from the two runs
 *
 * It says nothing of HEIGHT (a placing by photos has none: the ground it lands on gives it) nor of size. It reads no lidar and throws nothing away.
 * Walk ids, counts, shares, feet and seconds only. Never a place.
 */
import { fork } from 'node:child_process';
import { createHash } from 'node:crypto';
import { existsSync, readFileSync, readdirSync, writeFileSync } from 'node:fs';
import { join } from 'node:path';
import { fileURLToPath } from 'node:url';
import { AS_IS, CLEAR_WITH, compose, CORNERS_NEAR_M, invert, placeOnShape, SPOKEN_WITH, spokenOn, STEP_M, WIN_M } from '../lib/refkeep.js';
import { decodeRef, encodeRef, ENOUGH, GATE, MIN_STAND, place, SAME_DEG, sameFix, shapeFix, spokenFor, STAND_GATE, voxel } from '../lib/walkref.js';
import { trackBreaks } from '../lib/hold.js';
import { twinPoints } from './reference-build.mjs';
import { laidWalk, refOfLaid } from './reference-laid.mjs';
import { nearestOf, SAID_OF, trackRecs } from './twin-onref.mjs';

const FT = 3.28084, DEG = Math.PI / 180, readJson = (f) => { try { return JSON.parse(readFileSync(f, 'utf8')); } catch { return null; } };
/** A walk's middle this far off is a walk laid wrong: trail_start.py's own WRONG (3 ft; the test holds the two together) */
export const WRONG_M = 0.914;
/** Another place, as placeByShape has it: over so many metres (or SAME_DEG) away once both are made good. */
const OTHER_M = 1, OTHERS = 3;
/** Printed beside, in no word: the vote's own reading of "another place" (trail_start.py OTHER: 6 ft or 12 degrees) */
const VOTE_M = 1.83, VOTE_DEG = 12;
/** The nulls: how far the placed walk is moved (ft; eight ways each) and turned (degrees, both ways); moved by TOLD_FT: told, in no word. PIECE_FT: a stranger's pieces */
export const MOVED_FT = [10, 20, 30], TURNED = [-20, -10, 10, 20], TOLD_FT = [3, 6], PIECE_FT = 300;
/** Who is judged, by the rule's (5): the first lot's four that the guard refused, and the second lot's one whose own trail refused 309 ft of it */
export const FOUR = ['1795807198787', '1795728472189', '1795720228639', '1795556910374'], N = '1798409126535', NULLS_EACH = MOVED_FT.length * 8 + TURNED.length;
/** The two runs the word is read of ((8) 3): which placings on which graph, and the walks of another lot each asks */
export const RUNS = { 'tr1 on lv11, with-bent': '1796674435810+1796846156385+1796506957481+1796332044737+1796247961444+1798409126535'.split('+'), 'nd1 on ln1, none-bent within none': '1795898565063+1795807963134+1795807198787+1795728472189+1795728070119+1795720228639+1795557888788+1795556910374'.split('+') };
/** What the answer is made by: the two runs have to have the same (nothing is tuned between them) */
export const codeSum = () => { const h = createHash('sha1'); for (const f of ['./shape-witness.mjs', './reference-laid.mjs', '../lib/refkeep.js', '../lib/walkref.js', '../lib/hold.js']) h.update(readFileSync(new URL(f, import.meta.url))); return h.digest('hex').slice(0, 12); };
/** How many the table lets through: of the moved and turned with the right place hidden, and of one stretch moved alone; 1 in 20 of what was asked, never more than these. FAR: the walks of another lot the rule asks */
export const HIDDEN_MOST = 7, ONE_MOST = 6, IN_20 = 20, FAR = 14;

const med = (l) => { const s = [...l].sort((a, b) => a - b); return s.length ? s[s.length >> 1] : NaN; };
const middle = (l) => [med(l.map((p) => p[0])), med(l.map((p) => p[1]))];
const degOff = (a, b) => Math.abs(((a - b) / DEG + 540) % 360 - 180);
const apart = (a, b) => Math.hypot(a[0] - b[0], a[1] - b[1]);
const late = (until) => Number.isFinite(until) && Date.now() / 1000 > until;
class OutOfTime extends Error {}

/** The walk's standing and ground points as the phone kept them, its start cut as reference-laid.mjs laidWalk cuts it (the test holds the two together); no placing of its own is opened. */
export function pointsOf(dir) {
  const cutS = Math.max(0, ...['start.json', 'view.json'].map((f) => Number(readJson(join(dir, f))?.startCutS) || 0)), cut = cutS ? trackRecs(dir).reduce((m, r) => (r[0] <= cutS && r[1] > m ? r[1] : m), 0) : 0;
  const raw = twinPoints(dir), after = (p) => (p[3] || 0) >= cut; return { stand: raw.stand.filter(after), ground: raw.ground.filter(after) };
}

/** Points put on the map by a placing file: each by the window nearest it in its walk. within: another placing file; only what that gives a place too. -> { stand, ground, left: how many had no place, at } */
export function putBy(points, onref, { within = null } = {}) {
  const a = nearestOf(onref.windows, null), b = within ? nearestOf(within.windows, null) : null, at = (odo) => (b && !b(odo) ? null : a(odo)); let left = 0;
  const put = (l) => { const o = []; for (const p of l) { const T = at(p[3] || 0); if (!T) { left++; continue; } const [e, n] = place(T, p[0], p[1]); o.push([e, n, p[2] * (T.s ?? 1), p[3] || 0]); } return o; };
  const stand = put(points.stand), ground = put(points.ground); return { stand, ground, left, at };
}

/** The walk's ways of standing somewhere else: { say, M } (M takes the placed points to where they are asked). */
export function nullsOf(put, feet = MOVED_FT, turned = TURNED) {
  const out = [], c = middle(put.stand);
  for (const f of feet) for (let k = 0; k < 8; k++) { const h = (22.5 + 45 * k) * DEG; out.push({ say: `${f} ft`, M: { theta: 0, tx: (f / FT) * Math.cos(h), ty: (f / FT) * Math.sin(h), s: 1 } }); }
  for (const d of turned) { const T = { theta: d * DEG, tx: 0, ty: 0, s: 1 }, q = place(T, ...c); out.push({ say: `${Math.abs(d)} degrees`, M: { ...T, tx: c[0] - q[0], ty: c[1] - q[1] } }); }
  return out;
}
export const moved = (put, M) => { const f = (l) => l.map((p) => { const q = place(M, p[0], p[1]); return [q[0], q[1], p[2], p[3]]; }); return { stand: f(put.stand), ground: f(put.ground) }; };

const partAt = (breaks) => { const J = [...breaks].sort((a, b) => a - b); return (o) => { let k = 0; while (k < J.length && J[k] <= o) k++; return k; }; };
/** One asking: laid on the others' shape from T0, a stretch at a time, made good and spoken for. at: each matched stretch, its middle before and where it went. said: and what each part between two jumps says by itself */
function laid(ref, put, breaks, T0, until, said = false) {
  if (late(until)) throw new OutOfTime();
  const res = placeOnShape(ref, put, [], breaks, { T0 }), S = spokenOn(ref, res), at = atOf(res);
  return { T: T0, S, at, all: res.windows.length, parts: said ? byPart(ref, put, breaks, at) : null };
}
const atOf = (res) => res.windows.filter((w) => w.T && w.part.stand.length).map((w) => ({ c: w.c, k: w.k, T: w.T, tz: w.f.tz || 0, m: middle(w.part.stand) })), farOf = (x) => apart(place(x.T, ...x.m), x.m);
/** The matched stretch a point goes by (placeOnShape's own way): the nearest in its own part, or none within its reach */
const byOf = (breaks, at) => { const part = partAt(breaks); return (p) => { const k = part(p[3] || 0); let b = null, d = WIN_M; for (const w of at) if (w.k === k && Math.abs(w.c - (p[3] || 0)) <= d && (!b || Math.abs(w.c - (p[3] || 0)) < d)) { d = Math.abs(w.c - (p[3] || 0)); b = w; } return b; }; };
/** The share AS PUT, nothing turned or shifted: its height alone is the made-good one's, for a placing by photos has none, and without it a true place reads 0 against walks that have theirs */
const asPutOf = (R, put, breaks, at) => { const by = byOf(breaks, at), f = (l) => l.flatMap((p) => { const w = by(p); return w ? [[p[0], p[1], p[2] + w.tz]] : []; }); return spokenOn(R, { stand: f(put.stand), ground: f(put.ground) }).share; };
/** What each stretch between two jumps says by itself, its points where `at` puts them: squares told, how many agree, how far it went when made good (m). */
function byPart(ref, put, breaks, at) {
  const part = partAt(breaks), of = byOf(breaks, at), had = { stand: [], ground: [] }, by = new Map();
  for (const n of ['stand', 'ground']) for (let i = 0; i + 2 < ref[n].length; i += 3) had[n].push([ref[n][i], ref[n][i + 1], ref[n][i + 2]]);
  for (const n of ['stand', 'ground']) for (const p of put[n]) {
    const k = part(p[3] || 0), b = of(p); if (!by.has(k)) by.set(k, { k, stand: [], ground: [] }); if (!b) continue; const q = place(b.T, p[0], p[1]); by.get(k)[n].push([q[0], q[1], p[2] + b.tz]);
  }
  return [...by.values()].sort((a, b) => a.k - b.k).map((w) => { const S = spokenFor({ stand: voxel(w.stand), ground: voxel(w.ground) }, had), g = at.filter((x) => x.k === w.k).map(farOf); return { k: w.k, n: S.yes + S.no, share: S.share, crept: g.length ? med(g) : null }; });
}
/** (3) 7: WHICH STRETCHES KEEP THEIR PLACE. feet: of each part, those the photos placed. kept | says no | elsewhere (it moved over 3 ft) | too thin (not told, so no place) */
const stretchWord = (p) => (!p || p.n < SAID_OF ? 'too thin' : p.share < SPOKEN_WITH ? 'says no' : !(p.crept <= WRONG_M) ? 'elsewhere' : 'kept');
export function stretchesOf(parts, feet) { return feet.map((ft, k) => { const p = parts.find((x) => x.k === k); return { k, ft: ft || 0, n: p?.n ?? 0, share: p?.share ?? 0, creptFt: p?.crept == null ? null : p.crept * FT, word: stretchWord(p) }; }).filter((x) => x.ft > 0); }
const feetIn = (l, word = null) => l.reduce((a, x) => a + (!word || x.word === word ? x.ft : 0), 0);

/** How far two askings of the same points lie from each other, in the middle over the stretches both have. B: takes the second one's points on to the first's (a null's move, taken back). -> null: nothing in common */
function between(a, b, B = null) {
  const d = [], t = [];
  for (const x of a) { const y = b.find((v) => v.c === x.c); if (!y) continue; const T = B ? compose(y.T, B) : y.T; d.push(apart(place(x.T, ...x.m), place(T, ...x.m))); t.push(degOff(x.T.theta, T.theta)); }
  return d.length ? { m: med(d), deg: med(t) } : null;
}
const isOther = (g, m, deg) => !g || g.m > m || g.deg > deg;

/** The places the walk's own shape finds for it anywhere on the others', the best first; a like place once (placeByShape's way). -> { found: [{ T, poor }] or null, why } */
function search(ref, put, until, most = Infinity) {
  if (late(until)) throw new OutOfTime();
  const f = shapeFix(ref, put, { rivals: true }), mid = middle(put.stand), found = []; if (!f.rivals) return { found: null, why: f.why || 'the search gave nothing' };
  for (const r of f.rivals) { if (found.length >= most) break; if (found.some((p) => sameFix(p.T, r.T, mid))) continue; found.push({ T: r.T, poor: r.landed < GATE / 2 || r.standLanded < STAND_GATE / 2 }); }
  return { found };
}
/** ... each asked as the photos' is. -> { places, why } */
export function placesOf(ref, put, breaks = [], { until = Infinity, most = Infinity } = {}) {
  const f = search(ref, put, until, most); return f.found ? { places: f.found.map((r) => ({ ...laid(ref, put, breaks, r.T, until), poor: r.poor })) } : { places: null, why: f.why };
}
/** The other places with the photos' own taken out (null a2): what lies within 6 ft and 12 degrees of it, both made good */
export const hidden = (own, places) => places.filter((p) => isOther(between(own.at, p.at), VOTE_M, VOTE_DEG));

/** THE RULE, of one asking and the other places. B: see between. crept is asked only of a walk that something put there (not of a stranger). */
function judged(own, places, { piece = false, B = null, creeps = true, feet = null } = {}) {
  const S = own.S, enough = piece ? 2 * ENOUGH : ENOUGH, gap = places.map((p) => between(own.at, p.at, B)), top = (l) => (l.length ? Math.max(...l.map((p) => p.S.share)) : null);
  const others = (m, deg) => places.filter((p, i) => isOther(gap[i], m, deg)).slice(0, OTHERS), one = others(OTHER_M, SAME_DEG);
  const far = own.at.map(farOf), crept = far.length ? med(far) : null; let run = 0, over = 0, was = null; own.at.forEach((x, i) => { run = far[i] > WRONG_M ? (was != null && x.c - was < 1.5 * STEP_M && run ? run : 0) + STEP_M : 0; was = x.c; over = Math.max(over, run); });
  const next = top(one), bars = S.yes >= enough && S.share >= SPOKEN_WITH && (!creeps || (crept != null && crept <= WRONG_M)), lead = next == null || S.share - next >= CLEAR_WITH;
  const stretches = feet ? stretchesOf(own.parts, feet) : null, held = stretches ? feetIn(stretches, 'kept') : 0, half = !stretches || held >= feetIn(stretches) / 2;
  const why = S.yes < enough ? `only ${S.yes} squares that agree, ${enough} asked` : S.share < SPOKEN_WITH ? `${pct(S.share)} of the squares both looked at, ${pct(SPOKEN_WITH)} asked` : creeps && !(crept <= WRONG_M) ? `the shape has it ${(crept * FT).toFixed(1)} ft from there, ${(WRONG_M * FT).toFixed(0)} allowed` : !lead ? `another place is spoken for nearly as well (${pct(next)})` : !half ? `the stretches that keep their place hold ${held.toFixed(0)} of its ${feetIn(stretches).toFixed(0)} ft, half asked` : null;
  return { yes: S.yes, no: S.no, blind: S.blind, share: S.share, next, next6: top(others(VOTE_M, VOTE_DEG)), nextLanded: top(one.filter((p) => !p.poor)), rivals: one.length, stretches, creptFt: !creeps || crept == null ? null : crept * FT, overFt: creeps ? over * FT : null, alone: bars, heard: S.yes + S.no >= enough, word: S.yes + S.no < enough ? 'not told' : why ? 'no' : 'borne out', why: S.yes + S.no < enough ? `only ${S.yes + S.no} squares told, ${enough} asked` : why };
}
const pct = (v) => (v == null ? '-' : `${Math.round(100 * v)}%`);
/** `ref` as a walk that has its size already is asked of it: its own `phone` size would stretch the walk a second time. */
export const sized = (ref) => { if ([ref.P?.theta, ref.P?.tx, ref.P?.ty].some((v) => Math.abs(v || 0) > 1e-9)) throw new Error('the reference does not lie on the map as it is'); return { ...ref, P: AS_IS, phone: null }; };

/**
 * A PLACED WALK ASKED: put: putBy's points; ref: the others' (its own points not in it). breaks: metres walked where the phone lost its place. feet: of each part between them, how many the photos placed (feetOf). piece: only a piece of a walk is asked.
 * -> { yes, no, blind, share, asPut, next, next6, creptFt, overFt, stretches: [{ k, ft, n, share, creptFt, word }], word: 'borne out' | 'no' | 'not told', why }, and own and places for the nulls
 */
export function bears(ref, put, { breaks = [], feet, piece = false, until = Infinity } = {}) {
  const R = sized(ref), stand = voxel(put.stand).length; if (stand < MIN_STAND) return thin(stand);
  return saidOf(R, put, { own: laid(R, put, breaks, AS_IS, until, true), ...placesOf(R, put, breaks, { until }) }, { breaks, feet, piece, stand });
}
const thin = (stand) => ({ word: 'not told', why: `${stand} standing points, ${MIN_STAND} asked`, stand });
function saidOf(R, put, { own, places, why }, { breaks, feet, piece, stand }) {
  if (!feet) throw new Error('the feet its photos placed are not said'); if (!places) return { word: 'not told', why: `the search for other places could not be made: ${why}`, stand };
  return { ...judged(own, places, { piece, feet }), stand, asPut: asPutOf(R, put, breaks, own.at), matched: own.at.length, windows: own.all, own, places };
}
/** The same walk asked where it does not stand. The other places are those its search found (once; seen from the null): the photos' own is among them only if the search had it. unseen: the same without that one (null a2) */
export function askNull(ref, put, M, places, { breaks = [], feet, piece = false, until = Infinity, unseen = null } = {}) {
  if (!feet) throw new Error('the feet its photos placed are not said'); const own = laid(sized(ref), moved(put, M), breaks, AS_IS, until, true), o = { piece, feet, B: invert(M) }; return { ...judged(own, places, o), own, unseen: unseen && judged(own, unseen, o) };
}
/** NULL c: ONE STRETCH ALONE MOVED, the others left right: does it keep a place by (3) 7? k: which part. A stretch is laid by its own points and nothing of the others' (they lie past a jump; T0 holds each window by itself),
 *  so only its own are laid: the same answer as the whole walk asked (the test holds the two together). One point keeps the walk's length, which the windows are cut by. */
export function askOne(ref, put, k, M, { breaks = [], until = Infinity } = {}) {
  if (late(until)) throw new OutOfTime(); const R = sized(ref), part = partAt(breaks), own = (p) => part(p[3] || 0) === k; let end = null; for (const l of [put.stand, put.ground]) for (const p of l) if (!end || (p[3] || 0) > (end[3] || 0)) end = p;
  const q = moved({ stand: put.stand.filter(own), ground: put.ground.filter(own) }, M); if (!own(end)) q.ground.push(end);
  const p = byPart(R, q, breaks, atOf(placeOnShape(R, q, [], breaks, { T0: AS_IS }))).find((x) => x.k === k), word = stretchWord(p); return { k, n: p?.n ?? 0, share: p?.share ?? 0, creptFt: p?.crept == null ? null : p.crept * FT, told: (p?.n ?? 0) >= SAID_OF, kept: word === 'kept', word };
}
/** A walk of ANOTHER lot at the best of the three places its shape finds here. As it was walked: so the reference's own phone size is left in, as the live asking has it. */
export function askStranger(ref, points, { breaks = [], piece = false, until = Infinity } = {}) {
  const stand = voxel(points.stand).length; if (stand < MIN_STAND) return { word: 'not told', why: `${stand} standing points, ${MIN_STAND} asked`, heard: false };
  const P = placesOf(ref, points, breaks, { until, most: OTHERS }); if (!P.places?.length) return { word: 'not told', why: P.why || 'no place', heard: false };
  const best = [...P.places].sort((a, b) => b.S.share - a.S.share)[0]; return judged(best, P.places.filter((p) => p !== best), { piece, creeps: false });
}
export const pieceOf = (points, lo, hi) => { const f = (p) => (p[3] || 0) >= lo && (p[3] || 0) < hi; return { stand: points.stand.filter(f), ground: points.ground.filter(f) }; };

/** Its corners where the made-good place has them, in feet from the map's; and near which of them a null still lies. In no word: a corner neither lets in nor refuses. */
function cornersOf(live, at, own, nulls) {
  const by = new Map(); for (const m of live?.marks || []) if (m?.ar && m?.map && m.kind === 'ref' && Number.isFinite(m.odo)) by.set(m.id, m);
  const off = (m, x, M) => { const T = at(m.odo); if (!T) return null; let b = null, d = WIN_M; for (const w of x) if (Math.abs(w.c - m.odo) <= d) { d = Math.abs(w.c - m.odo); b = w; } if (!b) return null; let q = place(T, ...m.ar); if (M) q = place(M, ...q); return apart(place(b.T, ...q), m.map); };
  return [...by.values()].map((m) => ({ off: off(m, own), near: nulls.map((n) => { const v = off(m, n.own, n.M); return { say: n.say, near: v != null && v <= CORNERS_NEAR_M, told: v != null }; }) })).filter((c) => c.off != null).map((c) => ({ ft: c.off * FT, near: c.off <= CORNERS_NEAR_M, nullsNear: c.near.filter((v) => v.near).length, nullsTold: c.near.filter((v) => v.told).length, by: Object.fromEntries([...new Set(c.near.map((v) => v.say))].map((s) => [s, c.near.filter((v) => v.say === s && v.near).length])) }));
}
/** Feet walked in all, and of them those with a place; and by the walk's stretches between two jumps (the metres the page adds when the phone loses its place are not walked).
 *  x: the matched stretches; mute: feet with a place where none of them reaches, so that nothing is said of them either way */
export function feetOf(dir, at, breaks, x = null) {
  const R = trackRecs(dir).sort((a, b) => a[0] - b[0]), part = partAt(breaks), out = { all: 0, placed: 0, mute: 0, by: [], muteBy: [] };
  for (let i = 1; i < R.length; i++) { const d = R[i][1] - R[i - 1][1]; if (!(d > 0 && d < 5)) continue; const o = (R[i][1] + R[i - 1][1]) / 2, k = part(o); out.all += d * FT; if (at(o)) { out.placed += d * FT; out.by[k] = (out.by[k] || 0) + d * FT; if (x && !x.some((w) => w.k === k && Math.abs(w.c - o) <= WIN_M)) { out.mute += d * FT; out.muteBy[k] = (out.muteBy[k] || 0) + d * FT; } } }
  out.by = Array.from(out.by, (v) => v || 0); return out;
}

// ---------------------------------------------------------------- the runs
const slim = (r) => { const { own, places, unseen, ...o } = r; void own; void places; void unseen; return o; };
/** What a unit's askings are asked of, read from its files: each process reads it for itself */
function setOf({ refFile, dir, onrefFile, within = null, piece = false }) {
  const id = String(dir).replace(/\/+$/, '').replace(/^.*-/, ''), ref = decodeRef(new Uint8Array(readFileSync(refFile))), o = readJson(onrefFile), w = within ? readJson(within) : null;
  if (!ref) throw new Error(`${id}: the others' reference cannot be read`);
  // (a file that is not what the rule says is no answer: the run is red)
  for (const [f, x] of [[onrefFile, o], ...(within ? [[within, w]] : [])]) if (!x?.windows?.length || !x.photos || !/^its photos/.test(x.by || '')) throw new Error(`${id}: ${f} is not a placing by its photos`);
  const breaks = trackBreaks(trackRecs(dir)), put = putBy(pointsOf(dir), o, { within: w }), feet = feetOf(dir, put.at, breaks), part = partAt(breaks);
  // (own: the parts with a window of their own that has a place: a few feet past a jump, that go by the window before it, are no stretch the photos placed)
  return { id, ref, R: sized(ref), breaks, put, feet, own: [...new Set(o.windows.filter((x) => !x.none && put.at(x.c)).map((x) => part(x.c)))], opt: { breaks, feet: feet.by, piece } };
}
/** One piece of the work: X: setOf's; k: what the first askings gave ({ places, unseen }), told to every process */
function work(X, k, j) {
  const o = { ...X.opt, until: j.until };
  if (j.do === 'own') return laid(X.R, X.put, X.breaks, AS_IS, j.until, true);
  if (j.do === 'find') return search(X.R, X.put, j.until);
  if (j.do === 'place') return { ...laid(X.R, X.put, X.breaks, j.T, j.until), poor: j.poor };
  if (j.do === 'null') { const a = askNull(X.ref, X.put, j.M, k.places, { ...o, unseen: k.unseen }); return { a: { say: j.say, ...slim(a) }, b: { say: j.say, ...slim(a.unseen) }, at: a.own.at }; }
  if (j.do === 'one') return { say: j.say, ...askOne(X.ref, X.put, j.k, j.M, o) };
  throw new Error(`no such work: ${j.do}`);
}
const tried = (f) => { try { return { v: f() }; } catch (e) { if (e instanceof OutOfTime) return { late: true }; throw e; } };
/** So many processes that each do the next piece of work; the answers in the order asked, whoever gave them. cores 1: this process does it all. An answer not given for want of time is null, and `short` says so. */
function crewOf(files, X, cores) {
  const kids = cores > 1 ? Array.from({ length: cores }, () => fork(fileURLToPath(import.meta.url), ['worker'], { serialization: 'advanced', execArgv: ['--max-old-space-size=3000'] })) : []; let known = {}, short = false;
  const run = (jobs) => {
    if (!kids.length) return Promise.resolve(jobs.map((j) => { const r = tried(() => work(X, known, j)); short ||= !!r.late; return r.v ?? null; }));
    return new Promise((yes, no) => { const out = Array(jobs.length).fill(null); let next = 0, left = jobs.length; if (!left) { yes(out); return; }
      for (const c of kids) { c.removeAllListeners('message'); c.removeAllListeners('exit'); const give = () => { if (next < jobs.length) c.send({ i: next, j: jobs[next++] }); };
        c.on('exit', (n) => no(new Error(`a process of the crew ended (${n})`))); c.on('message', (m) => { if (m.error) { no(new Error(m.error)); return; } short ||= !!m.late; out[m.i] = m.v ?? null; if (--left) give(); else yes(out); }); give(); } });
  };
  return { run, tell: (k) => { known = k; for (const c of kids) c.send({ known: k }); }, short: () => short, start: () => { for (const c of kids) c.send({ files }); }, end: () => { for (const c of kids) { c.removeAllListeners('exit'); c.kill(); } } };
}
function worker() { let X = null, known = {}; process.on('message', (m) => { try { if (m.files) X = setOf(m.files); else if (m.known) known = m.known; else process.send({ i: m.i, ...tried(() => work(X, known, m.j)) }); } catch (e) { process.send({ error: e.message }); } }); process.on('disconnect', () => process.exit(0)); }

/** ways: how the walk is moved (the rule's own unless a test asks for fewer): { feet, turned, told: ft } */
export async function askUnit(refFile, dir, onrefFile, { within = null, piece = false, told = false, until = Infinity, cores = 1, ways = {} } = {}) {
  const t0 = Date.now(), files = { refFile, dir, onrefFile, within, piece }, X = setOf(files), { id, ref, put, breaks, feet } = X, { feet: far = MOVED_FT, turned = TURNED, told: near = TOLD_FT } = ways;
  const out = { kind: 'unit', id, piece, told, others: ref.walks, feet: { all: feet.all, placed: feet.placed }, left: put.left, jumps: breaks.length, nulls: [], unseen: [], ones: [], onesWant: 0, beside: [], corners: [] }, stand = voxel(put.stand).length;
  if (stand < MIN_STAND) return Object.assign(out, thin(stand), { seconds: (Date.now() - t0) / 1000 });
  const crew = crewOf(files, X, cores), run = (l) => crew.run(l.map((j) => ({ ...j, until }))), since = (t) => (Date.now() - t) / 1000; crew.start();
  try {
    const [own, f] = await run([{ do: 'own' }, { do: 'find' }]), places = f?.found ? await run(f.found.map((r) => ({ do: 'place', ...r }))) : null;
    if (crew.short()) return Object.assign(out, { word: 'not told', why: 'out of time', short: true, seconds: since(t0) });
    const r = saidOf(X.R, put, { own, places, why: f.why }, { breaks, feet: feet.by, piece, stand }); Object.assign(out, slim(r)); out.ownS = since(t0);
    if (r.places) {
      const mute = feetOf(dir, put.at, breaks, own.at), unseen = hidden(own, places), t = Date.now(), N1 = told ? [] : nullsOf(put, far, turned), N2 = nullsOf(put, near, []); out.feet.mute = mute.mute; out.stretches = out.stretches.map((s) => ({ ...s, muteFt: mute.muteBy[s.k] || 0 })); out.places = places.length; out.hid = places.length - unseen.length; crew.tell({ places, unseen });
      // (null c: of a walk the photos placed in two stretches or more, asked whole)
      const mine = out.stretches.filter((s) => X.own.includes(s.k)), K = told || piece || mine.length < 2 ? [] : mine.map((s) => s.k), ones = K.flatMap((k) => nullsOf(put, far, []).map((n) => ({ do: 'one', k, ...n }))); out.onesWant = ones.length;
      const A = await run([...N1, ...N2].map((n) => ({ do: 'null', ...n }))), C = await run(ones), kept = A.slice(0, N1.length), had = (l) => l.filter(Boolean);
      out.nulls = had(kept).map((v) => v.a); out.unseen = had(kept).map((v) => v.b); out.beside = had(A.slice(N1.length)).map((v) => v.a); out.ones = had(C); out.cores = cores; out.nullS = A.length ? since(t) * cores / (A.length + C.length) : 0; out.short = crew.short() || undefined;
      out.corners = cornersOf(readJson(join(dir, 'live.json')), put.at, own.at, N1.map((n, i) => ({ ...n, own: kept[i]?.at })).filter((n) => n.own));
    }
  } finally { crew.end(); }
  out.seconds = since(t0); return out;
}
export function strangerUnit(refFile, dir, { until = Infinity } = {}) {
  const t0 = Date.now(), id = String(dir).replace(/\/+$/, '').replace(/^.*-/, ''), ref = decodeRef(new Uint8Array(readFileSync(refFile))); if (!ref) throw new Error(`${id}: the reference cannot be read`);
  if (existsSync(join(dir, 'onref.json'))) throw new Error(`${id}: its own placing is still in its folder`);
  const breaks = trackBreaks(trackRecs(dir)), pts = pointsOf(dir), out = { kind: 'stranger', id, whole: null, pieces: [] }; let total = 0; for (const p of pts.stand) if (p[3] > total) total = p[3];
  try { out.whole = askStranger(ref, pts, { breaks, until }); for (let a = 0; a < total; a += PIECE_FT / FT) out.pieces.push(askStranger(ref, pieceOf(pts, a, a + PIECE_FT / FT), { breaks, piece: true, until })); } catch (e) { if (!(e instanceof OutOfTime)) throw e; out.short = true; }
  out.seconds = (Date.now() - t0) / 1000; return out;
}

/** THE TABLE OF (5), row by row, and the word. units: { <walk>: its word }; a: { asked, want, out }; a2 and c: { asked, told, want, out, of: what 1 in 20 is taken of }, c also far: how many of them at 20 or 30 ft;
 *  whole, pieces: { told, out } of the strangers, far: how many walks of another lot were asked; short: something asked was not answered. -> { rows: [[row, what came, state]], word, why } */
export function tableOf({ units, a, a2, c, whole, pieces, far, short = false }) {
  const of = (w) => FOUR.filter((x) => units[x] === w).length, yes = of('borne out'), no = of('no'), untold = FOUR.length - yes - no, n = units[N] ?? 'not told', most = (r, m) => Math.min(m, Math.floor(r.of / IN_20)), over = (r, m) => r.out > most(r, m), lack = (r) => !r.want || r.asked < r.want, came = (r, m) => `${r.out} of ${r.asked}${lack(r) ? ` (${r.want} wanted)` : ''}, ${most(r, m)} allowed${r.told == null ? '' : `, ${r.told} told`}`;
  const rows = [
    ['the four, borne out', `${yes}; not: ${no}; not told: ${untold}`, no >= 2 ? 'STOP' : untold >= 2 ? 'NOT TOLD' : yes >= 3 ? 'GO' : 'BETWEEN'],
    ["N's 309 ft", n, n === 'borne out' ? 'GO' : n === 'no' ? 'BETWEEN' : 'NOT TOLD'],
    ['a. moved and turned, borne out', `${a.out} of ${a.asked}${lack(a) ? ` (${a.want} wanted)` : ''}`, a.out ? 'STOP' : lack(a) ? 'NOT TOLD' : 'GO'],
    ['a2. the same with the right place hidden', came(a2, HIDDEN_MOST), over(a2, HIDDEN_MOST) ? 'BETWEEN' : lack(a2) ? 'NOT TOLD' : 'GO'],
    ['c. one stretch moved, keeps a place', `${came(c, ONE_MOST)}; ${c.far} of them at 20 or 30 ft`, c.far ? 'STOP' : over(c, ONE_MOST) ? 'BETWEEN' : lack(c) ? 'NOT TOLD' : 'GO'],
    ["another lot's walk, borne out", `${whole.out} of ${whole.told} whole, ${pieces.out} of ${pieces.told} pieces told, of ${far} walks`, whole.out + pieces.out ? 'STOP' : far < FAR || !whole.told || !pieces.told ? 'NOT TOLD' : 'GO']];
  const st = rows.map((r) => r[2]), nulls = st.slice(2), at = (l, w) => rows.filter((r) => l.includes(r) && r[2] === w).map((r) => r[0]).join('; ');
  // (a STOP on a null before all else; then the four; then what was not told; N not told is no better than BETWEEN, and no worse)
  const [word, why] = nulls.includes('STOP') ? ['STOP', at(rows.slice(2), 'STOP')] : st[0] === 'STOP' ? ['STOP', `${no} of the four not borne out`] : st[0] === 'NOT TOLD' ? ['NOT TOLD', `${untold} of the four not told`]
    : short ? ['NOT TOLD', 'something asked was not answered'] : nulls.includes('NOT TOLD') ? ['NOT TOLD', at(rows.slice(2), 'NOT TOLD')] : st.every((x) => x === 'GO') ? ['GO', 'every row'] : ['BETWEEN', rows.filter((r) => r[2] !== 'GO').map((r) => r[0]).join('; ')];
  return { rows, word, why };
}
const few = (R) => { const J = R.filter((x) => x.kind === 'unit' && !x.told), S = R.filter((x) => x.kind === 'stranger'), out = (l) => l.filter((x) => x.word === 'borne out').length, all = (n, l = J) => l.flatMap((x) => x[n] || []), W = S.map((x) => x.whole).filter(Boolean), P = S.flatMap((x) => x.pieces), told = (l) => l.filter((x) => x.heard).length, asked = J.filter((x) => x.share != null), want = NULLS_EACH * asked.length, hole = J.some((x) => x.word === 'not told');
  // (1 in 20 is of the askings that were told if one of the five is NOT TOLD; else of all)
  const row = (l, t, more) => ({ asked: l.length, told: l.filter(t).length, of: hole ? l.filter(t).length : l.length, ...more }), u = all('unseen'), c = all('ones'), kept = c.filter((x) => x.kept);
  return { units: Object.fromEntries(J.map((x) => [x.id, x.word])), a: { asked: all('nulls').length, out: out(all('nulls')), want }, a2: row(u, (x) => x.heard, { out: out(u), want }), c: row(c, (x) => x.told, { out: kept.length, far: kept.filter((x) => x.say !== `${MOVED_FT[0]} ft`).length, want: J.reduce((n, x) => n + (x.onesWant || 0), 0) }), whole: { told: told(W), out: out(W) }, pieces: { told: told(P), out: out(P) }, far: S.length, short: R.some((x) => x.short) }; };
const say = (l) => console.log(l.slice(0, 880)), two = (v) => (v == null ? '-' : v.toFixed(1)), range = (l) => { const s = l.map((x) => Math.round(100 * x.share)).sort((a, b) => a - b); return s.length ? `${s[0]} / ${s[s.length >> 1]} / ${s[s.length - 1]}%` : '-'; };
export function lines(R) {
  const U = R.filter((x) => x.kind === 'unit').sort((a, b) => a.id - b.id), S = R.filter((x) => x.kind === 'stranger').sort((a, b) => a.id - b.id), ok = (l) => l.filter((x) => x.word === 'borne out').length;
  for (const x of U) {
    say(`WALK ${x.id}${x.piece ? ', A PIECE OF IT' : ''}, WHERE ITS PHOTOS PUT IT, ON THE SHAPE OF ${x.others} OTHERS: ${x.word.toUpperCase()}${x.why ? ` (${x.why})` : ''}${x.told ? '; told, in no word' : ''}. ${x.feet.placed.toFixed(0)} of its ${x.feet.all.toFixed(0)} ft walked are asked, ${x.left.toLocaleString('en-US')} points with no place left out.`);
    if (x.share == null) continue;
    say(`    the same thing in ${x.yes} squares and not in ${x.no}: ${pct(x.share)} (as put, nothing made good but its height: ${pct(x.asPut)}); ${x.blind} only one looked at. ${x.rivals ? `The best of ${x.rivals} other place${x.rivals === 1 ? '' : 's'}: ${pct(x.next)} (another by 6 ft or 12 degrees: ${pct(x.next6)}; without those that hardly land: ${pct(x.nextLanded)}).` : 'NO OTHER PLACE was found: the lead is met.'} Moved ${two(x.creptFt)} ft in the middle when made good, over 3 ft for ${x.overFt.toFixed(0)} ft in a row at most. ${x.matched} of ${x.windows} stretches matched.`);
    const l = x.stretches, thinFt = feetIn(l, 'too thin'), keptFt = feetIn(l, 'kept'); say(`    STRETCH BY STRETCH (between two jumps; ${l.length}): ${l.map((s, i) => `${i + 1}: ${s.ft.toFixed(0)} ft, ${pct(s.share)} of ${s.n} squares, moved ${two(s.creptFt)} ft: ${s.word.toUpperCase()}`).join('; ')}. OF ITS FEET WITH A PLACE ${keptFt.toFixed(0)} KEEP IT${x.word === 'borne out' ? '' : ' (were it borne out)'}, ${Math.max(0, feetIn(l) - keptFt - thinFt).toFixed(0)} are refused, ${thinFt.toFixed(0)} too thin to be told and get none. ${l.reduce((a, s) => a + (s.word === 'kept' ? s.muteFt || 0 : 0), 0).toFixed(0)} ft of the kept matched nothing here themselves: they go with their stretch.`);
    if (x.nulls.length) { const g = [...new Set(x.nulls.map((v) => v.say))]; say(`    MOVED AND TURNED, ${x.nulls.length}: ${ok(x.nulls)} BORNE OUT. The least / middle / most share, how many reach ${pct(SPOKEN_WITH)}: ${g.map((s) => { const l = x.nulls.filter((v) => v.say === s); return `${s}: ${range(l)}, ${l.filter((v) => v.share >= SPOKEN_WITH).length} of ${l.length}`; }).join('; ')}.`); say(`    TO BE READ TWICE: WITH NO OTHER PLACE ASKED (the squares, ${pct(SPOKEN_WITH)} and the 3 ft alone) ${x.nulls.filter((v) => v.alone).length} of the ${x.nulls.length} would pass: ${g.map((s) => `${s} ${x.nulls.filter((v) => v.say === s && v.alone).length}`).join(', ')}.`); }
    if (x.unseen?.length) say(`    THE SAME WITH THE RIGHT PLACE HIDDEN (${x.hid} of its ${x.places} other places lay within 6 ft and 12 degrees of it): ${ok(x.unseen)} of ${x.unseen.length} BORNE OUT: ${[...new Set(x.unseen.map((v) => v.say))].map((s) => `${s} ${x.unseen.filter((v) => v.say === s && v.word === 'borne out').length}`).join(', ')}.`);
    if (x.onesWant) say(`    ONE STRETCH ALONE MOVED, THE OTHERS LEFT RIGHT, ${x.ones.length}: IT KEEPS A PLACE IN ${x.ones.filter((v) => v.kept).length} (${x.ones.filter((v) => v.told).length} told): ${l.map((s, i) => [s, i]).filter(([s]) => x.ones.some((v) => v.k === s.k)).map(([s, i]) => `stretch ${i + 1}: ${MOVED_FT.map((f) => { const o = x.ones.filter((v) => v.k === s.k && v.say === `${f} ft`); return `${f} ft ${o.filter((v) => v.kept).length} of ${o.length} (${o.filter((v) => v.told && v.share >= SPOKEN_WITH).length})`; }).join(', ')}`).join('; ')}. In brackets: how many the ${pct(SPOKEN_WITH)} alone would let by.`);
    if (x.beside.length) say(`    what it can not see (told): ${[...new Set(x.beside.map((v) => v.say))].map((s) => { const l = x.beside.filter((v) => v.say === s); return `moved ${s}: ${range(l)}, ${ok(l)} of ${l.length} borne out`; }).join('; ')}.`);
    say(`    its corners (they change no word): ${x.corners.length ? `${x.corners.length} in what is asked${x.corners.length === 1 ? ', EXACTLY ONE' : ''}. ${x.corners.map((c, i) => `${i + 1}: ${c.ft.toFixed(1)} ft off, ${c.near ? 'within' : 'NOT within'} 13 ft${c.nullsTold ? `; as the only one it would lie within 13 ft in ${c.nullsNear} of ${c.nullsTold} moved and turned (${Object.entries(c.by).map(([s, n]) => `${s} ${n}`).join(', ')})` : ''}`).join('. ')}` : x.short ? 'not come to' : 'none in what is asked'}.`);
    say(`    ${x.seconds.toFixed(0)} s in all, ${x.ownS?.toFixed(0) ?? '-'} for the walk itself with the ${x.places ?? 0} places its shape finds, ${x.nullS ? `${x.nullS.toFixed(1)} each moved one${x.cores > 1 ? `, ${x.cores} at a time` : ''}` : 'nothing moved'}.${x.short ? ' OUT OF TIME: not all of it was asked.' : ''}`);
  }
  for (const x of S) { const p = x.pieces.filter((v) => v.heard), w = x.whole; say(`WALK ${x.id} OF ANOTHER LOT, AT ITS BEST PLACE HERE: whole ${w ? `${w.word.toUpperCase()}${w.share == null ? ` (${w.why})` : ` (${pct(w.share)} of ${w.yes + w.no} squares, next ${pct(w.next)})`}` : 'not asked'}; in pieces of ${PIECE_FT} ft: ${ok(x.pieces)} BORNE OUT of ${p.length} told, ${x.pieces.length - p.length} not told${p.length ? `, ${range(p)}, ${p.filter((v) => v.share >= SPOKEN_WITH).length} reach ${pct(SPOKEN_WITH)}` : ''}. ${x.seconds.toFixed(0)} s.${x.short ? ' OUT OF TIME: not all of it was asked.' : ''}`); }
}
function together(R) {
  const f = few(R), t = tableOf(f); say(`THE FOUR: ${FOUR.map((x) => `${x} ${f.units[x] ?? 'not asked'}`).join(', ')}. THE 309 FT OF ${N}: ${f.units[N] ?? 'not asked'}.`);
  for (const [row, came, state] of t.rows) say(`    ${row}: ${came}: ${state}`);
  say(`THE WORD OF 6.91, FROM THE TWO RUNS TOGETHER: ${t.word} (${t.why}).${t.word === 'GO' ? ' It can not prove the witness: that is the two replays\' to do, once.' : ''}`); return t.word;
}

async function main() {
  const [cmd, ...a] = process.argv.slice(2), flag = (n) => { const i = a.indexOf(n); if (i < 0) return false; a.splice(i, 1); return true; }, val = (n) => { const i = a.indexOf(n); return i < 0 ? null : a.splice(i, 2)[1]; };
  if (cmd === 'worker') { worker(); return; }
  const until = Number(val('--until') ?? Infinity), cores = Number(val('--cores') ?? 1), within = val('--within'), of = val('--of'), piece = flag('--piece'), told = flag('--told');
  if (cmd === 'whole' && a.length > 2) { const [out, ...dirs] = a, W = dirs.filter((d) => /together/.test(readJson(join(d, 'onref.json'))?.by || '')).map(laidWalk).filter((w) => !w.held); if (W.length < 2) throw new Error('too few walks laid together'); writeFileSync(out, encodeRef(refOfLaid(W))); say(`The shape of all ${W.length} walks laid together, for the strangers.`); return; }
  if (cmd === 'ask' && a.length === 4) { const r = await askUnit(a[1], a[2], a[3], { within, piece, told, until, cores }); writeFileSync(a[0], JSON.stringify(r)); console.log(`  ${r.id}: ${r.word}, ${r.seconds.toFixed(0)} s`); return; }
  if (cmd === 'stranger' && a.length === 3) { const r = strangerUnit(a[1], a[2], { until }); writeFileSync(a[0], JSON.stringify(r)); console.log(`  ${r.id}, of another lot: asked, ${r.seconds.toFixed(0)} s`); return; }
  if (cmd === 'read' && a.length >= 4) {
    const [out, dir, ids, far] = a, R = readdirSync(dir).filter((f) => f.endsWith('.json')).map((f) => readJson(join(dir, f))).filter(Boolean), want = [...ids.split(','), ...(far === '-' ? [] : far.split(','))].filter(Boolean), lack = want.filter((x) => !R.some((r) => r.id === x));
    writeFileSync(out, JSON.stringify({ v: 2, rule: '6.91', of, code: codeSum(), R, lack })); lines(R); const f = few(R), J = Object.values(f.units);
    if (lack.length) { say(`VOID: no answer for ${lack.join(', ')}: this run tells no word.`); process.exit(1); }
    say(J.length ? `THIS RUN: ${J.filter((w) => w === 'borne out').length} borne out, ${J.filter((w) => w === 'no').length} not, ${J.filter((w) => w === 'not told').length} not told, of ${J.length} asked. MOVED AND TURNED: ${f.a.out} of ${f.a.asked} borne out, with the right place hidden ${f.a2.out} of ${f.a2.asked}. ONE STRETCH MOVED keeps a place in ${f.c.out} of ${f.c.asked} (${f.c.far} at 20 or 30 ft). ANOTHER LOT'S AT THEIR BEST: ${f.whole.out} of ${f.whole.told} walks, ${f.pieces.out} of ${f.pieces.told} pieces.${f.short ? ' OUT OF TIME IN PART.' : ''} The word is read from the first lot's run and the second's together (bears together=<run>+<run>).` : `TOLD ONLY, IN NO WORD: ${R.filter((x) => x.kind === 'unit' && x.word === 'borne out').length} of ${R.filter((x) => x.kind === 'unit').length} borne out.`); return;
  }
  if (cmd === 'together' && a.length === 2) { const K = a.map(readJson); if (K.some((k) => k?.rule !== '6.91' || k.v !== 2 || k.lack.length)) throw new Error('VOID: one of the two is not a whole run of this rule');
    if (Object.keys(RUNS).some((o) => !K.some((k) => k.of === o))) throw new Error(`VOID: the word is of ${Object.keys(RUNS).join(' and ')}, not of ${K.map((k) => k.of || 'not said').join(' and ')}`); if (K[0].code !== K[1].code) throw new Error('VOID: the two runs were not made by the same code');
    for (const k of K) { const far = k.R.filter((r) => r.kind === 'stranger').map((r) => r.id), w = RUNS[k.of]; if (far.length !== w.length || w.some((x) => !far.includes(x))) throw new Error(`VOID: ${k.of}: not the walks of another lot the rule names`); }
    const R = K.flatMap((k) => k.R), ids = R.map((r) => `${r.kind} ${r.id}`); if (new Set(ids).size < ids.length) throw new Error('VOID: a walk is asked twice in the two runs');
    // (N is asked by the feet its stiff way gave a place, a piece; the four whole. Any other asking of them is not the rule's)
    const odd = R.filter((r) => r.kind === 'unit' && !r.told && (r.piece !== (r.id === N) || ![...FOUR, N].includes(r.id))); if (odd.length) throw new Error(`VOID: not asked as the rule has it: ${odd.map((r) => r.id).join(', ')}`);
    const miss = [...FOUR, N].filter((x) => !R.some((r) => r.kind === 'unit' && !r.told && r.id === x)); if (miss.length) throw new Error(`VOID: not asked in either run: ${miss.join(', ')}`);
    say(`READ OF: ${K.map((k) => k.of || 'not said').join('; and ')}.`); together(R); return; }
  console.log('shape-witness: whole | ask | stranger | read | together (its head says how)'); process.exit(1);
}
if (process.argv[1]?.endsWith('shape-witness.mjs')) main().catch((e) => { console.log(`SHAPE WITNESS: ${e.message}`); process.exit(1); });
