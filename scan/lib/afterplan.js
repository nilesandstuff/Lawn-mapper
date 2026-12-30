/**
 * WHICH MAPS HAVE A WALK NOT YET TAKEN UP (core session, 2026-11-26): shared by workflow S4's planner
 * (scan/tools/after-walk.mjs) and the scan site's own clock (src/after.js), which starts S4 when one is due. Pure.
 */
import { snowWaits } from './snow.js';
export const SETTLED_MS = 30 * 60 * 1000, RECENT_MS = 4 * 86400 * 1000, POOL_MAX = 10;   // 6 until 2026-11-27 (the owner: "raise it to 10 and pick the well-aligned ones")
export const FROM_MS = Date.UTC(2026, 10, 24);   // walks before the app sent whole walks (1.25) are not taken up by themselves

export const STALE_MS = 6 * 3600 * 1000;

/**
 * IS A WALK ALL HERE? (2026-12-04.) Half an hour with nothing new kept used to be the whole test. Since the walk's
 * parts are sent AFTER the walk by default (the owner, 2026-12-03), a walk's first few parts arrive at its start and
 * then nothing does until its end: on 2026-12-04 a walk still being WALKED passed for settled, and the map was made
 * again from 6 of its pictures. So: nothing new for half an hour AND the walk has said it ended (its live.json, written
 * at the end with ended: true). A walk that never says so (the app closed, the phone died) is taken as it is once
 * nothing has come for six hours.
 */
export function settledOf(now, lastKept, live) {
  const quiet = now - lastKept;
  return quiet > SETTLED_MS && (live?.ended === true || quiet > STALE_MS);
}

/** The walks named by hand to S4, less the replays (as planOf below leaves them out). metas: Map(walk -> its meta.json or null). -> { ids, replays } */
export function byHand(ids, metas, waits = snowWaits) {
  const replays = ids.filter((id) => metas.get(id)?.replayOf);
  const snow = ids.filter((id) => waits(id) && !replays.includes(id));
  return { ids: ids.filter((id) => !replays.includes(id) && !snow.includes(id)), replays, ...(snow.length ? { snow } : {}) };
}

/** Walks asked for by hand carry no left-out list: the earlier one is kept, less the walks now pooled, else the walks it named would count as new at the next
 *  hourly look and make the map again (2026-11-28); and less those that wait for snow, else "it was not snow" said later would find them known. before: a marker. */
export const leftByHand = (before, ids, waits = snowWaits) => [...new Set([...(before.left || []), ...(before.walks || [])])].filter((w) => !ids.includes(w) && !waits(w));

/** The id prefixes (twins/<first digits>) that cover walk ids from lo to hi (ms). */
export function prefixesOf(lo, hi, digits = 5) {
  const unit = 10 ** (13 - digits), out = [];
  for (let p = Math.floor(lo / unit); p <= Math.floor(hi / unit); p++) out.push(String(p).padStart(digits, '0'));
  return out;
}

/** A map's marker (auto/<map>.json) as planOf reads it; an old marker was the list of its walks alone. */
export function markerOf(m) {
  if (Array.isArray(m)) return { walks: m, left: [], placed: {}, refused: {}, old: true };
  return { walks: m?.walks || [], left: m?.left || [], placed: m?.placed || {}, refused: m?.refused || {}, old: !!m && !m.left };
}

/** How the S4 run placed a walk: 'ref' through the map's reference, 'own' by its own corners only, 'none' not at all. */
const RANK = { ref: 1, undefined: 2, own: 3, none: 4 };
/* A WALK ONCE REFUSED IS TRIED AGAIN (2026-12-25; docs/LIDAR-GATES.md row 1c). "none" kept a walk out of its map for good, though what places it changes:
   the map's reference grows, and the rules get better. Each refusal is kept with the number of the rules it was refused under (the marker's `refused`; one
   with no number was refused under the first), and a walk refused under older ones than these is pooled again, last of all, when its map is next made; so is
   every refused walk when the map is asked to pool anew (repool). By itself it makes no map due. COUNT IT UP when what places a walk changes on the live maps. */
export const PLACE_RULE = 1;

/**
 * What is due. walks: [{ id, map, settled }], markers: Map(map -> marker). -> [[pool ids newest first, left out ids]],
 * one a map due. A map is due when a settled walk of it is in neither the marker's pool nor its left-out list. Its
 * pool: the new walks first, then those the last run placed through the reference, then the untried, then those
 * placed by their own corners alone, newest first within each; a walk placed not at all only while new, or when it is tried again (PLACE_RULE); POOL_MAX at
 * the most. The rest are left out, and named so in the marker, so they do not make the map due again (2026-11-27:
 * the older walks of a full pool, never in its marker, made it due every hour and S4 ran back to back all afternoon).
 * An old marker (the list alone, before 2026-11-27) names no left-out walks: by itself only a walk newer than its
 * oldest is new (as section 101 fixed it); asked to repool (S4 run by hand with walks "repool"), every walk it does not
 * name is, and the map pools anew.
 */
export function planOf(walks, markers, { repool = false, rule = PLACE_RULE, waits = snowWaits } = {}) {
  const byMap = new Map();
  // A REPLAY IS NOT A WALK OF ITS MAP (2026-12-14): it is an earlier walk run through ARCore again, a test; pooled
  // with the walk it replays it would vouch for that walk's points a second time
  for (const w of walks) { if (!w.map || !w.settled || w.replayOf) continue; if (!byMap.has(w.map)) byMap.set(w.map, []); byMap.get(w.map).push(w.id); }
  const out = [];
  for (const [map, ids] of byMap) {
    const mk = markerOf(markers.get(map)), known = new Set([...mk.walks, ...mk.left]);
    const floor = !repool && mk.old && mk.walks.length ? Math.min(...mk.walks.map(Number)) : -Infinity;
    const fresh = ids.filter((id) => !known.has(id) && Number(id) > floor && !waits(id)), out1 = mk.walks.some((id) => waits(id));
    if (!fresh.length && !repool && !out1) continue;      // (repool: made again though nothing is new, as its word says; 2026-12-23)
    const rank = (id) => (fresh.includes(id) ? 0 : RANK[mk.placed[id]] ?? 2);
    const again = (id) => repool || (mk.refused[id] ?? 1) < rule;
    const all = [...new Set([...fresh, ...mk.walks, ...mk.left, ...ids])].filter((id) => !waits(id) && (rank(id) < 4 || again(id)))
      .sort((a, b) => rank(a) - rank(b) || Number(b) - Number(a));
    const pool = all.slice(0, POOL_MAX).sort((a, b) => Number(b) - Number(a));
    if (!pool.length) continue;
    const left = [...new Set([...mk.walks, ...mk.left, ...ids])].filter((id) => !pool.includes(id) && !waits(id)).sort((a, b) => Number(b) - Number(a));
    out.push([pool, left]);
  }
  return out;
}
