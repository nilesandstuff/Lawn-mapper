/**
 * THE POINTS ARCORE ITSELF TRACKS, KEPT WITH THE WALK (bridge 12, core session, 2026-12-03; docs/SCAN-PLAN.md 167).
 * ARCore follows points of the scene from picture to picture to know where the phone is. Each is placed by many
 * pictures together, so it is not bent the way one picture's depth is, and such points exist on a slope or a stair
 * where ARCore finds no flat surface. The app sends, about once a second, those in view within 8 m:
 *   [id, x, y, z, confidence]
 * A point keeps its id while ARCore follows it, and its place is refined as it is seen again. So each id's LATEST
 * place is the one kept, with how often and when it was seen; a point not seen for `settleMs` is settled and goes out
 * in a chunk (pts-NNNN.json), sent once, so a long walk never sends its points twice.
 *   a kept point: [id, x, y, z, the best confidence, times seen, first seen ms, last seen ms]
 */
export const POINTS_CHUNK = 3000;
export const POINTS_SETTLE_MS = 20000;

export function pointsBuffer({ chunk = POINTS_CHUNK, settleMs = POINTS_SETTLE_MS } = {}) {
  const live = new Map();
  let ready = [], sent = 0, count = 0;
  const r3 = (v) => Math.round(v * 1000) / 1000;
  const part = (rows) => {
    const name = `pts-${String(sent).padStart(4, '0')}.json`;
    sent++;
    return { name, type: 'application/json', body: JSON.stringify({ v: 1, frame: "the walk's session, metres, y up", record: ['id', 'x', 'y', 'z', 'best confidence 0-1', 'times seen', 'first seen ms (the frame\'s clock)', 'last seen ms'], points: rows }) };
  };
  const drain = (all) => {
    const out = [];
    while (ready.length >= chunk || (all && ready.length)) out.push(part(ready.splice(0, chunk)));
    return out;
  };
  return {
    /** One send from the app at frame time t (ms). -> the chunks ready to send (often none). */
    add(t, list) {
      if (!Array.isArray(list) || !Number.isFinite(t)) return [];
      for (const p of list) {
        if (!Array.isArray(p) || p.length < 5 || !p.slice(0, 5).every(Number.isFinite)) continue;
        const o = live.get(p[0]);
        if (o) { o[1] = p[1]; o[2] = p[2]; o[3] = p[3]; o[4] = Math.max(o[4], p[4]); o[5]++; o[7] = t; } else { live.set(p[0], [p[0], p[1], p[2], p[3], p[4], 1, t, t]); count++; }
      }
      for (const [id, o] of live) if (t - o[7] >= settleMs) { ready.push([o[0], r3(o[1]), r3(o[2]), r3(o[3]), o[4], o[5], Math.round(o[6]), Math.round(o[7])]); live.delete(id); }
      return drain(false);
    },
    /** The walk's end: every point still followed is settled, and everything goes. */
    flush() {
      for (const o of live.values()) ready.push([o[0], r3(o[1]), r3(o[2]), r3(o[3]), o[4], o[5], Math.round(o[6]), Math.round(o[7])]);
      live.clear();
      return drain(true);
    },
    get count() { return count; },
  };
}
