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
import { encodeRef, place } from '../lib/walkref.js';
import { AS_IS, compose, countsOf, keepPlan, mergeCounted, placeOnShape } from '../lib/refkeep.js';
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
  const W = dirs.map(laidWalk), ref = refOfLaid(W), bytes = encodeRef(ref);
  console.log(`THE MAP'S REFERENCE FROM ${W.length} WALKS WHERE THEY LIE ON ONE ANOTHER: ${said(ref)}; ${(bytes.length / 1e6).toFixed(1)} MB.`);
  if (out) { writeFileSync(out, bytes); return; }
  const map = W[0].map; if (!map || W.some((w) => w.map !== map)) throw new Error('the walks are not all of one map');
  const key = `refs/${map}.bin`, was = await readObject(BUCKET, key).catch(() => null);
  if (was) await writeObject(BUCKET, `refs/backup/${map}-${Date.now()}.bin`, was, 'application/octet-stream');
  await writeObject(BUCKET, key, bytes, 'application/octet-stream', { walk: W.map((w) => w.id).join(' ') });
  console.log(`Kept as the map's reference${was ? '; the one it replaced is a backup' : ''}.`);
}
if (process.argv[1]?.endsWith('reference-laid.mjs')) main().catch((e) => { console.log(`Reference: ${e.message}`); process.exit(1); });
