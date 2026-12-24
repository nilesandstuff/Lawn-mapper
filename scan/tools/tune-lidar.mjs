/**
 * THE LIDAR'S SIDE OF M7 (core session, 2026-12-23; docs/TWIN-TUNING.md; read by scan/tools/tune_lidar.py). The shade
 * map's finished model of a lot written out column by column, with what the rule counted there, and the SAME RULE RUN
 * AGAIN on the model's own points with one number changed at a time (structures.js, ground.js), so that each number can be
 * held against the twin. Nothing here is a rule: the real modules do the work, a changed number in a copy of the file.
 *
 *   CLOUDFLARE_API_TOKEN=... node scan/tools/tune-lidar.mjs cells <a walk's raw folder (its meta.json), or its id> <out dir> [--photo]
 *   node scan/tools/tune-lidar.mjs made <out dir>       (from made-points.f32 and made.json there: tune_lidar.py's test)
 *
 * --photo: the summer photo is asked for the lot's box, as the shade map's own build does (public/shade/naip.js); without
 * it the rule run again calls no low structures, and says so. The model itself keeps what it called with its own photo.
 *
 * Writes lc.json and flat files, PRIVATE (they hold the lot's shape in the map's metres). A column k = r * w + c, row 0 the
 * NORTH, its middle at x0 + (c + 0.5) * cell east, y1 - (r + 0.5) * cellY north of the map's point:
 *   lc-points.f32   east, north, z, intensity, class, kind, return number, number of returns (every return the model kept)
 *   lc-kind lc-why .u8, lc-top lc-roof lc-ground lc-low .f32       as the model has them
 *   lc-above lc-split lc-down lc-firm lc-single .u16, lc-spread .f32   what the rule counts (structures.js columnStats): returns
 *       over 2 m, those of split pulses, last returns on the ground, returns over 1 m, single ones; the spread of those over 2 m
 *   lc-crown.i32    which of the lidar's own crowns (crowns.js), -1 none
 *   lc-walls.u8     inside the walls by wallsOf, wallsF times finer each way
 *   lc-gsd.f32 lc-gn.u16   the ground returns' own scatter round the ground, and their number
 *   lc-again.u8     the kinds by the rule run again as it stands; lc-v-<i>.u8, lc-g-<i>.f32 with one number changed (lc.json)
 *
 * Prints counts and shares only: no ids, no places.
 */
import { createHash } from 'node:crypto';
import { existsSync, mkdirSync, mkdtempSync, readFileSync, readdirSync, rmSync, writeFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { basename, join, resolve } from 'node:path';
import { fileURLToPath, pathToFileURL } from 'node:url';
import { inflateSync } from 'node:zlib';
import { loadModel } from '../../public/lib/lidar-model.js';
import { buildCanopy } from '../../public/shade/canopy.js';
import { crownsOf } from '../../public/shade/crowns.js';
import { toMerc } from '../../public/shade/ept.js';
import * as GROUND from '../../public/shade/ground.js';
import { leafOfMs } from '../../public/shade/las.js';
import { greenOver } from '../../public/shade/naip.js';
import * as S from '../../public/shade/structures.js';

const ROOT = fileURLToPath(new URL('../../', import.meta.url));
const say = (s) => console.log(s.length > 890 ? `${s.slice(0, 887)}...` : s);
const num = (v) => Math.round(v).toLocaleString('en-US');

/* ONE NUMBER AT A TIME, either side of what it is. What each decides is in structures.js beside it. */
export const TRIED = [
  ['CROWN_ABOVE_M', [1.5, 2.5]], ['FLAT_MIN_RETURNS', [2, 4]], ['FLAT_SPREAD_M', [1, 2]], ['SOLID_TREE_SPLIT', [0.15, 0.35, 0.5]], ['SOLID_TREE_MAX_M2', [20, 40, 100]],
  ['SOLID_SPECK_M2', [2, 8]], ['SOLID_TREE_ROUGH_M', [0.4, 0.75, 1]], ['ROOF_FLOOR_MIN', [1, 3]], ['ROOF_FLOOR_SHARE', [0.6, 0.9]], ['ROOF_FLOOR_M2', [10, 20, 60]], ['ROOF_FLOOR_ABOVE', [0.35, 0.7]],
  ['ROOF_FLOOR_STEP_M', [0.7, 1.5]], ['ROOF_FLOOR_BUMP_M', [0.1, 0.35]], ['EAVE_M', [1, 3]], ['EDGE_BELOW_M', [0.4, 1.2]], ['EDGE_ABOVE_M', [0.2, 0.8]], ['EDGE_PASSES', [2]],
  ['STRUCTURE_FLOOR_M', [0.7, 1.4]], ['STRUCTURE_MAX_M', [4.5, 8]], ['STRUCTURE_MIN_CELLS', [2, 8]], ['STRUCTURE_TREE_RISE_M', [1, 4]], ['STRUCTURE_TREE_RING', [1, 3]],
];
/* THE GROUND'S KERNEL: how far a cell's mean reaches (sigma, and the radius past which nothing counts), metres. */
export const KERNELS = [[0.4, 2], [0.5, 2], [0.6, 2], [0.8, 2], [1, 2.5], [1.3, 3.2]];
/* The constants the findings speak to, wherever they live: [file, name]. */
const NAMED = [...TRIED.map(([n]) => ['public/shade/structures.js', n]), ['public/shade/structures.js', 'WALL_INSET_M'], ['public/shade/ground.js', 'KERNEL_SIGMA'], ['public/shade/ground.js', 'KERNEL_RADIUS'],
  ['public/shade/canopy.js', 'GRASS_M'], ['scan/lib/lidar-load.js', 'TRUNK_MAX_COLUMNS'], ['scan/lib/lidar-load.js', 'TRUNK_CROWN_M']];

/** Where each constant stands today: { name: { file, line, value } }; one that is not there any more is an error. */
export function constants(list = NAMED) {
  const out = {};
  for (const [file, name] of list) {
    const lines = readFileSync(join(ROOT, file), 'utf8').split('\n'), re = new RegExp(`^export const ${name} = (-?[\\d.]+);`);
    const at = lines.findIndex((l) => re.test(l));
    if (at < 0) throw new Error(`${file} has no plain number called ${name}`);
    out[name] = { file, line: at + 1, value: Number(re.exec(lines[at])[1]) };
  }
  // and two lines that are rules and not numbers: how high a building's column is said to stand
  for (const [name, file, re, value] of [['standsTo', 'scan/tools/lidar-built.mjs', /return roof && Number\.isFinite\(roof\[i\]\)/, 'the roof\'s own height'], ['roofTop', 'public/shade/structures.js', /why\[k\] === 10 && Number\.isFinite\(st\.lastFloorTop\[k\]\)\) roofTop/, 'the highest return, but for why 10, 11 and 12']]) {
    const at = readFileSync(join(ROOT, file), 'utf8').split('\n').findIndex((l) => re.test(l));
    out[name] = { file, line: at + 1, value: at < 0 ? 'NOT FOUND' : value };
  }
  return out;
}

/** structures.js with one number changed: a copy in `dir`, its imports pointed back at public/shade. */
async function patched(dir, name, value) {
  const at = join(ROOT, 'public/shade/structures.js');
  let s = readFileSync(at, 'utf8');
  const re = new RegExp(`^export const ${name} = (-?[\\d.]+);`, 'gm');
  if (s.match(re)?.length !== 1) throw new Error(`structures.js has not one ${name}: this trial no longer fits it`);
  s = s.replace(re, `export const ${name} = ${value};`).replace(/from '(\.\.?\/[^']+)'/g, (_, p) => `from '${pathToFileURL(resolve(at, '..', p)).href}'`);
  const f = join(dir, `structures-${name}-${String(value).replace('.', '_')}.mjs`);
  writeFileSync(f, s);
  return import(pathToFileURL(f).href);
}

/* THE FEATURES SESSION'S GATE (its SHADE-FINDINGS 37, 2026-12-23), a rule and not a number, so it is written into the copy: a solid patch split between today's SOLID_TREE_SPLIT and
   `value`, that no other test refuses, stays a building when a column of it is within `apart` columns (1: sides or corners) of a building that passed step 3 without this. */
export const GATE = 'SPLIT_GATED';
async function gated(dir, value, apart = 1) {
  const at = join(ROOT, 'public/shade/structures.js'); let s = readFileSync(at, 'utf8');
  const swap = (a, b) => { if (s.split(a).length !== 2) throw new Error(`structures.js no longer reads "${a.slice(0, 60)}": the gate's trial no longer fits it`); s = s.replace(a, () => b); };
  swap("    if (!reason) continue;\n", "    if (!reason) continue;\n    if (reason === 5 && m / a < " + value + " && patch.length >= SOLID_SPECK_M2 && !(patch.length < SOLID_TREE_MAX_M2 && rough >= SOLID_TREE_ROUGH_M)) { gatedPatches.push(patch); continue; }\n");
  swap("  const seen = new Uint8Array(N);\n  for (let s0 = 0; s0 < N; s0++) {\n    if (kind[s0] !== BUILDING || seen[s0]) continue;\n    const patch = [s0];", "  const seen = new Uint8Array(N), gatedPatches = [];\n  for (let s0 = 0; s0 < N; s0++) {\n    if (kind[s0] !== BUILDING || seen[s0]) continue;\n    const patch = [s0];");
  swap("  /* 4. Eaves (decided", `  { const inGate = new Uint8Array(N); for (const p of gatedPatches) for (const k of p) inGate[k] = 1;
    const stay = gatedPatches.map((p) => p.some((k) => { const x = k % w, y = (k / w) | 0; for (let dy = -${apart}; dy <= ${apart}; dy++) for (let dx = -${apart}; dx <= ${apart}; dx++) { const xx = x + dx, yy = y + dy; if (xx < 0 || yy < 0 || xx >= w || yy >= h) continue; const j = yy * w + xx; if (kind[j] === BUILDING && !inGate[j]) return true; } return false; }));
    gatedPatches.forEach((p, i) => { if (stay[i]) return; const keep = roofFloor ? roofUnderCrown(p, st, w) : null; for (const k of p) { if (keep?.has(k)) { why[k] = 10; continue; } kind[k] = SOLID_TREE; why[k] = 5; } }); }
  /* 4. Eaves (decided`);
  s = s.replace(/from '(\.\.?\/[^']+)'/g, (_, p) => `from '${pathToFileURL(resolve(at, '..', p)).href}'`);
  const f = join(dir, `structures-gate-${String(value).replace('.', '_')}-${apart}.mjs`); writeFileSync(f, s); return import(pathToFileURL(f).href);
}

/** A PNG of 8-bit RGB or RGBA -> { data (RGBA), width, height } (Node has no canvas, and this folder takes no packages). */
export async function decodePng(buf) {
  const b = Buffer.from(buf), id = [];
  if (b.readUInt32BE(0) !== 0x89504e47) return null;
  let w = 0, h = 0, ch = 0;
  for (let p = 8; p < b.length;) {
    const n = b.readUInt32BE(p), t = b.toString('latin1', p + 4, p + 8), d = b.subarray(p + 8, p + 8 + n);
    if (t === 'IHDR') { w = d.readUInt32BE(0); h = d.readUInt32BE(4); ch = { 2: 3, 6: 4 }[d[9]] || 0; if (d[8] !== 8 || !ch || d[12]) return null; }
    if (t === 'IDAT') id.push(d);
    p += 12 + n;
  }
  const raw = inflateSync(Buffer.concat(id)), W = w * ch, out = new Uint8ClampedArray(w * h * 4).fill(255), row = new Uint8Array(W), up = new Uint8Array(W);
  for (let y = 0; y < h; y++) {
    const o = y * (W + 1), f = raw[o];
    for (let x = 0; x < W; x++) {
      const a = x >= ch ? row[x - ch] : 0, u = up[x], c = x >= ch ? up[x - ch] : 0;
      const q = a + u - c, pa = Math.abs(q - a), pb = Math.abs(q - u), pc = Math.abs(q - c);
      row[x] = raw[o + 1 + x] + (f === 1 ? a : f === 2 ? u : f === 3 ? (a + u) >> 1 : f === 4 ? (pa <= pb && pa <= pc ? a : pb <= pc ? u : c) : 0);
    }
    for (let x = 0; x < w; x++) for (let k = 0; k < ch; k++) out[(y * w + x) * 4 + k] = row[x * ch + k];
    up.set(row);
  }
  return { data: out, width: w, height: h };
}

/**
 * Everything written out. cols: the points as the shade code takes them (x, y in the rule's own units, z, intensity, cls,
 * ret, nret, leaf); grid: the rule's; local: the same grid in the map's metres; at(i) -> [east, north] of a point; kept: the
 * model's own arrays, or null (then the rule run again stands for them).
 */
export async function write(dir, { cols, grid, local, at, kept = null, green = null, about = {} }) {
  mkdirSync(dir, { recursive: true });
  for (const f of readdirSync(dir)) if (/^lc[-.]/.test(f)) rmSync(join(dir, f));             // (nothing of an earlier go is left to be read)
  const put = (name, a) => writeFileSync(join(dir, name), Buffer.from(a.buffer, a.byteOffset, a.byteLength));
  const { w, h } = grid, N = w * h, C = constants();
  const model = buildCanopy(cols, grid), st = S.columnStats(cols, model), low = { green };
  const again = S.structuresOf(cols, model, { low });
  const kind = kept?.kind || again.kind, why = kept?.why || again.why, ground = kept?.ground || model.ground;
  const top = kept?.top || Float32Array.from(again.stats.top, (t) => (t > -1e9 ? t : NaN));
  const roof = kept ? kept.roof || new Float32Array(N).fill(NaN) : Float32Array.from(top, (t, k) => (kind[k] === S.BUILDING ? (Number.isFinite(again.roofTop[k]) ? again.roofTop[k] : t) : NaN));
  let lowest = kept?.low;
  if (!lowest) { lowest = new Float32Array(N).fill(NaN); for (let i = 0; i < cols.n; i++) { const k = cellAt(grid, cols.x[i], cols.y[i]), o = k < 0 ? 0 : cols.z[i] - ground[k]; if (o > 0.5 && !(lowest[k] <= o)) lowest[k] = o; } }
  const pts = new Float32Array(cols.n * 8);
  for (let i = 0; i < cols.n; i++) { const k = cellAt(grid, cols.x[i], cols.y[i]); pts.set([...at(i), cols.z[i], cols.intensity[i], cols.cls[i], k < 0 ? 0 : kind[k], cols.ret[i], cols.nret[i]], i * 8); }
  put('lc-points.f32', pts);
  put('lc-kind.u8', Uint8Array.from(kind)); put('lc-why.u8', Uint8Array.from(why));
  put('lc-top.f32', Float32Array.from(top)); put('lc-roof.f32', Float32Array.from(roof)); put('lc-ground.f32', Float32Array.from(ground)); put('lc-low.f32', Float32Array.from(lowest));
  put('lc-above.u16', st.above); put('lc-split.u16', st.multiAbove); put('lc-down.u16', st.lastGround); put('lc-firm.u16', st.firm); put('lc-single.u16', st.firmSingle);
  put('lc-spread.f32', Float32Array.from(st.above, (n, k) => (n ? st.zHi[k] - st.zLo[k] : NaN)));
  const tree = Float32Array.from(st.above, (n, k) => (n && kind[k] !== S.BUILDING && kind[k] !== S.STRUCTURE ? st.zHi[k] - ground[k] : NaN)); // (as seasonal.js asks crowns.js)
  const { lab, crowns } = crownsOf(cols, model, { top: tree });
  put('lc-crown.i32', Int32Array.from(lab));
  const cellM = local.cell, walls = S.wallsOf(Uint8Array.from(kind, (k) => (k === S.BUILDING ? 1 : 0)), w, h, { cellM, fineM: 0.25 });
  put('lc-walls.u8', walls.walls);
  const g0 = GROUND.groundSurface(cols, grid);
  put('lc-gsd.f32', g0.sd); put('lc-gn.u16', g0.n);
  put('lc-again.u8', again.kind);
  // how far the rule run again is the shade map's own: where it is not, a trial of a number says nothing of what ships
  let same = 0, asked = 0, dz = 0;
  for (let k = 0; k < N; k++) { if (!st.firm[k] && !kind[k]) continue; asked++; if (again.kind[k] === kind[k] || (!green && kind[k] === S.STRUCTURE)) same++; }
  for (let k = 0; k < N; k++) dz = Math.max(dz, Math.abs(model.ground[k] - ground[k]));
  const tmp = mkdtempSync(join(tmpdir(), 'tune-lidar-')), variants = [];
  try {
    for (const [name, list] of TRIED) for (const value of list) {
      if (value === C[name].value) continue;
      const M = await patched(tmp, name, value), r = M.structuresOf(cols, model, { low });
      let changed = 0; for (let k = 0; k < N; k++) if (r.kind[k] !== again.kind[k]) changed++;
      const v = { name, value, changed };
      if (changed) { v.file = `lc-v-${variants.length}.u8`; put(v.file, r.kind); }
      variants.push(v);
    }
    for (const [value, apart] of [[0.35, 1], [0.35, 2], [0.35, 3], [0.35, 5]]) {
      const r = (await gated(tmp, value, apart)).structuresOf(cols, model, { low }); let changed = 0; for (let k = 0; k < N; k++) if (r.kind[k] !== again.kind[k]) changed++;
      const v = { name: GATE, value: apart, changed }; if (changed) { v.file = `lc-v-${variants.length}.u8`; put(v.file, r.kind); } variants.push(v);
    }
    C[GATE] = { ...C.SOLID_TREE_SPLIT };
  } finally { rmSync(tmp, { recursive: true, force: true }); }
  const kernels = KERNELS.map(([sigma, radius], i) => {
    const s = GROUND.groundSurface(cols, grid, { sigma, radius }), z = GROUND.inpaint(grid, s.z), file = `lc-g-${i}.f32`;
    put(file, z); return { sigma, radius, file };
  });
  const j = { v: 1, w, h, x0: local.x0, y1: local.y1, cell: local.cell, cellY: local.cellY, points: cols.n, crowns: crowns.length, wallsF: walls.w / w, photo: !!green, sameKind: asked ? same / asked : null, groundApartM: dz, fromModel: !!kept, hasRoof: !kept || !!kept.roof, constants: C, variants, kernels, ...about };
  writeFileSync(join(dir, 'lc.json'), JSON.stringify(j));
  const c = [0, 0, 0, 0, 0, 0]; for (const k of kind) c[k]++;
  say(`THE LIDAR'S COLUMNS WRITTEN: ${w} x ${h} of ${local.cell.toFixed(2)} m, ${num(cols.n)} returns; building ${num(c[1])}, tree ${num(c[2] + c[3])}, low structure ${num(c[4])}, unknown ${num(c[5])}; ${crowns.length} crowns.`);
  say(`THE RULE RUN AGAIN on them gives the model's own kind on ${asked ? ((100 * same) / asked).toFixed(1) : '-'}% of ${num(asked)} columns with anything in them${kept ? '' : ' (made up: nothing kept to compare)'}, its ground within ${(dz * 39.37).toFixed(1)} in${green ? '' : '; NO PHOTO, so no low structure is called by it'}. ${variants.length} numbers changed one at a time (${variants.filter((v) => v.changed).length} change something), ${kernels.length} ground kernels.${asked && same / asked < 0.97 ? ' UNDER 97%: THE TRIALS ARE NOT OF WHAT SHIPS.' : ''}`);
  return j;
}
const cellAt = (g, x, y) => { const c = Math.floor((x - g.x0) / g.cell), r = Math.floor((g.y1 - y) / (g.cellY || g.cell)); return c < 0 || r < 0 || c >= g.w || r >= g.h ? -1 : r * g.w + c; };

/** The model's own points as the shade code takes them. leaf: by the flight's own day (the model keeps no day a point). */
export function colsOf(model) {
  const A = model.arrays, g = model.meta.grid, n = A.ptX.length, f = model.meta.lidar?.flown, cols = { n };
  for (const [k, T] of [['x', Float64Array], ['y', Float64Array], ['z', Float32Array], ['intensity', Uint16Array], ['cls', Uint8Array], ['ret', Uint8Array], ['nret', Uint8Array], ['leaf', Uint8Array]]) cols[k] = new T(n);
  // (a flight in two seasons is taken as leaf-off: which pass a point is of is not kept)
  const days = [f?.start, f?.end].filter(Number.isFinite).map(leafOfMs), leaf = days.length ? Math.min(...days) : 0;
  for (let i = 0; i < n; i++) {
    cols.x[i] = g.x0 + A.ptX[i] / 100; cols.y[i] = g.y1 - A.ptY[i] / 100; cols.z[i] = A.ptZ[i] / 100; cols.intensity[i] = A.ptI ? A.ptI[i] : 0;
    cols.cls[i] = A.ptCls ? A.ptCls[i] : 0; cols.ret[i] = A.ptRet[i] >> 4; cols.nret[i] = A.ptRet[i] & 15; cols.leaf[i] = leaf;
  }
  return { cols, leaf };
}

async function cells(walk, out, photo) {
  const { BUCKET, CORPUS_BUCKET, readObject, walkOk } = await import('./twin-r2.mjs');
  const { sql } = await import('./lidar-built.mjs');
  let meta = null;
  if (existsSync(join(walk, 'meta.json'))) meta = JSON.parse(readFileSync(join(walk, 'meta.json'), 'utf8'));
  else if (walkOk(walk)) { const b = await readObject(BUCKET, `twins/${walk}/meta.json`); meta = b ? JSON.parse(b.toString()) : null; }
  if (!meta?.map) throw new Error('the walk names no map');
  const row = (await sql('SELECT user_id, lng, lat, payload FROM maps WHERE key = ? LIMIT 1', [meta.map]))[0];
  if (!row || !Number.isFinite(row.lng) || !Number.isFinite(row.lat)) throw new Error('the walk\'s map is not a signed-in map');
  // the same point as skyline-prep.mjs measures from (the saved map's own, or its row's), so the twin's place on the map holds here
  let saved = null; try { saved = JSON.parse(row.payload); } catch { saved = null; }
  const origin = [Number.isFinite(saved?.lng) ? saved.lng : row.lng, Number.isFinite(saved?.lat) ? saved.lat : row.lat];
  const prefix = `models/user/${row.user_id}/${createHash('sha256').update(meta.map).digest('hex')}/shade`;
  const model = await loadModel(async (u) => {
    const part = /[?&]part=(\d+)/.exec(u)?.[1], b = await readObject(CORPUS_BUCKET, part ? `${prefix}.${part}.bin` : `${prefix}.bin`);
    return b ? { ok: true, status: 200, arrayBuffer: async () => b.buffer.slice(b.byteOffset, b.byteOffset + b.byteLength) } : { ok: false, status: 404 };
  }, 'model');
  if (!model?.arrays?.kind || !model.arrays.ground) throw new Error('the map has no lidar model: open it in the shade map once');
  if (!model.arrays.ptX?.length || !model.arrays.ptRet) throw new Error('the lidar model carries no points: save the map in the shade map again');
  const g = model.meta.grid, grid = { ...g, cellY: g.cellY || g.cell }, k = Math.cos((origin[1] * Math.PI) / 180), [ox, oy] = toMerc(origin), { cols, leaf } = colsOf(model);
  const flown = model.meta.lidar?.flown, green = photo ? await greenOver(grid, { flownMs: flown?.mid ?? null, decodePng }) : null;
  if (photo && !green) say('THE SUMMER PHOTO DID NOT ANSWER: the rule run again calls no low structures.');
  // (how long before the captures, in half years: the day itself names a survey, and the log is public)
  const years = Number.isFinite(flown?.mid) ? Math.round(((Date.UTC(2026, 11, 20) - flown.mid) / 31557600000) * 2) / 2 : null;
  if (!model.arrays.roof) say('THE MODEL IS OF AN OLD BUILD: it has no roof heights of its own.');
  await write(out, { cols, grid, local: { x0: (g.x0 - ox) * k, y1: (g.y1 - oy) * k, cell: g.cell * k, cellY: grid.cellY * k }, at: (i) => [(cols.x[i] - ox) * k, (cols.y[i] - oy) * k], kept: model.arrays, green,
    about: { modelAt: model.meta.at || null, build: model.meta.build ?? null, yearsBefore: years, leaf: ['unknown', 'off', 'on'][leaf], erased: model.meta.erased || 0, photoOfModel: !!model.meta.photo } });
  say(`  Flown ${years === null ? 'on an unknown day' : `${years} years before the video`}, leaves ${['not known', 'off', 'ON (crowns and low things are not to be compared with a bare twin)'][leaf]}; the model of ${String(model.meta.at || '').slice(0, 10) || 'an unknown day'}, build ${model.meta.build ?? 'unknown'}, ${num(model.meta.erased || 0)} columns rubbed out by hand${model.meta.photo ? '' : ', made WITHOUT a summer photo: it holds no low structures'}.`);
}

/** A made-up cloud (tune_lidar.py's test): made-points.f32 of east, north, z, intensity, class, return, returns; made.json its grid. */
async function made(dir) {
  const b = readFileSync(join(dir, 'made-points.f32')), P = new Float32Array(b.buffer.slice(b.byteOffset, b.byteOffset + b.byteLength)), n = P.length / 7, g = JSON.parse(readFileSync(join(dir, 'made.json'), 'utf8'));
  const cols = { n, x: new Float64Array(n), y: new Float64Array(n), z: new Float32Array(n), intensity: new Uint16Array(n), cls: new Uint8Array(n), ret: new Uint8Array(n), nret: new Uint8Array(n), leaf: new Uint8Array(n).fill(1) };
  for (let i = 0; i < n; i++) ['x', 'y', 'z', 'intensity', 'cls', 'ret', 'nret'].forEach((k, j) => { cols[k][i] = P[i * 7 + j]; });
  const grid = { x0: g.x0, y1: g.y1, w: g.w, h: g.h, cell: 1, cellY: 1, lat: 0 };
  let green = null;
  if (g.green) { green = new Float32Array(g.w * g.h); for (let r = 0; r < g.h; r++) for (let c = 0; c < g.w; c++) { const e = g.x0 + c + 0.5, m = g.y1 - r - 0.5; green[r * g.w + c] = g.green.some(([a, d, f, q]) => e > a && e < d && m > f && m < q) ? 0 : 0.4; } }
  await write(dir, { cols, grid, local: grid, at: (i) => [cols.x[i], cols.y[i]], green, about: { modelAt: null, build: null, yearsBefore: null, leaf: g.leaf || 'off', erased: 0, photoOfModel: !!green } });
}

async function main() {
  const a = process.argv.slice(2), photo = a.includes('--photo'), rest = a.filter((x) => x !== '--photo'), odd = rest.find((x) => x.startsWith('--'));
  if (odd) throw new Error('no such word: only --photo');
  if (rest[0] === 'cells' && rest.length === 3) return cells(rest[1], rest[2], photo);
  if (rest[0] === 'made' && rest.length === 2) return made(rest[1]);
  throw new Error('tune-lidar: cells <raw walk folder or id> <out dir> [--photo] | made <dir>');
}
// (a parser's own words quote the file it failed on, and these files name a place)
if (process.argv[1] && basename(process.argv[1]) === 'tune-lidar.mjs') main().catch((e) => { console.log(`The lidar's columns: ${e instanceof SyntaxError ? 'a file that should be json is not' : String(e?.message || e).replace(/-?\d+\.\d{3,}/g, '#').slice(0, 400)}`); process.exit(1); });
