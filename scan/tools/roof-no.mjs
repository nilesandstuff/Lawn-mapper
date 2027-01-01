/**
 * A ROOF EDGE THE OWNER SAYS IS NOT THERE STOPS BEING DRAWN (core session, 2027-01-01; docs/TWIN-TUNING.md 6.121 (4)).
 *
 *   node scan/tools/roof-no.mjs told <roof-edges.json> <a lot's folder: lines.json, lines-said.json>..      how many feet would go, by either word; nothing is written
 *
 * The map's update asks for it with EDGES_NO (.github/workflows/scan-after-walk.yml; surfaces-keep.mjs --edges-no), which is `no`: then no command of this runs.
 *   said       what the owner said "no roof edge here" of, and what hung on it
 *   measured   that, and every foot carried on or bridged, on the lines nobody was asked about too
 * By either word the feet the owner said "yes, here" of stay, unless a "no" was said of those very feet. But with a "here" on a line put wrong on purpose every yes of the batch counts for nothing ((4) 6), and keeps nothing.
 * ONLY WHAT IS DRAWN LOSES ANYTHING: the home of the lines (roof-edges/<map>.json) keeps them whole, so the word `no`, or the owner's Undo on the page, brings them back.
 * Found again by PLACE, since every update makes its lines anew: facing alike, within 18 in out and 12 high of what was asked. NO LIDAR IS READ.
 */
import { readFileSync } from 'node:fs';
import { join } from 'node:path';
import { latest } from '../public/eyes-tools.js';
import { grey } from '../public/roof-edges.js';

const FT = 0.3048, IN = FT / 12, OUT = 18 * IN, HIGH = 12 * IN;
export const WORDS = ['no', 'said', 'measured'];

/**
 * What the owner last said of each place asked about on THIS map. lots: [{ asked: lines.json, said: lines-said.json }], null what is not there. walks: this map's, by its lines and tonight's pool. The two lots lie apart and share no walk,
 * so a lot is this map's when one of the walks that had a line there, or was asked about, is one of this map's. NOT place by place: a walk may have no line left, and the owner's word is of the place.
 * One put wrong on purpose says nothing of a line; a "here" on one, on either lot, leaves no yes standing. -> { A, mine: the lots that are this map's }
 */
export function answersOf(lots, walks) {
  const W = new Set([...walks].map(String)), said = lots.map((f) => [...latest(f?.said?.answers, (e) => e.ask).values()].filter((e) => e.kind === 'line' && e.line)), fooled = said.flat().some((e) => e.cls === 'planted' && e.say === 'here');
  const mine = lots.map((f, i) => [...(f?.asked?.walks || []), ...said[i].map((e) => String(e.of).split(':')[0])].some((w) => W.has(String(w))));
  return { A: said.flatMap((v, i) => (mine[i] ? v : [])).filter((e) => e.cls !== 'planted' && !(fooled && e.say === 'here')), mine: lots.filter((_, i) => mine[i]) };
}

/** The feet of a line (from a) that lie where that question was asked. */
function feetAt(l, e) {
  const { a, b, n } = e.line, long = Math.hypot(b[0] - a[0], b[1] - a[1]) || 1, d = [(b[0] - a[0]) / long, (b[1] - a[1]) / long];
  if (l.out[0] * n[0] + l.out[1] * n[1] < 0.5) return [];
  const L = Math.hypot(...l.b.map((v, i) => v - l.a[i])), out = [];
  for (let u = 0, end = Math.max(...l.runs.map((r) => r.to)); u < end; u++) {
    const p = l.a.map((v, i) => v + ((l.b[i] - v) / L) * (u + 0.5) * FT), x = p[0] - a[0], y = p[1] - a[1], t = x * d[0] + y * d[1];
    if (t >= 0 && t <= long && Math.abs(x * n[0] + y * n[1]) <= OUT && Math.abs(p[2] - (a[2] + ((b[2] - a[2]) * t) / long)) <= HIGH) out.push(u);
  }
  return out;
}

/** -> { doc, ft: { depth, carried, between }, lines }: the file less what goes, how many feet of each kind went, and from how many lines. What is handed in is not written. Pure. */
export function struck(doc, answers, word = 'said') {
  const ft = { depth: 0, carried: 0, between: 0 }, lines = []; let touched = 0;
  for (const l of doc.lines) {
    const cls = []; for (const r of l.runs) for (let u = r.from; u < r.to; u++) cls[u] = r.cls;
    const is = (u) => cls[u] !== undefined, go = new Set(), here = new Set(), stretch = (u, same) => { let a = u, b = u; while (is(a - 1) && same(a - 1)) a--; while (is(b + 1) && same(b + 1)) b++; return [a, b]; }, feet = (a, b) => Array.from({ length: b - a + 1 }, (_, i) => a + i);
    // (a yes keeps its feet, whatever they hang on: the owner saw the edge there. Only a "no" of those very feet takes them)
    for (const e of answers) if (e.say === 'here') feetAt(l, e).filter(is).forEach((u) => here.add(u));
    const also = (u) => { if (here.has(u) || go.has(u)) return false; go.add(u); return true; };
    for (const e of answers) {
      const F = e.say === 'none' ? feetAt(l, e).filter(is) : []; F.forEach((u) => go.add(u));
      // (a measured stretch is one straight piece of depth: it was asked about, half of what was asked lies on it, and it goes whole. Of a place carried on, only the feet the owner was shown)
      if (e.cls === 'depth') for (const u of F) if (cls[u] === 'depth') { const [a, b] = stretch(u, (q) => cls[q] === 'depth'); if (2 * F.filter((q) => q >= a && q <= b).length >= (e.ft || F.length)) feet(a, b).forEach(also); }
    }
    if (word === 'measured') cls.forEach((c, u) => { if (c !== 'depth') also(u); });
    if (!go.size) { lines.push(l); continue; }
    if (word !== 'measured') {
      // a bridge that has lost one of its two ends goes; then what hangs on no measured foot, where it did before
      for (let more = true; more;) { more = false; cls.forEach((c, u) => { if (c === 'between' && !go.has(u) && (go.has(u - 1) || go.has(u + 1)) && also(u)) more = true; }); }
      const on = (F) => F.some((u) => cls[u] === 'depth');
      cls.forEach((_, u) => { if (go.has(u)) return; const now = feet(...stretch(u, (q) => !go.has(q))); if (!on(now) && on(feet(...stretch(u, () => true)))) now.forEach(also); });
    }
    touched++; for (const u of go) ft[cls[u]]++;
    const runs = l.runs.flatMap((r) => { const out = []; for (let u = r.from; u < r.to; u++) if (!go.has(u)) { const z = out[out.length - 1]; if (z && z.to === u) z.to = u + 1; else out.push({ ...r, from: u, to: u + 1 }); } return out; });
    if (runs.length) lines.push({ ...l, runs });
  }
  return { doc: touched ? { ...doc, lines } : doc, ft, lines: touched };
}

const walksOf = (doc) => new Set(doc.lines.map((l) => String(l.walk)));
const sum = (r) => r.ft.depth + r.ft.carried + r.ft.between;
/** What goes to the pages of a map's lines; the home is not asked. lots: of both (answersOf); pool: the walks the map is made of tonight, for one of them may have no line */
export function shown(doc, lots, word, say = console.log, pool = []) {
  const { A, mine } = answersOf(lots, [...walksOf(doc), ...pool]), no = A.filter((e) => e.say === 'none'), lost = no.filter((e) => !doc.lines.some((l) => feetAt(l, e).some((u) => l.runs.some((q) => u >= q.from && u < q.to)))).length, r = struck(doc, A, word);
  // (of the lines nobody was asked about, by what the questions' file says: those of the walk kept unread, grey, of an earlier update, of a walk that came since)
  const open = mine.some((f) => f.asked?.open) && new Set(mine.flatMap((f) => f.asked?.open || []).map(String)), dumb = word === 'measured' && open ? sum(struck({ ...doc, lines: doc.lines.filter((l) => !open.has(String(l.walk)) || l.earlier || grey(l)) }, A, word)) : 0;
  say(`What the owner said of the roof edges (docs/TWIN-TUNING.md 6.121, ${word}): ${no.length} ${no.length === 1 ? 'place' : 'places'} with no roof edge${lost ? ` (at ${lost} of them no line lies now)` : ''}; not drawn: ${r.ft.depth} ft measured, ${r.ft.carried} carried on, ${r.ft.between} over a gap, of ${r.lines} lines${dumb ? `; ${dumb} ft of it on lines nobody was asked about` : ''}. They stay in the map's own home.${mine.length ? '' : ' (No question was asked of this map.)'}`);
  return r.doc;
}

if (process.argv[1]?.endsWith('roof-no.mjs')) {
  const [cmd, edges, ...dirs] = process.argv.slice(2), J = (f) => { try { return JSON.parse(readFileSync(f, 'utf8')); } catch { return null; } };
  const doc = J(edges); if (cmd !== 'told' || !Array.isArray(doc?.lines)) { console.log("roof-no: told <roof-edges.json> <a lot's folder>.."); process.exit(1); }
  for (const w of WORDS.slice(1)) shown(doc, dirs.map((d) => ({ asked: J(join(d, 'lines.json')), said: J(join(d, 'lines-said.json')) })), w, (s) => console.log(`  IF IT WERE TURNED ON. ${s}`));
}
