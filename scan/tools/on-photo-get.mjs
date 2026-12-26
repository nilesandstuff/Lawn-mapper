/**
 * THE AERIAL PHOTOS OF A WALK'S LOT, FOR LAYING THE WALKS' PICTURE ON THEM (core session, 2026-12-26; docs/TWIN-TUNING.md
 * 6.74, scan/tools/on_photo.py). Bench only.
 *
 *   node scan/tools/on-photo-get.mjs <a walk's twin dir (its meta.json names the map)> <the map's surfaces-map.json> <out dir>
 *
 * Into <out dir>: photos.json ({ photos: [{ name, file, A, nir, guessed }] }) and the pictures. A: the map's local metres (east,
 * north) to the picture's pixels, a 2 x 3 table; Web Mercator is straight over a lot. No place goes into photos.json.
 *   as traced    the photo the map was traced on, as Lawn Mapper keeps it with the map (worker/src/map-photo.js), read
 *                from the bucket as warp-prep.mjs reads it; never taken anew
 *   NAIP         every frame over the whole lot, newest first, up to four days of flying: near infrared, red, green
 *                (the crop public/shade/naip.js asks for); and only when none answers, the USGS mosaic
 * Only the lot's box goes out, to the two services the shade map and naip-squares.mjs already ask. The files hold the lot
 * from above: they stay on the runner. Prints years, grains and how many only.
 */
import { createHash } from 'node:crypto';
import { mkdirSync, readFileSync, writeFileSync } from 'node:fs';
import { join } from 'node:path';
import { API, CORPUS_BUCKET, account, list, readObject } from './twin-r2.mjs';
import { readMap } from './twin-io.mjs';
import { localToMerc } from './lidar-built.mjs';
import { toPx } from '../lib/photo.js';
import { fromMerc } from '../../public/shade/ept.js';
import { CROP, NAIP, STAC, inPolygon } from '../../public/shade/naip.js';
import { nad83Correction } from '../../public/shade/datum.js';
import { nadBox, yearOf } from '../lib/nad-box.js';
import { photoSpec } from '../../worker/src/map-photo.js';
import { liveCaptureFrame } from '../../worker/src/imagery.js';

// (40 m round the lot: 12 to be searched, and 75 ft more, where on_photo.py asks the same photo with nothing right in reach)
const PAD_M = 40, PX_M = 0.3, DAYS = 4;

/** f, straight over a lot, as its 2 x 3 table: from three places 50 m apart. */
export function table(f) {
  const o = f([0, 0]), e = f([50, 0]), n = f([0, 50]);
  return [0, 1].map((i) => [(e[i] - o[i]) / 50, (n[i] - o[i]) / 50, o[i]]);
}

/** A picture's size from its own first bytes (png, jpeg, webp's three kinds), or null. */
export function sizeOf(b) {
  if (b.length > 24 && b.readUInt32BE(0) === 0x89504e47) return [b.readUInt32BE(16), b.readUInt32BE(20)];
  if (b[0] === 0xff && b[1] === 0xd8) {
    for (let i = 2; i + 9 < b.length;) {
      if (b[i] !== 0xff) { i++; continue; }
      const m = b[i + 1];
      if (m >= 0xc0 && m <= 0xcf && ![0xc4, 0xc8, 0xcc].includes(m)) return [b.readUInt16BE(i + 7), b.readUInt16BE(i + 5)];
      if (m === 0xff) { i++; continue; }
      i += m === 0x01 || (m >= 0xd0 && m <= 0xd8) ? 2 : 2 + b.readUInt16BE(i + 2);
    }
    return null;
  }
  if (b.length > 30 && b.toString('latin1', 0, 4) === 'RIFF' && b.toString('latin1', 8, 12) === 'WEBP') {
    const k = b.toString('latin1', 12, 16);
    if (k === 'VP8 ') return [b.readUInt16LE(26) & 0x3fff, b.readUInt16LE(28) & 0x3fff];
    if (k === 'VP8L') { const v = b.readUInt32LE(21); return [(v & 0x3fff) + 1, ((v >> 14) & 0x3fff) + 1]; }
    if (k === 'VP8X') return [b.readUIntLE(24, 3) + 1, b.readUIntLE(27, 3) + 1];
  }
  return null;
}

/** The photo the map was traced on. Its own frame is kept with it; a listing gives it. Failing that the frame the map would take it by, if its shape is the picture's. */
async function traced(m, key, origin, out) {
  const spec = photoSpec(m), k = `models/user/${m.ownerId}/${createHash('sha256').update(String(key)).digest('hex')}/photo.bin`;
  const b = await readObject(CORPUS_BUCKET, k);
  if (!b) return 'none kept with the map';
  const size = sizeOf(b);
  if (!size) return 'kept, but of no kind this reads';
  const token = process.env.CLOUDFLARE_API_TOKEN, base = `${API}/accounts/${await account(token)}/r2/buckets/${CORPUS_BUCKET}`;
  const about = await list(base, token, k).then((L) => L[0]?.custom_metadata || {}).catch(() => ({}));
  let frame = null; try { frame = JSON.parse(about.frame); } catch { /* not told by the listing */ }
  const own = !!frame; frame = frame || (spec && liveCaptureFrame(spec.frame).frame);
  if (!frame || Math.abs(size[0] / size[1] - frame.size / frame.height) > 0.01) return 'kept, but where it lies is not known';
  writeFileSync(join(out, 'traced.bin'), b);
  return { name: `the photo the map was traced on${own ? '' : ' (ITS PLACE GUESSED from the map: the photo itself does not tell it)'}`, file: 'traced.bin', guessed: !own, A: table((p) => toPx(frame, origin, p, size[0], size[1])) };
}

export async function naip(box, origin, out, say) {
  const cs = [[box[0], box[1]], [box[2], box[1]], [box[2], box[3]], [box[0], box[3]]].map((p) => localToMerc(origin, p)), ring = cs.map(fromMerc);
  const b = [Math.min(...cs.map((p) => p[0])), Math.min(...cs.map((p) => p[1])), Math.max(...cs.map((p) => p[0])), Math.max(...cs.map((p) => p[1]))];
  const W = Math.min(1600, Math.round((box[2] - box[0]) / PX_M)), H = Math.min(1600, Math.round((box[3] - box[1]) / PX_M));
  const A = table((p) => { const [x, y] = localToMerc(origin, p); return [((x - b[0]) / (b[2] - b[0])) * W, ((b[3] - y) / (b[3] - b[1])) * H]; });
  const ask = async (u, o = {}) => { for (let t = 0; t < 3; t++) { if (t) await new Promise((ok) => setTimeout(ok, 4000 * t)); const r = await fetch(u, { ...o, signal: AbortSignal.timeout(120000) }).catch(() => null); if (r?.ok) return Buffer.from(await r.arrayBuffer()); } return null; };
  // (a picture of another size than asked would lie wrong without a word: A is worked out for W x H)
  const right = (png) => { const s = png && sizeOf(png); return !!s && s[0] === W && s[1] === H; };
  const found = await ask(STAC, { method: 'POST', headers: { 'content-type': 'application/json' }, body: JSON.stringify({ collections: ['naip'], intersects: { type: 'Polygon', coordinates: [[...ring, ring[0]]] }, limit: 60 }) });
  let fs = []; try { fs = JSON.parse(found).features || []; } catch { say('  NAIP: the catalogue did not answer.'); }
  const days = new Map(), got = [];
  for (const f of fs) if (ring.every((p) => inPolygon(p, f.geometry))) { const d = String(f.properties?.datetime || '').slice(0, 10); if (/^\d{4}-\d\d-\d\d$/.test(d) && !days.has(d)) days.set(d, f); }
  for (const d of [...days.keys()].sort().reverse().slice(0, DAYS)) {
    const png = await ask(`${CROP}/${nadBox(b, origin[1], nad83Correction(origin[1], origin[0], yearOf(d))).map((v) => v.toFixed(2)).join(',')}/${W}x${H}.png?collection=naip&item=${encodeURIComponent(days.get(d).id)}&assets=image&asset_bidx=image%7C4,1,2&coord_crs=EPSG:3857&dst_crs=EPSG:3857&resampling=bilinear`);
    if (!right(png)) { say(`  NAIP of ${d.slice(0, 4)}: ${png ? 'not a picture of the size asked for, so not used' : 'did not answer'}.`); continue; }
    writeFileSync(join(out, `naip-${got.length}.png`), png); const g = Number(days.get(d).properties?.gsd);
    got.push({ name: `NAIP ${got.length + 1} of ${d.slice(0, 4)}${g > 0 ? `, flown at ${g} m` : ''}`, file: `naip-${got.length}.png`, A, nir: true });
  }
  if (!got.length) {
    const png = await ask(`${NAIP}?bbox=${b.map((v) => v.toFixed(2)).join(',')}&bboxSR=3857&imageSR=3857&size=${W},${H}&format=png&pixelType=U8&bandIds=0,1,2&interpolation=RSP_BilinearInterpolation&f=image`);
    if (right(png)) { writeFileSync(join(out, 'mosaic.png'), png); got.push({ name: 'the USGS mosaic of NAIP', file: 'mosaic.png', A }); }
  }
  return got;
}

async function main() {
  const [dir, squares, out] = process.argv.slice(2);
  if (!dir || !squares || !out) throw new Error('a twin dir, the map\'s squares and an out dir');
  mkdirSync(out, { recursive: true });
  const key = JSON.parse(readFileSync(join(dir, 'meta.json'), 'utf8')).map, g = JSON.parse(readFileSync(squares, 'utf8')), m = await readMap(key), origin = [m.lng, m.lat];
  if (!origin.every(Number.isFinite)) throw new Error('the map has no point');
  const box = [g.i0 * g.cellM - PAD_M, g.j0 * g.cellM - PAD_M, (g.i0 + g.w) * g.cellM + PAD_M, (g.j0 + g.h) * g.cellM + PAD_M], photos = [];
  const t = await traced(m, key, origin, out).catch(() => 'could not be read');
  if (typeof t === 'string') console.log(`  THE PHOTO THE MAP WAS TRACED ON: ${t}.`); else photos.push(t);
  photos.push(...await naip(box, origin, out, (s) => console.log(s)));
  writeFileSync(join(out, 'photos.json'), JSON.stringify({ v: 1, photos }));
  console.log(`  AERIAL PHOTOS of the lot: ${photos.length} (${photos.map((p) => p.name).join('; ') || 'none'}).`);
}

// (an error may name the map or an address: only its kind is said)
if (process.argv[1] && import.meta.url === new URL(`file://${process.argv[1]}`).href) main().catch((e) => { console.log(`  AERIAL PHOTOS: not to be had (${e?.name || 'an error'}).`); process.exit(1); });
