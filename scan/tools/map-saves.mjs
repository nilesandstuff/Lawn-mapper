/**
 * WHICH SAVE A WALK'S MAP IS, AND IS ANYTHING LEFT OUT PAST ITS LINE? (core session, 2026-12-23). The owner, that day: "I'm not sure which save the
 * AR is tied to. So basically, don't limit anything to just the parcel." The walks' map and the same owner's other saves near it, each by
 * the size of its lot and of the lawn traced on it; how much of what the walks stood on lies past the save's line; and how much lies past the
 * lidar model's edge, which is all that can truly be lost.
 *
 *   node scan/tools/map-saves.mjs <folder holding the walk's meta.json> [surfaces-map.json] [lidar-built.mjs's json]
 *
 * Sizes, counts and distances only: no names, no places.
 */
import { existsSync, readFileSync } from 'node:fs';
import { join } from 'node:path';
import { inflateSync } from 'node:zlib';
import { ringsOf } from '../lib/photo.js';
import { toLocal } from '../lib/frames.js';
import { areaOf } from '../lib/outline.js';
import { sql } from './lidar-built.mjs';

export const inside = (rings, x, y) => { let c = false; for (const r of rings) for (let i = 0, j = r.length - 1; i < r.length; j = i++) if ((r[i][1] > y) !== (r[j][1] > y) && x < (r[j][0] - r[i][0]) * (y - r[i][1]) / (r[j][1] - r[i][1]) + r[i][0]) c = !c; return c; };
const num = (v) => Math.round(v).toLocaleString('en-US'), area = (rings) => rings.reduce((a, r) => a + Math.abs(areaOf(r)), 0);
const read = (s) => { try { return JSON.parse(s); } catch { return null; } };
const sizes = (m, at) => { const lot = m?.parcel ? ringsOf([m.parcel]).map((r) => r.map((p) => toLocal(at, p))) : [], lawn = ringsOf(m?.shapes || []).map((r) => r.map((p) => toLocal(at, p))); return { lot, said: `${lot.length ? `a lot of ${(area(lot) / 4046.86).toFixed(2)} acres` : 'no lot line'}, ${num(area(lawn) * 10.764)} sq ft of lawn traced` }; };

async function main() {
  const [dir, mapFile, lidFile] = process.argv.slice(2), key = read(readFileSync(join(dir, 'meta.json'), 'utf8'))?.map;
  if (!key) throw new Error('the walk names no map');
  const row = (await sql('SELECT user_id, lng, lat, payload FROM maps WHERE key = ? LIMIT 1', [key]))[0]; if (!row) throw new Error('the walk\'s map is not a signed-in map');
  const at = [row.lng, row.lat], me = sizes(read(row.payload), at); console.log(`THE SAVE THE WALKS ARE TIED TO: ${me.said}.`);
  const more = (await sql('SELECT key, lng, lat, payload FROM maps WHERE user_id = ? AND key != ? AND abs(lat - ?) < 0.005 AND abs(lng - ?) < 0.007', [row.user_id, key, row.lat, row.lng])) || [];
  for (const o of more) { const d = Math.hypot(...toLocal(at, [o.lng, o.lat])); console.log(`  another save of the same owner, its middle ${num(d * 3.281)} ft away: ${sizes(read(o.payload), at).said}.`); }
  if (!more.length) console.log('  no other save of the same owner near it.');
  if (!mapFile || !existsSync(mapFile)) return;
  const m = read(readFileSync(mapFile, 'utf8')), g = new Uint16Array(new Uint8Array(inflateSync(Buffer.from(m.ground, 'base64'))).buffer), lid = lidFile && existsSync(lidFile) ? read(readFileSync(lidFile, 'utf8')) : null; let n = 0, past = 0, off = 0;
  for (let k = 0; k < m.w * m.h; k++) {
    if (g[k] === (m.groundNotSeen ?? 65535)) continue;
    n++; const c = k % m.w + m.i0, r = Math.floor(k / m.w) + m.j0; if (me.lot.length && !inside(me.lot, (c + .5) * m.cellM, (r + .5) * m.cellM)) past++;
    if (lid && (c < lid.i0 || r < lid.j0 || c >= lid.i0 + lid.w || r >= lid.j0 + lid.h)) off++;
  }
  console.log(`WHAT THE WALKS STOOD ON: ${num(n)} squares of ${(m.cellM * 3.281).toFixed(1)} ft, ${me.lot.length ? `${num(past)} (${Math.round(100 * past / Math.max(1, n))}%) past the save's lot line, all kept` : 'no line to be past'}${lid ? `; ${num(off)} past the edge of the lidar model, which is ${num(lid.w * lid.cellM * 3.281)} x ${num(lid.h * lid.cellM * 3.281)} ft` : ''}.`);
}
if (process.argv[1]?.endsWith('map-saves.mjs')) main().catch((e) => { console.log(`The saves: ${String(e.message).slice(0, 160)}`); process.exit(1); });
