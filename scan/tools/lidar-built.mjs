/**
 * THE LIDAR'S BUILT THINGS, ON THE WALKS' SQUARES (core session, 2026-11-27). The owner, after two maps of solid
 * structure made square by square from the walks: "Maybe the orange and purple colors shouldn't be point-by-point
 * mapping, but rather checks on the lidar... 'lidar says there's a building here. Yup there is, but the shape is a bit
 * off' or 'it's a deck, not a building. And that's an aboveground pool'... Because the lidar shapes are really good,
 * but they have some fuzziness at edges, lidar doesn't actually know how far in the walls sit, and it can get confused
 * when trees touch the building."
 *
 * So the lidar's own kinds (the shade map's finished file, public/lib/lidar-model.js: structures.js BUILDING 1 and
 * STRUCTURE 4, after the owner's erasures) are put onto the 1 ft squares the walks are mapped on (the map's local
 * metres east and north of its point, scan/lib/frames.js), with each column's top. surfaces.py --lidar then checks
 * each lidar shape against what the walks saw. Nothing here classifies a point: the rule stays in structures.js.
 *
 *   node scan/tools/lidar-built.mjs <a walk's twin dir (its meta.json names the map)> <out.json>
 *
 *   node scan/tools/lidar-built.mjs --without-houses <that file> <out.json>          its houses taken out, for the bench (withoutHouses)
 *
 * Prints counts and sizes only: no ids, no places.
 */
import { createHash } from 'node:crypto';
import { readFileSync, writeFileSync } from 'node:fs';
import { join } from 'node:path';
import { deflateSync, inflateSync } from 'node:zlib';
import { CORPUS_BUCKET, readObject, API, account } from './twin-r2.mjs';
import { loadModel } from '../../public/lib/lidar-model.js';

export const CELL_M = 0.3048;

// a tuning step turned back: its word in the environment variable TUNE_OLD (docs/TWIN-TUNING.md)
const turnedBack = (word) => (process.env.TUNE_OLD || '').split(/[\s,]+/).includes(word);

/**
 * HOW HIGH A COLUMN'S OWN THING STANDS, metres over the ground (2026-12-23, docs/TWIN-TUNING.md 3): a building's is its
 * ROOF's. `top` is a column's highest return, which under a crown is the crown's, so a house with a tree over one
 * corner was given a corner as tall as the tree. The model's own `roof` (public/shade/model-out.js: the roof's height
 * for every building column, NaN elsewhere) says it right, as the live page has read it since 2026-11-12
 * (scan/lib/lidar-load.js colTop); a model made before that array, and every other kind of column, `top` as before.
 * TUNE_OLD=rooftop gives `top` for all. arrays: a model's; i: the column. -> metres, or NaN
 */
export function standsTo(arrays, i) {
  const { top, roof } = arrays, t = top ? top[i] : NaN;
  return roof && Number.isFinite(roof[i]) && !turnedBack('rooftop') ? roof[i] : t;
}
const R_EARTH = 6378137; // scan/lib/frames.js and fuse.js fromLocal: the walk's local frame is a sphere of this radius
const MERC_R = 6378137;

/** The map's local metres [e, n] east/north of origin [lng, lat] -> EPSG:3857 [x, y] (fuse.js fromLocal, ept.js toMerc). */
export function localToMerc(origin, [e, n]) {
  const k = Math.cos((origin[1] * Math.PI) / 180);
  const lng = origin[0] + (e / (R_EARTH * k)) * (180 / Math.PI), lat = origin[1] + (n / R_EARTH) * (180 / Math.PI);
  return [(MERC_R * lng * Math.PI) / 180, MERC_R * Math.log(Math.tan(Math.PI / 4 + (lat * Math.PI) / 360))];
}

/** And back. */
export function mercToLocal(origin, [x, y]) {
  const k = Math.cos((origin[1] * Math.PI) / 180);
  const lng = (x / MERC_R) * (180 / Math.PI), lat = (2 * Math.atan(Math.exp(y / MERC_R)) - Math.PI / 2) * (180 / Math.PI);
  return [((lng - origin[0]) * Math.PI / 180) * R_EARTH * k, ((lat - origin[1]) * Math.PI / 180) * R_EARTH];
}

/**
 * The lidar file's kinds and tops on 1 ft squares of the map's local frame. -> { cellM, i0, j0, w, h, kinds (Uint8,
 * rows south to north), tops (Uint8 decimetres over the ground, 0 none; a building's is its roof's: standsTo), vtops (the same for the trees' crowns, TREE 2 and
 * SOLID_TREE 3: 2026-11-30, for the photos' sky and trees beyond their depth) }. Only BUILDING (1) and STRUCTURE (4) kept
 * as kinds. `crowned`: the building squares whose column has something 3 ft or more over the roof (a tree over it), and how
 * much too high its top would have been there, the middle, metres.
 */
export function lidarOnSquares(model, origin, { cellM = CELL_M } = {}) {
  const G = model.meta.grid, cy = G.cellY || G.cell, kind = model.arrays.kind, top = model.arrays.top;
  const corners = [[G.x0, G.y1], [G.x0 + G.w * G.cell, G.y1], [G.x0, G.y1 - G.h * cy], [G.x0 + G.w * G.cell, G.y1 - G.h * cy]].map((p) => mercToLocal(origin, p));
  const i0 = Math.floor(Math.min(...corners.map((p) => p[0])) / cellM), i1 = Math.ceil(Math.max(...corners.map((p) => p[0])) / cellM);
  const j0 = Math.floor(Math.min(...corners.map((p) => p[1])) / cellM), j1 = Math.ceil(Math.max(...corners.map((p) => p[1])) / cellM);
  const w = i1 - i0, h = j1 - j0;
  const kinds = new Uint8Array(w * h), tops = new Uint8Array(w * h), vtops = new Uint8Array(w * h);
  /* THE LIDAR'S GROUND ON THE SAME SQUARES (2026-12-02; the owner: "I want walks to be able map ground slope... I do
     think you should standardize the ground fixing"): the model's ground (absolute metres, ground.js's one surface)
     read between its columns' middles, in centimetres over groundBaseM, -32768 where it has none. What the walks'
     own ground is set on and measured against (public/lib/walk-ground.js). */
  const gnd = model.arrays.ground || null, ground = new Int16Array(w * h).fill(-32768);
  let groundBaseM = Infinity;
  if (gnd) for (let k = 0; k < gnd.length; k++) if (Number.isFinite(gnd[k]) && gnd[k] < groundBaseM) groundBaseM = gnd[k];
  if (!Number.isFinite(groundBaseM)) groundBaseM = 0;
  const groundAt = (x, y) => {
    const fx = (x - G.x0) / G.cell - 0.5, fy = (G.y1 - y) / cy - 0.5, c0 = Math.floor(fx), r0 = Math.floor(fy), tx = fx - c0, ty = fy - r0;
    let sum = 0, wt = 0;
    for (const [dc, dr, ww] of [[0, 0, (1 - tx) * (1 - ty)], [1, 0, tx * (1 - ty)], [0, 1, (1 - tx) * ty], [1, 1, tx * ty]]) {
      const cc = c0 + dc, rr = r0 + dr;
      if (cc < 0 || rr < 0 || cc >= G.w || rr >= G.h || ww <= 0) continue;
      const v = gnd[rr * G.w + cc];
      if (Number.isFinite(v)) { sum += v * ww; wt += ww; }
    }
    return wt > 0.25 ? sum / wt : NaN;
  };
  const over = [];
  for (let r = 0; r < h; r++) for (let c = 0; c < w; c++) {
    const [x, y] = localToMerc(origin, [(i0 + c + 0.5) * cellM, (j0 + r + 0.5) * cellM]);
    const cc = Math.floor((x - G.x0) / G.cell), rr = Math.floor((G.y1 - y) / cy);
    if (cc < 0 || rr < 0 || cc >= G.w || rr >= G.h) continue;
    if (gnd) { const gv = groundAt(x, y); if (Number.isFinite(gv)) ground[r * w + c] = Math.max(-32767, Math.min(32767, Math.round((gv - groundBaseM) * 100))); }
    const k = kind[rr * G.w + cc];
    if (k === 2 || k === 3) {
      const t = top ? top[rr * G.w + cc] : NaN;
      vtops[r * w + c] = Number.isFinite(t) && t > 0 ? Math.min(254, Math.round(t * 10)) : 0;
      continue;
    }
    if (k !== 1 && k !== 4) continue;
    kinds[r * w + c] = k;
    const t = standsTo(model.arrays, rr * G.w + cc);
    if (k === 1 && top && top[rr * G.w + cc] - t >= 0.9) over.push(top[rr * G.w + cc] - t);
    tops[r * w + c] = Number.isFinite(t) && t > 0 ? Math.min(254, Math.round(t * 10)) : 0;
  }
  over.sort((a, b) => a - b);
  return { cellM, i0, j0, w, h, kinds, tops, vtops, ground: gnd ? ground : null, groundBaseM, crowned: { n: over.length, m: over.length ? over[over.length >> 1] : 0 } };
}

export async function sql(statement, params = []) {
  const token = process.env.CLOUDFLARE_API_TOKEN, h = { Authorization: `Bearer ${token}`, 'Content-Type': 'application/json' };
  const acct = await account(token);
  const j = await (await fetch(`${API}/accounts/${acct}/d1/database?name=lawn-mapper`, { headers: h })).json();
  const id = (j.result || []).find((d) => d.name === 'lawn-mapper')?.uuid;
  if (!id) throw new Error('the main database could not be found');
  for (let t = 0; t < 4; t++) {
    if (t) await new Promise((ok) => setTimeout(ok, 3000 * t));
    const r = await fetch(`${API}/accounts/${acct}/d1/database/${id}/query`, { method: 'POST', headers: h, body: JSON.stringify({ sql: statement, params }) }).catch(() => null);
    const q = r ? await r.json().catch(() => null) : null;
    if (q?.success) return q.result?.[0]?.results || [];
  }
  throw new Error('the main database would not answer (asked four times)');
}

/**
 * THE MAP'S LIDAR MODEL, OR WHY THERE IS NONE (2026-12-25). A file the store would not hand over tonight is NOT "no lidar": the map would be made without its lidar and kept
 * over the good one, with a green run. So: { model } | { none: 'why' } for what is truly so, and a throw for whatever could not be read (the database, the file, one of its
 * parts, or a file that does not open). main() then ends with 3 and the update stops, as it does for the map's reference.
 * rowOf(key) -> { user_id, lng, lat } or nothing; read(name) -> bytes, null when there is no such file, or a throw.
 */
export async function lidarOf(key, { rowOf, read }) {
  if (!key) return { none: 'the walk names no map' };
  const row = await rowOf(key);
  if (!row || !Number.isFinite(row.lng)) return { none: 'the walk\'s map is not a signed-in map' };
  const prefix = `models/user/${row.user_id}/${createHash('sha256').update(key).digest('hex')}/shade`;
  const fromBucket = async (u) => {
    const part = /[?&]part=(\d+)/.exec(u)?.[1], bytes = await read(part ? `${prefix}.${part}.bin` : `${prefix}.bin`);
    return bytes ? { ok: true, status: 200, arrayBuffer: async () => bytes.buffer.slice(bytes.byteOffset, bytes.byteOffset + bytes.byteLength) } : { ok: false, status: 404 };
  };
  const model = await loadModel(fromBucket, 'model');
  return model?.arrays?.kind ? { model, row } : { none: 'the map has no lidar model: open it in the shade map once, if there is public lidar over it' };
}

/** The month the laser flew over, 'YYYY-MM', or null. Said, never a gate: `at` is the day the shade map built the file, and a ten-year-old flight built yesterday read as new. */
export function flownOf(meta) {
  const f = meta?.lidar?.flown, d = f ? new Date(f.mid ?? f.start ?? f.end ?? NaN) : null;
  return d && Number.isFinite(d.getTime()) && d.getFullYear() > 1990 ? d.toISOString().slice(0, 7) : null;
}

/**
 * THE SAME FILE WITH ITS HOUSES TAKEN OUT (2026-12-25, docs/TWIN-TUNING.md 6.72): what a flight from before the houses were built would have said. For the bench alone (tune-make.sh lidar=nohouses): the
 * squares of kind 1 go to 0 and their tops with them; the ground, the plants' tops and the low structures stay. The true file is kept aside, to judge by.
 */
export function withoutHouses(f) {
  const kinds = new Uint8Array(inflateSync(Buffer.from(f.kinds, 'base64'))), tops = new Uint8Array(inflateSync(Buffer.from(f.tops, 'base64'))); let gone = 0;
  for (let i = 0; i < kinds.length; i++) if (kinds[i] === 1) { kinds[i] = 0; tops[i] = 0; gone++; }
  const enc = (a) => deflateSync(Buffer.from(a), { level: 9 }).toString('base64');
  return { file: { ...f, kinds: enc(kinds), tops: enc(tops), pretended: 'the lidar\'s buildings taken out, for the bench alone' }, gone };
}

async function main() {
  if (process.argv[2] === '--without-houses') {
    const { file, gone } = withoutHouses(JSON.parse(readFileSync(process.argv[3], 'utf8'))); writeFileSync(process.argv[4], JSON.stringify(file));
    console.log(`  PRETENDED: the lidar's houses taken out, ${gone.toLocaleString('en-US')} sq ft of them; its ground, its plants and its low structures kept.`); return;
  }
  const [dir, out] = process.argv.slice(2);
  if (!dir || !out) throw new Error('a twin dir and an out file');
  let key = null;
  try { key = JSON.parse(readFileSync(join(dir, 'meta.json'), 'utf8')).map || null; } catch { key = null; }
  const { model, row, none } = await lidarOf(key, { rowOf: async (k) => (await sql('SELECT user_id, lng, lat FROM maps WHERE key = ? LIMIT 1', [k]))[0], read: (name) => readObject(CORPUS_BUCKET, name) });
  if (none) { console.log(`  THE LIDAR'S BUILT THINGS: none read (${none}).`); return; }
  const g = lidarOnSquares(model, [row.lng, row.lat]);
  const enc = (a) => deflateSync(Buffer.from(a.buffer, a.byteOffset, a.byteLength), { level: 9 }).toString('base64');
  let nb = 0, ns = 0;
  for (const k of g.kinds) { if (k === 1) nb++; else if (k === 4) ns++; }
  writeFileSync(out, JSON.stringify({ v: 1, cellM: g.cellM, i0: g.i0, j0: g.j0, w: g.w, h: g.h, enc: 'zlib+base64', lidarAt: model.meta.at || null, ...(flownOf(model.meta) ? { flown: flownOf(model.meta) } : {}),
    what: 'the shade map\'s lidar kinds on the map\'s 1 ft squares, rows south to north: 1 building, 4 low structure (structures.js), 0 neither; tops in decimetres over the ground',
    kinds: enc(g.kinds), tops: enc(g.tops), vtops: enc(g.vtops),
    ...(g.ground ? { ground: enc(g.ground), groundBaseM: g.groundBaseM, groundWhat: 'the lidar model\'s ground on the same squares: Int16 little-endian, centimetres over groundBaseM (absolute metres), -32768 none' } : {}) }));
  console.log(`  THE LIDAR'S BUILT THINGS, for the walks to check: buildings ${nb.toLocaleString('en-US')} sq ft, low structures ${ns.toLocaleString('en-US')} sq ft (the shade map's lidar model of ${String(model.meta.at || '').slice(0, 10) || 'unknown date'}, flown ${flownOf(model.meta) || 'on a day the file does not say'}). A building's height: ${turnedBack('rooftop') ? 'its highest return, a tree over it included (TUNE_OLD rooftop)' : !model.arrays.roof ? 'its highest return, a tree over it included (a model made before the roofs\' own heights)' : g.crowned.n ? `its roof's; ${g.crowned.n.toLocaleString('en-US')} sq ft of roof stand under a tree ${(g.crowned.m * 3.28084).toFixed(0)} ft higher in the middle, whose height they were given until 2026-12-23` : 'its roof\'s; no roof stands under a tree'}.`);
}

// (by its name, not its path: run through a linked folder, as the bench does, the two differ, and it ended well having done nothing)
if (process.argv[1]?.endsWith('lidar-built.mjs')) main().catch((e) => { console.log(`  THE LIDAR'S BUILT THINGS: COULD NOT BE READ (${String(e?.message || e).replace(/models\/\S+/g, 'the file').slice(0, 120)}). That is not the same as none: nothing is made without them.`); process.exitCode = 3; });
