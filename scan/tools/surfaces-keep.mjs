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
import { inflateSync, deflateSync } from 'node:zlib';
import { BUCKET, readObject, writeObject, walkOk } from './twin-r2.mjs';

export const RECORD_MAX = 480000;   // bytes the plants, the built things and the cover may take of the map's record (the scan part is 512 KB since 2026-12-02; 180000 of 192 KB until then)
const COVER_KEYS = ['cellM', 'i0', 'j0', 'w', 'h', 'enc', 'kinds', 'what', 'detail', 'detailKinds', 'detailWhat', 'standing', 'standingKinds', 'standingWhat', 'ground', 'groundNotSeen', 'groundWhat', 'groundFix', 'groundTrust'];

/** The ground's cover out of surfaces-map.json: its grid and its layers, nothing else (null with no squares). */
export function coverOf(surf) {
  if (!surf || typeof surf.kinds !== 'string' || !surf.w || !surf.h) return null;
  const c = {};
  for (const k of COVER_KEYS) if (surf[k] !== undefined) c[k] = surf[k];
  return c;
}

/**
 * The cover on squares twice as wide, for the record's copy when a foot a square does not fit (the plants' own record
 * copy is made coarser the same way, plants-keep.mjs recordCopy). A wide square's kind is the commonest of its four
 * (a called kind before "not called" on a tie); its finer kind the commonest among the squares of that kind; its
 * standing plant the commonest named over any of the four (the layer says what kind of plant, not where plants are).
 * -> a cover with its own cellM, i0, j0, w, h, or null when the layers cannot be read.
 */
export function coarserCover(cover) {
  try {
    const { w, h, i0, j0 } = cover;
    const un = (s) => { if (typeof s !== 'string') return null; const b = inflateSync(Buffer.from(s, 'base64')); if (b.length !== w * h) throw new Error('size'); return b; };
    const pack = (a) => deflateSync(Buffer.from(a), { level: 9 }).toString('base64');
    const K = un(cover.kinds), D = un(cover.detail), S = un(cover.standing);
    const I0 = Math.floor(i0 / 2), J0 = Math.floor(j0 / 2), W = Math.floor((i0 + w - 1) / 2) - I0 + 1, H = Math.floor((j0 + h - 1) / 2) - J0 + 1;
    const k2 = new Uint8Array(W * H), d2 = D && new Uint8Array(W * H), s2 = S && new Uint8Array(W * H);
    const most = (vals, zero) => { let best = 0, n = 0; const m = new Map(); for (const v of vals) { if (!v && !zero) continue; const c = (m.get(v) || 0) + 1; m.set(v, c); if (c > n || (c === n && !best && v)) { best = v; n = c; } } return best; };
    for (let R = 0; R < H; R++) for (let C = 0; C < W; C++) {
      const at = [];
      for (let dr = 0; dr < 2; dr++) for (let dc = 0; dc < 2; dc++) { const c = (I0 + C) * 2 + dc - i0, r = (J0 + R) * 2 + dr - j0; if (c >= 0 && c < w && r >= 0 && r < h) at.push(r * w + c); }
      const k = most(at.map((q) => K[q]), true), o = R * W + C;
      k2[o] = k;
      if (d2) d2[o] = most(at.filter((q) => K[q] === k).map((q) => D[q]), false);
      if (s2) s2[o] = most(at.map((q) => S[q]), false);
    }
    // (the ground's own height, two bytes a square, is not made coarser: it is left out of a coarser copy)
    return { ...cover, cellM: cover.cellM * 2, i0: I0, j0: J0, w: W, h: H, kinds: pack(k2), ...(d2 ? { detail: pack(d2) } : {}), ...(s2 ? { standing: pack(s2) } : {}), ground: undefined, groundNotSeen: undefined, groundWhat: undefined, groundFix: undefined, groundTrust: undefined };
  } catch { return null; }
}

/**
 * A plants file with the built things and the ground's cover put in, no larger than `max` bytes: the cover is made
 * coarser first (2 ft squares, then 4), then left out (the fusing needs the built things more), then nothing is
 * written. A file given neither keeps what it had. -> { doc | null, withCover, coverCellM, why }
 *
 * AND LAST, HOW DENSE THE PHOTOS SHOW THE PLANT TO BE (`solved`, scan/tools/plants-solved.mjs, 2026-12-24; or the words the
 * file had): only when all of it still fits as it is. They never cost the map a square of its ground or its cover; left out,
 * the map is what it was without them. -> withSolved too
 */
export function withBuiltAndCover(doc, structures, cover, at, max = Infinity, solved = null) {
  const { solved: had, ...rest } = doc, r = builtAndCover(rest, structures, cover, at, max), words = solved || had;
  if (!words || !r.doc) return r;
  const full = { ...r.doc, solved: words }, n = Buffer.byteLength(JSON.stringify(full));
  if (n <= max) return { ...r, doc: full, withSolved: true };
  return { ...r, withSolved: false, why: `${r.why}${r.why ? ' ' : ''}How dense the photos show the plant to be is NOT put into the record's copy: with it the copy would be ${(n / 1e3).toFixed(0)} KB, over the ${(max / 1e3).toFixed(0)} KB the plants may take of the record.` };
}
function builtAndCover(doc, structures, cover, at, max) {
  const size = (d) => Buffer.byteLength(JSON.stringify(d));
  const base = { ...doc, ...(structures ? { structures } : {}), at };
  for (let c = cover, n = 0; c && n < 3; c = coarserCover(c), n++) {
    const full = { ...base, cover: c };
    if (size(full) <= max) return { doc: full, withCover: true, coverCellM: c.cellM, why: n ? `The ground's cover in the record's copy is on ${Math.round(c.cellM * 3.281)} ft squares (${(size(c) / 1e3).toFixed(0)} KB), to fit the ${(max / 1e3).toFixed(0)} KB the plants may take of the record; the whole file has it a foot a square.` : '' };
  }
  const { cover: _old, ...bare } = base;
  if (size(bare) <= max) return { doc: bare, withCover: false, why: cover ? `The ground's cover NOT put into the record's copy: with it the copy would be over the ${(max / 1e3).toFixed(0)} KB the plants may take of the record.` : '' };
  return { doc: null, withCover: false, why: `Built things NOT put into the record's copy: it would be ${(size(bare) / 1e3).toFixed(0)} KB, over the ${(max / 1e3).toFixed(0)} KB the plants may take of the record.` };
}

async function main() {
  const [walk, dir] = process.argv.slice(2);
  if (!walkOk(walk) || !dir) throw new Error('which walk, and which twin directory?');
  const f = join(dir, 'surfaces-map.json');
  if (!existsSync(f)) { console.log('Ground NOT kept with the map: the walk has no ground on the map (no fit by three agreeing corners).' + (existsSync(join(dir, 'solved.json')) ? ' How dense the photos show the plant to be goes in with it, so that is NOT kept either.' : '')); return; }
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
     start page draws, on the same grid convention as structures. The record's copy takes it a foot a square while it fits (the owner, 2026-12-02: "I'd rather raise the file size
     cap than lose detail", so the cap was raised and at the owner's lot it fits); only past the larger cap on 2 or 4 ft
     squares, then not at all. */
  const sf = join(dir, 'structures.json');
  const structures = existsSync(sf) ? JSON.parse(readFileSync(sf, 'utf8')) : null;
  const cover = coverOf(surf);
  /* HOW DENSE THE WALKS' PHOTOS SHOW THE PLANT TO BE (2026-12-24; docs/MAPS.md plants.solved; plants-solved.mjs make, when this
     update solved for it): with the walls and the ground, for it was asked of the plants with these in their place. */
  const vf = join(dir, 'solved.json');
  let solved = null; try { solved = existsSync(vf) ? JSON.parse(readFileSync(vf, 'utf8')) : null; } catch { solved = null; }
  if (!structures && !cover && !solved) return;
  const at = new Date().toISOString();
  let n = 0, nc = 0, ns = 0;
  for (const k of [`plants/${meta.map}.json`, `plants/${meta.map}-record.json`]) {
    const b = await readObject(BUCKET, k).catch(() => null);
    if (!b) continue;
    const doc = JSON.parse(Buffer.from(b).toString('utf8'));
    const { doc: next, withCover, withSolved, why } = withBuiltAndCover(doc, structures, cover, at, k.endsWith('-record.json') ? RECORD_MAX : Infinity, solved);
    if (why) console.log(why);
    if (!next) continue;
    await writeObject(BUCKET, k, Buffer.from(JSON.stringify(next)), 'application/json', { walk: String(doc.walk || walk) });
    n++; if (withCover) nc++; if (withSolved) ns++;
  }
  const sz = structures ? Buffer.byteLength(JSON.stringify(structures)) : 0, cz = cover ? Buffer.byteLength(JSON.stringify(cover)) : 0;
  console.log(n ? `Built things put with the map's plants (${n} files, ${(sz / 1e3).toFixed(0)} KB): the scan page puts them into the map's record when the map next opens, for the fused model.` : 'Built things NOT put with the plants: the map has no plants kept.');
  if (n && cover) console.log(`The ground's cover put with the map's plants (${nc} of ${n} files, ${(cz / 1e3).toFixed(0)} KB): the map's squares${cover.detail ? ', their finer kinds' : ''}${cover.standing ? ', what kind of plant stands over them' : ''}${cover.ground ? ", the ground's own height" : ''}.`);
  if (n && solved) console.log(`How dense the photos show the plant to be put with the map's plants (${ns} of ${n} files, ${(Buffer.byteLength(JSON.stringify(solved)) / 1e3).toFixed(0)} KB): the fused model is made by it when the map next opens.`);
}
if (process.argv[1] && process.argv[1].endsWith('surfaces-keep.mjs')) main().catch((e) => { console.log(`Ground: ${e.message}`); process.exit(1); });
