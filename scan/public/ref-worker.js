/**
 * THE EARLIER WALK'S SHAPE, MATCHED OFF THE PAGE'S THREAD (core session, 2026-11-09; scan/lib/walkref.js, SCAN-H32).
 * A module worker, so a match (a second or two, more on a phone) never stalls the camera.
 *
 * In:  { ref: ArrayBuffer }                         the map's reference (GET /api/scan/reference?map=)
 *      { fix: { id, stand: Float64Array of u, v, y, odo after each other (or [[u, v, y, odo]]), ground, prior? } }  this walk's points so far; prior: where
 *                                                   GPS has it ({ T, searchM, searchDeg }), a bound on the search
 * Out: { ready: { stand, ground, at } } or { error }; { fix, id } (walkref.js shapeFix's answer; with refkeep.js LAST_STRETCH
 *      its `last` beside it: where the walk's last 60 m put the phone. refkeep.js fixNow)
 */
import { decodeRef, place } from '/lib/walkref.js';
import { compose, fixNow, invert, placeOnShape } from '/lib/refkeep.js';

let REF = null;
const points = (b) => { if (!(b instanceof Float64Array)) return b; const l = []; for (let i = 0; i + 3 < b.length; i += 4) l.push([b[i], b[i + 1], b[i + 2], b[i + 3]]); return l; };

self.onmessage = ({ data }) => {
  if (data.ref) {
    REF = decodeRef(new Uint8Array(data.ref));
    self.postMessage(REF ? { ready: { stand: REF.stand.length / 3, ground: REF.ground.length / 3, at: REF.at } } : { error: 'the reference could not be read' });
  }
  if (data.fix) {
    let fix; data.fix.stand = points(data.fix.stand); data.fix.ground = points(data.fix.ground);
    // the walk is stretched by the reference's own `phone` inside shapeFix; a prior, when the page has one, bounds the search
    // a marked roof corner (prior.pin) comes with its place on the MAP; the match is to the SHAPE, so it is taken
    // back through the reference's own place first
    const prior = data.fix.prior || null;
    if (prior?.pin?.map && REF?.P) prior.pin = { ar: prior.pin.ar, map: place(invert({ ...REF.P, s: 1 }), prior.pin.map[0], prior.pin.map[1]) };
    try { fix = fixNow(REF, data.fix, prior ? { prior } : {}); } catch (err) { fix = { ok: false, why: `the match failed: ${err.message}` }; }
    // the match is to the yard's SHAPE; where that shape is on the map is the reference's own P (walkref.js, version 2).
    // T stays what the page has always been given, the walk on the MAP; Ts is the walk on the shape.
    if (fix?.T) { fix.Ts = fix.T; fix.T = compose(REF.P, fix.T); }
    // (the last stretch's the same way: the whole walk's stays the answer's own)
    if (fix?.last?.T) { fix.last.Ts = fix.last.T; fix.last.T = compose(REF.P, fix.last.T); }
    self.postMessage({ fix, id: data.fix.id });
  }
  /* THE WALK'S END (2026-11-25): the whole walk put on the shape a stretch at a time (refkeep.js placeOnShape), off the
     page's thread. In: { place: { id, stand, ground: [[u, v, y, odo]], marks, jumps } } Out: { placed, id } */
  if (data.place) {
    let placed;
    try {
      const r = placeOnShape(REF, { stand: data.place.stand, ground: data.place.ground }, data.place.marks, data.place.jumps || [], { T0: data.place.T0 || null });
      placed = { stand: r.stand, ground: r.ground, readings: r.readings, left: r.left, windows: r.windows.length, matched: r.windows.filter((w) => w.T).length, byCorners: r.windows.filter((w) => w.T && w.how === 'its corners').length };
    } catch (err) { placed = { error: err.message }; }
    self.postMessage({ placed, id: data.place.id });
  }
};
