/**
 * THE GROUND NEAR THE FEET, BY EVERY DEPTH PICTURE (bridge 13, core session, 2026-12-04; docs/SCAN-PLAN.md 172).
 * Measured on the second lot's walks: a picture's ground taken within 6.6 ft of the camera's foot agrees with other
 * pictures' better than its ground out to 10 ft, and the more pictures look at a square the closer they come (two
 * halves of one walk 2.4 in apart at one look each, 0.9 in at eight). The pictures kept with a walk come every 0.7 s,
 * so a square beside the path has about two near looks. The app's raw depth is new far more often: about every 0.4 s
 * it now sends, for each quarter-metre square within 2.5 m of the camera's foot and 0.4-2.6 m under the camera, the
 * mean height of the sure depth pixels that fell in it (ArEngine.kt / Snapshots.kt nearGround):
 *   { c: [camera x, y, z], s: [square x, square z, height mm, pixels, ...] }
 * Kept with the walk: one record a look, [t ms, camera x, y, z, [the squares, flat]], in chunks sent once each
 * (near-NNNN.json). The app reads no label: a shrub or a chair is in there with the ground, and what is ground is
 * decided afterwards from the walk's labelled pictures.
 */
export const NEAR_CHUNK = 300;      // records a chunk: about two minutes of walking
export const NEAR_CELL_M = 0.25;

/** One look's record, or null when the app sent nothing usable. Whole numbers only for the squares. */
export function nearRecord(t, near) {
  const c = near?.c, s = near?.s;
  if (!Number.isFinite(t) || !Array.isArray(c) || c.length !== 3 || !c.every(Number.isFinite) || !Array.isArray(s) || !s.length || s.length % 4) return null;
  if (!s.every(Number.isInteger)) return null;
  return [Math.round(t * 100) / 100, c[0], c[1], c[2], s];
}

/** A buffer of records and the chunks ready to send. -> { add(record) -> a chunk to send or null, flush() -> the rest or null, count } */
export function nearBuffer(chunk = NEAR_CHUNK) {
  let held = [], sent = 0, count = 0;
  const part = () => {
    const name = `near-${String(sent).padStart(4, '0')}.json`;
    const body = JSON.stringify({ v: 1, frame: "the walk's session, metres, y up", cellM: NEAR_CELL_M,
      record: ['t ms (the frame\'s clock)', 'camera x', 'y', 'z', 'squares, flat: floor(x / cellM), floor(z / cellM), mean height mm, depth pixels'], looks: held });
    held = []; sent++;
    return { name, type: 'application/json', body };
  };
  return {
    add(rec) { if (!rec) return null; held.push(rec); count++; return held.length >= chunk ? part() : null; },
    flush() { return held.length ? part() : null; },
    get count() { return count; },
  };
}
