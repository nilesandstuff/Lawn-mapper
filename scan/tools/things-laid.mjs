/**
 * THE THINGS PINNED ON WALKS, PUT RIGHT ONCE THE WALKS ARE LAID ON ONE ANOTHER (core session, 2026-12-23; docs/TWIN-TUNING.md 6.27). A sprinkler head or a
 * gutter's end goes on the map at a walk's end by the phone's own fix, which on the second lot stood 30 in off in the middle (live-fix.mjs). The
 * walk kept where each pin was in its own session (live.json pins), so when the map's update has laid the walk, the pin has a better place: where
 * the walk really was at that moment. S4 runs this last, on the walks laid.txt names.
 *
 *   node scan/tools/things-laid.mjs <laid.txt> <walk dir>...     (each dir with live.json, meta.json and the laid onref.json)
 *   node scan/tools/things-laid.mjs back <walk>                  every sighting of that walk's map back where the phone had it
 *
 * The list it replaces is kept as a backup. The phone's own place stays beside each sighting. Counts and inches only; no places, no names.
 * The map's record (and the water map) catches up when the start page next opens the map (app.js askThings).
 */
import { readFileSync } from 'node:fs';
import { join } from 'node:path';
import { mapOf } from '../lib/locate.js';
import { decodeThings, encodeThings, joinSame, kindOf, pairGutters, resight, unlaid } from '../lib/things.js';
import { pinNow } from '../lib/walk.js';
import { place } from '../lib/walkref.js';
import { fixOf, said } from './live-fix.mjs';
import { nearestOf } from './twin-onref.mjs';
import { BUCKET, readObject, walkOk, writeObject } from './twin-r2.mjs';

const read = (d, n) => { try { return JSON.parse(readFileSync(join(d, n), 'utf8')); } catch { return null; } };
/** A laid walk's pins that are things: where the phone put each and where the walk really had it. */
export function pinsOf(dir) {
  const live = read(dir, 'live.json'), o = read(dir, 'onref.json');
  if (!live || o?.by !== 'the walks together' || o.refused || !o.windows?.length) return [];
  const L = fixOf(live), at = nearestOf(o.windows, null), out = [];
  for (const p of live.pins || []) {
    if (!p.kind || !kindOf(p.kind) || !p.at) continue;
    const q = pinNow(p), was = mapOf(L, q, p.odo), M = at(p.odo); if (!was || !M) continue;
    out.push({ kind: p.kind, was, at: place(M, q.x, -q.z) });
  }
  return out;
}

async function main() {
  const [first, ...dirs] = process.argv.slice(2), back = first === 'back';
  const laid = back ? dirs : dirs.filter((d) => readFileSync(first, 'utf8').split(/\s+/).includes(d.replace(/\/+$/, '').replace(/^.*-/, '')));
  if (!laid.length) return;
  if (back && !walkOk(laid[0])) throw new Error('back <walk>');
  const metaOf = back ? JSON.parse((await readObject(BUCKET, `twins/${laid[0]}/meta.json`))?.toString() || '{}') : null, map = back ? metaOf.map : read(laid[0], 'meta.json')?.map; if (!map || (!back && laid.some((d) => read(d, 'meta.json')?.map !== map))) throw new Error('the walks are not all of one map');
  const key = `things/${map}.json`, old = await readObject(BUCKET, key), had = old ? decodeThings(old.toString()) : [];
  if (!had.length) { console.log('THE THINGS PLACED: none on this map.'); return; }
  let things = had, put = 0, pins = 0; const moved = [], joined = [];
  if (back) { const r = unlaid(things); things = r.things; moved.push(...r.moved); }
  else {
    for (const d of laid) { const P = pinsOf(d), r = resight(things, read(d, 'meta.json').walk, P); pins += P.length; things = r.things; put += r.put; }
    for (const t of things) { const w = had.find((x) => x.id === t.id), m = Math.hypot(t.at[0] - w.at[0], t.at[1] - w.at[1]); if (m >= 0.0254) moved.push({ id: t.id, m }); }
    const j = joinSame(things); things = pairGutters(j.things); joined.push(...j.joined);
  }
  console.log(`THE THINGS PLACED: ${had.length} on the map; ${back ? 'given back to the phone\'s own places' : `${put} sightings put where their walks really were (of ${pins} pins on ${laid.length} laid walks)`}; ${moved.length} things moved${moved.length ? ` ${said(moved.map((x) => x.m))} (50 / 80 / 95%)` : ''}${joined.length ? `; ${joined.length} were one thing kept twice, and joined` : ''}.`);
  const text = encodeThings(things); if (text === encodeThings(had)) { console.log('  Nothing to change.'); return; }
  await writeObject(BUCKET, `things/backup/${map}-${Date.now()}.json`, old, 'application/json');
  await writeObject(BUCKET, key, Buffer.from(text), 'application/json', { walk: 'laid' });
  console.log('  Kept; the list it replaced is a backup.');
}
if (process.argv[1]?.endsWith('things-laid.mjs')) main().catch((e) => { console.log(`The things placed: ${e.message}`); process.exit(1); });
