/**
 * THE ROOF EDGES ON THE PHOTOS, THE PURE PARTS (core session, 2026-12-28; edges.html, edges-view.js; tested by
 * scan/test/edges-page.test.js): the kinds of line, reading a tool's file, which line a tap is on, and how the owner's
 * own edges are put into the file kept beside the walk without anything already in it being lost.
 *
 * A TOOL'S FILE, edgelook-<tool>.json beside the walk (docs/TWIN-TUNING.md 6.82, 6.84, 6.85, 6.88), private like the photos:
 *   { v:1, tool, walk, run, made, say, photos:[ { key, t, why, shapes:[ { kind, pts:[[u,v],...], ft, photos, say } ] } ] }
 *   u, v: 0-1 of the kept photo upright as shown, u to the right, v down. A long edge comes in pieces (of 4 ft, by
 *   edges.py), so pieces are what is counted. A piece drawn in a photo that does not itself hold it has "no piece of it"
 *   in its say (AWAY): it is where the other photos put it, and is drawn thinner.
 * THE OWNER'S, owner-edges.json: { v:1, frame:"photo 0-1", at, photos:{ <key>:[ { id, at, pts:[[u,v],...] } ] } }
 */

/** The kinds, in the order the legend shows them. found: a thing the tool found (not a piece it threw away, nor a guide). aside: found, and not told as a roof's edge. */
export const KINDS = {
  placed: { name: 'Sure', long: 'A roof edge it is sure of', col: '#2bff3a', w: 4, dash: null, on: true, found: true },
  alone: { name: 'Not proved', long: 'An edge it saw well, but nothing else backs it up', col: '#ffee00', w: 3.5, dash: null, on: true, found: true },
  height: { name: 'Height only', long: 'An edge whose height it knows, but not how far out it is', col: '#00e5ff', w: 3.5, dash: [11, 6], on: true, found: true },
  cable: { name: 'Cable?', aside: true, long: 'Perhaps a cable, not a roof', col: '#c79bff', w: 3.5, dash: [4, 6], on: true, found: true },
  other: { name: 'Not used', aside: true, long: "A line it saw and did not use as this roof's edge", col: '#ff7a59', w: 3, dash: [5, 5], on: true, found: true },
  mine: { name: 'Yours', long: 'An edge you drew', col: '#ff3fb4', w: 4, dash: null, on: true, found: false },
  faint: { name: 'Loose bits', long: 'A bit of line in this photo that nothing was made of', col: '#ffffff', w: 1.8, dash: null, on: false, found: false },
  wall: { name: 'Wall', long: 'The outline of the wall it searched', col: '#7db0ff', w: 1.8, dash: [3, 4], on: false, found: false },
  lidar: { name: 'Lidar', long: "The lidar's roof edge, for comparison only", col: '#ffa726', w: 1.8, dash: null, on: false, found: false },
};
/** The same kinds in the words of the tools that find upright things (trunk_blind.py, by the phone's depth; trunk_stripes.py, by the photos alone; docs/TWIN-TUNING.md 6.83, 6.86): the colours are the same, what they say is not. */
const UPRIGHT = {
  placed: { name: 'Found again', long: 'Something upright that another walk shows too' },
  alone: { name: 'Not proved', long: 'Something upright that no other walk bears out: none came near enough, or they do not show it' },
  other: { name: 'Not counted', long: "Something upright that is not counted: another walk looks past it, or the photos' labels call it part of a building, a fence or a deck" },
};
/** What some kinds mean where another tool drew them (its file's `tool`), and those it has none of (null): the finder of eaves' undersides asks no wall (scan/tools/eave_look.py), nor does the one that carries its edges on (`carry`, docs/TWIN-TUNING.md 6.85), nor the one that looks for the edges it missed (`missed`, 6.88). asides: how lines set aside are counted in words. */
const OTHERWISE = { trunks: UPRIGHT, undersides: {
  alone: { name: 'Not counted', long: 'A roof edge it saw and did not count' },
  height: { name: 'Nothing hangs', aside: true, long: "The building ends here, but nothing was seen hanging out over the wall: a wall's top, or an eave whose underside gave the phone no distance" },
  other: { long: "An edge it saw and did not take as a roof's edge" },
  faint: { name: 'No edge', long: 'Where the building ends and no edge could be told, or a bit of edge that no line was made of', bits: ['place where no edge was made out', 'places where no edge was made out'] },
  cable: null, wall: null, lidar: null,
}, carry: {
  placed: { name: 'Measured', long: 'A roof edge the phone measured' },
  alone: { name: 'Carried on', long: 'The same edge carried on past what was measured, by where the building ends in the photos' },
  height: { name: 'Not measured', long: 'An edge two walks saw, each by where the building ends in its photos; no distance was used for it' },
  cable: { name: 'Bridged', aside: false, long: 'A foot or two of a carried edge where no photo could tell' },
  other: { name: 'Stops', long: 'Where an edge that was carried on stopped', asides: ['place where an edge stops', 'places where an edge stops'] },
  faint: { name: "Deck's foot", long: 'Where the building ends at a deck or a pergola, not at a roof', bits: ["place at a deck's foot", "places at a deck's foot"] },
  wall: null, lidar: null,
}, missed: {
  placed: { name: 'Measured', long: 'A roof edge the phone measured' },
  alone: { name: 'Carried on', long: 'The same edge carried on past what was measured, by where the building ends in the photos' },
  height: { name: 'Two walks', long: 'An edge two walks saw, each by where the building ends in its photos; no distance was used for it' },
  cable: { name: 'One walk', aside: false, long: 'An edge only one walk saw, by where the building ends in its photos and by its own distances (on trial, not on the map)' },
  other: { name: 'Corners', long: 'Where an edge that was carried on meets another at a corner', asides: ['corner where an edge stops', 'corners where an edge stops'] },
  faint: { name: 'Past a corner', on: true, long: 'What had been carried on past a corner. It is kept, and not counted', bits: ['piece past a corner', 'pieces past a corner'] },
  wall: null, lidar: null,
} };
export const kindsOf = (tool) => !OTHERWISE[tool] ? KINDS : Object.fromEntries(Object.entries(KINDS).filter(([k]) => OTHERWISE[tool]?.[k] !== null).map(([k, K]) => [k, { ...K, ...OTHERWISE[tool]?.[k] }]));
/** The kinds a tool wants shown or hidden at first where the others do not (its `on` in OTHERWISE); {} for a tool with none. */
export const ownOn = (tool) => Object.fromEntries(Object.entries(OTHERWISE[tool] || {}).filter(([, K]) => K && 'on' in K).map(([k, K]) => [k, K.on]));
const AWAY = /no piece of it/;

const okPts = (pts) => (Array.isArray(pts) ? pts.filter((p) => Array.isArray(p) && Number.isFinite(p[0]) && Number.isFinite(p[1])).map((p) => [p[0], p[1]]) : []);

/** A tool's file read with care: what is not a photo or a line is left out, and a kind not known is shown as another thing's. */
export function readLook(j) {
  if (!j || !Array.isArray(j.photos)) return null;
  const photos = j.photos.filter((p) => p && typeof p.key === 'string' && p.key).map((p) => ({
    key: p.key, t: Number.isFinite(p.t) ? p.t : null, why: String(p.why || ''),
    shapes: (Array.isArray(p.shapes) ? p.shapes : []).map((s) => ({
      kind: Object.hasOwn(KINDS, s?.kind) && s.kind !== 'mine' ? s.kind : 'other', pts: okPts(s?.pts),
      ft: Number.isFinite(s?.ft) ? s.ft : null, photos: Number.isFinite(s?.photos) ? s.photos : null, say: String(s?.say || ''), away: AWAY.test(s?.say),
    })).filter((s) => s.pts.length > 1).map((s) => {
      // a wall's outline goes all the way round
      const a = s.pts[0], b = s.pts[s.pts.length - 1];
      if (s.kind === 'wall' && s.pts.length > 2 && (a[0] !== b[0] || a[1] !== b[1])) s.pts.push([...a]);
      return s;
    }),
  }));
  return { tool: String(j.tool || ''), run: String(j.run || ''), made: String(j.made || ''), say: String(j.say || ''), photos };
}

const n_ = (n, one, many = `${one}s`) => `${n} ${n === 1 ? one : many}`;
/** What the photo's line of words says before anything is tapped. on: the kinds switched on. none: this photo itself gave no roof edge. tool: the tool's name, or the kinds as it means them. */
export function sayOf(photo, on, tool = '') {
  if (tool === 'trunks') return uprightSay(photo, on);
  const K = typeof tool === 'string' ? kindsOf(tool) : tool;
  const found = photo.shapes.filter((s) => KINDS[s.kind].found), faint = photo.shapes.filter((s) => s.kind === 'faint').length;
  if (!found.length) return { none: true, head: 'Nothing found here.', text: faint ? `${n_(faint, ...(K.faint.bits || ['bit of line that nothing was made of', 'bits of line that nothing was made of']))}${on.faint ? '' : ` ("${K.faint.name}" shows ${K.faint.bits && faint === 1 ? 'it' : 'them'})`}.` : '' };
  const roof = found.filter((s) => !(K[s.kind] || KINDS[s.kind]).aside), here = roof.filter((s) => !s.away), away = roof.length - here.length;
  const aside = found.length - roof.length, hid = found.filter((s) => !on[s.kind]).length, sure = here.filter((s) => s.kind === 'placed').length, rest = here.length - sure;
  const head = !roof.length ? 'No roof edge found here.' : !here.length ? 'The tool saw no roof edge in this photo.'
    : sure ? `Sure roof edge here, in ${n_(sure, 'piece')}${rest ? `, and ${n_(rest, 'piece')} not sure` : ''}.` : `Roof edge seen here in ${n_(here.length, 'piece')}, none sure.`;
  return { none: !here.length, head, text: [
    away ? `${n_(away, here.length ? 'more piece' : 'piece')} that other photos show ${away === 1 ? 'is' : 'are'} drawn thinner, where ${away === 1 ? 'it' : 'they'} should be.` : '',
    aside ? (K.other.asides ? `${n_(aside, ...K.other.asides)}.` : `${n_(aside, 'line')} seen and not used.`) : '', hid ? `${hid} hidden: switch on below.` : 'Tap a line to read about it.'].filter(Boolean).join(' ') };
}
function uprightSay(photo, on) {
  const all = photo.shapes.filter((s) => KINDS[s.kind].found), here = all.filter((s) => !s.away), away = all.length - here.length, two = here.filter((s) => s.kind === 'placed').length;
  if (!all.length) return { none: true, head: 'Nothing found here.', text: '' };
  const hid = all.filter((s) => !on[s.kind]).length;
  return { none: !here.length, head: here.length ? `${n_(here.length, 'upright thing')} found here${two ? `, ${two} by another walk too` : ''}.` : 'This photo itself shows none.',
    text: [away ? `${away} that other photos show ${away === 1 ? 'is' : 'are'} drawn thinner.` : '', hid ? `${hid} hidden: switch on below.` : 'Tap a box to read about it.'].filter(Boolean).join(' ') };
}
/** Which walls a photo shows, in words: the first, and the others kept back. */
export function whyOf(why) {
  const [first = '', ...more] = String(why || '').split('; ').filter(Boolean).map((v) => `${v[0].toUpperCase()}${v.slice(1)}`);
  return { first, more };
}

/** One line in words, for a tap on it. */
export function lineSay(s, tool = '') {
  const kinds = typeof tool === 'string' ? kindsOf(tool) : tool;
  const K = kinds[s.kind] || KINDS[s.kind], own = (s.say || '').split(/;\s*/).map((v) => v.replace(/\s*\.?\s*$/, '')).filter((v) => v && !AWAY.test(v)).join('; ');
  const bits = [own && own.toLowerCase() !== K.long.toLowerCase() ? own : '', s.ft != null ? `about ${s.ft < 10 ? Math.round(s.ft * 10) / 10 : Math.round(s.ft)} ft from the camera` : '',
    s.photos != null && !/\bphotos? (agree|show)/.test(own) ? `${n_(s.photos, 'photo shows', 'photos agree on')} it` : '',
    s.away || AWAY.test(s.say) ? 'this photo does not show it: it is drawn where the other photos put it' : ''];
  return { head: K.long, text: bits.filter(Boolean).map((v) => `${v[0].toUpperCase()}${v.slice(1)}.`).join(' ') };
}

const segDist = (p, a, b) => {
  const dx = b[0] - a[0], dy = b[1] - a[1], q = dx * dx + dy * dy;
  const k = q ? Math.max(0, Math.min(1, ((p[0] - a[0]) * dx + (p[1] - a[1]) * dy) / q)) : 0;
  return Math.hypot(p[0] - a[0] - k * dx, p[1] - a[1] - k * dy);
};
/** The lines within reach of a tap, nearest first. at, reach and toPx's answers in screen pixels. -> [index into shapes] */
export function near(shapes, at, reach, toPx) {
  const out = [];
  shapes.forEach((s, i) => {
    const q = s.pts.map(toPx); let d = Infinity;
    for (let k = 1; k < q.length; k++) d = Math.min(d, segDist(at, q[k - 1], q[k]));
    if (d <= reach) out.push([d, i]);
  });
  return out.sort((a, b) => a[0] - b[0]).map(([, i]) => i);
}

/* THE OWNER'S EDGES ARE KEPT AS CHANGES, NOT AS A LIST (never lost to a stale write): each edge drawn or taken away is
   one change; to save, the file is read as it is NOW, the changes are put into it, and it is written only if nobody
   wrote it in between. So a page left open since yesterday, or a second phone, takes nothing away. */
export const FRAME = 'photo 0-1';
const same = (e, id) => (e?.id ? e.id === id : `p${JSON.stringify(e?.pts)}` === id);
export const idOf = (e) => e.id || `p${JSON.stringify(e.pts)}`;
/** The file with the changes put into it; what is there and not named by a change stays, whatever else it holds.
 *  changes: { do: 'add', key, edge } or { do: 'take', key, id }. */
export function merged(file, changes, at) {
  const had = file && typeof file === 'object' && !Array.isArray(file) ? file : {};
  const photos = {};
  for (const [k, l] of Object.entries(had.photos && typeof had.photos === 'object' ? had.photos : {})) photos[k] = Array.isArray(l) ? [...l] : l;
  for (const c of changes) {
    const l = Array.isArray(photos[c.key]) ? photos[c.key] : [];
    if (c.do === 'add') { if (!l.some((e) => same(e, idOf(c.edge)))) l.push(c.edge); photos[c.key] = l; }
    else if (c.do === 'take') { photos[c.key] = l.filter((e) => !same(e, c.id)); if (!photos[c.key].length) delete photos[c.key]; }
  }
  return { ...had, v: 1, frame: FRAME, at, photos };
}
/** The owner's edges on one photo, those that can be drawn. */
export const mineOf = (file, key) => (Array.isArray(file?.photos?.[key]) ? file.photos[key] : []).filter((e) => okPts(e?.pts).length > 1);
export const countOf = (file) => Object.values(file?.photos || {}).reduce((n, l) => n + (Array.isArray(l) ? l.length : 0), 0);

/**
 * Save the changes: read, merge, write, and again from the reading when another write came between. read() -> { file, version }
 * (file null when there is none); write(body, version) -> 'ok' or 'changed', and throws on anything else. -> the file as saved.
 * merge: how the changes are put into the file (the owner's edges here; eyes-tools.js has its own).
 */
export async function saveChanges({ read, write, changes, now = () => new Date().toISOString(), tries = 6, merge = merged }) {
  for (let t = 0; t < tries; t++) {
    const { file, version } = await read();
    const body = merge(file, changes, now());
    if (await write(body, version) === 'ok') return body;
  }
  throw new Error('another page keeps writing');
}
