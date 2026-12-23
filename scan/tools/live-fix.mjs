/**
 * HOW FAR OFF A THING PINNED ON A WALK WAS PUT (core session, 2026-12-23; docs/TWIN-TUNING.md M9). A sprinkler head or a gutter's end is put on the map at the
 * walk's end by the phone's own fix (app.js keepThings, lib/locate.js mapOf: the earlier walk's shape first, else its corners). Where the walks have since been laid on
 * one another by their photos (walk_graph.py; on the second lot 3 to 8 in from the video twin) the same moment has a better place. The distance between the
 * two, for a thing at the phone's feet at every 2 m walked, and for the pins the walk really has.
 *
 *   node scan/tools/live-fix.mjs <raw walk dir>...      each with live.json, its track, and the graph's onref.json (by "the walks together")
 *
 * Inches and counts only; never which way.
 */
import { readFileSync } from 'node:fs';
import { join } from 'node:path';
import { fitFor, fitSource } from '../lib/locate.js';
import { place } from '../lib/walkref.js';
import { nearestOf, trackRecs } from './twin-onref.mjs';

const read = (d, n) => { try { return JSON.parse(readFileSync(join(d, n), 'utf8')); } catch { return null; } };
const IN = 39.3701, q = (s, p) => s[Math.min(s.length - 1, Math.floor(s.length * p))];
export const said = (a) => { const s = [...a].sort((x, y) => x - y); return s.length ? `${[0.5, 0.8, 0.95].map((p) => (q(s, p) * IN).toFixed(1)).join(' / ')} in` : 'none'; };

/** The page's own fix as the walk's end had it, from what the walk kept. */
export function fixOf(live) {
  const ok = (x) => (x?.T ? { ...x, ok: true } : null);
  return { marks: live.marks || [], holds: live.holds || [], fixes: live.fixes || [], walk: ok(live.walk), prev: live.prev?.fix?.T ? { ok: true, T: live.prev.fix.T } : null, geo: null };
}
/** -> { n, by: { source: [metres off] }, pins: [metres off] } or null where the walk is not laid */
export function offOf(dir) {
  const live = read(dir, 'live.json'), o = read(dir, 'onref.json');
  if (!live || o?.by !== 'the walks together' || o.refused || o.out || !o.windows?.length) return null;
  const L = fixOf(live), at = nearestOf(o.windows, null), by = {}, pins = []; let next = 0, none = 0;
  const off = (x, z, odo) => { const M = at(odo), T = fitFor(L, odo); if (!M || !T) return null; const a = place(M, x, -z), b = place(T, x, -z); return Math.hypot(a[0] - b[0], a[1] - b[1]); };
  for (const r of trackRecs(dir)) { if (r[1] < next) continue; next = r[1] + 2; const d = off(r[2], r[4], r[1]); if (d == null) { none++; continue; } (by[fitSource(L, r[1])] ??= []).push(d); }
  for (const p of live.pins || []) if (p.kind && p.at) { const d = off(p.at.x, p.at.z, p.odo); if (d != null) pins.push(d); }
  return { n: Object.values(by).flat().length, none, by, pins };
}

if (process.argv[1]?.endsWith('live-fix.mjs')) {
  const all = [], pins = [];
  console.log('A THING PINNED AT THE PHONE\'S FEET, HOW FAR FROM WHERE THE WALKS LAID ON ONE ANOTHER HAVE THAT SPOT (50 / 80 / 95% of the walking):');
  for (const d of process.argv.slice(2)) {
    const r = offOf(d), id = d.replace(/\/+$/, '').replace(/^.*-/, '');
    if (!r) { console.log(`  ${id}: not laid, or no record of its fix`); continue; }
    all.push(...Object.values(r.by).flat()); pins.push(...r.pins);
    console.log(`  ${id}: ${Object.entries(r.by).map(([k, v]) => `by ${k === 'refs' ? 'its corners' : k === 'earlier' ? 'the earlier walk' : k} ${said(v)} (${v.length} spots)`).join('; ') || 'no fix at all'}${r.none ? `; ${r.none} spots with no fix` : ''}${r.pins.length ? `; its ${r.pins.length} pins ${said(r.pins)}` : ''}`);
  }
  console.log(`  ALL: ${said(all)}${pins.length ? `; the ${pins.length} pins really placed ${said(pins)}` : '; no pins on these walks'}`);
}
