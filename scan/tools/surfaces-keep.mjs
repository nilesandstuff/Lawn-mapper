/**
 * A WALK'S GROUND KEPT WITH ITS MAP (core session, 2026-11-24; scan/tools/surfaces.py): surfaces/<map>.json in the twin
 * bucket, the walk's paving and grass by the phone's own labels, one byte a foot square on the map's own grid. The
 * start page reads it when the map opens (GET /api/scan/surfaces?map=) and draws it under the traced lawn, for the
 * owner's eyes on where the trace and the walk disagree (the goal's "refine the lawn trace"). The one it replaces is
 * kept as a backup. Counts and sizes only are printed.
 *
 *   node scan/tools/surfaces-keep.mjs <walk> <twin dir>
 */
import { readFileSync, existsSync } from 'node:fs';
import { join } from 'node:path';
import { BUCKET, readObject, writeObject, walkOk } from './twin-r2.mjs';

export const RECORD_MAX = 180000;   // bytes the plants may take of the map's record
const COVER_KEYS = ['cellM', 'i0', 'j0', 'w', 'h', 'enc', 'kinds', 'what', 'detail', 'detailKinds', 'detailWhat', 'standing', 'standingKinds', 'standingWhat'];

/** The ground's cover out of surfaces-map.json: its grid and its layers, nothing else (null with no squares). */
export function coverOf(surf) {
  if (!surf || typeof surf.kinds !== 'string' || !surf.w || !surf.h) return null;
  const c = {};
  for (const k of COVER_KEYS) if (surf[k] !== undefined) c[k] = surf[k];
  return c;
}

/**
 * A plants file with the built things and the ground's cover put in, no larger than `max` bytes: the cover is left
 * out first (the fusing needs the built things more), then nothing is written. A file given neither keeps what it had.
 * -> { doc | null, withCover, why }
 */
export function withBuiltAndCover(doc, structures, cover, at, max = Infinity) {
  const size = (d) => Buffer.byteLength(JSON.stringify(d));
  const base = { ...doc, ...(structures ? { structures } : {}), at };
  if (cover) {
    const full = { ...base, cover };
    if (size(full) <= max) return { doc: full, withCover: true, why: '' };
  }
  const { cover: _old, ...bare } = base;
  if (size(bare) <= max) return { doc: bare, withCover: false, why: cover ? `The ground's cover NOT put into the record's copy: with it the copy would be over the ${(max / 1e3).toFixed(0)} KB the plants may take of the record.` : '' };
  return { doc: null, withCover: false, why: `Built things NOT put into the record's copy: it would be ${(size(bare) / 1e3).toFixed(0)} KB, over the ${(max / 1e3).toFixed(0)} KB the plants may take of the record.` };
}

async function main() {
  const [walk, dir] = process.argv.slice(2);
  if (!walkOk(walk) || !dir) throw new Error('which walk, and which twin directory?');
  const f = join(dir, 'surfaces-map.json');
  if (!existsSync(f)) { console.log('Ground NOT kept with the map: the walk has no ground on the map (no fit by three agreeing corners).'); return; }
  const meta = JSON.parse(readFileSync(join(dir, 'meta.json'), 'utf8'));
  if (!meta?.map) throw new Error('the walk was made with no map open');
  const surf = JSON.parse(readFileSync(f, 'utf8'));
  const body = Buffer.from(JSON.stringify({ ...surf, walk: String(walk), at: new Date().toISOString() }));
  const key = `surfaces/${meta.map}.json`, old = await readObject(BUCKET, key).catch(() => null);
  if (old) await writeObject(BUCKET, `surfaces/backup/${meta.map}-${Date.now()}.json`, old, 'application/json');
  await writeObject(BUCKET, key, body, 'application/json', { walk: String(walk) });
  console.log(`Ground kept with the map: ${(body.length / 1e3).toFixed(0)} KB${old ? '; the one it replaces is kept as a backup' : ''}. The start page draws it when the map next opens.`);
  /* THE BUILT THINGS FOR THE FUSED MODEL (agreed with the features session, 2026-11-27; docs/MAPS.md plants.structures):
     put into BOTH plants files beside the map (the whole one and the record's copy), with a new `at` for both, so the
     scan page puts the record's copy into the map's record when the map next opens and the fusing sees a new walk side.
     AND THE GROUND'S COVER (2026-12-02; docs/MAPS.md plants.cover; the owner's classes "that are important for the
     other maps"): the map's squares, their finer kinds and what kind of plant stands over them, the same bytes the
     start page draws, on the same grid convention as structures. The record's copy takes it only while it fits. */
  const sf = join(dir, 'structures.json');
  const structures = existsSync(sf) ? JSON.parse(readFileSync(sf, 'utf8')) : null;
  const cover = coverOf(surf);
  if (!structures && !cover) return;
  const at = new Date().toISOString();
  let n = 0, nc = 0;
  for (const k of [`plants/${meta.map}.json`, `plants/${meta.map}-record.json`]) {
    const b = await readObject(BUCKET, k).catch(() => null);
    if (!b) continue;
    const doc = JSON.parse(Buffer.from(b).toString('utf8'));
    const { doc: next, withCover, why } = withBuiltAndCover(doc, structures, cover, at, k.endsWith('-record.json') ? RECORD_MAX : Infinity);
    if (why) console.log(why);
    if (!next) continue;
    await writeObject(BUCKET, k, Buffer.from(JSON.stringify(next)), 'application/json', { walk: String(doc.walk || walk) });
    n++; if (withCover) nc++;
  }
  const sz = structures ? Buffer.byteLength(JSON.stringify(structures)) : 0, cz = cover ? Buffer.byteLength(JSON.stringify(cover)) : 0;
  console.log(n ? `Built things put with the map's plants (${n} files, ${(sz / 1e3).toFixed(0)} KB): the scan page puts them into the map's record when the map next opens, for the fused model.` : 'Built things NOT put with the plants: the map has no plants kept.');
  if (n && cover) console.log(`The ground's cover put with the map's plants (${nc} of ${n} files, ${(cz / 1e3).toFixed(0)} KB): the map's squares${cover.detail ? ', their finer kinds' : ''}${cover.standing ? ', what kind of plant stands over them' : ''}.`);
}
if (process.argv[1] && process.argv[1].endsWith('surfaces-keep.mjs')) main().catch((e) => { console.log(`Ground: ${e.message}`); process.exit(1); });
