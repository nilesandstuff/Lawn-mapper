/**
 * THE MAP'S REFERENCE MADE FROM WALKS LAID ON ONE ANOTHER (core session, 2026-12-23; docs/TWIN-TUNING.md 6.24). The reference the
 * phone fixes itself to was built a walk at a time, each matched by stretches to the shape so far (reference-build.mjs), and
 * against the video twin it stands bent by about 8 in, which every walk matched to it takes on. Where walk_graph.py has laid
 * all the walks of a map on one another by their own photos and shapes, the same points at THOSE places are a straighter one. The
 * points, the counting of who vouches for which and the file are reference-build.mjs's and refkeep.js's: only the places differ.
 *
 *   node scan/tools/reference-laid.mjs try <out folder> <walk dir>...   each walk left out in turn: a reference of the others, and the walk
 *                                      matched to it a stretch at a time as the map's update does; graph-<walk>.json, for the twin to judge
 *   node scan/tools/reference-laid.mjs make <out file> <walk dir>...    the reference, to a file, and beside it <out file>.json: the map, the walks
 *                                      and a sum of where they stand. A walk its walker kept out of the reference, or marked testing only, is left out
 *   node scan/tools/reference-laid.mjs send <out file>                  that one kept as the map's: what only the one before it saw is filled in, that one
 *                                      a backup (refs/backup/). Nothing when the map's is already made from the same walks where they stand
 *
 * Each walk dir as the phone sent it (not moved), with the graph's onref.json. Counts and inches only. S4 makes it where the walks are laid
 * (lay-walks.sh) and sends it when the maps are kept, so that the phone and its maps change together. THE WAY BACK: the last reference with
 * no laid walk in it is kept once, refs/backup/before-laid-<map>.bin (scan-deploy's reference task, "<walk>:restore:nolaid").
 * WHAT THE LAYING LEFT WHERE IT WAS GIVES THE REFERENCE NOTHING (2026-12-25; docs/TWIN-TUNING.md 6.70; with the word join of walk_graph.py, off with it): of a walk laid in one part only the whole went in, on a
 * made-up lot 48,235 points in 155,573 standing 23 in out. surfaces.py and ground-fix.mjs set such a stretch apart already (its windows' sd is null).
 */
import { createHash } from 'node:crypto';
import { existsSync, mkdirSync, readFileSync, writeFileSync } from 'node:fs';
import { join } from 'node:path';
import { heldIn } from '../lib/snow.js';
import { decodeRef, encodeRef, hitsOf, place, shapeFix } from '../lib/walkref.js';
import { AS_IS, compose, countsOf, FOOT_M, invert, keepPlan, MAX_GROUND, MAX_STAND, mergeCounted, placeOnShape } from '../lib/refkeep.js';
import { twinPoints } from './reference-build.mjs';
import { nearestOf, trackRecs } from './twin-onref.mjs';
import { BUCKET, readObject, writeObject } from './twin-r2.mjs';

const readJson = (d, n) => { try { return JSON.parse(readFileSync(join(d, n), 'utf8')); } catch { return null; } };
// walks whose walker ticked "keep this walk out of the map's reference" before the page kept that word to the end of the walk (2026-12-23)
const HELD_OUT = ['1795720228639'];
/** The word join, on or off, as walk_graph.py's joining() has it. The switch is that file's own line, read here, so that turning it there turns both */
export const joining = (env = process.env) => { const has = (k) => (env[k] || '').split(/[, ]+/).includes('join'); return !has('TUNE_OLD') && (has('TUNE_NEW') || /^JOIN\b[^=\n]*= True\b/m.test(readFileSync(new URL('./walk_graph.py', import.meta.url), 'utf8'))); };
const footOf = (e, n, y) => [e, n, y].map((v) => Math.floor(v / 0.3048));
const num = (v) => v.toLocaleString('en-US'), med = (a) => { const s = [...a].sort((x, y) => x - y); return s.length ? s[s.length >> 1] : NaN; };

/** A walk read for this: its points and corners in its own frame, and the same points where its onref.json (or `other`, one of the same shape) puts them (a height a point too). */
export function laidWalk(dir, other = null) {
  const meta = readJson(dir, 'meta.json') || {}, live = readJson(dir, 'live.json') || {}, o = other?.windows ? other : readJson(dir, 'onref.json');      // (dirs.map(laidWalk) hands a number there)
  if (!o?.windows?.length) throw new Error(`${dir}: no onref.json`);
  // (the walk's start left out where a cut is kept beside it, as plants.py, surfaces.py and reference-build.mjs do)
  const cutS = Math.max(0, ...['start.json', 'view.json'].map((f) => Number(readJson(dir, f)?.startCutS) || 0)), cut = cutS ? trackRecs(dir).reduce((m, r) => (r[0] <= cutS && r[1] > m ? r[1] : m), 0) : 0;
  const raw = twinPoints(dir), after = (p) => (p[3] || 0) >= cut, pts = { stand: raw.stand.filter(after), ground: raw.ground.filter(after) }, at = nearestOf(o.windows, null), g = keepPlan(live.marks || [], []).g, left = new Set(g?.left || []);
  const apart = o.by === 'the walks together' && (joining() || (process.env.TUNE_NEW || '').split(/[, ]+/).includes('secondlook')); let left0 = 0;      // (secondlook writes such stretches too, walk_graph.py by_vote)
  const put = (list) => { const out = []; for (const p of list) { const T = at(p[3] || 0); if (!T) continue; if (apart && T.loose) { left0++; continue; } const [e, n] = place(T, p[0], p[1]); out.push(e, n, p[2] * (T.s ?? 1) + (T.up ?? 0)); } return Float32Array.from(out); };
  // (A STRETCH THE OTHER WALKS SAY NO TO, apart.mjs, 2026-12-29, docs/TWIN-TUNING.md 6.94: it has no place above, and gives nothing. Where it stood, a foot at a time: the reference before this one may have it, `send`)
  const gone = o.windows.some((w) => w.apart === true) ? nearestOf(o.windows.map(({ none, ...w }) => (w.apart ? w : { ...w, none })), null) : null, stood = new Set(); let n = 0;
  if (gone) for (const l of [pts.stand, pts.ground]) for (const p of l) { const T = at(p[3] || 0) ? null : gone(p[3] || 0); if (T) { n++; stood.add(footOf(...place(T, p[0], p[1]), p[2] * (T.s ?? 1) + (T.up ?? 0)).join()); } }
  return { ...(gone ? { apart: { n, stood } } : {}), dir, id: String(meta.walk || dir.replace(/^.*-/, '')), map: meta.map || null, at: Number(meta.walk) || 0, by: o.by, held: !!(live.heldOut || live.recordOnly) || HELD_OUT.includes(String(meta.walk)), size: med(o.windows.filter((w) => !w.apart).map((w) => w.M.s ?? 1)),
    pts, marks: g?.ok ? (live.marks || []).filter((m) => !left.has(m.id)) : [], laid: { stand: put(pts.stand), ground: put(pts.ground) }, unlaid: left0 };
}

/** The reference of these walks where they lie, every point counted (refkeep.js mergeCounted), on the map as it is. */
export function refOfLaid(walks) {
  let ref = null;
  // (the oldest first: each later one is the newer witness of what is gone)
  for (const w of [...walks].sort((a, b) => a.at - b.at)) ref = mergeCounted(ref, { stand: w.laid.stand, ground: w.laid.ground, at: w.at }, { looked: true }).ref;
  let x = 0, y = 0, n = 0; for (const a of [ref.stand, ref.ground]) for (let i = 0; i + 2 < a.length; i += 3) { x += a[i]; y += a[i + 1]; n++; }
  const at = Math.max(...walks.map((w) => w.at)), size = med(walks.map((w) => w.size));
  return { ...ref, at, P: { theta: 0, tx: 0, ty: 0 }, seen: [{ theta: 0, tx: 0, ty: 0, w: 8 * walks.length, at }], pivot: [x / n, y / n], walks: walks.length, phone: size > 0.9 && size < 1.1 ? size : null };
}
/** What only the old reference saw, kept: the metre squares the new one has nothing in take the old one's points, where it had them on the
 *  map, its heights set on the new one's by the ground both have (none in common: nothing is taken). -> { ref, filled: points, squares, upM }
 *  stood: where a stretch lay that has no place now (laidWalk's apart), a foot at a time: the old one's points within a foot of it are not taken, for they are that stretch's own (6.94) */
export function filledFrom(ref, old, stood = null) {
  const none = { ref, filled: 0, squares: 0, upM: null }; if (!old?.stand?.length) return none;
  const P0 = { ...(old.P || AS_IS), s: 1 }, key = (e, n) => `${Math.floor(e / FOOT_M)},${Math.floor(n / FOOT_M)}`, have = new Set(), floor = new Map();
  for (const a of [ref.stand, ref.ground]) for (let i = 0; i + 2 < a.length; i += 3) have.add(key(a[i], a[i + 1]));
  for (let i = 0; i + 2 < ref.ground.length; i += 3) { const k = key(ref.ground[i], ref.ground[i + 1]); let l = floor.get(k); if (!l) floor.set(k, (l = [])); l.push(ref.ground[i + 2]); }
  // WHERE IT LIES ON THE NEW ONE, by what both saw and not by its own place on the map, which every walk the phone adds moves (only the points in
  // squares the new one has too: a match of all of it fails when little is shared)
  const both = (a) => { const o = []; for (let i = 0; i + 2 < a.length; i += 3) { const [e, n] = place(P0, a[i], a[i + 1]); if (have.has(key(e, n))) o.push([a[i], a[i + 1], a[i + 2]]); } return o; };
  const lay = shapeFix(ref, { stand: both(old.stand), ground: both(old.ground) }, { prior: { T: P0, searchM: 1.5, searchDeg: 3 }, step: 1, lead: 0, scale: 1, minStand: 100, gate: 0.2, standGate: 0.1, margin: 5 });
  if (!lay.ok) return { ...none, why: lay.why };
  const P = { ...lay.T, s: 1 };
  const put = (a) => { const o = new Float32Array(a.length); for (let i = 0; i + 2 < a.length; i += 3) { const [e, n] = place(P, a[i], a[i + 1]); o[i] = e; o[i + 1] = n; o[i + 2] = a[i + 2]; } return o; };
  const S = put(old.stand), G = put(old.ground), d = []; for (let i = 0; i + 2 < G.length; i += 3) { const l = floor.get(key(G[i], G[i + 1])); if (l) d.push(med(l) - G[i + 2]); }
  if (d.length < 200) return { ...none, why: 'too little ground in common' };
  const upM = med(d), H = hitsOf(old), squares = new Set();
  const by = (e, n, y) => { const f = footOf(e, n, y); for (let i = 0; i < 27; i++) if (stood.has([f[0] + (i % 3) - 1, f[1] + (Math.floor(i / 3) % 3) - 1, f[2] + Math.floor(i / 9) - 1].join())) return true; return false; };
  const more = (a, h, room) => { const out = [], hit = []; for (let i = 0; i + 2 < a.length && hit.length < room; i += 3) { const k = key(a[i], a[i + 1]); if ([-1, 0, 1].some((x) => [-1, 0, 1].some((y) => have.has(key(a[i] + x * FOOT_M, a[i + 1] + y * FOOT_M))))) continue; if (stood?.size && by(a[i], a[i + 1], a[i + 2] + upM)) continue; squares.add(k); out.push(a[i], a[i + 1], a[i + 2] + upM); hit.push(h[i / 3] || 1); } return [out, hit]; };
  const join = (a, b) => { const o = new Float32Array(a.length + b.length); o.set(a); o.set(b, a.length); return o; }, bytes = (a, b) => { const o = new Uint8Array(a.length + b.length); o.set(a); o.set(b, a.length); return o; };
  const [ps, hs] = more(S, H.stand, MAX_STAND - ref.stand.length / 3), [pg, hg] = more(G, H.ground, MAX_GROUND - ref.ground.length / 3);
  return { filled: hs.length + hg.length, squares: squares.size, upM, ref: { ...ref, stand: join(ref.stand, ps), ground: join(ref.ground, pg), standHits: bytes(ref.standHits, hs), groundHits: bytes(ref.groundHits, hg), standMiss: bytes(ref.standMiss, hs.map(() => 0)), groundMiss: bytes(ref.groundMiss, hg.map(() => 0)) } };
}
const said = (r) => { const c = countsOf(r); return `${num(r.stand.length / 3)} standing points (${num(c.stand[0])} on one walk's word, ${num(c.stand[1])} on two, ${num(c.stand[2])} on three or more), ${num(r.ground.length / 3)} of ground`; };

async function main() {
  const [cmd, ...rest] = process.argv.slice(2);
  if (cmd === 'try') {
    const [out, ...dirs] = rest, W = dirs.map(laidWalk); mkdirSync(out, { recursive: true });
    for (const w of W) {
      const ref = refOfLaid(W.filter((x) => x !== w)), res = placeOnShape(ref, w.pts, w.marks, []), ok = res.windows.filter((x) => x.T);
      // how far from where the graph has the walk, at the middle of what each stretch saw
      const own = nearestOf((readJson(w.dir, 'onref.json')).windows, null), P = { ...(ref.P || AS_IS), s: 1 };
      const off = ok.map((x) => { const p = x.part.stand[x.part.stand.length >> 1], G = p && own(p[3] || 0); if (!G) return null; const a = place(compose(P, x.T), p[0], p[1]), b = place(G, p[0], p[1]); return Math.hypot(a[0] - b[0], a[1] - b[1]) * 39.37; }).filter((v) => v != null).sort((a, b) => a - b);
      console.log(`WALK ${w.id} LEFT OUT, a reference of the other ${W.length - 1} where they lie (${W.find((x) => x !== w)?.by}): ${said(ref)}. Matched to it ${ok.length} of ${res.windows.length} stretches; ${off.length ? `they stand ${off[off.length >> 1].toFixed(1)} in from where the walk itself was laid in the middle, ${off[Math.floor(off.length * .8)].toFixed(1)} on 80%` : 'none to judge'}.`);
      if (ok.length) writeFileSync(join(out, `graph-${w.id}.json`), JSON.stringify({ v: 1, by: 'a reference of the other walks', reachM: 30, windows: ok.map((x) => ({ c: +x.c.toFixed(2), M: { ...compose(P, x.T) } })), fallback: null }));
      /* AND AS THE PHONE ITSELF DOES WHILE WALKING (app.js): the whole walk so far, one turn and one shift, held near its last corner. Every 25% of the walk */
      const total = w.pts.stand.reduce((m, p) => Math.max(m, p[3] || 0), 0), fixes = [];
      for (const share of [0.25, 0.5, 0.75, 1]) {
        const upto = (l) => { const v = l.filter((p) => (p[3] || 0) <= share * total), k = Math.max(1, Math.ceil(v.length / 40000)); return v.filter((_, i) => i % k === 0).map((p) => [p[0], p[1], p[2]]); };
        const m = w.marks.filter((x) => x.kind === 'ref' && x.ar && x.map && x.odo <= share * total).at(-1), S = upto(w.pts.stand), G = upto(w.pts.ground); if (S.length < 200) continue;
        let f = null; try { f = shapeFix(ref, { stand: S, ground: G }, m ? { prior: { pin: { ar: m.ar, map: place(invert(P), m.map[0], m.map[1]) }, searchM: 1.5 } } : {}); } catch { /* not matched */ }
        if (f?.ok) fixes.push({ c: +(share * total).toFixed(2), M: { ...compose(P, f.T) } });
      }
      if (fixes.length) writeFileSync(join(out, `whole-${w.id}.json`), JSON.stringify({ v: 1, by: 'the whole walk so far', fixes }));
    }
    writeFileSync(join(out, 'graph.json'), JSON.stringify({ believe: true, by: 'reference-laid try' })); return;
  }
  if (cmd === 'refs' && rest.length > 1) {      // for S12's plans, leftout=: ref-<walk>.bin for each walk, made of the others that were laid together (one not laid, or kept out, vouches for nothing)
    const [out, ...dirs] = rest, W = dirs.filter((d) => /together/.test(readJson(d, 'onref.json')?.by || '')).map(laidWalk).filter((w) => !w.held); mkdirSync(out, { recursive: true });
    for (const d of dirs) { const id = d.replace(/^.*-/, ''), rest2 = W.filter((w) => w.id !== id); if (rest2.length < 2) continue; const ref = refOfLaid(rest2); writeFileSync(join(out, `ref-${id}.bin`), encodeRef(ref)); console.log(`WALK ${id} left out: a reference of the other ${rest2.length}: ${said(ref)}.`); }
    return;
  }
  if (cmd === 'make' && rest.length > 1) {
    const [out, ...dirs] = rest, all = dirs.map(laidWalk), W = all.filter((w) => !w.held);
    if (W.length < all.length) console.log(`  ${all.length - W.length} of the walks laid kept out of the reference, as asked when they were walked.`);
    const loose = W.filter((w) => w.unlaid); if (loose.length) console.log(`  Left out of it, for the laying left them where they were: ${loose.map((w) => `${num(w.unlaid)} points of ${w.id} (of ${num(w.unlaid + (w.laid.stand.length + w.laid.ground.length) / 3)})`).join(', ')}.`);
    const apart = W.filter((w) => w.apart?.n); if (apart.length) console.log(`  Left out of it, for the other walks say no to where they stood: ${apart.map((w) => `${num(w.apart.n)} points of ${w.id}`).join(', ')}.`);
    if (W.length < 2) { console.log('::warning::Too few walks for a reference: the phone\'s is left as it is.'); return; }
    if (!W[0].map || W.some((w) => w.map !== W[0].map)) throw new Error('the walks are not all of one map');
    const ref = refOfLaid(W), bytes = encodeRef(ref); if (!decodeRef(bytes)) throw new Error('what was made cannot be read back');
    const sum = createHash('sha1').update(JSON.stringify(W.map((w) => [w.id, readJson(w.dir, 'onref.json').windows]).sort((a, b) => (a[0] < b[0] ? -1 : 1))) + (loose.length ? 'loose left out' : '')).digest('hex');
    writeFileSync(out, bytes); writeFileSync(`${out}.json`, JSON.stringify({ map: W[0].map, walks: W.map((w) => w.id), sum, ...(apart.length ? { apart: [...new Set(apart.flatMap((w) => [...w.apart.stood]))] } : {}) }));
    console.log(`THE PHONE'S REFERENCE FROM ${W.length} WALKS WHERE THEY LIE ON ONE ANOTHER: ${said(ref)}. Made; sent when the maps are kept.`); return;
  }
  if (cmd === 'send' && rest.length === 1) {
    if (!existsSync(rest[0])) { console.log('  The phone\'s reference: none was made.'); return; }
    const { map, walks, sum, apart } = JSON.parse(readFileSync(`${rest[0]}.json`, 'utf8')), key = `refs/${map}.bin`, sign = `laid/${map}.json`;
    // (null is "not there"; a read the store refuses throws, and nothing is written over what could not be read)
    const had = JSON.parse(String(await readObject(BUCKET, sign) || 'null'));
    const was = await readObject(BUCKET, key), oldRef = was ? decodeRef(new Uint8Array(was)) : null, snowy = !!oldRef && heldIn(had?.walks, [oldRef.at, ...(oldRef.seen || []).map((o) => o.at)]);
    if (had?.sum === sum && !snowy) { console.log('  The phone\'s reference stands: it is made from these very walks where they stand.'); return; }
    if (snowy) console.log('  The reference before it holds a walk made on snow (scan/lib/snow.js): nothing of it is taken over. It is kept as the earlier one.');
    let ref = decodeRef(new Uint8Array(readFileSync(rest[0])));
    const f = filledFrom(ref, snowy ? null : oldRef, apart ? new Set(apart) : null); ref = f.ref;
    if (f.why) console.log(`  The reference before it could not be laid on it (${f.why}): nothing of it kept.`);
    if (f.filled) console.log(`  What only the reference before it saw is kept: ${num(f.filled)} points in ${num(f.squares)} squares of a metre.`);
    const bytes = encodeRef(ref); if (!decodeRef(bytes)) throw new Error('what was made cannot be read back: nothing kept');
    if (was) await writeObject(BUCKET, `refs/backup/${map}-${Date.now()}.bin`, was, 'application/octet-stream');
    const first = `refs/backup/before-laid-${map}.bin`; if (was && !had && !(await readObject(BUCKET, first))) await writeObject(BUCKET, first, was, 'application/octet-stream');
    await writeObject(BUCKET, key, bytes, 'application/octet-stream', { walk: walks.join(' ') });
    // which walks it is made of: read by the site (a reference that waited on a phone must not take its place: scan/src/twin.js) and by the next night
    await writeObject(BUCKET, sign, Buffer.from(JSON.stringify({ v: 1, walks, sum })), 'application/json');
    console.log(`  Kept as the phone's reference, ${(bytes.length / 1e6).toFixed(1)} MB${was ? '; the one it replaced is a backup' : ''}.`); return;
  }
  console.log('reference-laid: try <folder> <dir>... | make <file> <dir>... | send <file>'); process.exit(1);
}
if (process.argv[1]?.endsWith('reference-laid.mjs')) main().catch((e) => { console.log(`Reference: ${e.message}`); process.exit(1); });
