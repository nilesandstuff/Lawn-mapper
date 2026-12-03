/**
 * THE GROUND UNDER THE FEET, AS ARCORE HELD IT AT EACH MOMENT (bridge 11, core session, 2026-12-03; the owner's
 * reading: "arcore's camera position vs ground plane is reliable in small areas, but not area to area... So that could
 * be a periodic check on the ground points to be sure the depth points hit the real ground"; docs/SCAN-PLAN.md 162).
 * The app sends, about once a second, a few lines of sight met with the plane ARCore holds there (ArEngine.kt feet):
 *   [u, v, x, y, z, plane id, how far, the depth's y on the same line or null, how far that was or null]
 * This keeps them with the walk: one record a moment, [t (the frame's own clock, ms), camera x, y, z, [the hits]], in chunks sent once each
 * (feet-NNNN.json), so a long walk does not send the whole list again and again.
 */
export const FEET_CHUNK = 120;      // records a chunk: about two minutes of walking

/** One moment's record, or null when the app sent nothing usable. Numbers only; a malformed hit is left out. */
export function feetRecord(t, cam, hits) {
  if (!Array.isArray(hits) || !cam || ![cam.x, cam.y, cam.z].every(Number.isFinite) || !Number.isFinite(t)) return null;
  const ok = hits.filter((h) => Array.isArray(h) && h.length >= 7 && h.slice(0, 7).every(Number.isFinite))
    .map((h) => [h[0], h[1], h[2], h[3], h[4], h[5], h[6], Number.isFinite(h[7]) ? h[7] : null, Number.isFinite(h[8]) ? h[8] : null]);
  if (!ok.length) return null;
  const r3 = (v) => Math.round(v * 1000) / 1000;
  return [Math.round(t * 100) / 100, r3(cam.x), r3(cam.y), r3(cam.z), ok];
}

/** A buffer of records and the chunks ready to send. -> { add(record) -> a chunk to send or null, flush() -> the rest or null, count } */
export function feetBuffer(chunk = FEET_CHUNK) {
  let held = [], sent = 0, count = 0;
  const part = () => {
    const name = `feet-${String(sent).padStart(4, '0')}.json`;
    const body = JSON.stringify({ v: 1, frame: "the walk's session, metres, y up", record: ['t ms (the frame\'s clock)', 'camera x', 'y', 'z', 'hits: [u, v, x, y, z, plane id, how far m, the depth\'s y on the same line or null, how far that was or null]'], feet: held });
    held = []; sent++;
    return { name, type: 'application/json', body };
  };
  return {
    add(rec) { if (!rec) return null; held.push(rec); count++; return held.length >= chunk ? part() : null; },
    flush() { return held.length ? part() : null; },
    get count() { return count; },
  };
}
