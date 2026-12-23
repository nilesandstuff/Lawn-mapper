/**
 * THE WALKS' GROUND SET ON THE LIDAR'S, AT THE MAP'S UPDATE (core session, 2026-12-02; the owner: "I do think you should
 * standardize the ground fixing... So I want it to be cohesive"). The rule is public/lib/walk-ground.js and nowhere
 * else; this only brings it the two grounds on the same squares and keeps what it says:
 *
 *   node scan/tools/ground-fix.mjs <surfaces-map.json> <lidar file of lidar-built.mjs> [--laid <lay-walks.sh's laid.txt>]
 *
 * It writes `groundFix` into surfaces-map.json beside `ground` (and so into the cover, surfaces-keep.mjs):
 *   { v, zeroM, n, within50M, within80M, within95M, lidarAt, by }
 * zeroM: add it to `ground` / 100 for metres above the lidar's own zero (its datum). A reader may take that, or fix
 * the ground again on its own lidar with the same module; it may not fix it another way. Counts and inches only are
 * printed.
 */
import { readFileSync, writeFileSync, existsSync } from 'node:fs';
import { inflateSync } from 'node:zlib';
import { deflateSync } from 'node:zlib';
import { dirname, join } from 'node:path';
import { walkGroundM, fixWalkGround, fuseGround, poolPasses, WALK_GROUND_V } from '../../public/lib/walk-ground.js';

/* IS THE WALKS' GROUND TO BE BELIEVED OVER THE LIDAR'S? As a WHOLE LOT, no (docs/SCAN-PLAN.md 159): this switch stays
   off for a map with no passes kept. Since 2026-12-08 (docs/SCAN-PLAN.md 186) the belief is a SQUARE'S: where the map's
   update kept the walks' passes (ground-passes.json), pooledGround below writes the ground with `groundTrust`, and the
   fix says believed when BELIEVED_SQUARES or more are. fuseGround takes the trust and leaves the lidar's ground
   everywhere else. */
export const BELIEVED = false;
export const BELIEVED_SQUARES = 50;
export const AGREE_M = 0.05;      // 2 in: two passes this close are one ground

/** How the walks are held on the lidar before they are pooled (walk-ground.js `held`): in squares, as ever, unless a trial asks: TUNE_NEW=oneheight,
 *  by one number a walk; TUNE_NEW=allheight, by one for all (docs/TWIN-TUNING.md 6.20). */
export const heldBy = (env = process.env.TUNE_NEW) => { const w = (env || '').split(/[\s,]+/); return w.includes('allheight') ? 'all' : w.includes('oneheight') ? 'walk' : 'squares'; };
/** The walks laid on one another, heights and all (lay-walks.sh's laid.txt, a walk a line; --laid <file>): those are held by one number together
 *  and only the others as heldBy says. TUNE_OLD=groundsquares: none, whatever the file says. */
export const laidOf = (file, old = process.env.TUNE_OLD) => { if (!file || !existsSync(file) || (old || '').split(/[\s,]+/).includes('groundsquares')) return new Set(); return new Set(readFileSync(file, 'utf8').split(/\s+/).filter((x) => /^\d+$/.test(x))); };

const unb = (s, T) => { const b = inflateSync(Buffer.from(s, 'base64')); return new T(b.buffer.slice(b.byteOffset, b.byteOffset + b.byteLength)); };

/** The passes file of surfaces.py and the lidar file -> what goes into the map's file, or null. */
export function pooledGround(passes, map, lid, laid = new Set()) {
  if (!passes?.walks?.length || !lid?.ground || passes.w !== map.w || passes.h !== map.h || passes.i0 !== map.i0 || passes.j0 !== map.j0) return null;
  if (Math.abs((map.cellM || 0) - (lid.cellM || 0)) > 1e-6) return null;
  const lidar = lidarOnMapSquares(lid, map);
  const walks = passes.walks.map((d) => ({ ...(d.walk && laid.has(String(d.walk)) ? { laid: true } : {}), k: unb(d.k, Int32Array), z: unb(d.z, Float32Array), ...(d.sk ? { sk: unb(d.sk, Int32Array), sz: unb(d.sz, Float32Array) } : {}) }));
  const p = poolPasses(walks, lidar, map.w, map.h, { agreeM: AGREE_M, held: heldBy() });
  if (!p.passed) return null;
  let lo = Infinity; for (const v of p.ground) if (Number.isFinite(v) && v < lo) lo = v;
  const baseM = Math.floor(lo * 100) / 100, n = map.w * map.h, cm = new Uint16Array(n).fill(65535), d = [];
  for (let k = 0; k < n; k++) {
    const v = p.ground[k]; if (!Number.isFinite(v)) continue;
    cm[k] = Math.max(0, Math.min(65534, Math.round((v - baseM) * 100)));
    if (p.trust[k] && Number.isFinite(lidar[k])) d.push(Math.abs(v - lidar[k]));
  }
  d.sort((x, y) => x - y);
  const at = (q) => (d.length ? d[Math.min(d.length - 1, Math.round((d.length - 1) * q))] : NaN);
  return { ...p, baseM, cm, lidar50M: at(0.5), lidar80M: at(0.8), lidar95M: at(0.95), walks: walks.length, laid: walks.filter((x) => x.laid).length, byStretches: walks.filter((x) => x.sk).length };
}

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
  const args = process.argv.slice(2), li = args.indexOf('--laid'), laid = laidOf(li >= 0 ? args.splice(li, 2)[1] : null), [mapFile, lidFile] = args;
  if (!mapFile || !existsSync(mapFile)) { console.log('     THE GROUND, SET ON THE LIDAR\'S: no map file.'); return; }
  const map = JSON.parse(readFileSync(mapFile, 'utf8'));
  const lid = lidFile && existsSync(lidFile) ? JSON.parse(readFileSync(lidFile, 'utf8')) : null;
  const inch = (m) => (m * 39.37).toFixed(1), num = (v) => v.toLocaleString('en-US');
  const pf = join(dirname(mapFile), 'ground-passes.json');
  const pg = existsSync(pf) ? pooledGround(JSON.parse(readFileSync(pf, 'utf8')), map, lid, laid) : null;
  if (pg) {
    const believed = pg.believed >= BELIEVED_SQUARES;
    map.ground = deflateSync(Buffer.from(pg.cm.buffer), { level: 9 }).toString('base64'); map.groundNotSeen = 65535;
    map.groundTrust = deflateSync(Buffer.from(pg.trust.buffer), { level: 9 }).toString('base64');
    map.groundWhat = 'ground: TWO bytes a square (little-endian), rows south to north: the walks\' ground in centimetres over groundFix.zeroM, which is metres in the lidar\'s own datum; 65535 where no walk stood. '
      + (pg.laid >= 2 ? `${pg.laid} walks were laid on one another, heights and all (scan/tools/walk_graph.py), and set on the lidar by one number together; any other walk's slow wander was held on it by itself (public/lib/walk-ground.js)` : 'Each walk\'s slow wander was held on the lidar by itself (public/lib/walk-ground.js holdDrift)') + ' and the walks then pooled (poolPasses). groundTrust: ONE byte a square: how many separate passes (walks, or stretches of a walk) '
      + 'stand behind it there (agreeing within 2 in, or four or more pinning their middle to an inch); 0 = not believed, take the lidar\'s ground. Fuse with fuseGround(walkGroundM(ground), lidar, w, h, { ok: true, offsetM: groundFix.zeroM, believed: groundFix.believed }, { trust: groundTrust }) and no other way. '
      + 'Every other height in these files is over the ground under it.';
    map.groundFix = { v: 2, zeroM: pg.baseM, n: pg.believed, passed: pg.passed, twice: pg.twice, agreeM: AGREE_M, bandM: +(pg.bandM || 0).toFixed(3),
      within50M: +pg.lidar50M.toFixed(3), within80M: +pg.lidar80M.toFixed(3), within95M: +pg.lidar95M.toFixed(3), lidarAt: lid.lidarAt || null,
      held: heldBy(), laid: pg.laid,
      by: `public/lib/walk-ground.js poolPasses: ${pg.laid >= 2 ? `${pg.laid} walks laid on one another and set on the lidar by one number, any other` : 'each walk'} held on the lidar by itself, a square believed where two passes or more agree within agreeM`,
      believed, why: believed ? '' : `only ${pg.believed} squares where two passes agree` };
    writeFileSync(mapFile, JSON.stringify(map));
    const h = pg.passes || [], share = (a) => `${Math.round(100 * a / Math.max(1, pg.passed))}%`;
    console.log(`     THE WALKS' GROUND, BELIEVED A SQUARE AT A TIME (public/lib/walk-ground.js poolPasses): ${pg.walks} walks (${pg.byStretches} read a stretch at a time${pg.laid >= 2 ? `; ${pg.laid} laid on one another and set on the lidar by one number together` : ''}); ${num(pg.passed)} squares stood on, ${num(pg.twice)} by two passes or more, `
      + `${num(pg.believed)} BELIEVED (${share(pg.believed)}): ${num(pg.believed - (pg.byMany || 0))} where two thirds of the passes lie within 2.0 in of one another, ${num(pg.byMany || 0)} where four passes or more scatter but pin their middle to an inch. `
      + `${believed ? 'The fused ground takes the walks\' there and the lidar\'s elsewhere.' : 'Too few: the lidar\'s ground stays.'}`);
    console.log(`       HOW OFTEN A SQUARE WAS PASSED (a pass = a walk, or a ten-second stretch of one): once ${num(h[1] || 0)}, twice ${num(h[2] || 0)}, 3 ${num(h[3] || 0)}, 4-5 ${num((h[4] || 0) + (h[5] || 0))}, 6-10 ${num(h.slice(6, 11).reduce((x, y) => x + y, 0))}, 11 or more ${num(h[11] || 0)}.`);
    if (pg.onePass?.n) console.log(`       WHAT ONE PASS IS WORTH (each pass against the middle of the others, where three or more passed; ${num(pg.onePass.n)} passes): off by ${inch(pg.onePass.m50)} in in the middle, ${inch(pg.onePass.m80)} in on 80%, ${inch(pg.onePass.m95)} in on 95%.`);
    if (pg.halves?.n) console.log(`       THE WALKS AGAINST THEMSELVES (believed squares of four passes or more, every other pass against the rest; ${num(pg.halves.n)} squares): the two halves lie ${inch(pg.halves.m50)} in apart in the middle, ${inch(pg.halves.m80)} in on 80%, ${inch(pg.halves.m95)} in on 95%.`);
    console.log(`       A LOOSE CHECK, not a rule (the lidar is good to about 4 in and averages each 1 m square): the believed squares lie from the lidar's ${inch(pg.lidar50M)} in in the middle, within ${inch(pg.lidar80M)} in on 80%, ${inch(pg.lidar95M)} in on 95%.`);
    return;
  }
  const g = groundFixOf(map, lid);
  if (!g) { console.log(`     THE GROUND, SET ON THE LIDAR'S: not done (${!map.ground ? 'the map has no ground of its own' : 'the lidar file has no ground: the map\'s lidar model is from before it was kept'}).`); return; }
  if (!g.fix.ok) { console.log(`     THE GROUND, SET ON THE LIDAR'S: not done (${g.fix.why}).`); return; }
  map.groundFix = { v: WALK_GROUND_V, zeroM: +g.fix.offsetM.toFixed(3), n: g.fix.n, within50M: +g.fix.within50M.toFixed(3), within80M: +g.fix.within80M.toFixed(3), within95M: +g.fix.within95M.toFixed(3),
    lidarAt: lid.lidarAt || null, by: 'public/lib/walk-ground.js fixWalkGround: the middle of (lidar - walk) over the squares both have',
    believed: BELIEVED, why: BELIEVED ? '' : 'not to be fused yet: measured 2026-12-02 (docs/SCAN-PLAN.md 159), the walks do not agree with each other on where the lidar is wrong' };
  writeFileSync(mapFile, JSON.stringify(map));
  console.log(`     THE GROUND, SET ON THE LIDAR'S (public/lib/walk-ground.js): ${g.fix.n.toLocaleString('en-US')} squares both have; the walks' ground then lies from the lidar's ${inch(g.fix.within50M)} in in the middle, within ${inch(g.fix.within80M)} in on 80% and ${inch(g.fix.within95M)} in on 95%; ${BELIEVED ? 'fused,' : 'NOT TO BE FUSED YET (the walks do not agree on where the lidar is wrong); were it,'} ${g.walked.toLocaleString('en-US')} squares ${BELIEVED ? 'are' : 'would be'} the walks' and ${g.eased.toLocaleString('en-US')} ${BELIEVED ? 'lean' : 'would lean'} on them.`);
}
if (process.argv[1] && process.argv[1].endsWith('ground-fix.mjs')) main();
