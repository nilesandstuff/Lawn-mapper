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
 *  by one number a walk; TUNE_NEW=allheight, by one for all (docs/TWIN-TUNING.md 6.20); TUNE_NEW=bytime, by the walks' own crossings, a height a ten-second stretch (docs/LIDAR-GATES.md row 13). */
export const heldBy = (env = process.env.TUNE_NEW) => { const w = (env || '').split(/[\s,]+/); return w.includes('bytime') ? 'time' : w.includes('allheight') ? 'all' : w.includes('oneheight') ? 'walk' : 'squares'; };
/** THE WALKS' GROUND WHERE THE LIDAR HAS NONE (2026-12-25, docs/LIDAR-GATES.md row 14; walk-ground.js `alone`): under a house taken down since the flight and past the end of the lidar's file it is kept,
 *  and said; and too few squares two passes agree on (BELIEVED_SQUARES) are said in the log and no bar. On trial: TUNE_NEW=groundalone. */
export const aloneOf = (env = process.env.TUNE_NEW) => (env || '').split(/[\s,]+/).includes('groundalone');
/** The walks laid on one another, heights and all (lay-walks.sh's laid.txt, a walk a line; --laid <file>): those are held by one number together
 *  and only the others as heldBy says. TUNE_OLD=groundsquares: none, whatever the file says. */
export const laidOf = (file, old = process.env.TUNE_OLD) => { if (!file || !existsSync(file) || (old || '').split(/[\s,]+/).includes('groundsquares')) return new Set(); return new Set(readFileSync(file, 'utf8').split(/\s+/).filter((x) => /^\d+$/.test(x))); };

/** ONE WALK'S PASSES -> the walks poolPasses is given. Of a laid walk, the passes of a part that NOTHING TIED TO THE OTHER WALKS (`loose`, a byte a pass:
 *  surfaces.py) are a walk by themselves, held as an unlaid one is: the graph left that part where it was, and its height only follows the part beside it across a
 *  jump of the phone's, so the one number of the laid ones is not its (docs/TWIN-TUNING.md 6.30). TUNE_OLD=groundparts: one walk, as it was. */
export function splitLoose(d, laid, old = process.env.TUNE_OLD) {
  const isLaid = !!(d.walk && laid.has(String(d.walk))), all = { ...(isLaid ? { laid: true } : {}), k: unb(d.k, Int32Array), z: unb(d.z, Float32Array), ...(d.sk ? { sk: unb(d.sk, Int32Array), sz: unb(d.sz, Float32Array), ...(d.ss ? { ss: unb(d.ss, Int32Array) } : {}) } : {}) };      // (ss: which ten-second stretch each pass is of, where surfaces.py wrote it: `bytime` wants it)
  if (!isLaid || !d.loose || !all.sk || (old || '').split(/[\s,]+/).includes('groundparts')) return [all];
  const L = unb(d.loose, Uint8Array); if (L.length !== all.sk.length || !L.some((x) => x)) return [all];
  return [0, 1].map((b) => {
    const at = new Map(), sk = [], sz = [], ss = []; for (let i = 0; i < L.length; i++) if ((L[i] ? 1 : 0) === b) { sk.push(all.sk[i]); sz.push(all.sz[i]); if (all.ss) ss.push(all.ss[i]); if (!at.has(all.sk[i])) at.set(all.sk[i], []); at.get(all.sk[i]).push(all.sz[i]); }
    const k = [...at.keys()].sort((p, q) => p - q), mid = (v) => { v.sort((p, q) => p - q); const h = v.length >> 1; return v.length % 2 ? v[h] : (v[h - 1] + v[h]) / 2; };
    return { ...(b ? { loose: true } : { laid: true }), k: Int32Array.from(k), z: Float32Array.from(k, (x) => mid(at.get(x))), sk: Int32Array.from(sk), sz: Float32Array.from(sz), ...(all.ss ? { ss: Int32Array.from(ss) } : {}) };
  }).filter((x) => x.sk.length);
}

const unb = (s, T) => { const b = inflateSync(Buffer.from(s, 'base64')); return new T(b.buffer.slice(b.byteOffset, b.byteOffset + b.byteLength)); };

/** The passes file of surfaces.py and the lidar file -> what goes into the map's file, or null. */
export function pooledGround(passes, map, lid, laid = new Set()) {
  if (!passes?.walks?.length || !lid?.ground || passes.w !== map.w || passes.h !== map.h || passes.i0 !== map.i0 || passes.j0 !== map.j0) return null;
  if (Math.abs((map.cellM || 0) - (lid.cellM || 0)) > 1e-6) return null;
  const lidar = lidarOnMapSquares(lid, map);
  const parts = passes.walks.map((d) => splitLoose(d, laid)), walks = parts.flat(), whose = parts.flatMap((x, i) => x.map(() => i)), loose = walks.filter((x) => x.loose);
  const p = poolPasses(walks, lidar, map.w, map.h, { agreeM: AGREE_M, held: heldBy(), tell: true, ...(aloneOf() ? { alone: true } : {}) });
  if (!p.passed) return null;
  // EACH WALK (and each walk's loose parts) AGAINST THE OTHERS: its passes, as they were held, less the middle of the OTHER walks' on the same square
  const stand = walks.map(() => []); p.held.forEach((L) => { if (L) for (let i = 0; i < L.length; i += 2) { const o = []; for (let j = 0; j < L.length; j += 2) if (whose[L[j]] !== whose[L[i]]) o.push(L[j + 1]); if (o.length) { o.sort((x, y) => x - y); const h = o.length >> 1; stand[L[i]].push(L[i + 1] - (o.length % 2 ? o[h] : (o[h - 1] + o[h]) / 2)); } } });
  let lo = Infinity; for (const v of p.ground) if (Number.isFinite(v) && v < lo) lo = v;
  let alone = 0; if (aloneOf()) for (let k = 0; k < p.ground.length; k++) if (Number.isFinite(p.ground[k]) && !Number.isFinite(lidar[k])) alone++;
  const baseM = Math.floor(lo * 100) / 100, n = map.w * map.h, cm = new Uint16Array(n).fill(65535), d = [];
  for (let k = 0; k < n; k++) {
    const v = p.ground[k]; if (!Number.isFinite(v)) continue;
    cm[k] = Math.max(0, Math.min(65534, Math.round((v - baseM) * 100)));
    if (p.trust[k] && Number.isFinite(lidar[k])) d.push(Math.abs(v - lidar[k]));
  }
  d.sort((x, y) => x - y);
  const at = (q) => (d.length ? d[Math.min(d.length - 1, Math.round((d.length - 1) * q))] : NaN);
  return { ...p, ...(aloneOf() ? { alone } : {}), baseM, cm, lidar50M: at(0.5), lidar80M: at(0.8), lidar95M: at(0.95), walks: passes.walks.length, laid: walks.filter((x) => x.laid).length, byStretches: passes.walks.filter((x) => x.sk).length, loose: loose.length, loosePasses: loose.reduce((n, x) => n + x.sk.length, 0),
    against: stand.map((v, i) => { const s = v.sort((x, y) => x - y), a = v.map(Math.abs).sort((x, y) => x - y); return { walk: passes.walks[whose[i]].walk, how: walks[i].laid ? 'laid' : walks[i].loose ? 'its parts nothing tied' : 'not laid', n: s.length, mid: s[s.length >> 1], m80: a[Math.min(a.length - 1, Math.round((a.length - 1) * 0.8))] }; }) };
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
  // a lot with no lidar ('-', as plants.py and surfaces.py have it): there is nothing to set the walks' ground on, so no height above the sea and nothing a reader could believe; the map file stays as it is, its ground the walks' own shape
  if (lidFile === '-') { console.log('     THE GROUND, SET ON THE LIDAR\'S: not done (no lidar here: the walks\' ground stays a shape of its own, believed by no other map).'); return; }
  const map = JSON.parse(readFileSync(mapFile, 'utf8'));
  const lid = lidFile && existsSync(lidFile) ? JSON.parse(readFileSync(lidFile, 'utf8')) : null;
  const inch = (m) => (m * 39.37).toFixed(1), num = (v) => v.toLocaleString('en-US');
  const pf = join(dirname(mapFile), 'ground-passes.json');
  const pg = existsSync(pf) ? pooledGround(JSON.parse(readFileSync(pf, 'utf8')), map, lid, laid) : null;
  if (pg) {
    const byAlone = aloneOf(), believed = byAlone ? pg.believed > 0 || pg.alone > 0 : pg.believed >= BELIEVED_SQUARES;
    map.ground = deflateSync(Buffer.from(pg.cm.buffer), { level: 9 }).toString('base64'); map.groundNotSeen = 65535;
    map.groundTrust = deflateSync(Buffer.from(pg.trust.buffer), { level: 9 }).toString('base64');
    map.groundWhat = 'ground: TWO bytes a square (little-endian), rows south to north: the walks\' ground in centimetres over groundFix.zeroM, which is metres in the lidar\'s own datum; 65535 where no walk stood. '
      + (pg.laid >= 2 ? `${pg.laid} walks were laid on one another, heights and all (scan/tools/walk_graph.py), and set on the lidar by one number together; any other walk's slow wander was held on it by itself (public/lib/walk-ground.js)` : 'Each walk\'s slow wander was held on the lidar by itself (public/lib/walk-ground.js holdDrift)') + ' and the walks then pooled (poolPasses). groundTrust: ONE byte a square: how many separate passes (walks, or stretches of a walk) '
      + 'stand behind it there (agreeing within 2 in, or four or more pinning their middle to an inch); 0 = not believed, take the lidar\'s ground. Fuse with fuseGround(walkGroundM(ground), lidar, w, h, { ok: true, offsetM: groundFix.zeroM, believed: groundFix.believed }, { trust: groundTrust }) and no other way. '
      + (byAlone ? `Where the lidar has no ground (${pg.alone} squares) this is the only ground there is, trusted or not: add alone: true to that call. ` : '')
      + 'Every other height in these files is over the ground under it.';
    map.groundFix = { v: 2, zeroM: pg.baseM, n: pg.believed, passed: pg.passed, twice: pg.twice, agreeM: AGREE_M, bandM: +(pg.bandM || 0).toFixed(3),
      within50M: +pg.lidar50M.toFixed(3), within80M: +pg.lidar80M.toFixed(3), within95M: +pg.lidar95M.toFixed(3), lidarAt: lid.lidarAt || null,
      held: heldBy(), laid: pg.laid, ...(pg.byTime ? { byTime: pg.byTime } : {}), ...(byAlone ? { alone: pg.alone } : {}),
      by: `public/lib/walk-ground.js poolPasses: ${pg.laid >= 2 ? `${pg.laid} walks laid on one another and set on the lidar by one number, any other` : 'each walk'} held on the lidar by itself${pg.byTime ? ' (where walks cross, by the crossings: heldByTime)' : ''}, a square believed where two passes or more agree within agreeM`,
      believed, why: believed ? '' : `only ${pg.believed} squares where two passes agree` };
    writeFileSync(mapFile, JSON.stringify(map));
    const h = pg.passes || [], share = (a) => `${Math.round(100 * a / Math.max(1, pg.passed))}%`;
    console.log(`     THE WALKS' GROUND, BELIEVED A SQUARE AT A TIME (public/lib/walk-ground.js poolPasses): ${pg.walks} walks (${pg.byStretches} read a stretch at a time${pg.laid >= 2 ? `; ${pg.laid} laid on one another and set on the lidar by one number together${pg.loose ? `, but for ${num(pg.loosePasses)} passes of ${pg.loose} walks' parts that nothing tied to the others: those by themselves` : ''}` : ''}); ${num(pg.passed)} squares stood on, ${num(pg.twice)} by two passes or more, `
      + `${num(pg.believed)} BELIEVED (${share(pg.believed)}): ${num(pg.believed - (pg.byMany || 0))} where two thirds of the passes lie within 2.0 in of one another, ${num(pg.byMany || 0)} where four passes or more scatter but pin their middle to an inch. `
      + `${believed ? 'The fused ground takes the walks\' there and the lidar\'s elsewhere.' : 'Too few: the lidar\'s ground stays.'}`);
    console.log(`       HOW OFTEN A SQUARE WAS PASSED (a pass = a walk, or a ten-second stretch of one): once ${num(h[1] || 0)}, twice ${num(h[2] || 0)}, 3 ${num(h[3] || 0)}, 4-5 ${num((h[4] || 0) + (h[5] || 0))}, 6-10 ${num(h.slice(6, 11).reduce((x, y) => x + y, 0))}, 11 or more ${num(h[11] || 0)}.`);
    if (pg.byTime) console.log(`       HELD BY THE WALKS' OWN CROSSINGS (on trial, bytime): ${num(pg.byTime.stretches)} stretches of ten seconds tied where they stood on the same ground, ${num(pg.byTime.crossings)} times by walks that crossed; ${pg.byTime.wholes} number${pg.byTime.wholes === 1 ? '' : 's'} taken from the lidar; ${num(pg.byTime.passes)} passes held so, ${num(pg.byTime.inSquares)} nowhere near a crossing and held as before${pg.byTime.passes ? '' : ' (NO WALK SAYS WHICH STRETCH ITS PASSES ARE OF, or none crosses: nothing is changed)'}.`);
    if (byAlone) console.log(`       WHERE THE LIDAR HAS NO GROUND (on trial, groundalone): ${num(pg.alone)} squares a walk stood on, kept as the walk has them.${pg.believed < BELIEVED_SQUARES ? ` Only ${num(pg.believed)} squares where two passes agree: they are taken all the same.` : ''}`);
    if (pg.onePass?.n) console.log(`       WHAT ONE PASS IS WORTH (each pass against the middle of the others, where three or more passed; ${num(pg.onePass.n)} passes): off by ${inch(pg.onePass.m50)} in in the middle, ${inch(pg.onePass.m80)} in on 80%, ${inch(pg.onePass.m95)} in on 95%.`);
    if (pg.against?.some((x) => x.n)) console.log(`       EACH WALK AGAINST THE OTHER WALKS on the squares both passed: ${pg.against.filter((x) => x.n).map((x) => `${x.walk || '?'} (${x.how}) ${x.mid >= 0 ? '+' : ''}${inch(x.mid)} in, 80% within ${inch(x.m80)}, ${num(x.n)} passes`).join('; ')}.`);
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
