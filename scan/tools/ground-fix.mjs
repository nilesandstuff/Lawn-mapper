/**
 * THE WALKS' GROUND SET ON THE LIDAR'S, AT THE MAP'S UPDATE (core session, 2026-12-02; the owner: "I do think you should
 * standardize the ground fixing... So I want it to be cohesive"). The rule is public/lib/walk-ground.js and nowhere
 * else; this only brings it the two grounds on the same squares and keeps what it says:
 *
 *   node scan/tools/ground-fix.mjs <surfaces-map.json> <lidar file of lidar-built.mjs>
 *
 * It writes `groundFix` into surfaces-map.json beside `ground` (and so into the cover, surfaces-keep.mjs):
 *   { v, zeroM, n, within50M, within80M, within95M, lidarAt, by }
 * zeroM: add it to `ground` / 100 for metres above the lidar's own zero (its datum). A reader may take that, or fix
 * the ground again on its own lidar with the same module; it may not fix it another way. Counts and inches only are
 * printed.
 */
import { readFileSync, writeFileSync, existsSync } from 'node:fs';
import { inflateSync } from 'node:zlib';
import { walkGroundM, fixWalkGround, fuseGround, WALK_GROUND_V } from '../../public/lib/walk-ground.js';

/* IS THE WALKS' GROUND TO BE BELIEVED OVER THE LIDAR'S? Not yet (docs/SCAN-PLAN.md 159). This is the one switch: every
   fix kept with a map carries it, and public/lib/walk-ground.js fuseGround fuses nothing while it is false. */
export const BELIEVED = false;

/** The lidar file's ground (Int16 cm over groundBaseM, -32768 none) on the map file's squares -> Float32Array metres, NaN none. */
export function lidarOnMapSquares(lid, map) {
  const out = new Float32Array(map.w * map.h).fill(NaN);
  if (!lid?.ground) return out;
  const b = inflateSync(Buffer.from(lid.ground, 'base64')), q = new Int16Array(b.buffer, b.byteOffset, b.byteLength >> 1), base = Number(lid.groundBaseM) || 0;
  for (let r = 0; r < map.h; r++) {
    const rr = r + map.j0 - lid.j0; if (rr < 0 || rr >= lid.h) continue;
    for (let c = 0; c < map.w; c++) {
      const cc = c + map.i0 - lid.i0; if (cc < 0 || cc >= lid.w) continue;
      const v = q[rr * lid.w + cc]; if (v > -32768) out[r * map.w + c] = v / 100 + base;
    }
  }
  return out;
}

export function groundFixOf(map, lid) {
  if (!map?.ground || !lid?.ground) return null;
  if (Math.abs((map.cellM || 0) - (lid.cellM || 0)) > 1e-6) return null;      // the two files are on the same squares by construction
  const walk = walkGroundM(inflateSync(Buffer.from(map.ground, 'base64')), map.w, map.h, map.groundNotSeen ?? 65535);
  const lidar = lidarOnMapSquares(lid, map);
  const fix = fixWalkGround(walk, lidar);
  const fused = fuseGround(walk, lidar, map.w, map.h, fix);      // what WOULD be fused, for the count: the fix kept says believed or not
  return { fix, walked: fused.walked, eased: fused.eased };
}

function main() {
  const [mapFile, lidFile] = process.argv.slice(2);
  if (!mapFile || !existsSync(mapFile)) { console.log('     THE GROUND, SET ON THE LIDAR\'S: no map file.'); return; }
  const map = JSON.parse(readFileSync(mapFile, 'utf8'));
  const lid = lidFile && existsSync(lidFile) ? JSON.parse(readFileSync(lidFile, 'utf8')) : null;
  const g = groundFixOf(map, lid);
  if (!g) { console.log(`     THE GROUND, SET ON THE LIDAR'S: not done (${!map.ground ? 'the map has no ground of its own' : 'the lidar file has no ground: the map\'s lidar model is from before it was kept'}).`); return; }
  const inch = (m) => (m * 39.37).toFixed(1);
  if (!g.fix.ok) { console.log(`     THE GROUND, SET ON THE LIDAR'S: not done (${g.fix.why}).`); return; }
  map.groundFix = { v: WALK_GROUND_V, zeroM: +g.fix.offsetM.toFixed(3), n: g.fix.n, within50M: +g.fix.within50M.toFixed(3), within80M: +g.fix.within80M.toFixed(3), within95M: +g.fix.within95M.toFixed(3),
    lidarAt: lid.lidarAt || null, by: 'public/lib/walk-ground.js fixWalkGround: the middle of (lidar - walk) over the squares both have',
    believed: BELIEVED, why: BELIEVED ? '' : 'not to be fused yet: measured 2026-12-02 (docs/SCAN-PLAN.md 159), the walks do not agree with each other on where the lidar is wrong' };
  writeFileSync(mapFile, JSON.stringify(map));
  console.log(`     THE GROUND, SET ON THE LIDAR'S (public/lib/walk-ground.js): ${g.fix.n.toLocaleString('en-US')} squares both have; the walks' ground then lies from the lidar's ${inch(g.fix.within50M)} in in the middle, within ${inch(g.fix.within80M)} in on 80% and ${inch(g.fix.within95M)} in on 95%; ${BELIEVED ? 'fused,' : 'NOT TO BE FUSED YET (the walks do not agree on where the lidar is wrong); were it,'} ${g.walked.toLocaleString('en-US')} squares ${BELIEVED ? 'are' : 'would be'} the walks' and ${g.eased.toLocaleString('en-US')} ${BELIEVED ? 'lean' : 'would lean'} on them.`);
}
if (process.argv[1] && process.argv[1].endsWith('ground-fix.mjs')) main();
