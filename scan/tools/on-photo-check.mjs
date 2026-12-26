/**
 * IS THE ONE PLACE THE PHOTO MATCH FINDS THE TRUE ONE? (core session, 2026-12-26; docs/TWIN-TUNING.md 6.74). Bench only.
 *
 * on_photo.py's rule takes one common shift out, so it cannot see one wrong place found from every start. This asks the same
 * question with NO WALK in it: how far each aerial photo stands from the lidar, by the lidar's own ground brightness against
 * the photo's lines (public/lib/register.js, as naip-check.mjs asked it for SCAN-PLAN 22), and how far the photos stand from
 * one another. The walks stood where the corners laid them on the lidar, so a right match is off by just that much.
 *
 *   node scan/tools/on-photo-check.mjs lidar <a walk's twin dir> <the map's surfaces-map.json> <aerial dir>    the lidar's picture put beside the photos (stays on the runner)
 *   node scan/tools/on-photo-check.mjs say <aerial dir> <onphoto-<run>.json>                                   the comparison
 *   node scan/tools/on-photo-check.mjs --selftest
 *
 * Prints distances and counts only, never which way.
 */
import { existsSync, readFileSync, writeFileSync } from 'node:fs';
import { join } from 'node:path';
import { PNG } from 'pngjs';
import { greyOn, orientationFeatures, registerImages } from '../../public/lib/register.js';
import { bestShift } from '../../public/shade/align.js';

const CELL = 0.25, FT = 0.3048, read = (p) => { const g = PNG.sync.read(readFileSync(p)); return { data: new Uint8ClampedArray(g.data), width: g.width, height: g.height }; };

/** What registerImages says at one place of the frame (metres east and north; G: { e0, n1, cell }): where the ground there lies in mov, less where it lies in ref, or null. */
export function movedAt(r, G, [e, n]) {
  if (!r?.A) return null;
  const x = (e - G.e0) / G.cell, y = (G.n1 - n) / G.cell, f = Array.isArray(r.A[0]) ? r.A : [r.A.slice(0, 3), r.A.slice(3, 6)];
  return [(f[0][0] * x + f[0][1] * y + f[0][2] - x) * G.cell, -(f[1][0] * x + f[1][1] * y + f[1][2] - y) * G.cell];
}

const far = (a, b = [0, 0]) => Math.hypot(a[0] - b[0], a[1] - b[1]) / FT;

/** mov on ref, both on G: patch by patch, or failing that the whole frame at once. -> { d: [east, north] at the place mid or null, sure, how } */
export function asked(ref, mov, G, mid) {
  const r = registerImages(ref, mov, ref.width * G.cell), d = movedAt(r, G, mid); if (r.confident && d) return { d, sure: true, how: `sure: ${r.inliers} of ${r.patches} patches agree` };
  const q = 0.3, w = Math.round((ref.width * G.cell) / q), h = Math.round((ref.height * G.cell) / q), f = (p) => orientationFeatures(greyOn(p.data, p.width, p.height, w, h), w, h, { sigma: 1.5, spread: 2 }), R = f(ref), M = f(mov);
  const b = bestShift(R, M, [0, 0, w, h], { r: 17, step: 2, apart: 4 }); if (!b) return { d: null, sure: false, how: 'nothing to go by' };
  const to = (s) => [s.dx * q, -s.dy * q], at = to(b), W = Math.round(w / 2), H = Math.round(h / 2), qs = [[0, 0, W, H], [W, 0, w, H], [0, H, W, h], [W, H, w, h]].map((z) => bestShift(R, M, z, { cx: Math.round(b.dx), cy: Math.round(b.dy), r: 7, step: 1, apart: 4 })).filter((s) => s && s.score >= 0.12).map(to);
  const err = qs.length > 2 ? Math.sqrt(qs.reduce((t, s) => t + far(s, at) ** 2, 0) / qs.length / qs.length) : NaN, m = b.score - b.second, sure = m >= 0.03 && err <= 1;
  return { d: at, sure, how: `${sure ? 'sure' : 'NOT sure'}: ${r.inliers} of ${r.patches} patches agree; the whole frame at once, ${m.toFixed(3)} better than any place 4 ft off, its quarters good to ${Number.isFinite(err) ? `${err.toFixed(1)} ft` : 'nothing'}` };
}

export function compare(G, lidar, photos, mid, say = console.log) {
  const all = photos.map((p) => { const own = asked(lidar, p.img, G, mid); return { ...p, own, off: p.answers && own.d ? far(p.at, own.d) : null }; });
  for (const p of all) say(`  ${p.name}: with no walk it stands ${p.own.d ? `${far(p.own.d).toFixed(1)} ft from the lidar` : 'nowhere that can be told'} (${p.own.how})${p.answers ? `; the walks' match says ${far(p.at).toFixed(1)} ft (${p.answers} answers, the lot ${p.size >= 0 ? '+' : ''}${(100 * p.size).toFixed(1)}% on it, turned ${Math.abs(p.turn).toFixed(1)} deg)${p.own.d ? `; THE TWO DIFFER BY ${p.off.toFixed(1)} ft` : ''}` : '; the match stood down'}${p.near ? `. The best places, sure or not: ${p.near.n} of ${p.near.of} within 2 ft of one another, ${p.near.ft.toFixed(1)} ft from the corners' laying, the lot ${p.near.size.map((z) => `${z >= 0 ? '+' : ''}${(100 * z).toFixed(1)}`).join(' / ')}% on them (20 / 50 / 80 in 100)` : ''}`);
  for (let i = 0; i < all.length; i++) for (let j = i + 1; j < all.length; j++) {
    const a = all[i], b = all[j]; if (!a.answers || !b.answers) continue;
    const r = asked(a.img, b.img, G, mid); if (!r.d) continue;
    say(`  ${a.name} and ${b.name}, one on the other with neither walk nor lidar: ${far(r.d).toFixed(1)} ft apart (${r.how}); by the walks' match ${far(b.at, a.at).toFixed(1)} ft; the two differ by ${far(r.d, [b.at[0] - a.at[0], b.at[1] - a.at[1]]).toFixed(1)} ft`);
  }
  /* WERE THE PHOTOS MOVED AS THE LIDAR WAS (2026-12-26). The lidar is surveyed in NAD83 and the shade map moves it to the web map's frame (public/shade/datum.js, some 4 ft). NAIP is kept in NAD83 too; if nobody moves it, it stands just that far from the
     lidar on every lot. Asked by the walks' match alone: the photo's answer less the lidar's own (the laying's error falls out). */
  const L = all.find((p) => p.name.startsWith('THE LIDAR')), own = L && (L.answers ? L.at : null);
  if (own && G.shift) for (const p of all) if (p !== L && p.answers) { const d = [p.at[0] - own[0], p.at[1] - own[1]]; say(`  ${p.name}: by the walks' match ${far(d).toFixed(1)} ft from the lidar; were the photo moved as the lidar was (${far(G.shift).toFixed(1)} ft) ${far([d[0] + G.shift[0], d[1] + G.shift[1]]).toFixed(1)} ft; were it moved the other way ${far([d[0] - G.shift[0], d[1] - G.shift[1]]).toFixed(1)} ft`); }
  return all;
}

async function lidarPic(dir, squares, out) {
  const [{ readMap, readModel }, { gridsFromModel }, { returnsFrom }, { lidarPicture }, { toMerc }, S] = await Promise.all([import('./twin-io.mjs'), import('../lib/lidar-load.js'), import('../lib/lidar-marks.js'), import('../lib/look.js'), import('../lib/photo.js'), import('../../public/shade/structures.js')]);
  const key = JSON.parse(readFileSync(join(dir, 'meta.json'), 'utf8')).map, g = JSON.parse(readFileSync(squares, 'utf8')), m = await readMap(key), model = await readModel(key, m.ownerId), origin = [m.lng, m.lat], pad = 40;
  const box = [g.i0 * g.cellM - pad, g.j0 * g.cellM - pad, (g.i0 + g.w) * g.cellM + pad, (g.j0 + g.h) * g.cellM + pad], P = returnsFrom({ ...gridsFromModel(model, { origin, box, lawn: [], S, toMerc }), model });
  if (!P) throw new Error('no returns');
  const pic = lidarPicture(box, P, CELL, { noRaised: true, noTrees: true }), png = new PNG({ width: pic.W, height: pic.H }); png.data = Buffer.from(pic.rgba);
  // (black, and no picture at all, where no return lies within 2 m or so)
  const B = 8, bw = Math.ceil(pic.W / B) + 2, any = new Uint8Array(bw * (Math.ceil(pic.H / B) + 2)); let seen = 0;
  for (let i = 0; i < P.n; i++) { const c = Math.floor((P.e(i) - pic.e0) / CELL), r = Math.floor((pic.n1 - P.nn(i)) / CELL); if (c >= 0 && r >= 0 && c < pic.W && r < pic.H) for (const y of [0, 1, 2]) for (const x of [0, 1, 2]) any[(Math.floor(r / B) + y) * bw + Math.floor(c / B) + x] = 1; }
  for (let r = 0; r < pic.H; r++) for (let c = 0; c < pic.W; c++) { if (any[(Math.floor(r / B) + 1) * bw + Math.floor(c / B) + 1]) seen++; else png.data.fill(0, (r * pic.W + c) * 4, (r * pic.W + c) * 4 + 4); }
  const s = model.meta?.lidar?.shift, k = Math.cos((origin[1] * Math.PI) / 180);
  writeFileSync(join(out, 'lidar.png'), PNG.sync.write(png)); writeFileSync(join(out, 'grid.json'), JSON.stringify({ e0: pic.e0, n1: pic.n1, cell: CELL, W: pic.W, H: pic.H, shift: s ? [s[0] * k, s[1] * k] : null }));
  console.log(`  THE LIDAR'S GROUND BRIGHTNESS drawn, ${(pic.W * CELL).toFixed(0)} x ${(pic.H * CELL).toFixed(0)} m, returns on ${((100 * seen) / pic.W / pic.H).toFixed(0)}% of it. The shade map had moved this lidar ${s ? `${(Math.hypot(...s) * k / FT).toFixed(1)} ft to lie on its photo` : 'by nothing'} when it made the file.`);
}

function selftest() {
  const W = 400, H = 360, px = new Uint8ClampedArray(W * H * 4).fill(255); let s = 7; const rnd = () => (s = (s * 16807) % 2147483647) / 2147483647, v = new Float32Array(W * H).fill(120);
  for (let i = 0; i < 60; i++) { const x = rnd() * W, y = rnd() * H, w = 12 + rnd() * 60, h = 8 + rnd() * 40, g = 40 + rnd() * 180; for (let r = Math.floor(y); r < Math.min(H, y + h); r++) for (let c = Math.floor(x); c < Math.min(W, x + w); c++) v[r * W + c] = g; }
  const pic = (dx, dy) => { const o = px.slice(); for (let r = 0; r < H; r++) for (let c = 0; c < W; c++) { const a = Math.min(W - 1, Math.max(0, c - dx)), b = Math.min(H - 1, Math.max(0, r - dy)); o.fill(v[b * W + a], (r * W + c) * 4, (r * W + c) * 4 + 3); } return { data: o, width: W, height: H }; };
  // a photo whose ground lies 8 squares (2 m) east and 4 (1 m) north of the lidar's: a match that says so differs by nothing
  const G = { e0: -50, n1: 45, cell: CELL }, said = [], R = compare(G, pic(0, 0), [{ name: 'a', img: pic(8, -4), at: [2, 1], turn: 0, size: 0, answers: 9 }, { name: 'b', img: pic(-6, 0), at: [-1.5, 0], turn: 0, size: 0.01, answers: 9 }, { name: 'c', img: pic(8, -4), at: [2, -1], turn: 0, size: 0, answers: 9 }], [0, 0], (l) => said.push(l));
  if (!(R[0].off < 0.3 && R[1].off < 0.3 && Math.abs(R[2].off - 2 / FT) < 0.4)) throw new Error(`off by ${R.map((r) => r.off)}`);
  if (!/a and b.*differ by 0\.[0-3] ft/.test(said.join('\n'))) throw new Error(said.join('\n'));
  console.log('on-photo-check: ok');
}

async function main() {
  const [what, a, b, c] = process.argv.slice(2);
  if (what === '--selftest') return selftest();
  if (what === 'lidar') return lidarPic(a, b, c);
  if (!existsSync(join(a, 'lidar.png'))) return console.log('  THE CHECK WITH NO WALK: no lidar picture, so not asked.');
  const G = JSON.parse(readFileSync(join(a, 'grid.json'), 'utf8')), J = JSON.parse(readFileSync(b, 'utf8'));
  console.log('IS THE PLACE IT FINDS THE TRUE ONE? The same photos asked with no walk in it (the corners laid the walks on the lidar, so a right match is off by what the photo itself is):');
  compare(G, read(join(a, 'lidar.png')), J.each.map((p, i) => ({ ...p, img: read(join(a, `on-${i}.png`)) })), J.mid); return null;
}

// (an error may name the map: only its kind is said)
if (process.argv[1] && import.meta.url === new URL(`file://${process.argv[1]}`).href) main().catch((e) => { console.log(`  THE CHECK WITH NO WALK: not to be had (${process.argv[2] === '--selftest' ? e.stack : e?.name || 'an error'}).`); process.exit(1); });
