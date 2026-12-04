/**
 * THE PUBLIC PICTURES THE OWNER GOES THROUGH FOR THE YARD LABELLER (core session, 2026-12-04): what the owner decided,
 * and what a source's class is in our kinds once they have. Pure; the page (public/lessons-view.js), the Worker
 * (src/lessons.js) and, later, the lessons' preparation all read a decision the same way through here.
 *
 * The owner, 2026-12-04: "Make it so I can both map the classes to ours (and add new ones if necessary), reject,
 * approve, and change labels on individual pictures (for ones that are just called plant or tree)." And of the
 * translations: "I'll determine those", so a first guess (the index's `suggest`) is NOT a decision: it colours the
 * picture, marked as a guess, and counts only once the owner has set it or approved a picture showing it.
 *
 *   state  { v: 1, at, kinds: [names the owner added], map: { set: { class: kind } } (no longer written: see kindFor),
 *            pics: { id: { ok: 1 approved | 0 rejected, over: { class: kind } } } }
 *   a kind is one of the labeller's (label-tools.js KINDS), one the owner added, or LEAVE_OUT ("do not teach this")
 */
export const LEAVE_OUT = '(leave out)';
export const STATE_MAX_BYTES = 400000;
const NAME = /^[\w ()&,.'/+-]{1,40}$/;

export const emptyState = () => ({ v: 1, at: '', kinds: [], map: {}, pics: {} });

/** Anything -> a state with only what a state may hold, or null when it is not one. */
export function cleanState(j) {
  if (!j || j.v !== 1 || typeof j !== 'object') return null;
  const out = emptyState();
  out.at = typeof j.at === 'string' ? j.at.slice(0, 40) : '';
  for (const k of Array.isArray(j.kinds) ? j.kinds : []) if (typeof k === 'string' && NAME.test(k) && k !== LEAVE_OUT && !out.kinds.includes(k) && out.kinds.length < 60) out.kinds.push(k);
  const pairs = (o) => {
    const r = {};
    for (const [c, k] of Object.entries(o && typeof o === 'object' ? o : {})) if (typeof k === 'string' && NAME.test(k) && c.length <= 60) r[c] = k;
    return r;
  };
  for (const [s, m] of Object.entries(j.map && typeof j.map === 'object' ? j.map : {})) if (/^[a-z0-9-]{1,20}$/.test(s)) out.map[s] = pairs(m);
  for (const [id, p] of Object.entries(j.pics && typeof j.pics === 'object' ? j.pics : {})) {
    if (!/^[a-z0-9-]{1,40}$/.test(id) || !p || typeof p !== 'object') continue;
    const q = {};
    if (p.ok === 1 || p.ok === 0) q.ok = p.ok;
    const over = pairs(p.over);
    if (Object.keys(over).length) q.over = over;
    if ('ok' in q || q.over) out.pics[id] = q;
  }
  return out;
}

/**
 * What one class of one picture is in our kinds, and who said so. EVERY ANSWER IS ONE PICTURE'S (the owner,
 * 2026-12-04: "Just get rid of the buttons to set it for every pic, every label and every translation will be per
 * pic"): only `pics[id].over` is a decision. A first guess (the index's `suggest`, or an answer the owner gave "for
 * every picture" before that rule, still in `map`) colours the picture and is no more than a guess.
 * -> { kind: a name, LEAVE_OUT, or '' (nothing said: left out), from: 'picture' | 'guess' | '' }
 */
export function kindFor(state, sets, item, cls) {
  const over = state.pics[item.id]?.over?.[cls];
  if (over) return { kind: over, from: 'picture' };
  const guess = state.map[item.set]?.[cls] || sets[item.set]?.suggest?.[cls];
  if (guess) return { kind: guess, from: 'guess' };
  return { kind: '', from: '' };
}

/** The guesses a picture shows become the owner's FOR THAT PICTURE (called when they approve it). -> how many. */
export function keepGuesses(state, sets, item, minShare = 0) {
  let n = 0;
  for (const [i, share] of item.has || []) {
    const cls = sets[item.set]?.classes?.[i];
    if (!cls || share < minShare) continue;
    const k = kindFor(state, sets, item, cls);
    if (k.from === 'guess') { ((state.pics[item.id] ||= {}).over ||= {})[cls] = k.kind; n++; }
  }
  return n;
}

/**
 * A picture's lesson: for each class number of its set, the kind to teach or null (left out, or never set). Only an
 * APPROVED picture gives one, and only what the owner set counts (a guess they never saw approved does not).
 */
export function lessonOf(state, sets, item) {
  if (state.pics[item.id]?.ok !== 1) return null;
  return (sets[item.set]?.classes || []).map((cls) => {
    const { kind, from } = kindFor(state, sets, item, cls);
    return !kind || kind === LEAVE_OUT || from === 'guess' ? null : kind;
  });
}

/** The tally the page shows. */
export function tally(state, items) {
  let yes = 0, no = 0;
  for (const it of items) { const ok = state.pics[it.id]?.ok; if (ok === 1) yes++; else if (ok === 0) no++; }
  return { yes, no, todo: items.length - yes - no };
}
