/**
 * ROOFS BY THEIR HEIGHT, ON MADE-UP HOUSES (core session, 2026-12-24; docs/TWIN-TUNING.md 6.54, 6.56). The shade map's cubes are a metre wide and a metre tall, so a roof stands some 1.5 ft too
 * tall in them, its rim is smeared, and the walls under it are partly open. This holds the cure (scan/tools/roofs.mjs: a ray stopped AT the roof's height, on half-metre squares) against houses
 * whose every line of light is known, beside the map as it is today. It makes no map and changes none.
 *
 *   node scan/tools/roof-cubes.mjs --selftest
 *   node scan/tools/roof-cubes.mjs run [--lots 60] [--per 2,4,8] [--seed 1] [--things plain,chimney,porch,dormer,overcrown,bytree,offlevel,evergreen,trees] [--arms today,roofs,column,...] [--set name=number,..]
 *        [--over metres] every overhang that wide; [--step metres] the second swath laid so much higher than the first; [--stuff a] the evergreens so dense, a metre (4)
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
import { GRASS_M, SOLID_MU, solidAtGrass } from '/home/user/Lawn-mapper/public/shade/canopy.js';
import { mercScale, toMerc } from '/home/user/Lawn-mapper/public/shade/ept.js';
import { gridOver } from '/home/user/Lawn-mapper/public/shade/grid.js';
import { makeColumns } from '/home/user/Lawn-mapper/public/shade/las.js';
import { finishedModel } from '/home/user/Lawn-mapper/public/shade/model-out.js';
import { onePass } from '/home/user/Lawn-mapper/public/shade/passes.js';
import { cellMetres, groundAt, transmittance } from '/home/user/Lawn-mapper/public/shade/rays.js';
import { leafCalendar, muWithLeaves } from '/home/user/Lawn-mapper/public/shade/seasonal.js';
import { BUILDING, STRUCTURE, flagStrays, wallsOf } from '/home/user/Lawn-mapper/public/shade/structures.js';
import { sunPath } from '/home/user/Lawn-mapper/public/shade/sun.js';
import { treesModel } from '/home/user/Lawn-mapper/public/shade/trees-model.js';
import * as ROOFS from '/home/user/Lawn-mapper/scan/tools/roofs.mjs';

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
  const s = pitch / 12, over0 = between(r, 0.3, 0.6), over = o.over ?? over0, z0 = Math.max(...[[-len / 2, -wid / 2], [len / 2, wid / 2], [-len / 2, wid / 2], [len / 2, -wid / 2]].map((q) => ground(...F.at(...q)))), he = z0 + (o.eave ?? between(r, 2.4, 6)), floor = base - 6;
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
    if (p) { const Fg = frame(...p, by ? phi : phi + pick(r, [0, Math.PI / 2])), zg = Math.max(ground(...p), by ? z0 : -1e9); add(part(Fg, { u: [-3, 3], v: [-3, 3], planes: gable(-3, 3, -3, 3, Math.min(zg + gh, by ? he : 1e9), gs), over: o.over ?? 0.35, floor, name: 'garage' })); }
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
  if (dz - L.slope[0] * dx - L.slope[1] * dy <= 0.01) return NaN;   // a sun as low as the hillside: no question of roofs, and in no count
  for (const B of L.solids) if (hit(B, e, n, z, dx, dy, dz)) return 0;
  let tau = 0; for (const B of L.media) if (!B.far && hit(B, e, n, z, dx, dy, dz)) tau += (T01[1] - T01[0]) * (B.bare + leaf * Math.max(0, B.leaf - B.bare));
  return Math.exp(-tau);
}

// ---------------------------------------------------------------------------------------------- the flight

const SPOT = [[0, 0], ...Array.from({ length: 6 }, (_, i) => [0.1 * Math.cos(i * 60 * RAD), 0.1 * Math.sin(i * 60 * RAD)]), ...Array.from({ length: 12 }, (_, i) => [0.19 * Math.cos(i * 30 * RAD), 0.19 * Math.sin(i * 30 * RAD)])];

/** The lot flown over: `per` pulses a square metre. -> las.js columns, laid `L.off` out of their place. */
export function flown(L, per, seed, { noise = null, step = L.step || 0 } = {}) {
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
    got.forEach((c, q) => { out.push([o[0] + d[0] * c.t + L.off[0] + 0.03 * gauss(r), o[1] + d[1] * c.t + L.off[1] + 0.03 * gauss(r), o[2] + d[2] * c.t + sd * gauss(r) + (i % swaths) * step, q + 1, got.length, c.w === 1 && q === got.length - 1 && r() < 0.8 ? 2 : 1, Math.round(((c.w === 1 ? 600 : c.w === 2 ? of(c.B || {}) : between(r, 150, 450)) * c.n * between(r, 0.9, 1.1)) / SPOT.length)]); });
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
export function roofed(roofs, model, gx, gy, z, dir, cm, stepM = 0.5, lib = ROOFS) {
  const q = roofs.w / model.w, sx = (dir[0] / cm) * stepM, sy = (-dir[1] / cm) * stepM, sz = dir[2] * stepM; let x = gx, y = gy, zz = z;
  if (!(sz > 0)) return true;
  while (zz < roofs.max) { x += sx; y += sy; zz += sz; if (x < 0 || y < 0 || x >= model.w || y >= model.h) return false; if (lib.roofStops(roofs, (x - sx) * q, (y - sy) * q, zz - sz, x * q, y * q, zz)) return true; }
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
  today: 'as it is today', roofs: 'THE ROOF BY HEIGHT (roofs.mjs)', column: 'arrays.roof, one height a metre column', colwalls: 'arrays.roof, and the walls 2 ft in from its edge', colbest: 'the same with the smeared cubes beside the roof let go too (roofs.mjs roofCubes)', ideal: 'the true roof on the same half-metre squares', plain: 'roofs.mjs, only the roofed columns emptied',
  trueedge: 'the true outline and walls, roofs.mjs heights', truetop: 'the true heights, roofs.mjs outline', truewalls: 'roofs.mjs, the true walls under it',
};
/** One lot flown and mapped: the ways asked for, each { model at a leaf share, roofs or null }. */
export async function ways(L, per, seed, arms, set = null, lib = ROOFS) {
  const M = await mapped(L, flown(L, per, seed), seed), { file, model, season, cols, shift } = M, out = {}, t0 = performance.now(), roofs = lib.roofHeights(cols, model, season.built, { shift, set }), t1 = performance.now(), cubes = lib.roofCubes(roofs, cols, model, season, { shift }), t2 = performance.now();
  const far = []; for (const B of L.media) if (B.far) for (let k = 0; k < model.w * model.h; k++) { const [e, n] = placeOf(M.grid, (k % model.w) + 0.5, ((k / model.w) | 0) + 0.5); if (Math.hypot(e - B.c[0], n - B.c[1]) < B.r + 2.5) far.push(k); }
  const T = trueRoofs(L, M.grid), Ts = L.off[0] || L.off[1] ? trueRoofs(L, M.grid, { slip: true }) : T, nz = model.nz, way = (pair, R) => { const [a, b] = pair || [Float32Array.from(file.arrays.mu), Float32Array.from(file.arrays.muOn)]; for (const k of far) { a.fill(0, k * nz, (k + 1) * nz); b.fill(0, k * nz, (k + 1) * nz); } return { ...lightModel(file, a, b), roofs: R, off: a, on: b, lib }; };
  const mix = (top, under) => { let max = -Infinity; const t = Float32Array.from(roofs.top, (_, f) => top(f)); for (const v of t) if (v > max) max = v; return { w: roofs.w, h: roofs.h, top: t, under: Uint8Array.from(roofs.top, (_, f) => under(f)), max }; };
  for (const a of arms) {
    if (a === 'today') out[a] = way(null, null);
    if (a === 'roofs') out[a] = way(eased(file, cubes), roofs);
    if (a === 'plain') out[a] = way(emptied(file, roofs), roofs);
    if (a === 'column') { const R = byColumn(file); out[a] = way(emptied(file, R), R); }
    if (a === 'colwalls' || a === 'colbest') { const R = byColumn(file), W2 = wallsOf(Uint8Array.from(R.top, (t) => (t === t ? 1 : 0)), R.w, R.h, { cellM: 1, fineM: 0.5 }), up = (f) => (((f / roofs.w) | 0) >> 1) * R.w + ((f % roofs.w) >> 1); out[a] = way(a === 'colwalls' ? emptied(file, R) : eased(file, cubes), mix((f) => R.top[up(f)], (f) => W2.walls[f])); if (a === 'colbest') emptyIn(out[a], out[a].roofs, file); }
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
  const cm = cellMetres(way.base), lib = way.lib || ROOFS;
  return PATHS.map(({ path, leaf }) => {
    const m = way.at(leaf), out = new Float32Array(spots.length * path.length);
    spots.forEach((p, i) => { const [gx, gy] = cellAt(m.grid, p.e, p.n), z = groundAt(m, gx, gy) + START_M; path.forEach((s, j) => { out[i * path.length + j] = way.roofs && roofed(way.roofs, m, gx, gy, z, s.dir, cm, 0.5, lib) ? 0 : transmittance(m, gx, gy, z, s.dir, { cm }); }); });
    return out;
  });
}

/** Does the map take this spot for the inside of a house? (light-worker.js finish leaves such cells out: they show no light at all.) */
function swallowed(way, p) {
  const [gx, gy] = cellAt(way.base.grid, p.e, p.n), k = Math.floor(gy) * way.base.w + Math.floor(gx); if (solidAtGrass(way.base, k)) return true;
  const R = way.roofs; if (!R) return false; const q = R.w / way.base.w, f = Math.floor(gy * q) * R.w + Math.floor(gx * q); return R.top[f] === R.top[f] && R.under[f] === 1;
}

// ---------------------------------------------------------------------------------------------- the counts

export const RINGS = [10, 20, 40, 80, 1e9], SIDES = ['south', 'east', 'north', 'west'];
/** One lot's counts: a way, a day, a ring (or a side within 20 ft): [the sun there truly is, taken, given, the taken in spots the map takes for house, spots, what a spot's day is off by], in steps of 20 minutes. */
export async function lotCounts(thing, seed, per, arms, { set = null, lib = ROOFS, o = {} } = {}) {
  const L = madeLot(thing, seed, o); L.step = o.step || 0; if (o.stuff) for (const B of L.media) if (B.ever) B.bare = B.leaf = o.stuff; const M = await ways(L, per, seed, arms, set, lib), spots = lawnOf(L, seed), T = truthOf(L, spots), C = {}, sides = {};
  for (const a of arms) {
    const X = lightOf(M.ways[a], spots), in_ = spots.map((p) => swallowed(M.ways[a], p)); C[a] = PATHS.map(() => RINGS.map(() => new Float64Array(6))); sides[a] = PATHS.map(() => SIDES.map(() => new Float64Array(6)));
    PATHS.forEach(({ path }, d) => spots.forEach((p, i) => {
      const c = [0, 0, 0, 0, 1, 0]; for (let j = 0; j < path.length; j++) { const t = T[d][i * path.length + j]; if (t !== t) continue; const v = X[d][i * path.length + j] - t; c[0] += t; if (v < 0) { c[1] -= v; if (in_[i]) c[3] -= v; } else c[2] += v; }
      c[5] = Math.abs(c[2] - c[1]);
      RINGS.forEach((ft, q) => { if (p.ft <= ft) for (let e = 0; e < 6; e++) C[a][d][q][e] += c[e]; }); if (p.ft <= 20) for (let e = 0; e < 6; e++) sides[a][d][SIDES.indexOf(p.side)][e] += c[e];
    }));
  }
  /* how the roofs stand: the solid's top against the true one, and the outline */
  const R = M.roofs, S = M.slid, g = { up: [], cube: [], out: 0, astray: 0, round: 0, walls: 0, wallsOf: 0, squares: 0, called: 0 }, mu = M.file.arrays.mu, { nz, z0, dz } = M.file.meta.layers, w = R.w;
  for (let f = 0; f < R.top.length; f++) {
    const z = R.top[f], t = S.top[f], k = (((f / w) | 0) >> 1) * (w / 2) + ((f % w) >> 1); if (z === z) g.squares++;
    if (z === z) { g.out += (1 - S.share[f]) / 4; g.astray += (1 - S.share[f]) / 4; } else { g.out -= S.share[f] / 4; g.astray += S.share[f] / 4; }
    if (t !== t) continue;
    for (const j of [f - 1, f + 1, f - w, f + w]) if (S.top[j] !== S.top[j]) g.round += 0.5 * (Math.PI / 4);
    if (z === z) { g.up.push(z - t); g.wallsOf++; if (R.under[f] !== S.under[f]) g.walls++; }
    if (S.under[f]) { const upTo = (least) => { let l = nz - 1; while (l >= 0 && !(mu[k * nz + l] >= least)) l--; return l; }, l = upTo(SOLID_MU * 0.99), m = upTo(Math.LN2); if (m >= 0) g.cube.push(z0 + (m + 1) * dz - t); if (l < 0) g.none = (g.none || 0) + 1; g.in = (g.in || 0) + 1; }
  }
  for (const v of M.season.built.kind) if (v === BUILDING || v === STRUCTURE) g.called++;
  return { thing, seed, per, pitch: L.house?.pitch, sort: L.sort, shed: L.solids.some((b) => b.name === 'shed'), C, sides, g, why: R.why, cubes: M.cubes.i.length, ms: M.ms };
}

const add = (lots, a, d, q, side = false) => { const s = new Float64Array(6); for (const l of lots) { const c = (side ? l.sides : l.C)[a][d][q]; for (let e = 0; e < 6; e++) s[e] += c[e]; } return s; };
const pc = (v, of) => (of > 0 ? ((100 * v) / of).toFixed(1) : '-'), hours = (v, n) => (n > 0 ? ((v * STEP_MIN) / 60 / n).toFixed(2) : '-');
/** What is left wrong of today's, all three days, within 20 ft: and how it swings when the lots are drawn anew. */
export function left(lots, a, base = 'today', ring = 1) {
  const of = (list, w) => { let s = 0; for (const l of list) for (let d = 0; d < 3; d++) s += l.C[w][d][ring][1] + l.C[w][d][ring][2]; return s; }, r = rng(77), got = [];
  for (let i = 0; i < 400; i++) { const list = lots.map(() => pick(r, lots)); got.push(of(list, a) / of(list, base)); } got.sort((x, y) => x - y);
  return [of(lots, a) / of(lots, base), got[20], got[379]];
}
const leftSaid = (lots, a, ring) => { const [m, lo, hi] = left(lots, a, 'today', ring); return `${(100 * m).toFixed(0)}% (${(100 * lo).toFixed(0)} to ${(100 * hi).toFixed(0)})`; };
const q50 = (a, p = 0.5) => { const b = [...a].sort((x, y) => x - y); return b[Math.min(b.length - 1, Math.floor(b.length * p))]; };

/** The tables of one thing at one density. */
export function tables(lots, arms) {
  const { thing, per } = lots[0], none = thing === 'trees' || thing === 'evergreen', ring = none ? 4 : 1, say = console.log;
  say(`\n${THINGS[thing].toUpperCase()}, ${per} pulses a square metre, ${lots.length} lots. Of the sun ${none ? 'on the lot' : 'on the lawn within 20 ft of a wall'}, wrongly taken / given, % (hours a spot a day):`);
  for (const a of arms) say(`  ${a.padEnd(9)} ${DAYS.map(([n], d) => { const s = add(lots, a, d, ring); return `${n} ${pc(s[1], s[0]).padStart(4)} / ${pc(s[2], s[0]).padStart(4)} (${hours(s[1], s[4])} / ${hours(s[2], s[4])})`; }).join('   ')}   left of today's ${leftSaid(lots, a, ring)}`);
  if (none) {                                          // is any one lot worse than today? and by the sort of evergreen, how much of it structures.js calls a building
    if (!arms.includes('roofs') || !arms.includes('today')) return; const by = (l, a) => { let e = 0; for (let d = 0; d < 3; d++) e += l.C[a][d][ring][1] + l.C[a][d][ring][2]; return e; }, sun = (l) => l.C.today.reduce((q, d) => q + d[ring][0], 0), worse = lots.map((l) => (by(l, 'roofs') - by(l, 'today')) / sun(l)).sort((a, b) => b - a);
    say(`  lot by lot, roofs less today, in points of the lot's sun: worst ${worse.slice(0, 3).map((v) => (100 * v).toFixed(2)).join(', ')}; best ${worse.slice(-3).map((v) => (100 * v).toFixed(2)).join(', ')}; ${worse.filter((v) => v > 1e-9).length} worse, ${worse.filter((v) => v < -1e-9).length} better, ${worse.filter((v) => Math.abs(v) <= 1e-9).length} the same; ${lots.reduce((q, l) => q + l.cubes, 0)} cubes changed`);
    for (const k of [...new Set(lots.map((l) => l.sort))].filter(Boolean)) { const some = lots.filter((l) => l.sort === k); say(`  ${k}: ${some.length} lots, ${some.reduce((q, l) => q + l.g.called, 0)} columns called a building or a low structure, ${some.reduce((q, l) => q + l.why.squares, 0)} squares made roof; roofs leaves ${leftSaid(some, 'roofs', ring)}`); }
    return;
  }
  for (const a of arms.filter((x) => ['today', 'roofs'].includes(x))) {
    say(`  ${a}: by how near the wall, % taken / given: ${RINGS.map((ft, q) => `${ft > 999 ? 'the whole lot' : `${ft} ft`} ${DAYS.map((_, d) => { const s = add(lots, a, d, q); return `${pc(s[1], s[0])} / ${pc(s[2], s[0])}`; }).join(', ')}`).join('; ')}`);
    say(`  ${a}: by the side of the house, within 20 ft: ${SIDES.map((n, q) => `${n} ${DAYS.map((_, d) => { const s = add(lots, a, d, q, true); return `${pc(s[1], s[0])} / ${pc(s[2], s[0])}`; }).join(', ')}`).join('; ')}`);
    const s = [0, 1, 2].map((d) => add(lots, a, d, 1)); say(`  ${a}: a spot's whole day is off by ${s.map((x) => hours(x[5], x[4])).join(' / ')} hours; of what is taken, ${s.map((x) => pc(x[3], x[1])).join(' / ')}% is in spots the map takes for the inside of a house`);
  }
  const bare = lots.filter((l) => !l.shed); if (arms.includes('roofs') && bare.length > 3 && bare.length < lots.length) say(`  the ${bare.length} lots with no shed: roofs leaves ${leftSaid(bare, 'roofs', 1)}`);
  geometry(lots);
}
function geometry(lots) {
  const say = console.log, sum = (f) => lots.reduce((s, l) => s + (f(l) || 0), 0), all = (f) => lots.flatMap(f), ft = (v) => (v * FT).toFixed(2), mean = (a) => a.reduce((x, y) => x + y, 0) / (a.length || 1), sd = (a) => { const m = mean(a); return Math.sqrt(mean(a.map((v) => (v - m) ** 2))); };
  for (const [n, lo, hi] of [['low, to 2 in 12', 0, 2], ['3 to 5 in 12', 3, 5], ['6 to 8', 6, 8], ['9 to 12', 9, 12]]) { const some = lots.filter((l) => l.pitch >= lo && l.pitch <= hi); if (!some.length) continue; const c = some.flatMap((l) => l.g.cube), u = some.flatMap((l) => l.g.up); say(`  how high the house stands over its true roof, ft, ${n}: today, the highest cube that stops half the light in a metre, ${ft(mean(c))} (give or take ${ft(sd(c))}); by height ${ft(mean(u))} (${ft(sd(u))}; half within ${ft(q50(u.map(Math.abs)))}, nine in ten ${ft(q50(u.map(Math.abs), 0.9))})`); }
  const round = sum((l) => l.g.round); say(`  the outline: out by ${ft(sum((l) => l.g.out) / round)} ft on the whole, astray ${ft(sum((l) => l.g.astray) / round)} (the best the squares can do: 0.39); walls under it wrong in ${pc(sum((l) => l.g.walls), sum((l) => l.g.wallsOf))}% of the squares; house squares with no solid cube today ${pc(sum((l) => l.g.none), sum((l) => l.g.in))}%`);
  const w = (k) => sum((l) => l.why[k]); say(`  roofs.mjs: ${w('squares')} squares, ${w('planes')} planes, ${w('own')} squares by their own lone echoes, ${w('filled')} filled, ${w('overhang')} overhanging; ${w('leftAsCubes')} of ${w('building')} building columns left as cubes; ${(sum((l) => l.ms.roofs) / lots.length).toFixed(0)} + ${(sum((l) => l.ms.cubes) / lots.length).toFixed(0)} ms a lot`);
}

// ---------------------------------------------------------------------------------------------- inside rays.js, and what it costs

/** The lines of public/shade/rays.js transmittance as they would read with the roofs in it (it is a copy that is changed, not the file): roofs on the model's own columns or finer, as model.roofs. The step that passes the highest roof is still asked (R.max + stepM): the march otherwise stops at the highest cube first. */
export async function patchedRays() {
  const at = fileURLToPath(new URL('/home/user/Lawn-mapper/public/shade/rays.js', import.meta.url)); let s = readFileSync(at, 'utf8');
  const once = (from, to) => { if (s.split(from).length !== 2) throw new Error(`rays.js no longer has this line once: ${from.trim()}`); s = s.replace(from, to); };
  once('  const { w, h, nz, dz, z0, mu, ground, top } = model;\n', '  const { w, h, nz, dz, z0, mu, ground } = model, R = model.roofs || null, q = R ? R.w / w : 0, top = R ? Math.max(model.top, R.max + stepM) : model.top;\n');
  once('    const c = (y | 0) * w + (x | 0);\n', '    const c = (y | 0) * w + (x | 0);\n    if (R !== null && R.near[c] !== 0 && zz - sz < R.max && roofStops(R, (x - sx) * q, (y - sy) * q, zz - sz, x * q, y * q, zz)) return 0;\n');
  s = s.replace(/from '(\.\.?\/[^']+)'/g, (_, f) => `from '${pathToFileURL(resolve(at, '..', f)).href}'`);
  s = `import { roofStops } from '${new URL('/home/user/Lawn-mapper/scan/tools/roofs.mjs', import.meta.url).href}';\n${s}`;
  const dir = mkdtempSync(join(tmpdir(), 'rays-')), f = join(dir, 'rays.mjs'); writeFileSync(f, s); try { return await import(pathToFileURL(f).href); } finally { rmSync(dir, { recursive: true, force: true }); }
}

/** What it costs: the roofs made, a day's light with them and without, and the room they take. */
async function timed(say = console.log) {
  const P = await patchedRays();
  for (const per of [2, 8]) {
    const t = { map: 0, roofs: 0, cubes: 0, was: 0, now: 0 }; let n = 0, returns = 0, squares = 0, cubes = 0, bytes = 0, mu = 0;
    for (let i = 0; i < 6; i++) {
      const seed = 9000 + i, L = madeLot('overcrown', seed), M = await ways(L, per, seed, ['today', 'roofs']), xy = Float32Array.from(lawnOf(L, seed).flatMap((p) => cellAt(M.grid, p.e, p.n))), day = PATHS[1];
      const a = M.ways.today.at(day.leaf), b = { ...M.ways.roofs.at(day.leaf), roofs: M.roofs }; for (let q = 0; q < 2; q++) { let t0 = performance.now(); P.dayLight(a, xy, day.path, { stepMin: STEP_MIN }); const d0 = performance.now() - t0; t0 = performance.now(); P.dayLight(b, xy, day.path, { stepMin: STEP_MIN }); if (q) { t.was += d0; t.now += performance.now() - t0; } }
      t.roofs += M.ms.roofs; t.cubes += M.ms.cubes; n++; returns += M.cols.n; squares += M.roofs.why.squares; cubes += M.cubes.i.length; bytes += M.roofs.top.byteLength + M.roofs.under.byteLength; mu += M.file.arrays.mu.byteLength * 2;
    }
    say(`${per} pulses a square metre, a box ${Math.round(2 * BOX * FT)} ft a side (${Math.round(returns / n).toLocaleString('en-US')} returns): the roofs ${(t.roofs / n).toFixed(0)} ms and their cubes ${(t.cubes / n).toFixed(0)} ms a lot; a day's light on the lawn ${(t.was / n).toFixed(0)} ms as it is, ${(t.now / n).toFixed(0)} with the roofs (${(100 * (t.now / t.was - 1)).toFixed(0)}%); ${(bytes / n / 1024).toFixed(0)} KB for the two arrays beside ${(mu / n / 1024).toFixed(0)} KB of cubes; ${Math.round(squares / n)} roof squares, ${Math.round(cubes / n)} cubes changed`);
  }
}

// ---------------------------------------------------------------------------------------------- one lot on disk

/**
 * One made-up lot in the bench's own files: tune-score.mjs writeGrid and writeLight as they stand (no walks: the fused model is the lidar's), and beside them
 *   light-roofs.f32, light-roofs-under.u8     the common form, from roofs.mjs
 *   light-roofs-left.u8                       of the bare stuff in each cube of the fused grid, how much is left once the roofs stop by themselves, in 255ths (255: as it was). The common form alone cannot
 *                                             say that a cube BESIDE a roof is the roof's own smear (a thin column pooled with its neighbours).
 *   made-roofs-true.f32, made-roofs-true-under.u8, made-lot.json     the truth in the same form, and the lot's own numbers
 */
async function writeLot(dir, { thing = 'bytree', seed = 1, per = 4 } = {}) {
  const TS = await import('/home/user/Lawn-mapper/scan/tools/tune-score.mjs'), L = madeLot(thing, seed), M = await ways(L, per, seed, ['today']), origin = [LNG, LAT], plants = { origin, boxes: [] };
  await TS.writeGrid(dir, M.file, origin, null, plants); const G = await TS.readGrid(dir); await TS.writeLight(dir, { G, plants });
  const { roofs: R, truth: T, cubes } = M, nz = G.nz, put = (name, a) => writeFileSync(join(dir, name), Buffer.from(a.buffer, a.byteOffset, a.byteLength)); if (G.w !== R.w || G.h !== R.h) throw new Error('the fused grid is not the roofs\' own');
  const left_ = new Uint8Array(G.w * G.h * nz).fill(255), was = M.file.arrays.mu; cubes.i.forEach((q, j) => { const k = Math.floor(q / nz), l = q - k * nz, x = k % (G.w / 2), y = Math.floor(k / (G.w / 2)), v = was[q] > 0 ? Math.round((255 * cubes.off[j]) / was[q]) : 255; for (let a = 0; a < 2; a++) for (let b = 0; b < 2; b++) left_[((2 * y + a) * G.w + 2 * x + b) * nz + l] = Math.min(255, v); });
  put('light-roofs.f32', R.top); put('light-roofs-under.u8', R.under); put('light-roofs-left.u8', left_); put('made-roofs-true.f32', T.top); put('made-roofs-true-under.u8', T.under);
  writeFileSync(join(dir, 'made-lot.json'), JSON.stringify({ made: 'up, by scan/tools/roof-cubes.mjs', thing, seed, per, slabM: ROOFS.SLAB_M, house: { pitchIn12: L.house?.pitch, eaveM: L.house?.eave, overhangM: L.house?.over }, squares: R.why.squares }));
  console.log(`written: a grid ${G.w} x ${G.h} x ${nz}, ${R.why.squares} squares of roof (${R.why.overhang} overhanging), ${cubes.i.length} lidar cubes no longer the roofs'`);
  return { G, M };
}

// ---------------------------------------------------------------------------------------------- the self-test

async function selftest() {
  const t0 = performance.now(), bad = []; const ok = (what, yes, more = '') => { console.log(`  ${yes ? 'ok  ' : 'FAIL'} ${what}${more ? `: ${more}` : ''}`); if (!yes) bad.push(what); };
  /* 1. the truth itself: a box 5 m tall on level ground, its shadow by the height over the tangent; and hit() against bodies asked point by point */
  { const box = convex([[-1, 0, 0, 4], [1, 0, 0, 4], [0, -1, 0, 3], [0, 1, 0, 3], [0, 0, 1, 105], [0, 0, -1, -95]], { walls: true }), L = { solids: [box], media: [], slope: [0, 0] }, el = 25 * RAD, dir = [0, -Math.cos(el), Math.sin(el)], reach = 5 / Math.tan(el);
    ok('a shadow is as long as height over tangent', truly(L, 0, 3 + reach - 0.02, 100, ...dir) === 0 && truly(L, 0, 3 + reach + 0.02, 100, ...dir) === 1, `${(reach * FT).toFixed(1)} ft`);
    let wrong = 0, met = 0, n = 0; const r = rng(3); for (let s = 0; s < 8; s++) { const M = madeLot(['porch', 'dormer', 'chimney', 'plain'][s % 4], 300 + s), inside = (x, y, z) => M.solids.some((B) => { for (let i = 0; i < 4 * B.m; i += 4) if (B.P[i] * x + B.P[i + 1] * y + B.P[i + 2] * z > B.P[i + 3]) return false; return true; });
      for (let i = 0; i < 60; i++) { const e = between(r, -16, 16), nn = between(r, -16, 16), z = M.ground(e, nn) + 0.1, a = 2 * Math.PI * r(), q = between(r, 12, 70) * RAD, d = [Math.cos(q) * Math.cos(a), Math.cos(q) * Math.sin(a), Math.sin(q)]; let on = 0; for (let t = 0; t < 45; t += 0.02) if (inside(e + d[0] * t, nn + d[1] * t, z + d[2] * t)) on++; const T = M.solids.some((B) => hit(B, e, nn, z, ...d)); n++; if (on) met++; if (on ? !T : false) wrong++; else if (!on && T) { let ch = 0; for (const B of M.solids) if (hit(B, e, nn, z, ...d)) ch = Math.max(ch, T01[1] - T01[0]); if (ch > 0.05) wrong++; } } }
    ok('a line meets a house where points on it lie in the house', wrong === 0 && met > 60, `${n} lines, ${met} met, ${wrong} wrong`); }
  /* 2. the one test: against thousands of points on the same piece of line, on roofs made at random */
  { const r = rng(5), w = 12, R = { w, h: w, top: Float32Array.from({ length: w * w }, () => (r() < 0.5 ? NaN : 3 * r())), under: Uint8Array.from({ length: w * w }, () => (r() < 0.5 ? 1 : 0)), max: 3 }; let wrong = 0, yes = 0; const n = 6000;
    for (let i = 0; i < n; i++) { const a = [between(r, -0.5, w + 0.5), between(r, -0.5, w + 0.5), 3 * r()], b = [a[0] + between(r, -1, 1), a[1] + between(r, -1, 1), a[2] + 0.5 * r()]; let near = 0, on = false; for (let q = 0; q <= 400; q++) { const t = q / 400, x = a[0] + t * (b[0] - a[0]), y = a[1] + t * (b[1] - a[1]), z = a[2] + t * (b[2] - a[2]); if (x < 0 || y < 0 || x >= w || y >= w) continue; const f = Math.floor(y) * w + Math.floor(x), h = R.top[f]; if (h !== h) continue; if (z < h && (R.under[f] || z > h - ROOFS.SLAB_M)) { on = true; near++; } } const s = ROOFS.roofStops(R, ...a, ...b); if (s) yes++; if (on !== s && (on || near > 0)) wrong++; if (s && !on) { /* a corner cut by less than a point's spacing */ let any = false; for (let q = 0; q <= 40000 && !any; q++) { const t = q / 40000, x = a[0] + t * (b[0] - a[0]), y = a[1] + t * (b[1] - a[1]), z = a[2] + t * (b[2] - a[2]); if (x < 0 || y < 0 || x >= w || y >= w) continue; const f = Math.floor(y) * w + Math.floor(x), h = R.top[f]; if (z < h && (R.under[f] || z > h - ROOFS.SLAB_M)) any = true; } if (!any) wrong++; } }
    ok('roofStops is exact on its squares', wrong <= 2 && yes > 1000, `${n} pieces, ${yes} stopped, ${wrong} wrong`);
    const one = { w: 3, h: 3, top: new Float32Array(9).fill(NaN), under: new Uint8Array(9), max: 5 }; one.top[4] = 5; const go = (z, u) => { one.under[4] = u; return ROOFS.roofStops(one, 0.5, 1.5, z, 1.5, 1.5, z + 0.2); };
    ok('under an overhang the air is open, inside a wall it is not', !go(3, 0) && go(3, 1) && go(4.6, 0) && !go(5.01, 1)); }
  /* 3. the flight: as many pulses as asked, edges that split, roofs at their height */
  { const L = madeLot('plain', 303, { kind: 'low', pitch: 0.25 }), c = flown(L, 4, 303, { noise: 0 }); let pulses = 0, split = 0; const off = []; for (let i = 0; i < c.n; i++) { if (c.ret[i] === 1) { pulses++; if (c.nret[i] > 1) split++; } if (c.nret[i] > 1) continue; const e = (c.x[i] - OX) * KM, n = (c.y[i] - OY) * KM; let z = L.ground(e, n); for (const B of L.solids) if (B.name === 'house' && hit(B, e, n, 200, 0, 0, -1)) z = Math.max(z, 200 - T01[0]); if (z > L.ground(e, n) + 2) off.push(Math.abs(c.z[i] - z)); }
    ok('the laser: its pulses, its split edges, its heights', Math.abs(pulses / (4 * BOX * BOX) - 4) < 0.05 && split > 100 && q50(off) < 0.03, `${(pulses / (4 * BOX * BOX)).toFixed(2)} a square metre, ${split} split, half within ${(100 * q50(off)).toFixed(1)} cm of the roof`); }
  /* 4. "as it is today" is the live worker's own answer */
  { const L = madeLot('bytree', 304), M = await ways(L, 4, 304, ['today', 'roofs']), got = {}; globalThis.self = { postMessage: (m) => { got[m.type] = m; } }; await import('/home/user/Lawn-mapper/public/shade/light-worker.js');
    const ms = DAYS[1][1], send = async (m, t) => { globalThis.self.onmessage({ data: m }); for (let i = 0; i < 400 && !got[t] && !got.error; i++) await new Promise((r) => setTimeout(r, 5)); if (got.error) throw new Error(got.error.message); return got[t]; };
    await send({ type: 'model', file: M.file, lat: LAT, lng: LNG, tMean: YEAR, canopy: 'seasonal', heightM: 0 }, 'built'); const day = await send({ type: 'day', dayMs: ms }, 'day');
    const { dayLight } = await import('/home/user/Lawn-mapper/public/shade/rays.js'), mine = lightModel(M.file), d = dayLight(mine.at(PATHS[1].leaf), day.xy, sunPath(LAT, LNG, ms, 10), { stepMin: 10 }); let most = 0, sum = 0; for (let p = 0; p < d.sunHours.length; p++) { most = Math.max(most, Math.abs(d.sunHours[p] - day.sunHours[p])); sum += day.sunHours[p]; }
    ok('"today" is the live worker\'s own light', most < 1e-6 && sum > 1000, `${d.sunHours.length} spots, the farthest off ${most.toFixed(6)} h`);
    /* 5. the wrapper is what the lines inside rays.js would give */
    const P = await patchedRays(), spots = lawnOf(L, 304).filter((_, i) => i % 3 === 0), W = M.ways.roofs, X = lightOf(W, spots), cm = cellMetres(W.base); let off = 0, n = 0, dark = 0; const plainM = M.ways.today, Y = lightOf({ ...plainM }, spots); let same = 0;
    PATHS.forEach(({ path, leaf }, dd) => { const m = { ...W.at(leaf), roofs: M.roofs }, m0 = plainM.at(leaf); spots.forEach((p, i) => { const [gx, gy] = cellAt(m.grid, p.e, p.n), z = groundAt(m, gx, gy) + START_M; path.forEach((s, j) => { const v = P.transmittance(m, gx, gy, z, s.dir, { cm }), v0 = P.transmittance(m0, gx, gy, z, s.dir, { cm }); n++; if (Math.abs(v - X[dd][i * path.length + j]) > 1e-6) off++; if (Math.abs(v0 - Y[dd][i * path.length + j]) > 1e-6) same++; if (v === 0) dark++; }); }); });
    ok('the lines put into rays.js give the wrapper\'s light, and without roofs change nothing', off === 0 && same === 0 && dark > 500, `${n} rays, ${off} and ${same} differ`); }
  /* 5b. from a finished file alone (the returns it keeps, to the centimetre): the same roofs, but for squares that hang on a hair */
  { const L = madeLot('dormer', 306), M = await ways(L, 4, 306, []), F = ROOFS.roofsOf(M.file); let differ = 0, both = 0; M.roofs.top.forEach((t, f) => { const u = F.roofs.top[f]; if ((t === t) !== (u === u) || Math.abs(t - u) > 0.1) differ++; else if (t === t) both++; }); ok('a saved model file gives the same roofs by itself', both > 300 && differ <= 0.02 * both && Math.abs(F.cubes.i.length - M.cubes.i.length) <= 0.05 * M.cubes.i.length, `${both} squares alike, ${differ} more than 4 in apart or not there`); }
  /* 6. trees alone: not a cube */
  { let cubes = 0, tops = 0, differ = 0, all = 0; for (const per of [2, 8]) for (let i = 0; i < 4; i++) { const M = await ways(madeLot('trees', 310 + i), per, 310 + i, ['today', 'roofs']); cubes += M.cubes.i.length; for (const t of M.roofs.top) if (t === t) tops++; const a = M.ways.today, b = M.ways.roofs; for (let q = 0; q < a.off.length; q++) { all++; if (a.off[q] !== b.off[q] || a.on[q] !== b.on[q]) differ++; } } ok('trees by themselves change by nothing, cube by cube', cubes === 0 && tops === 0 && differ === 0, `${all.toLocaleString('en-US')} cubes, bare and in leaf`); }
  /* 7. it is better than today, the true roofs are better still, and each fault put in is caught */
  const run = async (lib, arms) => { const got = []; for (let i = 0; i < 7; i++) got.push(await lotCounts('plain', 320 + i, 4, arms, { lib })); return got; }, base = await run(ROOFS, ['today', 'roofs', 'ideal']), err = (ls, a) => { let e = [0, 0]; for (const l of ls) for (let d = 0; d < 3; d++) { e[0] += l.C[a][d][1][1]; e[1] += l.C[a][d][1][2]; } return e; }, T = err(base, 'today'), B = err(base, 'roofs'), I = err(base, 'ideal'), tot = (e) => e[0] + e[1];
  ok('the roofs by height beat today, and the true roofs beat them', tot(B) < 0.7 * tot(T) && tot(I) < tot(B), `${(100 * tot(B) / tot(T)).toFixed(0)}% and ${(100 * tot(I) / tot(T)).toFixed(0)}% of today's error left`);
  const spoil = (f) => ({ ...ROOFS, roofHeights: (...a) => { const R = ROOFS.roofHeights(...a); f(R); return R; } }), move = (R, to) => { const t = R.top.slice(), u = R.under.slice(); R.top.fill(NaN); R.under.fill(0); for (let r = 0; r < R.h; r++) for (let c = 0; c < R.w; c++) { const j = to(r, c); if (j >= 0) { R.top[j] = t[r * R.w + c]; R.under[j] = u[r * R.w + c]; } } };
  const mean = (ls) => { const u = ls.flatMap((l) => l.g.up); return u.reduce((a, b) => a + b, 0) / u.length; }, astray = (ls) => ls.reduce((s, l) => s + l.g.astray, 0) / ls.reduce((s, l) => s + l.g.round, 0);
  for (const [what, lib, caught] of [
    ['roofs 1 ft too tall', spoil((R) => { for (let f = 0; f < R.top.length; f++) R.top[f] += 0.305; R.max += 0.305; }), (g, e) => e[0] > 1.1 * B[0] && Math.abs(mean(g) - mean(base) - 0.305) < 0.02],
    ['roofs 1 ft too low', spoil((R) => { for (let f = 0; f < R.top.length; f++) R.top[f] -= 0.305; }), (g, e) => e[1] > 1.1 * B[1] && mean(g) < -0.25],
    ['roofs laid one square to the side', spoil((R) => move(R, (r, c) => (c + 1 < R.w ? r * R.w + c + 1 : -1))), (g, e) => tot(e) > 1.15 * tot(B) && astray(g) > 1.3 * astray(base)],
    ['north and south changed over', spoil((R) => { move(R, (r, c) => (R.h - 1 - r) * R.w + c); }), (g, e) => tot(e) > 2 * tot(B)],
    ['walls right out to the roof\'s edge', spoil((R) => R.under.fill(1)), (g, e) => e[0] > 1.5 * B[0]],
    ['no walls at all', spoil((R) => R.under.fill(0)), (g, e) => e[1] > 2 * B[1]],
    ['the cubes left standing', { ...ROOFS, roofCubes: () => ({ i: new Int32Array(0), off: new Float32Array(0), on: new Float32Array(0) }) }, (g, e) => e[0] > 2 * B[0]],
    ['the roofs\' test asked only at the end of a step', { ...ROOFS, roofStops: (R, xa, ya, za, xb, yb, zb) => ROOFS.roofStops(R, xb, yb, zb, xb, yb, zb + 1e-9) }, (g, e) => tot(e) !== tot(B)],
  ]) { const g = await run(lib, ['roofs']), e = err(g, 'roofs'); ok(`caught: ${what}`, caught(g, e), `taken ${(100 * e[0] / tot(T)).toFixed(0)}% and given ${(100 * e[1] / tot(T)).toFixed(0)}% of today's error, against ${(100 * B[0] / tot(T)).toFixed(0)} and ${(100 * B[1] / tot(T)).toFixed(0)}`); }
  /* 8. a flight laid a foot off is seen in the outline when it is held to where the houses truly are */
  { const L = madeLot('offlevel', 341), M = await ways(L, 4, 341, []), miss = (S) => { let s = 0; M.roofs.top.forEach((t, f) => { s += t === t ? 1 - S.share[f] : S.share[f]; }); return s / 4; }; ok('caught: a flight laid 1 ft off', miss(M.truth) > 1.3 * miss(M.slid), `${(miss(M.truth) * FT * FT).toFixed(0)} sq ft astray of the true place, ${(miss(M.slid) * FT * FT).toFixed(0)} of the flight's own`); }
  /* 8b. water beside the house: nothing comes back there to say the roof has ended. And a bridge, where the survey says it is one, is no roof */
  { let off = 0, n = 0, wet = 0; const only = async (L, seed, which) => { const c0 = flown(L, 4, seed), ids = []; for (let i = 0; i < c0.n; i++) if (which(c0, i)) ids.push(i); const c = makeColumns(ids.length); for (const k of ['x', 'y', 'z', 'ret', 'nret', 'cls', 'intensity', 'leaf']) ids.forEach((i, j) => { c[k][j] = c0[k][i]; }); return mapped(L, c, seed); };
    for (const seed of [343, 344, 345]) { const L = madeLot('plain', seed), H = L.roofs[0], past = (e, y) => H.F.to(e, y)[1] > 0, M = await only(L, seed, (c, i) => { const e = (c.x[i] - OX) * KM, y = (c.y[i] - OY) * KM; return c.z[i] > L.ground(e, y) + 0.4 || !past(e, y); }), R = ROOFS.roofHeights(M.cols, M.model, M.season.built), S = trueRoofs(L, M.grid); R.top.forEach((t, f) => { if (t !== t) return; const [e, y] = placeOf(M.grid, ((f % R.w) + 0.5) / 2, (((f / R.w) | 0) + 0.5) / 2); n++; if (past(e, y)) { wet += S.share[f] / 4; off += (1 - S.share[f]) / 4; } }); }
    ok('beside water a roof ends where the returns do', n > 500 && wet > 100 && off < 0.25 * wet, `${(off * FT * FT / 3).toFixed(0)} sq ft a lot laid over the water, ${(wet * FT * FT / 3).toFixed(0)} in their place`);
    const L = madeLot('plain', 346), M = await only(L, 346, () => true); M.cols.cls.forEach((v, i) => { if (v === 1) M.cols.cls[i] = 17; }); ok('what the survey calls a bridge is no roof', ROOFS.roofHeights(M.cols, M.model, M.season.built).why.squares === 0); }
  /* 9. what is written is what the bench reads */
  { const dir = mkdtempSync(join(tmpdir(), 'roofs-')), say = console.log; try { console.log = () => {}; let G, M; try { ({ G, M } = await writeLot(dir, { seed: 342 })); } finally { console.log = say; } const f32_ = (n) => { const b = readFileSync(join(dir, n)); return new Float32Array(b.buffer.slice(b.byteOffset, b.byteOffset + b.byteLength)); }, top = f32_('light-roofs.f32'), g = f32_('light-fused-ground.f32'), u = readFileSync(join(dir, 'light-roofs-under.u8')); let n = 0, odd = 0; for (let f = 0; f < top.length; f++) if (top[f] === top[f]) { n++; if (top[f] < g[f] + GRASS_M || top[f] > g[f] + 15) odd++; } ok('--write: the two files lie on the bench\'s own fused grid, over its own ground', top.length === G.w * G.h && u.length === top.length && existsSync(join(dir, 'light-fused-bare.f32')) && n === M.roofs.why.squares && odd === 0, `${n} squares`); } finally { rmSync(dir, { recursive: true, force: true }); } }
  console.log(bad.length ? `SELF-TEST FAILED: ${bad.join('; ')}` : `self-test passed in ${((performance.now() - t0) / 1000).toFixed(0)} s`); if (bad.length) process.exitCode = 1;
}

const CHOOSE = 5000;                                  // seeds from here on choose; the tables' are under it
async function main() {
  const [cmd, ...rest] = process.argv.slice(2), opt = {}; for (let i = 0; i < rest.length; i++) if (rest[i].startsWith('--')) opt[rest[i].slice(2)] = rest[i + 1]?.startsWith('--') || rest[i + 1] === undefined ? '1' : rest[++i];
  const lots = Number(opt.lots || 60), per = (opt.per || '2,4,8').split(',').map(Number), things = (opt.things || 'plain').split(','), arms = (opt.arms || 'today,roofs,column,ideal').split(',');
  const setOf = (t) => (t ? Object.fromEntries(t.split(',').map((x) => { const [k, v] = x.split('='); if (!(k in ROOFS.KNOBS)) throw new Error(`no constant ${k}`); return [k, Number(v)]; })) : null);
  if (cmd === 'run') {
    const seed = Number(opt.seed || 1); if (seed + lots > CHOOSE) throw new Error('those seeds choose: the tables take others');
    for (const t of things) for (const p of per) { const got = []; for (let i = 0; i < lots; i++) got.push(await lotCounts(t, seed + i, p, arms, { set: setOf(opt.set), o: { ...(opt.over ? { over: Number(opt.over) } : {}), ...(opt.step ? { step: Number(opt.step) } : {}), ...(opt.stuff ? { stuff: Number(opt.stuff) } : {}) } })); tables(got, arms); if (opt.json) writeFileSync(`${opt.json}-${t}-${p}.json`, JSON.stringify(got.map((l) => ({ ...l, g: { ...l.g, up: undefined, cube: undefined } })))); }
    return;
  }
  if (cmd === 'choose') for (const one of opt.set.split(',')) {
    const [name, vs] = one.split('='), vals = vs.split(':').map(Number), kept = {}; if (!(name in ROOFS.KNOBS)) throw new Error(`no constant ${name}`);
    for (const t of things) for (const p of per) {
      const err = vals.map(() => [0, 0]); let base = 0; for (let i = 0; i < lots; i++) for (const [q, v] of vals.entries()) { const l = await lotCounts(t, CHOOSE + i, p, q ? ['roofs'] : ['today', 'roofs'], { set: { [name]: v } }), ring = t === 'evergreen' || t === 'trees' ? 4 : 1; for (let d = 0; d < 3; d++) { const c = l.C.roofs[d][ring]; err[q][0] += c[1]; err[q][1] += c[2]; if (!q) { const b = l.C.today[d][ring]; base += b[1] + b[2]; } } }
      console.log(`${t.padEnd(10)} ${p}: ${vals.map((v, q) => `${name} ${v}: ${pc(err[q][0] + err[q][1], base)}% of today's (${pc(err[q][0], base)} taken, ${pc(err[q][1], base)} given)`).join('; ')}`); vals.forEach((v, q) => { (kept[v] ||= []).push((err[q][0] + err[q][1]) / base); });
    }
    console.log(`all        ${vals.map((v) => `${name} ${v}: ${(100 * kept[v].reduce((a, b) => a + b, 0) / kept[v].length).toFixed(1)}%`).join('; ')}`);
  }
  if (cmd === 'choose') return;
  if (cmd === '--selftest') return selftest();
  if (cmd === 'time') return timed();
  if (cmd === '--write') { const dir = process.argv[3]; if (!dir || dir.startsWith('--')) throw new Error('--write <dir>'); mkdirSync(dir, { recursive: true }); await writeLot(dir, { thing: things[0] === 'plain' && !opt.things ? 'bytree' : things[0], seed: Number(opt.seed || 1), per: opt.per ? per[0] : 4 }); return; }
  console.log('see the head of this file');
}

export { T01, LAT, LNG, OX, OY, KM, FT, HALF, BOX, away, hit, placeOf, cellAt, lightModel, STEP_MIN, START_M };

if (process.argv[1] && resolve(process.argv[1]) === fileURLToPath(import.meta.url)) await main();
export { part, frame, gable, hip, lean, convex, ball, gauss, between, pick };
