/**
 * THE SCORECARD (core session, 2026-12-23; docs/TWIN-TUNING.md, M0). The owner: "Compare it to the AR walk to see what
 * needs to be tuned." The tuning's other measures look at one step each; this one looks at the FINISHED THING, the
 * fused model the shade map reads (public/shade/fuse.js), because every step could pass while the finished map is worse
 * than the lidar alone (the review, "usefulness", point 1). It is run first and again after every change.
 *
 *   node scan/tools/tune-score.mjs grid <out dir> <a walk's raw folder, or its id>
 *       the shade map's lidar model of the walk's map, the plants record as the fusing reads it and the traced lawn, read
 *       from the buckets (as fuse-check.mjs does), and the fused grid's cells in the map's own metres. PRIVATE files.
 *   python -I scan/tools/tune_evidence.py <out dir> ...      what the twin saw of each of those cells
 *   node scan/tools/tune-score.mjs score <grid dir> <evidence dir> <plants record json, or a run's folder> <out json>
 *        [--only boxes,moves,...] [--lockbox] [--set SHIFT_GAIN=1.5,...] [--against <plants record json, or a run's folder>] [--need 20]
 *       the fusing run as the lidar alone, as everything, and as everything less ONE source at a time. What a source DOES
 *       is the difference between the last two: each half-metre cell it changed is right, false, or not seen by the twin.
 *       Then the light those changes make on the lawn, against the same model with what the twin can say put right.
 *       A run's folder holds a fresh plants-map.json, structures.json and surfaces-map.json, so a changed pipeline is
 *       scored without publishing it. --set changes a number of fuse.js in a copy, for a trial of a rule. --against: the
 *       record this one is to replace, fused as shipped: what the change does, cell by cell and on the lawn.
 *   node scan/tools/tune-score.mjs --selftest | yard <dir>   (a made-up yard with known answers)
 *
 * HOW IT KEEPS HONEST. A cell the twin did not see is "not seen", never wrong; how much was seen is printed beside every
 * share, and the share false is given with what it could be if all the unseen were false. The spread is taken over ZONES
 * (8 m tiles), never cells. Zones of fold 3 (the lock box, TWIN-TUNING.md 5) are left out of every count, and of what the
 * twin puts right, unless --lockbox. A cell whose answer changes when the twin is slid a cell sideways is counted, and is
 * not among the "sure ones". An empty cell with plant on three sides of it within 5 ft is an opening INSIDE a crown: it is
 * neither right nor wrong (the owner, 2026-11-23: seeing through a bare crown is not "no tree", and leaves will fill it).
 * A change nobody would notice (under 3% of the light through its cell) is not counted, and what is false is said by how
 * much it stops as well as by the cell: by the cell alone a FAULTLESS record reads 6 to 13% false, for the slivers its
 * square feet fill of the cells beside them (made-up yard, the twin 0 to 12 in off); by how much it stops, 1 to 4%.
 *
 * Prints counts, shares, feet and square feet only: no ids, no places, no direction of a move (the logs are public).
 */
import { createHash } from 'node:crypto';
import { existsSync, mkdirSync, mkdtempSync, readFileSync, rmSync, statSync, writeFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { basename, join, resolve } from 'node:path';
import { fileURLToPath, pathToFileURL } from 'node:url';
import { deflateSync } from 'node:zlib';
import { loadModel, packModel, unpackModel } from '../../public/lib/lidar-model.js';
import { rasterizePolygon } from '../../public/lib/mask.js';
import { SOLID_MU, GRASS_M } from '../../public/shade/canopy.js';
import { toMerc, mercScale } from '../../public/shade/ept.js';
import { dayLight, skyView } from '../../public/shade/rays.js';
import { sunPath } from '../../public/shade/sun.js';
import * as FUSE from '../../public/shade/fuse.js';
import { mercToLocal } from './lidar-built.mjs';
import { recordCopy } from './plants-keep.mjs';
import { coverOf, withBuiltAndCover, RECORD_MAX } from './surfaces-keep.mjs';

const FT = 3.28084, IN = 39.3701;
const num = (v) => Math.round(v).toLocaleString('en-US');
const pct = (a, b) => (b > 0 ? `${((100 * a) / b).toFixed(a / b < 0.1 ? 1 : 0)}%` : '-');
const say = (s) => console.log(s.length > 890 ? `${s.slice(0, 887)}...` : s);

/* The twin's verdict on a cell (tune_evidence.py writes these numbers). */
export const NOT_SEEN = 0, PLANT = 1, BUILT = 2, EMPTY = 3;
export const LOCK_FOLD = 3;
export const SOURCES = ['boxes', 'seen', 'seenHigh', 'clearHigh', 'structures', 'ground', 'moves'];
const WHAT = { change: 'THE CHANGE, against the record it is to replace', boxes: 'plant the walks saw (boxes; the trees left where the lidar has them)', seen: 'air open from the ground (seen)', seenHigh: 'air open over 8 ft (seenHigh)', clearHigh: 'air empty in any season (clearHigh)', structures: 'walls and decks (structures)', ground: 'the walks\' ground (cover)', moves: 'whole trees moved' };
const BANDS_FT = [0, 3, 8, 15, 30, 1e9];                       // heights over the lidar's ground
const bandName = (b) => (BANDS_FT[b + 1] > 1e8 ? `over ${BANDS_FT[b]} ft` : `${BANDS_FT[b]}-${BANDS_FT[b + 1]} ft`);
const NEAR_FT = [0, 6.6, 13, 20, 33, 66, 1e9];                 // level distance to the nearest place a walk's phone stood
const nearName = (b) => (NEAR_FT[b + 1] > 1e8 ? `over ${NEAR_FT[b]} ft` : `${NEAR_FT[b]}-${NEAR_FT[b + 1]} ft`);
const binOf = (edges, v) => { for (let b = 0; b < edges.length - 1; b++) if (v < edges[b + 1]) return b; return edges.length - 2; };
const DAYS = [['June', Date.UTC(2026, 5, 21), 'in full leaf'], ['April', Date.UTC(2026, 3, 10), 'bare, as the laser flew']];
export const LIGHT_MOVES = 0.03;                               // a lawn cell "moves" when its light changes by 3% of open ground's
/* A square foot laid on half-metre cells spills over their edges: on a made-up yard a FAULTLESS record read 9% false by the
   count of cells and 14% with the twin a foot off (the check of 2026-12-23), nearly all of it cells it fills by a sliver.
   So a change that stops under 3% of the light through its cell, bare or in leaf, is no change, and what is false is said
   by how much it stops as well as by the cell. */
export const NOTICED = 0.03;

// ---------------------------------------------------------------------------------------------- files

const f32 = (dir, name, a) => writeFileSync(join(dir, name), Buffer.from(a.buffer, a.byteOffset, a.byteLength));
const readF32 = (p) => { const b = readFileSync(p); return new Float32Array(b.buffer.slice(b.byteOffset, b.byteOffset + b.byteLength)); };
const readU8 = (p) => new Uint8Array(readFileSync(p));
const readU16 = (p) => { const b = readFileSync(p); return new Uint16Array(b.buffer.slice(b.byteOffset, b.byteOffset + b.byteLength)); };

/** The lawn's cells on the fused grid from the map's traced shapes (light-worker.js maskOf). null when none is traced. */
export function lawnMask(shapes, grid) {
  const polys = (shapes || []).map((s) => (s?.type === 'Feature' ? s.geometry : s)).filter(Boolean)
    .flatMap((g) => (g.type === 'MultiPolygon' ? g.coordinates : g.type === 'Polygon' ? [g.coordinates] : []));
  if (!polys.length) return null;
  const out = new Uint8Array(grid.w * grid.h), cy = grid.cellY || grid.cell;
  const proj = (p) => { const [x, y] = toMerc(p); return [(x - grid.x0) / grid.cell, (grid.y1 - y) / cy]; };
  for (const rings of polys) { const k = rasterizePolygon(rings, grid.w, grid.h, proj); for (let i = 0; i < k.length; i++) out[i] |= k[i]; }
  return out;
}

/**
 * The fused grid written for tune_evidence.py and for `score`. Cell (r, c) is column c from the west, row r from the
 * NORTH, its middle at (east[c], north[r]) metres of the map's point; layer l spans z0 + l * dz .. + dz (the lidar's
 * absolute metres); every array a cell and layer is at (r * w + c) * nz + l.
 */
export async function writeGrid(dir, lidar, origin, lawn = null, plants = null) {
  mkdirSync(dir, { recursive: true });
  const g = FUSE.fusedGrid(lidar.meta), cy = g.cellY || g.cell, S = FUSE.FUSE_SUB, W = lidar.meta.grid.w;
  const east = new Float32Array(g.w), north = new Float32Array(g.h), ground = new Float32Array(g.w * g.h);
  const mid = [g.x0 + (g.w / 2) * g.cell, g.y1 - (g.h / 2) * cy];
  for (let c = 0; c < g.w; c++) east[c] = mercToLocal(origin, [g.x0 + (c + 0.5) * g.cell, mid[1]])[0];
  for (let r = 0; r < g.h; r++) north[r] = mercToLocal(origin, [mid[0], g.y1 - (r + 0.5) * cy])[1];
  for (let r = 0; r < g.h; r++) for (let c = 0; c < g.w; c++) ground[r * g.w + c] = lidar.arrays.ground[((r / S) | 0) * W + ((c / S) | 0)];
  f32(dir, 'grid-east.f32', east); f32(dir, 'grid-north.f32', north); f32(dir, 'grid-ground.f32', ground);
  if (lawn) f32(dir, 'grid-lawn.u8', lawn);
  const { ground: gr, kind, top, mu, muOn } = lidar.arrays;
  writeFileSync(join(dir, 'grid-model.bin'), Buffer.from(await packModel(lidar.meta, { ground: gr, kind, top, mu, muOn })));
  if (plants) writeFileSync(join(dir, 'grid-plants.json'), JSON.stringify(plants));
  const j = { v: 1, w: g.w, h: g.h, nz: lidar.meta.layers.nz, z0: lidar.meta.layers.z0, dz: lidar.meta.layers.dz, origin, lidarAt: lidar.meta.at || null, order: '(r * w + c) * nz + l; row 0 the north edge; east[c], north[r] metres of the map\'s point', lawn: !!lawn };
  writeFileSync(join(dir, 'grid.json'), JSON.stringify(j));
  return j;
}

export async function readGrid(dir) {
  const j = JSON.parse(readFileSync(join(dir, 'grid.json'), 'utf8'));
  const lidar = await unpackModel(readFileSync(join(dir, 'grid-model.bin')));
  const lawn = existsSync(join(dir, 'grid-lawn.u8')) ? readU8(join(dir, 'grid-lawn.u8')) : null;
  return { ...j, lidar, lawn, ground: readF32(join(dir, 'grid-ground.f32')) };
}

/** What tune_evidence.py wrote, checked against the grid it is to be laid on. */
export function readEvidence(dir, G) {
  const j = JSON.parse(readFileSync(join(dir, 'evidence.json'), 'utf8')), n = G.w * G.h;
  if (j.w !== G.w || j.h !== G.h || j.nz !== G.nz || Math.abs(j.z0 - G.z0) > 1e-3 || Math.abs((j.dz ?? G.dz) - G.dz) > 1e-6) throw new Error('the evidence was made on another grid');
  const ev = { meta: j, verdict: readU8(join(dir, 'ev-verdict.u8')), flip: readU8(join(dir, 'ev-flip.u8')), why: readU8(join(dir, 'ev-why.u8')), fill: readU8(join(dir, 'ev-fill.u8')),
    zone: readU16(join(dir, 'ev-zone.u16')), fold: readU8(join(dir, 'ev-fold.u8')), foot: readU8(join(dir, 'ev-foot.u8')), ground: readF32(join(dir, 'ev-ground.f32')),
    near: existsSync(join(dir, 'ev-near.f32')) ? readF32(join(dir, 'ev-near.f32')) : null };
  if (ev.verdict.length !== n * G.nz || ev.flip.length !== n * G.nz || ev.fold.length !== n || ev.zone.length !== n) throw new Error('the evidence is not the size of the grid');
  return ev;
}

/** The twin's empty cells that are openings inside a crown (plant within 5 ft on three sides or more, on the level) made
 *  "not seen": -> { ev, gaps }, the evidence itself untouched. */
export function openings(ev, G) {
  const { w, h, nz } = G, v = Uint8Array.from(ev.verdict);
  let gaps = 0;
  for (let r = 0; r < h; r++) for (let c = 0; c < w; c++) for (let l = 0; l < nz; l++) {
    const i = (r * w + c) * nz + l;
    if (ev.verdict[i] !== EMPTY) continue;
    let sides = 0;
    for (const [x, y] of [[1, 0], [-1, 0], [0, 1], [0, -1]]) for (let d = 1; d <= 3; d++) { const cc = c + d * x, rr = r + d * y; if (cc < 0 || rr < 0 || cc >= w || rr >= h) break; if (ev.verdict[(rr * w + cc) * nz + l] === PLANT) { sides++; break; } }
    if (sides >= 3) { v[i] = NOT_SEEN; gaps++; }
  }
  return { ev: { ...ev, verdict: v }, gaps };
}

/** The plants record: a json as kept (plants/<map>-record.json), or made from a run's folder the way it would be kept. */
export function readPlants(path) {
  if (!statSync(path).isDirectory()) return JSON.parse(readFileSync(path, 'utf8'));
  const get = (n) => (existsSync(join(path, n)) ? JSON.parse(readFileSync(join(path, n), 'utf8')) : null);
  const p = get('plants-map.json');
  if (!p) throw new Error('the run\'s folder has no plants-map.json');
  const walk = p.walk ?? /(\d{13})/.exec(basename(resolve(path)))?.[1];
  const rec = recordCopy({ ...p, ...(walk ? { walk: String(walk) } : {}), at: new Date().toISOString() });
  const { doc, why } = withBuiltAndCover(rec.doc, get('structures.json'), coverOf(get('surfaces-map.json')), new Date().toISOString(), RECORD_MAX);
  say(`  The plants record made from the run's folder: ${num(rec.doc.boxes.length)} boxes of ${Math.round(rec.doc.cellM * FT)} ft${rec.left.length ? `, left out to fit: ${rec.left.join(', ')}` : ''}${why ? `; ${why}` : ''}`);
  return doc || rec.doc;
}

// ---------------------------------------------------------------------------------------------- the fusing, and copies of it

/**
 * fuse.js with some of its numbers changed: a copy in a temp folder, its imports pointed back at public/. It must find
 * each number exactly once, so a fuse.js that has moved on is an error here and never a trial of nothing.
 */
export async function patchedFuse(set = {}) {
  const at = fileURLToPath(new URL('../../public/shade/fuse.js', import.meta.url));
  let s = readFileSync(at, 'utf8');
  const once = (re, to, what) => { const m = s.match(new RegExp(re.source, `${re.flags.replace('g', '')}g`)); if (m?.length !== 1) throw new Error(`fuse.js has ${m?.length || 0} of ${what}: this copy's patch no longer fits it`); s = s.replace(re, to); };
  for (const [k, v] of Object.entries(set)) {
    if (!/^[A-Z][A-Z0-9_]*$/.test(k) || !Number.isFinite(Number(v))) throw new Error('--set NAME=number, names as fuse.js writes them');
    once(new RegExp(`export const ${k} = (-?[\\d.]+|Infinity);`), `export const ${k} = ${Number(v)};`, k);
  }
  once(/\nfunction clumpsOf\(/, '\nexport function clumpsOf(', 'clumpsOf');
  s = s.replace(/from '(\.\.?\/[^']+)'/g, (_, p) => `from '${pathToFileURL(resolve(at, '..', p)).href}'`);
  const f = join(mkdtempSync(join(tmpdir(), 'fuse-')), 'fuse.mjs');
  writeFileSync(f, s);
  return import(pathToFileURL(f).href);
}

/** The walks' side read onto the fused grid, as shade.js does it (each part by itself; one that cannot be read is said). */
export async function sidesOf(plants, origin, grid) {
  const one = async (name, has, fn) => { if (!has) return null; try { return await fn(); } catch (e) { say(`  ${name} could not be read: ${String(e?.message || e).slice(0, 100)}`); return null; } };
  return {
    open: await one('seen', plants.seen, () => FUSE.openFromSeen(plants.seen, origin, grid)),
    openHigh: await one('seenHigh', plants.seenHigh, () => FUSE.openHighFromSeen(plants.seenHigh, origin, grid)),
    openBare: await one('clearHigh', plants.clearHigh, () => FUSE.openHighFromSeen(plants.clearHigh, origin, grid)),
    built: await one('structures', plants.structures, () => FUSE.structuresFromWalk(plants.structures, origin, grid)),
    walkGround: await one('cover ground', plants.cover, () => FUSE.walkGroundFromCover(plants.cover, origin, grid)),
  };
}

const ARG = { seen: 'open', seenHigh: 'openHigh', clearHigh: 'openBare', structures: 'built', ground: 'walkGround' };
/** One way of fusing: 'lidar' (alone), 'all', or everything less the source named. */
export function fuseAs(name, lidar, plants, origin, sides, F, Fstill) {
  if (name === 'lidar') return F.fuseModel(lidar, { ...plants, boxes: [] }, origin, {});
  const p = name === 'boxes' ? { ...plants, boxes: [] } : plants;
  return (name === 'moves' ? Fstill : F).fuseModel(lidar, p, origin, ARG[name] ? { ...sides, [ARG[name]]: null } : sides);
}

// ---------------------------------------------------------------------------------------------- counting

/* a zone's key carries its fold (zone * 4 + fold), so that any count can be split by fold afterwards */
const keyOf = (ev, f) => ev.zone[f] * 4 + ev.fold[f];

/** A count of right, false and not seen, kept by zone as well, so its spread can be taken over zones. */
class Tally {
  constructor() { this.right = 0; this.wrong = 0; this.unseen = 0; this.sureRight = 0; this.sureWrong = 0; this.rightBy = 0; this.wrongBy = 0; this.zones = new Map(); }
  /** `by`: how much of a thing it is (the canopy's stopping power a metre), so that a sliver counts as a sliver. */
  add(zone, how, sure, by = 1) {
    let z = this.zones.get(zone); if (!z) this.zones.set(zone, (z = [0, 0, 0]));
    if (how > 0) this.rightBy += by; else if (how < 0) this.wrongBy += by;
    if (how > 0) { this.right++; z[0]++; if (sure) this.sureRight++; } else if (how < 0) { this.wrong++; z[1]++; if (sure) this.sureWrong++; } else { this.unseen++; z[2]++; }
  }
  get n() { return this.right + this.wrong + this.unseen; }
  get judged() { return this.right + this.wrong; }
  /** The share false of what was judged, its spread by leaving out one zone at a time, and the zones it rests on. */
  wrongShare() {
    const zs = [...this.zones.values()].filter((z) => z[0] + z[1] > 0), J = this.judged, p = J ? this.wrong / J : NaN;
    if (zs.length < 2) return { p, se: NaN, zones: zs.length };
    const out = zs.map((z) => (J - z[0] - z[1] > 0 ? (this.wrong - z[1]) / (J - z[0] - z[1]) : p)), m = out.reduce((a, b) => a + b, 0) / out.length;
    return { p, se: Math.sqrt(((zs.length - 1) / zs.length) * out.reduce((a, b) => a + (b - m) ** 2, 0)), zones: zs.length };
  }
  /** Too little to say anything by (a-statistics.md 9: under 30% seen, or under 8 separate places). */
  get thin() { return this.judged / this.n < 0.3 || this.wrongShare().zones < 8; }
  /** [right, false, not seen] of each fold. */
  byFold() { const o = {}; for (const [k, z] of this.zones) { const a = (o[k % 4] ??= [0, 0, 0]); z.forEach((v, i) => (a[i] += v)); } return o; }
  /** Right less wrong, zone by zone: how much better a CHANGE is, and its spread over the zones it touches. */
  net() {
    const d = [...this.zones.values()].filter((z) => z[0] + z[1] > 0).map((z) => z[0] - z[1]), Z = d.length, s = d.reduce((a, b) => a + b, 0);
    return { net: s, se: Z > 1 ? Math.sqrt((Z / (Z - 1)) * d.reduce((a, b) => a + (b - s / Z) ** 2, 0)) : NaN, better: d.filter((x) => x > 0).length, worse: d.filter((x) => x < 0).length };
  }
  line() {
    if (!this.n) return 'none';
    const s = this.wrongShare();
    if (!this.judged) return `${num(this.n)} cells, NONE of them seen by the twin`;
    let there = 0; for (const z of this.zones.values()) if (z[0] + z[1] > 0) there += z[0] + z[1] + z[2];
    const folds = Object.entries(this.byFold()).filter(([, z]) => z[0] + z[1] > 0);
    return `${num(this.n)} cells, ${pct(this.judged, this.n)} seen by the twin (in ${s.zones} zones, ${pct(this.judged, there)} of those there): right ${num(this.right)}, FALSE ${num(this.wrong)} = ${pct(this.wrong, this.judged)}${Number.isFinite(s.se) ? ` give or take ${(200 * s.se).toFixed(0)}` : ''}, by how much they stop ${pct(this.wrongBy, this.rightBy + this.wrongBy)}`
      + `${this.unseen ? ` (of all, ${pct(this.wrong, this.n)} to ${pct(this.wrong + this.unseen, this.n)})` : ''}; sure ones ${num(this.sureRight)} / ${num(this.sureWrong)}, false ${pct(this.sureWrong, this.sureRight + this.sureWrong)}${folds.length > 1 ? `; by fold ${folds.map(([k, z]) => `${k}: ${pct(z[1], z[0] + z[1])}`).join(', ')}` : ''}${this.thin ? ' [THIN: cannot say]' : ''}`;
  }
  toJSON() { const s = this.wrongShare(); return { n: this.n, right: this.right, wrong: this.wrong, unseen: this.unseen, sureRight: this.sureRight, sureWrong: this.sureWrong, rightBy: this.rightBy, wrongBy: this.wrongBy, wrongShare: s.p, se: s.se, zones: s.zones, byFold: this.byFold(), byZone: Object.fromEntries(this.zones) }; }
}
const tallies = () => new Proxy({}, { get: (o, k) => (typeof k !== 'string' || k === 'toJSON' ? undefined : (o[k] ??= new Tally())) });

/**
 * What a source did: `b` (with it) against `a` (without it), cell by cell. Four things can happen to a cell: something put
 * where there was nothing, something taken away, made denser, made thinner. Putting and thickening say "something is
 * here"; taking and thinning say "air": each is right, false or not seen.
 * `solid`: the share of each square the walks' walls cover. A wall square no farther out than the twin's own footprint and 6
 * in is right though most of its cell is air: 4 in out is under what the twin can tell, and it is `solidOutside` that
 * measures how far walls stand out.
 * -> { put, taken, denser, thinner: Tally; band, near: Tally by '<what>:<bin>'; otherKind; slivers: changes nobody would notice }
 */
export function changes(a, b, G, ev, use, solid = null) {
  const { nz, z0, dz } = G, A = a.arrays.mu, B = b.arrays.mu, n = G.w * G.h, A2 = a.arrays.muOn || A, B2 = b.arrays.muOn || B;
  const out = { put: new Tally(), taken: new Tally(), denser: new Tally(), thinner: new Tally(), band: tallies(), near: tallies(), otherKind: 0, slivers: 0 };
  for (let f = 0; f < n; f++) {
    if (!use[f]) continue;
    for (let l = 0; l < nz; l++) {
      const i = f * nz + l, x = A[i], y = B[i];
      if (x === y) continue;
      const by = Math.max(Math.abs(x - y), Math.abs(A2[i] - B2[i])) * dz;
      if (1 - Math.exp(-by) < NOTICED) { out.slivers++; continue; }
      const what = x === 0 ? 'put' : y === 0 ? 'taken' : y > 1.1 * x ? 'denser' : x > 1.1 * y ? 'thinner' : null;
      if (!what) continue;
      const v = ev.verdict[i], thing = v === PLANT || v === BUILT, says = what === 'put' || what === 'denser';
      const edge = what === 'put' && v === EMPTY && solid && b.arrays.walk[f] === 4 && ev.foot[f] > 0 && solid[f] <= ev.foot[f] / 100 + 0.02;
      const how = v === NOT_SEEN ? 0 : edge || thing === says ? 1 : -1, sure = !ev.flip[i] && !edge;
      out[what].add(keyOf(ev, f), how, sure, by);
      /* right for the light, though not the kind of thing it was taken for (plant put where a wall stands) */
      if (what === 'put' && how > 0 && !edge && (v === BUILT) !== (y >= SOLID_MU * 0.5)) out.otherKind++;
      if (what === 'put' || what === 'taken') {
        out.band[`${what}:${binOf(BANDS_FT, (z0 + (l + 0.5) * dz - G.ground[f]) * FT)}`].add(keyOf(ev, f), how, sure, by);
        if (ev.near && Number.isFinite(ev.near[f])) out.near[`${what}:${binOf(NEAR_FT, ev.near[f] * FT)}`].add(keyOf(ev, f), how, sure, by);
      }
    }
  }
  return out;
}

/** A whole model against the twin: what it holds (roofs left out: the lidar's own), and what the twin saw that it lacks. */
export function holds(m, roof, G, ev, use) {
  const { nz, z0, dz } = G, mu = m.arrays.mu, has = new Tally(), found = new Tally(), band = tallies();
  for (let f = 0; f < G.w * G.h; f++) {
    if (!use[f] || roof[f]) continue;
    for (let l = 0; l < nz; l++) {
      const i = f * nz + l, v = ev.verdict[i], full = mu[i] > 0, thing = v === PLANT || v === BUILT;
      const b = binOf(BANDS_FT, (z0 + (l + 0.5) * dz - G.ground[f]) * FT);
      if (full) { const how = v === NOT_SEEN ? 0 : thing ? 1 : -1; has.add(keyOf(ev, f), how, !ev.flip[i], mu[i] * dz); band[`has:${b}`].add(keyOf(ev, f), how, !ev.flip[i], mu[i] * dz); }
      if (thing) { found.add(keyOf(ev, f), full ? 1 : -1, !ev.flip[i]); band[`found:${b}`].add(keyOf(ev, f), full ? 1 : -1, !ev.flip[i]); }
    }
  }
  return { has, found, band };
}

/** The lidar's tree clumps that were moved, each against the twin: does what it now covers fit better, and on how many sides. */
export function moveChecks(all, lidar, clumps, G, ev, use, { sideCells = 20 } = {}) {
  const { w, h, nz } = G, S = FUSE.FUSE_SUB, W = lidar.meta.grid.w, H = lidar.meta.grid.h, cm = G.lidar.meta.grid.cell * mercScale(G.lidar.meta.grid.lat) / S;
  return all.meta.fused.moved.map((mv) => {
    const dx = Math.round(mv.east / cm), dy = -Math.round(mv.north / cm), REACH = 5 + Math.max(Math.abs(dx), Math.abs(dy));
    const mine = (c, r) => c >= 0 && r >= 0 && c < w && r < h && clumps.id[((r / S) | 0) * W + ((c / S) | 0)] === mv.clump;
    const muAt = (c, r, l) => (mine(c, r) ? lidar.arrays.mu[(((r / S) | 0) * W + ((c / S) | 0)) * nz + l] > 0 : false);
    let columns = 0, sx = 0, sy = 0, c0 = w, c1 = 0, r0 = h, r1 = 0;
    for (let k = 0; k < W * H; k++) if (clumps.id[k] === mv.clump) { columns++; const c = (k % W) * S, r = ((k / W) | 0) * S; sx += c + 1; sy += r + 1; c0 = Math.min(c0, c); c1 = Math.max(c1, c + S - 1); r0 = Math.min(r0, r); r1 = Math.max(r1, r + S - 1); }
    const midCell = Math.min(h - 1, Math.round(sy / columns)) * w + Math.min(w - 1, Math.round(sx / columns));
    /* each edge cell's side: which way is out, from the cells round it; then every cell near the edge takes the nearest one's */
    const side = new Int8Array(w * h).fill(-1);
    let ring = [];
    for (let r = r0; r <= r1; r++) for (let c = c0; c <= c1; c++) {
      if (!mine(c, r) || (mine(c - 1, r) && mine(c + 1, r) && mine(c, r - 1) && mine(c, r + 1))) continue;
      let ox = 0, oy = 0;
      for (let y = -3; y <= 3; y++) for (let x = -3; x <= 3; x++) if (!mine(c + x, r + y)) { ox += x; oy += y; }
      side[r * w + c] = Math.abs(ox) >= Math.abs(oy) ? (ox > 0 ? 0 : 2) : oy > 0 ? 1 : 3;
      ring.push(r * w + c);
    }
    for (let d = 0; d < REACH; d++) {
      const next = [];
      for (const f of ring) for (const [x, y] of [[1, 0], [-1, 0], [0, 1], [0, -1]]) { const c = (f % w) + x, r = ((f / w) | 0) + y; if (c < 0 || r < 0 || c >= w || r >= h) continue; const g = r * w + c; if (side[g] < 0) { side[g] = side[f]; next.push(g); } }
      ring = next;
    }
    const o = { columns, ft: Math.hypot(mv.east, mv.north) * FT, plantBefore: 0, plantAfter: 0, airBefore: 0, airAfter: 0, lock: ev.fold[midCell] === LOCK_FOLD, sides: [0, 1, 2, 3].map(() => [0, 0]) };
    for (let r = Math.max(0, r0 - REACH); r <= Math.min(h - 1, r1 + REACH); r++) for (let c = Math.max(0, c0 - REACH); c <= Math.min(w - 1, c1 + REACH); c++) for (let l = 0; l < nz; l++) {
      const f = r * w + c, v = ev.verdict[f * nz + l];
      if (!use[f] || (v !== PLANT && v !== EMPTY)) continue;
      const was = muAt(c, r, l), is = muAt(c - dx, r - dy, l);
      if (was) { if (v === PLANT) o.plantBefore++; else o.airBefore++; }
      if (is) { if (v === PLANT) o.plantAfter++; else o.airAfter++; }
      if (was !== is && side[f] >= 0) o.sides[side[f]][is === (v === PLANT) ? 0 : 1]++;
    }
    const seen = o.sides.filter(([a, b]) => a + b >= sideCells), better = seen.filter(([a, b]) => a > b * 1.25).length, worse = seen.filter(([a, b]) => b > a * 1.25).length;
    o.sidesSeen = seen.length; o.better = better; o.worse = worse;
    /* backed only when it is nearer the twin on two sides (TWIN-TUNING.md 5): on one, it may be the near face alone */
    o.says = seen.length < 1 ? 'not seen' : better >= 2 && !worse ? 'BACKED' : worse > better || (worse && worse === better) ? 'AGAINST' : 'one side only: cannot say';
    return o;
  });
}

/** Square feet of wall the walks added off the lidar's roofs, and how much of it lies past the twin's footprint. */
export function solidOutside(built, roof, G, ev, use) {
  const o = { added: 0, inside: 0, outside: 0, air: 0, thing: 0, unseen: 0 };
  if (!built) return o;
  const A = (0.5 * FT) ** 2, { nz, z0, dz } = G;
  for (let f = 0; f < G.w * G.h; f++) {
    if (!use[f] || roof[f] || !(built.solid[f] > 0 && built.solidTop[f] > 0)) continue;
    const s = built.solid[f], past = Math.max(0, s - ev.foot[f] / 100);
    o.added += s * A; o.inside += (s - past) * A; o.outside += past * A;
    if (!(past > 0)) continue;
    let air = 0, thing = 0;
    for (let l = 0; l < nz; l++) { const zm = z0 + (l + 0.5) * dz - G.ground[f]; if (zm < 0 || zm > built.solidTop[f] + dz / 2) continue; const v = ev.verdict[f * nz + l]; if (v === EMPTY) air++; else if (v !== NOT_SEEN) thing++; }
    if (thing) o.thing += past * A; else if (air) o.air += past * A; else o.unseen += past * A;
  }
  return o;
}

// ---------------------------------------------------------------------------------------------- light

/**
 * The model with what the twin can say put right: a cell seen empty is emptied, one seen to hold plant that the model
 * lacks gets it by the fusing's own rule (the density of the canopy nearest it at that height, else a shrub's, times how
 * much of the cell was filled); one seen to be BUILT that the model lacks takes what another of the `models` has there (the
 * wall the walks added, or the lidar roof they took away): without it a shed the walks rightly found was never to their
 * credit (made-up yard, the check of 2026-12-23: 0% of the lawn nearer, 0.3% farther). `roof` here: the cells left alone,
 * the lidar's roofs that no model took away. The bottom half metre and the lock box are left as they are. mu and muOn
 * alike: nothing in the air in December is nothing in the air in June.
 */
export function putRight(m, roof, G, ev, use, { sure = false, models = [] } = {}) {
  const { w, h, nz, z0, dz } = G, R = Math.round(FUSE.BORROW_M / 0.5);
  const near = (src, f, l) => {
    let best = 0, bd = Infinity;
    const c = f % w, r = (f / w) | 0;
    for (let y = -R; y <= R; y++) for (let x = -R; x <= R; x++) { const cc = c + x, rr = r + y; if (cc < 0 || rr < 0 || cc >= w || rr >= h) continue; const v = src[(rr * w + cc) * nz + l], d = x * x + y * y; if (v > 0 && v < SOLID_MU * 0.999 && d < bd) { bd = d; best = v; } }
    return best || FUSE.PLANT_MU;
  };
  const one = (name) => {
    const src = m.arrays[name];
    if (!src) return null;
    const out = Float32Array.from(src), others = models.map((o) => o.arrays[name]).filter(Boolean);
    for (let f = 0; f < w * h; f++) {
      if (!use[f] || roof[f]) continue;
      for (let l = 0; l < nz; l++) {
        const i = f * nz + l, v = ev.verdict[i];
        if (v === NOT_SEEN || (sure && ev.flip[i]) || z0 + (l + 1) * dz - m.arrays.ground[f] <= GRASS_M) continue;
        if (v === EMPTY) out[i] = 0;
        else if (v === PLANT && src[i] === 0) out[i] = Math.min(SOLID_MU, near(src, f, l) * Math.max(1, ev.fill[i]) / 16);
        else if (v === BUILT && src[i] === 0) out[i] = others.find((o) => o[i] > 0)?.[i] || 0;
      }
    }
    return out;
  };
  return { meta: m.meta, arrays: { ...m.arrays, mu: one('mu'), muOn: one('muOn') } };
}

/** The share of open ground's light each point gets on each of DAYS: June with the leaves out, April bare. */
export function lightOf(m, xy, origin) {
  const { z0, dz, nz } = m.meta.layers, { w, h } = m.meta.grid;
  return DAYS.map(([name, ms]) => {
    const mu = name === 'June' && m.arrays.muOn ? m.arrays.muOn : m.arrays.mu;
    let top = z0;
    for (let i = 0; i < mu.length; i++) if (mu[i] > 0) { const z = z0 + ((i % nz) + 1) * dz; if (z > top) top = z; }
    const model = { grid: m.meta.grid, w, h, nz, dz, z0, mu, ground: m.arrays.ground, top };
    const r = dayLight(model, xy, sunPath(origin[1], origin[0], ms, 20), { stepMin: 20, heightM: z0, svf: skyView(model, xy) });
    return Float32Array.from(r.dli, (v) => v / r.openDli);
  });
}

const mean = (a) => { let s = 0; for (const v of a) s += v; return a.length ? s / a.length : NaN; };
const meanGap = (a, b) => { let s = 0; for (let i = 0; i < a.length; i++) s += Math.abs(a[i] - b[i]); return a.length ? s / a.length : NaN; };
const p100 = (v) => (100 * v).toFixed(1);

// ---------------------------------------------------------------------------------------------- the score

/** Two fused models with nothing between them: no cell and no square of ground. */
const same = (a, b) => { const A = a.arrays, B = b.arrays; for (const k of ['mu', 'muOn', 'ground']) if (A[k]) for (let i = 0; i < A[k].length; i++) if (A[k][i] !== B[k][i]) return false; return true; };

/**
 * score({ G: readGrid, ev: readEvidence, plants, against, only, lockbox, set, need }) -> the whole card, printed and
 * returned. `need`: the fewest twin-seen cells a zone needs for its lawn to be counted in the light.
 */
export async function score({ G, ev: seen, plants, against = null, only = null, lockbox = false, set = null, need = 20 }) {
  const t0 = Date.now(), secs = () => `${((Date.now() - t0) / 1000).toFixed(0)} s`;
  /* the point the walks' metres are measured from: their own when they were lent from another map (shade.js) */
  const from = (p) => (Array.isArray(p.origin) && p.origin.every(Number.isFinite) && p.origin.length === 2 ? p.origin : G.origin), origin = from(plants);
  const { ev, gaps } = openings(seen, G);
  const lidar = G.lidar, n = G.w * G.h, nz = G.nz, grid = FUSE.fusedGrid(lidar.meta);
  const trial = set && Object.keys(set).length ? set : {};
  const F = await patchedFuse(trial), Fstill = await patchedFuse({ ...trial, SHIFT_MAX_M: 0 });
  const use = Uint8Array.from(ev.fold, (f) => (lockbox || f !== LOCK_FOLD ? 1 : 0));
  const out = { v: 1, at: new Date().toISOString(), lockbox, set: trial, fuse: FUSE.FUSE_VERSION, evidence: ev.meta.said || null };
  say(`THE SCORECARD (docs/TWIN-TUNING.md M0)${lockbox ? ', THE LOCK BOX OPEN' : ', fold 3 left out'}${Object.keys(trial).length ? `, a trial of ${Object.entries(trial).map(([k, v]) => `${k}=${v}`).join(' ')}` : ''}: ${num(n)} half-metre squares of ${nz} layers; ${num((plants.boxes || []).length)} boxes of ${((plants.cellM || 0.3048) * FT).toFixed(0)} ft; fusing ${FUSE.FUSE_VERSION}.`);
  if (ev.meta.met?.includes(false)) say('  MIND: a capture\'s own calibration of its empty air WAS NOT MET (tune_witness.py): what is called false below rests on it.');
  if (ev.meta.placed === false) say('  MIND: the twin\'s place on the map is not to be trusted by its own word: nothing below is.');
  let sees = 0, all_ = 0, flips = 0; for (let f = 0; f < n; f++) if (use[f]) for (let l = 0; l < nz; l++) { all_++; if (ev.verdict[f * nz + l]) { sees++; if (ev.flip[f * nz + l]) flips++; } }
  say(`  The twin has an answer for ${num(sees)} cells of ${num(all_)} (${pct(sees, all_)}); ${pct(flips, sees)} of those answers would change with the twin a cell to the side, and are not among the "sure ones". ${num(gaps)} empty cells more are openings inside a crown, neither right nor wrong.`);

  const sides = await sidesOf(plants, origin, grid);
  const base = fuseAs('lidar', lidar, plants, origin, sides, F, Fstill), all = fuseAs('all', lidar, plants, origin, sides, F, Fstill);
  const roof = Uint8Array.from(base.arrays.kind, (k) => (k === 1 || k === 4 ? 1 : 0)), fz = all.meta.fused;
  say(`  The fusing as shipped: ${num(fz.refined)} refined, ${num(fz.added)} added, ${num(fz.trimmed)} trimmed (${num(fz.trimmedBare)} by air empty in any season), ${fz.moved.length} trees moved, ${fz.removed.length} gone, ${num(fz.structuresAdded)} of wall and ${num(fz.decksAdded)} of deck added, ${num(fz.notBuilt)} lidar built cells taken away, ground on ${num(fz.ground?.walkedCells || 0)} (${secs()}).`);
  out.fused = { refined: fz.refined, added: fz.added, trimmed: fz.trimmed, trimmedBare: fz.trimmedBare, moved: fz.moved.length, gone: fz.removed.length, structuresAdded: fz.structuresAdded, decksAdded: fz.decksAdded, notBuilt: fz.notBuilt, groundCells: fz.ground?.walkedCells || 0 };

  /* IS THE TWIN IN THE RIGHT PLACE ON THE MAP? The lidar's roofs, 3 ft and more in from their edge (the eaves hang over
     air) and under their top metre, should be built or unseen, never air. */
  const rf = [0, 0, 0, 0], In = (f) => { const c = f % G.w, r = (f / G.w) | 0; for (let y = -2; y <= 2; y++) for (let x = -2; x <= 2; x++) if (!(c + x >= 0 && r + y >= 0 && c + x < G.w && r + y < G.h && roof[f + y * G.w + x])) return false; return true; };
  for (let f = 0; f < n; f++) if (use[f] && roof[f] && In(f)) for (let l = 0; l < nz - 1; l++) if (base.arrays.mu[f * nz + l] > 0 && base.arrays.mu[f * nz + l + 1] > 0) rf[ev.verdict[f * nz + l]]++;
  out.roofCheck = { built: rf[BUILT], plant: rf[PLANT], air: rf[EMPTY], unseen: rf[0] };
  say(`  A CHECK OF THE PLACING, cells well inside the lidar's roofs: ${num(rf[BUILT])} the twin has as built, ${num(rf[PLANT])} as something else, ${num(rf[EMPTY])} as EMPTY AIR (${pct(rf[EMPTY], rf[1] + rf[2] + rf[3])} of those seen; over a few in a hundred and the twin, or the lidar, is misplaced there), ${num(rf[0])} not seen.`);

  const wanted = SOURCES.filter((k) => !only || only.includes(k)), models = { all, lidar: base };
  /* what a source does: [the model without it, the model with it]. Plant is asked with every tree left where the lidar has
     it, or a moved wood would drown the count; the moves are asked by themselves. */
  const pairs = {};
  if (against) {
    const from2 = from(against), old = fuseAs('all', lidar, against, from2, await sidesOf(against, from2, grid), FUSE, FUSE);
    models.change = old; pairs.change = ['change', 'all'];
  }
  if (wanted.includes('boxes') || wanted.includes('moves')) models.moves = fuseAs('moves', lidar, plants, origin, sides, F, Fstill);
  for (const k of wanted) { models[k] ??= fuseAs(k, lidar, plants, origin, sides, F, Fstill); pairs[k] = [k, k === 'boxes' ? 'moves' : 'all']; }
  const does = Object.keys(pairs).filter((k) => !same(models[pairs[k][0]], models[pairs[k][1]])), idle = Object.keys(pairs).filter((k) => !does.includes(k));
  out.models = {}; out.sources = {};
  for (const [k, m] of [['all', all], ['lidar', base]]) {
    const c = holds(m, roof, G, ev, use); out.models[k] = c;
    say(`  ${k === 'all' ? 'THE FUSED MODEL' : 'THE LIDAR ALONE'}, everything it holds but roofs: ${c.has.line()}.`);
    say(`    Of the ${num(c.found.n)} cells where the twin saw something, it has ${pct(c.found.right, c.found.n)}; by height, false of those seen / found: ${BANDS_FT.slice(0, -1).map((_, b) => `${bandName(b)} ${pct(c.band[`has:${b}`].wrong, c.band[`has:${b}`].judged)} / ${pct(c.band[`found:${b}`].right, c.band[`found:${b}`].n)}`).join('; ')}.`);
  }

  /* THE PRIZE: the lidar's crown standing in air the twin saw empty. */
  const prize = BANDS_FT.slice(0, -1).map(() => [0, 0, 0]);
  for (let f = 0; f < n; f++) if (use[f] && !roof[f]) for (let l = 0; l < nz; l++) { const i = f * nz + l; if (!(base.arrays.mu[i] > 0) || ev.verdict[i] !== EMPTY) continue; const p = prize[binOf(BANDS_FT, (G.z0 + (l + 0.5) * G.dz - G.ground[f]) * FT)]; p[0]++; if (all.arrays.mu[i] === 0) p[1]++; if (!ev.flip[i]) p[2]++; }
  const pz = prize.reduce((a, p) => [a[0] + p[0], a[1] + p[1], a[2] + p[2]], [0, 0, 0]);
  out.prize = { cells: pz[0], trimmed: pz[1], sure: pz[2], byBand: prize };
  say(`  THE PRIZE, the lidar's crown in air the twin saw empty: ${num(pz[0])} cells (${num(pz[2])} sure), of which the fused model has emptied ${num(pz[1])} (${pct(pz[1], pz[0])}); by height, there / emptied: ${prize.map((p, b) => `${bandName(b)} ${num(p[0])} / ${num(p[1])}`).join('; ')}.`);

  /* each source, by what is different without it */
  out.idle = idle;
  if (idle.length) say(`  CHANGES NOTHING in the fused model: ${idle.map((k) => WHAT[k]).join('; ')}.`);
  for (const k of does) {
    const c = changes(models[pairs[k][0]], models[pairs[k][1]], G, ev, use, k === 'structures' || k === 'change' ? sides.built?.solid : null); out.sources[k] = c;
    say(`  ${WHAT[k].toUpperCase()}: it changes ${num(c.put.n + c.taken.n + c.denser.n + c.thinner.n)} cells${c.slivers ? ` (and ${num(c.slivers)} by under ${100 * NOTICED}% of the light through them, not counted)` : ''}.`);
    for (const [q, w] of [['put', 'puts something where there was nothing'], ['taken', 'empties'], ['denser', 'makes denser'], ['thinner', 'makes thinner']]) if (c[q].n) say(`    ${w}: ${c[q].line()}${q === 'put' && c.otherKind ? `; ${num(c.otherKind)} of the right ones are another kind of thing than it says` : ''}.`);
    if (k === 'change') for (const q of ['put', 'taken']) if (c[q].judged) { const d = c[q].net(); say(`      ${q === 'put' ? 'put' : 'emptied'}: right less false ${d.net >= 0 ? '+' : ''}${num(d.net)}${Number.isFinite(d.se) ? `, give or take ${num(2 * d.se)}` : ''}; better in ${d.better} zones, worse in ${d.worse}.`); }
    for (const q of ['put', 'taken']) if (c[q].judged) {
      const row = (o, bins, name) => bins.map((_, b) => { const t = o[`${q}:${b}`]; return t.n ? `${name(b)} ${num(t.wrong)} of ${num(t.judged)} (${num(t.n)} in all)` : null; }).filter(Boolean).join('; ');
      say(`      ${q === 'put' ? 'put' : 'emptied'}, FALSE of those seen by height: ${row(c.band, BANDS_FT.slice(0, -1), bandName)}.`);
      if (ev.near) say(`      and by how far the phone's nearest place was: ${row(c.near, NEAR_FT.slice(0, -1), nearName)}.`);
    }
  }

  /* the ground: is a cell the walks moved nearer the twin's than the lidar's was; the squares walked and believed apart
     from those only leaned toward them (walk-ground.js eases four for every one walked) */
  if (does.includes('ground')) {
    const wk = new Uint8Array(n), wg = sides.walkGround;
    if (wg) wg.cellOf.forEach((f, q) => { if (f >= 0 && wg.trust[q] && Number.isFinite(wg.walk[q])) wk[f] = 1; });
    out.ground = {};
    for (const [name, is, w] of [['walked', 1, 'where the walks are believed'], ['eased', 0, 'only leaned toward those']]) {
      const g = { nearer: 0, farther: 0, same: 0, unseen: 0, fused: [], lidar: [] };
      for (let f = 0; f < n; f++) {
        if (!use[f] || wk[f] !== is || !(Math.abs(all.arrays.ground[f] - base.arrays.ground[f]) > 0.0127)) continue;
        if (!Number.isFinite(ev.ground[f])) { g.unseen++; continue; }
        const x = Math.abs(all.arrays.ground[f] - ev.ground[f]), y = Math.abs(base.arrays.ground[f] - ev.ground[f]);
        g.fused.push(x); g.lidar.push(y);
        if (x < y - 0.0127) g.nearer++; else if (x > y + 0.0127) g.farther++; else g.same++;
      }
      const at = (v, p) => { v.sort((x, y) => x - y); return v.length ? Number((v[Math.round((v.length - 1) * p)] * IN).toFixed(1)) : null; };
      out.ground[name] = { nearer: g.nearer, farther: g.farther, same: g.same, unseen: g.unseen, fusedIn: [at(g.fused, 0.5), at(g.fused, 0.8)], lidarIn: [at(g.lidar, 0.5), at(g.lidar, 0.8)] };
      const o = out.ground[name];
      say(`  THE GROUND, cells moved by half an inch or more, ${w}: ${num(o.nearer)} nearer the twin's, ${num(o.farther)} farther, ${num(o.same)} neither, ${num(o.unseen)} where the twin has no ground; off the twin's by ${o.fusedIn[0] ?? '-'} in in the middle and ${o.fusedIn[1] ?? '-'} on 80%, the lidar's there ${o.lidarIn[0] ?? '-'} and ${o.lidarIn[1] ?? '-'}.`);
    }
  }

  /* each moved tree, and the wall past the footprint */
  const clumps = F.clumpsOf(lidar.arrays.kind, lidar.meta.grid.w, lidar.meta.grid.h);
  const mv = moveChecks(all, lidar, clumps, G, ev, use), shown = mv.filter((o) => lockbox || !o.lock);
  out.moves = shown;
  say(`  WHOLE TREES MOVED: ${mv.length}${mv.length > shown.length ? ` (${mv.length - shown.length} of them in the lock box, not looked at)` : ''}; backed by the twin ${shown.filter((o) => o.says === 'BACKED').length}, against ${shown.filter((o) => o.says === 'AGAINST').length}.`);
  shown.sort((a, b) => b.columns - a.columns).slice(0, 20).forEach((o, i) => say(`    tree ${i + 1}: ${num(o.columns)} lidar columns moved ${o.ft.toFixed(1)} ft: ${o.says}. Cells of it on the twin's plant ${num(o.plantBefore)} -> ${num(o.plantAfter)}, in its empty air ${num(o.airBefore)} -> ${num(o.airAfter)}; of its four sides ${o.sidesSeen} seen, ${o.better} nearer, ${o.worse} farther.`));
  const so = solidOutside(sides.built, roof, G, ev, use); out.solid = so;
  say(`  WALL THE WALKS ADDED OFF THE LIDAR'S ROOFS: ${num(so.added)} sq ft, ${num(so.inside)} within the twin's footprint and 6 in, ${num(so.outside)} PAST IT: ${num(so.air)} where the twin saw air, ${num(so.thing)} where it saw something, ${num(so.unseen)} not seen.${ev.meta.footSqft ? '' : ' (The twin has no footprint: all of it reads as past it.)'}`);

  /* THE LIGHT ON THE LAWN */
  const looked = new Map(); for (let f = 0; f < n; f++) if (use[f]) for (let l = 0; l < nz; l++) if (ev.verdict[f * nz + l]) looked.set(ev.zone[f], (looked.get(ev.zone[f]) || 0) + 1);
  const pts = []; let lawnAll = 0;
  for (let f = 0; f < n; f++) {
    if (roof[f] || (G.lawn && !G.lawn[f])) continue;
    lawnAll++;
    if (use[f] && (looked.get(ev.zone[f]) || 0) >= need) pts.push(f);
  }
  const step = Math.max(1, Math.ceil(pts.length / 12000)), at = pts.filter((_, i) => i % step === 0);
  const xy = new Float32Array(2 * at.length); at.forEach((f, i) => { xy[2 * i] = (f % G.w) + 0.5; xy[2 * i + 1] = ((f / G.w) | 0) + 0.5; });
  say(`  THE LIGHT ON THE LAWN${G.lawn ? '' : ' (NO LAWN IS TRACED: every cell off the roofs)'}: ${num(pts.length)} half-metre cells of ${num(lawnAll)} lie in zones the twin saw something of${step > 1 ? `, one in ${step} of them lit` : ''}. Light is the share of open ground's on a clear day; "put right" is the same model with what the twin can say corrected (${secs()}).`);
  out.lawn = { cells: pts.length, of: lawnAll, lit: at.length };
  /* the roofs left alone are the ones every model still has; a wall the twin confirms is lent by the model that has it */
  const stays = roof.map((v, f) => (v && Object.values(models).every((m) => m.arrays.kind[f] === 1 || m.arrays.kind[f] === 4) ? 1 : 0));
  const right_ = (m, more = {}) => lightOf(putRight(m, stays, G, ev, use, { models: [all, base, ...(models.change ? [models.change] : [])], ...more }), xy, origin);
  const L = {};
  if (at.length) for (const k of ['all', 'lidar', ...does]) {
    const m = models[k];
    L[k] = { as: lightOf(m, xy, origin), right: right_(m), sure: k === 'all' || k === 'lidar' ? right_(m, { sure: true }) : null };
    out.light ??= {};
    out.light[k] = DAYS.map(([name], d) => {
      const { as, right, sure } = L[k]; let big = 0; for (let i = 0; i < at.length; i++) if (Math.abs(as[d][i] - right[d][i]) >= LIGHT_MOVES) big++;
      return { day: name, light: mean(as[d]), putRight: mean(right[d]), off: meanGap(as[d], right[d]), offSure: sure ? meanGap(as[d], sure[d]) : null, cellsOff: big / at.length };
    });
    const nm = k === 'all' ? 'the fused model' : k === 'lidar' ? 'the lidar alone' : k === 'change' ? 'the record it is to replace' : `without ${WHAT[k]}`;
    say(`    ${nm}: ${out.light[k].map((o) => `${o.day} ${p100(o.light)}% (put right ${p100(o.putRight)}%), a cell off by ${p100(o.off)}${o.offSure != null ? ` (sure cells only ${p100(o.offSure)})` : ''}, ${p100(o.cellsOff)}% of the lawn off by 3 or more`).join('; ')}.`);
  }
  /* what each source is worth on the lawn: the cells it moves, and which way. Where the twin did not see, "put right" keeps
     what each model has, so a cell counts as nearer or farther only when both models' own corrections say so. */
  out.worth = {};
  if (at.length) for (const [k, wo, wi] of [['lidar', 'lidar', 'all'], ...does.map((q) => [q, ...pairs[q]])]) {
    L[wi] ??= { as: lightOf(models[wi], xy, origin), right: right_(models[wi]) };
    out.worth[k] = DAYS.map(([name], d) => {
      let moved = 0, nearer = 0, farther = 0;
      for (let i = 0; i < at.length; i++) {
        const a = L[wi].as[d][i], b = L[wo].as[d][i];
        if (Math.abs(a - b) < LIGHT_MOVES) continue;
        moved++;
        const s = [L[wi].right[d][i], L[wo].right[d][i]].map((t) => Math.abs(a - t) - Math.abs(b - t));
        if (s.every((v) => v < -1e-4)) nearer++; else if (s.every((v) => v > 1e-4)) farther++;
      }
      return { day: name, moved: moved / at.length, nearer: nearer / at.length, farther: farther / at.length };
    });
    say(`    ${k === 'lidar' ? 'THE WALKS IN ALL' : WHAT[k]}: ${out.worth[k].map((o) => `${o.day}: ${p100(o.moved)}% of the lawn moves by 3 or more, ${p100(o.nearer)}% nearer the twin's light, ${p100(o.farther)}% farther`).join('; ')}.${k === 'change' ? ' (5% nearer is the mark for shipping it.)' : ''}`);
  }
  if (out.light) {
    const a = out.light.all, b = out.light.lidar;
    say(`  IN SHORT: ${out.sources.boxes ? `of the plant the walks put where the lidar has none, the twin could see ${pct(out.sources.boxes.put.judged, out.sources.boxes.put.n)}, and ${pct(out.sources.boxes.put.wrong, out.sources.boxes.put.judged)} of that is false (20% or less is the mark), by how much it stops ${pct(out.sources.boxes.put.wrongBy, out.sources.boxes.put.wrongBy + out.sources.boxes.put.rightBy)}${out.sources.boxes.put.thin ? ' [THIN: cannot say]' : ''}; ` : ''}the fused model's light on a lawn cell is off by ${a.map((o) => `${p100(o.off)} (${o.day})`).join(' and ')}, the lidar alone's by ${b.map((o) => p100(o.off)).join(' and ')} (20% better is the mark). ${secs()}.`);
  }
  return out;
}

// ---------------------------------------------------------------------------------------------- from the buckets

async function gridFromBuckets(outDir, walk) {
  const { BUCKET, CORPUS_BUCKET, readObject, walkOk } = await import('./twin-r2.mjs');
  const { sql } = await import('./lidar-built.mjs');
  let meta = null;
  if (existsSync(join(walk, 'meta.json'))) meta = JSON.parse(readFileSync(join(walk, 'meta.json'), 'utf8'));
  else if (walkOk(walk)) { const b = await readObject(BUCKET, `twins/${walk}/meta.json`); meta = b ? JSON.parse(b.toString()) : null; }
  if (!meta?.map) throw new Error('the walk names no map');
  const row = (await sql('SELECT user_id, lng, lat, payload FROM maps WHERE key = ? LIMIT 1', [meta.map]))[0];
  if (!row || !Number.isFinite(row.lng) || !Number.isFinite(row.lat)) throw new Error('the walk\'s map is not a signed-in map');
  const prefix = `models/user/${row.user_id}/${createHash('sha256').update(meta.map).digest('hex')}/shade`;
  const fromBucket = async (u) => {
    const part = /[?&]part=(\d+)/.exec(u)?.[1], b = await readObject(CORPUS_BUCKET, part ? `${prefix}.${part}.bin` : `${prefix}.bin`);
    return b ? { ok: true, status: 200, arrayBuffer: async () => b.buffer.slice(b.byteOffset, b.byteOffset + b.byteLength) } : { ok: false, status: 404 };
  };
  const lidar = await loadModel(fromBucket, 'model');
  if (!lidar?.arrays?.mu || !lidar.arrays.ground) throw new Error('the map has no lidar model: open it in the shade map once');
  let shapes = [], saved = null; try { saved = JSON.parse(row.payload); shapes = saved?.shapes || []; } catch { shapes = []; }
  /* the lidar's points the twin is laid on the map by (skyline-prep.mjs) are measured from the point in the saved map itself */
  if (Number.isFinite(saved?.lng) && Number.isFinite(saved?.lat)) {
    const d = Math.hypot(...mercToLocal([row.lng, row.lat], toMerc([saved.lng, saved.lat])));
    if (d > 0.02) say(`  MIND: the map's point as saved and as its row has it lie ${d.toFixed(2)} m apart: what was measured from the one is off by that on the other.`);
  }
  const lawn = lawnMask(shapes, FUSE.fusedGrid(lidar.meta));
  const rec = (await readObject(BUCKET, `plants/${meta.map}-record.json`)) || (await readObject(BUCKET, `plants/${meta.map}.json`));
  const j = await writeGrid(outDir, lidar, [row.lng, row.lat], lawn, rec ? JSON.parse(rec.toString()) : null);
  const m2 = lawn ? lawn.reduce((a, v) => a + v, 0) * 0.25 : 0;
  say(`THE FUSED GRID: ${j.w} x ${j.h} half-metre cells, ${j.nz} layers of ${j.dz} m; the lidar model of ${String(lidar.meta.at || '').slice(0, 10) || 'an unknown day'}, ${lidar.arrays.muOn ? 'with' : 'WITHOUT'} its summer copy; the traced lawn ${lawn ? `${num(m2 * 10.764)} sq ft` : 'NONE'}; the plants record ${rec ? `${num(JSON.parse(rec.toString()).boxes?.length || 0)} boxes` : 'NONE KEPT'}.`);
}

// ---------------------------------------------------------------------------------------------- a made-up yard

/**
 * A made-up lot, 52 m by 44 (never square, or rows taken for columns would go unseen), with every answer known. `things` are the truth, boxes in the map's metres (heights over
 * the ground); the lidar and the walks' record are drawn from it WITH FAULTS PUT IN: the wood's near edge 1 m too far out
 * on its west half; a tree 2 m off (the walk moves it right); another the walk drags a metre wrong; a shrub the lidar
 * lacks (added rightly); one that is not there at all; a wall drawn 4 ft past the roof; a hedge that is gone.
 */
export function madeYard() {
  const origin = [-1, 41], W = 52, H = 44, lat = origin[1], cell = 1 / mercScale(lat), [ox, oy] = toMerc(origin), nz = 14, dz = 1, z0 = 99, cm = 0.3048;
  const zg = 99.6;                                   // level ground, so that the heights are plain to check
  const things = [
    { kind: 'plant', name: 'wood, west half', e: [-20, 0], n: [-20, -9], z: [3, 12] }, { kind: 'plant', name: 'wood, east half', e: [0, 20], n: [-20, -8], z: [3, 12] },
    { kind: 'plant', name: 'tree the walk puts right', e: [10, 16], n: [2, 8], z: [3, 9] }, { kind: 'plant', name: 'tree the walk drags off', e: [-16, -10], n: [4, 10], z: [3, 9] },
    { kind: 'plant', name: 'shrub the lidar lacks', e: [0, 2], n: [0, 2], z: [0, 2.4] },
    { kind: 'wall', name: 'house', e: [-5.5, 3.5], n: [12.5, 19.5], z: [0, 5] },
  ];
  const ground = new Float32Array(W * H).fill(zg), kind = new Uint8Array(W * H), top = new Float32Array(W * H).fill(NaN), mu = new Float32Array(W * H * nz), muOn = new Float32Array(W * H * nz);
  const paint = ([e0, e1], [n0, n1], [a, b], k, m, mOn) => { for (let r = 0; r < H; r++) for (let c = 0; c < W; c++) { const e = c - W / 2 + 0.5, n = H / 2 - 0.5 - r; if (e < e0 || e > e1 || n < n0 || n > n1) continue; const q = r * W + c; kind[q] = k; top[q] = b; for (let l = 0; l < nz; l++) { const z = z0 + (l + 0.5) * dz - zg; if (z > a && z < b) { mu[q * nz + l] = m; muOn[q * nz + l] = mOn; } } } };
  paint([-20, 20], [-20, -8], [3, 12], 2, 0.25, 0.8); paint([8, 14], [2, 8], [3, 9], 2, 0.25, 0.8); paint([-16, -10], [4, 10], [3, 9], 2, 0.25, 0.8);
  paint([-20, -14], [-4, -2], [0, 2], 2, 1, 1); paint([-6, 4], [12, 20], [0, 5], 1, SOLID_MU, SOLID_MU);
  const lidar = { meta: { v: 1, tool: 'shade', at: '2026-01-01T00:00:00Z', grid: { w: W, h: H, x0: ox - (W / 2) * cell, y1: oy + (H / 2) * cell, cell, cellY: cell, lat }, layers: { z0, dz, nz }, fences: [] }, arrays: { ground, kind, top, mu, muOn } };
  const boxes = [], put = ([e0, e1], [n0, n1], lo, hi) => { for (let i = Math.ceil(e0 / cm - 1e-6); (i + 1) * cm <= e1 + 1e-6; i++) for (let j = Math.ceil(n0 / cm - 1e-6); (j + 1) * cm <= n1 + 1e-6; j++) boxes.push([i, j, lo, hi]); };
  put([10, 16], [2, 8], 30, 90);                     // the tree where it truly is
  put([-16, -10], [3, 7], 30, 90);                   // a tree's near side, drawn a metre too near
  put([0, 2], [0, 2], 9, 24);                        // the shrub
  put([4, 6], [-4, -2], 9, 27);                      // the shrub that is not there
  put([20.5, 22.5], [16, 18], 9, 27);                // and another, in the lock box (the yard's test puts it there)
  const pack = (a) => deflateSync(Buffer.from(a.buffer, a.byteOffset, a.byteLength)).toString('base64');
  const sq = (cellM) => { const i0 = Math.floor(-24 / cellM), w = Math.ceil(24 / cellM) - i0; return { cellM, i0, j0: i0, w, h: w }; };
  const mids = (s, fn) => { for (let r = 0; r < s.h; r++) for (let c = 0; c < s.w; c++) fn(r * s.w + c, (s.i0 + c + 0.5) * s.cellM, (s.j0 + r + 0.5) * s.cellM); };
  const s2 = sq(0.6096), clearTo = new Uint8Array(s2.w * s2.h).fill(255), bands = new Uint8Array(2 * s2.w * s2.h).fill(255);
  mids(s2, (q, e, n) => { if (e > -21 && e < -13 && n > -5 && n < -1) clearTo[q] = 24; if (e > -20 && e < -10 && n > -9 && n < -7.5) { bands[2 * q] = 24; bands[2 * q + 1] = 60; } });
  const s1 = sq(cm), kinds = new Uint8Array(s1.w * s1.h), tops = new Uint8Array(s1.w * s1.h);
  mids(s1, (q, e, n) => { if (e > -5.5 && e < 3.5 && n > 10.8 && n < 19.5) { kinds[q] = 4; tops[q] = 28; } });
  const gb = new Uint16Array(s1.w * s1.h).fill(65535), trust = new Uint8Array(s1.w * s1.h);
  mids(s1, (q, e, n) => { if (e > 6 && e < 12 && n > -5 && n < -1) { gb[q] = 115; trust[q] = 3; } });      // 15 cm over the lidar's, as the truth is there
  const plants = { v: 1, cellM: cm, boxes, walk: '1796083200000', at: '2026-12-01T00:00:00Z', seen: { ...s2, capDm: 24, notSeen: 255, enc: 'zlib+base64', clearTo: pack(clearTo) }, clearHigh: { ...s2, unitDm: 1, notSeen: 255, enc: 'zlib+base64', bands: pack(bands) },
    structures: { ...s1, unitDm: 1, notSeen: 255, enc: 'zlib+base64', kinds: pack(kinds), tops: pack(tops) },
    cover: { ...s1, enc: 'zlib+base64', kinds: pack(new Uint8Array(s1.w * s1.h)), ground: pack(gb), groundNotSeen: 65535, groundTrust: pack(trust), groundFix: { v: 2, zeroM: zg - 1, believed: true } } };
  const lawn = new Uint8Array(4 * W * H); for (let r = 0; r < 2 * H; r++) for (let c = 0; c < 2 * W; c++) { const e = (c + 0.5) / 2 - W / 2, n = H / 2 - (r + 0.5) / 2; if (e > -10 && e < 10 && n > -8 && n < 5) lawn[r * 2 * W + c] = 1; }
  return { lidar, plants, origin, lawn, things, zg, raised: { e: [6, 12], n: [-5, -1], by: 0.15 } };
}

/** The evidence a perfect twin would give of the made-up yard, but for a strip in the north-east it never saw and the lock box. */
function madeEvidence(G, Y) {
  const { w, h, nz, z0, dz } = G, n = w * h;
  const ev = { meta: { footSqft: 1 }, verdict: new Uint8Array(n * nz), flip: new Uint8Array(n * nz), why: new Uint8Array(n * nz), fill: new Uint8Array(n * nz).fill(16), zone: new Uint16Array(n), fold: new Uint8Array(n), foot: new Uint8Array(n), ground: new Float32Array(n).fill(Y.zg), near: null };
  const inside = (t, e, nn, z) => e > t.e[0] && e < t.e[1] && nn > t.n[0] && nn < t.n[1] && Math.min(z + dz / 2, t.z[1]) - Math.max(z - dz / 2, t.z[0]) > 0.25;
  for (let r = 0; r < h; r++) for (let c = 0; c < w; c++) {
    const f = r * w + c, e = (c + 0.5) / 2 - w / 4, nn = h / 4 - (r + 0.5) / 2;
    ev.zone[f] = (Math.floor(e / 8) + 10) * 32 + Math.floor(nn / 8) + 10;
    ev.fold[f] = e > 16 && nn > 8 ? LOCK_FOLD : 0;
    if (e > -5.65 && e < 3.65 && nn > 12.35 && nn < 19.65) ev.foot[f] = 100;
    if (e > Y.raised.e[0] && e < Y.raised.e[1] && nn > Y.raised.n[0] && nn < Y.raised.n[1]) ev.ground[f] += Y.raised.by;
    for (let l = 0; l < nz; l++) {
      const z = z0 + (l + 0.5) * dz - Y.zg, t = z > 0.5 ? Y.things.find((q) => inside(q, e, nn, z)) : null;
      ev.verdict[f * nz + l] = z < 0.5 ? NOT_SEEN : t ? (t.kind === 'wall' ? BUILT : PLANT) : EMPTY;
    }
  }
  return ev;
}

/** An open lawn with a shed the lidar lacks (the walks add it on whole square feet, so up to 6 in out) and a lidar roof that is not there
 *  (the walks say "not built"): both must be to the walks' credit, cell by cell and in the light. */
async function shedTest(assert) {
  const W = 34, H = 26, nz = 8, cell = 1 / mercScale(41), [ox, oy] = toMerc([-1, 41]), n = W * H, cm = 0.3048, z0 = 99.5, dir = mkdtempSync(join(tmpdir(), 'shed-'));
  const lidar = { meta: { v: 1, at: 'x', grid: { w: W, h: H, x0: ox - (W / 2) * cell, y1: oy + (H / 2) * cell, cell, cellY: cell, lat: 41 }, layers: { z0, dz: 1, nz }, fences: [] }, arrays: { ground: new Float32Array(n).fill(100), kind: new Uint8Array(n), top: new Float32Array(n).fill(NaN), mu: new Float32Array(n * nz), muOn: new Float32Array(n * nz) } };
  for (let k = 0; k < n; k++) { const e = (k % W) - W / 2 + 0.5, nn = H / 2 - 0.5 - ((k / W) | 0); if (e > 8 && e < 12 && nn > -4 && nn < 0) { lidar.arrays.kind[k] = 1; for (let l = 0; l < 4; l++) lidar.arrays.mu[k * nz + l] = lidar.arrays.muOn[k * nz + l] = SOLID_MU; } }
  const w = 112, h = 86, i0 = -56, j0 = -43, kinds = new Uint8Array(w * h), tops = new Uint8Array(w * h), pack = (a) => deflateSync(Buffer.from(a)).toString('base64');
  for (let q = 0; q < w * h; q++) { const e = (i0 + (q % w) + 0.5) * cm, nn = (j0 + ((q / w) | 0) + 0.5) * cm; if (e > -8 && e < -4 && nn > -2 && nn < 1) { kinds[q] = 4; tops[q] = 25; } if (e > 7.8 && e < 12.2 && nn > -4.2 && nn < 0.2) kinds[q] = 6; }
  const plants = { v: 1, cellM: cm, boxes: [[50, 38, 5, 9]], walk: '1796083200000', structures: { cellM: cm, i0, j0, w, h, unitDm: 1, notSeen: 255, enc: 'zlib+base64', kinds: pack(kinds), tops: pack(tops) } };
  await writeGrid(dir, lidar, [-1, 41], new Uint8Array(4 * n).fill(1), plants);
  const G = await readGrid(dir), m = 4 * n, ev = { meta: { footSqft: 1 }, verdict: new Uint8Array(m * nz).fill(EMPTY), flip: new Uint8Array(m * nz), why: new Uint8Array(m * nz), fill: new Uint8Array(m * nz), zone: new Uint16Array(m), fold: new Uint8Array(m), foot: new Uint8Array(m), ground: new Float32Array(m).fill(100), near: null };
  for (let f = 0; f < m; f++) {
    const e = ((f % G.w) + 0.5) / 2 - W / 2, nn = H / 2 - (((f / G.w) | 0) + 0.5) / 2, over = (x, a, b) => Math.max(0, Math.min(x + 0.25, b) - Math.max(x - 0.25, a)) / 0.5;
    ev.zone[f] = Math.floor(e / 8 + 9) * 20 + Math.floor(nn / 8 + 9); ev.foot[f] = Math.round(100 * over(e, -8.15, -3.85) * over(nn, -2.15, 1.15)); ev.verdict[f * nz] = NOT_SEEN;
    if (e > -8 && e < -4 && nn > -2 && nn < 1) ev.verdict.fill(BUILT, f * nz + 1, f * nz + 3);
  }
  const log = console.log; let o; console.log = () => {}; try { o = await score({ G, ev, plants, only: ['structures'] }); } finally { console.log = log; rmSync(dir, { recursive: true }); }
  const c = o.sources.structures;
  assert.ok(c.put.right > 90 && c.put.wrong === 0 && c.thinner.right > 150 && c.thinner.wrong === 0, `a shed rightly added: ${JSON.stringify([c.put, c.thinner])}`);
  assert.ok(o.solid.outside < 0.1 * o.solid.added, `a wall drawn on whole square feet is no bulge: ${JSON.stringify(o.solid)}`);
  for (const q of [0, 1]) {
    assert.ok(o.worth.structures[q].nearer > 0.04 && o.worth.structures[q].farther < 0.3 * o.worth.structures[q].nearer, `what a true shed is worth on the lawn: ${JSON.stringify(o.worth.structures[q])}`);
    assert.ok(o.light.lidar[q].off > 1.5 * o.light.all[q].off, `the lidar alone, without the shed and with the roof that is none: ${o.light.lidar[q].off}, fused ${o.light.all[q].off}`);
  }
}

async function writeYard(dir) {
  const Y = madeYard();
  await writeGrid(dir, Y.lidar, Y.origin, Y.lawn, Y.plants);
  writeFileSync(join(dir, 'yard-truth.json'), JSON.stringify({ things: Y.things, zg: Y.zg, raised: Y.raised }));
  return Y;
}

async function selftest() {
  const { strict: assert } = await import('node:assert');
  const dir = mkdtempSync(join(tmpdir(), 'yard-')), Y = await writeYard(dir), G = await readGrid(dir);
  /* the grid's metres: the middle of the first cell of a lot of 52 x 44 m round the point */
  const east = readF32(join(dir, 'grid-east.f32')), north = readF32(join(dir, 'grid-north.f32'));
  assert.ok(Math.abs(east[0] + 25.75) < 2e-3 && Math.abs(north[0] - 21.75) < 2e-3 && Math.abs(north.at(-1) + 21.75) < 2e-3, `the grid's corners: ${east[0]}, ${north[0]}`);
  const ev = madeEvidence(G, Y), log = console.log, lines = [];
  console.log = (s) => lines.push(s);
  let A, B, C, D;
  try {
    A = await score({ G, ev, plants: Y.plants });
    B = await score({ G, ev, plants: Y.plants, only: ['boxes'], lockbox: true });
    C = await score({ G, ev: { ...ev, verdict: new Uint8Array(ev.verdict.length) }, plants: Y.plants, only: ['boxes'], need: 0 });
    D = await score({ G, ev, plants: Y.plants, only: ['moves'], set: { SHIFT_GAIN: 99 } });
  } finally { console.log = log; }
  for (const s of lines) assert.ok(s.length < 900, 'a line too long for the log');
  const Sx = A.sources, near = (a, b, tol, what) => assert.ok(Math.abs(a - b) <= tol, `${what}: ${a}, wanted ${b} within ${tol}`);
  /* the false shrub: 2 m x 2 m less its rims (4 x 4 cells) and 3 layers, every cell of it false; the lock box's own not counted */
  const falseShrub = 16 * 2;
  assert.ok(Sx.boxes.put.wrong >= falseShrub, `the shrub that is not there: ${Sx.boxes.put.wrong} false cells`);
  assert.ok(B.sources.boxes.put.wrong >= Sx.boxes.put.wrong + falseShrub, 'the lock box, opened, holds the second false shrub');
  assert.ok(Sx.boxes.put.right >= falseShrub, `the shrub the lidar lacks: ${Sx.boxes.put.right} right`);
  /* the air seen open from the ground empties the hedge that is gone, all of it rightly */
  assert.ok(Sx.seen.taken.right >= 12 * 4 && Sx.seen.taken.wrong === 0, `the hedge that is gone: ${Sx.seen.taken.right} right, ${Sx.seen.taken.wrong} false`);
  assert.ok(Sx.clearHigh.taken.right > 0 && Sx.clearHigh.taken.wrong === 0, `the wood's false rim: ${Sx.clearHigh.taken.right}, ${Sx.clearHigh.taken.wrong}`);
  assert.deepEqual(A.idle, ['seenHigh'], 'a source that is not in the record changes nothing');
  /* the prize: the wood 1 m too far out over 20 m, 9 layers (2 cells x 40 x 9 = 720), the hedge (12 x 4 x 2 = 96), the first tree's west 2 m (12 x 4 x 6 = 288) */
  near(A.prize.cells, 1104, 100, 'the prize');
  assert.ok(A.prize.trimmed > 96 && A.prize.trimmed < A.prize.cells, 'part of the prize is taken');
  /* the moves: one right, one wrong */
  assert.deepEqual(A.moves.map((m) => m.says).sort(), ['AGAINST', 'BACKED'], `the moves: ${JSON.stringify(A.moves)}`);
  near(A.moves.find((m) => m.says === 'BACKED').ft, 6.56, 0.1, 'the move of 2 m'); near(A.moves.find((m) => m.says === 'AGAINST').ft, 3.28, 0.1, 'the move of a metre');
  assert.equal(D.fused.moved, 0, 'the trial of a number reaches the fusing');
  /* the wall: 9 m wide, from 4 ft past the roof (n 12) to the roof: 1.2 m of it, the squares' own rounding a foot */
  near(A.solid.outside, 9 * 1.2 * 10.764, 20, 'wall past the footprint, sq ft'); near(A.solid.air, A.solid.outside, 1, 'and all of it in air');
  /* the ground: raised where the truth is */
  { const g = A.ground.walked; assert.ok(g.nearer > 80 && g.farther === 0 && g.lidarIn[0] >= 5.8 && g.fusedIn[0] < 0.6 && A.ground.eased.farther > 100, `the ground: ${JSON.stringify(A.ground)}`); }
  /* the light: with nothing seen nothing is put right; with the truth, the fused model is off, and the false shrub costs light */
  for (const o of C.light.all) assert.ok(o.off === 0 && o.cellsOff === 0, 'an unseen yard has no light to put right');
  assert.equal(C.sources.boxes.put.judged, 0, 'and no cell is called false');
  for (const o of A.light.all) assert.ok(o.off > 0.002 && o.putRight > o.light, `the light: ${JSON.stringify(o)}`);
  /* and what is put right IS righter: against the light of the true yard, the wood, the trees and the shrub as they stand */
  {
    const F = FUSE, sides = await sidesOf(Y.plants, Y.origin, F.fusedGrid(G.lidar.meta)), all = fuseAs('all', G.lidar, Y.plants, Y.origin, sides, F, F), base = fuseAs('lidar', G.lidar, Y.plants, Y.origin, sides, F, F);
    const roof = Uint8Array.from(base.arrays.kind, (k) => (k === 1 || k === 4 ? 1 : 0)), use = new Uint8Array(roof.length).fill(1), t = { meta: all.meta, arrays: { ...all.arrays } };
    for (const [k, d] of [['mu', 0.25], ['muOn', 0.8]]) t.arrays[k] = Float32Array.from(all.arrays[k], (v, i) => { const f = (i / G.nz) | 0; if (roof[f]) return v; if (ev.verdict[i] !== PLANT) return 0; const e = ((f % G.w) + 0.5) / 2 - G.w / 4, nn = G.h / 4 - (((f / G.w) | 0) + 0.5) / 2; return e > 0 && e < 2 && nn > 0 && nn < 2 ? 2.3 : d; });
    const at = []; for (let f = 0; f < roof.length; f++) if (G.lawn[f] && f % 3 === 0) at.push((f % G.w) + 0.5, ((f / G.w) | 0) + 0.5);
    const xy = Float32Array.from(at), T = lightOf(t, xy, Y.origin), as = lightOf(all, xy, Y.origin), right = lightOf(putRight(all, roof, G, ev, use), xy, Y.origin);
    for (const d of [0, 1]) assert.ok(meanGap(right[d], T[d]) < 0.35 * meanGap(as[d], T[d]), `the light put right against the true yard's: ${meanGap(right[d], T[d])}, as fused ${meanGap(as[d], T[d])}`);
  }
  /* a hole in a crown with plant on three sides is an opening, neither right nor wrong; one at its edge is air */
  {
    const v = new Uint8Array(ev.verdict.length), i = (c, r) => (r * G.w + c) * G.nz + 5, o = [[50, 48], [47, 48], [49, 46]];
    for (const [c, r] of o) v[i(c, r)] = PLANT;
    v[i(49, 48)] = EMPTY; v[i(52, 48)] = EMPTY;
    const q = openings({ ...ev, verdict: v }, G);
    assert.ok(q.gaps === 1 && q.ev.verdict[i(49, 48)] === NOT_SEEN && q.ev.verdict[i(52, 48)] === EMPTY && v[i(49, 48)] === EMPTY, 'the openings in a crown');
  }
  /* the same yard with a perfect record: nothing false put in, nothing "against"; and it is the better one, beside the record it replaces */
  const P = { ...Y.plants, boxes: Y.plants.boxes.filter(([i, j]) => { const e = i * 0.3048, n = j * 0.3048; return (e >= 9.8 && n > 1) || (e > -0.1 && e < 2 && n > -0.1); }).filter(([i]) => i * 0.3048 < 18), structures: null };
  const quiet = []; console.log = (s) => quiet.push(s);
  let E; try { E = await score({ G, ev, plants: P, against: Y.plants, only: ['boxes', 'moves'] }); } finally { console.log = log; }
  assert.ok(E.sources.boxes.put.wrong <= 0.05 * Math.max(1, E.sources.boxes.put.judged), `a faultless record: ${E.sources.boxes.put.wrong} of ${E.sources.boxes.put.judged} false`);
  assert.deepEqual(E.moves.map((m) => m.says), ['BACKED']);
  { const c = E.sources.change; assert.ok(c.taken.right > 4 * c.taken.wrong && c.taken.net().net > falseShrub && c.put.wrong === 0, `the better record against the other: ${JSON.stringify([c.put.right, c.put.wrong, c.taken.right, c.taken.wrong])}`); }
  for (const o of E.worth.change) assert.ok(o.nearer > 0.03 && o.farther < 0.01, `its light: ${JSON.stringify(o)}`);
  /* a run's own folder makes the same record as the one kept, and the same record against itself is no change */
  {
    const { structures, cover, ...rest } = Y.plants, run = join(dir, `m1-${Y.plants.walk}`);
    mkdirSync(run); delete rest.walk;
    writeFileSync(join(run, 'plants-map.json'), JSON.stringify(rest)); writeFileSync(join(run, 'structures.json'), JSON.stringify(structures)); writeFileSync(join(run, 'surfaces-map.json'), JSON.stringify(cover));
    let Q; console.log = () => {}; try { Q = await score({ G, ev, plants: readPlants(run), against: Y.plants, only: ['seenHigh'] }); } finally { console.log = log; }
    assert.deepEqual(Q.idle, ['change', 'seenHigh'], 'a run\'s folder is not read as the record kept from it');
  }
  await shedTest(assert);
  assert.ok(JSON.stringify(A).length < 3e6);
  rmSync(dir, { recursive: true });
  if (process.argv.includes('--show')) for (const s of lines.slice(0, 60)) console.log(s);
  console.log('tune-score: ok');
}

async function main() {
  const [cmd, ...rest] = process.argv.slice(2);
  const opt = (name) => { const i = rest.indexOf(name); if (i < 0) return null; const v = rest[i + 1]; rest.splice(i, 2); return v; };
  const flag = (name) => { const i = rest.indexOf(name); if (i < 0) return false; rest.splice(i, 1); return true; };
  if (cmd === '--selftest') return selftest();
  if (cmd === 'yard') { await writeYard(rest[0]); return; }
  if (cmd === 'grid') { if (rest.length < 2) throw new Error('grid <out dir> <walk folder or id>'); return gridFromBuckets(rest[0], rest[1]); }
  if (cmd === 'score') {
    const only = opt('--only'), set = opt('--set'), need = opt('--need'), against = opt('--against'), lockbox = flag('--lockbox');
    const [gd, ed, pl, outFile] = rest;
    if (rest.length !== 4 || rest.some((x) => x.startsWith('--'))) throw new Error('score <grid dir> <evidence dir> <plants record or run folder> <out json>');
    const list = only ? only.split(',').filter(Boolean) : null;
    const odd = (list || []).filter((k) => !SOURCES.includes(k));
    if (odd.length) throw new Error(`--only: ${SOURCES.join(', ')}`);
    const G = await readGrid(gd), ev = readEvidence(ed, G);
    const out = await score({ G, ev, plants: readPlants(pl), against: against ? readPlants(against) : null, only: list, lockbox, set: set ? Object.fromEntries(set.split(',').map((x) => x.split('='))) : null, ...(need ? { need: Number(need) } : {}) });
    writeFileSync(outFile, JSON.stringify(out));
    return;
  }
  throw new Error('tune-score: grid | score | --selftest');
}
if (process.argv[1] && process.argv[1].endsWith('tune-score.mjs')) main().catch((e) => {
  // a parser's own words quote the file it failed on, and these files name a place
  console.log(`The scorecard: ${e instanceof SyntaxError ? 'a file that should be json is not' : String(e?.stack || e).slice(0, 700)}`);
  process.exit(1);
});
