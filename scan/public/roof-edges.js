/**
 * THE ROOF EDGES THE WALKS SAW, AS THEY ARE DRAWN (docs/TWIN-TUNING.md 6.87 (3) and (7); core session, 2026-12-28). The
 * file is roof-edges.json (scan/tools/eave_carry.py `live`): whole lines, each with its runs, a run measured by the
 * phone's distance, carried on by the photos, or a gap bridged between two that stand. The map (app.js) and the 3D view
 * (together-view.js) draw them with the same strokes, so the strokes are cut here, once, and the tests read them too.
 * LINES ONLY: nothing is dropped, joined or moved here, and what lies behind an edge is not told. Pure.
 */
export const FOOT = 0.3048;
const NEAR_M = 6 * FOOT;        // (6.87 (7): the ground within 6 ft of an end says how high the ground stands there)
const ok3 = (p) => Array.isArray(p) && p.length >= 3 && p.slice(0, 3).every(Number.isFinite);

/** A line whose walk nobody can place for certain: not laid with the others, and not known to stand well where it is by its photo ties to them either (`stands`, 6.87 (18)). One that does stand so is drawn and counted as the laid ones are. */
export const grey = (l) => l.laid === false && l.stands !== 'ties';

/** The file's lines that can be drawn: two ends and a run or more. No file, or an empty one: none. */
export function edgeLines(doc) {
  return (Array.isArray(doc?.lines) ? doc.lines : []).filter((l) => l && ok3(l.a) && ok3(l.b) && Array.isArray(l.runs) && l.runs.some((r) => r.to > r.from));
}
/** How long a line is on the map, in feet (its runs are told in whole feet from a, the last one as far as b). */
const longFt = (l) => Math.hypot(l.b[0] - l.a[0], l.b[1] - l.a[1], l.b[2] - l.a[2]) / FOOT;
/** The place so many feet along the line from a, never past b: numbers of any length, read the same way (ends of the map or of the 3D view). */
export function along(l, ft, a = l.a, b = l.b) {
  const t = Math.max(0, Math.min(1, ft / (longFt(l) || 1)));
  return a.map((v, i) => v + (b[i] - v) * t);
}

/**
 * A line cut into its strokes, in feet from a: a measured run one whole stroke; a carried one dashes, about `dash` ft
 * from one to the next, two thirds of it drawn; a bridged one dots about `dot` ft apart. A run too short for its
 * pattern has one stroke in its middle, so no run goes undrawn.
 */
export function strokes(l, dash = 3, dot = 1) {
  const out = [], runs = [];
  // (runs that touch and are of one kind, told apart by what lies past them, are one stretch here: no seam in a full line)
  for (const r of l.runs) { const z = runs[runs.length - 1]; if (z && z.cls === r.cls && z.to === r.from) z.to = r.to; else if (r.to > r.from) runs.push({ cls: r.cls, from: r.from, to: r.to }); }
  for (const r of runs) {
    const long = r.to - r.from;
    if (r.cls === 'depth') { out.push({ cls: r.cls, from: r.from, to: r.to }); continue; }
    const dots = r.cls === 'between', n = Math.max(1, Math.round(long / (dots ? dot : dash))), each = long / n;
    for (let i = 0; i < n; i++) {
      const mid = r.from + (i + 0.5) * each, half = dots ? 0 : each / 3;
      out.push({ cls: r.cls, from: mid - half, to: mid + half });
    }
  }
  return out;
}
/**
 * The lines in the order they are drawn, the weakest first, each cut by kind of run: two walks often saw one eave, their
 * lines lie an inch or two apart, and what is drawn last covers the rest. So a grey one (above) lies under, then what an
 * earlier update left, then a gap, the carried, and the measured on top.
 */
export function inOrder(lines) {
  const kind = { between: 0, carried: 1, depth: 2 }, out = [];
  for (const l of lines) for (const cls of new Set(l.runs.map((r) => r.cls))) out.push({ rank: (grey(l) ? 0 : l.earlier ? 1 : 2) * 3 + (kind[cls] ?? 0), l: { ...l, runs: l.runs.filter((r) => r.cls === cls) } });
  return out.sort((p, q) => p.rank - q.rank).map((x) => x.l);
}
/** Where another line stands beside this one at the same height: the middle of each such stretch, in feet from a (runs that touch are one stretch, so a line has one mark for it and not one for every change of stroke). */
export function besides(l) {
  const out = [];
  for (const r of l.runs) {
    if (!r.beside || !(r.to > r.from)) continue;
    const z = out[out.length - 1];
    if (z && z.with === r.beside && z.to === r.from) z.to = r.to; else out.push({ with: r.beside, from: r.from, to: r.to });
  }
  return out.map((r) => (r.from + r.to) / 2);
}

/** How a line is coloured: white, grey for a walk that was not laid and is not known to stand well as it is, half as strong for one kept from an earlier update. */
export const looks = (l) => ({ rgb: grey(l) ? [126, 136, 150] : [255, 255, 255], strong: l.earlier ? 0.5 : 1 });

/** The feet of each kind and by how many walks; of them, those drawn grey, those of walks not laid that stand by their ties, in dispute, and from an earlier update. */
export function edgeFeet(lines) {
  const c = { depth: 0, carried: 0, between: 0, lines: lines.length, walks: new Set(lines.map((l) => String(l.walk))).size, grey: 0, ties: 0, beside: 0, earlier: 0 };
  for (const l of lines) for (const r of l.runs) {
    const ft = Math.max(0, r.to - r.from);
    if (r.cls in c) c[r.cls] += ft;
    if (grey(l)) c.grey += ft; else if (l.laid === false) c.ties += ft;
    if (r.beside) c.beside += ft;
    if (l.earlier) c.earlier += ft;
  }
  return c;
}
/** The same in plain words, for under the picture. */
export function edgeSays(lines) {
  const c = edgeFeet(lines), ft = (v) => `${Math.round(v).toLocaleString('en-US')} ft`;
  return `Roof edges ${c.walks === 1 ? 'one walk' : `${c.walks} walks`} saw: ${ft(c.depth)} measured (full lines), ${ft(c.carried)} carried on by the photos (dashes), ${ft(c.between)} over a gap (dots).`
    + (c.ties ? ` ${ft(c.ties)} of it by walks not moved to fit the others, whose photos show they stand well where they are.` : '')
    + (c.grey ? ` ${ft(c.grey)} of it by walks not laid yet (grey).` : '')
    + (c.beside ? ` Along ${ft(c.beside)} another line stands beside at the same height (red mark): both are kept.` : '')
    + (c.earlier ? ` ${ft(c.earlier)} kept from an earlier update (half as strong).` : '');
}

/**
 * HOW HIGH AN END STANDS IN THE 3D VIEW. That page's points stand on the walks' own ground (surfaces.py write_cloud), not
 * on the lidar's metres, so an end's own z would hang the line off the house. It stands at `over`, its height over the
 * walks' ground, plus the middle height of the ground points (used 1) within 6 ft of it; with none so near, at the
 * nearest one's. T: the parsed file (together-file.js). -> one [height at a, height at b] a line, metres as the page has
 * them. An end whose `over` is not known takes the other's by the line's own rise; neither known: null, not drawn there.
 */
export function edgeHeights(T, lines) {
  const ends = [], [me, mn] = T.hdr.middle, key = (i, j) => i * 100003 + j, cells = new Map();
  lines.forEach((l) => [l.a, l.b].forEach((p) => {
    const E = { x: p[0] - me, y: p[1] - mn, near: [], best: Infinity, at: 0 };
    ends.push(E);
    const i = Math.floor(E.x / NEAR_M), j = Math.floor(E.y / NEAR_M);
    for (let q = i - 1; q <= i + 1; q++) for (let r = j - 1; r <= j + 1; r++) { const k = key(q, r); if (!cells.has(k)) cells.set(k, []); cells.get(k).push(E); }
  }));
  const each = (f) => { for (let k = 0; k < T.used.length; k++) if (T.used[k] === 1) f(T.pos[k * 3] / 100, T.pos[k * 3 + 1] / 100, T.pos[k * 3 + 2] / 100); };
  // one reading of the points for all the ends (there are millions), each point asked only of the ends it can be near to
  each((x, y, h) => { const c = cells.get(key(Math.floor(x / NEAR_M), Math.floor(y / NEAR_M))); if (c) for (const E of c) if (Math.hypot(x - E.x, y - E.y) <= NEAR_M) E.near.push(h); });
  const far = ends.filter((E) => !E.near.length);
  if (far.length) each((x, y, h) => { for (const E of far) { const d = Math.hypot(x - E.x, y - E.y); if (d < E.best) { E.best = d; E.at = h; } } });
  const mid = (v) => { v.sort((p, q) => p - q); const m = v.length >> 1; return v.length % 2 ? v[m] : (v[m - 1] + v[m]) / 2; };
  const ground = ends.map((E) => (E.near.length ? mid(E.near) : Number.isFinite(E.best) ? E.at : 0));
  return lines.map((l, i) => {
    const h = [0, 1].map((q) => { const o = l.over?.[q]; return Number.isFinite(o) ? o + ground[i * 2 + q] : null; });
    if (h[0] == null && h[1] == null) return null;
    if (h[0] == null) h[0] = h[1] + l.a[2] - l.b[2];
    if (h[1] == null) h[1] = h[0] + l.b[2] - l.a[2];
    return h;
  });
}
