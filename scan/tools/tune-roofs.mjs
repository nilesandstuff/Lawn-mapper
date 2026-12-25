/**
 * A REAL LOT'S ROOFS BY HEIGHT, LAID BESIDE A MAP'S LIGHT, for tune_roof.py to ask the photos about (core session, 2026-12-24; docs/TWIN-TUNING.md 6.57). The bench only: nothing live reads it.
 *
 *   node scan/tools/tune-roofs.mjs <grid dir, with the lidar's returns> <light dir> [<light dir> ..]
 *
 * roofs.mjs roofsOf on the bench's own copy of the shade map's file, then into each light dir (tune-score.mjs light):
 *   light-roofs.f32, light-roofs-under.u8   the roof's top on the fused half-metre columns (NaN none), and 1 solid to the grass / 0 open below
 *   light-roofs-left.u8                     of each cube of the lidar's, how much is left once the roofs stop by themselves, in 255ths
 * A square whose built cubes the walks have taken away in that map (a lidar building that is not there) gets no roof: the walks' word goes first, as in fuse.js.
 *   node scan/tools/tune-roofs.mjs --alone <grid dir, with the lidar's returns> <out dir>      the lidar's roofs by themselves (the same two files), with no map's light and nothing taken away: the rival of eaves.py
 * Prints counts and feet only.
 */
import { mkdirSync, readFileSync, writeFileSync } from 'node:fs';
import { join } from 'node:path';
import { pathToFileURL } from 'node:url';
import { readGrid, HOLDS } from './tune-score.mjs';
import { roofsOf, ROOF_SUB } from './roofs.mjs';

const FT = 3.28084;

/** 255ths left of every fused cell: the cubes roofCubes changed, each spread over its four half-metre columns. */
export function leftOf(cubes, was, w, h, nz) {
  const out = new Uint8Array(w * h * nz).fill(255), W = w / ROOF_SUB;
  cubes.i.forEach((q, j) => {
    const k = Math.floor(q / nz), l = q - k * nz, x = k % W, y = Math.floor(k / W), v = was[q] > 0 ? Math.min(255, Math.max(0, Math.round((255 * cubes.off[j]) / was[q]))) : 255;
    for (let a = 0; a < ROOF_SUB; a++) for (let b = 0; b < ROOF_SUB; b++) out[((ROOF_SUB * y + a) * w + ROOF_SUB * x + b) * nz + l] = v;
  });
  return out;
}

/** The squares whose building the walks took away: built in the lidar's own light, nothing built left in the map's. */
export function goneFrom(top, lidarKind, kind, nz) {
  const gone = [];
  for (let f = 0; f < top.length; f++) {
    if (!(top[f] === top[f])) continue;
    let had = false, has = false; for (let l = 0; l < nz; l++) { const i = f * nz + l; if (lidarKind[i] === HOLDS.built || lidarKind[i] === HOLDS.builtPart) had = true; if (kind[i] === HOLDS.built || kind[i] === HOLDS.builtPart) has = true; }
    if (had && !has) gone.push(f);
  }
  return gone;
}

async function main([dir, ...lights]) {
  if (dir === '--alone') {
    const [grid, out] = lights; if (!grid || !out) throw new Error('--alone <grid dir> <out dir>');
    const G = await readGrid(grid), got = G.points && roofsOf(G.lidar, { points: G.points }), R = got && got.roofs; if (!R || R.w !== G.w || R.h !== G.h) throw new Error("no roofs: the grid holds no returns of the lidar's, or no kinds of column");
    mkdirSync(out, { recursive: true }); const put = (name, a) => writeFileSync(join(out, name), Buffer.from(a.buffer, a.byteOffset, a.byteLength)); put('light-roofs.f32', Float32Array.from(R.top)); put('light-roofs-under.u8', R.under);
    let n = 0; for (const v of R.top) if (v === v) n++;
    console.log(`THE LIDAR'S ROOFS BY THEIR PLANES, alone: ${n.toLocaleString('en-US')} half-metre squares, ${R.planes.length} planes`); return;
  }
  if (!dir || !lights.length) throw new Error('<grid dir> <light dir> [..]');
  const G = await readGrid(dir); if (!G.points) throw new Error("the grid does not hold the lidar's returns (tune-lay.mjs points)");
  const got = roofsOf(G.lidar, { points: G.points }); if (!got) throw new Error('the file holds no kinds of column');
  const { roofs: R, cubes } = got; if (R.w !== G.w || R.h !== G.h) throw new Error("the roofs are not on the fused grid's columns");
  const n = G.w * G.h, ground = G.lidar.arrays.ground, per = []; let over = 0, cells = 0; for (let f = 0; f < n; f++) if (R.top[f] === R.top[f]) { cells++; if (!R.under[f]) over++; per.push((R.top[f] - ground[(((f / G.w) | 0) / ROOF_SUB | 0) * (G.w / ROOF_SUB) + (((f % G.w) / ROOF_SUB) | 0)]) * FT); }
  per.sort((a, b) => a - b); const at = (p) => (per.length ? per[Math.min(per.length - 1, Math.floor(per.length * p))].toFixed(1) : '-');
  let kinds = 0; for (const v of G.lidar.arrays.kind) if (v === 1 || v === 4) kinds++;
  console.log(`ROOFS BY HEIGHT: ${cells.toLocaleString('en-US')} half-metre squares (${over.toLocaleString('en-US')} of them overhang) on ${kinds.toLocaleString('en-US')} metre columns the lidar's rule calls built, ${R.planes.length} planes; ${(100 * cells / Math.max(1, 4 * kinds)).toFixed(0)}% as much ground as those columns; tops ${at(0.1)} / ${at(0.5)} / ${at(0.9)} ft over the grass (10 / 50 / 90%); ${cubes.i.length.toLocaleString('en-US')} metre cubes no longer the roofs'. ${Object.entries(R.why).filter(([k]) => k !== 'lean').map(([k, v]) => `${k} ${v}`).join(', ')}`);
  const left = leftOf(cubes, G.lidar.arrays.mu, G.w, G.h, G.nz), put = (d, name, a) => writeFileSync(join(d, name), Buffer.from(a.buffer, a.byteOffset, a.byteLength)), u8 = (d, name) => new Uint8Array(readFileSync(join(d, name)));
  for (const d of lights) {
    const top = Float32Array.from(R.top), gone = goneFrom(top, u8(d, 'light-lidar-kind.u8'), u8(d, 'light-fused-kind.u8'), G.nz); for (const f of gone) top[f] = NaN;
    put(d, 'light-roofs.f32', top); put(d, 'light-roofs-under.u8', R.under); put(d, 'light-roofs-left.u8', left);
    console.log(`  beside ${d}: ${gone.length} squares without a roof, their building taken away by the walks`);
  }
}
if (process.argv[1] && import.meta.url === pathToFileURL(process.argv[1]).href) main(process.argv.slice(2)).catch((e) => { console.error(e.message || e); process.exit(1); });
