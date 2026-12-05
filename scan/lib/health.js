/**
 * IS THIS WALK BEING WASTED? SAID WHILE IT CAN STILL BE SAVED (core session, 2026-12-05). The owner, after a 24 minute
 * walk at dusk gave nothing (no depth after its first six seconds; docs/SCAN-PLAN.md 173): "Can we add some sort of
 * in-app checks to let the user know if the walk is being wasted? Like if there's not enough good depth points because
 * of lighting or the device? It sucks to do a walk only to have it discarded... I would've preferred to cut the walk
 * short rather than keep trying. For either, we need to make sure it's not adding new stutters. And it needs to not be
 * too aggressive... Only flagging walks that will be completely thrown out... it would be nice if it could provide
 * guidance on how to recover the walk."
 *
 * WHAT THROWS A WALK OUT, as the map's update works today: a walk is put on the map by what its depth saw (matched to
 * the map's reference a stretch at a time), or failing that by its own marked corners. Corners that drift apart do not
 * lose a walk whose depth is good. A walk with NO DEPTH has nothing to match and nothing to put on the map: that is
 * the one sure loss, and so is a walk the phone could not follow (tracking lost) for most of its length.
 *
 * So three things are said, and only these:
 *   'depth'   no depth for NOW_S seconds on end, right now: how to get it back
 *   'lost'    the phone has not known where it is for LOST_S seconds on end: how to get it back
 *   'wasted'  the walk is MIN_WALK_S old or more and has had depth for under MIN_SHARE of it: as it stands nothing of it
 *             can be mapped; stop, or carry on only if the depth comes back
 * Nothing is said of a walk that is merely poor. Pure, and cheap: a few numbers a depth picture, no loop over pixels
 * (the page already counts a depth picture's holes on an 8 x 14 grid for its own record).
 */
export const NOW_S = 15, LOST_S = 10, MIN_WALK_S = 120, MIN_SHARE = 0.2, HOLE_SHARE = 0.9, BACK_S = 3;

export function newHealth() {
  return { t0: null, last: null, withDepth: 0, without: 0, noDepthRun: 0, depthRun: 0, lostRun: 0, lost: 0, said: null, worst: 'ok', times: { depth: 0, lost: 0, wasted: 0 } };
}

/**
 * One moment. t: ms (any steady clock); holes: the share of this depth picture with no depth (0-1), or null when no
 * new depth picture came with this moment; tracking: true while the phone knows where it is.
 * -> null, or { kind: 'depth' | 'lost' | 'wasted' | 'ok', text } when what should be on the screen CHANGES
 *    ('ok' takes the message away).
 */
export function noteHealth(h, { t, holes = null, tracking = true }) {
  if (!Number.isFinite(t)) return null;
  if (h.t0 == null) { h.t0 = t; h.last = t; }
  const dt = Math.min(2, Math.max(0, (t - h.last) / 1000));   // a pause (the page hidden) is not counted as two minutes of anything
  h.last = t;
  if (!tracking) { h.lostRun += dt; h.lost += dt; } else h.lostRun = 0;
  if (holes != null) {
    // time is given to "with" or "without" by the depth pictures themselves, each standing for the time since the last
    const d = Math.min(2, Math.max(0, (t - (h.depthAt ?? t)) / 1000)); h.depthAt = t;
    if (holes >= HOLE_SHARE) { h.without += d; h.noDepthRun += d; h.depthRun = 0; } else { h.withDepth += d; h.depthRun += d; if (h.depthRun >= BACK_S) h.noDepthRun = 0; }
  }
  const age = (t - h.t0) / 1000, seen = h.withDepth + h.without, share = seen > 0 ? h.withDepth / seen : 1;
  let kind = 'ok';
  if (age >= MIN_WALK_S && seen >= MIN_WALK_S / 2 && share < MIN_SHARE && h.noDepthRun >= NOW_S) kind = 'wasted';
  else if (h.lostRun >= LOST_S) kind = 'lost';
  else if (h.noDepthRun >= NOW_S) kind = 'depth';
  if (kind === h.said || (kind === 'ok' && h.said == null)) return null;
  h.said = kind === 'ok' ? null : kind;
  if (kind !== 'ok') { h.times[kind]++; if (kind === 'wasted' || h.worst === 'ok') h.worst = kind; }
  return { kind, text: TEXT[kind]?.(h, share) || '' };
}

const TEXT = {
  depth: () => 'NO DEPTH right now: the phone cannot measure distances, so nothing here can be mapped. Usually it is too dark, or the phone is moving too fast. Slow down, point at something with detail in good light, and wait for this message to go.',
  lost: () => 'THE PHONE HAS LOST ITS PLACE. Stand still and look at something with detail (the house, a fence) until this goes; then mark a corner again.',
  wasted: (h, share) => `THIS WALK CANNOT BE MAPPED AS IT STANDS: it has had depth for ${Math.round(100 * share)}% of its time. If the light is poor, stop now and walk again in better light (what you have is kept). Carry on only if the "no depth" message goes away.`,
};

/** What to keep with the walk and say at its end. */
export function healthSummary(h) {
  const seen = h.withDepth + h.without;
  return { depthShare: seen > 0 ? Math.round(1000 * h.withDepth / seen) / 1000 : null, withDepthS: Math.round(h.withDepth), withoutDepthS: Math.round(h.without), lostS: Math.round(h.lost), said: { ...h.times }, worst: h.worst };
}
