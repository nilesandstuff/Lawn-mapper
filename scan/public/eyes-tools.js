/**
 * THE OWNER'S EYES, THE PURE PARTS (core session, 2026-12-31; together.html?lot=, ask.html; tested by
 * scan/test/eyes.test.js): what is kept of what the owner says, how it is put into the file without anything in it being
 * lost, how it waits on the phone when there is no signal, and the bench's two files read with care.
 *
 * WHAT IS SAID IS ONLY EVER ADDED TO: { id, at, ... } is one thing said, { id, at, undo:<id> } takes one back, and both stay
 * in the file. The server holds to the same rule (scan/src/eyes.js).
 */
import { saveChanges } from './edges-tools.js';

const rnd = () => Math.random().toString(36).slice(2, 8);
export const entryOf = (o, now = Date.now()) => ({ id: `s${now.toString(36)}${rnd()}`, at: new Date(now).toISOString(), ...o });

/** The file with the entries added that it has not yet; what is there stays as it is, whatever else it holds. */
export function joined(file, list, entries) {
  const had = file && typeof file === 'object' && !Array.isArray(file) ? file : {}, l = Array.isArray(had[list]) ? [...had[list]] : [];
  const have = new Set(l.map((e) => e?.id));
  for (const e of entries) if (!have.has(e.id)) { l.push(e); have.add(e.id); }
  return { v: 1, ...had, [list]: l };
}
/** What was said and not taken back, in the order it was said. */
export function standing(entries) {
  const all = Array.isArray(entries) ? entries.filter((e) => e && typeof e === 'object') : [], gone = new Set(all.filter((e) => e.undo).map((e) => e.undo));
  return all.filter((e) => !e.undo && !gone.has(e.id));
}
/** What stands of a list, by key: the last said and not taken back. -> Map(key -> entry) */
export const latest = (entries, keyOf) => new Map(standing(entries).map((e) => [keyOf(e), e]));
/**
 * What stands of the looks at a pair of maps, by place, for ONE WAY OF DRAWING: '' every dot, 'surface' with the ground as one surface on
 * (docs/TWIN-TUNING.md 6.122 (14)). The ways are told apart BEFORE the latest is taken: a word on the one never hides a word on the other.
 */
export const looksOf = (entries, trial, way = '') => latest((entries || []).filter((e) => e && (e.undo || (e.trial === trial && (e.ground || '') === way))), (e) => e.place);

/**
 * What the owner says, kept: put into the file on the site, and until then held on this phone, each entry under a name of
 * its own, so that two pages open at once lose nothing.
 * fetchIt(init) asks the site for the one file; tell(text, bad) is the line under the buttons; changed() when the file is read anew.
 */
export function keeper({ name, list, fetchIt, tell = () => {}, changed = () => {}, store = globalThis.localStorage, later = setTimeout, now = Date.now }) {
  const HELD = `${name}:`, SENT = '"sent"', waiting = new Map(), K = { file: null };
  let busy = false, timer = 0;
  const get = (n) => { try { return store.getItem(n); } catch { return null; } };
  const names = () => { try { return Array.from({ length: store.length }, (_, i) => store.key(i)).filter((n) => n?.startsWith(HELD)); } catch { return []; } };
  const readIt = async () => {
    const r = await fetchIt({ cache: 'no-store' });
    if (r.status === 404) {        // (nothing said yet; anything else that is not found is a visitor who is signed out, and never an empty file)
      const j = await r.json().catch(() => null); if (j?.error !== 'not made yet') throw new Error('are you still signed in?');
      return { file: null, version: 'none' };
    }
    if (!r.ok) throw new Error(String(r.status));
    return { file: JSON.parse(await r.text()), version: r.headers.get('X-Version') || '' };
  };
  const soon = (ms) => { clearTimeout(timer); timer = later(() => { timer = 0; K.save(); }, ms); };
  /** All that is known here: what the file held when last read, and what waits. */
  K.entries = () => joined(K.file, list, [...waiting.values()])[list];
  K.waits = () => waiting.size;
  K.open = async () => {
    for (const n of names()) {
      const v = get(n);
      if (v === SENT) { if (now() - parseInt(n.slice(HELD.length), 10) > 864e5) try { store.removeItem(n); } catch { /* left there */ } continue; }
      try { const e = JSON.parse(v); if (e?.id) waiting.set(n, e); } catch { /* not ours */ }
    }
    K.file = (await readIt()).file;
    if (waiting.size) soon(50);
  };
  K.add = (o) => {
    const e = entryOf(o, now()), n = `${HELD}${now()}-${rnd()}`;
    waiting.set(n, e);
    try { store.setItem(n, JSON.stringify(e)); } catch { /* no room: it waits in this page */ }
    tell('Saving…'); soon(150); return e;
  };
  K.save = async () => {
    if (busy || !waiting.size) return;
    busy = true;
    for (const n of [...waiting.keys()]) if (get(n) === SENT) waiting.delete(n);      // (another tab of this phone sent it)
    const mine = [...waiting].sort((a, b) => (a[0] < b[0] ? -1 : 1));
    try {
      K.file = !mine.length ? (await readIt()).file : await saveChanges({
        read: readIt, changes: mine.map(([, e]) => e), merge: (file, es) => joined(file, list, es),
        write: async (body, version) => {
          const r = await fetchIt({ method: 'PUT', headers: { 'Content-Type': 'application/json', 'X-If-Version': version }, body: JSON.stringify(body) });
          if (r.status === 412) return 'changed';
          if (!r.ok) throw new Error(r.status === 404 ? 'are you still signed in?' : String(r.status));
          return 'ok';
        },
      });
      for (const [n] of mine) { waiting.delete(n); try { store.setItem(n, SENT); } catch { try { store.removeItem(n); } catch { /* sent once more, and known by its id */ } } }
      tell('Saved.'); changed();
    } catch (e) {
      tell(/fetch|network|load failed/i.test(e.message) ? 'No signal. It is kept on this phone and sent later.' : `Not saved yet (${e.message}). It is kept on this phone and tried again.`, true);
      soon(8000);
    } finally { busy = false; }
    if (waiting.size && !timer) soon(150);
  };
  return K;
}

const num = (l, n) => Array.isArray(l) && l.length === n && l.every(Number.isFinite);
/** The two maps on trial (scan/tools/eyes_pair.py); null when it is not one. */
export function readTrial(j) {
  const f = (x) => (x && /^trial-[a-z0-9]{1,40}-[ab]\.bin$/.test(x.file) ? { file: x.file, n: Number(x.n) || 0, bytes: Number(x.bytes) || 0 } : null);
  const a = f(j?.a), b = f(j?.b);
  if (!a || !b || typeof j.id !== 'string' || !num(j.shift, 3)) return null;
  const places = (Array.isArray(j.places) ? j.places : []).filter((p) => p && typeof p.id === 'string' && num(p.at, 3) && Number.isFinite(p.az)).slice(0, 9)
    .map((p) => ({ id: p.id, at: [...p.at], az: p.az, ft: Number.isFinite(p.ft) ? Math.max(6, Math.min(60, p.ft)) : 14 }));
  return { id: j.id, say: String(j.say || ''), live: j.live !== false, a, b, shift: [...j.shift], places };
}

/** The buttons of a question, always the same and always in this order. */
export const ANSWERS = {
  floor: [['deck', 'Deck or boards'], ['paving', 'Patio or paving'], ['lawn', 'Lawn'], ['loose', 'Dirt, mulch, stones'], ['steps', 'Steps'], ['thing', 'No floor: a plant or object'], ['mixed', 'Part one, part another'], ['either', 'Deck or not: either is fair'], ['cant', "Can't tell"]],
  eave: [['here', 'Yes, here'], ['off', 'Yes, but off the line'], ['none', 'No roof edge here'], ['cant', "Can't tell"]],
};
/** The same question of a line the map shows today (docs/TWIN-TUNING.md 6.121). */
ANSWERS.line = ANSWERS.eave;
/** What an outlined tree is (6.125): the bench reads these as scan/tools/owner_pines.py TO has them, and `outline`, the button under every outline, as "the wrong thing". */
ANSWERS.pine = [['evergreen', 'Pine or other evergreen'], ['both', 'Evergreen and bare together'], ['bare', 'A bare tree'], ['ivy', 'Ivy or moss on a bare tree'], ['bush', 'A bush'], ['cant', "Can't tell"]];
/** A roof's edge is asked of a line on the photo, not of a floor's outline. */
const LINES = ['eave', 'line'];
/** What is asked, by kind, the word for what is drawn, and one line more under the question ('' none). `here` is on the line or inside its dashes: the bench reads it so (scan/tools/owner_eaves.py). */
export const ASKED = {
  floor: () => ({ q: 'What is the ground or floor in the outline?', mark: 'outline', more: '' }),
  eave: (a) => ({ q: 'Is there a roof edge (or gutter) along this line?', mark: 'line', more: `Inside the dashes (${Math.round(a.doubt)} in each way) still counts as here. Some of these lines may be wrong.` }),
  // (how far "off the line" reaches is said, or an edge 3 ft away would be called that: 6.121 (1). How far off differs from one end to the other; and that one or two may be wrong on purpose is told of all of them, and of none which: 6.121 (3))
  line: (a) => { const [lo, hi] = (a.doubts || [a.doubt]).map(Math.round).sort((p, q) => p - q), near = Math.max(2, Math.ceil(hi / 12)); return { q: 'Is there a roof edge (or gutter) along this line?', mark: 'line', more: `The dashes: how far off the tool may be (${hi > lo ? `${lo} to ${hi}` : lo} in each way). An edge inside them counts as here; up to ${near} ft away, as off the line; farther, as no edge. Some lines may be wrong, one or two perhaps on purpose.` }; },
  // (the outline goes round what stands at one distance; the photo shows what is behind it as well: a pine behind a bare tree is the mistake to be feared, 6.125 (5). The distance is the shown photo's own)
  pine: (a, p = a.photos?.[0]) => ({ q: 'What is the outlined tree?', mark: 'outline', more: `${Number.isFinite(p?.ft) ? `The tree meant is about ${Math.round(p.ft)} ft from the phone` : 'The nearest tree in it is meant'}. Green showing through from behind it does not count. A bush green all winter is an evergreen.` }),
};
const ring = (r, least = 2) => Array.isArray(r) && r.length >= least && r.every((q) => num(q, 2));
const okPhoto = (p, kind) => p && typeof p.walk === 'string' && /^key-\d{4}\.jpg$/.test(p.key) && (LINES.includes(kind) ? ring(p.line) && ring(p.band, 3) : Array.isArray(p.out) && p.out.length > 0 && p.out.every((r) => ring(r)) && (!p.near || (p.near.length > 0 && p.near.every((r) => ring(r)))));
const okPlace = (a) => (LINES.includes(a.kind) ? a.line && num(a.line.a, 3) && num(a.line.b, 3) && Number.isFinite(a.doubt) : a.kind === 'pine' ? Number.isInteger(a.crown) && typeof a.of === 'string' : Array.isArray(a.sq));
/** A lot's questions (scan/tools/eyes_ask.py, eyes_eaves.py, eyes_lines.py, eyes_pines.py), those that can be shown; [] when there are none. */
export function readAsks(j) {
  return (Array.isArray(j?.asks) ? j.asks : []).filter((a) => a && typeof a.id === 'string' && a.id && Object.hasOwn(ANSWERS, a.kind) && okPlace(a)).map((a) => ({ ...a, photos: (Array.isArray(a.photos) ? a.photos : [])
    .filter((p) => okPhoto(p, a.kind)), after: String(a.after || '') })).filter((a) => a.photos.length);
}
/** An answer with all that it takes to read it later: the next batch of questions, or a later laying of the walks, takes nothing from it. */
export const answerOf = (file, ask, say, note = '') => ({ ask: ask.id, run: file.run, kind: ask.kind, say, ...(note ? { note } : {}), ...(LINES.includes(ask.kind) ? { line: ask.line, doubt: ask.doubt, ft: ask.ft, of: ask.of, graph: ask.graph, ...(ask.kind === 'line' ? { cls: ask.cls, doubts: ask.doubts } : {}) } : ask.kind === 'pine' ? { crown: ask.crown, of: ask.of } : { sq: ask.sq, up: ask.up, cellM: file.cellM, graph: file.graph }),
  photos: ask.photos.map((p) => ({ walk: p.walk, key: p.key, cam: p.cam })) });
