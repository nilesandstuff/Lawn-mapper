/**
 * THE THINGS A PERSON PLACES IN A YARD (core session, 2026-11-22). The goal (CLAUDE.md): a walk "can place sprinkler
 * heads, gutters (where they connect to the roof and where they let out)", and each walk "adds to future... references.
 * But only overwrites existing reference shapes if there's a high degree of confidence that the new info is actually
 * better."
 *
 * A thing is a KIND at a PLACE on the map (the map's own metres, east and north of its origin, and how high over the
 * ground), with every SIGHTING of it kept: which walk, where that walk had it, and what vouched for that walk's place
 * on the map when it was aimed at. The thing's place is worked out from its sightings; a new sighting never throws an
 * old one away.
 *
 *   - sighted again (the same kind within SAME_M of where it is): one more sighting of the same thing;
 *   - its place: the sightings of the BEST-vouched grade there is (three agreeing corners > the earlier walk's shape >
 *     two corners), and of those the middle one each way. So one loose sighting cannot move a thing three good ones
 *     placed, and a better-vouched sighting does take over from a worse one;
 *   - taken away: marked gone with the walk that said so, never deleted (a later sighting brings it back).
 *
 * Pure. Kept by the scan site beside the map's reference (scan/src/twin.js things; things/<map>.json).
 */
export const KINDS = [
  { id: 'sprinkler', name: 'Sprinkler head', short: 'sprinkler' },
  { id: 'gutter-top', name: 'Gutter, where it meets the roof', short: 'gutter top' },
  { id: 'gutter-out', name: 'Gutter, where it lets out', short: 'gutter outlet' },
  { id: 'other', name: 'Something else', short: 'thing' },
];
export const kindOf = (id) => KINDS.find((k) => k.id === id) || null;
export const SAME_M = 1;          // m: the same kind this near an old one is the same thing sighted again
export const MAX_SIGHTINGS = 12;  // kept per thing, the newest
export const MAX_THINGS = 400;

/* What vouched for the walk's place on the map at the moment of a sighting, best first. */
/* 'laid' (2026-12-23, docs/TWIN-TUNING.md 6.27): the sighting was put right after the walk, when the map's update had laid its walks on one another by
   their photos. Three agreeing corners say where a walk is to a foot or four; that says it to inches. */
export const GRADES = ['laid', 'corners3', 'earlier', 'corners2', 'unsure'];
const rank = (g) => { const i = GRADES.indexOf(g); return i < 0 ? GRADES.length : i; };
const mid = (v) => { const s = [...v].sort((a, b) => a - b); return s.length % 2 ? s[s.length >> 1] : (s[s.length / 2 - 1] + s[s.length / 2]) / 2; };
const r2 = (x) => +(+x).toFixed(2);

/** A sighting: { at: [e, n], h, walk, grade, aimM?, t } -> the same, rounded and checked, or null. */
export function sighting(s) {
  if (!s || !Array.isArray(s.at) || !s.at.every(Number.isFinite)) return null;
  return { at: [r2(s.at[0]), r2(s.at[1])], h: Number.isFinite(s.h) ? r2(s.h) : null, walk: String(s.walk || ''), grade: GRADES.includes(s.grade) ? s.grade : 'unsure', aimM: Number.isFinite(s.aimM) ? r2(s.aimM) : null, t: Number.isFinite(s.t) ? s.t : Date.now() };
}

/** A thing's place from its sightings: those of the best grade there is, the middle one each way. */
export function placeOf(seen) {
  const S = (seen || []).filter((s) => s?.at);
  if (!S.length) return null;
  const best = Math.min(...S.map((s) => rank(s.grade))), use = S.filter((s) => rank(s.grade) === best);
  const hs = use.map((s) => s.h).filter(Number.isFinite);
  return { at: [r2(mid(use.map((s) => s.at[0]))), r2(mid(use.map((s) => s.at[1])))], h: hs.length ? r2(mid(hs)) : null, grade: GRADES[best] || 'unsure', by: use.length };
}

/**
 * A walk's sightings put into a map's things. things: [{ id, kind, at, h, grade, seen: [...], gone? }] (or none);
 * add: [{ kind, at, h, walk, grade, aimM, t }]. -> { things, added, again, moved: [{ id, m }] }.
 */
export function addSightings(things, add, { sameM = SAME_M } = {}) {
  const out = (things || []).map((t) => ({ ...t, seen: [...(t.seen || [])] }));
  let added = 0, again = 0;
  const moved = [];
  let next = out.reduce((a, t) => Math.max(a, Number(String(t.id).replace(/\D/g, '')) || 0), 0) + 1;
  for (const raw of add || []) {
    const s = sighting(raw);
    if (!s || !kindOf(raw.kind)) continue;
    let hit = null, d = Infinity;
    for (const t of out) { if (t.kind !== raw.kind || !t.at) continue; const x = Math.hypot(t.at[0] - s.at[0], t.at[1] - s.at[1]); if (x <= sameM && x < d) { hit = t; d = x; } }
    if (hit) {
      const was = hit.at;
      hit.seen = [...hit.seen, s].slice(-MAX_SIGHTINGS);
      const p = placeOf(hit.seen);
      Object.assign(hit, { at: p.at, h: p.h, grade: p.grade });
      delete hit.gone;
      again++;
      const m = Math.hypot(p.at[0] - was[0], p.at[1] - was[1]);
      if (m > 0.005) moved.push({ id: hit.id, m: r2(m) });
    } else if (out.length < MAX_THINGS) {
      const p = placeOf([s]);
      out.push({ id: `t${next++}`, kind: raw.kind, at: p.at, h: p.h, grade: p.grade, seen: [s] });
      added++;
    }
  }
  return { things: out, added, again, moved };
}

/* A DOWNSPOUT IS A PAIR (the water session, 2026-11-22: "please tie it to its gutter-top (a shared pair id). The water
   map's downspout is exactly that pair: { from: where it leaves the roof, to: where it lets out }"). A gutter outlet
   takes the nearest gutter top within PAIR_M on the level that has no outlet yet; both then carry the same `pair`.
   A pair once made stays (the ids are kept with the things); an outlet with no top near stays alone, and says so. */
export const PAIR_M = 4;
export function pairGutters(things) {
  const out = (things || []).map((t) => ({ ...t }));
  const live = out.filter((t) => t.at && !t.gone);
  const taken = new Set(live.filter((t) => t.pair).map((t) => `${t.kind}:${t.pair}`));
  let next = out.reduce((a, t) => Math.max(a, Number(String(t.pair || '').replace(/\D/g, '')) || 0), 0) + 1;
  // a pair whose other half is gone or missing is undone, so the one left can pair again
  for (const t of live) if (t.pair && !live.some((o) => o !== t && o.pair === t.pair)) { taken.delete(`${t.kind}:${t.pair}`); delete t.pair; }
  const tops = live.filter((t) => t.kind === 'gutter-top'), outs = live.filter((t) => t.kind === 'gutter-out' && !t.pair);
  // the nearest pairs first, so two outlets do not fight over one top by the order they were placed in
  const cand = [];
  for (const o of outs) for (const g of tops) { if (g.pair) continue; const d = Math.hypot(o.at[0] - g.at[0], o.at[1] - g.at[1]); if (d <= PAIR_M) cand.push([d, o, g]); }
  cand.sort((a, b) => a[0] - b[0]);
  for (const [, o, g] of cand) { if (o.pair || g.pair) continue; const id = `d${next++}`; o.pair = id; g.pair = id; }
  return out;
}

/**
 * THE THINGS AS THE MAP'S RECORD HOLDS THEM (the scan tool's part, POST /api/maps/tool?tool=scan, docs/MAPS.md; the
 * water session asked for this shape, 2026-11-22): each thing's PRESENT place only, not its sightings.
 *   { id, kind, lng, lat, e, n, h, grade, seen (how many sightings), last (ISO, the newest sighting), gone?, pair? }
 * e, n: the map's own metres east and north of its origin (the lidar's frame, which the water map treats as the truth
 * for a thing on the ground); lng, lat from them. toLngLat: ([e, n]) -> [lng, lat]. The newest RECORD_MAX of them.
 */
export const RECORD_MAX = 300;
export function forRecord(things, toLngLat) {
  const r6 = (x) => +(+x).toFixed(7);
  return (things || []).filter((t) => t?.at && kindOf(t.kind)).map((t) => {
    const ll = toLngLat(t.at), newest = Math.max(0, ...(t.seen || []).map((s) => s.t || 0));
    const o = { id: t.id, kind: t.kind, lng: r6(ll[0]), lat: r6(ll[1]), e: t.at[0], n: t.at[1], h: t.h ?? null, grade: t.grade === 'laid' ? 'corners3' : t.grade || 'unsure', seen: (t.seen || []).length, last: newest ? new Date(newest).toISOString() : null };
    if (t.gone) o.gone = true;
    if (t.pair) o.pair = t.pair;
    return o;
  }).sort((a, b) => String(b.last || '').localeCompare(String(a.last || ''))).slice(0, RECORD_MAX);
}

/**
 * A WALK'S SIGHTINGS PUT WHERE THE WALK REALLY WAS (core session, 2026-12-23; docs/TWIN-TUNING.md 6.27). At a walk's end each thing goes on the map by the
 * phone's own fix; where the map's update has since laid the walks on one another, the same pin has a better place. put: [{ kind, was: [e, n] as the
 * phone had it, at: [e, n] by the laid walk }]. The phone's own place and grade are kept beside it (own, ownGrade), so that the next update finds
 * the sighting again, and unlaid() gives it all back. A sighting no pin answers to is left as it is.
 * -> { things, put: sightings put right, moved: [{ id, m }] things that moved by an inch or more }
 */
export const SAME_SIGHT_M = 0.04;
export function resight(things, walk, put) {
  const out = (things || []).map((t) => ({ ...t, seen: (t.seen || []).map((s) => ({ ...s })) })), left = [...(put || [])], moved = []; let n = 0;
  for (const t of out) {
    let any = false;
    for (const s of t.seen) {
      if (s.walk !== String(walk)) continue;
      const from = s.own || s.at; let bi = -1, bd = SAME_SIGHT_M;
      left.forEach((p, i) => { const d = Math.hypot(p.was[0] - from[0], p.was[1] - from[1]); if (p.kind === t.kind && d <= bd) { bd = d; bi = i; } });
      if (bi < 0) continue;
      const p = left.splice(bi, 1)[0]; if (!s.own) { s.own = s.at; s.ownGrade = s.grade; }
      s.at = [r2(p.at[0]), r2(p.at[1])]; s.grade = 'laid'; n++; any = true;
    }
    if (any) settle(t, moved);
  }
  return { things: out, put: n, moved };
}
function settle(t, moved) {
  const was = t.at, p = placeOf(t.seen); if (!p) return;
  const m = Math.hypot(p.at[0] - was[0], p.at[1] - was[1]); Object.assign(t, { at: p.at, h: p.h ?? t.h, grade: p.grade }); if (m >= 0.0254) moved.push({ id: t.id, m });
}
/** All of it given back: every sighting where the phone had it. */
export function unlaid(things) {
  const moved = [], out = (things || []).map((t) => ({ ...t, seen: (t.seen || []).map((s) => { if (!s.own) return s; const { own, ownGrade, ...o } = s; return { ...o, at: own, grade: ownGrade }; }) }));
  for (const t of out) if (t.seen.length) settle(t, moved);
  return { things: out, moved };
}
/**
 * ONE THING THE PHONE KEPT AS TWO: two of a kind, each placed by laid walks, within JOIN_M of each other and never both seen on one walk (a walk that
 * pinned both says they are two). The older keeps its number and takes the other's sightings. Nothing taken away is joined. -> { things, joined: [{ id, into, m }] }
 */
export const JOIN_M = 0.5;
export function joinSame(things) {
  const out = (things || []).map((t) => ({ ...t, seen: [...(t.seen || [])] })), num = (t) => Number(String(t.id).replace(/\D/g, '')) || 0, joined = [], away = new Set(), pairs = [];
  const laid = out.filter((t) => t.at && !t.gone && t.grade === 'laid').sort((a, b) => num(a) - num(b));
  for (let i = 0; i < laid.length; i++) for (let j = i + 1; j < laid.length; j++) { const a = laid[i], b = laid[j], m = Math.hypot(a.at[0] - b.at[0], a.at[1] - b.at[1]); if (a.kind === b.kind && m <= JOIN_M) pairs.push([m, a, b]); }
  for (const [m, a, b] of pairs.sort((x, y) => x[0] - y[0])) {
    if (away.has(a) || away.has(b) || a.seen.some((s) => b.seen.some((q) => q.walk === s.walk))) continue;
    a.seen = [...a.seen, ...b.seen].sort((x, y) => (x.t || 0) - (y.t || 0)).slice(-MAX_SIGHTINGS); const p = placeOf(a.seen); Object.assign(a, { at: p.at, h: p.h ?? a.h, grade: p.grade }); if (!a.pair && b.pair) a.pair = b.pair;
    away.add(b); joined.push({ id: b.id, into: a.id, m });
  }
  return { things: out.filter((t) => !away.has(t)), joined };
}

/** A thing taken away by a walk: marked, not deleted. -> the things. */
export function takeAway(things, id, walk) {
  return (things || []).map((t) => (t.id === id ? { ...t, gone: { walk: String(walk || ''), t: Date.now() } } : t));
}

/** A thing taken away put back, as it was. -> the things. */
export function putBack(things, id) {
  return (things || []).map((t) => { if (t.id !== id || !t.gone) return t; const o = { ...t }; delete o.gone; return o; });
}

/** The things still there. */
export const standing = (things) => (things || []).filter((t) => t?.at && !t.gone && kindOf(t.kind));

/** What is read and written: { v: 1, things }. Anything else reads as no things. */
export function decodeThings(text) {
  try {
    const j = typeof text === 'string' ? JSON.parse(text) : text;
    if (!j || j.v !== 1 || !Array.isArray(j.things)) return [];
    return j.things.filter((t) => t && typeof t.id === 'string' && kindOf(t.kind) && Array.isArray(t.at) && t.at.every(Number.isFinite)).slice(0, MAX_THINGS);
  } catch { return []; }
}
export const encodeThings = (things) => JSON.stringify({ v: 1, things: (things || []).slice(0, MAX_THINGS) });
