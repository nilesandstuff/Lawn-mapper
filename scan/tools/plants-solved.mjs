/**
 * HOW DENSE THE WALKS' PHOTOS SHOW THE BARE PLANT TO BE, MADE INTO WORDS FOR THE MAP'S RECORD (core session, 2026-12-24; docs/TWIN-TUNING.md 6.45, 6.46; docs/MAPS.md `plants.solved`).
 *
 * tune_thin.py solves, from the photos that look up through bare trees, how dense each 2 m block of a map's plant is, and puts plant where many dark lines cross and nothing stands. What it writes is a
 * light dir: every cell of one lidar model's grid. That was enough to judge it by. For the map it has to be small, and to hold when the shade map builds the lot's lidar anew, on a grid that begins
 * elsewhere or by a better rule. So here the two light dirs, before the solve and after it, are set side by side and what changed is kept block by block, in the metres of the map's point. It goes
 * into the map's plants record (surfaces-keep.mjs, from <run's folder>/solved.json), and public/shade/fuse.js reads it (solvedFromPlants, asSolved: the one home of the rule).
 *
 *   node scan/tools/plants-solved.mjs make <grid dir> <light dir before> <light dir after> <out solved.json> [--edits <json>]
 *   node scan/tools/plants-solved.mjs put <solved.json> <plants record json, or a run's folder> <out json, or folder>       the bench: the words in a copy of a made map's record
 *   node scan/tools/plants-solved.mjs near <grid dir> <light dir before> <light dir solved> <light dir carried>            the bench: is what the map will hold what was judged?
 *   node scan/tools/plants-solved.mjs --selftest
 *
 * THE WORDS: { v: 1, cellM, e0, n0, w, h, zM, layerM, layers, enc: 'zlib+base64', sub: [4, 2], steps, tops: { by, to, put }, at, by, to, putAt, putCells, putMu, on, made, what }
 *   A block is a square of cellM (2 m) by layerM (2 m) high. The south-west corner of the block at column c, row r is e0 + c * cellM east and n0 + r * cellM north of the map's point (as the
 *   boxes' and the open sky's metres, but e0 and n0 are no whole number of squares: the blocks lie where the solve had them). Its foot is zM + l * layerM metres IN THE LIDAR'S OWN HEIGHTS, not over the
 *   ground: the lidar's cubes stand so, and on a slope a block cut along the ground would cut them.
 *   at     bits (a byte's lowest first), a bit a block, (r * w + c) * layers + l: first all of the lidar's plant, then as many for the walks' own. A bit set: the photos have a word on that plant.
 *   by     a byte a bit set, in that order: how many times as dense as it was. 255: GONE FOR GOOD, next to nothing left of it though many lines from several places crossed it: it goes in leaf too.
 *   to     a byte a bit set: what the block then stops, a metre, spread over the whole of it (the sum of its cells' mu over the number of cells a block holds).
 *   putAt  bits, a bit a block: plant is put there where nothing stood. putCells: 4 bytes a bit set, a bit for each of its 4 x 4 x 2 cells ((row from the south * 4 + column) * 2 + layer).
 *   putMu  a byte a bit set: how dense, a metre, those cells are.
 *   A byte c is tops[..] * 2^((c - 254) / steps), 0 nothing (fuse.js solvedCode, solvedValue).
 *   on     what it was solved on: lidarAt (the lidar model's own stamp), laid (fuse.js layingOf: its rule, its flight, its place on the photo), fuse (the fusing's version), photos, walks, lines, asked (blocks seen from places enough).
 * WHY BOTH A FACTOR AND A SUM is told at asSolved in fuse.js. In short: the photos know what a block stops in all, so that is what holds when the lidar is laid anew; the factor holds where a part of a block was erased since.
 * WHAT IS NOT IN IT: a block changed by under 2%; plant no photo saw from places enough (so a solve with one number a lot for the rest, --common 1, is refused); the walks' own plant under 6.6 ft (over the ground the fused model stands on; tune_thin.py --still 1 leaves it standing while it solves, so that what the map holds is what was solved); plant put on a square foot
 * the owner has erased (--edits).
 * Prints counts, shares, feet and kilobytes only: no places. The files are PRIVATE.
 */
import { cpSync, existsSync, mkdirSync, mkdtempSync, readFileSync, rmSync, statSync, writeFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join, resolve } from 'node:path';
import { deflateSync, inflateSync } from 'node:zlib';
import { PLANT_LOW_M, SOLVED_CAP, SOLVED_MOST, SOLVED_STEPS, solvedCode, solvedValue } from '../../public/shade/fuse.js';
import { SOLID_MU } from '../../public/shade/canopy.js';
import { erasedOf } from './plants-pool.mjs';

export const HAIR = 0.02;             // a block changed by less than this is not told
const LIDARS = 1, WALKS = 2, BUILT = 3, PART = 4;   // tune-score.mjs HOLDS
const TOPS = { by: SOLVED_MOST, to: Math.round(SOLID_MU * 1e4) / 1e4, put: SOLVED_CAP };
const num = (v) => Math.round(v).toLocaleString('en-US'), pct = (a, b) => (b > 0 ? `${((100 * a) / b).toFixed(a / b < 0.0995 ? 1 : 0)}%` : '-');
const say = (s) => console.log(s.length > 890 ? `${s.slice(0, 887)}...` : s);
const pack = (a) => deflateSync(Buffer.from(a.buffer, a.byteOffset, a.byteLength), { level: 9 }).toString('base64');

/**
 * G: { w, h, nz, z0, dz, east, north, ground } (tune-score.mjs grid's, the ground the lidar's own); was, now: { bare, leaf, kind, ground? (the fused model's) } before the solve and after it; info: the light.json of the second (`thin`,
 * `laid`, `lidarAt`, `fuse`); erased: Set of 'i,j' square feet. -> { solved, stats } or { solved: null, why }
 */
export function solvedWords({ G, was, now, info, erased = new Set(), at = new Date().toISOString() }) {
  const { w, h, nz, z0, dz } = G, thin = info?.thin, size = thin?.knobs?.block;
  if (!(size > 0)) return { solved: null, why: 'the second light dir was not made by tune_thin.py fit' };
  if (thin.knobs.common !== 0) return { solved: null, why: 'it was solved with one number a lot for the plant no photo saw (--common 1): such plant is not to be touched; solve with --common 0' };
  if (info.solved) return { solved: null, why: 'it was solved from a map that had been solved already' };
  const S = Math.max(1, Math.round(size / 0.5)), D = Math.max(1, Math.round(size / dz)), W = Math.ceil(w / S), H = Math.ceil(h / S), L = Math.ceil(nz / D), n = W * H * L;
  const de = (G.east[w - 1] - G.east[0]) / (w - 1), dn = (G.north[0] - G.north[h - 1]) / (h - 1);
  const sum = [new Float64Array(2 * n), new Float64Array(2 * n)], leafWas = new Uint8Array(2 * n), leafNow = new Uint8Array(2 * n), masks = new Map(), putSum = new Map();
  const bytes = Math.ceil((S * S * D) / 8), hand = { odd: 0, erased: 0, low: 0 }, low = was.ground || G.ground;      // (what of the walks' plant is low is told from the ground the fused model stands on, as asSolved tells it: the walks' own where it is believed)
  /* (a cell's row counts from the north and a block's from the south: the blocks are numbered from the north edge, as the solve had them, and turned over once) */
  const isErased = (e, m) => { for (const x of [-0.15, 0, 0.15]) for (const y of [-0.15, 0, 0.15]) if (erased.has(`${Math.floor((e + x) / 0.3048)},${Math.floor((m + y) / 0.3048)}`)) return true; return false; };
  for (let r = 0; r < h; r++) for (let c = 0; c < w; c++) {
    const f = r * w + c, R = H - 1 - ((r / S) | 0), C = (c / S) | 0, g = Number.isFinite(low[f]) ? low[f] : -Infinity; let gone = null;
    for (let l = 0; l < nz; l++) {
      const i = f * nz + l, a = was.bare[i], b = now.bare[i], q = (R * W + C) * L + ((l / D) | 0);
      if (a > 0) {
        const k = was.kind[i] === LIDARS ? q : was.kind[i] === WALKS && z0 + (l + 0.5) * dz - g >= PLANT_LOW_M ? n + q : -1;
        if (k < 0) { if (a !== b && was.kind[i] !== WALKS) hand.odd++; else if (Math.abs(b - a) > HAIR * a) hand.low++; continue; }
        sum[0][k] += a; sum[1][k] += b;
        if (was.leaf[i] > 0) { leafWas[k] = 1; if (now.leaf[i] > 0) leafNow[k] = 1; }
      } else if (b > 0) {
        gone ??= erased.size > 0 && isErased(G.east[c], G.north[r]);
        if (gone) { hand.erased++; continue; }
        let m = masks.get(q); if (!m) { masks.set(q, (m = new Uint8Array(bytes))); putSum.set(q, [0, 0]); }
        const bit = ((S - 1 - (r % S)) * S + (c % S)) * D + (l % D); m[bit >> 3] |= 1 << (bit & 7); const p = putSum.get(q); p[0] += b; p[1]++;
      }
    }
  }
  if (hand.odd) return { solved: null, why: `the solve changed ${num(hand.odd)} cells that hold no plant` };
  /* which blocks have a word, and the box round them */
  const cells = S * S * D, on = [], stats = { lidars: 0, walks: 0, thinner: 0, denser: 0, gone: 0, put: 0, putBlocks: masks.size, erased: hand.erased, low: hand.low, was: 0, now: 0 };
  for (let k = 0; k < 2 * n; k++) {
    if (!(sum[0][k] > 0)) continue;
    const f = sum[1][k] / sum[0][k], gone = leafWas[k] && !leafNow[k];
    if (!gone && Math.abs(f - 1) <= HAIR) continue;
    on.push([k, gone ? 255 : solvedCode(f, TOPS.by), solvedCode(sum[1][k] / cells, TOPS.to)]);
    stats[k < n ? 'lidars' : 'walks']++; stats[gone ? 'gone' : f < 1 ? 'thinner' : 'denser']++; stats.was += sum[0][k]; stats.now += gone ? 0 : sum[1][k];
  }
  for (const [s_, c] of putSum.values()) { stats.put += c; stats.now += s_; }
  if (!on.length && !masks.size) return { solved: null, why: 'nothing in it is changed by more than a hair' };
  let r0 = H, r1 = -1, c0 = W, c1 = -1, l0 = L, l1 = -1; const box = (q) => { const l = q % L, x = ((q / L) | 0) % W, y = (q / L / W) | 0; r0 = Math.min(r0, y); r1 = Math.max(r1, y); c0 = Math.min(c0, x); c1 = Math.max(c1, x); l0 = Math.min(l0, l); l1 = Math.max(l1, l); };
  for (const [k] of on) box(k % n); for (const q of masks.keys()) box(q);
  const w2 = c1 - c0 + 1, h2 = r1 - r0 + 1, L2 = l1 - l0 + 1, m = w2 * h2 * L2, to = (q) => ((((q / L / W) | 0) - r0) * w2 + ((((q / L) | 0) % W) - c0)) * L2 + (q % L) - l0;
  const bits = (size_, list) => { const a = new Uint8Array(Math.ceil(size_ / 8)); for (const q of list) a[q >> 3] |= 1 << (q & 7); return a; };
  const told = on.map(([k, by, t]) => [k < n ? to(k) : m + to(k - n), by, t]).sort((a, b) => a[0] - b[0]), puts = [...masks].map(([q, mask]) => [to(q), mask, solvedCode(putSum.get(q)[0] / putSum.get(q)[1], TOPS.put)]).sort((a, b) => a[0] - b[0]);
  const round = (v, p) => Math.round(v * p) / p, cellM = round(S * de, 1e6);
  const solved = {
    v: 1, cellM, e0: round(G.east[0] - de / 2 + c0 * S * de, 1e4), n0: round(G.north[0] + dn / 2 - (H - r0) * S * dn, 1e4), w: w2, h: h2, zM: round(z0 + l0 * D * dz, 1e4), layerM: round(D * dz, 1e6), layers: L2, enc: 'zlib+base64',
    sub: [S, D], steps: SOLVED_STEPS, tops: TOPS, at: pack(bits(2 * m, told.map((x) => x[0]))), by: pack(Uint8Array.from(told, (x) => x[1])), to: pack(Uint8Array.from(told, (x) => x[2])),
    ...(puts.length ? { putAt: pack(bits(m, puts.map((x) => x[0]))), putCells: pack(Uint8Array.from(puts.flatMap((x) => [...x[1]]))), putMu: pack(Uint8Array.from(puts, (x) => x[2])) } : {}),
    on: { lidarAt: info.lidarAt ?? null, laid: info.laid ?? null, fuse: info.fuse ?? null, photos: thin.photos ?? null, walks: thin.walks ?? null, lines: thin.heard ?? null, asked: thin.asked ?? null }, made: at,
    what: 'how dense the walks\' photos show the bare plant to be, block by block: the lidar\'s, the walks\' own, and plant put where there was none (scan/tools/plants-solved.mjs has the form; public/shade/fuse.js reads it)',
  };
  return { solved, stats: { ...stats, bytes: Buffer.byteLength(JSON.stringify(solved)) } };
}

const readLight = (d) => {
  const rd = (f) => { const b = readFileSync(join(d, f)); return b.buffer.slice(b.byteOffset, b.byteOffset + b.byteLength); };
  const ground = existsSync(join(d, 'light-fused-ground.f32')) ? new Float32Array(rd('light-fused-ground.f32')) : null;
  return { bare: new Float32Array(rd('light-fused-bare.f32')), leaf: new Float32Array(rd('light-fused-leaf.f32')), kind: new Uint8Array(rd('light-fused-kind.u8')), ...(ground ? { ground } : {}), info: JSON.parse(readFileSync(join(d, 'light.json'), 'utf8')) };
};
const readGridOnly = (d) => {
  const j = JSON.parse(readFileSync(join(d, 'grid.json'), 'utf8')), rd = (f) => { const b = readFileSync(join(d, f)); return new Float32Array(b.buffer.slice(b.byteOffset, b.byteOffset + b.byteLength)); };
  return { ...j, east: rd('grid-east.f32'), north: rd('grid-north.f32'), ground: rd('grid-ground.f32') };
};
const fits = (G, ...lights) => { for (const x of lights) if (x.bare.length !== G.w * G.h * G.nz || x.leaf.length !== x.bare.length || x.kind.length !== x.bare.length) throw new Error('a light dir that is not of this grid'); };

// ---------------------------------------------------------------------------------------------- is what the map will hold what was judged?

/** What is left of the light along one line from (x, y) cells and z metres, way u, by the cells of each map: each cell crossed counted by the metres in it. null when it meets something built or begins in the ground. */
function along(G, maps, kind, x, y, z, u) {
  const { w, h, nz, z0, dz } = G, v = [u[0] / 0.5, -u[1] / 0.5, u[2] / dz]; let i = Math.floor(x), j = Math.floor(y), l = Math.floor((z - z0) / dz), t = 0;
  const p = [x, y, (z - z0) / dz], next = p.map((q, a) => (v[a] > 0 ? (Math.floor(q) + 1 - q) / v[a] : v[a] < 0 ? (Math.floor(q) - q) / v[a] : Infinity)), step = v.map((q) => Math.abs(1 / q)), tau = maps.map(() => 0);
  while (i >= 0 && j >= 0 && i < w && j < h && l < nz) {
    const e = Math.min(...next);
    if (l >= 0) { const q = (j * w + i) * nz + l; if (kind[q] === BUILT || kind[q] === PART) return null; maps.forEach((m, a) => { tau[a] += m[q] * (e - t); }); }
    t = e;
    if (next[0] === e) { i += Math.sign(v[0]); next[0] += step[0]; } else if (next[1] === e) { j += Math.sign(v[1]); next[1] += step[1]; } else { l += 1; next[2] += step[2]; }
  }
  return tau.map((q) => Math.exp(-q));
}
const rng = (seed) => () => { seed = (seed + 0x6d2b79f5) | 0; let t = Math.imul(seed ^ (seed >>> 15), 1 | seed); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; };

/** How near the carried map comes to the solved one, where the solve changed anything: by the cells, and by the light along lines from a phone's height, 25 degrees up and more. -> { cells, off, stops, lines: [..], ok, says } */
export function howNear(G, was, solved, carried, { lines = 6000, seed = 5 } = {}) {
  const { w, h, nz } = G, N = w * h * nz, at = [], cells = { n: 0, near: 0, lost: 0, more: 0 }; let tau0 = 0, tau1 = 0;
  for (let f = 0; f < w * h; f++) {
    let some = 0;
    for (let l = 0; l < nz; l++) {
      const i = f * nz + l, a = solved.bare[i], b = carried.bare[i];
      if (Math.abs(a - was.bare[i]) <= 1e-6 && Math.abs(b - was.bare[i]) <= 1e-6) continue;
      some = 1; cells.n++; tau0 += a; tau1 += b;
      if (Math.abs(a - b) <= Math.max(0.05 * a, 0.005) || (b === 0 && solved.leaf[i] === 0 && was.leaf[i] > 0)) cells.near++;      // (gone for good: the solve left a trace of it, under a tenth, and the map nothing)
      else if (b < a) cells.lost++; else cells.more++;
    }
    if (some) at.push(f);
  }
  if (!at.length) return { cells, says: 'NOTHING IS CHANGED IN EITHER', ok: false, lines: [] };
  /* each line begins within 10 m of a column that was changed, at a phone's height over the ground, and goes any way */
  const r = rng(seed), d = [], moved = []; let tries = 0, light = [0, 0, 0];
  while (d.length < lines && tries++ < 20 * lines) {
    const f = at[Math.floor(r() * at.length)], a = r() * 2 * Math.PI, m = 20 * Math.sqrt(r()), x = (f % w) + 0.5 + m * Math.cos(a), y = ((f / w) | 0) + 0.5 + m * Math.sin(a); if (!(x >= 0 && y >= 0 && x < w && y < h)) continue;
    const g = G.ground[Math.floor(y) * w + Math.floor(x)]; if (!Number.isFinite(g)) continue;
    const el = Math.asin(0.4226 + r() * (1 - 0.4226)), az = r() * 2 * Math.PI, T = along(G, [was.bare, solved.bare, carried.bare], was.kind, x, y, g + 1.5, [Math.cos(el) * Math.sin(az), Math.cos(el) * Math.cos(az), Math.sin(el)]);
    if (!T || Math.abs(T[1] - T[0]) + Math.abs(T[2] - T[0]) < 1e-4) continue;   // (it meets a wall, or nothing that was changed)
    d.push(Math.abs(T[2] - T[1])); moved.push(Math.abs(T[1] - T[0])); T.forEach((v, q) => { light[q] += v; });
  }
  if (d.length < 50) return { cells, says: `TOO FEW LINES CROSS WHAT WAS CHANGED (${d.length})`, ok: false, lines: d };
  const q = (v, p) => { const s = Float64Array.from(v).sort(); return s[Math.min(s.length - 1, Math.floor(p * s.length))]; }, mean = (v) => v.reduce((a, b) => a + b, 0) / v.length;
  const o = { cells, stops: tau0 > 0 ? tau1 / tau0 : NaN, lines: d, n: d.length, mean: mean(d), mid: q(d, 0.5), p95: q(d, 0.95), most: q(d, 1), moved: mean(moved), light: light.map((v) => v / d.length), share: N ? at.length / (w * h) : 0 };
  o.ok = o.p95 <= 0.01 && Math.abs(o.light[2] - o.light[1]) <= 0.003; o.says = o.ok ? 'THE SAME WITHIN A POINT' : 'NOT THE SAME';
  return o;
}
const p2 = (v) => (100 * v).toFixed(2);
const saidNear = (o) => `CARRIED BY THE MAP'S RECORD, beside the solved light itself: ${o.says}. Of the ${num(o.cells.n)} cells the solve or the record changed ${pct(o.cells.near, o.cells.n)} hold the same density to 5% (${pct(o.cells.lost, o.cells.n)} less, ${pct(o.cells.more, o.cells.n)} more), and in all they stop ${o.stops?.toFixed(3) ?? '?'} times what the solve said${o.n ? `; the light along ${num(o.n)} lines from a phone's height that cross them, 25 degrees up and more, is off by ${p2(o.mid)} of a point in the middle, ${p2(o.p95)} on 95 in 100, ${p2(o.most)} at the worst, where the solve moved it by ${p2(o.moved)} (as a whole ${p2(o.light[0])}% before, ${p2(o.light[1])} solved, ${p2(o.light[2])} carried)` : ''}.`;

// ---------------------------------------------------------------------------------------------- called by hand, by the bench or by the map's update

function make(grid, before, after, out, edits) {
  rmSync(out, { force: true });
  const G = readGridOnly(grid), was = readLight(before), now = readLight(after); fits(G, was, now);
  let erased = new Set(); if (edits && existsSync(edits)) erased = erasedOf(JSON.parse(readFileSync(edits, 'utf8')));
  const { solved, stats: s, why } = solvedWords({ G, was, now, info: { ...now.info, laid: now.info.laid ?? was.info.laid }, erased });
  if (!solved) { say(`THE PLANT AS DENSE AS THE PHOTOS SHOW IT, FOR THE MAP'S RECORD: NOT MADE: ${why}.`); return false; }
  writeFileSync(out, JSON.stringify(solved));
  const ft = Math.round(solved.cellM * 3.28084);
  say(`THE PLANT AS DENSE AS THE PHOTOS SHOW IT, FOR THE MAP'S RECORD (docs/TWIN-TUNING.md 6.46): a word on ${num(s.lidars)} blocks of ${ft} ft of the lidar's plant and ${num(s.walks)} of the walks' own (${num(s.thinner)} thinner, ${num(s.denser)} denser, ${num(s.gone)} gone for good), and ${num(s.put)} half-metre cells of plant put in ${num(s.putBlocks)} blocks where nothing stood${s.erased ? ` (${num(s.erased)} more left out: the owner erased those squares)` : ''}${s.low ? ` (MIND: the solve also changed ${num(s.low)} cells of the walks' own plant under 6.6 ft, which no record tells and the map will not follow: solve with --still 1)` : ''}; in all they stop ${(s.now / Math.max(1e-9, s.was)).toFixed(2)} times what they did; from ${solved.on.photos ?? '?'} photos of ${solved.on.walks ?? '?'} walks; ${(s.bytes / 1e3).toFixed(0)} KB.`);
  return true;
}
function put(words, plants, out) {
  const solved = JSON.parse(readFileSync(words, 'utf8'));
  if (statSync(plants).isDirectory()) { rmSync(out, { recursive: true, force: true }); cpSync(plants, out, { recursive: true }); writeFileSync(join(out, 'solved.json'), JSON.stringify(solved)); } else writeFileSync(out, JSON.stringify({ ...JSON.parse(readFileSync(plants, 'utf8')), solved }));
}
function near(grid, before, solved, carried) {
  const G = readGridOnly(grid), a = readLight(before), b = readLight(solved), c = readLight(carried); fits(G, a, b, c);
  if (!c.info.solved) { say('CARRIED BY THE MAP\'S RECORD: NOT THE SAME: the fusing read no such words.'); return false; }
  const o = howNear(G, a, b, c); say(saidNear(o)); return o.ok;
}

// ---------------------------------------------------------------------------------------------- the self-test

/**
 * A made-up yard (tune-score.mjs's: woods, trees one of which the walks move, a hedge, a house, a wall and shrubs only the walks have), its light solved by lot: every block given a factor, some emptied for good, plant put
 * in the air. Made into words, put into the record and fused, it must come out as it was. AND EVERY FAULT PLANTED IN THE WORDS MUST BE TOLD: `near` that says THE SAME to a map turned over would prove nothing.
 */
export async function madeSolve(dir, { seed = 3, plants = null, block = 2, common = 0, leaf = 1 } = {}) {
  const T = await import('./tune-score.mjs'), r = rng(seed), Y = T.madeYard(), log = console.log;
  console.log = () => {}; try { await T.writeGrid(join(dir, 'grid'), Y.lidar, Y.origin, Y.lawn, plants || Y.plants); await T.writeLight(join(dir, 'was'), { G: await T.readGrid(join(dir, 'grid')), plants: plants || Y.plants }); } finally { console.log = log; }
  const G = readGridOnly(join(dir, 'grid')), was = readLight(join(dir, 'was')), now = { bare: Float32Array.from(was.bare), leaf: Float32Array.from(was.leaf), kind: Uint8Array.from(was.kind) }, S = Math.round(block / 0.5), D = Math.max(1, Math.round(block / G.dz)), of = new Map();
  for (let i = 0; i < was.bare.length; i++) {
    const l = i % G.nz, f = (i / G.nz) | 0, c = f % G.w, y = (f / G.w) | 0, k = was.kind[i], up = G.z0 + (l + 0.5) * G.dz - G.ground[f];
    if ((k === LIDARS || k === WALKS) && was.bare[i] > 0) { const id = `${(y / S) | 0},${(c / S) | 0},${(l / D) | 0},${k}`; let b = of.get(id); if (!b) of.set(id, (b = { cells: [], top: 0, by: [0, 0.02, 0.3, 0.7, 1, 1.01, 1.6, 3.9][Math.floor(r() * 8)] })); if (k === WALKS && up < PLANT_LOW_M) continue; b.cells.push(i); b.top = Math.max(b.top, was.bare[i]); }
  }
  for (const b of of.values()) { const by = Math.min(b.by, Math.max(1, SOLVED_CAP / b.top)); for (const i of b.cells) { now.bare[i] = Math.fround(was.bare[i] * by); if (leaf && b.by === 0.02) now.leaf[i] = 0; } }
  /* plant put in the open air of the lawn, 3 to 8 m up, a density a block */
  let puts = 0;
  for (let y = 40; y < 60; y++) for (let c = 44; c < 70; c++) for (let l = 4; l < 9; l++) { const i = (y * G.w + c) * G.nz + l; if (was.kind[i] !== 0 || r() > 0.35) continue; const d = Math.fround(0.05 + 0.1 * ((((y / S) | 0) * 7 + ((c / S) | 0) * 3 + ((l / D) | 0)) % 5)); now.bare[i] = d; now.leaf[i] = Math.max(now.leaf[i], d); now.kind[i] = WALKS; puts++; }
  mkdirSync(join(dir, 'now'), { recursive: true }); cpSync(join(dir, 'was'), join(dir, 'now'), { recursive: true });
  for (const [f, a] of [['light-fused-bare.f32', now.bare], ['light-fused-leaf.f32', now.leaf], ['light-fused-kind.u8', now.kind]]) writeFileSync(join(dir, 'now', f), Buffer.from(a.buffer, a.byteOffset, a.byteLength));
  now.info = { ...was.info, thin: { v: 1, knobs: { block, common }, photos: 321, walks: 4, heard: 98765, asked: of.size } }; writeFileSync(join(dir, 'now', 'light.json'), JSON.stringify(now.info));
  return { Y, G, was, now, puts, blocks: of.size, T };
}

export async function selftest(show = true) {
  const { strict: assert } = await import('node:assert'), dir = mkdtempSync(join(tmpdir(), 'solved-')), log = console.log, quiet = async (fn) => { console.log = () => {}; try { return await fn(); } finally { console.log = log; } };
  try {
    const M = await madeSolve(dir), at = (n) => join(dir, n); assert.ok(await quiet(() => make(at('grid'), at('was'), at('now'), at('solved.json'))));
    const solved = JSON.parse(readFileSync(at('solved.json'), 'utf8')), rec = at('plants.json'); writeFileSync(rec, JSON.stringify(M.Y.plants));
    const G = await M.T.readGrid(at('grid')), through = async (words, name = 'carried') => { writeFileSync(at('w.json'), JSON.stringify(words)); put(at('w.json'), rec, at('carried.json')); await quiet(() => M.T.writeLight(at(name), { G, plants: M.T.readPlants(at('carried.json')) })); return readLight(at(name)); };
    const c = await through(solved), o = howNear(M.G, M.was, M.now, c); if (show) say(saidNear(o));
    assert.ok(o.ok && o.cells.near > 0.995 * o.cells.n, `the record does not bring back what was solved: ${saidNear(o)}`); assert.ok(o.moved > 0.03, 'the made-up solve moves no light');
    /* the leaves: what is gone for good goes, what is put stands, nothing scaled is less dense than it is bare, and all else as it was */
    let n = 0; for (let i = 0; i < c.leaf.length; i++) { const due = M.now.leaf[i] === 0 && M.was.leaf[i] > 0 ? 0 : Math.max(M.now.leaf[i], M.was.kind[i] === LIDARS || M.was.kind[i] === WALKS || (M.was.kind[i] === 0 && c.bare[i] > 0) ? c.bare[i] : 0); if (Math.abs(c.leaf[i] - due) > 0.02 * due + 1e-6) n++; } assert.ok(n === 0, `${n} cells of the copy in leaf are not as they should be`);
    /* THE FAULTS, each of which must be told */
    const faults = {
      'the blocks a square to the north': { n0: solved.n0 + solved.cellM }, 'to the east': { e0: solved.e0 + solved.cellM }, 'half a block to the east': { e0: solved.e0 + solved.cellM / 2 }, 'a layer up': { zM: solved.zM + solved.layerM }, 'heights over the ground': { zM: solved.zM - 99 },
      'the lidar\'s and the walks\' own changed about': { at: swapped(solved) }, 'north for south': { ...turned(solved) }, 'the factors one place on': { by: shifted(solved.by) },
    };
    for (const [nm, f] of Object.entries(faults)) { const q = howNear(M.G, M.was, M.now, await through({ ...solved, ...f }, 'faulty')); assert.ok(!q.ok, `a fault goes untold: ${nm} (${saidNear(q)})`); if (show) say(`  told: ${nm}: ${p2(q.p95)} points off on 95 in 100 lines, ${pct(q.cells.near, q.cells.n)} of the cells right`); }
    /* solved twice, or with a number for what no photo saw: refused */
    for (const [info, what] of [[{ ...M.now.info, solved: { blocks: 1 } }, 'solved already'], [{ ...M.now.info, thin: { ...M.now.info.thin, knobs: { block: 2, common: 1 } } }, 'one number a lot'], [{ ...M.now.info, thin: undefined }, 'not made by']]) { const x = solvedWords({ G: M.G, was: M.was, now: M.now, info }); assert.ok(!x.solved && x.why.includes(what), what); }
    if (show) say(`plants-solved: ok (${num(M.blocks)} blocks, ${num(M.puts)} cells put, ${(Buffer.byteLength(JSON.stringify(solved)) / 1e3).toFixed(1)} KB)`);
  } finally { rmSync(dir, { recursive: true, force: true }); }
}
/* (the faults planted in the words) */
const bytesOf = (s) => new Uint8Array(inflateSync(Buffer.from(s, 'base64')));
const bitsOf = (s, n) => { const b = bytesOf(s); return Uint8Array.from({ length: n }, (_, q) => (b[q >> 3] >> (q & 7)) & 1); };
const packBits = (b) => { const a = new Uint8Array(Math.ceil(b.length / 8)); b.forEach((v, q) => { if (v) a[q >> 3] |= 1 << (q & 7); }); return pack(a); };
const shifted = (s) => { const b = bytesOf(s); return pack(Uint8Array.from(b, (_, q) => b[(q + 1) % b.length])); };
const swapped = (s) => { const n = s.w * s.h * s.layers, b = bitsOf(s.at, 2 * n); return packBits(Uint8Array.from(b, (_, q) => b[(q + n) % (2 * n)])); };
const turned = (s) => { const n = s.w * s.h * s.layers, b = bitsOf(s.at, 2 * n), row = s.w * s.layers; return { at: packBits(Uint8Array.from(b, (_, q) => { const k = q % n, r = (k / row) | 0; return b[q - k + (s.h - 1 - r) * row + (k % row)]; })) }; };

async function main() {
  const [cmd, ...rest] = process.argv.slice(2); let edits = null; const e = rest.indexOf('--edits'); if (e >= 0) { edits = rest[e + 1]; rest.splice(e, 2); }
  if (cmd === '--selftest') return selftest();
  if (cmd === 'make' && rest.length === 4) { if (!make(...rest, edits)) process.exitCode = 1; return; }
  if (cmd === 'put' && rest.length === 3) return put(...rest);
  if (cmd === 'near' && rest.length === 4) { near(...rest); return; }
  throw new Error('plants-solved: make | put | near | --selftest');
}
if (process.argv[1] && resolve(process.argv[1]).endsWith('plants-solved.mjs')) main().catch((e) => {
  // a parser's own words quote the file it failed on, and these files name a place
  console.log(`The plant as dense as the photos show it: ${e instanceof SyntaxError ? 'a file that should be json is not' : String(e?.stack || e).slice(0, 500)}`); process.exit(1);
});
