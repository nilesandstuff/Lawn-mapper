/**
 * NAIP ON THE WALKS' SQUARES, FOR A CHECK OF THE CANOPY FROM ABOVE (core session, 2026-12-01; docs/SCAN-PLAN.md 145).
 * The owner, of the trees made from the walks alone: "we can tentatively include an NAIP check, atleast for the
 * pre-production phase. The reason I'm hesitant to accept it fully is because NAIP can still be up to 3 years old, so
 * I don't want to be permanently reliant on it." So this is a WITNESS FOR STUDIES ONLY (scan-study.yml, the study word
 * naip): nothing the live app or the map's files are made from.
 *
 * The walks' own pictures all stand where the walk stood; whether a crown's plan is right wants a look from above, and
 * the lidar is what the walk's trees were made to do without. NAIP's four bands (red, green, blue, near infrared; the
 * USGS mosaic, its newest, 0.6 m) are put onto the same 1 ft squares as the lidar's kinds (lidar-built.mjs: the map's
 * local metres east and north of its point), rows south to north. cloud_study.naip_canopy reads it.
 *
 *   node scan/tools/naip-squares.mjs <a walk's twin dir> <the lidar's squares, lidar-built.mjs's json> <out.json> [<ask.json>]
 *   python scan/tools/naip_frames.py <ask.json> <out.json>      each frame by itself, added to out.json (and the ask deleted)
 *
 * Prints sizes and dates only: no ids, no places.
 */
import { readFileSync, writeFileSync } from 'node:fs';
import { join } from 'node:path';
import { deflateSync } from 'node:zlib';
import { localToMerc, sql } from './lidar-built.mjs';

const MOSAIC = 'https://imagery.nationalmap.gov/arcgis/rest/services/USGSNAIPImagery/ImageServer/exportImage';
const STAC = 'https://planetarycomputer.microsoft.com/api/stac/v1/search';
const PX_M = 0.3;      // the crop asked for at this, finer than NAIP's 0.6 m, so a 1 ft square reads its nearest pixel

/** The mosaic's four bands over a 3857 bbox at W x H: Uint8Array band after band (red, green, blue, near infrared). */
async function mosaic(bbox, W, H) {
  const url = `${MOSAIC}?bbox=${bbox.map((v) => v.toFixed(2)).join(',')}&bboxSR=3857&imageSR=3857&size=${W},${H}&format=bsq&pixelType=U8&interpolation=RSP_BilinearInterpolation&f=image`;
  for (let t = 0; t < 3; t++) {
    if (t) await new Promise((ok) => setTimeout(ok, 4000 * t));
    const res = await fetch(url, { signal: AbortSignal.timeout(120000) }).catch(() => null);
    if (!res?.ok) continue;
    const buf = new Uint8Array(await res.arrayBuffer());
    if (buf.length >= W * H * 4) return buf;
  }
  throw new Error('the NAIP mosaic would not answer');
}

/** The newest NAIP frames' dates over a lon/lat ring (for the log; the mosaic does not say its own). */
async function dates(ring) {
  const res = await fetch(STAC, { method: 'POST', headers: { 'content-type': 'application/json' }, signal: AbortSignal.timeout(60000),
    body: JSON.stringify({ collections: ['naip'], intersects: { type: 'Polygon', coordinates: [[...ring, ring[0]]] }, limit: 100 }) });
  if (!res.ok) return [];
  const fs = (await res.json())?.features || [];
  FRAMES.push(...fs.map((f) => ({ date: f.properties?.datetime?.slice(0, 10), href: f.assets?.image?.href, gsd: f.properties?.gsd })).filter((f) => f.date && /^https:\/\/[a-z0-9]+\.blob\.core\.windows\.net\//.test(f.href || '')));
  return [...new Set(fs.map((f) => f.properties?.datetime?.slice(0, 10)).filter(Boolean))].sort().reverse();
}
const FRAMES = [];     // every frame the catalogue lists over the lot: { date, href, gsd } (for naip_frames.py)

/** The crop's pixels read onto the squares (nearest), rows south to north. -> { r, g, b, n } Uint8Array (w * h) */
export function onSquares(buf, W, H, bbox, grid, origin) {
  const { i0, j0, w, h, cellM } = grid, out = [0, 1, 2, 3].map(() => new Uint8Array(w * h));
  for (let r = 0; r < h; r++) for (let c = 0; c < w; c++) {
    const [x, y] = localToMerc(origin, [(i0 + c + 0.5) * cellM, (j0 + r + 0.5) * cellM]);
    const px = Math.floor(((x - bbox[0]) / (bbox[2] - bbox[0])) * W), py = Math.floor(((bbox[3] - y) / (bbox[3] - bbox[1])) * H);
    if (px < 0 || py < 0 || px >= W || py >= H) continue;
    for (let b = 0; b < 4; b++) out[b][r * w + c] = buf[b * W * H + py * W + px];
  }
  return { r: out[0], g: out[1], b: out[2], n: out[3] };
}

async function main() {
  const [dir, lidarFile, out, ask] = process.argv.slice(2);
  if (!dir || !lidarFile || !out) throw new Error('a twin dir, the lidar\'s squares and an out file');
  const L = JSON.parse(readFileSync(lidarFile, 'utf8'));
  const key = JSON.parse(readFileSync(join(dir, 'meta.json'), 'utf8')).map;
  const row = (await sql('SELECT lng, lat FROM maps WHERE key = ? LIMIT 1', [key]))[0];
  if (!row || !Number.isFinite(row.lng)) { console.log('  NAIP ON THE SQUARES: none read (the walk\'s map is not a signed-in map).'); return; }
  const origin = [row.lng, row.lat], grid = { i0: L.i0, j0: L.j0, w: L.w, h: L.h, cellM: L.cellM };
  const cs = [[L.i0, L.j0], [L.i0 + L.w, L.j0], [L.i0, L.j0 + L.h], [L.i0 + L.w, L.j0 + L.h]].map(([i, j]) => localToMerc(origin, [i * L.cellM, j * L.cellM]));
  const bbox = [Math.min(...cs.map((p) => p[0])), Math.min(...cs.map((p) => p[1])), Math.max(...cs.map((p) => p[0])), Math.max(...cs.map((p) => p[1]))];
  const k = Math.cos((origin[1] * Math.PI) / 180);      // a mercator metre is 1 / k ground metres
  const W = Math.min(3000, Math.max(16, Math.round(((bbox[2] - bbox[0]) * k) / PX_M))), H = Math.min(3000, Math.max(16, Math.round(((bbox[3] - bbox[1]) * k) / PX_M)));
  const buf = await mosaic(bbox, W, H);
  const S = onSquares(buf, W, H, bbox, grid, origin);
  let lit = 0;
  for (let i = 0; i < S.n.length; i++) if (S.r[i] || S.g[i] || S.b[i] || S.n[i]) lit++;
  const R_EARTH = 6378137;
  const ring = [[L.i0, L.j0], [L.i0 + L.w, L.j0], [L.i0 + L.w, L.j0 + L.h], [L.i0, L.j0 + L.h]].map(([i, j]) => [origin[0] + ((i * L.cellM) / (R_EARTH * k)) * (180 / Math.PI), origin[1] + ((j * L.cellM) / R_EARTH) * (180 / Math.PI)]);
  const ds = await dates(ring).catch(() => []);
  const enc = (a) => deflateSync(Buffer.from(a.buffer, a.byteOffset, a.byteLength), { level: 9 }).toString('base64');
  writeFileSync(out, JSON.stringify({ v: 1, ...grid, enc: 'zlib+base64', source: 'the USGS NAIP mosaic (its newest)', frames: ds.slice(0, 4),
    what: 'NAIP red, green, blue and near infrared on the map\'s 1 ft squares, rows south to north; a study\'s witness only',
    r: enc(S.r), g: enc(S.g), b: enc(S.b), n: enc(S.n) }));
  // EACH FRAME BY ITSELF (2026-12-01, SCAN-PLAN 148): the mosaic shows only its newest, here an October one; the summer
  // frames and each frame's own 0.6 m pixels are read by naip_frames.py from this ask (a file on the runner only: it
  // holds the map's point, and naip_frames.py deletes it)
  if (ask && FRAMES.length) writeFileSync(ask, JSON.stringify({ origin, grid, frames: FRAMES }));
  console.log(`  NAIP ON THE SQUARES, a study's witness: ${W} x ${H} pixels over ${(L.w * L.cellM).toFixed(0)} x ${(L.h * L.cellM).toFixed(0)} m, ${Math.round((100 * lit) / S.n.length)}% of the squares lit; ` +
    `NAIP frames over the lot, newest first: ${ds.slice(0, 4).join(', ') || 'not listed'} (the mosaic shows its newest).`);
}

if (import.meta.url === `file://${process.argv[1]}`) main().catch((e) => { console.log(`  NAIP ON THE SQUARES: not read (${String(e?.message || e).slice(0, 120)}).`); });
