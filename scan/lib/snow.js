/** SNOW: a walk made on it WAITS (docs/SCAN-PLAN.md 217). Pure. */
export const SNOW_WAITS = true;                 // THE SWITCH
export const SAID = { 1798666624082: 'no' };                         // walk -> 'snow' (an inch or more anywhere walked) | 'no', in the owner's word
export const UNSAID = null;                      // null: a walk nobody has spoken of goes in as ever. [from, to] in ms: one begun in between waits for the word (off: the owner has not been asked to answer for every walk)
export const snowWaits = (id, { on = SNOW_WAITS, said = SAID, unsaid = UNSAID } = {}) => on && (said[id] === 'snow' || (!said[id] && !!unsaid && Number(id) >= unsaid[0] && Number(id) < unsaid[1]));
const WALK_MS = 6 * 3600 * 1000;
/** a reference holds such a walk: laid = the walks it was laid from; ats = the times in it, those the phone added at a walk's end among them */
export const heldIn = (laid, ats, o = {}) => (laid || []).some((w) => snowWaits(w, o)) || (ats || []).filter((t) => t && !(laid || []).map(String).includes(String(t))).some((t) => {
  const id = Object.keys(o.said || SAID).filter((w) => t >= Number(w) && t <= Number(w) + WALK_MS).sort((a, b) => b - a)[0]; return snowWaits(id || String(t), o); });
