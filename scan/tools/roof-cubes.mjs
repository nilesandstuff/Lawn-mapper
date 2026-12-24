/**
 * ROOFS BY THEIR HEIGHT, ON MADE-UP HOUSES (core session, 2026-12-24; docs/TWIN-TUNING.md 6.54, 6.56). The shade map's cubes are a metre wide and a metre tall, so a roof stands some 1.5 ft too
 * tall in them, its rim is smeared, and the walls under it are partly open. This holds the cure (scan/tools/roofs.mjs: a ray stopped AT the roof's height, on half-metre squares) against houses
 * whose every line of light is known, beside the map as it is today. It makes no map and changes none.
 *
 *   node scan/tools/roof-cubes.mjs --selftest
 *   node scan/tools/roof-cubes.mjs run [--lots 60] [--per 2,4,8] [--seed 1] [--things plain,chimney,porch,dormer,overcrown,bytree,offlevel,evergreen,trees] [--arms today,roofs,column,...] [--set name=number,..]
 *   node scan/tools/roof-cubes.mjs choose [--lots 24] [--per 2,4,8] --set name=a:b:c      a constant of roofs.mjs tried at several values, on houses the tables never show (other seeds)
 *   node scan/tools/roof-cubes.mjs time
 *   node scan/tools/roof-cubes.mjs --write <dir>       one made-up lot in the bench's own files (tune-score.mjs grid and light) with light-roofs.f32 and light-roofs-under.u8 beside them
 *
 * THE TRUTH IS FROM OUTSIDE THE CODE UNDER TEST. A house here is a union of convex bodies (its walls up under its roof, and its roof as thin slabs that reach past the walls), and a line of light
 * meets it or does not, by arithmetic on planes: no cube, no grid, no step. A tree is an ellipsoid or a cone of even stuff, and light passes exp(- stuff x path) of itself through it. The laser is
 * cast at the same bodies: every pulse 19 lines over a spot 0.4 m wide, whose echoes are told apart when they are 0.8 m apart in range, so a pulse on a roof's edge splits as a real one does.
 * THE MAP is the real one: passes.js onePass, structures.js flagStrays, trees-model.js treesModel, model-out.js finishedModel as rebuild.js calls them, then light-worker.js's own reading of that
 * file, and rays.js's own transmittance along sun.js's own path. The roofs by height are put into the light by a wrapper round it (lightOf, below); that the same three lines inside rays.js give
 * the same light is in the self-test.
 *
 * Everything here is made up: it may print anything, and prints feet, hours and shares.
 */
import { existsSync, mkdirSync, mkdtempSync, readFileSync, rmSync, writeFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join, resolve } from 'node:path';
import { fileURLToPath, pathToFileURL } from 'node:url';
import { GRASS_M, SOLID_MU, solidAtGrass } from '../../public/shade/canopy.js';
import { mercScale, toMerc } from '../../public/shade/ept.js';
import { gridOver } from '../../public/shade/grid.js';
import { makeColumns } from '../../public/shade/las.js';
import { finishedModel } from '../../public/shade/model-out.js';
import { onePass } from '../../public/shade/passes.js';
import { cellMetres, groundAt, transmittance } from '../../public/shade/rays.js';
import { leafCalendar, muWithLeaves } from '../../public/shade/seasonal.js';
import { BUILDING, STRUCTURE, flagStrays } from '../../public/shade/structures.js';
import { sunPath } from '../../public/shade/sun.js';
import { treesModel } from '../../public/shade/trees-model.js';
import { KNOBS, SLAB_M, roofCubes, roofHeights, roofStops } from './roofs.mjs';

const FT = 3.28084, RAD = Math.PI / 180;
const LAT = 42, LNG = -1, KM = mercScale(LAT), [OX, OY] = toMerc([LNG, LAT]);
export const DAYS = [['21 Dec', Date.UTC(2026, 11, 21, 12)], ['20 Apr', Date.UTC(2026, 3, 20, 12)], ['21 Jun', Date.UTC(2026, 5, 21, 12)]];
const STEP_MIN = 20;                                  // light-worker.js's own step for its month table and the season
const START_M = 0.1;                                  // rays.js: where a ray starts over the ground
/** A made-up year for 42 N (only the leaf calendar reads it): coldest -4.5 C in late January, warmest 22.5 in late July. */
const YEAR = Array.from({ length: 365 }, (_, k) => 9 - 13.5 * Math.cos((2 * Math.PI * (k - 24)) / 365));

export function rng(seed) { let a = (seed * 2654435761) >>> 0; return () => { a = (a + 0x6d2b79f5) >>> 0; let t = a; t = Math.imul(t ^ (t >>> 15), t | 1); t ^= t + Math.imul(t ^ (t >>> 7), t | 61); return ((t ^ (t >>> 14)) >>> 0) / 4294967296; }; }
const gauss = (r) => Math.sqrt(-2 * Math.log(1 - r())) * Math.cos(2 * Math.PI * r());
const between = (r, a, b) => a + (b - a) * r();
const pick = (r, a) => a[Math.min(a.length - 1, Math.floor(r() * a.length))];

// ---------------------------------------------------------------------------------------------- bodies

/** A convex body from half-spaces [a, b, c, d]: a e + b n + c z <= d, with a ball round it (from its corners) for a quick no. */
function convex(planes, tag = {}) {
  const m = planes.length, P = new Float64Array(4 * m), pts = [];
  planes.forEach((q, i) => { const L = Math.hypot(q[0], q[1], q[2]); for (let j = 0; j < 4; j++) P[4 * i + j] = q[j] / L; });
  const inside = (p) => { for (let i = 0; i < m; i++) if (P[4 * i] * p[0] + P[4 * i + 1] * p[1] + P[4 * i + 2] * p[2] > P[4 * i + 3] + 1e-7) return false; return true; };
  for (let i = 0; i < m; i++) for (let j = i + 1; j < m; j++) for (let k = j + 1; k < m; k++) {
    const [a, b, c] = [i, j, k].map((q) => [P[4 * q], P[4 * q + 1], P[4 * q + 2], P[4 * q + 3]]);
    const det = a[0] * (b[1] * c[2] - b[2] * c[1]) - a[1] * (b[0] * c[2] - b[2] * c[0]) + a[2] * (b[0] * c[1] - b[1] * c[0]);
    if (Math.abs(det) < 1e-9) continue;
    const p = [(a[3] * (b[1] * c[2] - b[2] * c[1]) - a[1] * (b[3] * c[2] - b[2] * c[3]) + a[2] * (b[3] * c[1] - b[1] * c[3])) / det,
      (a[0] * (b[3] * c[2] - b[2] * c[3]) - a[3] * (b[0] * c[2] - b[2] * c[0]) + a[2] * (b[0] * c[3] - b[3] * c[0])) / det,
      (a[0] * (b[1] * c[3] - b[3] * c[1]) - a[1] * (b[0] * c[3] - b[3] * c[0]) + a[3] * (b[0] * c[1] - b[1] * c[0])) / det];
    if (inside(p)) pts.push(p);
  }
  if (pts.length < 4) return null;                    // nothing there (a slab cut away whole)
  const c = [0, 1, 2].map((q) => pts.reduce((s, p) => s + p[q], 0) / pts.length), r = Math.max(...pts.map((p) => Math.hypot(p[0] - c[0], p[1] - c[1], p[2] - c[2])));
  return { P, m, c, r, pts, ...tag };
}
const T01 = [0, 0];                                   // where hit() leaves the two ends of a crossing
/** Does the line o + t d (t > 0) cross the body? The ends of the crossing go to T01. */
function hit(B, ox, oy, oz, dx, dy, dz) {
  const cx = B.c[0] - ox, cy = B.c[1] - oy, cz = B.c[2] - oz, tc = cx * dx + cy * dy + cz * dz;
  if (cx * cx + cy * cy + cz * cz - tc * tc > B.r * B.r) return false;
  if (B.rad) {                                        // an ellipsoid
    const [a, b, c] = B.rad, X = -cx / a, Y = -cy / b, Z = -cz / c, U = dx / a, V = dy / b, W = dz / c, A = U * U + V * V + W * W, h = X * U + Y * V + Z * W, q = h * h - A * (X * X + Y * Y + Z * Z - 1);
    if (q <= 0) return false;
    const s = Math.sqrt(q); T01[0] = Math.max(0, (-h - s) / A); T01[1] = (-h + s) / A; return T01[1] > T01[0];
  }
  let t0 = 0, t1 = Infinity; const P = B.P;
  for (let i = 0; i < 4 * B.m; i += 4) {
    const v = P[i] * dx + P[i + 1] * dy + P[i + 2] * dz, d = P[i + 3] - P[i] * ox - P[i + 1] * oy - P[i + 2] * oz;
    if (v > 1e-12) { const t = d / v; if (t < t1) t1 = t; } else if (v < -1e-12) { const t = d / v; if (t > t0) t0 = t; } else if (d < 0) return false;
    if (t0 >= t1) return false;
  }
  T01[0] = t0; T01[1] = t1; return true;
}

/** A house's own frame: u along its ridge, v across, turned by phi and set at (e, n). half(a, b, c, d): a u + b v + c z <= d, as the world has it. */
function frame(e, n, phi) {
  const C = Math.cos(phi), S = Math.sin(phi);
  return { half: ([a, b, c, d]) => { const A = a * C - b * S, B = a * S + b * C; return [A, B, c, d + A * e + B * n]; }, at: (u, v) => [e + u * C - v * S, n + u * S + v * C], to: (x, y) => [(x - e) * C + (y - n) * S, -(x - e) * S + (y - n) * C], turn: (q) => phi + q };
}
const OVER_M = 0.25;                                  // how thick a roof is, straight down (rafters and boards)

/**
 * A part of a house: walls on the rectangle [u0, u1] x [v0, v1], the roof the lowest of its planes (each [a, b, c0]: z = c0 + a u + b v), reaching `over` past the walls (and `rake` past the ends).
 * open: no walls, posts instead. -> bodies, the roof's and the walls' outlines
 */
function part(F, { u: [u0, u1], v: [v0, v1], planes, over = 0, rake = over, floor, open = false, name = 'house', thick = OVER_M }) {
  const out = [], box = (a, b, c, d) => [[-1, 0, 0, -a], [1, 0, 0, b], [0, -1, 0, -c], [0, 1, 0, d]], tops = planes.map(([a, b, c]) => [-a, -b, 1, c]);
  if (!open) out.push(convex([...box(u0, u1, v0, v1), ...tops, [0, 0, -1, -floor]].map(F.half), { walls: true, name }));
  const eave = box(u0 - rake, u1 + rake, v0 - over, v1 + over);
  for (const [a, b, c] of planes) { const s = convex([...eave, ...tops, [a, b, -1, thick - c]].map(F.half), { roof: true, name }); if (s) out.push(s); }
  if (open) for (const [u, v] of open) out.push(convex([...box(u - 0.08, u + 0.08, v - 0.08, v + 0.08), ...tops, [0, 0, -1, -floor]].map(F.half), { post: true, name }));
  const rect = (a, b, c, d) => ({ F, a, b, c, d });
  return { bodies: out, roofs: [rect(u0 - rake, u1 + rake, v0 - over, v1 + over)], walls: open ? [] : [rect(u0, u1, v0, v1)], posts: open || [] };
}
const gable = (u0, u1, v0, v1, he, s) => [[0, s, he - s * v0], [0, -s, he + s * v1]];
const hip = (u0, u1, v0, v1, he, s) => [...gable(u0, u1, v0, v1, he, s), [s, 0, he - s * u0], [-s, 0, he + s * u1]];
const lean = (v0, v1, z0, z1) => [[0, (z1 - z0) / (v1 - v0), z0 - (v0 * (z1 - z0)) / (v1 - v0)]];

/** How far (e, n) stands outside a rectangle of a house's frame; under nought inside it. */
function away(R, e, n) { const [u, v] = R.F.to(e, n), x = Math.max(R.a - u, u - R.b), y = Math.max(R.c - v, v - R.d); return x > 0 && y > 0 ? Math.hypot(x, y) : Math.max(x, y); }

const ball = (e, n, z, a, b, c, bare, leaf, tag = {}) => ({ c: [e, n, z], rad: [a, b, c], r: Math.max(a, b, c), bare, leaf, ...tag });
/** A cone of needles, ten-sided. */
function cone(e, n, z0, z1, R, stuff, tag = {}) { const s = R / (z1 - z0), P = [[0, 0, -1, -z0]]; for (let i = 0; i < 10; i++) { const a = (2 * Math.PI * i) / 10, x = Math.cos(a), y = Math.sin(a); P.push([x, y, s, x * e + y * n + s * z1]); } return { ...convex(P), bare: stuff, leaf: stuff, ever: true, ...tag }; }

// ---------------------------------------------------------------------------------------------- lots

export const THINGS = {
  plain: 'plain houses (gable, hip, low, flat; ells, garages, sheds)', chimney: 'a chimney', porch: 'a porch or a carport on posts', dormer: 'dormers', overcrown: 'a crown over part of the roof',
  bytree: 'a tree against the wall', offlevel: 'the flight laid 1 ft off', evergreen: 'dense evergreens, no house', trees: 'bare trees, no house',
};
const HALF = 17.5, BOX = 31;                          // the lot, half its side (0.3 acre); the lidar read, half its side

/** One made-up lot: { solids, media, ground(e, n), slope, roofs, walls, ... }, metres east and north of its middle. */
export function madeLot(thing, seed, o = {}) {
  const r = rng(seed * 7919 + 13), base = 100 + r(), steep = r() < 0.5 ? 0 : between(r, 0.03, 0.1), dw = 2 * Math.PI * r(), slope = [steep * Math.cos(dw), steep * Math.sin(dw)];
  const ground = (e, n) => base + slope[0] * e + slope[1] * n, L = { thing, seed, base, slope, ground, solids: [], media: [], roofs: [], walls: [], posts: [], house: null, jog: [r(), r()], off: thing === 'offlevel' ? (() => { const a = 2 * Math.PI * r(); return [0.3048 * Math.cos(a), 0.3048 * Math.sin(a)]; })() : [0, 0] };
  const add = (p) => { L.solids.push(...p.bodies.filter(Boolean)); L.roofs.push(...p.roofs); L.walls.push(...p.walls); for (const q of p.posts) L.posts.push(p.roofs[0].F.at(...q)); };
  /* two trees far off in the margin: the summer photo's own line between roof and tree needs some (structures.js greenCut). They are taken out of the light, of the map's and of the truth's alike. */
  for (const [e, n] of [[-BOX + 5.5, BOX - 5.5], [BOX - 5.5, BOX - 5.5]]) L.media.push(ball(e, n, ground(e, n) + 7, 4, 4, 4, 0.25, 0.5, { far: true }));
  if (thing === 'trees' || thing === 'evergreen') {
    if (thing === 'trees') for (let i = 0; i < 9; i++) { const e = between(r, -HALF, HALF), n = between(r, -HALF, HALF), R = between(r, 2, 4.5), z = ground(e, n) + between(r, 2, 4) + R; L.media.push(ball(e, n, z, R, R, R * between(r, 0.8, 1.2), between(r, 0.12, 0.3), 0.5)); }
    else {
      const a = 2 * Math.PI * r(), F = frame(between(r, -4, 4), between(r, -4, 4), a), sort = o.sort ?? pick(r, ['row', 'yew', 'hedge']); L.sort = sort;
      if (sort === 'row') { const N = 5 + Math.floor(3 * r()), gap = between(r, 2.6, 3.4); for (let i = 0; i < N; i++) { const [e, n] = F.at((i - (N - 1) / 2) * gap, between(r, -0.4, 0.4)), g = ground(e, n); L.media.push(cone(e, n, g + 0.1, g + between(r, 7, 11), between(r, 2.2, 3), 4)); } }
      if (sort === 'yew') for (let i = 0; i < 9; i++) { const [e, n] = F.at(between(r, -5.5, 5.5), between(r, -2.5, 2.5)), R = between(r, 1.6, 2.8), g = ground(e, n); L.media.push(ball(e, n, g + between(r, 1.5, 3), R, R, between(r, 1.6, 2.6), 4, 4, { ever: true })); }
      if (sort === 'hedge') { const he = between(r, 2.6, 4), g = ground(...F.at(0, 0)), b = convex([[-1, 0, 0, 10], [1, 0, 0, 10], [0, -1, 0, 1.6], [0, 1, 0, 1.6], [0, 0, 1, g + he], [0, 0, -1, 1 - g]].map(F.half)); L.media.push({ ...b, bare: 4, leaf: 4, ever: true }); for (let i = 0; i < 26; i++) { const [e, n] = F.at(between(r, -9.5, 9.5), between(r, -1.2, 1.2)); L.media.push(ball(e, n, g + he - 0.1, between(r, 0.4, 1), between(r, 0.4, 1), between(r, 0.15, 0.45), 4, 4, { ever: true })); } }
    }
    return L;
  }
  /* the house */
  const phi = 2 * Math.PI * r(), F = frame(between(r, -3, 3), between(r, -3, 3), phi), len = between(r, 10, 16), wid = between(r, 7.5, 10.5), kind = o.kind ?? ['gable', 'hip', 'gable', 'low'][seed % 4], pitch = o.pitch ?? (kind === 'low' ? pick(r, [0.25, 1, 2]) : 3 + Math.floor(10 * r()));
  const s = pitch / 12, over = between(r, 0.3, 0.6), z0 = Math.max(...[[-len / 2, -wid / 2], [len / 2, wid / 2], [-len / 2, wid / 2], [len / 2, -wid / 2]].map((q) => ground(...F.at(...q)))), he = z0 + (o.eave ?? between(r, 2.4, 6)), floor = base - 6;
  const planesOf = (u0, u1, v0, v1, h) => (kind === 'low' ? lean(v0, v1, h, h + s * (v1 - v0)) : (kind === 'hip' ? hip : gable)(u0, u1, v0, v1, h, s));
  L.house = { F, len, wid, kind, pitch, over, eave: he - z0, ridge: he + (kind === 'low' ? s * wid : (s * wid) / 2) };
  add(part(F, { u: [-len / 2, len / 2], v: [-wid / 2, wid / 2], planes: planesOf(-len / 2, len / 2, -wid / 2, wid / 2, he), over, floor }));
  if (kind !== 'low' && r() < 0.45) {                 // an ell, its ridge across the house's, no higher
    const w2 = between(r, 4.5, Math.min(wid, 7)), out = between(r, 2.5, 5), uc = between(r, -len / 2 + w2 / 2 + 0.3, len / 2 - w2 / 2 - 0.3), F2 = frame(...F.at(uc, wid / 2), phi + Math.PI / 2);
    add(part(F2, { u: [-wid / 2, out], v: [-w2 / 2, w2 / 2], planes: gable(0, 0, -w2 / 2, w2 / 2, he, s), over, rake: 0.3, floor, name: 'ell' }));
  }
  const spot = (away_) => { for (let i = 0; i < 60; i++) { const a = 2 * Math.PI * r(), q = [between(r, 8, 15) * Math.cos(a), between(r, 8, 15) * Math.sin(a)]; if (L.walls.every((R) => away(R, ...q) > away_)) return q; } return null; };
  if (r() < 0.5) {                                    // a garage, against the house's end or by itself
    const gs = pick(r, [3, 4, 5, 6]) / 12, gh = between(r, 2.4, 2.9), by = r() < 0.5, p = by ? F.at(len / 2 + 2.9, between(r, -1, 1)) : spot(6.5);
    if (p) { const Fg = frame(...p, by ? phi : phi + pick(r, [0, Math.PI / 2])), zg = Math.max(ground(...p), by ? z0 : -1e9); add(part(Fg, { u: [-3, 3], v: [-3, 3], planes: gable(-3, 3, -3, 3, Math.min(zg + gh, by ? he : 1e9), gs), over: 0.35, floor, name: 'garage' })); }
  }
  if (r() < 0.5) {                                    // a shed
    const p = spot(4.5); if (p) { const Fs = frame(...p, 2 * Math.PI * r()), a = between(r, 1.2, 1.8), b = between(r, 1.2, 1.5), zg = ground(...p); add(part(Fs, { u: [-a, a], v: [-b, b], planes: gable(-a, a, -b, b, zg + between(r, 1.9, 2.4), pick(r, [4, 6, 8]) / 12), over: 0.12, floor, name: 'shed' })); }
  }
  if (thing === 'chimney') { const u = between(r, -len / 2 + 1, len / 2 - 1), v = between(r, -1.5, 1.5), a = between(r, 0.35, 0.55), b = between(r, 0.3, 0.45); add(part(F, { u: [u - a, u + a], v: [v - b, v + b], planes: [[0, 0, L.house.ridge + between(r, 0.6, 1.2)]], floor: he, name: 'chimney' })); L.chimney = F.at(u, v); }
  if (thing === 'porch') {
    const deep = between(r, 1.8, 3), a = between(r, 1.8, 4), u = between(r, -len / 2 + a, Math.max(-len / 2 + a, len / 2 - a)), zh = Math.min(he - over * s - 0.35, z0 + 3.1), zl = zh - deep * pick(r, [0.5, 1, 2]) / 12;
    if (r() < 0.65) add(part(F, { u: [u - a, u + a], v: [-wid / 2 - deep, -wid / 2], planes: lean(-wid / 2 - deep, -wid / 2, zl, zh), over: 0.2, floor, thick: 0.2, open: [[u - a + 0.1, -wid / 2 - deep + 0.1], [u + a - 0.1, -wid / 2 - deep + 0.1], [u, -wid / 2 - deep + 0.1]], name: 'porch' }));
    else { const p = spot(4.5) || [14, 14], Fc = frame(...p, 2 * Math.PI * r()), zg = ground(...p) + between(r, 2.3, 2.7); add(part(Fc, { u: [-2.7, 2.7], v: [-1.8, 1.8], planes: gable(-2.7, 2.7, -1.8, 1.8, zg, pick(r, [1, 3, 4]) / 12), over: 0.25, floor, thick: 0.15, open: [[-2.6, -1.7], [2.6, -1.7], [-2.6, 1.7], [2.6, 1.7]], name: 'carport' })); }
  }
  if (thing === 'dormer' && kind !== 'low') for (const u of len > 12 ? [-len / 4, len / 4] : [between(r, -1.5, 1.5)]) {
    const a = between(r, 0.9, 1.6), vf = -wid / 2 + between(r, 0.4, 1), zf = he + s * (vf + wid / 2), top = Math.min(zf + between(r, 1.3, 1.7), L.house.ridge - 0.15), shed = r() < 0.4;
    if (top - zf > 0.7) add(part(F, { u: [u - a, u + a], v: [vf, 0], planes: shed ? [[0, Math.max(0.05, (L.house.ridge - 0.1 - top) / -vf), top - vf * Math.max(0.05, (L.house.ridge - 0.1 - top) / -vf)]] : [[Math.min(s, 0.4), 0, top - Math.min(s, 0.4) * u], [-Math.min(s, 0.4), 0, top + Math.min(s, 0.4) * u]], over: 0, rake: 0.2, floor: he, name: 'dormer' }));
  }
  if (thing === 'overcrown') { const [e, n] = F.at(pick(r, [-1, 1]) * (len / 2 + between(r, -1.5, 1)), pick(r, [-1, 1]) * (wid / 2 + between(r, -1.5, 1))), R = between(r, 3.5, 5.5), b = between(r, 2.6, 4), z = L.house.ridge + between(r, 0.8, 2) + b; L.media.push(ball(e, n, z, R, R, b, between(r, 0.12, 0.3), 0.5)); }
  if (thing === 'bytree') { const side = pick(r, [0, 1, 2, 3]), d = between(r, 0.6, 2), q = side < 2 ? [between(r, -len / 3, len / 3), (side ? 1 : -1) * (wid / 2 + d)] : [(side === 2 ? 1 : -1) * (len / 2 + d), between(r, -wid / 3, wid / 3)], [e, n] = F.at(...q), g = ground(e, n), R = between(r, 1, 2.6); if (r() < 0.5) L.media.push(ball(e, n, g + between(r, 1.8, 3) + R * 1.3, R, R, R * 1.3, between(r, 0.2, 0.5), 0.6)); else L.media.push(cone(e, n, g + 0.1, g + between(r, 4, 8), Math.min(R, 1.8), 3)); }
  return L;
}

/** The share of the light along (dx, dy, dz) that reaches (e, n, z), by arithmetic. leaf: how far the leaves are out. */
export function truly(L, e, n, z, dx, dy, dz, leaf = 0) {
  if (dz - L.slope[0] * dx - L.slope[1] * dy <= 0) return 0;
  for (const B of L.solids) if (hit(B, e, n, z, dx, dy, dz)) return 0;
  let tau = 0; for (const B of L.media) if (!B.far && hit(B, e, n, z, dx, dy, dz)) tau += (T01[1] - T01[0]) * (B.bare + leaf * Math.max(0, B.leaf - B.bare));
  return Math.exp(-tau);
}

// ---------------------------------------------------------------------------------------------- the flight

const SPOT = [[0, 0], ...Array.from({ length: 6 }, (_, i) => [0.1 * Math.cos(i * 60 * RAD), 0.1 * Math.sin(i * 60 * RAD)]), ...Array.from({ length: 12 }, (_, i) => [0.19 * Math.cos(i * 30 * RAD), 0.19 * Math.sin(i * 30 * RAD)])];

/** The lot flown over: `per` pulses a square metre. -> las.js columns, laid `L.off` out of their place. */
export function flown(L, per, seed, { noise = null } = {}) {
  const r = rng(seed * 104729 + 7), sd = noise ?? between(r, 0.03, 0.05), swaths = per > 3 ? 2 : 1, az = 2 * Math.PI * r(), dirs = Array.from({ length: swaths }, (_, i) => { const t = between(r, 0, 15) * RAD, a = az + i * Math.PI; return [Math.sin(t) * Math.cos(a), Math.sin(t) * Math.sin(a), -Math.cos(t)]; });
  const out = [], n = Math.round(per * 4 * BOX * BOX), bright = new Map(), of = (B) => { if (!bright.has(B.name)) bright.set(B.name, between(r, 250, 900)); return bright.get(B.name); }, ts = new Float64Array(SPOT.length), what = new Uint8Array(SPOT.length), who = new Array(SPOT.length);
  for (let i = 0; i < n; i++) {
    const e = between(r, -BOX, BOX), nn = between(r, -BOX, BOX), d = dirs[i % swaths], back = 45 / -d[2], g = L.ground(e, nn), o = [e - d[0] * back, nn - d[1] * back, g - d[2] * back];
    SPOT.forEach(([a, b], q) => {
      const x = o[0] + a, y = o[1] + b, z = o[2]; let t = (z - L.ground(x, y)) / (L.slope[0] * d[0] + L.slope[1] * d[1] - d[2]), w = 1, B0 = null;
      for (const B of L.solids) if (hit(B, x, y, z, ...d) && T01[0] < t) { t = T01[0]; w = 2; B0 = B; }
      for (const B of L.media) if (hit(B, x, y, z, ...d)) { const s = T01[0] - Math.log(1 - r()) / B.bare; if (s < T01[1] && s < t) { t = s; w = 3; B0 = B; } }
      ts[q] = t; what[q] = w; who[q] = B0;
    });
    /* the echoes: the thickest half metre or so of range first, what lies within 0.8 m of it gone with it */
    const left = [...ts.keys()].sort((a, b) => ts[a] - ts[b]), got = [];
    while (left.length && got.length < 5) {
      let best = 0, at = 0; for (let a = 0, b = 0; a < left.length; a++) { while (b < left.length && ts[left[b]] - ts[left[a]] <= 0.6) b++; if (b - a > best) { best = b - a; at = a; } }
      if (best < 2) break;
      const in_ = left.slice(at, at + best), mid = in_.reduce((a, q) => a + ts[q], 0) / best; got.push({ t: mid, n: best, w: in_.map((q) => what[q]).sort()[best >> 1], B: who[in_[best >> 1]] });
      for (let q = left.length - 1; q >= 0; q--) if (Math.abs(ts[left[q]] - mid) < 0.8) left.splice(q, 1);
    }
    got.sort((a, b) => a.t - b.t);
    got.forEach((c, q) => { out.push([o[0] + d[0] * c.t + L.off[0] + 0.03 * gauss(r), o[1] + d[1] * c.t + L.off[1] + 0.03 * gauss(r), o[2] + d[2] * c.t + sd * gauss(r), q + 1, got.length, c.w === 1 && q === got.length - 1 && r() < 0.8 ? 2 : 1, Math.round(((c.w === 1 ? 600 : c.w === 2 ? of(c.B || {}) : between(r, 150, 450)) * c.n * between(r, 0.9, 1.1)) / SPOT.length)]); });
  }
  const c = makeColumns(out.length);
  out.forEach((p, i) => { c.x[i] = OX + p[0] / KM; c.y[i] = OY + p[1] / KM; c.z[i] = p[2]; c.ret[i] = p[3]; c.nret[i] = p[4]; c.cls[i] = p[5]; c.intensity[i] = p[6]; c.leaf[i] = 1; });
  return c;
}

/** The summer photo's green over the grid, a column a number: roofs dull, trees and grass green. */
function photo(L, grid, r) {
  const out = new Float32Array(grid.w * grid.h);
  for (let y = 0; y < grid.h; y++) for (let x = 0; x < grid.w; x++) {
    const [e, n] = placeOf(grid, x + 0.5, y + 0.5), top = 200; let t = Infinity, green = true;
    for (const B of L.solids) if (hit(B, e, n, top, 0, 0, -1) && T01[0] < t) { t = T01[0]; green = false; }
    for (const B of L.media) if (hit(B, e, n, top, 0, 0, -1) && T01[0] < t) { t = T01[0]; green = true; }
    out[y * grid.w + x] = (green ? 0.35 : 0.02) + 0.04 * gauss(r);
  }
  return out;
}
/** Grid cells -> metres of the lot, and back. */
const placeOf = (g, gx, gy) => [(g.x0 + gx * g.cell - OX) * KM, (g.y1 - gy * g.cell - OY) * KM];
const cellAt = (g, e, n) => [(OX + e / KM - g.x0) / g.cell, (g.y1 - OY - n / KM) / g.cell];

/** The lot as the shade map makes it: rebuild.js's calls in its order, then light-worker.js buildFromModel's reading of the file. */
export async function mapped(L, cols0, seed) {
  const box = [OX - (BOX + L.jog[0]) / KM, OY - (BOX + L.jog[1]) / KM, OX + (BOX + 1 - L.jog[0]) / KM, OY + (BOX + 1 - L.jog[1]) / KM], lot = [OX - HALF / KM, OY - HALF / KM, OX + HALF / KM, OY + HALF / KM], shift = [0, 0];
  const passes = onePass(cols0, lot, KM), cols = passes.cols; flagStrays(cols, gridOver(box, 1, LAT));
  const green = photo(L, gridOver(box, 1, LAT), rng(seed + 5)), { grid, model, season } = await treesModel(cols, box, shift, LAT, { flight: passes.season, green });
  const file = finishedModel({ model, season, cols, shift, now: new Date(Date.UTC(2026, 0, 1)) });
  return { grid, model, season, cols, shift, green, file };
}
/** light-worker.js buildFromModel and modelAt: the file's cubes at a share of the leaves. */
function lightModel(file, mu = file.arrays.mu, muOn = file.arrays.muOn) {
  const { grid: g, layers: { z0, dz, nz } } = file.meta, N = g.w * g.h, grid = { w: g.w, h: g.h, x0: g.x0, y1: g.y1, cell: g.cell, cellY: g.cellY || g.cell, lat: g.lat };
  let top = z0; for (let k = 0; k < N; k++) for (let l = nz - 1; l >= 0; l--) if (mu[k * nz + l] > 0 || muOn[k * nz + l] > 0) { top = Math.max(top, z0 + (l + 1) * dz); break; }
  const base = { grid, w: g.w, h: g.h, nz, dz, z0, ground: file.arrays.ground, mu, top }, kept = new Map();
  return { base, at: (f) => { const key = Math.round(f * 10) / 10; if (!kept.has(key)) kept.set(key, { ...base, mu: muWithLeaves({ muOff: mu, muOn }, key) }); return kept.get(key); } };
}
const CALENDAR = leafCalendar(YEAR);
const dayOf = (ms) => { const d = new Date(ms); return Math.floor((Date.UTC(d.getUTCFullYear(), d.getUTCMonth(), d.getUTCDate()) - Date.UTC(d.getUTCFullYear(), 0, 1)) / 86400000); };
export const PATHS = DAYS.map(([name, ms]) => ({ name, leaf: CALENDAR.share(dayOf(ms)), path: sunPath(LAT, LNG, ms, STEP_MIN) }));

// ---------------------------------------------------------------------------------------------- the light, by each way of reading the same flight

/** Is the line from (gx, gy, z) (the model's cells) along dir stopped by a roof? Marched as rays.js marches. */
export function roofed(roofs, model, gx, gy, z, dir, cm, stepM = 0.5) {
  const q = roofs.w / model.w, sx = (dir[0] / cm) * stepM * q, sy = (-dir[1] / cm) * stepM * q, sz = dir[2] * stepM; let x = gx * q, y = gy * q, zz = z;
  if (!(sz > 0)) return true;
  while (zz < roofs.max) { const x1 = x + sx, y1 = y + sy, z1 = zz + sz; if (x1 < -1 || y1 < -1 || x1 > roofs.w + 1 || y1 > roofs.h + 1) return false; if (roofStops(roofs, x, y, zz, x1, y1, z1)) return true; x = x1; y = y1; zz = z1; }
  return false;
}

/** A model file's cubes with `cubes` (roofs.mjs roofCubes) put in, for the light alone. */
function eased(file, cubes) { const mu = Float32Array.from(file.arrays.mu), muOn = Float32Array.from(file.arrays.muOn); cubes.i.forEach((q, j) => { mu[q] = cubes.off[j]; muOn[q] = cubes.on[j]; }); return [mu, muOn]; }
/** Every cube of the columns that have a roof, out (the plain form of the common rule: what stands over the roof stays). */
function emptied(file, roofs) {
  const { nz, z0, dz } = file.meta.layers, W = file.meta.grid.w, mu = Float32Array.from(file.arrays.mu), muOn = Float32Array.from(file.arrays.muOn), q = roofs.w / W, lid = new Map();
  roofs.top.forEach((t, f) => { if (t !== t) return; const k = ((((f / roofs.w) | 0) / q) | 0) * W + (((f % roofs.w) / q) | 0); lid.set(k, Math.max(lid.get(k) ?? -1, Math.min(nz - 1, Math.floor((t + 0.05 - z0) / dz)))); });
  for (const [k, l1] of lid) for (let l = 0; l <= l1; l++) mu[k * nz + l] = muOn[k * nz + l] = 0;
  return [mu, muOn];
}
/** arrays.roof (model-out.js), one height a metre column, solid from the grass up. */
function byColumn(file) { const { w, h } = file.meta.grid, top = new Float32Array(w * h).fill(NaN), under = new Uint8Array(w * h).fill(1); let max = -Infinity; for (let k = 0; k < w * h; k++) if (file.arrays.roof[k] === file.arrays.roof[k]) { top[k] = file.arrays.roof[k] + file.arrays.ground[k]; max = Math.max(max, top[k]); } return { w, h, top, under, max }; }

/** What is truly there, square by square of the common form: how much of it is roof, its middle height, and whether walls stand under it. (Laid off by the flight's own slip when `slip`.) */
export function trueRoofs(L, grid, { slip = false, n = 5 } = {}) {
  const w = 2 * grid.w, h = 2 * grid.h, top = new Float32Array(w * h).fill(NaN), under = new Uint8Array(w * h), share = new Float32Array(w * h), mean = new Float32Array(w * h).fill(NaN), [oe, on] = slip ? L.off : [0, 0], B = L.solids.filter((b) => !b.post); let max = -Infinity;
  for (let r = 0; r < h; r++) for (let c = 0; c < w; c++) {
    const [e0, n0] = placeOf(grid, (c + 0.5) / 2, (r + 0.5) / 2); if (!L.roofs.some((R) => away(R, e0 - oe, n0 - on) < 0.5)) continue;
    let has = 0, in_ = 0, z = 0; const f = r * w + c;
    for (let v = 0; v < n; v++) for (let u = 0; u < n; u++) { const [e, nn] = placeOf(grid, (c + (u + 0.5) / n) / 2, (r + (v + 0.5) / n) / 2); let t = Infinity, wall = false; for (const b of B) if (hit(b, e - oe, nn - on, 200, 0, 0, -1)) { if (T01[0] < t) t = T01[0]; if (b.walls) wall = true; } if (t < Infinity) { has++; z += 200 - t; if (wall) in_++; } }
    share[f] = has / (n * n); if (has) mean[f] = z / has; if (2 * has >= n * n) { top[f] = z / has; under[f] = 2 * in_ >= n * n ? 1 : 0; max = Math.max(max, top[f]); }
  }
  return { w, h, top, under, share, mean, max };
}

export const ARMS = {
  today: 'as it is today', roofs: 'THE ROOF BY HEIGHT (roofs.mjs)', column: 'arrays.roof, one height a metre column', ideal: 'the true roof on the same half-metre squares', plain: 'roofs.mjs, only the roofed columns emptied',
  trueedge: 'the true outline and walls, roofs.mjs heights', truetop: 'the true heights, roofs.mjs outline', truewalls: 'roofs.mjs, the true walls under it',
};
/** One lot flown and mapped: the ways asked for, each { model at a leaf share, roofs or null }. */
export async function ways(L, per, seed, arms, set = null) {
  const M = await mapped(L, flown(L, per, seed), seed), { file, model, season, cols, shift } = M, out = {}, t0 = performance.now(), roofs = roofHeights(cols, model, season.built, { shift, set }), t1 = performance.now(), cubes = roofCubes(roofs, cols, model, season, { shift }), t2 = performance.now();
  const far = []; for (const B of L.media) if (B.far) for (let k = 0; k < model.w * model.h; k++) { const [e, n] = placeOf(M.grid, (k % model.w) + 0.5, ((k / model.w) | 0) + 0.5); if (Math.hypot(e - B.c[0], n - B.c[1]) < B.r + 2.5) far.push(k); }
  const T = trueRoofs(L, M.grid), Ts = L.off[0] || L.off[1] ? trueRoofs(L, M.grid, { slip: true }) : T, nz = model.nz, way = (pair, R) => { const [a, b] = pair || [Float32Array.from(file.arrays.mu), Float32Array.from(file.arrays.muOn)]; for (const k of far) { a.fill(0, k * nz, (k + 1) * nz); b.fill(0, k * nz, (k + 1) * nz); } return { ...lightModel(file, a, b), roofs: R, off: a, on: b }; };
  const mix = (top, under) => { let max = -Infinity; const t = Float32Array.from(roofs.top, (_, f) => top(f)); for (const v of t) if (v > max) max = v; return { w: roofs.w, h: roofs.h, top: t, under: Uint8Array.from(roofs.top, (_, f) => under(f)), max }; };
  for (const a of arms) {
    if (a === 'today') out[a] = way(null, null);
    if (a === 'roofs') out[a] = way(eased(file, cubes), roofs);
    if (a === 'plain') out[a] = way(emptied(file, roofs), roofs);
    if (a === 'column') { const R = byColumn(file); out[a] = way(emptied(file, R), R); }
    if (a === 'ideal') { const m = way(eased(file, cubes), T); emptyIn(m, T, file); out[a] = m; }
    if (a === 'trueedge') { const near = nearest(roofs), R = mix((f) => (T.top[f] === T.top[f] ? near(f, T.top[f]) : NaN), (f) => T.under[f]), m = way(eased(file, cubes), R); emptyIn(m, R, file); out[a] = m; }
    if (a === 'truetop') { const near = nearest(T), R = mix((f) => (roofs.top[f] === roofs.top[f] ? near(f, roofs.top[f]) : NaN), (f) => roofs.under[f]); out[a] = way(eased(file, cubes), R); }
    if (a === 'truewalls') out[a] = way(eased(file, cubes), mix((f) => roofs.top[f], (f) => (T.top[f] === T.top[f] ? T.under[f] : 0)));
  }
  return { ...M, roofs, cubes, truth: T, slid: Ts, ways: out, ms: { roofs: t1 - t0, cubes: t2 - t1 } };
}
function emptyIn(m, R, file) { const { nz, z0, dz } = file.meta.layers, W = file.meta.grid.w; R.top.forEach((t, f) => { if (t !== t) return; const k = ((((f / R.w) | 0) / 2) | 0) * W + (((f % R.w) / 2) | 0), l1 = Math.min(nz - 1, Math.floor((t + 0.05 - z0) / dz)); for (let l = 0; l <= l1; l++) m.off[k * nz + l] = m.on[k * nz + l] = 0; }); }
/** R's height at a square, or that of its nearest square with one within 5 (else what is given). */
const nearest = (R) => (f, or) => { if (R.top[f] === R.top[f]) return R.top[f]; let best = or, bd = 26; const r = (f / R.w) | 0, c = f % R.w; for (let v = Math.max(0, r - 5); v <= Math.min(R.h - 1, r + 5); v++) for (let u = Math.max(0, c - 5); u <= Math.min(R.w - 1, c + 5); u++) { const t = R.top[v * R.w + u], d = (v - r) ** 2 + (u - c) ** 2; if (t === t && d < bd) { bd = d; best = t; } } return best; };

/** Spots of lawn, a metre apart, each at a random place in its metre: 1 ft and more outside every wall and post. */
export function lawnOf(L, seed) {
  const r = rng(seed + 991), out = []; const [hx, hy] = L.house ? L.house.F.at(0, 0) : [0, 0];
  for (let y = -HALF; y < HALF; y++) for (let x = -HALF; x < HALF; x++) {
    const e = x + r(), n = y + r(), d = Math.min(1e9, ...L.walls.map((R) => away(R, e, n)), ...L.posts.map((p) => Math.hypot(p[0] - e, p[1] - n) - 0.1)); if (d < 0.3048) continue;
    if (L.media.some((B) => B.ever && !B.far && hit(B, e, n, L.ground(e, n) + 3, 0, 0, -1) && T01[1] > 2.9)) continue;   // nor under an evergreen's skirt
    const a = Math.atan2(n - hy, e - hx) / RAD; out.push({ e, n, ft: L.walls.length ? d * FT : 0, side: Math.abs(a) <= 45 ? 'east' : Math.abs(a) >= 135 ? 'west' : a > 0 ? 'north' : 'south' });
  }
  return out;
}
/** The share of the beam every spot truly gets, spot by spot and step by step, on each of the three days. */
export function truthOf(L, spots) { return PATHS.map(({ path, leaf }) => { const out = new Float32Array(spots.length * path.length); spots.forEach((p, i) => path.forEach((s, j) => { out[i * path.length + j] = truly(L, p.e, p.n, L.ground(p.e, p.n) + START_M, ...s.dir, leaf); })); return out; }); }
/** The same by a way of the map: rays.js's own transmittance, and nought where a roof by height stands in the line. */
export function lightOf(way, spots) {
  const cm = cellMetres(way.base);
  return PATHS.map(({ path, leaf }) => {
    const m = way.at(leaf), out = new Float32Array(spots.length * path.length);
    spots.forEach((p, i) => { const [gx, gy] = cellAt(m.grid, p.e, p.n), z = groundAt(m, gx, gy) + START_M; path.forEach((s, j) => { out[i * path.length + j] = way.roofs && roofed(way.roofs, m, gx, gy, z, s.dir, cm) ? 0 : transmittance(m, gx, gy, z, s.dir, { cm }); }); });
    return out;
  });
}

export { T01, LAT, LNG, OX, OY, KM, FT, HALF, BOX, away, hit, placeOf, cellAt, lightModel, STEP_MIN, START_M };
