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
 *        [--only boxes,moves,...] [--lockbox | --lockbox-only] [--set SHIFT_GAIN=1.5,...] [--against <plants record json, or a run's folder>] [--need 20] [--draws 8] [--roofs own|out]
 *       the fusing run as the lidar alone, as everything, and as everything less ONE source at a time. What a source DOES
 *       is the difference between the last two: each half-metre cell it changed is right, false, or not seen by the twin.
 *       Then the light those changes make on the lawn, against the same model with what the twin can say put right.
 *       A run's folder holds a fresh plants-map.json, structures.json and surfaces-map.json, so a changed pipeline is
 *       scored without publishing it. --set changes a number of fuse.js in a copy, for a trial of a rule. --against: the
 *       record this one is to replace, fused as shipped: what the change does, cell by cell and on the lawn, and which of
 *       the two is the better, by the cells one has and the other has not. --draws: truths drawn for the light both ways
 *       (0: none; each costs a lighting of the lawn or two). The last lines, at most eight, are THE CARD.
 *       --roofs out (own, as ever, without it; 2026-12-25, docs/LIDAR-GATES.md B1): the columns the lidar calls a roof or a structure scored too, IN A TABLE OF THEIR OWN: everywhere
 *       above they are left alone, so a rule that opens a porch or drops a roof that is none showed as nothing. No other line changes by it. Two words of --set are not numbers of
 *       fuse.js but the scorecard's own, so that whatever hands --set on can ask for them: roofs=1 is --roofs out, and itself=1 sets the record beside ITSELF, fused as shipped:
 *       what a changed number of fuse.js does and nothing else (--set itself=1,roofs=1,air_under_roof=1).
 *   node scan/tools/tune-score.mjs light <grid dir> <plants record json, or a run's folder> <out dir> [--sky <u8>] [--set NAME=number,..]
 *       the fused model's cells and the lidar's alone AS THE LIGHT ABOVE READS THEM (writeLight), for tune_gap.py, which
 *       holds them against how much sky the pictures show through the trees. Scores nothing.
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
 * WHAT THE TWIN CAN SEE IS TAKEN OUT (2026-12-23, TWIN-TUNING.md 6.9). It has a word for standing plant several times more
 * often than for empty air, so "false" among the cells it saw is bent: a wrong plant is hardly ever caught, a right
 * emptying hardly ever confirmed. Beside every share as seen stands one corrected for how often it can say each thing
 * (howOften, corrected), with bounds, and "cannot say" where it tells either of fewer than 2 in 100. The corrected share is
 * of the cells WHERE IT CAN TELL, no others: the rest is bounded, all right to all false. Air is told less often beside a thing
 * than in the open, and each empty cell is weighed by its own surroundings (besideOf). THE LIGHT "PUT RIGHT" IS BENT THE SAME WAY:
 * on lots whose true light is known it made the walks' gain over the lidar half as much again to nearly three times what it was;
 * the light BOTH WAYS held it in its range 3 times in 5 and missed by a fifth of a point of light in the others (2026-12-23). Read that one.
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
import { dayLight, skyView, transmittance } from '../../public/shade/rays.js';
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
export const SOURCES = ['boxes', 'seen', 'seenHigh', 'clearHigh', 'structures', 'ground', 'sky', 'solved', 'moves'];
const WHAT = { change: 'THE CHANGE, against the record it is to replace', boxes: 'plant the walks saw (boxes; the trees left where the lidar has them)', seen: 'air open from the ground (seen)', seenHigh: 'air open over 8 ft (seenHigh)', clearHigh: 'air empty in any season (clearHigh)', structures: 'walls and decks (structures)', ground: 'the walks\' ground (cover)', sky: 'the air the photos see straight through to the sky (skyOpen)', solved: 'the plant as dense as the photos show it (solved)', moves: 'whole trees moved' };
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
 * When the lidar model has its returns (public/shade/model-out.js keptPoints), they are written beside the grid, an array a
 * file, for tune-lay.mjs; readGrid hands them back as `points` (null for a grid made without them).
 */
const POINTS = { ptX: ['i32', Int32Array], ptY: ['i32', Int32Array], ptZ: ['i32', Int32Array], ptI: ['u16', Uint16Array], ptCls: ['u8', Uint8Array], ptRet: ['u8', Uint8Array], ptKind: ['u8', Uint8Array] };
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
  const n_ = lidar.arrays.ptX?.length || 0, nPt = Object.keys(POINTS).every((k) => lidar.arrays[k]?.length === n_) ? n_ : 0;
  if (nPt) for (const [k, [ext]] of Object.entries(POINTS)) f32(dir, `grid-${k}.${ext}`, lidar.arrays[k]);
  const j = { v: 1, points: nPt, w: g.w, h: g.h, nz: lidar.meta.layers.nz, z0: lidar.meta.layers.z0, dz: lidar.meta.layers.dz, origin, lidarAt: lidar.meta.at || null, order: '(r * w + c) * nz + l; row 0 the north edge; east[c], north[r] metres of the map\'s point', lawn: !!lawn };
  writeFileSync(join(dir, 'grid.json'), JSON.stringify(j));
  return j;
}

export async function readGrid(dir) {
  const j = JSON.parse(readFileSync(join(dir, 'grid.json'), 'utf8'));
  const lidar = await unpackModel(readFileSync(join(dir, 'grid-model.bin')));
  const lawn = existsSync(join(dir, 'grid-lawn.u8')) ? readU8(join(dir, 'grid-lawn.u8')) : null;
  let points = null;
  if (j.points > 0 && Object.entries(POINTS).every(([k, [ext, T]]) => { const p = join(dir, `grid-${k}.${ext}`); return existsSync(p) && statSync(p).size === j.points * T.BYTES_PER_ELEMENT; })) points = Object.fromEntries(Object.entries(POINTS).map(([k, [ext, T]]) => { const b = readFileSync(join(dir, `grid-${k}.${ext}`)); return [k, new T(b.buffer.slice(b.byteOffset, b.byteOffset + b.byteLength))]; }));
  return { ...j, lidar, lawn, ground: readF32(join(dir, 'grid-ground.f32')), points };
}

/** What tune_evidence.py wrote, checked against the grid it is to be laid on. */
export function readEvidence(dir, G) {
  const j = JSON.parse(readFileSync(join(dir, 'evidence.json'), 'utf8')), n = G.w * G.h;
  if (j.w !== G.w || j.h !== G.h || j.nz !== G.nz || Math.abs(j.z0 - G.z0) > 1e-3 || Math.abs((j.dz ?? G.dz) - G.dz) > 1e-6) throw new Error('the evidence was made on another grid');
  const ev = { meta: j, verdict: readU8(join(dir, 'ev-verdict.u8')), flip: readU8(join(dir, 'ev-flip.u8')), why: readU8(join(dir, 'ev-why.u8')), fill: readU8(join(dir, 'ev-fill.u8')),
    zone: readU16(join(dir, 'ev-zone.u16')), fold: readU8(join(dir, 'ev-fold.u8')), foot: readU8(join(dir, 'ev-foot.u8')), ground: readF32(join(dir, 'ev-ground.f32')),
    near: existsSync(join(dir, 'ev-near.f32')) ? readF32(join(dir, 'ev-near.f32')) : null, most: existsSync(join(dir, 'ev-most.u8')) ? readU8(join(dir, 'ev-most.u8')) : null, built: existsSync(join(dir, 'ev-built.u8')) ? readU8(join(dir, 'ev-built.u8')) : null };
  if (ev.verdict.length !== n * G.nz || ev.flip.length !== n * G.nz || ev.fold.length !== n || ev.zone.length !== n) throw new Error('the evidence is not the size of the grid');
  return ev;
}

/* EMPTY, where the twin says how sure it is (ev-most: the most light a metre of the cell could still stop, percent), only
   denies a thing that stops more than that: a thinner one, a bare crown, is neither shown nor denied. So things are taken by
   how much light a metre of them stops, bare as the laser and the captures met them: over the evidence's own mark, over 20%,
   over 10%, over 3%; and each kind is denied, and its rate measured, where the air was seen that much clearer. -1: thinner. */
const edgesOf = (ev) => (ev.most ? [ev.meta?.mark ?? 1, 0.2, 0.1, 0.03].filter((e, i, a) => !i || e < a[0]) : [0]);
const thickOf = (edges, mu) => { const s = 1 - Math.exp(-mu); return edges.findIndex((e) => s > e); };
const denies = (ev, edges, i, t) => ev.verdict[i] === EMPTY && (!ev.most || (t >= 0 && ev.most[i] <= Math.ceil(100 * edges[t] - 1e-6)));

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
  const { doc, why } = withBuiltAndCover(rec.doc, get('structures.json'), coverOf(get('surfaces-map.json')), new Date().toISOString(), RECORD_MAX, get('solved.json'));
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
    sky: await one('skyOpen', plants.skyOpen, () => FUSE.skyFromPlants(plants.skyOpen, origin, grid)),
    solved: await one('solved', plants.solved, () => FUSE.solvedFromPlants(plants.solved, origin, grid)),
  };
}

const ARG = { seen: 'open', seenHigh: 'openHigh', clearHigh: 'openBare', structures: 'built', ground: 'walkGround', sky: 'sky', solved: 'solved' };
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

// ---------------------------------------------------------------------------------------------- what the twin can see, taken out

/* THE TWIN SAYS "SOMETHING STANDS HERE" FAR MORE EASILY THAN "THE AIR IS EMPTY HERE" (docs/TWIN-TUNING.md 6.9: under 30 ft
   EMPTY for 0-1% of cells, PLANT and BUILT for 4-10%), so among the cells it has a word for, the false plants and the right
   emptyings are too few by just that much. Both are put back by HOW OFTEN IT CAN SAY each, measured where the answer is not
   in question: open air no model at hand has anything in (with something within four metres at that height, as every changed
   cell has; a metre and more from anything known to stand, and nearer than that, apart: besideOf), and what every model holds
   as standing (and the walks drew too: they see from the same side as the captures did). By height and by how far the
   phones came. A height and distance where either is told of fewer than RATE_LEAST, or on too few cells or zones, is
   "cannot say", and its cells are in no corrected number; so are cells no look reached, and those against a wall, where
   the twin is silent by rule.
   What this rests on: that a changed cell is as easily seen as those others. Seen twice as well or half as well in both ways
   does no harm (only the two rates' ratio counts, and what they give must add up to the cells there are). */
const REACH_FT = [0, 13, 33, 1e9];
const reachName = (b) => (REACH_FT[b + 1] > 1e8 ? `over ${REACH_FT[b]} ft` : `${REACH_FT[b]}-${REACH_FT[b + 1]} ft`);
const NB = BANDS_FT.length - 1, NN = REACH_FT.length - 1, NS = NB * NN;
const SETS = ['air', 'air20', 'air10', 'air3', 'beside', 'beside20', 'beside10', 'beside3', 'plant', 'plantW', 'built', 'builtW'], AIR = 0, BESIDE = 4, PLANTS = 8, PLANTS_W = 9, BUILTS = 10, BUILTS_W = 11, NT = 4;   // the first eight: open air seen clear enough to deny a thing of each thickness (edgesOf)
export const RATE_LEAST = 0.02, RATE_CELLS = 100, RATE_ZONES = 5, RATE_SPREAD = 0.5, DRAWS = 300;
const FIT = 1.5;                                               // what the two rates give may be this many times too much or too little for the cells there
const OWN_SUM = 100;                                           // seen cells a stratum needs before it is made to add up by itself and not with the rest: with a few, chance alone would set its weight
const VIEWS = [0.5, 1.5], NV = VIEWS.length + 1;               // a zone the twin has a word for half as often as the rest, or half as often again, is kept with its like
const rng = (seed) => () => { seed = (seed + 0x6d2b79f5) | 0; let t = Math.imul(seed ^ (seed >>> 15), 1 | seed); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; };
const ranked = (v, q) => { const s = Float64Array.from(v).filter((x) => Number.isFinite(x)).sort(); return s.length ? s[Math.min(s.length - 1, Math.max(0, Math.round(q * (s.length - 1))))] : NaN; };

const tells = (o) => o.says && o.hi - o.lo < 0.8;             // bounds as wide as the question answer nothing
const DID = ['put', 'taken', 'denser', 'thinner'];           // what a change does to a cell
const NF = 9;                                                 // what is kept of a stratum: cells, seen standing, seen empty; the same by how much they stop; and of them beside something known to stand: cells, seen empty, and that by how much
const reachOf = (ev, f) => (ev.near && Number.isFinite(ev.near[f]) ? binOf(REACH_FT, ev.near[f] * FT) : ev.near ? NN - 1 : 0);

/** Could the twin have said anything of this cell: not where no look went, against a wall or the ground, or set aside. */
const sayable = (ev, i) => ev.verdict[i] !== NOT_SEEN || !(ev.why[i] === 1 || ev.why[i] === 5 || ev.why[i] === 6);

/** Cells by zone and stratum: how many, seen standing, seen empty, and each by how much it stops. `air`: the change says "air"
 *  (so what stands there is the false part). `dark`: the twin could not have said. */
export class Strata {
  constructor(air = false) { this.air = air; this.z = new Map(); this.dark = 0; this.darkBy = 0; this.darkIn = new Float64Array(NB); this.darkFar = new Float64Array(NN); this.n = 0; this.by = 0; }
  /** ref: PLANTS .. BUILTS_W, what kind of thing it is if it is there; s: band * NN + reach; how: right 1, false -1, not seen 0; t: how thick (thickOf);
   *  beside: is it within a metre of something known to stand (besideOf) */
  add(zone, ref, s, how, by, can, t = 0, beside = 0) {
    this.n++; this.by += by;
    if (!can) { this.dark++; this.darkBy += by; this.darkIn[(s / NN) | 0]++; this.darkFar[s % NN]++; return; }
    let a = this.z.get(zone); if (!a) this.z.set(zone, (a = new Float64Array(NT * 4 * NS * NF)));
    const j = ((t * 4 + ref - PLANTS) * NS + s) * NF;
    a[j]++; a[j + 3] += by; if (beside) a[j + 6]++;
    if (!how) return;
    const q = how > 0 !== this.air ? 1 : 2; a[j + q]++; a[j + 3 + q] += by;
    if (beside && q === 2) { a[j + 7]++; a[j + 8] += by; }
  }
}

/** Several Strata as one. */
export function together(list) {
  const o = new Strata(list.some((S) => S?.air));
  for (const S of list) { if (!S) continue; o.dark += S.dark; o.darkBy += S.darkBy; o.n += S.n; o.by += S.by; S.darkIn.forEach((v, b) => (o.darkIn[b] += v)); S.darkFar.forEach((v, b) => (o.darkFar[b] += v)); for (const [k, a] of S.z) { const q = o.z.get(k); if (q) for (let i = 0; i < a.length; i++) q[i] += a[i]; else o.z.set(k, Float64Array.from(a)); } }
  return o;
}

/** The cells a walk drew plant or wall in by itself, whatever the lidar has there: of each [plants record, its point, its sides]. */
export function witnessOf(records, G, grid, groundAt) {
  const out = new Uint8Array(G.w * G.h * G.nz);
  for (const [plants, origin, sides] of records) {
    const sh = FUSE.plantShare(plants, origin, grid, G, groundAt), b = sides?.built;
    for (let i = 0; i < out.length; i++) if (sh[i] > 0) out[i] = 1;
    if (b) for (let f = 0; f < G.w * G.h; f++) if (b.solid[f] > 0 && b.solidTop[f] > 0) for (let l = 0; l < G.nz; l++) { const up = G.z0 + (l + 0.5) * G.dz - G.ground[f]; if (up > 0 && up < b.solidTop[f] + G.dz / 2) out[f * G.nz + l] = 1; }
  }
  return out;
}

/** A mask grown by `r` cells each way on the level (a square), and by `up` layers. */
function grown(m, w, h, nz, r, up) {
  const a = new Uint8Array(m.length), b = new Uint8Array(m.length);
  for (let y = 0; y < h; y++) for (let l = 0; l < nz; l++) { let last = -1e9, ahead = 0; for (let x = 0; x < w; x++) { if (ahead < x) ahead = x; while (ahead < w && ahead <= x + r) { if (m[(y * w + ahead) * nz + l]) last = ahead; ahead++; } a[(y * w + x) * nz + l] = last >= x - r ? 1 : 0; } }
  for (let x = 0; x < w; x++) for (let l = 0; l < nz; l++) { let last = -1e9, ahead = 0; for (let y = 0; y < h; y++) { if (ahead < y) ahead = y; while (ahead < h && ahead <= y + r) { if (a[(ahead * w + x) * nz + l]) last = ahead; ahead++; } b[(y * w + x) * nz + l] = last >= y - r ? 1 : 0; } }
  if (!up) return b;
  for (let f = 0; f < w * h; f++) for (let l = 0; l < nz; l++) { let v = 0; for (let k = Math.max(0, l - up); k <= Math.min(nz - 1, l + up); k++) v |= b[f * nz + k]; a[f * nz + l] = v; }
  return a;
}

/**
 * WITHIN A METRE OF SOMETHING KNOWN TO STAND (every model holds it, or the twin saw it), or that itself. Air there is told far
 * less often than open air is, for the branches all about; and most false plant lies there, a thing drawn a little off itself.
 * So each cell seen empty is weighed by how often air is told in surroundings like its own (the check of 2026-12-23, a lot
 * looked at along lines of sight: 26% false, 18% said when all were weighed as open air). The lock box's own answers are not heard.
 */
export function besideOf(models, G, ev, use) {
  const { w, h, nz, dz } = G, m = new Uint8Array(w * h * nz).fill(1);
  for (const { arrays: { mu, muOn = mu } } of Object.values(models)) for (let i = 0; i < m.length; i++) if (m[i] && !(1 - Math.exp(-Math.max(mu[i], muOn[i]) * dz) >= NOTICED)) m[i] = 0;
  for (let f = 0; f < w * h; f++) if (use[f]) for (let l = 0; l < nz; l++) { const v = ev.verdict[f * nz + l]; if (v === PLANT || v === BUILT) m[f * nz + l] = 1; }
  return grown(m, w, h, nz, 2, 1);
}

/** How often one capture calls air what the other saw standing (tune_evidence.py's own trial of EMPTY), 0 where it was not tried on enough. */
const missed = (ev) => { const t = Object.values(ev.meta?.told?.tried || {}), n = t.reduce((a, q) => a + (q.stands || 0), 0); return n >= RATE_CELLS ? t.reduce((a, q) => a + (q.called_empty || 0), 0) / n : 0; };

/**
 * HOW OFTEN IT CAN SAY. models: every fused model at hand; witness: cells a walk drew something in itself. The zones are
 * drawn again and again (tune_common.sure's rule), the same draws for these rates and for every share they correct.
 */
export function howOften({ models, witness = null, roof, G, ev, use, draws = DRAWS, seed = 1 }) {
  const miss = missed(ev), { w, h, nz, z0, dz } = G, n = w * h, any = new Uint8Array(n * nz), least = new Uint8Array(n * nz).fill(2), edges = edgesOf(ev), thin = ev.most ? new Float32Array(n * nz).fill(1e9) : null;
  for (const m of Object.values(models)) {
    const A = m.arrays.mu, B = m.arrays.muOn || A;
    for (let i = 0; i < any.length; i++) { const v = Math.max(A[i], B[i]), q = v >= SOLID_MU * 0.5 ? 2 : 1 - Math.exp(-v * dz) >= NOTICED ? 1 : 0; if (v > 0) any[i] = 1; if (q < least[i]) least[i] = q; if (thin && A[i] < thin[i]) thin[i] = A[i]; }
  }
  const by = ev.beside || besideOf(models, G, ev, use), round = grown(any, w, h, nz, 8, 0), rows = new Map(), size = SETS.length * NS * 3;
  for (let f = 0; f < n; f++) {
    if (!use[f]) continue;
    const key = keyOf(ev, f), near = reachOf(ev, f);
    let a = rows.get(key); if (!a) rows.set(key, (a = new Float64Array(size)));
    for (let l = 0; l < nz; l++) {
      const i = f * nz + l;
      if (!sayable(ev, i)) continue;
      const up = z0 + (l + 0.5) * dz - G.ground[f]; if (!(up > 0)) continue;
      const v = any[i] && thin && ev.verdict[i] === EMPTY && !denies(ev, edges, i, thickOf(edges, thin[i])) ? NOT_SEEN : ev.verdict[i], s = binOf(BANDS_FT, up * FT) * NN + near;
      const count = (set) => { const j = (set * NS + s) * 3; a[j]++; if (v === PLANT || v === BUILT) a[j + 1]++; else if (v === EMPTY) a[j + 2]++; };
      if (!any[i]) { if (!roof[f] && round[i]) for (let t = 0; t < edges.length; t++) { const j = (((by[i] ? BESIDE : AIR) + t) * NS + s) * 3; a[j]++; if (denies(ev, edges, i, t)) a[j + 2]++; else if (v === PLANT || v === BUILT) a[j + 1]++; } }
      else if (least[i] === 2) { count(BUILTS); if (witness?.[i]) count(BUILTS_W); }
      else if (least[i] === 1 && !roof[f]) { count(PLANTS); if (witness?.[i]) count(PLANTS_W); }
    }
  }
  /* how well each ZONE was seen, by all it was told of there against what the same heights and distances are told of on the whole */
  const whole = new Float64Array(size); for (const a of rows.values()) for (let j = 0; j < size; j++) whole[j] += a[j];
  const view = new Map();
  for (const [k, a] of rows) { let told = 0, due = 0; for (const set of [AIR, PLANTS, BUILTS]) for (let s = 0; s < NS; s++) { const j = (set * NS + s) * 3; if (a[j]) { told += a[j + 1] + a[j + 2]; due += (a[j] * (whole[j + 1] + whole[j + 2])) / whole[j]; } } view.set(k, due > 0 ? VIEWS.filter((v) => told >= v * due).length : 1); }
  /* the draws: each zone's weight in each */
  const keys = [...rows.keys()], r = rng(seed), W = new Map(keys.map((k) => [k, new Float64Array(draws)])), list = [...W.values()];
  for (let d = 0; d < draws; d++) for (let i = 0; i < keys.length; i++) list[(r() * keys.length) | 0][d]++;
  const plain = new Float64Array(NV * size), T = Array.from({ length: draws }, () => new Float64Array(NV * size));
  for (const [k, a] of rows) {
    const wz = W.get(k), o = view.get(k) * size, at = []; for (let j = 0; j < size; j++) if (a[j]) at.push(j);
    for (const j of at) plain[o + j] += a[j];
    for (let d = 0; d < draws; d++) if (wz[d]) for (const j of at) T[d][o + j] += wz[d] * a[j];
  }
  const half = () => -Math.log(1 - r()) * Math.cos(2 * Math.PI * r()) ** 2, luck = Array.from({ length: draws }, () => ({ u: r(), v: r(), more: half(), less: half() }));   // half a lump unseen, in the middling draw
  /* `at`: strata, each view * NS + s */
  const sum = (v, set, at, q) => { let t = 0; for (const x of at) t += v[((((x / NS) | 0) * SETS.length + set) * NS + (x % NS)) * 3 + q]; return t; };
  /* THE RATE of a set at a height and distance, times how much better or worse its kind of zone was seen (each fitted with the
     other held, so that a height looked at from good zones only is not taken for a height seen well) */
  const fit = (t, set, base = null) => {
    const q = set < PLANTS ? 2 : 1, d = new Float64Array(NS), m = new Float64Array(NV).fill(1), at = (v, s) => ((v * SETS.length + set) * NS + s) * 3;
    for (let turn = 0; turn < 6; turn++) {
      for (let s = 0; s < NS; s++) { let k = 0, n = 0; for (let v = 0; v < NV; v++) { k += t[at(v, s) + q]; n += t[at(v, s)] * m[v]; } d[s] = n ? k / n : 0; }
      for (let v = 0; v < NV; v++) { let k = 0, n = 0; for (let s = 0; s < NS; s++) { k += t[at(v, s) + q]; n += t[at(v, s)] * d[s]; } m[v] = n ? k / n : base ? base.m[v] : 1; }
    }
    const wide = Float64Array.from({ length: NB }, (_, b) => { let k = 0, n = 0; for (let e = 0; e < NN; e++) for (let v = 0; v < NV; v++) { k += t[at(v, b * NN + e) + q]; n += t[at(v, b * NN + e)] * m[v]; } return n ? k / n : 0; });
    return { d, m, wide };
  };
  const made = new Map(), once = (key, fn) => { if (!made.has(key)) made.set(key, fn()); return made.get(key); };
  const fits = (set) => once(`f:${set}`, () => { const base = fit(plain, set); return { plain: base, draw: T.map((t) => fit(t, set, base)) }; });
  const some = SETS.map((_, set) => Array.from({ length: NV }, (__, v) => sum(plain, set, Array.from({ length: NS }, (___, s) => v * NS + s), 0) >= RATE_CELLS));   // is there enough of a set in that kind of zone at all
  const zonesAt = (set, ss) => { let t = 0; for (const a of rows.values()) if (ss.some((s) => a[(set * NS + s) * 3] > 0)) t++; return t; };
  /* one set at stratum s, if the cells it rests on are enough and agree with each other: `wide`, its height's at every distance */
  const rateAt = (set, s, wide = false, loose = false) => once(`r:${set}:${s}:${wide}:${loose}`, () => {
    const b = (s / NN) | 0, all = Array.from({ length: NV }, (_, v) => v);
    for (const ss of [wide ? Array.from({ length: NN }, (_, e) => b * NN + e) : [s]]) {
      const at = ss.flatMap((x) => all.map((v) => v * NS + x)), n = sum(plain, set, at, 0);
      if (n < RATE_CELLS || zonesAt(set, ss) < RATE_ZONES) continue;
      const of = (f) => (wide ? f.wide[b] : f.d[s]), rate = of(fits(set).plain), D = fits(set).draw.map(of), mid = mean(D), sd = Math.sqrt(mean(D.map((x) => (x - mid) ** 2)));
      if (rate > 0 && sd > RATE_SPREAD * rate && !loose) continue;
      /* `lump`: how many cells are told together, by how much more the zones differ than cells told one by one would */
      return { set, at, n, rate, D, lump: Math.max(1, (sd * sd * n) / Math.max(1e-9, rate * (1 - rate))) };
    }
    return null;
  });
  const choose = (sets, x, wide) => { for (const set of sets) { const r = some[set][(x / NS) | 0] ? rateAt(set, x % NS, wide) : null; if (r) return r; } return null; };
  const other = (t, A, q) => { const n = sum(t, A.set, A.at, 0); return n ? sum(t, A.set, A.at, q) / n : 0; };
  /* how often open air is told at x (its zone's kind * NS + s): { A: the cells it rests on, d0, e0 (called standing), good, D: d0 in each draw;
     db, Db: the same beside something known to stand, as far as that is known (its zones may disagree: that is in the draws), else d0;
     never under RATE_LEAST: where air is told more seldom than that, the twin's own mistakes weigh as much } */
  const airBy = (x, air, wide) => once(`air:${x}:${air}:${wide}`, () => {
    const A = choose([air], x, wide), v = (x / NS) | 0; if (!A) return { A, good: false };
    const at = (R, f, least) => [Math.min(1, Math.max(least, R.rate * f.plain.m[v])), R.D.map((r, d) => Math.min(1, Math.max(least, r * f.draw[d].m[v])))], [d0] = at(A, fits(air), 0), o = { A, d0, e0: other(plain, A, 1), good: d0 >= RATE_LEAST, D: at(A, fits(air), d0 / 4)[1] };
    const B = air < BESIDE ? rateAt(air + BESIDE, x % NS, false, true) || rateAt(air + BESIDE, x % NS, true, true) : null;
    [o.db, o.Db] = B ? at(B, fits(air + BESIDE), Math.max(d0 / 10, Math.min(d0, RATE_LEAST))) : [d0, o.D]; o.lump = B ? Math.max(A.lump, B.lump) : A.lump;
    return o;
  });
  const airAt = (x, air = AIR) => { const a = airBy(x, air, false); return a.A ? a : airBy(x, air, true); };
  /* both rates at a stratum, and both at the same reach: near air against standing things far and near would be no pair */
  const pair = (ref, x, air = AIR) => once(`${ref}:${x}:${air}`, () => {
    const v = (x / NS) | 0, sets = ref === PLANTS_W ? [PLANTS_W, PLANTS] : ref === BUILTS_W ? [BUILTS_W, BUILTS] : [ref];
    let a = airBy(x, air, false), B = choose(sets, x, false); if (!a.A || !B) { a = airBy(x, air, true); B = choose(sets, x, true); }
    const { A } = a, o = { A, B, d0: a.d0, db: a.db, lump: a.lump, e0: a.e0, good: false, why: 'few' };
    if (B) {
      o.e1 = other(plain, B, 2);
      /* what all hold as standing and the twin saw to be air is taken out of it, and as much again as it could not see */
      o.keep = Math.max(0.5, 1 - (o.d0 > 0 ? Math.min(1, o.e1 / o.d0) : 0)); o.d1 = Math.min(1, (B.rate * fits(B.set).plain.m[v]) / o.keep);
    }
    if (A && B) o.why = o.d0 < RATE_LEAST ? 'air' : o.d1 < RATE_LEAST ? 'standing' : '';
    o.good = !!(A && B && !o.why);
    /* in the draws, what the twin says against all the models is a part (any part, u and v) its own mistake; and it may call as much of
       what stands air as one capture did of what the other saw standing */
    if (o.good) o.draw = T.map((t, d) => {
      const { u, v: part } = luck[d], d0 = a.D[d], x1 = other(t, B, 2), keep = Math.max(0.5, 1 - Math.min(1, ((1 - u) * x1) / d0)), d1 = Math.min(1, Math.max(o.d1 / 4, (B.D[d] * fits(B.set).draw[d].m[v]) / keep));
      return { d0, db: a.Db[d], d1, e0: Math.min(part * other(t, A, 1), d1 / 2), e1: Math.min(u * Math.max(x1, miss), d0 / 2) };
    });
    return o;
  });
  return { draws, W, luck, view, plain, pair, airAt, rateAt, sum, zones: keys.length, byReach: !!ev.near, edges };
}

/**
 * THE CORRECTED SHARE FALSE of a Strata: cells seen standing and cells seen empty each divided by how often the twin can say it, height by
 * height and distance by distance, each stratum's two made to add up to the cells it has. `band`: that height alone;
 * `reach`: that distance alone; `air`: the open air to measure by (BESIDE: as if every empty cell lay within a metre of something; else each as it lies, besideOf).
 * In the bounds half a patch more, false and right, went unseen (Jeffreys' rule, by patches: "none seen false" is not "none is").
 * -> { p, lo, hi, pBy, loBy, hiBy (by how much they stop), n, can, seen, zones, addsUp, says, draw: p of each draw }
 */
export function corrected(S, H, { band = null, reach = null, air = AIR } = {}) {
  const strata = new Map(); let n = 0, zonesAt = 0; const zones = new Set();
  const mine = (s) => (band == null || ((s / NN) | 0) === band) && (reach == null || s % NN === reach);
  for (const [key, a] of S.z) {
    let here = 0;
    for (let t = 0; t < NT; t++) for (let ref = PLANTS; ref <= BUILTS_W; ref++) for (let s = 0; s < NS; s++) {
      const j = ((t * 4 + ref - PLANTS) * NS + s) * NF;
      if (!a[j] || !mine(s)) continue;
      n += a[j];
      const p = H.pair(ref, H.view.get(key) * NS + s, air + t); if (!p.good) continue;
      let g = strata.get(p); if (!g) strata.set(p, (g = []));
      g.push([H.W.get(key), ...a.subarray(j, j + NF)]);
      here += a[j]; if (a[j + 1] + a[j + 2]) zones.add(key);
    }
    if (here) zonesAt++;
  }
  const dark = band != null ? S.darkIn[band] : reach != null ? S.darkFar[reach] : S.dark;
  const o = { n: n + dark, can: 0, seen: 0, right: 0, wrong: 0, zones: zones.size, p: NaN, lo: NaN, hi: NaN, pBy: NaN, loBy: NaN, hiBy: NaN, addsUp: NaN, fits: true, alone: null, says: false };
  Object.defineProperties(o, { draw: { value: null, writable: true }, where: { value: zones } });       // not in the json
  for (const g of strata.values()) for (const q of g) { o.can += q[1]; o.right += q[2]; o.wrong += q[3]; }
  o.seen = o.right + o.wrong;
  if (!o.seen) return o;
  const each = o.can / Math.max(1, zonesAt), go = (d) => {
    let F = 0, R = 0, N = 0, Fb = 0, Rb = 0, By = 0; const parts = [];
    for (const [p, g] of strata) {
      const t = d < 0 ? { d0: p.d0, db: p.db, d1: p.d1, e0: 0, e1: 0 } : p.draw[d], x = new Float64Array(NF);
      for (const q of g) { const w = d < 0 ? 1 : q[0][d]; if (w) for (let i = 0; i < NF; i++) x[i] += w * q[i + 1]; }
      if (!x[0]) continue;
      /* how often air is told here: each empty cell by its own surroundings; where none was seen empty, as all the cells lie */
      const told = x[2] ? x[2] / ((x[2] - x[7]) / t.d0 + x[7] / t.db) : x[0] / ((x[0] - x[6]) / t.d0 + x[6] / t.db), airBy = x[2] ? (((x[5] - x[8]) / t.d0 + x[8] / t.db) * told) / x[2] : 0, e1 = Math.min(t.e1, told / 2);
      const det = t.d1 * told - e1 * t.e0, f = Math.max(0, (x[2] * t.d1 - x[1] * e1) / det), r = Math.max(0, (x[1] * told - x[2] * t.e0) / det);
      /* by how much they stop: the same cells, each kind at its own middling size */
      parts.push({ n: x[0], f, r, seen: x[1] + x[2], fb: f * airBy, rb: x[1] ? (r * x[4]) / x[1] : 0, by: x[3], k0: Math.min(p.lump, each) / (d < 0 ? 1 : told), k1: Math.min(p.B.lump, each) / p.d1 });
      N += x[0]; F += f; R += r; By += x[3];
    }
    if (!N) return null;
    const all = (F + R) / N, one = [Math.min(1, F / N), Math.max(0, 1 - R / N)]; F = R = 0; let k0 = 0, k1 = 0;
    for (const q of parts) { const k = (q.seen * ((q.f + q.r) / q.n) + OWN_SUM * all) / (q.seen + OWN_SUM) || 1; F += q.f / k; R += q.r / k; Fb += q.fb / k; Rb += q.rb / k; k0 += q.n * q.k0; k1 += q.n * q.k1; }
    if (d >= 0) { const { more, less } = H.luck[d], m = By / N, f = (more * k0) / N, r = (less * k1) / N; F += f; R += r; Fb += f * m; Rb += r * m; }
    return F + R > 0 ? [F / (F + R), Fb / (Fb + Rb), all, one] : null;
  };
  const at = go(-1); [o.p, o.pBy, o.addsUp, o.alone] = at;
  const D = Array.from({ length: H.draws }, (_, d) => go(d)); o.draw = D.map((q) => (q ? q[0] : NaN)); const B = D.map((q) => (q ? q[1] : NaN));
  o.lo = Math.min(o.p, ranked(o.draw, 0.025)); o.hi = Math.max(o.p, ranked(o.draw, 0.975)); o.loBy = Math.min(o.pBy, ranked(B, 0.025)); o.hiBy = Math.max(o.pBy, ranked(B, 0.975));
  /* THE RATES MAY NOT FIT these cells: what a walk drew and the twin saw is seen from the open side. If the two do not add up
     to the cells there, one of the rates alone may be off, and either reading must be in the bounds */
  o.fits = o.addsUp > 1 / FIT && o.addsUp < FIT;
  if (!o.fits) {
    const one = [0, 1].map((k) => D.filter(Boolean).map((q) => q[3][k])), lo = Math.min(...o.alone, ...one.map((v) => ranked(v, 0.025))), hi = Math.max(...o.alone, ...one.map((v) => ranked(v, 0.975)));
    o.lo = Math.min(o.lo, lo); o.hi = Math.max(o.hi, hi); o.loBy = Math.min(o.loBy, lo); o.hiBy = Math.max(o.hiBy, hi);
  }
  o.says = true;
  if (S.air) { o.alone = o.alone.map((v) => 1 - v); [o.right, o.wrong] = [o.wrong, o.right]; [o.p, o.lo, o.hi, o.pBy, o.loBy, o.hiBy] = [1 - o.p, 1 - o.hi, 1 - o.lo, 1 - o.pBy, 1 - o.hiBy, 1 - o.loBy]; o.draw = o.draw.map((v) => 1 - v); }
  return o;
}

/**
 * The share of what a MODEL holds that is air, by how often the twin tells open air: the empties it saw there over that rate.
 * ONLY `lo` MAY BE SAID, and as "at least": what is false of a crown is mostly gaps among its branches, where air is told less often than
 * anywhere it could be measured, beside a thing too (on lots looked at along lines of sight, 2026-12-23: 28 to 37% false, p 9 to 25%, lo 5 to 17%, never
 * over the truth but where the twin's empties were themselves wrong). What stands gives no rate: held cells are what that is measured on.
 * -> { p, lo, hi, n, can, seen, zones }
 */
export function heldFalse(S, H, { band = null } = {}) {
  const o = { n: S.n, can: 0, seen: 0, zones: 0, p: NaN, lo: NaN, hi: NaN, says: false }, parts = []; let held = 0;
  if (band != null) o.n = S.darkIn[band];
  for (const [key, a] of S.z) {
    let some = 0, here = 0;
    for (let t = 0; t < NT; t++) for (let s = 0; s < NS; s++) {
      if (band != null && ((s / NN) | 0) !== band) continue;
      const j = (t * 4 * NS + s) * NF, N = a[j], b = a[j + 2];                          // all it holds is kept as plant (holds)
      if (band != null) o.n += N;
      const q = N ? H.airAt(H.view.get(key) * NS + s, AIR + t) : null; if (!q?.good) continue;
      parts.push([H.W.get(key), N, b, q, a[j + 6], a[j + 7]]); o.can += N; o.seen += b; some += b; here += N;
    }
    if (some) o.zones++; if (here) held++;
  }
  if (!o.can) return o;
  const each = o.can / held, go = (d) => { let F = 0, N = 0, k = 0; for (const [w, n, b, q, nb, bb] of parts) { const x = d < 0 ? 1 : w[d], d0 = d < 0 ? q.d0 : q.D[d], db = d < 0 ? q.db : q.Db[d]; N += x * n; F += x * ((b - bb) / d0 + bb / db); k += x * ((n - nb) / d0 + nb / db) * Math.min(q.lump, each); } return N ? Math.min(1, (F + (d < 0 ? 0 : (H.luck[d].more * k) / N)) / N) : NaN; };
  o.p = go(-1); const D = Array.from({ length: H.draws }, (_, d) => go(d));
  o.lo = Math.min(o.p, ranked(D, 0.025)); o.hi = Math.max(o.p, ranked(D, 0.975)); o.says = true;
  return o;
}

/**
 * TWO RECORDS AGAINST EACH OTHER by the cells one has and the other has not: `mine` those only this one has, `theirs` those
 * only the other has (as `changes` from the other to this one calls them: put, and taken). This one is right on what really
 * stands of its own and on what does not of the other's.
 * -> { right (share of what differs this one is right on), lo, hi, n, can, seen, says: 'better' | 'worse' | 'not told apart' | 'cannot say' }
 */
export function weigh(mine, theirs, H) {
  const a = corrected(mine, H), b = corrected(theirs, H), on = [a, b].filter((q) => q.says), n = on.reduce((t, q) => t + q.can, 0);
  const o = { mine: a, theirs: b, n: a.n + b.n, can: n, seen: a.seen + b.seen, right: NaN, lo: NaN, hi: NaN, zones: new Set([...a.where, ...b.where]).size, says: 'cannot say' };
  if (!n) return o;
  const share = (p) => on.reduce((t, q, i) => t + (q.can / n) * (1 - p[i]), 0), D = Array.from({ length: H.draws }, (_, d) => share(on.map((q) => (Number.isFinite(q.draw[d]) ? q.draw[d] : q.p))));
  o.right = share(on.map((q) => q.p)); o.fits = on.every((q) => q.fits); const open = o.fits ? [] : [share(on.map((q) => q.lo)), share(on.map((q) => q.hi))];
  o.lo = Math.min(o.right, ranked(D, 0.025), ...open); o.hi = Math.max(o.right, ranked(D, 0.975), ...open);
  o.says = o.lo > 0.5 ? 'better' : o.hi < 0.5 ? 'worse' : 'not told apart';
  if (o.zones < 8 && o.says !== 'not told apart') o.says = 'cannot say';
  return o;
}

/**
 * What a source did: `b` (with it) against `a` (without it), cell by cell. Four things can happen to a cell: something put
 * where there was nothing, something taken away, made denser, made thinner. Putting and thickening say "something is
 * here"; taking and thinning say "air": each is right, false or not seen.
 * `solid`: the share of each square the walks' walls cover. A wall square no farther out than the twin's own footprint and 6
 * in is right though most of its cell is air: 4 in out is under what the twin can tell, and it is `solidOutside` that
 * measures how far walls stand out.
 * `solidWas`: the same of `a`'s walls, where `a` is another record: such a square taken away is false, as it was right put.
 * `witness`: the cells a walk drew something in itself (howOften).
 * -> { put, taken, denser, thinner: Tally; band, near: Tally by '<what>:<bin>'; otherKind; slivers: changes nobody would notice;
 *      strata: { put, .. : Strata }, cells: [cell, what, how, stratum, kind, 1 + how thick or 0 where nothing could be said, ...] of every change (neither is in the json) }
 */
export function changes(a, b, G, ev, use, solid = null, witness = null, solidWas = null) {
  const { nz, z0, dz } = G, A = a.arrays.mu, B = b.arrays.mu, n = G.w * G.h, A2 = a.arrays.muOn || A, B2 = b.arrays.muOn || B;
  const out = { put: new Tally(), taken: new Tally(), denser: new Tally(), thinner: new Tally(), band: tallies(), near: tallies(), otherKind: 0, slivers: 0 };
  const strata = Object.fromEntries(DID.map((k, q) => [k, new Strata(q % 2 === 1)])), cells = [], edges = edgesOf(ev);
  Object.defineProperty(out, 'strata', { value: strata }); Object.defineProperty(out, 'cells', { value: cells });
  for (let f = 0; f < n; f++) {
    if (!use[f]) continue;
    for (let l = 0; l < nz; l++) {
      const i = f * nz + l, x = A[i], y = B[i];
      if (x === y) continue;
      const by = Math.max(Math.abs(x - y), Math.abs(A2[i] - B2[i])) * dz, did = didTo(x, y, A2[i], B2[i], dz), what = DID[did];
      if (did === -2) out.slivers++;
      if (!what) continue;
      const most = Math.max(x, y), t = thickOf(edges, most), v = ev.verdict[i] === EMPTY && !denies(ev, edges, i, t) ? NOT_SEEN : ev.verdict[i], thing = v === PLANT || v === BUILT, says = what === 'put' || what === 'denser';
      const edge = what === 'put' && v === EMPTY && solid && b.arrays.walk[f] === 4 && ev.foot[f] > 0 && solid[f] <= ev.foot[f] / 100 + 0.02;
      const rim = what === 'taken' && v === EMPTY && solidWas && a.arrays.walk?.[f] === 4 && ev.foot[f] > 0 && solidWas[f] <= ev.foot[f] / 100 + 0.02;
      const how = v === NOT_SEEN ? 0 : rim ? -1 : edge || thing === says ? 1 : -1, sure = !ev.flip[i] && !edge && !rim;
      const band = binOf(BANDS_FT, (z0 + (l + 0.5) * dz - G.ground[f]) * FT), s = band * NN + reachOf(ev, f), ref = (most >= SOLID_MU * 0.5 ? BUILTS : PLANTS) + (witness?.[i] ? 1 : 0), can = !edge && !rim && t >= 0 && sayable(ev, i);
      out[what].add(keyOf(ev, f), how, sure, by); strata[what].add(keyOf(ev, f), ref, s, how, by, can, t, ev.beside ? ev.beside[i] : 0); cells.push(i, DID.indexOf(what), how, s, ref, can ? 1 + t : 0);
      /* right for the light, though not the kind of thing it was taken for (plant put where a wall stands) */
      if (what === 'put' && how > 0 && !edge && (v === BUILT) !== (y >= SOLID_MU * 0.5)) out.otherKind++;
      if (what === 'put' || what === 'taken') {
        out.band[`${what}:${band}`].add(keyOf(ev, f), how, sure, by);
        if (ev.near && Number.isFinite(ev.near[f])) out.near[`${what}:${binOf(NEAR_FT, ev.near[f] * FT)}`].add(keyOf(ev, f), how, sure, by);
      }
    }
  }
  return out;
}

/** A whole model against the twin: what it holds (roofs left out: the lidar's own), and what the twin saw that it lacks. */
export function holds(m, roof, G, ev, use) {
  const { nz, z0, dz } = G, mu = m.arrays.mu, has = new Tally(), found = new Tally(), band = tallies(), strata = new Strata(), edges = edgesOf(ev);
  for (let f = 0; f < G.w * G.h; f++) {
    if (!use[f] || roof[f]) continue;
    for (let l = 0; l < nz; l++) {
      const i = f * nz + l, full = mu[i] > 0, t = full ? thickOf(edges, mu[i]) : 0, v = full && ev.verdict[i] === EMPTY && !denies(ev, edges, i, t) ? NOT_SEEN : ev.verdict[i], thing = v === PLANT || v === BUILT;
      const b = binOf(BANDS_FT, (z0 + (l + 0.5) * dz - G.ground[f]) * FT);
      if (full) { const how = v === NOT_SEEN ? 0 : thing ? 1 : -1; has.add(keyOf(ev, f), how, !ev.flip[i], mu[i] * dz); band[`has:${b}`].add(keyOf(ev, f), how, !ev.flip[i], mu[i] * dz); strata.add(keyOf(ev, f), PLANTS, b * NN + reachOf(ev, f), how, mu[i] * dz, t >= 0 && sayable(ev, i), t, ev.beside ? ev.beside[i] : 0); }
      if (thing) { found.add(keyOf(ev, f), full ? 1 : -1, !ev.flip[i]); band[`found:${b}`].add(keyOf(ev, f), full ? 1 : -1, !ev.flip[i]); }
    }
  }
  return Object.defineProperty({ has, found, band }, 'strata', { value: strata });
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

const BUILT_SEEN = 9;                                           // percent of a cell in a wall, a deck or a roof piece the video SAW (tune_evidence.py BUILT_SHARE, a tenth, cut to a whole number)
/**
 * THE LIDAR'S ROOF COLUMNS BY THEMSELVES (--roofs out; docs/LIDAR-GATES.md B1). `holds`, the prize, the moves, the light put right and the shaving leave them alone, for the twin saw few
 * roofs. But it saw the air under eaves and in porches, and where a lidar roof is none. The same counts, on those columns only. LEFT OUT, not seen: what the twin has as built only because
 * it lies inside a building's walls (tune_evidence.py foot3: built by inference, nobody looked), or every solid cube of a lidar roof would be right by it.
 * -> { columns, left (cells so left out), models: { name: { has, found, band, solid: Tally of the cells that stop as much as a wall } }, changes, weigh, walls, sky, light }
 */
export function roofColumns({ models, shown = Object.keys(models), pairs, roof, G, ev, use, H = null, built = null, wasSolid = null, sky = null }) {
  const n = G.w * G.h, { nz } = G, on = use.map((u, f) => (u && roof[f] ? 1 : 0)), none = new Uint8Array(n), verdict = Uint8Array.from(ev.verdict), why = Uint8Array.from(ev.why);
  let left = 0, columns = 0;
  for (let f = 0; f < n; f++) if (on[f]) { columns++; if (ev.built) for (let l = 0; l < nz; l++) { const i = f * nz + l; if (verdict[i] === BUILT && ev.built[i] < BUILT_SEEN) { verdict[i] = NOT_SEEN; why[i] = 1; left++; } } }
  const e = { ...ev, verdict, why, beside: ev.beside }, o = { columns, left, models: {}, changes: {}, weigh: null, walls: null, sky: null }, edges = edgesOf(ev);
  Object.defineProperty(o, 'ev', { value: e });
  for (const k of shown) {
    const m = models[k], t = holds(m, none, G, e, on), solid = new Tally();
    for (let f = 0; f < n; f++) if (on[f]) for (let l = 0; l < nz; l++) { const i = f * nz + l; if (!(m.arrays.mu[i] >= SOLID_MU * 0.5)) continue; const v = verdict[i] === EMPTY && !denies(ev, edges, i, thickOf(edges, m.arrays.mu[i])) ? NOT_SEEN : verdict[i]; solid.add(keyOf(ev, f), v === NOT_SEEN ? 0 : v === EMPTY ? -1 : 1, !ev.flip[i], G.dz); }
    o.models[k] = { ...t, solid };
  }
  for (const [k, [a, b]] of Object.entries(pairs)) o.changes[k] = changes(models[a], models[b], G, e, on, k === 'structures' || k === 'change' ? built?.solid : null, null, k === 'change' ? wasSolid : null);
  if (H && o.changes.change) o.weigh = weigh(o.changes.change.strata.put, o.changes.change.strata.taken, H);
  if (built) o.walls = solidOutside(built, none, G, e, on);
  if (sky) { const t = (o.sky = { solid: 0, air: 0, built: 0, plant: 0, unseen: 0 }), m = models.all.arrays.mu; for (let f = 0; f < n; f++) if (on[f]) for (let l = 0; l < nz; l++) { const i = f * nz + l; if (!sky[i] || !(m[i] >= SOLID_MU * 0.5)) continue; t.solid++; t[['unseen', 'plant', 'built', 'air'][verdict[i]]]++; } }
  return o;
}

/** Those counts in words. */
function roofsSaid(o, { ev, H }) {
  const A = (0.5 * FT) ** 2, names = { all: 'the fused model', lidar: 'the lidar alone', change: 'the record it is to replace' };
  say(`  THE LIDAR'S ROOF COLUMNS BY THEMSELVES (--roofs out): ${num(o.columns * A)} sq ft that the lidar calls a roof or a structure, left alone in every line above but what each source changes. ${ev.built ? `${num(o.left)} of their cells the twin has as built only for lying inside a building's walls: nobody looked, NOT COUNTED.` : 'MIND: this evidence does not say which cells are built only for lying inside a building\'s walls, so they count as right.'}`);
  if (!o.columns) return;
  for (const [k, m] of Object.entries(o.models)) {
    say(`    ${names[k] || k}: ${m.has.line()}.`);
    say(`      as solid as a wall ${num(m.solid.n)}, of them seen ${num(m.solid.judged)}: ${num(m.solid.right)} where something stands, ${num(m.solid.wrong)} IN EMPTY AIR (${pct(m.solid.wrong, m.solid.judged)}, ${m.solid.wrongShare().zones} zones); of the ${num(m.found.n)} cells there the twin saw something in it has ${pct(m.found.right, m.found.n)}; by height, false of those seen / found: ${BANDS_FT.slice(0, -1).map((_, b) => `${bandName(b)} ${pct(m.band[`has:${b}`].wrong, m.band[`has:${b}`].judged)} / ${pct(m.band[`found:${b}`].right, m.band[`found:${b}`].n)}`).join('; ')}.`);
  }
  for (const [k, c] of Object.entries(o.changes)) {
    const all = DID.reduce((t, q) => t + c[q].n, 0); if (!all) continue;
    say(`    ${WHAT[k]}: on these columns ${num(all)} cells.`);
    for (const [q, w] of [['put', 'puts something where there was nothing'], ['taken', 'empties'], ['denser', 'makes denser'], ['thinner', 'makes thinner']]) if (c[q].n) {
      const by = BANDS_FT.slice(0, -1).map((_, b) => [b, c.band[`${q}:${b}`]]).filter(([, t]) => t.judged).map(([b, t]) => `${bandName(b)} ${num(t.wrong)} of ${num(t.judged)}`).join('; ');
      say(`      ${w}: ${c[q].line()}${by && (q === 'put' || q === 'taken') ? `; false of those seen by height ${by}` : ''}.`);
    }
    if (H && k === 'change') for (const q of ['put', 'taken']) if (c[q].n) say(`      ${q === 'put' ? 'put' : 'emptied'}, with what the twin can see taken out (how often it can say was asked off the roofs): ${trueSaid(corrected(c.strata[q], H), c.strata[q], H)}`);
  }
  if (o.weigh) say(`    CELL BY CELL ON THESE COLUMNS: ${o.weigh.says}${o.weigh.can ? `, right on ${among(o.weigh.right, o.weigh.lo, o.weigh.hi)} of the ${num(o.weigh.can)} of ${num(o.weigh.n)} that can be told (${o.weigh.zones} zones)` : ''}.`);
  if (o.walls?.added) say(`    Walls the walks drew on these columns: ${num(o.walls.added)} sq ft, ${num(o.walls.inside)} within the twin's footprint and 6 in, ${num(o.walls.outside)} past it: ${num(o.walls.air)} where the twin saw air, ${num(o.walls.thing)} where it saw something, ${num(o.walls.unseen)} not seen.`);
  if (o.sky) say(`    Solid cells of these columns the sky's file sees straight through (never shaved; the file itself may leave the lidar's roofs out): ${num(o.sky.solid)}: the twin has ${num(o.sky.air)} of them empty, ${num(o.sky.built + o.sky.plant)} with something in them, ${num(o.sky.unseen)} not seen.`);
  if (o.light) say(`    THE LIGHT ON THE LAWN with these columns put right too, a cell off by: ${Object.entries(o.light).map(([k, v]) => `${names[k] || k} ${v.map((d) => `${p100(d.off)} (${d.day}; ${p100(d.before)} above)`).join(', ')}`).join('; ')}.`);
}

/** The cells of wall and deck the walks put in air the twin saw empty, by what else the twin saw of that square (2026-12-23): too TALL (all it saw there is lower),
 *  UNDER something (an eave, a limb: the wall drawn down from it), BESIDE a wall of the next square (drawn too thick or a little off), or neither. */
export function wallsFalse(all, without, G, ev, use, built = null, base = null, kindOf = null) {
  const tall = [], o = { tall: [0, 0], under: [0, 0], beside: [0, 0], alone: [0, 0] }, { nz, z0, dz, w, h } = G;
  for (let f = 0; f < w * h; f++) {
    if (!use[f]) continue; const c = f % w, r = (f / w) | 0; let hi = -1, lo = nz;
    for (let l = 0; l < nz; l++) { const v = ev.verdict[f * nz + l]; if (v === PLANT || v === BUILT) { hi = Math.max(hi, l); lo = Math.min(lo, l); } }
    let cells = 0;
    for (let l = 0; l < nz; l++) {
      const i = f * nz + l; if (ev.verdict[i] !== EMPTY || !(all.arrays.mu[i] > 0) || without.arrays.mu[i] > 0) continue;
      const near = () => { for (let y = Math.max(0, r - 1); y <= Math.min(h - 1, r + 1); y++) for (let x = Math.max(0, c - 1); x <= Math.min(w - 1, c + 1); x++) for (let k = Math.max(0, l - 1); k <= Math.min(nz - 1, l + 1); k++) if ((y !== r || x !== c) && ev.verdict[(y * w + x) * nz + k] === BUILT) return true; return false; };
      const k = hi > l ? 'under' : hi >= 0 ? 'tall' : near() ? 'beside' : 'alone'; if (k === 'tall' || k === 'alone') cells++; o[k][(z0 + (l + 0.5) * dz - G.ground[f]) * FT >= 8 ? 1 : 0]++;
    }
    // of a square with such cells: the walks' top there, the highest thing the twin saw in it, and what the lidar's own column is
    if (cells && built) { let lt = 0; if (base) for (let l = nz - 1; l >= 0; l--) if (base.arrays.mu[f * nz + l] > 0) { lt = z0 + (l + 1) * dz - G.ground[f]; break; } tall.push({ cells, top: built.solidTop[f] * FT, share: built.solid[f], saw: hi >= 0 ? (z0 + (hi + 1) * dz - G.ground[f]) * FT : null, lidar: lt * FT, kind: kindOf ? kindOf(f) : null }); }
  }
  return { ...o, squares: tall };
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
export function putRight(m, roof, G, ev, use, { sure = false, models = [], fuse = FUSE } = {}) {
  const { w, h, nz, z0, dz } = G, R = Math.round(FUSE.BORROW_M / 0.5);
  const near = (src, f, l) => {
    let best = 0, bd = Infinity;
    const c = f % w, r = (f / w) | 0;
    for (let y = -R; y <= R; y++) for (let x = -R; x <= R; x++) { const cc = c + x, rr = r + y; if (cc < 0 || rr < 0 || cc >= w || rr >= h) continue; const v = src[(rr * w + cc) * nz + l], d = x * x + y * y; if (v > 0 && v < SOLID_MU * 0.999 && d < bd) { bd = d; best = v; } }
    return best || fuse.unlent(!m.arrays.muOn ? 0 : src === m.arrays.muOn ? 2 : 1, z0 + (l + 0.5) * dz - m.arrays.ground[f]);
  };
  const edges = edgesOf(ev), one = (name) => {
    const src = m.arrays[name];
    if (!src) return null;
    const out = Float32Array.from(src), others = models.map((o) => o.arrays[name]).filter(Boolean);
    for (let f = 0; f < w * h; f++) {
      if (!use[f] || roof[f]) continue;
      for (let l = 0; l < nz; l++) {
        const i = f * nz + l, v = ev.verdict[i];
        if (v === NOT_SEEN || (sure && ev.flip[i]) || z0 + (l + 1) * dz - m.arrays.ground[f] <= GRASS_M) continue;
        if (v === EMPTY) { if (src[i] > 0 && denies(ev, edges, i, thickOf(edges, m.arrays.mu[i]))) out[i] = 0; }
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

/** What happens to a cell that stops x (x2 with the leaves out) a metre and then y (y2): 0 to 3 as in DID, -1 nothing to speak of, -2 less than anybody would notice. */
const didTo = (x, y, x2, y2, dz) => (x === y ? -1 : 1 - Math.exp(-Math.max(Math.abs(x - y), Math.abs(x2 - y2)) * dz) < NOTICED ? -2 : x === 0 ? 0 : y === 0 ? 1 : y > 1.1 * x ? 2 : x > 1.1 * y ? 3 : -1);

/**
 * THE LIGHT BOTH WAYS. "Put right" mends only what the twin has a word for, and it has one for real plant far more often
 * than for empty air: a model that adds what stands is paid for it, one that rightly empties is not. So the truth is drawn:
 * what the twin saw as it saw it; of what `wi` changed over `wo` and nobody saw, each lump (2 m wide, of every height: a thing is false as a whole) false at the
 * corrected share of its kind of change and height, given what was seen there; what it cannot tell once all right and once
 * all false. The same truths judge both models. The least and most of 8 draws held the true error 28 times in 32 on the
 * made-up lot, not 95 in 100.
 * -> { unsure: share of the changed cells it cannot tell, days: [{ day, right: { light, wi, wo, nearer, farther }, false: the same }] },
 *    each [middle, least, most] over the draws, wi and wo how far a lawn cell of theirs is off; nearer, farther the lawn
 *    where `wi` is that in every draw
 */
export function bothWays({ wo, wi, c, H, start, G, xy, origin, as, use = null, draws = 8 }) {
  const { w, nz } = G, P = DID.map((q) => {
    const all = corrected(c.strata[q], H), part = (o, d) => { const p = !o.fits ? o.lo + ((o.hi - o.lo) * (d + 0.5)) / H.draws : Number.isFinite(o.draw[d]) ? o.draw[d] : o.p; return o.can > o.seen ? Math.min(1, Math.max(0, (p * o.can - o.wrong) / (o.can - o.seen))) : 0; };
    return Array.from({ length: NB }, (_, band) => { const o = corrected(c.strata[q], H, { band }), use = o.says && o.seen >= 10 && o.zones >= 3 ? o : all; return use.says ? (d) => part(use, d) : null; });
  });
  const hash = (k, q, r, x) => rng(Math.imul(k + 1, 0x9e3779b1) ^ Math.imul(q + 1, 0x85ebca77) ^ Math.imul(r + 7, 0xc2b2ae3d) ^ Math.imul(x + 3, 0x27d4eb2f))();
  /* the cells to be drawn: unseen ones, with their share or none */
  const cells = []; let unsure = 0, n = 0;
  for (let j = 0; j < c.cells.length; j += 6) {
    const [i, q, how, s, ref, can] = c.cells.slice(j, j + 6), f = (i / nz) | 0, band = (s / NN) | 0; n++;
    /* seen: as the twin has it; a thing `wi` took away or thinned is there as `wo` had it */
    if (how) { if (how < 0 && (q === 1 || q === 3)) cells.push([i, 0, 0, 0, () => 1]); continue; }
    const p = can && H.pair(ref, H.view.get(keyOf(G.ev, f)) * NS + s, AIR + can - 1).good ? P[q][band] : null; if (!p) unsure++;
    cells.push([i, q > 1 ? q - 2 : q, (f / w) >> 2, (f % w) >> 2, p]);
  }
  /* the lock box's changes shade the lawn beside it, and nothing may be said of them: drawn like any unseen one, not taken as right */
  const { nz: nl, z0, dz } = G, A = wo.arrays.mu, B = wi.arrays.mu, A2 = wo.arrays.muOn || A, B2 = wi.arrays.muOn || B;
  if (use) for (let f = 0; f < use.length; f++) if (!use[f]) for (let l = 0; l < nl; l++) {
    const i = f * nl + l, q = didTo(A[i], B[i], A2[i], B2[i], dz); if (q < 0) continue;
    const p = P[q][binOf(BANDS_FT, (z0 + (l + 0.5) * dz - G.ground[f]) * FT)]; n++; if (!p) unsure++;
    cells.push([i, q > 1 ? q - 2 : q, (f / w) >> 2, (f % w) >> 2, p]);
  }
  /* and what the two differ by that nobody would notice is given to neither: half way, or thousands of such cells would all lie on `wi`'s side */
  const mark = new Uint8Array(A.length); for (const q of cells) mark[q[0]] = 1; for (let j = 0; j < c.cells.length; j += 6) mark[c.cells[j]] = 1;
  const half = Object.fromEntries([['mu', A, B], ['muOn', A2, B2]].filter(([k]) => start.arrays[k]).map(([k, a, b]) => { const s = Float32Array.from(start.arrays[k]); for (let i = 0; i < s.length; i++) if (a[i] !== b[i] && !mark[i] && s[i] === b[i]) s[i] = (a[i] + b[i]) / 2; return [k, s]; }));
  /* where most cannot be told, all right and all false are the whole answer and the draws hardly differ: half of them do */
  const times = unsure > 0.5 * n ? Math.ceil(draws / 2) : draws, lit = [0, 1].slice(0, unsure ? 2 : 1).map((v) => Array.from({ length: times }, (_, k) => {
    const d = Math.floor(((k + 0.5) * H.draws) / times), T = { meta: wi.meta, arrays: { ...wi.arrays, mu: Float32Array.from(half.mu), muOn: half.muOn ? Float32Array.from(half.muOn) : null } };
    if (!T.arrays.muOn) delete T.arrays.muOn;
    for (const [i, q, r, x, p] of cells) if (p ? hash(k, q, r, x) < p(d) : v) { T.arrays.mu[i] = wo.arrays.mu[i]; if (T.arrays.muOn) T.arrays.muOn[i] = (wo.arrays.muOn || wo.arrays.mu)[i]; }
    return lightOf(T, xy, origin);
  }));
  const span = (v) => [mean(v), Math.min(...v), Math.max(...v)], m = xy.length / 2;
  const days = DAYS.map(([day], d) => {
    const one = (list) => {
      let nearer = 0, farther = 0;
      for (let i = 0; i < m; i++) { const a = as.wi[d][i], b = as.wo[d][i]; if (Math.abs(a - b) < LIGHT_MOVES) continue; const g = list.map((T) => Math.abs(a - T[d][i]) - Math.abs(b - T[d][i])); if (g.every((x) => x < 0)) nearer++; else if (g.every((x) => x > 0)) farther++; }
      return { light: span(list.map((T) => mean(T[d]))), wi: span(list.map((T) => meanGap(as.wi[d], T[d]))), wo: span(list.map((T) => meanGap(as.wo[d], T[d]))), gain: span(list.map((T) => meanGap(as.wo[d], T[d]) - meanGap(as.wi[d], T[d]))), nearer: nearer / m, farther: farther / m };
    };
    return { day, right: one(lit[0]), false: lit[1] ? one(lit[1]) : null, all: one(lit.flat()) };
  });
  return { unsure: n ? unsure / n : 0, cells: n, draws: times, days };
}

const span100 = ([m, a, b]) => `${p100(m)} (${p100(a)} to ${p100(b)})`;
/** ...and as a line. */
function bothSaid(o, mine, other) {
  return o.days.map(({ day, right: r, false: f, all }) => `${day}: ${mine} off by ${span100(r.wi)}, ${other} by ${span100(r.wo)}${f ? ` if what the twin cannot tell is right, ${span100(f.wi)} and ${span100(f.wo)} if it is false` : ''}; nearer in every draw on ${p100(all.nearer)}% of the lawn, farther on ${p100(all.farther)}%`).join('. ');
}

// ---------------------------------------------------------------------------------------------- the cells as light, for tune_gap.py

/** What a cell holds, as writeLight says it. */
export const HOLDS = { nothing: 0, lidarPlant: 1, walkPlant: 2, built: 3, builtPart: 4, underGround: 5 };
const LIGHT_FILES = { 'fused-bare': 'the fused model, the trees bare (mu)', 'fused-leaf': 'the same in leaf (muOn)', 'lidar-bare': 'the lidar alone, bare', 'lidar-leaf': 'the same in leaf' };

/** Which fused cells lie in a lidar cube that has something in it where the fusing PUT the lidar (its moved trees moved, its gone ones gone): what stands there is the lidar's, thinned or shifted within the cube by the walks as may be; what stands in the others is the walks' alone. */
function lidarHas(lidar, m, clumps, built) {
  const S = FUSE.FUSE_SUB, { w: W, h: H, cell, lat } = lidar.meta.grid, { nz } = lidar.meta.layers, cm = (cell * mercScale(lat)) / S, { kind, mu } = lidar.arrays, has = new Uint8Array(W * H * nz), to = new Map(), gone = new Set((m.meta.fused.removed || []).map((q) => q.clump));
  const on = m.meta.fused.switches || {};      // (fuse.js's switches: a deck that keeps the lidar's roof; a moved crown that leaves some of itself behind)
  for (const q of m.meta.fused.moved || []) to.set(q.clump, [Math.round(q.east / cm), -Math.round(q.north / cm)]);
  for (let k = 0; k < W * H; k++) {
    if (gone.has(clumps.id[k])) continue;
    const [dx, dy] = to.get(clumps.id[k]) || [0, 0], hard = kind?.[k] === 1 || kind?.[k] === 4;
    for (let y = 0; y < S; y++) for (let x = 0; x < S; x++) {
      const c = (k % W) * S + x + dx, r = ((k / W) | 0) * S + y + dy; if (c < 0 || r < 0 || c >= W * S || r >= H * S) continue;
      const f = r * W * S + c, q = ((r / S) | 0) * W + ((c / S) | 0), deck = hard && built && !on.DECK_KEEPS_ROOF && !(built.notBuilt?.[f] >= FUSE.BUILT_VERDICT_SHARE) && built.open[f] >= FUSE.BUILT_VERDICT_SHARE && built.openTop[f] > 0;
      for (let l = 0; l < nz; l++) if (mu[k * nz + l] > 0 && !(deck && mu[k * nz + l] >= SOLID_MU * 0.99)) has[q * nz + l] = 1;      // (a lidar roof the walks call a deck leaves nothing of the lidar's)
    }
    if (on.SHIFT_LEAVES_OLD && (dx || dy)) for (let l = 0; l < nz; l++) if (mu[k * nz + l] > 0) has[k * nz + l] = 1;
  }
  return has;
}

/**
 * THE CELLS AS LIGHT. The scorecard's own light (rays.js transmittance) is exp(- sum mu ds): so what is written is mu, the
 * light a cell stops A METRE OF PATH through it, whichever way the path goes: a line that crosses d metres of the cell
 * leaves exp(-mu d) of its light; straight up through it, exp(-mu dz). Not the share a cell passes: a slanting line crosses more or
 * less than its height, and a share of nothing at all could not be put to a power. Arrays at (r * w + c) * nz + l, as the grid's.
 * -> the json written
 */
export async function writeLight(dir, { G, plants, sky = null, set = {} }) {
  mkdirSync(dir, { recursive: true });
  const origin = Array.isArray(plants.origin) && plants.origin.length === 2 && plants.origin.every(Number.isFinite) ? plants.origin : G.origin, { lidar, w, h, nz, z0, dz } = G, F = await patchedFuse(set), sides = await sidesOf(plants, origin, FUSE.fusedGrid(lidar.meta)), S = FUSE.FUSE_SUB;
  const base = fuseAs('lidar', lidar, plants, origin, sides, F, F), plain = fuseAs('all', lidar, plants, origin, sides, F, F), all = sky ? shavedBy(plain, sky, base) : plain, clumps = F.clumpsOf(lidar.arrays.kind, lidar.meta.grid.w, lidar.meta.grid.h), counts = {}, H = HOLDS;
  const roofed = (f) => (base.arrays.kind[f] === 1 || base.arrays.kind[f] === 4) && !(sides.built?.notBuilt?.[f] >= FUSE.BUILT_VERDICT_SHARE);      // (a lidar roof with the walks' wall over it is still the lidar's own: fuse.js BUILT_OVER_LIDAR)
  for (const [name, m, built] of [['fused', all, sides.built], ['lidar', base, null]]) {
    const { mu, muOn = mu, kind, walk, ground } = m.arrays, has = lidarHas(lidar, m, clumps, built), out = new Uint8Array(w * h * nz), n = new Array(6).fill(0);
    for (let f = 0; f < w * h; f++) {
      const q = (((f / w) | 0) / S | 0) * (w / S) + (((f % w) / S) | 0), roof = (kind[f] === 1 || kind[f] === 4) && (walk?.[f] !== 4 || (m.meta.fused.switches && (kind[f] === 1 || roofed(f)))), wall = built && walk[f] === 4 ? (F.ROOF_OVER_AIR || F.DECK_UNDER_ROOF ? F.builtTopAt(built, f, { g: ground[f], z0, dz, nz }) : built.solidTop[f]) : 0, boards = F.DECK_UNDER_ROOF && built && walk[f] && !roofed(f) ? F.boardsAt(built, f, { g: ground[f], z0, dz, nz }).map((b) => b[0]) : [], deck = built && built.open[f] > 0 && built.openTop[f] > 0 && (walk[f] === 4 || walk[f] === 5) ? Math.floor((ground[f] + built.openTop[f] - 0.01 - z0) / dz) : -1;
      for (let l = 0; l < nz; l++) {
        const i = f * nz + l, v = mu[i], w_ = wall > 0 && z0 + l * dz < ground[f] + wall;
        out[i] = z0 + (l + 1) * dz <= ground[f] ? H.underGround : !(v > 0) ? H.nothing : (roof || w_) && v >= SOLID_MU * 0.5 && !boards.includes(l) ? H.built : w_ || l === deck || boards.includes(l) ? H.builtPart : has[q * nz + l] ? H.lidarPlant : H.walkPlant;
        n[out[i]]++;
      }
    }
    if (name === 'fused') f32(dir, 'light-fused-ground.f32', ground);      // (the ground the fused model stands on: from it, and not from the lidar's own, is plant low; tune_thin.py --still, plants-solved.mjs)
    f32(dir, `light-${name}-bare.f32`, mu); f32(dir, `light-${name}-leaf.f32`, muOn); f32(dir, `light-${name}-kind.u8`, out); counts[name] = Object.fromEntries(Object.entries(H).map(([k, v]) => [k, n[v]]));
  }
  /* of the plant only the walks have: how much of each cell they filled (its density were a full cell's 1 a metre), for its density to be asked of the pictures; and what density it was given */
  const one1 = fuseAs('all', lidar, plants, origin, { ...sides, solved: null }, await patchedFuse({ PLANT_LENT: 0, PLANT_MU: 1, PLANT_BARE_MU: 0 }), F), fill = new Float32Array(w * h * nz), own = readU8(join(dir, 'light-fused-kind.u8')), dens = [], alone = []; let lent = 0;
  if (one1.arrays.muOn) for (let i = 0; i < fill.length; i++) if (own[i] === H.walkPlant) { fill[i] = one1.arrays.mu[i]; const d = all.arrays.mu[i] / (fill[i] || 1); if (fill[i] > 0) { dens.push(d); if (Math.abs(d - FUSE.PLANT_MU) > 0.01) lent++; } } else if (own[i] === H.lidarPlant) alone.push(all.arrays.mu[i]);
  f32(dir, 'light-fused-fill.f32', fill);
  if (dens.length) { const q = (a, p) => { a.sort((x, y) => x - y); return a[Math.min(a.length - 1, Math.floor(a.length * p))]?.toFixed(2); }, fs = [...fill].filter((v) => v > 0); say(`  Of the plant only the walks have: a cell filled ${[0.2, 0.5, 0.8].map((p) => q(fs, p)).join(' / ')} of the whole (20 / 50 / 80%), and given a density, were it full, of ${[0.2, 0.5, 0.8].map((p) => q(dens, p)).join(' / ')} a metre bare; ${num(lent)} of ${num(dens.length)} took a lidar crown's near them, the rest ${FUSE.PLANT_MU}. The lidar's own plant bare: ${[0.2, 0.5, 0.8].map((p) => q(alone, p)).join(' / ')}.`); }
  /* by column: 1 broadleaf (its summer copy is denser somewhere in it); 2 plant whose summer copy is the same: an evergreen by the map's rule, or what that rule left as it was */
  const leafs = new Uint8Array(w * h), A = all.arrays; for (let f = 0; f < w * h; f++) { let some = 0, more = 0; for (let l = 0; l < nz; l++) { const i = f * nz + l; if (A.mu[i] > 0) some = 1; if (A.muOn && A.muOn[i] > A.mu[i] + 1e-6) more = 1; } leafs[f] = more ? 1 : some && A.muOn && A.kind[f] !== 1 && A.kind[f] !== 4 ? 2 : 0; }
  f32(dir, 'light-leafs.u8', leafs);
  const j = { v: 1, w, h, nz, z0, dz, order: G.order, unit: 'the light stopped a metre of path (mu, rays.js): d metres of a cell pass exp(-mu d) of it', files: LIGHT_FILES, kinds: H, counts, solid: SOLID_MU, leaf: !!all.arrays.muOn, leafs: 'light-leafs.u8, by column: 0 none, 1 broadleaf, 2 plant that is the same in leaf (evergreen, or not told)', fuse: FUSE.FUSE_VERSION, shaved: sky ? all.shaved : null, moved: all.meta.fused.moved.length, laid: FUSE.layingOf(lidar.meta), lidarAt: lidar.meta.at || null, solved: all.meta.fused.solved ? { blocks: all.meta.fused.solved.blocks, put: all.meta.fused.solved.put } : null };      // (laid, lidarAt: what plants-solved.mjs writes down; solved: such a map is not to be solved again, tune_thin.py)
  writeFileSync(join(dir, 'light.json'), JSON.stringify(j));
  const c = counts.fused; say(`THE CELLS AS LIGHT: ${num(c.lidarPlant)} cells of the lidar's plant, ${num(c.walkPlant)} of plant only the walks have, ${num(c.built)} built (${num(c.builtPart)} in part); the lidar alone ${num(counts.lidar.lidarPlant)} and ${num(counts.lidar.built)}.${sky ? ` Shaved by the sky: ${num(all.shaved)}.` : ''}${j.solved ? ` As dense as the photos show it: ${num(j.solved.blocks)} blocks, ${num(j.solved.put)} cells put.` : ''}`);
  return j;
}

/* A DECK UNDER A CEILING (fuse.js DECK_UNDER_ROOF; docs/TWIN-TUNING.md 6.104): D4's own numbers, written before any run and not moved by one; the rest are AIR_ASKS */
const DECK_ASKS = { told: 20, places: 2 };
/* ROOFS OVER OPEN AIR (fuse.js ROOF_OVER_AIR; docs/TWIN-TUNING.md 6.102): what is asked of them, written before any run and not moved by one */
const AIR_ASKS = { moved: 0.05, told: 60, times: 3, built: 0.25, places: 3, empties: [30, 4], box: 10, light: 0.1 };

/**
 * BY SHARE: every cell whose share of the walks' solid squares changes by AIR_ASKS.moved or more when the roofs over open air are read as such, and whether the new share is nearer the twin's. The cell counts above call a cell false as long as anything still stands
 * in it, so they cannot say whether taking the roof's part out of a cell and leaving the wall's was right; this can. Where the twin saw air or a plant, all that stands is too much. Where it saw something built, only TOO LITTLE is a fault: its evidence says how much
 * of the cell a thing 8 in thick fills (tune_evidence.py paint_faces, paint_flat: a wall at most 40% of a half-metre cell, a level roof 20% of a metre's layer), and the map draws both by whole square feet. Held to that number itself a true wall taken away whole
 * (all of the cell to nothing, for the twin's 40%) would read as nearer, and a true roof stood up as farther.
 * Not counted: what the twin did not see, what it has as built only because it lies inside a building's walls (BUILT_SEEN), and the lidar's own roofs and structures, which nothing here changes.
 * `under` 1 (6.104): the cells of the decks under a ceiling too, DECK_UNDER_ROOF on, set against the block; 'alone': those cells alone, set against the same model without DECK_UNDER_ROOF. The boards' own layer is in no count then: boards put where the twin has a thing would else read as
 * nearer whether they are true or not. It is told apart (`boards`: what the twin has there; 6.104's D1 asks the boards, by the twin's levels).
 * -> { cells, told (the twin saw it), nearer, farther (the rest of the told are neither), by: [nearer, farther] in shares, below, slab: the same of the cells under the roofs and of the roofs' own layer, empty, built: [nearer, farther] under the roofs where it saw
 * air or a plant and where something built, zones: [better, worse], without: [nearer, farther] with the zone (8 m) that came nearer most left out }
 */
export function byShare({ F, how, built, ground, roof, G, ev, use, under = 0 }) {
  const { z0, dz, nz } = G, part = () => ({ cells: 0, told: 0, nearer: 0, farther: 0, by: [0, 0] }), o = { ...part(), below: part(), slab: part(), empty: [0, 0], built: [0, 0], zones: [0, 0], without: [0, 0] }, zones = new Map(), of = [under === 'alone' ? null : built?.roofs, under ? built?.decks : null], some = of[0] || of[1]; if (under) o.boards = { cells: 0, told: 0, built: 0, empty: 0 }; if (!some || !ev.built) return some ? null : o;
  for (const f of new Set([...(of[0]?.keys() || []), ...(of[1]?.keys() || [])])) {
    const list = of[0]?.get(f) || [], decks = of[1]?.get(f) || [];
    if (!use[f] || roof[f] || !(built.solid[f] > 0 && built.solidTop[f] > 0)) continue;
    const at = { g: ground[f], z0, dz, nz }, slabs = new Set(); for (let q = 0; q < list.length; q += 2) slabs.add(Math.floor((at.g + list[q] + 0.01 - z0) / dz)); for (let q = 0; q < decks.length; q += 4) if (decks[q + 2] > 0) slabs.add(Math.floor((at.g + decks[q + 2] + 0.01 - z0) / dz));
    const own = new Set(under ? F.boardsAt(built, f, at, 1).map((b) => b[0]) : []); for (const l of own) { const v = ev.verdict[f * nz + l]; o.boards.cells++; if (v !== NOT_SEEN) { o.boards.told++; if (v === BUILT) o.boards.built++; else o.boards.empty++; } }
    for (let l = 0; l < nz; l++) {
      if (own.has(l)) continue; const a = F.blockShare(built, f, l, at, how, under ? 1 : 0), was = F.blockShare(built, f, l, at, under === 'alone' ? how : 0, 0); if (Math.abs(a - was) < AIR_ASKS.moved) continue;
      const i = f * nz + l, v = ev.verdict[i], p = slabs.has(l) ? o.slab : o.below; o.cells++; p.cells++;
      if (v === NOT_SEEN || (v === BUILT && ev.built[i] < BUILT_SEEN)) continue;
      const b = Math.min(1, ev.built[i] / 100), off = (x) => (v === BUILT ? Math.max(0, b - x) : x), d = off(was) - off(a); o.told++; p.told++; if (Math.abs(d) < 0.01) continue; // (its evidence is in whole percents)
      const k = d > 0 ? 0 : 1, z = zones.get(ev.zone[f]) || [0, 0, 0]; zones.set(ev.zone[f], z); z[k]++; z[2] += d; o.by[k] += Math.abs(d); p.by[k] += Math.abs(d); for (const x of [o, p]) x[k ? 'farther' : 'nearer']++; if (p === o.below) o[v === BUILT ? 'built' : 'empty'][k]++;
    }
  }
  let most = [0, 0]; for (const z of zones.values()) { if (Math.abs(z[2]) > 1e-6) o.zones[z[2] > 0 ? 0 : 1]++; if (z[0] > most[0]) most = z; }
  o.without = [o.nearer - most[0], o.farther - most[1]]; return o;
}

/** The words of 6.102 (5): R1, R2, R3, or with the lock box alone R5. o: byShare's; c: `changes` of this record beside itself as shipped; light: by day { farther, nearer (shares of the lawn), off, before (a cell's error, shares) } */
export function roofWords(o, c, light, box = false) {
  const A = AIR_ASKS, t = c?.taken, many = (x, y, k) => x > 0 && x >= k * y, moved = o ? o.nearer + o.farther : 0, R1 = !t || t.right + t.wrong < (box ? A.box : A.empties[0]) ? 'NOT TOLD' : many(t.right, t.wrong, A.empties[1]) ? 'HOLDS' : 'FAILS';
  if (box) return { R5: R1 === 'NOT TOLD' || !moved ? 'NOT TOLD' : R1 === 'HOLDS' && many(o.nearer, o.farther, A.times) ? 'HOLDS' : 'FAILS' };
  const R2 = moved < A.told || o.zones[0] + o.zones[1] < A.places ? 'NOT TOLD' : many(o.nearer, o.farther, A.times) && many(...o.without, A.times) && o.built[1] <= A.built * o.empty[0] ? 'HOLDS' : 'FAILS';
  return { R1, R2, R3: !light?.length ? 'NOT TOLD' : light.every((d) => d.farther <= d.nearer && 100 * (d.off - d.before) < A.light) ? 'HOLDS' : 'FAILS' };
}

/** The words of 6.104 the score can give: D4 (by share, the decks' cells alone) and D5 (the light, as R3). o: byShare's with `under` 'alone' */
export function deckWords(o, light) {
  const A = AIR_ASKS, many = (x, y, k) => x > 0 && x >= k * y, moved = o ? o.nearer + o.farther : 0;
  return { D4: moved < DECK_ASKS.told || o.zones[0] + o.zones[1] < DECK_ASKS.places ? 'NOT TOLD' : many(o.nearer, o.farther, A.times) && o.built[1] <= A.built * o.empty[0] ? 'HOLDS' : 'FAILS', D5: !light?.length ? 'NOT TOLD' : light.every((d) => d.farther <= d.nearer && 100 * (d.off - d.before) < A.light) ? 'HOLDS' : 'FAILS' };
}
/** 6.102's words asked of both switches together (6.104): the same numbers; where the decks' own cells FAIL (D4), nothing carries them, and R1 and R2 of the pair do not hold */
export const pairWords = (W, D) => (D.D4 !== 'FAILS' ? W : Object.fromEntries(Object.entries(W).map(([k, v]) => [k, v === 'HOLDS' && k !== 'R3' ? 'FAILS' : v])));

// ---------------------------------------------------------------------------------------------- the score, in words

/** Of all the cells, those it cannot tell as well: from the least share, the rest all right, to the most, the rest all false. */
const ofAll = (o) => { const c = o.can / o.n; return `${p0(o.lo * c)} to ${p0(o.hi * c + 1 - c)}`; };
const p0 = (v) => `${(100 * v).toFixed(v < 0.0995 && v > 0 ? 1 : 0)}%`, among = (p, a, b) => `${p0(p)} (${p0(a)} to ${p0(b)})`;
/** IS THE TWIN WHERE THE MODELS ARE? How often it calls air what every model holds as standing, against how often it calls open air that at
 *  the same heights and distances: near 1 it knows nothing of what stands, as when it is misplaced or turned. NaN on too few. */
export function astray(H) {
  let got = 0, due = 0; for (let s = 0; s < NS; s++) { const at = Array.from({ length: NV }, (_, v) => v * NS + s), n = H.sum(H.plain, AIR, at, 0), m = H.sum(H.plain, PLANTS, at, 0); if (n < RATE_CELLS) continue; got += H.sum(H.plain, PLANTS, at, 2); due += (m * H.sum(H.plain, AIR, at, 2)) / n; }
  return due >= 50 ? got / due : NaN;
}
/** How often it can say, height by height: 0-13, 13-33 and over 33 ft from the nearest place a phone stood, zones seen middling well. */
function ratesSaid(H) {
  const rate = (set, b, q) => Array.from({ length: H.byReach ? NN : 1 }, (_, e) => { const at = Array.from({ length: NV }, (__, v) => v * NS + b * NN + e), n = H.sum(H.plain, set, at, 0); return n >= RATE_CELLS ? ((100 * H.sum(H.plain, set, at, q)) / n).toFixed(1) : '-'; }).join(' / ');
  const whole = (set, b, q) => { const at = Array.from({ length: NV * NN }, (_, x) => ((x / NN) | 0) * NS + b * NN + (x % NN)), n = H.sum(H.plain, set, at, 0); return n ? pct(H.sum(H.plain, set, at, q), n) : '-'; };
  const cells = (set, b) => num(H.sum(H.plain, set, Array.from({ length: NV * NN }, (_, x) => ((x / NN) | 0) * NS + b * NN + (x % NN)), 0));
  say(`  HOW OFTEN THE TWIN CAN SAY (${H.byReach ? `${[0, 1, 2].map(reachName).join(' / ')} from the nearest place a phone stood` : 'at any distance'}; "-" on too few cells; under ${100 * RATE_LEAST}% it cannot say), in %:`);
  for (let b = 0; b < NB; b++) say(`    ${bandName(b)} up: open air told ${rate(AIR, b, 2)} (${cells(AIR, b)} cells, ${whole(AIR, b, 1)} of them called standing: things no model has, or mistakes), within a metre of something known to stand ${rate(BESIDE, b, 2)}${H.edges.length > 1 ? ` (so clear that a thing stopping ${H.edges.slice(1).map((e) => Math.round(100 * e)).join(' / ')}% of the light a metre is denied too: ${H.edges.slice(1).map((e, t) => whole(AIR + 1 + t, b, 2)).join(' / ')})` : ''}; standing plant told ${rate(PLANTS, b, 1)} (${cells(PLANTS, b)}, ${whole(PLANTS, b, 2)} called air), where a walk drew it too ${rate(PLANTS_W, b, 1)}; walls and roofs ${rate(BUILTS, b, 1)}.`);
}
/** One corrected share as text. */
function trueSaid(o, S, H) {
  if (!o.says) return `cannot say: ${o.can ? `none of the ${num(o.can)} cells where it could tell both was seen` : 'nowhere among them does it tell both open air and standing things often enough'}.`;
  const cover = o.can / o.n, side = corrected(S, H, { air: BESIDE }), part = (opt, count, name) => Array.from({ length: count }, (_, k) => [k, corrected(S, H, { [opt]: k })]).filter(([, q]) => q.n).map(([k, q]) => `${name(k)} ${tells(q) ? among(q.p, q.lo, q.hi) : 'cannot say'}`).join(', ');
  return `${num(o.can)} of the ${num(o.n)} (${pct(o.can, o.n)}) lie where it can tell both; there FALSE ${among(o.p, o.lo, o.hi)}, by how much they stop ${among(o.pBy, o.loBy, o.hiBy)}; of all, ${ofAll(o)}${side.says ? `; were every empty one as hard to tell as air beside things ${p0(side.p)}` : ''}; the two add up to ${p0(o.addsUp)} of the cells there${o.fits ? '' : ' (THE RATES DO NOT FIT: the bounds hold either of them being off)'}. By height: ${part('band', NB, bandName)}${H.byReach ? `; by distance: ${part('reach', NN, reachName)}` : ''}${o.zones < 8 ? ' [THIN: cannot say]' : ''}.`;
}

// ---------------------------------------------------------------------------------------------- the score

/** Two fused models with nothing between them: no cell and no square of ground. */
const same = (a, b) => { const A = a.arrays, B = b.arrays; for (const k of ['mu', 'muOn', 'ground']) if (A[k]) for (let i = 0; i < A[k].length; i++) if (A[k][i] !== B[k][i]) return false; return true; };

/**
 * score({ G: readGrid, ev: readEvidence, plants, against, only, lockbox, set, need }) -> the whole card, printed and
 * returned. `need`: the fewest twin-seen cells a zone needs for its lawn to be counted in the light.
 * `draws`: how many truths are drawn for the light both ways (0: none).
 */
/** The model shaved by the sky (sky_open.py flat: percent of each cell the photos see straight through to the sky): the lidar's own roofs and structures are left alone. */
export function shavedBy(m, sky, base) {
  const { mu, muOn, kind } = m.arrays, nz = mu.length / kind.length, a = Float32Array.from(mu), b = muOn ? Float32Array.from(muOn) : null, k0 = base.arrays.kind; let cells = 0;
  const n = mu.length, leaf = sky.length === 2 * n ? n : 0;       // (a second half: the same for the trees in leaf)
  for (let i = 0; i < n; i++) { const f = (i / nz) | 0, u = sky[i], v = sky[i + leaf]; if (!u && !v) continue; if (k0[f] === 1 || k0[f] === 4) continue; if (u && a[i] > 0) cells++; a[i] *= 1 - u / 100; if (b) b[i] *= 1 - v / 100; }
  return { ...m, arrays: { ...m.arrays, mu: a, ...(b ? { muOn: b } : {}) }, shaved: cells };
}

export async function score({ G, ev: seen, plants, against = null, only = null, lockbox = false, set = null, need = 20, draws = 8, sky = null, roofs = false }) {
  const t0 = Date.now(), secs = () => `${((Date.now() - t0) / 1000).toFixed(0)} s`;
  /* the point the walks' metres are measured from: their own when they were lent from another map (shade.js) */
  const from = (p) => (Array.isArray(p.origin) && p.origin.every(Number.isFinite) && p.origin.length === 2 ? p.origin : G.origin), origin = from(plants);
  const { ev, gaps } = openings(seen, G);
  const lidar = G.lidar, n = G.w * G.h, nz = G.nz, grid = FUSE.fusedGrid(lidar.meta);
  const trial = set && Object.keys(set).length ? set : {};
  const F = await patchedFuse(trial), Fstill = await patchedFuse({ ...trial, SHIFT_MAX_M: 0 });
  const use = Uint8Array.from(ev.fold, (f) => (lockbox === 'only' ? f === LOCK_FOLD : lockbox || f !== LOCK_FOLD) ? 1 : 0);
  const out = { v: 1, at: new Date().toISOString(), lockbox, set: trial, fuse: FUSE.FUSE_VERSION, evidence: ev.meta.said || null };
  say(`THE SCORECARD (docs/TWIN-TUNING.md M0)${lockbox === 'only' ? ', THE LOCK BOX ALONE' : lockbox ? ', THE LOCK BOX OPEN' : ', fold 3 left out'}${Object.keys(trial).length ? `, a trial of ${Object.entries(trial).map(([k, v]) => `${k}=${v}`).join(' ')}` : ''}: ${num(n)} half-metre squares of ${nz} layers; ${num((plants.boxes || []).length)} boxes of ${((plants.cellM || 0.3048) * FT).toFixed(0)} ft; fusing ${FUSE.FUSE_VERSION}.`);
  if (ev.meta.met?.includes(false)) say('  MIND: a capture\'s own calibration of its empty air WAS NOT MET (tune_witness.py): what is called false below rests on it.');
  if (ev.meta.placed === false) say('  MIND: the twin\'s place on the map is not to be trusted by its own word: nothing below is.');
  let sees = 0, all_ = 0, flips = 0; for (let f = 0; f < n; f++) if (use[f]) for (let l = 0; l < nz; l++) { all_++; if (ev.verdict[f * nz + l]) { sees++; if (ev.flip[f * nz + l]) flips++; } }
  if (ev.most) say(`  Where the twin says EMPTY it says how thin a thing could still stand there: "open air told" below is for things stopping over ${Math.round(100 * (ev.meta.mark ?? 1))}% of the light a metre, bare. A thinner one, as many bare crowns are, is called false only where the air was seen that much clearer, and is corrected by how often it is.`);
  say(`  The twin has an answer for ${num(sees)} cells of ${num(all_)} (${pct(sees, all_)}); ${pct(flips, sees)} of those answers would change with the twin a cell to the side, and are not among the "sure ones". ${num(gaps)} empty cells more are openings inside a crown, neither right nor wrong.`);

  const sides = await sidesOf(plants, origin, grid);
  const base = fuseAs('lidar', lidar, plants, origin, sides, F, Fstill), plain = fuseAs('all', lidar, plants, origin, sides, F, Fstill), all = sky ? shavedBy(plain, sky, base) : plain;
  if (sky) { say(`  SHAVED BY THE SKY: ${num(all.shaved)} of its cells lie in air the walks' photos see straight through. Set beside the same model not shaved; the other sources are not asked.`); only = []; against = plants; }
  const roof = Uint8Array.from(base.arrays.kind, (k) => (k === 1 || k === 4 ? 1 : 0)), fz = all.meta.fused;
  say(`  The fusing as shipped: ${num(fz.refined)} refined, ${num(fz.added)} added, ${num(fz.trimmed)} trimmed (${num(fz.trimmedBare)} by air empty in any season), ${fz.moved.length} trees moved, ${fz.removed.length} gone, ${num(fz.structuresAdded)} of wall and ${num(fz.decksAdded)} of deck added, ${num(fz.notBuilt)} lidar built cells taken away, ground on ${num(fz.ground?.walkedCells || 0)} (${secs()}).`);
  /* what a switch of fuse.js did (its own counts), and what the walks saw that has no place in the file (COUNT_LOST) */
  if (fz.switches) { const c = Object.fromEntries(['unbuiltLent', 'unbuiltLeft', 'deckKept', 'airUnder', 'roofShaved', 'builtOver', 'leftBehind'].map((k) => [k, fz[k] || 0])); out.switched = { switches: fz.switches, ...c };
    say(`  SWITCHED ON in the fusing: ${Object.entries(fz.switches).map(([k, v]) => `${k}=${v}`).join(' ')}. Of the cells of lidar built things the walks say are not there, ${num(c.unbuiltLent)} nobody looked at stay as plant (a crown beside them, or a tree the walks saw under them) and ${num(c.unbuiltLeft)} hold nothing though nobody saw them empty; decks that kept a roof ${num(c.deckKept)}; cells under a lidar roof opened ${num(c.airUnder)}, by the sky ${num(c.roofShaved)}; wall over a lidar roof ${num(c.builtOver)}; crown left where a moved tree stood ${num(c.leftBehind)}.`); }
  if (fz.lost) { const c = (out.lost = fz.lost); say(`  WITH NO PLACE IN THE FILE, for its grid is only as wide and tall as the lidar's things: of ${num(c.boxes)} boxes of the walks' plant ${num(c.plantOff)} off its sides, ${num(c.plantOver)} standing over its top (${num(c.plantOverM3)} cubic metres); half-metre cells of wall over its top ${num(c.wallOver)}, of deck ${num(c.deckOver)}. In it, but called tree for the crown over them: ${num(c.underCrown)} cells of wall or deck.`); }
  out.fused = { refined: fz.refined, added: fz.added, trimmed: fz.trimmed, trimmedBare: fz.trimmedBare, moved: fz.moved.length, gone: fz.removed.length, structuresAdded: fz.structuresAdded, decksAdded: fz.decksAdded, notBuilt: fz.notBuilt, groundCells: fz.ground?.walkedCells || 0 };

  /* IS THE TWIN IN THE RIGHT PLACE ON THE MAP? The lidar's roofs, 3 ft and more in from their edge (the eaves hang over
     air) and under their top metre, should be built or unseen, never air. */
  const rf = [0, 0, 0, 0], In = (f) => { const c = f % G.w, r = (f / G.w) | 0; for (let y = -2; y <= 2; y++) for (let x = -2; x <= 2; x++) if (!(c + x >= 0 && r + y >= 0 && c + x < G.w && r + y < G.h && roof[f + y * G.w + x])) return false; return true; };
  for (let f = 0; f < n; f++) if (use[f] && roof[f] && In(f)) for (let l = 0; l < nz - 1; l++) if (base.arrays.mu[f * nz + l] > 0 && base.arrays.mu[f * nz + l + 1] > 0) rf[ev.verdict[f * nz + l]]++;
  out.roofCheck = { built: rf[BUILT], plant: rf[PLANT], air: rf[EMPTY], unseen: rf[0] };
  say(`  A CHECK OF THE PLACING, cells well inside the lidar's roofs: ${num(rf[BUILT])} the twin has as built, ${num(rf[PLANT])} as something else, ${num(rf[EMPTY])} as EMPTY AIR (${pct(rf[EMPTY], rf[1] + rf[2] + rf[3])} of those seen; over a few in a hundred and the twin, or the lidar, is misplaced there), ${num(rf[0])} not seen.`);

  const wanted = SOURCES.filter((k) => (!only || only.includes(k)) && (k !== 'solved' || sides.solved)), models = { all, lidar: base };
  /* what a source does: [the model without it, the model with it]. Plant is asked with every tree left where the lidar has
     it, or a moved wood would drown the count; the moves are asked by themselves. */
  const pairs = {}, records = [[plants, origin, sides]]; let wasSolid = null;
  if (against && !sky) {
    const from2 = from(against), sides2 = await sidesOf(against, from2, grid), old = fuseAs('all', lidar, against, from2, sides2, FUSE, FUSE);
    records.push([against, from2, sides2]); wasSolid = sides2.built?.solid || null;
    models.change = old; pairs.change = ['change', 'all'];
  }
  if (sky) { models.change = plain; pairs.change = ['change', 'all']; wasSolid = sides.built?.solid || null; }
  if (wanted.includes('boxes') || wanted.includes('moves')) models.moves = fuseAs('moves', lidar, plants, origin, sides, F, Fstill);
  for (const k of wanted) { models[k] ??= fuseAs(k, lidar, plants, origin, sides, F, Fstill); pairs[k] = [k, k === 'boxes' ? 'moves' : 'all']; }
  const does = Object.keys(pairs).filter((k) => !same(models[pairs[k][0]], models[pairs[k][1]])), idle = Object.keys(pairs).filter((k) => !does.includes(k));
  out.models = {}; out.sources = {}; out.corrected = {};
  /* what the twin can see, before anything is called false by it */
  ev.beside = besideOf(models, G, ev, use);
  const witness = witnessOf(records, G, grid, (c, r) => all.arrays.ground[r * G.w + c]), H = howOften({ models, witness, roof, G, ev, use });
  ratesSaid(H);
  out.canSay = Array.from({ length: NS }, (_, q) => ({ height: bandName((q / NN) | 0), reach: H.byReach ? reachName(q % NN) : null, ...Object.fromEntries(SETS.map((k, set) => { const r = H.rateAt(set, q) || H.rateAt(set, q, true); return [k, r ? { rate: r.rate, cells: r.n, least: ranked(r.D, 0.025), most: ranked(r.D, 0.975) } : null]; })) }));
  const held = {};
  for (const [k, m] of [['all', all], ['lidar', base]]) {
    const c = holds(m, roof, G, ev, use); out.models[k] = c;
    say(`  ${k === 'all' ? 'THE FUSED MODEL' : 'THE LIDAR ALONE'}, everything it holds but roofs: ${c.has.line()}.`);
    say(`    Of the ${num(c.found.n)} cells where the twin saw something, it has ${pct(c.found.right, c.found.n)}; by height, false of those seen / found: ${BANDS_FT.slice(0, -1).map((_, b) => `${bandName(b)} ${pct(c.band[`has:${b}`].wrong, c.band[`has:${b}`].judged)} / ${pct(c.band[`found:${b}`].right, c.band[`found:${b}`].n)}`).join('; ')}.`);
    const t = heldFalse(c.strata, H); held[k] = out.corrected[k] = t;
    say(`    By how often it can tell open air: ${t.says ? `${num(t.can)} of those cells (${pct(t.can, t.n)}) lie where it can, AT LEAST ${p0(t.lo)} of them FALSE if its empties are right (among branches it tells air less often than where that was measured: there may be far more); by height at least ${BANDS_FT.slice(0, -1).map((_, b) => [b, heldFalse(c.strata, H, { band: b })]).filter(([, q]) => q.n).map(([b, q]) => `${bandName(b)} ${q.says ? p0(q.lo) : 'cannot say'}`).join(', ')}` : 'cannot say'}.`);
  }

  /* THE PRIZE: the lidar's crown standing in air the twin saw empty. */
  const prize = BANDS_FT.slice(0, -1).map(() => [0, 0, 0]);
  for (let f = 0; f < n; f++) if (use[f] && !roof[f]) for (let l = 0; l < nz; l++) { const i = f * nz + l; if (!(base.arrays.mu[i] > 0) || !denies(ev, H.edges, i, thickOf(H.edges, base.arrays.mu[i]))) continue; const p = prize[binOf(BANDS_FT, (G.z0 + (l + 0.5) * G.dz - G.ground[f]) * FT)]; p[0]++; if (all.arrays.mu[i] === 0) p[1]++; if (!ev.flip[i]) p[2]++; }
  const pz = prize.reduce((a, p) => [a[0] + p[0], a[1] + p[1], a[2] + p[2]], [0, 0, 0]);
  out.prize = { cells: pz[0], trimmed: pz[1], sure: pz[2], byBand: prize };
  say(`  THE PRIZE, the lidar's crown in air the twin saw empty: ${num(pz[0])} cells (${num(pz[2])} sure), of which the fused model has emptied ${num(pz[1])} (${pct(pz[1], pz[0])}); by height, there / emptied: ${prize.map((p, b) => `${bandName(b)} ${num(p[0])} / ${num(p[1])}`).join('; ')}.`);

  /* each source, by what is different without it */
  out.idle = idle;
  if (idle.length) say(`  CHANGES NOTHING in the fused model: ${idle.map((k) => WHAT[k]).join('; ')}.`);
  const did = {};
  for (const k of does) {
    const c = changes(models[pairs[k][0]], models[pairs[k][1]], G, ev, use, k === 'structures' || k === 'change' ? sides.built?.solid : null, witness, k === 'change' ? wasSolid : null); out.sources[k] = c; did[k] = c;
    out.corrected[k] = Object.fromEntries(DID.filter((q) => c[q].n).map((q) => [q, corrected(c.strata[q], H)]));
    say(`  ${WHAT[k].toUpperCase()}: it changes ${num(c.put.n + c.taken.n + c.denser.n + c.thinner.n)} cells${c.slivers ? ` (and ${num(c.slivers)} by under ${100 * NOTICED}% of the light through them, not counted)` : ''}.`);
    for (const [q, w] of [['put', 'puts something where there was nothing'], ['taken', 'empties'], ['denser', 'makes denser'], ['thinner', 'makes thinner']]) if (c[q].n) say(`    ${w}: ${c[q].line()}${q === 'put' && c.otherKind ? `; ${num(c.otherKind)} of the right ones are another kind of thing than it says` : ''}.`);
    if (k === 'change') for (const q of ['put', 'taken']) if (c[q].judged) { const d = c[q].net(); say(`      ${q === 'put' ? 'put' : 'emptied'}: right less false ${d.net >= 0 ? '+' : ''}${num(d.net)}${Number.isFinite(d.se) ? `, give or take ${num(2 * d.se)}` : ''}; better in ${d.better} zones, worse in ${d.worse}.`); }
    for (const q of ['put', 'taken']) if (c[q].judged) {
      const row = (o, bins, name) => bins.map((_, b) => { const t = o[`${q}:${b}`]; return t.n ? `${name(b)} ${num(t.wrong)} of ${num(t.judged)} (${num(t.n)} in all)` : null; }).filter(Boolean).join('; ');
      say(`      ${q === 'put' ? 'put' : 'emptied'}, FALSE of those seen by height: ${row(c.band, BANDS_FT.slice(0, -1), bandName)}.`);
      if (ev.near) say(`      and by how far the phone's nearest place was: ${row(c.near, NEAR_FT.slice(0, -1), nearName)}.`);
      say(`      ${q === 'put' ? 'put' : 'emptied'}, WITH WHAT THE TWIN CAN SEE TAKEN OUT: ${trueSaid(out.corrected[k][q], c.strata[q], H)}`);
    }
  }

  /* ALL THE WALKS EMPTIED of the lidar, whichever of their words did it: what two of them say is in neither's own count above */
  if (['boxes', 'seen', 'seenHigh', 'clearHigh'].some((k) => wanted.includes(k))) {
    const c = (did.emptied = changes(base, models.moves || all, G, ev, use, null, witness));
    if (c.taken.n) { out.emptied = c.taken; out.corrected.emptied = corrected(c.strata.taken, H); say(`  ALL THE WALKS EMPTIED OF THE LIDAR, by whatever they saw (${models.moves ? 'the trees where the lidar has them' : 'moved trees with it'}): ${c.taken.line()}.`); say(`      WITH WHAT THE TWIN CAN SEE TAKEN OUT: ${trueSaid(out.corrected.emptied, c.strata.taken, H)}`); }
  }

  /* TWO RECORDS: the cells one has and the other has not are the only evidence of which is the better */
  let than = null;
  if (did.change) {
    const c = did.change;
    than = weigh(c.strata.put, c.strata.taken, H);
    say('  THIS RECORD AGAINST THE ONE IT IS TO REPLACE, by the cells one has and the other has not:');
    if (Math.abs((plants.cellM || 0.3048) - (against.cellM || 0.3048)) > 1e-6) say(`    MIND: this one's boxes are ${((plants.cellM || 0.3048) * FT).toFixed(0)} ft wide and the other's ${((against.cellM || 0.3048) * FT).toFixed(0)}: much of what they differ by is that.`);
    for (const q of ['put', 'taken']) {
      const mine = q === 'put', t = c[q], o = mine ? than.mine : than.theirs, really = (x) => (tells(x) ? (mine ? among(1 - x.p, 1 - x.hi, 1 - x.lo) : among(x.p, x.lo, x.hi)) : 'cannot say');
      if (!t.n) continue;
      const part = (opt, count, name) => Array.from({ length: count }, (_, k) => [k, corrected(c.strata[q], H, { [opt]: k })]).filter(([, x]) => x.n).map(([k, x]) => `${name(k)} ${really(x)} of ${num(x.n)}`).join(', ');
      say(`    ${num(t.n)} cells ${mine ? 'this one has and the other has not' : 'the other has and this one has not'}: the twin saw ${num(t.judged)} of them, ${num(mine ? t.right : t.wrong)} standing and ${num(mine ? t.wrong : t.right)} empty; corrected, ${tells(o) ? `${really(o)} of the ${num(o.can)} it can tell are really there` : 'cannot say'}. By height: ${part('band', NB, bandName)}${H.byReach ? `; by distance: ${part('reach', NN, reachName)}` : ''}.`);
    }
    say(`    CELL BY CELL ${than.says === 'better' ? 'THIS ONE IS THE BETTER' : than.says === 'worse' ? 'THIS ONE IS THE WORSE' : than.says === 'cannot say' ? 'IT CANNOT BE SAID which is the better' : 'THEY ARE NOT TOLD APART'}${than.can ? `: this one is right on ${among(than.right, than.lo, than.hi)} of the ${num(than.can)} cells of ${num(than.n)} that can be told (half would be no difference; ${than.zones} zones)` : ''}.`);
    out.compare = than;
  } else if (against) { say('  THIS RECORD AND THE ONE IT IS TO REPLACE GIVE THE SAME MODEL.'); out.compare = { says: 'the same' }; }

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
  const mv = moveChecks(all, lidar, clumps, G, ev, use), shown = mv.filter((o) => (lockbox === 'only' ? o.lock : lockbox || !o.lock));
  out.moves = shown;
  say(`  WHOLE TREES MOVED: ${mv.length}${mv.length > shown.length ? ` (${mv.length - shown.length} of them in the lock box, not looked at)` : ''}; backed by the twin ${shown.filter((o) => o.says === 'BACKED').length}, against ${shown.filter((o) => o.says === 'AGAINST').length}.`);
  shown.sort((a, b) => b.columns - a.columns).slice(0, 20).forEach((o, i) => say(`    tree ${i + 1}: ${num(o.columns)} lidar columns moved ${o.ft.toFixed(1)} ft: ${o.says}. Cells of it on the twin's plant ${num(o.plantBefore)} -> ${num(o.plantAfter)}, in its empty air ${num(o.airBefore)} -> ${num(o.airAfter)}; of its four sides ${o.sidesSeen} seen, ${o.better} nearer, ${o.worse} farther.`));
  const so = solidOutside(sides.built, roof, G, ev, use); out.solid = so;
  say(`  WALL THE WALKS ADDED OFF THE LIDAR'S ROOFS: ${num(so.added)} sq ft, ${num(so.inside)} within the twin's footprint and 6 in, ${num(so.outside)} PAST IT: ${num(so.air)} where the twin saw air, ${num(so.thing)} where it saw something, ${num(so.unseen)} not seen.${ev.meta.footSqft ? '' : ' (The twin has no footprint: all of it reads as past it.)'}`);
  if (models.structures) { const o = (out.wallsFalse = wallsFalse(all, models.structures, G, ev, use, sides.built, base, (f) => base.arrays.kind?.[f] ?? null)), p = ([a, b]) => `${num(a)} under 8 ft, ${num(b)} over`; say(`    WHERE THE WALLS AND DECKS STAND IN AIR THE TWIN SAW EMPTY: too tall (all it saw in that square is lower) ${p(o.tall)}; under something else (an eave, a limb) ${p(o.under)}; beside a wall in the next square ${p(o.beside)}; by nothing it saw ${p(o.alone)}.`);
    const T = o.squares, at = (v, q) => { const s = v.filter(Number.isFinite).sort((x, y) => x - y); return s.length ? s[Math.round((s.length - 1) * q)].toFixed(1) : '-'; }, three = (v) => [0.2, 0.5, 0.8].map((q) => at(v, q)).join(' / '), by = {}; for (const t of T) (by[t.kind ?? 'none'] ??= []).push(t);
    if (T.length) say(`      The ${num(T.length)} squares too tall or by nothing (20 / 50 / 80%): the walks' top ${three(T.map((t) => t.top))} ft; the highest thing the twin saw there ${three(T.map((t) => t.saw))} (${num(T.filter((t) => t.saw == null).length)} nothing); the lidar's own top there ${three(T.map((t) => t.lidar))}; the share of the square the wall covers ${three(T.map((t) => 100 * t.share))}%. By what the lidar has there: ${Object.entries(by).map(([k, v]) => `${({ 0: 'open', 1: 'building', 2: 'tree', 3: 'solid tree', 4: 'structure' })[k] || k} ${num(v.length)} squares, ${num(v.reduce((a, t) => a + t.cells, 0))} cells, top ${at(v.map((t) => t.top), 0.5)} ft against ${at(v.map((t) => t.saw), 0.5)} seen`).join('; ')}.`); }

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
  const right_ = (m, more = {}) => lightOf(putRight(m, stays, G, ev, use, { fuse: F, models: [all, base, ...(models.change ? [models.change] : [])], ...more }), xy, origin);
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
  /* the light both ways: all the walks did over the lidar alone, and what replacing the record does */
  out.both = {};
  if (at.length && draws) {
    const start = putRight(all, stays, G, ev, use, { fuse: F, models: [all, base, ...(models.change ? [models.change] : [])] }), g = { ...G, ev };
    for (const [k, wo] of [['walks', 'lidar'], ...(did.change ? [['change', 'change']] : [])]) {
      const c = did[k] || changes(models[wo], all, G, ev, use, sides.built?.solid, witness); did[k] = c;
      if (!c.cells.length) continue;
      out.both[k] = bothWays({ wo: models[wo], wi: all, c, H, start, G: g, xy, origin, as: { wi: L.all.as, wo: L[wo].as }, use, draws });
      say(`    BOTH WAYS${k === 'change' ? ', against the record it is to replace' : ''} (${out.both[k].draws} draws of the truth: what the twin saw as it saw it, of the other changed cells as many false as the corrected shares say; it cannot tell ${p0(out.both[k].unsure)} of the ${num(out.both[k].cells)}): ${bothSaid(out.both[k], k === 'change' ? 'this record' : 'the fused model', k === 'change' ? 'the other' : 'the lidar alone')} (${secs()}).`);
    }
  }
  if (roofs) {
    const shown_ = ['all', 'lidar', 'change'].filter((k) => models[k]), o = (out.roofs = roofColumns({ models, shown: shown_, pairs: Object.fromEntries(does.map((k) => [k, pairs[k]])), roof, G, ev, use, H, built: sides.built, wasSolid, sky }));
    if (at.length) { const none = new Uint8Array(n); o.light = Object.fromEntries(shown_.filter((k) => L[k]).map((k) => { const r = lightOf(putRight(models[k], none, G, o.ev, use, { fuse: F, models: shown_.map((q) => models[q]) }), xy, origin); return [k, DAYS.map(([day], d) => ({ day, off: meanGap(L[k].as[d], r[d]), before: out.light[k][d].off }))]; })); }
    roofsSaid(o, { ev, H });
  }
  if (out.light) {
    const a = out.light.all, b = out.light.lidar;
    say(`  IN SHORT, as the twin saw it (bent by what it can see; the card below is not): ${out.sources.boxes ? `of the plant the walks put where the lidar has none, the twin could see ${pct(out.sources.boxes.put.judged, out.sources.boxes.put.n)}, and ${pct(out.sources.boxes.put.wrong, out.sources.boxes.put.judged)} of that is false (20% or less is the mark), by how much it stops ${pct(out.sources.boxes.put.wrongBy, out.sources.boxes.put.wrongBy + out.sources.boxes.put.rightBy)}${out.sources.boxes.put.thin ? ' [THIN: cannot say]' : ''}; ` : ''}the fused model's light on a lawn cell is off by ${a.map((o) => `${p100(o.off)} (${o.day})`).join(' and ')}, the lidar alone's by ${b.map((o) => p100(o.off)).join(' and ')} (20% better is the mark). ${secs()}.`);
  }
  /* ROOFS OVER OPEN AIR by share, only where a trial reads them as such: every other print is as it was */
  const both = F.ROOF_OVER_AIR && F.DECK_UNDER_ROOF ? 1 : 0, D = F.DECK_UNDER_ROOF ? byShare({ F, how: F.ROOF_OVER_AIR, built: sides.built, ground: all.arrays.ground, roof, G, ev, use, under: 'alone' }) : null; let deckSaid = null;
  if (F.DECK_UNDER_ROOF) { const light = out.worth.change?.map((d, i) => ({ farther: d.farther, nearer: d.nearer, off: out.light.all[i].off, before: out.light.change[i].off })); out.decksUnder = D; deckSaid = out.words104 = deckWords(D, light); }
  if (F.ROOF_OVER_AIR) {
    const o = (out.roofsOverAir = byShare({ F, how: F.ROOF_OVER_AIR, built: sides.built, ground: all.arrays.ground, roof, G, ev, use, under: both })), m = fz.roofsOverAir || { cells: 0, opened: 0, stood: 0 }, two = (p) => `${num(p.nearer)} nearer, ${num(p.farther)} farther (summed ${p.by[0].toFixed(1)} and ${p.by[1].toFixed(1)} cells)`;
    say(`  ROOFS OVER OPEN AIR (ROOF_OVER_AIR=${F.ROOF_OVER_AIR}; docs/TWIN-TUNING.md 6.102): ${num(m.cells)} half-metre squares have such a roof in them off the lidar's own; ${num(m.opened)} hold less than the block did, on ${num(m.stood)} the roof stands higher than the block did.${sides.built?.roofs ? '' : ' THIS RECORD HAS NO LAYER THAT SAYS WHICH THEY ARE.'}`);
    if (!o) say('    BY SHARE: not told, the evidence does not say how much of a cell is built.');
    else say(`    BY SHARE, each cell's part of a wall or roof against the twin's: ${num(o.cells)} cells change by ${100 * AIR_ASKS.moved}% or more, the twin tells ${num(o.told)}: ${two(o)}. Under the roofs ${two(o.below)}: where it saw air or a plant ${num(o.empty[0])} nearer and ${num(o.empty[1])} farther, where something built ${num(o.built[0])} and ${num(o.built[1])} (there only too little is a fault). The roofs' own layer ${two(o.slab)}. Better in ${o.zones[0]} places 8 m wide, worse in ${o.zones[1]}; without the one that came nearer most ${num(o.without[0])} and ${num(o.without[1])}.`);
    const c = did.change, light = out.worth.change?.map((d, i) => ({ farther: d.farther, nearer: d.nearer, off: out.light.all[i].off, before: out.light.change[i].off })), W = (out.words102 = both ? pairWords(roofWords(o, c, light, lockbox === 'only'), deckSaid) : roofWords(o, c, light, lockbox === 'only')), k = AIR_ASKS;
    say(`    THE WORDS OF 6.102${both ? ' ASKED OF BOTH SWITCHES TOGETHER (a pass is of the PAIR only, and none where the decks\' own cells fail)' : ''}: ${Object.entries(W).map(([a, b]) => `${a} ${b}`).join(', ')}. ${lockbox === 'only' ? `R5: the emptied, ${k.box} told or more and right ${k.empties[1]} times false (${num(c?.taken.right ?? 0)} right, ${num(c?.taken.wrong ?? 0)} false), and by share nearer ${k.times} times farther.` : `R1: the emptied, ${k.empties[0]} told or more and right ${k.empties[1]} times false (${num(c?.taken.right ?? 0)} right, ${num(c?.taken.wrong ?? 0)} false). R2: by share, ${k.told} nearer or farther at least and in ${k.places} places, nearer ${k.times} times farther, also without the place that came nearer most, and under the roofs the built that went farther a quarter at most of the empty that came nearer. R3: the light, the lawn farther no more than nearer and a cell's error not up by ${k.light}.`}${against ? '' : ' (Nothing was set beside it: the words want itself=1.)'}`);
  }
  /* A DECK UNDER A CEILING by share, only where a trial reads it */
  if (F.DECK_UNDER_ROOF) {
    const m = fz.decksUnderCeilings || { cells: 0, laid: 0, opened: 0, roof: 0, noRoof: 0, lidars: 0 }, two = (p) => `${num(p.nearer)} nearer, ${num(p.farther)} farther (summed ${p.by[0].toFixed(1)} and ${p.by[1].toFixed(1)} cells)`;
    say(`  A DECK UNDER A CEILING (DECK_UNDER_ROOF=${F.DECK_UNDER_ROOF}; docs/TWIN-TUNING.md 6.104): ${num(m.cells)} half-metre squares have such boards in them off the lidar's own roofs; laid in ${num(m.laid)}; ${num(m.opened)} hold less than the block did; the ceiling stands over ${num(m.roof)}, let go on ${num(m.noRoof)} where nobody knows its height; ${num(m.lidars)} on a lidar roof, left as they are.${sides.built?.decks ? '' : ' THIS RECORD HAS NO LAYER THAT SAYS WHICH THEY ARE.'}`);
    if (!D) say('    BY SHARE: not told, the evidence does not say how much of a cell is built.');
    else say(`    BY SHARE, those cells alone, the boards' own layer left out${both ? ', against the roofs over open air by themselves' : ''}: ${num(D.cells)} cells change by ${100 * AIR_ASKS.moved}% or more, the twin tells ${num(D.told)}: ${two(D)}. Under the ceilings ${two(D.below)}: where it saw air or a plant ${num(D.empty[0])} nearer and ${num(D.empty[1])} farther, where something built ${num(D.built[0])} and ${num(D.built[1])}. The ceilings' own layer ${two(D.slab)}. Better in ${D.zones[0]} places 8 m wide, worse in ${D.zones[1]}. The boards' own layer, in no count: of ${num(D.boards.cells)} the twin tells ${num(D.boards.told)}, built ${num(D.boards.built)}, air or a plant ${num(D.boards.empty)}.`);
    say(`    THE WORDS OF 6.104: ${Object.entries(deckSaid).map(([a, b]) => `${a} ${b}`).join(', ')}.${lockbox === 'only' ? ' (The lock box alone: 6.104 asks D1 and D2 of it, walls_split.py; these are told only.)' : ''} D4: ${DECK_ASKS.told} nearer or farther at least and in ${DECK_ASKS.places} places, nearer ${AIR_ASKS.times} times farther, and the built that went farther a quarter at most of the empty that came nearer. D5: the light${both ? ' of both switches' : ''}, the lawn farther no more than nearer and a cell's error not up by ${AIR_ASKS.light}.${against ? '' : ' (Nothing was set beside it: the words want itself=1.)'}`);
  }
  out.astray = astray(H);
  const rfSeen = rf[1] + rf[2] + rf[3], mind = [out.astray > 0.6 ? `it calls air what every model holds nearly as often as open air (${p0(out.astray)} as often), so it may be misplaced, or blind` : null, ev.meta.placed === false ? 'the twin\'s place on the map is not to be trusted by its own word' : null, rfSeen >= 100 && rf[EMPTY] > 0.05 * rfSeen ? `${pct(rf[EMPTY], rfSeen)} of the inside of the lidar's roofs reads as empty air, so the twin may be misplaced` : null,
    ev.meta.met?.includes(false) ? 'a capture\'s own calibration of its empty air was not met, and every "false" rests on that' : null].filter(Boolean);
  out.card = cardOf({ out, did, H, held, than, against: !!against, mind });
  for (const s of out.card) say(s);
  return out;
}

const LITTLE = 0.2;                                          // a share spoken for by fewer of the cells than this says so on the card
/** The lines worth reading: eight at the most, plain words, "cannot say" where that is so. */
function cardOf({ out, did, H, held, than, against, mind = [] }) {
  const card = [`  THE CARD: with how often the twin can say each thing taken out; the bounds hold the truth 95 times in 100 if the changed cells are as easily seen as the rest.${mind.length ? ` MIND: ${mind.join('; ')}.` : ''}`];
  const where = BANDS_FT.slice(0, -1).map((_, b) => { let ok = 0, n = 0; for (let v = 0; v < NV; v++) for (let e = 0; e < (H.byReach ? NN : 1); e++) { const x = v * NS + b * NN + e, m = H.sum(H.plain, PLANTS, [x], 0) + H.sum(H.plain, AIR, [x], 0); n += m; if (H.pair(PLANTS_W, x).good) ok += m; } return [b, n ? ok / n : 0]; });
  card.push(`    WHERE IT CAN TELL BOTH empty air and standing plant, of the cells some look reached: ${where.map(([b, v]) => `${bandName(b)} ${v ? p0(v) : 'nowhere'}`).join('; ')}.`);
  const line = (name, S) => { if (!S?.n) return; const o = corrected(S, H), cover = o.can / o.n; card.push(`    ${name} (${num(S.n)} cells): ${!tells(o) || o.zones < 8 ? `cannot say${o.seen ? ` (${num(o.seen)} seen where it can tell, in ${o.zones} zones)` : ''}` : `${cover < LITTLE ? 'CANNOT SAY OF NEARLY ALL OF THEM: ' : ''}${among(o.p, o.lo, o.hi)} FALSE of the ${p0(cover)} it can tell, by how much they stop ${among(o.pBy, o.loBy, o.hiBy)}; of all, ${ofAll(o)}`}.`); };
  line('Plant the walks put', did.boxes?.strata.put);
  line('Air the walks emptied', did.emptied?.strata.taken);
  line('Walls and decks the walks put', did.structures?.strata.put);
  card.push(`    All it holds: ${['all', 'lidar'].map((k) => `${k === 'all' ? 'the fused model' : 'the lidar alone'} ${held[k].says ? `at least ${p0(held[k].lo)} FALSE of the ${p0(held[k].can / held[k].n)} it can tell` : 'cannot say'}`).join('; ')} (if its empties are right; the gaps among branches it can hardly tell).`);
  const light = (o, mine, other) => o.days.map(({ day, right: r, false: f, all }) => { const g = [r, f].filter(Boolean).map((q) => q.gain), lo = Math.min(...g.map((x) => x[1])), hi = Math.max(...g.map((x) => x[2])); if (Math.max(Math.abs(lo), Math.abs(hi)) < 0.0025) return `${day} no difference to speak of (under a quarter of a point either way)`; return `${day} ${lo > 0 ? `${mine} is the nearer` : hi < 0 ? `${other} is the nearer` : 'cannot say which is nearer'} (a cell's error ${lo > 0 ? 'less' : hi < 0 ? 'more' : 'between less'} by ${lo > 0 ? `${p100(lo)} to ${p100(hi)}` : hi < 0 ? `${p100(-hi)} to ${p100(-lo)}` : `${p100(hi)} and more by ${p100(-lo)}`}; nearer for sure on ${p100(all.nearer)}% of the lawn, farther on ${p100(all.farther)}%)`; }).join('; ');
  if (out.both.walks) card.push(`    The lawn's light both ways: ${light(out.both.walks, 'the fused model', 'the lidar alone')}.`);
  if (out.roofs?.columns) card.push(`    On the lidar's roof columns, solid cells in air seen empty: ${Object.entries(out.roofs.models).map(([k, m]) => `${{ all: 'the fused model', lidar: 'the lidar alone', change: 'the other' }[k]} ${num(m.solid.wrong)} of ${num(m.solid.judged)} seen`).join(', ')}${out.roofs.weigh ? `; cell by cell there this one is ${out.roofs.weigh.says}` : ''}.`);
  if (against) card.push(`    AGAINST THE RECORD IT IS TO REPLACE: ${!than ? 'the same model' : `cell by cell ${than.says === 'better' ? 'BETTER' : than.says === 'worse' ? 'WORSE' : than.says}${/^(better|worse)$/.test(than.says) && than.can < LITTLE * than.n ? ' WHERE IT CAN TELL, WHICH IS LITTLE' : ''}${than.says === 'cannot say' ? ` (${num(than.seen)} of the ${num(than.n)} cells seen where it can tell, in ${than.zones} zones)` : `, right on ${among(than.right, than.lo, than.hi)} of what can be told, ${p0(than.can / than.n)} of the ${num(than.n)} cells`}${out.both.change ? `; the light: ${light(out.both.change, 'this one', 'the other')}` : ''}`}.`);
  return card;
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
  /* shaved by a sky that sees through one cell of the wall: that cell goes, nothing else, and it is judged */
  { const log = console.log, sky = new Uint8Array(G.w * G.h * G.nz); console.log = () => {}; let a, b; try { a = await score({ G, ev, plants, sky, draws: 0 }); sky.fill(100); b = await score({ G, ev, plants, sky, draws: 0 }); } finally { console.log = log; }
    assert.equal(a.compare.says, 'the same', 'a sky that sees through nothing shaves nothing'); assert.ok(b.sources.change.taken.n > 0 && b.sources.change.put.n === 0, 'a sky that sees through all of it leaves nothing but the roofs'); }
  const log = console.log; let o, gone; console.log = () => {}; try { o = await score({ G, ev, plants, only: ['structures'], draws: 0 }); gone = await score({ G, ev, plants: { ...plants, structures: null }, against: plants, only: ['seenHigh'], draws: 0 }); } finally { console.log = log; rmSync(dir, { recursive: true }); }
  /* THE LIDAR'S ROOF COLUMNS BY THEMSELVES (--roofs out): the roof that is none, 13 by 13 ft, 3 layers the twin can say of. Nothing else in the score sees it; a changed number of fuse.js (the record beside itself) is seen there and there
     alone; what the twin has as built only for lying inside walls is not counted; and every other line stays as it was */
  {
    const all = [], count = [], plain = [], byWalls = { ...ev, verdict: Uint8Array.from(ev.verdict), built: Uint8Array.from(ev.verdict, (v) => (v === BUILT ? 100 : 0)) }; let q, p, w;
    for (let f = 0; f < m; f++) { const e = ((f % G.w) + 0.5) / 2 - W / 2, nn = H / 2 - (((f / G.w) | 0) + 0.5) / 2; if (e > 8 && e < 9 && nn > -4 && nn < 0) byWalls.verdict.fill(BUILT, f * nz + 1, f * nz + 4); }
    console.log = (s) => plain.push(s); try { p = await score({ G, ev, plants, only: ['structures'], draws: 0 }); console.log = (s) => all.push(s); q = await score({ G, ev, plants, only: ['structures'], draws: 0, roofs: true });
      console.log = (s) => count.push(s); w = await score({ G, ev: byWalls, plants, against: plants, only: ['seenHigh'], draws: 0, roofs: true, set: { UNBUILT_BY_LOOK: 0 } }); } finally { console.log = log; }
    const bare_ = ({ at, roofs, card, ...rest }) => JSON.stringify(rest);
    const cut = (a) => a.filter((s) => !/ROOF COLUMNS|roof columns|columns|^ {6}(puts|empties|makes)|^ {4}(the fused model|the lidar alone): [\d,]+ cells|^ {6}as solid/.test(s)).map((s) => s.replace(/\(?\d+ s\)?/g, '')), same_ = cut(plain).filter((s) => !cut(all).includes(s));
    assert.ok(same_.length === 0 && !plain.some((s) => /ROOF COLUMNS/.test(s)) && p.roofs === undefined && bare_(q) === bare_(p), `the roofs' table changes another number: ${JSON.stringify(same_)}`);
    assert.equal(q.models.lidar.has.wrong, 0, 'the lidar\'s false roof is seen by no other count');
    assert.ok(q.roofs.models.lidar.solid.wrong === 192 && q.roofs.models.all.solid.n === 0 && q.roofs.models.all.has.wrong === 0, `a lidar roof that is none, in its own table: ${JSON.stringify([q.roofs.models.lidar.solid, q.roofs.models.all.solid, q.roofs.models.all.has])}`);
    assert.ok(w.roofs.left === 48 && w.roofs.models.lidar.solid.wrong === 144 && w.roofs.changes.change.put.wrong === 144 && w.roofs.changes.change.put.right === 0 && w.fused.notBuilt === 64, `and the shrub the rule left in its place until UNBUILT_BY_LOOK, put back by that switch: ${JSON.stringify([w.roofs.left, w.roofs.models.lidar.solid, w.roofs.changes.change?.put, w.roofs.changes.change?.taken, w.fused.notBuilt])}`);
    assert.ok([...all, ...count].every((s) => s.length < 890) && count.some((s) => /SWITCHED ON in the fusing: BUILT_OVER_LIDAR=2/.test(s)) && w.card.length <= 9 && w.card.some((s) => /roof columns/.test(s)), 'its lines');
    assert.deepEqual(setOf('roofs=1,itself=1,air_under_roof=1'), { set: { AIR_UNDER_ROOF: '1' }, roofs: true, itself: true }); assert.deepEqual(setOf(null), { set: null, roofs: false, itself: false }); assert.deepEqual(setOf('roofs=1'), { set: null, roofs: true, itself: false });
    if (process.argv.includes('--show')) for (const s of count.filter((s) => /SWITCHED|ROOF COLUMNS|COLUMNS|columns|as solid/.test(s))) console.log(s);
  }
  const c = o.sources.structures;
  assert.ok(c.put.right > 90 && c.put.wrong === 0 && c.taken.right > 150 && c.taken.wrong === 0, `a shed rightly added, and a roof that is none rightly taken away: ${JSON.stringify([c.put, c.taken, c.thinner])}`);
  { const t = gone.sources.change.taken; assert.ok(t.right === 0 && t.wrong === c.put.right && gone.compare.says !== 'better', `a true shed taken away, rims and all: ${JSON.stringify([t, c.put.right])}`); }
  assert.ok(o.solid.outside < 0.1 * o.solid.added, `a wall drawn on whole square feet is no bulge: ${JSON.stringify(o.solid)}`);
  for (const q of [0, 1]) {
    assert.ok(o.worth.structures[q].nearer > 0.04 && o.worth.structures[q].farther < 0.3 * o.worth.structures[q].nearer, `what a true shed is worth on the lawn: ${JSON.stringify(o.worth.structures[q])}`);
    assert.ok(o.light.lidar[q].off > 1.5 * o.light.all[q].off, `the lidar alone, without the shed and with the roof that is none: ${o.light.lidar[q].off}, fused ${o.light.all[q].off}`);
  }
}

/**
 * A LOT WHERE THE TWIN SEES PLANT TEN TIMES MORE EASILY THAN EMPTY AIR, 112 x 96 m: woods, hedges the lidar has (half of
 * them gone), and what the walks drew: `shrubs`, each true or false, on open ground, and part of the woods. `clears`: the
 * hedges the walks say are open, some of them wrongly. Everything is known, cell by cell.
 */
function madeLot(seed = 5) {
  const W = 112, H = 96, nz = 9, cm = 0.3048, origin = [-1, 41], cell = 1 / mercScale(41), [ox, oy] = toMerc(origin), r = rng(seed), n = W * H, taken = new Uint8Array(n);
  const mu = new Float32Array(n * nz), muOn = new Float32Array(n * nz), kind = new Uint8Array(n), woods = [], hedges = [], shrubs = [];
  /* a free place for a x b m, a metre from everything */
  const place = (a, b) => { for (let t = 0; t < 400; t++) { const c = 2 + Math.floor(r() * (W - a - 4)), q = 2 + Math.floor(r() * (H - b - 4)); let free = true; for (let y = q - 1; y <= q + b && free; y++) for (let x = c - 1; x <= c + a; x++) if (taken[y * W + x]) { free = false; break; } if (!free) continue; for (let y = q; y < q + b; y++) for (let x = c; x < c + a; x++) taken[y * W + x] = 1; return { c, r: q, a, b }; } return null; };
  const paint = (p, z0, z1, k) => { for (let y = p.r; y < p.r + p.b; y++) for (let x = p.c; x < p.c + p.a; x++) { kind[y * W + x] = k; for (let l = z0; l < z1; l++) { mu[(y * W + x) * nz + l] = 0.3; muOn[(y * W + x) * nz + l] = 0.8; } } };
  for (let k = 0; k < 30; k++) { const p = place(8 + Math.floor(r() * 5), 7 + Math.floor(r() * 4)); if (p) { woods.push({ ...p, z: [2, 8] }); paint(p, 2, 8, 2); } }
  for (let k = 0; k < 60; k++) { const p = place(6, 3); if (p) { hedges.push({ ...p, z: [0, 2], there: k % 2 === 0, clear: k % 2 === 1 || k % 6 === 0 }); paint(p, 0, 2, 0); }      /* no tree: never moved */ }
  for (let k = 0; k < 420; k++) { const p = place(3, 2 + (k % 2)); if (p) shrubs.push({ ...p, z: k % 3 ? [0, 3] : [3, 6], there: k % 10 < 7 }); }
  const lidar = { meta: { v: 1, at: 'x', grid: { w: W, h: H, x0: ox - (W / 2) * cell, y1: oy + (H / 2) * cell, cell, cellY: cell, lat: 41 }, layers: { z0: 100, dz: 1, nz }, fences: [] }, arrays: { ground: new Float32Array(n).fill(100), kind, top: new Float32Array(n).fill(NaN), mu, muOn } };
  /* boxes of a foot over things of whole metres, and only those wholly inside them */
  const boxes = (list) => list.flatMap((p) => { const e0 = p.c - W / 2, n0 = H / 2 - p.r - p.b, out = []; for (let i = Math.ceil(e0 / cm); (i + 1) * cm <= e0 + p.a; i++) for (let j = Math.ceil(n0 / cm); (j + 1) * cm <= n0 + p.b; j++) out.push([i, j, p.z[0] * 10, p.z[1] * 10]); return out; });
  const i0 = -Math.ceil(W / 2 / 0.6096), sw = -2 * i0, clearTo = new Uint8Array(sw * sw).fill(255);
  for (const p of hedges) if (p.clear) for (let q = 0; q < sw * sw; q++) { const x = (i0 + (q % sw) + 0.5) * 0.6096 + W / 2, y = H / 2 - (i0 + ((q / sw) | 0) + 0.5) * 0.6096; if (x > p.c - 0.5 && x < p.c + p.a + 0.5 && y > p.r - 0.5 && y < p.r + p.b + 0.5) clearTo[q] = 24; }
  const seen = { cellM: 0.6096, i0, j0: i0, w: sw, h: sw, capDm: 24, notSeen: 255, enc: 'zlib+base64', clearTo: deflateSync(Buffer.from(clearTo)).toString('base64') };
  const record = (keep) => ({ v: 1, cellM: cm, boxes: [...boxes(shrubs.filter(keep)), ...boxes(woods.map((p) => ({ ...p, c: p.c + 1, r: p.r + 1, a: p.a - 2, b: p.b - 2, z: [2, 6] })))], walk: '1796083200000', at: '2026-12-01T00:00:00Z', seen });
  /* the truth on the half-metre cells: 1 a thing the lidar has, 2 a shrub only the walks drew */
  const truth = new Uint8Array(4 * n * nz), fill = (p, v = 1) => { for (let y = 2 * p.r; y < 2 * (p.r + p.b); y++) for (let x = 2 * p.c; x < 2 * (p.c + p.a); x++) for (let l = p.z[0]; l < p.z[1]; l++) truth[(y * 2 * W + x) * nz + l] = v; };
  for (const p of [...woods, ...hedges.filter((q) => q.there)]) fill(p);
  for (const p of shrubs) if (p.there) fill(p, 2);
  const lawn = new Uint8Array(4 * n); for (let y = 0; y < 2 * H; y++) for (let x = 0; x < 2 * W; x++) if (x > 70 && x < 150 && y > 60 && y < 130 && (x + 5 * y) % 23 === 0) lawn[y * 2 * W + x] = 1;
  return { lidar, origin, lawn, record, truth, shrubs };
}

/** What a twin sees of it: each lump of a metre told by chance, `d1` of what stands and `d0` of the air near the walks' path, a quarter of that far off; some zones better, some worse. `shrub`: of the shrubs, if they are seen better than the rest. d1 = 0: everything. */
function lotEvidence(G, Y, { d1 = 0, d0 = 0, shrub = d1, seed = 1 } = {}) {
  const { w, h, nz } = G, n = w * h, r = rng(seed), ev = { meta: { footSqft: 0 }, verdict: new Uint8Array(n * nz), flip: new Uint8Array(n * nz), why: new Uint8Array(n * nz).fill(2), fill: new Uint8Array(n * nz).fill(16), zone: new Uint16Array(n), fold: new Uint8Array(n), foot: new Uint8Array(n), ground: new Float32Array(n).fill(NaN), near: new Float32Array(n) };
  const good = Array.from({ length: 40 * 40 }, () => Math.exp(0.5 * Math.sqrt(-2 * Math.log(1 - r())) * Math.cos(2 * Math.PI * r()))), lump = new Float32Array(((w >> 1) + 1) * ((h >> 1) + 1) * nz).map(() => r());
  for (let f = 0; f < n; f++) {
    const x = f % w, y = (f / w) | 0; ev.zone[f] = (y >> 4) * 40 + (x >> 4); ev.fold[f] = ((x >> 4) * 7 + (y >> 4) * 3) % 5 === 0 ? LOCK_FOLD : ((x >> 4) + (y >> 4)) % 3; ev.near[f] = Math.abs(((x + 24) % 72) - 36) / 2.6;
    const see = d1 ? good[ev.zone[f]] * (ev.near[f] < 10 ? 1 : 0.25) : 1;
    for (let l = 0; l < nz; l++) { const i = f * nz + l, t = Y.truth[i]; if (!d1 || lump[((y >> 1) * (w >> 1) + (x >> 1)) * nz + l] < see * (t === 2 ? shrub : t ? d1 : d0)) ev.verdict[i] = t ? PLANT : EMPTY; }
  }
  return ev;
}

/**
 * FALSE PLANT LIES BESIDE THE TRUE, WHERE AIR IS HARD TO TELL. Blocks all models hold, blocks only the walk has (all true), and round
 * half of those a false rim; open air is told 30 times in 100, air beside a block 6. Weighed as open air the rim would read a
 * quarter as large as it is. And a wall drawn within what the twin can tell: right to put, so false to take away.
 */
function besideTest(assert) {
  const w = 192, h = 160, nz = 3, G = { w, h, nz, z0: 0, dz: 1, ground: new Float32Array(w * h) }, N = w * h * nz, r = rng(4), roof = new Uint8Array(w * h), out = [];
  const lidar = new Float32Array(N), walk = new Float32Array(N), truth = new Uint8Array(N), paint = (a, c, q, k, v) => { for (let y = q; y < q + k; y++) for (let x = c; x < c + k; x++) for (let l = 0; l < nz; l++) a[(y * w + x) * nz + l] = v; };
  for (let q = 4; q + 12 < h; q += 16) for (let c = 4; c + 12 < w; c += 16) { const t = Math.floor(r() * 3); paint(truth, c + 2, q + 2, 6, 1); if (t === 0) { paint(lidar, c + 2, q + 2, 6, 1); paint(walk, c + 2, q + 2, 6, 1); } else { if (t === 1) paint(walk, c + 1, q + 1, 8, 1); paint(walk, c + 2, q + 2, 6, 1); } }
  const models = { a: { arrays: { mu: lidar } }, b: { arrays: { mu: walk } } }, by = grown(truth, w, h, nz, 2, 1), use = new Uint8Array(w * h).fill(1);
  let F = 0, all = 0; for (let i = 0; i < N; i++) if (walk[i] && !lidar[i]) { all++; if (!truth[i]) F++; }
  for (let seed = 1; seed < 9; seed++) {
    const d = rng(seed), ev = { meta: {}, verdict: Uint8Array.from(truth, (t, i) => (d() < (t ? 0.5 : by[i] ? 0.06 : 0.3) ? (t ? PLANT : EMPTY) : NOT_SEEN)), flip: new Uint8Array(N), why: new Uint8Array(N).fill(2), foot: new Uint8Array(w * h), fold: new Uint8Array(w * h), near: null, most: null, zone: Uint16Array.from({ length: w * h }, (_, f) => ((f / w) >> 4) * 16 + ((f % w) >> 4)) };
    const say_ = (e) => corrected(changes(models.a, models.b, G, e, use).strata.put, howOften({ models, roof, G, ev: e, use, draws: 100 })), one = say_({ ...ev, beside: besideOf(models, G, ev, use) }), old = say_(ev);
    out.push([one.p, old.p, one.lo <= F / all && F / all <= one.hi]);
  }
  const at = (k) => mean(out.map((q) => q[k])), T = F / all;
  assert.ok(Math.abs(at(0) - T) < 0.15 * T && at(1) < 0.4 * T && out.filter((q) => q[2]).length >= 7, `a false rim beside true plant: ${at(0)}, weighed as open air ${at(1)}, the truth ${T}, ${JSON.stringify(out)}`);
}

/** THE TWIN'S SIGHT TAKEN OUT: the shares, two records, and the light, on that lot. */
async function sightTest(assert, show) {
  const Y = madeLot(), dir = mkdtempSync(join(tmpdir(), 'lot-')), A = Y.record(() => true);
  await writeGrid(dir, Y.lidar, Y.origin, Y.lawn, A); const G = await readGrid(dir); rmSync(dir, { recursive: true });
  const lines = [], quiet = async (o) => { const log = console.log; console.log = (q) => lines.push(q); try { return await score({ G, need: 1, only: ['boxes', 'seen'], ...o }); } finally { console.log = log; } };
  /* what a twin that sees everything says of the walks' record is the truth; the others see six in ten of what stands and six in a hundred of the air */
  const everything = lotEvidence(G, Y), sees = { d1: 0.6, d0: 0.06 }, T = await quiet({ ev: everything, plants: A, draws: 0 }), O = await quiet({ ev: lotEvidence(G, Y, { ...sees, seed: 3 }), plants: A, draws: 4 });
  const holds_ = (o, t, what) => assert.ok(o.says && o.lo <= t && t <= o.hi, `${what}: ${JSON.stringify([o.p, o.lo, o.hi])}, the truth ${t}`);
  for (const [k, q] of [['boxes', 'put'], ['seen', 'taken']]) {
    const t = T.sources[k][q], truth = t.wrong / t.judged, r = O.sources[k][q], raw = r.wrong / r.judged, c = O.corrected[k][q];
    assert.ok(truth > 0.2 && truth < 0.35, `the lot's own ${k}: ${truth}`);
    assert.ok(q === 'put' ? raw < 0.35 * truth : raw > 2 * truth, `the raw share of ${k} should be bent: ${raw}, the truth ${truth}`);
    holds_(c, truth, `the corrected share of ${k}`); assert.ok(c.hi - c.lo < 0.6 && Math.abs(c.p - truth) < 0.12 && c.can < 0.95 * c.n && c.can > 0.3 * c.n, `${k}: ${JSON.stringify([c.p, truth, c.can, c.n])}`);
  }
  { const t = T.models.lidar.has.wrong / T.models.lidar.has.judged, q = O.corrected.lidar; assert.ok(q.says && q.lo > 0.2 * t && q.lo <= t, `the least that is false of all the lidar holds: ${q.lo}, the truth ${t}`); }
  /* the light: the errors of both models against the true yard's lie between what the draws give, and "put right" alone makes the fused model look far too good */
  for (const [d, o] of O.both.walks.days.entries()) for (const [k, m] of [['all', 'wi'], ['lidar', 'wo']]) {
    const t = T.light[k][d].off, all = [o.right[m], o.false[m]].flat();
    assert.ok(t >= 0.9 * Math.min(...all) && t <= 1.1 * Math.max(...all), `the light both ways, ${k}: ${t}, drawn ${JSON.stringify(all)}`);
    if (k === 'all') assert.ok(O.light.all[d].off < 0.4 * t, `the light put right should be bent: ${O.light.all[d].off}, the truth ${t}`);
  }
  assert.ok(O.card.length <= 8 && O.card.every((q) => q.length < 890), 'the card');
  /* TWO RECORDS, on the card: the better one drops 11 in 12 of the false shrubs and 1 in 12 of the true. By what the twin saw of them it lost more than it won */
  let nT = 0, nF = 0; const no = new Map(Y.shrubs.map((p) => [p, p.there ? nT++ : nF++])), drops = (t, f) => Y.record((p) => !(p.there ? t : f)(no.get(p)));
  const better = drops((k) => k % 12 === 0, (k) => k % 12 > 0), worse = drops((k) => k % 3 === 0, (k) => k % 12 === 0), like = drops((k) => k % 14 < 3, (k) => k % 2 === 0), ofTwo = { ev: lotEvidence(G, Y, { ...sees, seed: 5 }), against: A, only: ['seenHigh'] };
  {
    const o = await quiet({ ...ofTwo, plants: better, draws: 2 }), t = o.sources.change.taken, w = await quiet({ ...ofTwo, ev: everything, plants: better, draws: 0 }), truth = w.sources.change.taken.right / w.sources.change.taken.judged;
    assert.ok(t.wrong > 1.2 * t.right && truth > 0.75, `the raw count should call the better record worse: ${t.right} right, ${t.wrong} false, truly right on ${truth}`);
    assert.ok(o.compare.says !== 'worse' && o.compare.right > 0.5 && o.compare.lo <= truth && truth <= o.compare.hi, `the better record: ${JSON.stringify([o.compare.right, o.compare.lo, o.compare.hi])}, the truth ${truth}`);
    assert.ok(o.both.change.days.every((q) => q.right.gain[0] + q.false.gain[0] > 0), `its light: ${JSON.stringify(o.both.change)}`);
    assert.equal((await quiet({ ...ofTwo, plants: A, against: Y.record(() => true), draws: 0 })).compare.says, 'the same', 'a record against itself');
  }
  /* a twin that hardly ever tells open air cannot say, and says so */
  const blind = await quiet({ ev: lotEvidence(G, Y, { d1: 0.5, d0: 0.004, seed: 5 }), plants: A, draws: 2 });
  assert.ok(!blind.corrected.boxes.put.says && blind.card.some((q) => /Plant the walks put.*cannot say/.test(q)) && blind.both.walks.unsure > 0.6, `a twin that cannot tell the air: ${JSON.stringify(blind.corrected.boxes.put)}`);
  for (const q of lines) assert.ok(q.length < 890, 'a line too long for the log');
  /* OVER MANY SUCH TWINS the truth lies in the bounds as often as they say; the better record is called better and the worse one worse, or not told apart, never the other way about; and one that drops as many true shrubs as false is not told apart */
  const F = FUSE, grid = F.fusedGrid(G.lidar.meta), sides = await sidesOf(A, Y.origin, grid), fused = (name, p) => fuseAs(name, G.lidar, p, Y.origin, sides, F, F), models = { all: fused('all', A), lidar: fused('lidar', A) }, none = new Uint8Array(G.w * G.h), witness = witnessOf([[A, Y.origin, sides]], G, grid, () => 100);
  const recs = [['better', fused('all', better)], ['worse', fused('all', worse)], ['like', fused('all', like)]], called = { better: {}, worse: {}, like: {} }; let miss = 0, asked = 0, off = 0;
  for (let seed = 10; seed < 22; seed++) {
    const ev = lotEvidence(G, Y, { ...sees, seed }), use = Uint8Array.from(ev.fold, (f) => (f !== LOCK_FOLD ? 1 : 0)); ev.beside = besideOf(models, G, ev, use);
    const H = howOften({ models, witness, roof: none, G, ev, use, seed, draws: 200 });
    const c = changes(models.lidar, models.all, G, ev, use, null, witness), t = changes(models.lidar, models.all, G, everything, use, null, witness);
    for (const q of ['put', 'taken']) { const o = corrected(c.strata[q], H), truth = t[q].wrong / t[q].judged; asked++; if (!(o.says && o.lo <= truth && truth <= o.hi)) miss++; else off += o.p - truth; }
    for (const [name, m] of recs) { const d = changes(models.all, m, G, ev, use, null, witness), o = weigh(d.strata.put, d.strata.taken, H); called[name][o.says] = (called[name][o.says] || 0) + 1; }
  }
  /* and a twin that sees plant and air alike has nothing taken out: the share as seen and the corrected one are the same */
  {
    const ev = lotEvidence(G, Y, { d1: 0.4, d0: 0.4, seed: 30 }), use = Uint8Array.from(ev.fold, (f) => (f !== LOCK_FOLD ? 1 : 0)), H = howOften({ models, witness, roof: none, G, ev, use, draws: 100 }), c = changes(models.lidar, models.all, G, ev, use, null, witness);
    for (const q of ['put', 'taken']) { const o = corrected(c.strata[q], H), raw = c[q].wrong / c[q].judged; assert.ok(Math.abs(o.p - raw) < 0.1 && o.can > 0.98 * o.n, `a twin that sees both alike, ${q}: as seen ${raw}, corrected ${o.p}`); }
  }
  /* A TWIN THAT SAYS HOW SURE ITS EMPTY IS: hedges stopping 26% of the light a metre are shown gone where 20% is the most that
     could be left; where 40% is they are not, and cannot be told; and where half its empty cells are the one and half the other, the corrected share takes it into account */
  {
    const base_ = lotEvidence(G, Y, { ...sees, seed: 31 }), use = Uint8Array.from(base_.fold, (f) => (f !== LOCK_FOLD ? 1 : 0)), dice = rng(9), half = Uint8Array.from({ length: base_.verdict.length }, () => (dice() < 0.5 ? 20 : 40));
    const of = (most, mark) => { const ev = { ...base_, ...(most ? { most, meta: { mark } } : {}) }, c = changes(models.lidar, models.all, G, ev, use, null, witness); return { c, o: corrected(c.strata.taken, howOften({ models, witness, roof: none, G, ev, use, draws: 100 })) }; };
    const flat = (v) => new Uint8Array(base_.verdict.length).fill(v), plain = of(null), clear = of(flat(20), 0.2), dim = of(flat(40), 0.4), mixed = of(half, 0.4), t = changes(models.lidar, models.all, G, everything, use, null, witness).taken, truth = t.wrong / t.judged;
    assert.ok(plain.c.taken.right > 60 && clear.c.taken.right === plain.c.taken.right && Math.abs(clear.o.p - plain.o.p) < 1e-9 && dim.c.taken.right === 0 && dim.c.taken.wrong === plain.c.taken.wrong && !dim.o.says, `how sure an empty cell is: ${[plain, clear, dim].map((q) => q.c.taken.right)}`);
    assert.ok(mixed.c.taken.right < 0.7 * plain.c.taken.right && mixed.o.says && mixed.o.lo <= truth && truth <= mixed.o.hi && Math.abs(mixed.o.p - plain.o.p) < 0.2, `empty cells of two kinds: ${JSON.stringify([mixed.c.taken.right, plain.c.taken.right, mixed.o.p, plain.o.p, truth])}`);
  }
  /* one that sees the walks' own shrubs far better than what the rate is measured on: the two cannot add up, it says so, and the truth is still in the bounds */
  for (const seed of [40, 41, 42]) {
    const ev = lotEvidence(G, Y, { d1: 0.12, shrub: 0.6, d0: 0.06, seed }), use = Uint8Array.from(ev.fold, (f) => (f !== LOCK_FOLD ? 1 : 0)), H = howOften({ models, witness, roof: none, G, ev, use, draws: 100 }), o = corrected(changes(models.lidar, models.all, G, ev, use, null, witness).strata.put, H);
    const t = changes(models.lidar, models.all, G, everything, use, null, witness).put, truth = t.wrong / t.judged; assert.ok(!o.fits && o.p < 0.6 * truth && o.lo <= truth && truth <= o.hi, `rates that do not fit: ${JSON.stringify([o.p, o.lo, o.hi, o.addsUp])}, the truth ${truth}`);
  }
  assert.ok(miss <= 4 && Math.abs(off / asked) < 0.06, `the truth outside the bounds ${miss} times in ${asked}, off by ${off / asked} on the whole`);
  assert.ok(called.better.better >= 6 && !called.better.worse && called.worse.worse >= 6 && !called.worse.better && (called.like['not told apart'] || 0) >= 10, `two records: ${JSON.stringify(called)}`);
  if (show) for (const q of O.card) console.log(q);
  return { miss, asked, called };
}

async function writeYard(dir) {
  const Y = madeYard();
  await writeGrid(dir, Y.lidar, Y.origin, Y.lawn, Y.plants);
  writeFileSync(join(dir, 'yard-truth.json'), JSON.stringify({ things: Y.things, zg: Y.zg, raised: Y.raised }));
  return Y;
}

/** THE CELLS AS LIGHT: what is written is what the scorecard's light reads, and each cell is said to be whose it is. */
async function lightTest(assert, dir, G, Y) {
  const at = join(dir, 'light'), log = console.log; let j; console.log = () => {}; try { j = await writeLight(at, { G, plants: Y.plants }); } finally { console.log = log; }
  const { w, h, nz, z0, dz } = G, bare = readF32(join(at, 'light-fused-bare.f32')), leaf = readF32(join(at, 'light-fused-leaf.f32')), alone = readF32(join(at, 'light-lidar-bare.f32')), kind = readU8(join(at, 'light-fused-kind.u8')), was = readU8(join(at, 'light-lidar-kind.u8')), leafs = readU8(join(at, 'light-leafs.u8')), H = HOLDS;
  assert.ok(j.leaf && [bare, leaf, alone, kind, was].every((a) => a.length === w * h * nz) && leafs.length === w * h, 'the sizes of what is written');
  const cell = (e, n) => Math.floor((h / 4 - n) * 2) * w + Math.floor((e + w / 4) * 2), i = (e, n, up) => cell(e, n) * nz + Math.floor((Y.zg + up - z0) / dz), is = (e, n, up, k, what) => assert.equal(kind[i(e, n, up)], k, `${what}: a cell of kind ${kind[i(e, n, up)]}`);
  is(10, -14, 6, H.lidarPlant, 'the wood'); is(4.8, -3, 1.6, H.walkPlant, 'a shrub only the walks have'); is(15.2, 5, 6, H.lidarPlant, 'a tree, where it was moved to'); is(8.6, 5, 6, H.nothing, 'where it was moved from'); for (const [e, n] of [[15.4, 7.6], [15.4, 2.4], [10.4, 7.6]]) is(e, n, 6, H.lidarPlant, 'all of it'); is(-13, 3.3, 6, H.lidarPlant, 'a tree dragged a metre south'); is(-13, 9.7, 6, H.nothing, 'where it was'); is(0, 16, 3, H.built, 'the house'); is(0, 11.6, 1.5, H.built, 'a wall only the walks have'); is(0, 0.6, 9, H.nothing, 'the air');
  assert.equal(was[i(4.8, -3, 1.6)], H.nothing); assert.equal(was[i(8.6, 5, 6)], H.lidarPlant, 'the lidar alone, nothing moved'); assert.ok(kind.every((k, q) => (k === H.nothing) === !(bare[q] > 0) || k === H.underGround), 'a cell that stops light holds something'); assert.equal(leafs[cell(10, -14)], 1, 'a broadleaf'); assert.equal(kind[cell(10, -14) * nz], H.nothing);
  assert.ok(Math.abs(alone[i(10, -14, 6)] - 0.25) < 1e-6 && Math.abs(leaf[i(10, -14, 6)] - 0.8) < 1e-6);
  /* a slanting line through them, by the cells' own light and by the light the scorecard measures with */
  const sides = await sidesOf(Y.plants, Y.origin, FUSE.fusedGrid(G.lidar.meta)), all = fuseAs('all', G.lidar, Y.plants, Y.origin, sides, FUSE, FUSE), model = { grid: all.meta.grid, w, h, nz, dz, z0, mu: all.arrays.mu, ground: all.arrays.ground, top: z0 + nz * dz };
  for (const [e, n, d] of [[10, -6, [0.1, -0.5, 0.86]], [-15, 2, [0.05, 0.6, 0.8]], [5, -3, [0, 0, 1]], [0, 4, [0.1, 0.9, 0.42]]]) {
    const len = Math.hypot(...d), u = d.map((x) => x / len), step = 0.002; let tau = 0;
    for (let t = step / 2; t < 60; t += step) { const c = (e + u[0] * t + w / 4) * 2, r = (h / 4 - n - u[1] * t) * 2, l = Math.floor((Y.zg + 0.2 + u[2] * t - z0) / dz); if (c < 0 || r < 0 || c >= w || r >= h || l >= nz) break; tau += bare[(Math.floor(r) * w + Math.floor(c)) * nz + l] * step; }
    const T = transmittance(model, (e + w / 4) * 2, (h / 4 - n) * 2, Y.zg + 0.2, u, { stepM: 0.002 }); assert.ok(Math.abs(Math.exp(-tau) - T) < 0.01, `a line's light by the cells ${Math.exp(-tau)}, by the scorecard ${T}`);
  }
  /* and with layers not a metre high (a cell's own light, mu x its height, would pass for its light a metre where they are): the same cubes, seven tenths as tall */
  const low = { ...G, dz: 0.7, lidar: { ...G.lidar, meta: { ...G.lidar.meta, layers: { ...G.lidar.meta.layers, dz: 0.7 } } } }, at7 = join(dir, 'light7'); console.log = () => {}; try { await writeLight(at7, { G: low, plants: Y.plants }); } finally { console.log = log; }
  const thin = readF32(join(at7, 'light-lidar-bare.f32')), m7 = fuseAs('lidar', low.lidar, Y.plants, Y.origin, {}, FUSE, FUSE), o = cell(10, -14); let up = 0; for (let l = 0; l < nz; l++) up += thin[o * nz + l] * 0.7;
  const T7 = transmittance({ grid: m7.meta.grid, w, h, nz, dz: 0.7, z0, mu: m7.arrays.mu, ground: m7.arrays.ground, top: z0 + nz * 0.7 }, (o % w) + 0.5, ((o / w) | 0) + 0.5, Y.zg + 0.1, [0, 0, 1], { stepM: 0.002 }); assert.ok(up > 1 && Math.abs(Math.exp(-up) - T7) < 0.01, `straight up through layers of 0.7 m: ${Math.exp(-up)} by the cells, ${T7} by the scorecard`);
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
    A = await score({ G, ev, plants: Y.plants, draws: 1 });
    B = await score({ G, ev, plants: Y.plants, only: ['boxes'], lockbox: true, draws: 0 });
    C = await score({ G, ev: { ...ev, verdict: new Uint8Array(ev.verdict.length) }, plants: Y.plants, only: ['boxes'], need: 0, draws: 0 });
    D = await score({ G, ev, plants: Y.plants, only: ['moves'], set: { SHIFT_GAIN: 99 }, draws: 0 });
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
  assert.deepEqual(A.idle, ['seenHigh', 'sky'], 'a source that is not in the record changes nothing');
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
  { const g = A.ground.walked; assert.ok(g.nearer > 80 && g.farther === 0 && g.lidarIn[0] >= 5.8 && g.fusedIn[0] < 0.6 && A.ground.eased.farther > 60, `the ground: ${JSON.stringify(A.ground)}`); }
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
  let E; try { E = await score({ G, ev, plants: P, against: Y.plants, only: ['boxes', 'moves'], draws: 0 }); } finally { console.log = log; }
  assert.ok(E.sources.boxes.put.wrong <= 0.05 * Math.max(1, E.sources.boxes.put.judged), `a faultless record: ${E.sources.boxes.put.wrong} of ${E.sources.boxes.put.judged} false`);
  assert.deepEqual(E.moves.map((m) => m.says), ['BACKED']);
  { const c = E.sources.change; assert.ok(c.taken.right > 4 * c.taken.wrong && c.taken.net().net > falseShrub && c.put.wrong === 0, `the better record against the other: ${JSON.stringify([c.put.right, c.put.wrong, c.taken.right, c.taken.wrong])}`); }
  for (const o of E.worth.change) assert.ok(o.nearer > 0.03 && o.farther < 0.01, `its light: ${JSON.stringify(o)}`);
  /* a run's own folder makes the same record as the one kept, and the same record against itself is no change */
  {
    const { structures, cover, ...rest } = Y.plants, run = join(dir, `m1-${Y.plants.walk}`);
    mkdirSync(run); delete rest.walk;
    writeFileSync(join(run, 'plants-map.json'), JSON.stringify(rest)); writeFileSync(join(run, 'structures.json'), JSON.stringify(structures)); writeFileSync(join(run, 'surfaces-map.json'), JSON.stringify(cover));
    let Q; console.log = () => {}; try { Q = await score({ G, ev, plants: readPlants(run), against: Y.plants, only: ['seenHigh'], draws: 0 }); } finally { console.log = log; }
    assert.deepEqual(Q.idle, ['change', 'seenHigh'], 'a run\'s folder is not read as the record kept from it');
  }
  await lightTest(assert, dir, G, Y);
  await shedTest(assert);
  besideTest(assert);
  const sight = await sightTest(assert, process.argv.includes('--show'));
  assert.ok(JSON.stringify(A).length < 3e6);
  rmSync(dir, { recursive: true });
  if (process.argv.includes('--show')) for (const s of lines.slice(0, 60)) console.log(s);
  console.log(`tune-score: ok (what the twin can see, taken out: the truth outside the bounds ${sight.miss} times in ${sight.asked}; the better of two records called better ${sight.called.better.better} times in 12 and never worse)`);
}

/** --set as given -> { set: fuse.js's own numbers, roofs, itself: the scorecard's own two words }. */
export function setOf(text) {
  const set = text ? Object.fromEntries(text.split(',').map((x) => { const [k, v] = x.split('='); return [k.toUpperCase(), v]; })) : null, mine = {};
  for (const k of ['ROOFS', 'ITSELF']) if (set && k in set) { if (set[k] !== '0' && set[k] !== '1') throw new Error(`--set ${k.toLowerCase()}=1, or 0`); mine[k] = set[k] === '1'; delete set[k]; }
  return { set: set && (Object.keys(set).length || !Object.keys(mine).length) ? set : null, roofs: !!mine.ROOFS, itself: !!mine.ITSELF };
}

async function main() {
  const [cmd, ...rest] = process.argv.slice(2);
  const opt = (name) => { const i = rest.indexOf(name); if (i < 0) return null; const v = rest[i + 1]; rest.splice(i, 2); return v; };
  const flag = (name) => { const i = rest.indexOf(name); if (i < 0) return false; rest.splice(i, 1); return true; };
  if (cmd === '--selftest') return selftest();
  if (cmd === 'yard') { await writeYard(rest[0]); return; }
  if (cmd === 'grid') { if (rest.length < 2) throw new Error('grid <out dir> <walk folder or id>'); return gridFromBuckets(rest[0], rest[1]); }
  if (cmd === 'score') {
    const only = opt('--only'), set = opt('--set'), need = opt('--need'), draws = opt('--draws'), against = opt('--against'), lockbox = flag('--lockbox-only') ? 'only' : flag('--lockbox'), skyf = opt('--sky'), rf = opt('--roofs');
    if (rf != null && rf !== 'own' && rf !== 'out') throw new Error('--roofs own, or out');
    const mine = setOf(set);
    const [gd, ed, pl, outFile] = rest;
    if (rest.length !== 4 || rest.some((x) => x.startsWith('--'))) throw new Error('score <grid dir> <evidence dir> <plants record or run folder> <out json>');
    for (const [k, v] of [['--need', need], ['--draws', draws]]) if (v != null && !(Number(v) >= 0)) throw new Error(`${k}: a number, 0 or more`);
    const list = only ? only.split(',').filter(Boolean) : null;
    const odd = (list || []).filter((k) => !SOURCES.includes(k));
    if (odd.length) throw new Error(`--only: ${SOURCES.join(', ')}`);
    const G = await readGrid(gd), ev = readEvidence(ed, G), sky = skyf ? new Uint8Array(readFileSync(skyf)) : null; if (sky && sky.length !== G.w * G.h * G.nz && sky.length !== 2 * G.w * G.h * G.nz) throw new Error('--sky: not of this grid');
    const out = await score({ sky, G, ev, plants: readPlants(pl), against: mine.itself ? readPlants(pl) : against ? readPlants(against) : null, only: list, lockbox, set: mine.set, roofs: rf === 'out' || mine.roofs, ...(need ? { need: Number(need) } : {}), ...(draws ? { draws: Number(draws) } : {}) });
    writeFileSync(outFile, JSON.stringify(out));
    return;
  }
  if (cmd === 'light') {
    const skyf = opt('--sky'), set = opt('--set'); if (rest.length !== 3 || rest.some((x) => x.startsWith('--'))) throw new Error('light <grid dir> <plants record or run folder> <out dir> [--sky <u8>] [--set NAME=number,..]');
    const G = await readGrid(rest[0]), sky = skyf ? readU8(skyf) : null; if (sky && sky.length !== G.w * G.h * G.nz && sky.length !== 2 * G.w * G.h * G.nz) throw new Error('--sky: not of this grid');
    await writeLight(rest[2], { G, plants: readPlants(rest[1]), sky, set: set ? Object.fromEntries(set.split(',').map((x) => { const [k, v] = x.split('='); return [k.toUpperCase(), v]; })) : {} });
    return;
  }
  throw new Error('tune-score: grid | score | light | --selftest');
}
if (process.argv[1] && process.argv[1].endsWith('tune-score.mjs')) main().catch((e) => {
  // a parser's own words quote the file it failed on, and these files name a place
  console.log(`The scorecard: ${e instanceof SyntaxError ? 'a file that should be json is not' : String(e?.stack || e).slice(0, 700)}`);
  process.exit(1);
});
