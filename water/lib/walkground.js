/**
 * THE WALKS' GROUND ON THE WATER MAP'S GRID (2026-12-08). The owner, that day, to the core session: "Can you explain
 * why the ground height isn't being used for the other maps? That is, after-all, the whole point of this... To use
 * the data from AR to improve the data given to the other maps." And 2026-12-02: "Lidar is coarse and has a tendency
 * to smooth out sharp elevation changes or make them too sudden (both of which can have huge implications for shade
 * and water movement), that's why I want walks to be able map ground slope."
 *
 * The yard walks' ground is in the map's record (docs/MAPS.md plants.cover: `ground`, centimetres over
 * groundFix.zeroM on the lidar's datum, a square foot a square; `groundTrust`, how many separate passes agreed there,
 * 0 = not believed). THE ONE WAY TO FUSE IT is the core session's public/lib/walk-ground.js fuseGround (linked in
 * unchanged, lib/lib/walk-ground.js; CLAUDE.md "One way to read lidar"): the walks' ground on believed squares, eased
 * into the lidar's over a few squares, the lidar's everywhere else. Nothing here decides what is believed.
 *
 * What is the water map's own is only the two changes of grid: its lidar ground (1 m cells, lib/lowspots.js) read at
 * each of the cover's squares for fuseGround to stand on, and the fused ground brought back as each 1 m cell's mean
 * CHANGE from that reading, added to the cell. A cell no walk's ground reaches is the lidar's to the last digit.
 */
import { walkGroundM, fuseGround, FROM } from './lib/walk-ground.js';
import { fromLocal } from './ar-align.js';

const R = 6378137;
const toMerc = ([lng, lat]) => [(lng * Math.PI / 180) * R, Math.log(Math.tan(Math.PI / 4 + (lat * Math.PI / 180) / 2)) * R];

/** A cover layer (base64 of zlib-deflated bytes) as bytes. */
async function layer(b64) {
  if (typeof b64 !== 'string' || !b64) return null;
  const raw = Uint8Array.from(atob(b64), (c) => c.charCodeAt(0));
  const out = await new Response(new Blob([raw]).stream().pipeThrough(new DecompressionStream('deflate'))).arrayBuffer();
  return new Uint8Array(out);
}

/**
 * The cover's ground, read: null unless the map's walks have squares the core's rule believes (groundFix v 2,
 * believed, with a trust layer). cover: plants.cover; origin: [lng, lat] the plants are measured from.
 * -> { w, h, cellM, i0, j0, origin, walk (Float32, metres over zeroM, NaN none), trust (Uint8), zeroM, believed (count) }
 */
export async function coverGround(cover, origin) {
  const f = cover?.groundFix;
  if (!cover || !f || !(f.v >= 2) || f.believed !== true || !Number.isFinite(f.zeroM) || !cover.ground || !cover.groundTrust) return null;
  const { w, h, cellM, i0 = 0, j0 = 0 } = cover;
  if (!(w > 0 && h > 0 && cellM > 0) || !origin?.every?.(Number.isFinite)) return null;
  const [g, t] = await Promise.all([layer(cover.ground), layer(cover.groundTrust)]);
  if (!g || !t || g.length < 2 * w * h || t.length < w * h) return null;
  return { w, h, cellM, i0, j0, origin, walk: walkGroundM(g, w, h, cover.groundNotSeen ?? 65535), trust: t, zeroM: f.zeroM, believed: f.n ?? null };
}

/**
 * The water map's ground with the walks' ground fused in. g: the grid (W, H, toCell(x, y) in EPSG:3857 -> [col, row]
 * as fractions); z: its lidar ground (Float32, metres); cg: coverGround's.
 * -> { z (a new array), cells (1 m cells changed by 1 cm or more), walkedM2, easedM2, up, down (the largest rise and
 *      fall, m), delta (Float32 per cell, m) } or null when nothing of the cover lies on the grid
 */
export function fuseOnGrid(g, z, cg) {
  const { w, h, cellM, i0, j0, origin } = cg, n = w * h, W = g.W, H = g.H;
  const lidar = new Float32Array(n).fill(NaN), cellOf = new Int32Array(n).fill(-1);
  const at = (c, r) => (c >= 0 && r >= 0 && c < W && r < H ? z[r * W + c] : NaN);
  for (let r = 0; r < h; r++) for (let c = 0; c < w; c++) {
    const [x, y] = toMerc(fromLocal(origin, [(i0 + c + 0.5) * cellM, (j0 + r + 0.5) * cellM]));
    const [fc, fr] = g.toCell(x, y);
    const k = r * w + c, cc = Math.floor(fc), rr = Math.floor(fr);
    if (cc < 0 || rr < 0 || cc >= W || rr >= H) continue;
    cellOf[k] = rr * W + cc;
    // the lidar ground at the square's middle: between the four 1 m cell centres round it (a cell's own value at the box's edge)
    const u = fc - 0.5, v = fr - 0.5, c0 = Math.floor(u), r0 = Math.floor(v), a = u - c0, b = v - r0;
    const q = [at(c0, r0), at(c0 + 1, r0), at(c0, r0 + 1), at(c0 + 1, r0 + 1)];
    lidar[k] = q.every(Number.isFinite) ? q[0] * (1 - a) * (1 - b) + q[1] * a * (1 - b) + q[2] * (1 - a) * b + q[3] * a * b : z[cellOf[k]];
  }
  if (!cellOf.some((v) => v >= 0)) return null;
  const fused = fuseGround(cg.walk, lidar, w, h, { ok: true, offsetM: cg.zeroM, believed: true }, { trust: cg.trust });
  const sum = new Float64Array(W * H), cnt = new Uint16Array(W * H);
  let walked = 0, eased = 0;
  for (let k = 0; k < n; k++) {
    const i = cellOf[k];
    if (i < 0 || !Number.isFinite(fused.ground[k]) || !Number.isFinite(lidar[k])) continue;
    sum[i] += fused.ground[k] - lidar[k]; cnt[i]++;
    if (fused.from[k] === FROM.WALK) walked++; else if (fused.from[k] === FROM.EASED) eased++;
  }
  const out = Float32Array.from(z), delta = new Float32Array(W * H);
  let cells = 0, up = 0, down = 0;
  for (let i = 0; i < W * H; i++) {
    if (!cnt[i] || !Number.isFinite(z[i])) continue;
    const d = sum[i] / cnt[i];
    delta[i] = d; out[i] = z[i] + d;
    if (Math.abs(d) >= 0.01) cells++;
    if (d > up) up = d; if (d < down) down = d;
  }
  return { z: out, delta, cells, walkedM2: walked * cellM * cellM, easedM2: eased * cellM * cellM, up, down };
}
