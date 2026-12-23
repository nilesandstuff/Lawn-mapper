/**
 * THE MAP'S REFERENCE MADE FROM WALKS LAID ON ONE ANOTHER (core session, 2026-12-23; docs/TWIN-TUNING.md 6.24). The reference the
 * phone fixes itself to was built a walk at a time, each matched by stretches to the shape so far (reference-build.mjs), and
 * against the video twin it stands bent by about 8 in, which every walk matched to it takes on. Where walk_graph.py has laid
 * all the walks of a map on one another by their own photos and shapes, the same points at THOSE places are a straighter one. The
 * points, the counting of who vouches for which and the file are reference-build.mjs's and refkeep.js's: only the places differ.
 *
 *   node scan/tools/reference-laid.mjs try <out folder> <walk dir>...   each walk left out in turn: a reference of the others, and the walk
 *                                      matched to it a stretch at a time as the map's update does; graph-<walk>.json, for the twin to judge
 *   node scan/tools/reference-laid.mjs make <out file> <walk dir>...    the reference, to a file
 *   node scan/tools/reference-laid.mjs keep <walk dir>...               and kept as the map's, the one before it a backup (refs/backup/)
 *
 * Each walk dir as the phone sent it (not moved), with the graph's onref.json. Counts and inches only.
 */
import { mkdirSync, readFileSync, writeFileSync } from 'node:fs';
import { join } from 'node:path';
import { decodeRef, encodeRef, hitsOf, place } from '../lib/walkref.js';
import { AS_IS, compose, countsOf, FOOT_M, keepPlan, MAX_GROUND, MAX_STAND, mergeCounted, placeOnShape } from '../lib/refkeep.js';
import { twinPoints } from './reference-build.mjs';
import { nearestOf } from './twin-onref.mjs';
import { BUCKET, readObject, writeObject } from './twin-r2.mjs';

const readJson = (d, n) => { try { return JSON.parse(readFileSync(join(d, n), 'utf8')); } catch { return null; } };
const num = (v) => v.toLocaleString('en-US'), med = (a) => { const s = [...a].sort((x, y) => x - y); return s.length ? s[s.length >> 1] : NaN; };

/** A walk read for this: its points and corners in its own frame, and the same points where its onref.json puts them (a height a point too). */
export function laidWalk(dir) {
  const meta = readJson(dir, 'meta.json') || {}, live = readJson(dir, 'live.json') || {}, o = readJson(dir, 'onref.json');
  if (!o?.windows?.length) throw new Error(`${dir}: no onref.json`);
  const pts = twinPoints(dir), at = nearestOf(o.windows, null), g = keepPlan(live.marks || [], []).g, left = new Set(g?.left || []);
  const put = (list) => { const out = []; for (const p of list) { const T = at(p[3] || 0); if (!T) continue; const [e, n] = place(T, p[0], p[1]); out.push(e, n, p[2] * (T.s ?? 1) + (T.up ?? 0)); } return Float32Array.from(out); };
  return { dir, id: String(meta.walk || dir.replace(/^.*-/, '')), map: meta.map || null, at: Number(meta.walk) || 0, by: o.by, size: med(o.windows.map((w) => w.M.s ?? 1)),
    pts, marks: g?.ok ? (live.marks || []).filter((m) => !left.has(m.id)) : [], laid: { stand: put(pts.stand), ground: put(pts.ground) } };
}

/** The reference of these walks where they lie, every point counted (refkeep.js mergeCounted), on the map as it is. */
export function refOfLaid(walks) {
  let ref = null;
  for (const w of walks) ref = mergeCounted(ref, { stand: w.laid.stand, ground: w.laid.ground, at: w.at }, { looked: true }).ref;
  let x = 0, y = 0, n = 0; for (const a of [ref.stand, ref.ground]) for (let i = 0; i + 2 < a.length; i += 3) { x += a[i]; y += a[i + 1]; n++; }
  const at = Math.max(...walks.map((w) => w.at)), size = med(walks.map((w) => w.size));
  return { ...ref, at, P: { theta: 0, tx: 0, ty: 0 }, seen: [{ theta: 0, tx: 0, ty: 0, w: walks.length, at }], pivot: [x / n, y / n], walks: walks.length, phone: size > 0.9 && size < 1.1 ? size : null };
}
/** What only the old reference saw, kept: the metre squares the new one has nothing in take the old one's points, where it had them on the
 *  map, its heights set on the new one's by the ground both have (none in common: nothing is taken). -> { ref, filled: points, squares, upM } */
export function filledFrom(ref, old) {
  const none = { ref, filled: 0, squares: 0, upM: null }; if (!old?.stand?.length) return none;
  const P = { ...(old.P || AS_IS), s: 1 }, key = (e, n) => `${Math.floor(e / FOOT_M)},${Math.floor(n / FOOT_M)}`, have = new Set(), floor = new Map();
  for (const a of [ref.stand, ref.ground]) for (let i = 0; i + 2 < a.length; i += 3) have.add(key(a[i], a[i + 1]));
  for (let i = 0; i + 2 < ref.ground.length; i += 3) { const k = key(ref.ground[i], ref.ground[i + 1]); let l = floor.get(k); if (!l) floor.set(k, (l = [])); l.push(ref.ground[i + 2]); }
  const put = (a) => { const o = new Float32Array(a.length); for (let i = 0; i + 2 < a.length; i += 3) { const [e, n] = place(P, a[i], a[i + 1]); o[i] = e; o[i + 1] = n; o[i + 2] = a[i + 2]; } return o; };
  const S = put(old.stand), G = put(old.ground), d = []; for (let i = 0; i + 2 < G.length; i += 3) { const l = floor.get(key(G[i], G[i + 1])); if (l) d.push(med(l) - G[i + 2]); }
  if (d.length < 200) return none;
  const upM = med(d), H = hitsOf(old), squares = new Set();
  const more = (a, h, room) => { const out = [], hit = []; for (let i = 0; i + 2 < a.length && hit.length < room; i += 3) { const k = key(a[i], a[i + 1]); if (have.has(k)) continue; squares.add(k); out.push(a[i], a[i + 1], a[i + 2] + upM); hit.push(h[i / 3] || 1); } return [out, hit]; };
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
    }
    writeFileSync(join(out, 'graph.json'), JSON.stringify({ believe: true, by: 'reference-laid try' })); return;
  }
  const [out, dirs] = cmd === 'make' ? [rest[0], rest.slice(1)] : [null, rest];
  if (!['make', 'keep'].includes(cmd) || !dirs.length) { console.log('reference-laid: try <folder> <dir>... | make <file> <dir>... | keep <dir>...'); process.exit(1); }
  const W = dirs.map(laidWalk), map = W[0].map; let ref = refOfLaid(W);
  console.log(`THE MAP'S REFERENCE FROM ${W.length} WALKS WHERE THEY LIE ON ONE ANOTHER: ${said(ref)}.`);
  if (out) { writeFileSync(out, encodeRef(ref)); return; }
  if (!map || W.some((w) => w.map !== map)) throw new Error('the walks are not all of one map');
  const key = `refs/${map}.bin`, was = await readObject(BUCKET, key).catch(() => null), f = filledFrom(ref, was ? decodeRef(new Uint8Array(was)) : null); ref = f.ref;
  if (f.filled) console.log(`  What only the reference before it saw is kept: ${num(f.filled)} points in ${num(f.squares)} squares of a metre.`);
  const bytes = encodeRef(ref); if (!decodeRef(bytes)) throw new Error('what was made cannot be read back: nothing kept');
  if (was) await writeObject(BUCKET, `refs/backup/${map}-${Date.now()}.bin`, was, 'application/octet-stream');
  await writeObject(BUCKET, key, bytes, 'application/octet-stream', { walk: W.map((w) => w.id).join(' ') });
  console.log(`  Kept as the map's reference, ${(bytes.length / 1e6).toFixed(1)} MB${was ? '; the one it replaced is a backup' : ''}.`);
}
if (process.argv[1]?.endsWith('reference-laid.mjs')) main().catch((e) => { console.log(`Reference: ${e.message}`); process.exit(1); });
