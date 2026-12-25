/**
 * THE SHADE MAP'S OWN READING OF A CLOUD, RUN ON A PUBLIC FLIGHT (core session, 2026-12-25; docs/TWIN-TUNING.md 6.63, docs/LIDAR-GATES.md). The owner: "I really just want you to tune the
 * AR, and lidar in leaf off." This runs public/shade's own code on a file of points and writes what it made, for scan/tools/lidar_public.py to hold against a far denser cloud of the same
 * place. It makes no map and changes none.
 *
 *   node scan/tools/lidar-public.mjs build <points.f64> <box.json> <out folder> [--try name,name] [--green yes|no] [--flight off|on|mixed]
 *   node scan/tools/lidar-public.mjs proposals          the changes that can be tried, one line each
 *   node scan/tools/lidar-public.mjs --selftest
 *
 * points.f64: eight numbers a return, little-endian doubles: x and y (EPSG:3857), z (m), brightness, return number, returns of its pulse, class, leaf (las.js: 1 fired leaf off, 2 in leaf).
 * box.json: { box: [x0, y0, x1, y1] in EPSG:3857, lat }.
 *
 * A CHANGE IS TRIED ON A COPY. public/shade belongs to the features session, so nothing there is edited: --try copies public/shade and public/lib to a folder of its own, puts the named change
 * into the copy (PROPOSALS below: the words to find, the words to put there), and runs that. With no --try the site's own files run as they stand. A change whose words are not found stops the
 * run and says so: the site's file has moved on, and a trial that quietly did nothing would read as "no help".
 */
import { cpSync, existsSync, mkdirSync, mkdtempSync, readFileSync, rmSync, writeFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join, resolve } from 'node:path';
import { fileURLToPath, pathToFileURL } from 'node:url';

const PUBLIC = fileURLToPath(new URL('../../public/', import.meta.url));

/**
 * WHAT CLASS 18 MEANS IN THIS CLOUD, SAID BY THE POINTS (2026-12-25). LAS 1.4 made 18 "high noise" and 17 "bridge"; before it USGS's contractors used 17 and 18 for the default class and the
 * GROUND of overlapping flight lines. (USGS's own note on New York's Clinton and Essex survey of 2014: "Class 17 is Overlap Default while class 18 is Overlap ground.") Every reader here drops
 * 18, so in those surveys half the pulses that reached the ground are gone and the branches over them are kept. 2,287 public collections were looked at by their thinnest layer and 267 by a
 * 70 m square at full density: in some 155, flown 2009 to 2016, class 18 lies on the ground.
 *
 * THE TEST is not the year and not a height: DO THEY STAND AMONG THE OTHER RETURNS? Noise is over or under everything round it; ordinary returns lie between the lowest and the highest of what
 * else came back within 2 m. When most of the lot's class 18 does (AMONG_SHARE; every overlap survey looked at read 0.61 or more, 19 of the 22 plainest noise ones 0.00 to 0.04), the class
 * is ordinary returns here: one on the class 2 surface becomes ground (2), any other unclassified (1), and flagStrays then judges it as it judges every other return. When most does not, nothing is
 * touched. A noise lot that passes by mistake passes because its class 18 stands among real returns, which is where it does no harm.
 */
export function nameOverlap(cols, grid, cellOf, { shift = null, reach = 2, slack = 0.15, least = 20, share = 0.6 } = {}) {
  const { w, h } = grid, N = w * h, at = [];
  const low = new Float32Array(N).fill(Infinity), top = new Float32Array(N).fill(-Infinity), gLow = new Float32Array(N).fill(Infinity), gTop = new Float32Array(N).fill(-Infinity), n = new Uint16Array(N);
  let any = 0;
  for (let i = 0; i < cols.n; i++) if (cols.cls[i] === 18) any++;
  if (any < least) return { ordinary: false, returns: any, ground: 0, among: null };
  for (let i = 0; i < cols.n; i++) {
    const c = cols.cls[i];
    if (c === 7) continue;
    const k = cellOf(grid, cols.x[i], cols.y[i], shift);
    if (k < 0) continue;
    if (c === 18) { at.push(i, k); continue; }
    const z = cols.z[i];
    n[k]++;
    if (z < low[k]) low[k] = z;
    if (z > top[k]) top[k] = z;
    if (c === 2) { if (z < gLow[k]) gLow[k] = z; if (z > gTop[k]) gTop[k] = z; }
  }
  /* The lowest and the highest within `r` columns of column k, of all others or of the ground. */
  const span = (k, r, lo, hi) => {
    const x = k % w, y = (k / w) | 0;
    let a = Infinity, b = -Infinity, m = 0;
    for (let yy = Math.max(0, y - r); yy <= Math.min(h - 1, y + r); yy++) for (let xx = Math.max(0, x - r); xx <= Math.min(w - 1, x + r); xx++) {
      const j = yy * w + xx;
      if (lo[j] < a) a = lo[j];
      if (hi[j] > b) b = hi[j];
      m += n[j];
    }
    return [a - slack, b + slack, m];
  };
  let judged = 0, among = 0;
  for (let q = 0; q < at.length; q += 2) {
    const z = cols.z[at[q]], [a, b, m] = span(at[q + 1], reach, low, top);
    if (m < 4) continue;
    judged++;
    if (z >= a && z <= b) among++;
  }
  const said = judged ? among / judged : 0, ordinary = judged >= least && said >= share;
  let ground = 0;
  if (ordinary) for (let q = 0; q < at.length; q += 2) {
    const z = cols.z[at[q]], [a, b] = span(at[q + 1], 1, gLow, gTop);
    if (z >= a && z <= b) { cols.cls[at[q]] = 2; ground++; } else cols.cls[at[q]] = 1;
  }
  return { ordinary, returns: at.length / 2, ground, among: said };
}

/**
 * A LOW FLAT TOP, KNOWN BY ITS OWN PLANE (2026-12-25). A shed or a porch roof 2 to 3 m tall holds two or three returns a column, too few for the flat rule (three in one column) and none for the
 * column beside; it came out a tree, and trees get leaves in summer. What a hard top does and a crown cannot: the last echoes of three by three columns lie on ONE plane to a few centimetres, and
 * they are whole pulses. So the planes are asked of the points and not of the photo. Every three returns of the window make a plane; the one most others lie on is taken. `least` on it, `share`
 * of all that came back above `from` in the window, `whole` of them unsplit, and the columns that hold them joined into a patch of `cells` or more. No size or angle beyond a slope of 1 in 1.
 * A column with something standing `over` m and more above that plane (a shed under a bare crown) is left as it is: a structure's column is stood solid to its highest return, crown and all.
 */
export function flatLow(cols, model, kind, why, st, cellOf, { shift = null, from = 1, to = 6, slack = 0.07, least = 6, share = 0.8, whole = 0.8, cells = 4, steep = 1, over: clear = 1 } = {}) {
  const { grid, w, h, ground } = model, N = w * h, at = new Map();
  for (let i = 0; i < cols.n; i++) {
    if (cols.cls[i] === 7 || cols.cls[i] === 18 || (cols.ret[i] || 1) < (cols.nret[i] || 1)) continue;
    const k = cellOf(grid, cols.x[i], cols.y[i], shift);
    if (k < 0 || kind[k] === 1) continue;
    const over = cols.z[i] - ground[k];
    if (over < from || over > to) continue;
    if (!at.has(k)) at.set(k, []);
    at.get(k).push(i);
  }
  const [sx, sy] = shift || [0, 0], X = (i) => (cols.x[i] + sx - grid.x0) / grid.cell, Y = (i) => (grid.y1 - cols.y[i] - sy) / (grid.cellY || grid.cell), on = new Uint8Array(N); // in columns, about 1 m
  for (const k of at.keys()) {
    const x = k % w, y = (k / w) | 0, P = [];
    for (let yy = Math.max(0, y - 1); yy <= Math.min(h - 1, y + 1); yy++) for (let xx = Math.max(0, x - 1); xx <= Math.min(w - 1, x + 1); xx++) for (const i of at.get(yy * w + xx) || []) P.push([X(i) - x, Y(i) - y, cols.z[i], yy * w + xx, (cols.nret[i] || 1) === 1]);
    if (P.length < least) continue;
    const step = Math.max(1, Math.floor(P.length / 12)), Q = P.filter((_, i) => i % step === 0).slice(0, 12);
    let best = null;
    for (let a = 0; a < Q.length; a++) for (let b = a + 1; b < Q.length; b++) for (let c = b + 1; c < Q.length; c++) {
      const [p, q, r] = [Q[a], Q[b], Q[c]], ux = q[0] - p[0], uy = q[1] - p[1], uz = q[2] - p[2], vx = r[0] - p[0], vy = r[1] - p[1], vz = r[2] - p[2], d = ux * vy - uy * vx;
      if (Math.abs(d) < 0.3) continue; // three in a line make no plane
      const gx = (uz * vy - uy * vz) / d, gy = (ux * vz - uz * vx) / d;
      if (Math.hypot(gx, gy) > steep) continue;
      const hit = P.filter((t) => Math.abs(t[2] - p[2] - gx * (t[0] - p[0]) - gy * (t[1] - p[1])) <= slack);
      if (!best || hit.length > best.length) best = hit;
    }
    if (!best || best.length < least || best.length < share * P.length || best.filter((t) => t[4]).length < whole * best.length) continue;
    for (const t of best) if (!(st.top[t[3]] > t[2] - ground[t[3]] + clear)) on[t[3]] = 1;
  }
  const seen = new Uint8Array(N);
  let made = 0;
  for (let s0 = 0; s0 < N; s0++) {
    if (!on[s0] || seen[s0]) continue;
    const patch = [s0];
    seen[s0] = 1;
    for (let q = 0; q < patch.length; q++) {
      const x = patch[q] % w, y = (patch[q] / w) | 0;
      for (let yy = Math.max(0, y - 1); yy <= Math.min(h - 1, y + 1); yy++) for (let xx = Math.max(0, x - 1); xx <= Math.min(w - 1, x + 1); xx++) { const j = yy * w + xx; if (on[j] && !seen[j]) { seen[j] = 1; patch.push(j); } }
    }
    if (patch.length < cells) continue;
    for (const k of patch) { kind[k] = 4; why[k] = 13; made++; }
  }
  return made;
}

/** The changes on trial: { name: { why, edits: [[file under public/, words to find, words to put]] } }. Every one is a proposal to the features session. */
export const PROPOSALS = {
  overlap18: {
    why: 'class 18 is the ground of overlapping flight lines when it stands among the other returns, and noise when it does not',
    edits: [
      ['shade/structures.js', 'export function flagStrays(', () => `${nameOverlap.toString()}\nexport function flagStrays(`],
      ['shade/structures.js', '  if (!cols?.n) return 0;\n  const { w, h } = grid;', '  if (!cols?.n) return 0;\n  nameOverlap(cols, grid, cellOf, { shift });\n  const { w, h } = grid;'],
    ],
  },
  cloudphoto: {
    why: 'a summer photo with nothing in it (a cloud: every square the same green) is passed over for the next nearest frame',
    edits: [
      ['shade/naip.js', 'async function readFrame(bbox, w, h, { flownMs, fetchFn, decodePng, timeoutMs }) {', `/** Is there nothing to tell apart in this reading? A cloud over the frame reads the same everywhere (0.04 from its 5th to its 95th in a hundred; a yard with a roof and a tree 0.3 to 0.6). */
export function featureless(green, least = 0.1) {
  const v = Float32Array.from(green).filter(Number.isFinite).sort();
  return !v.length || v[Math.floor(0.95 * (v.length - 1))] - v[Math.floor(0.05 * (v.length - 1))] < least;
}

async function readFrame(bbox, w, h, { flownMs, fetchFn, decodePng, timeoutMs }) {`],
      ['shade/naip.js', '  const frame = pickFrame(items, ring, flownMs);\n  if (!frame) return null;\n', '  let first = null;\n  for (let go = 0; go < 4 && items.length; go++) {\n  const frame = pickFrame(items, ring, flownMs);\n  if (!frame) break;\n  items.splice(items.indexOf(frame), 1);\n'],
      ['shade/naip.js', "  if (out) out.frame = { id: frame.id, date: new Date(frame.date).toISOString().slice(0, 10), source: 'planetary-computer' };\n  return out;\n", "  if (out) out.frame = { id: frame.id, date: new Date(frame.date).toISOString().slice(0, 10), source: 'planetary-computer' };\n  if (out && !featureless(out)) return out;\n  first = first || out;\n  }\n  return first; // nothing but even frames (a lot of one kind of ground): the nearest, as before\n"],
    ],
  },
  flatlow: {
    why: 'a low top whose returns lie on one plane is a structure (a shed, a porch), not a tree, whatever the photo says',
    edits: [
      ['shade/structures.js', 'export function flagStrays(', () => `${flatLow.toString()}\nexport function flagStrays(`],
      ['shade/structures.js', '  const lowInfo = lowStructures(', '  flatLow(cols, model, kind, why, st, cellOf, { shift });\n  const lowInfo = lowStructures('],
      ['shade/structures.js', "  12: 'building: a hole in a roof (no return at all, roof on all four sides)',\n", "  12: 'building: a hole in a roof (no return at all, roof on all four sides)',\n  13: 'low structure: its returns lie on one plane',\n"],
    ],
  },
  lastecho: {
    why: 'NOT PASSED: the last echo of a split pulse counts for 0.76 of it, not an equal share (fitted on one Philadelphia window, better in the woods, worse in the window kept to judge); here for the sky in the photos to judge, not for the live map',
    edits: [
      ['shade/canopy.js', '    const wt = 1 / Math.max(1, cols.nret[i] || 1);\n', '    const nr = Math.max(1, cols.nret[i] || 1), wt = nr === 1 ? 1 : (cols.ret[i] || 1) >= nr ? LAST_ECHO : (1 - LAST_ECHO) / (nr - 1);\n'],
      ['shade/canopy.js', 'const NOISE = new Set([7, 18]);\n', 'const NOISE = new Set([7, 18]);\nconst LAST_ECHO = 0.76;\n'],
    ],
  },
};

/** public/ as it stands (no names), or a copy with the named proposals put in: { dir, done } (done() takes the copy away). */
export function shadeWith(names = [], from = PUBLIC, proposals = PROPOSALS) {
  if (!names.length) return { dir: from, done() {} };
  const dir = mkdtempSync(join(tmpdir(), 'shade-try-'));
  for (const d of ['shade', 'lib']) cpSync(join(from, d), join(dir, d), { recursive: true });
  writeFileSync(join(dir, 'package.json'), '{"type":"module"}');
  for (const n of names) {
    const p = proposals[n];
    if (!p) throw new Error(`no proposal called ${n}: ${Object.keys(proposals).join(', ') || 'none yet'}`);
    for (const [file, find, put] of p.edits) {
      const at = join(dir, file), was = readFileSync(at, 'utf8');
      if (was.split(find).length !== 2) throw new Error(`${n}: its words stand ${was.split(find).length - 1} times in ${file}, not once: the site's file has moved on`);
      writeFileSync(at, was.replace(find, () => (typeof put === 'function' ? put() : put)));
    }
  }
  return { dir, done() { rmSync(dir, { recursive: true, force: true }); } };
}

/** The file of points as las.js's columns. */
export function columnsOf(f64, makeColumns) {
  const n = f64.length / 8, c = makeColumns(n);
  for (let i = 0; i < n; i++) {
    const o = 8 * i;
    c.x[i] = f64[o]; c.y[i] = f64[o + 1]; c.z[i] = f64[o + 2]; c.intensity[i] = f64[o + 3];
    c.ret[i] = f64[o + 4]; c.nret[i] = f64[o + 5]; c.cls[i] = f64[o + 6]; c.leaf[i] = f64[o + 7];
  }
  return c;
}

/** The build as rebuild.js does it from the points on: onePass, flagStrays, treesModel, finishedModel. `green` naip.js's reading or null. */
export async function buildWith(dir, f64, { box, lat }, { green = null, flight = undefined } = {}) {
  const at = (f) => import(pathToFileURL(join(dir, 'shade', f)).href);
  const [las, passes, structures, grid, trees, out] = await Promise.all(['las.js', 'passes.js', 'structures.js', 'grid.js', 'trees-model.js', 'model-out.js'].map(at));
  const read = columnsOf(f64, las.makeColumns);
  const { cols, season } = passes.onePass(read, box, Math.cos(lat * Math.PI / 180));
  structures.flagStrays(cols, grid.gridOver(box, 1, lat));
  /* An all-NaN reading, not null: treesModel fetches the photo itself when it is handed none, and a run must say which it had. */
  const g = grid.gridOver(box, 1, lat), none = new Float32Array(g.w * g.h).fill(NaN);
  const t = await trees.treesModel(cols, box, null, lat, { flight: flight === undefined ? season : flight, green: green || none });
  const fin = out.finishedModel({ model: t.model, season: t.season, cols, shift: null });
  return { ...fin, leaves: t.season.kind };
}

async function photoFor(box, lat, dir) {
  const at = (f) => import(pathToFileURL(join(dir, 'shade', f)).href);
  const [{ greenOver }, { gridOver }] = await Promise.all([at('naip.js'), at('grid.js')]);
  const { PNG } = (await import('pngjs')).default ?? await import('pngjs');
  const decodePng = async (b) => { const p = PNG.sync.read(Buffer.from(b)); return { data: new Uint8ClampedArray(p.data.buffer, p.data.byteOffset, p.data.length), width: p.width, height: p.height }; };
  return greenOver(gridOver(box, 1, lat), { flownMs: Date.UTC(2025, 3, 18), decodePng });
}

export function write(outDir, fin) {
  mkdirSync(outDir, { recursive: true });
  const kinds = {};
  for (const [k, a] of Object.entries({ ...fin.arrays, leaves: fin.leaves })) {
    if (!a || /^pt/.test(k)) continue;
    kinds[k] = a.constructor.name;
    writeFileSync(join(outDir, `${k}.bin`), Buffer.from(a.buffer, a.byteOffset, a.byteLength));
  }
  writeFileSync(join(outDir, 'meta.json'), JSON.stringify({ grid: fin.meta.grid, layers: fin.meta.layers, counts: fin.meta.counts, arrays: kinds }));
}

/** A made-up lot of 40 by 40 m, bare: level ground at 100 m, a house, a shed 2.4 m tall and one crown. `per` pulses a square metre. Rows as points.f64 holds them. */
export function madeUp({ per = 3, seed = 1 } = {}) {
  let s = seed;
  const r = () => { s = (Math.imul(s, 1103515245) + 12345) & 0x7fffffff; return s / 0x7fffffff; };
  const lat = 40, k = Math.cos(lat * Math.PI / 180), x0 = -9e6, y0 = 4.8e6, rows = [];
  const put = (x, y, z, ret, nret, cls) => rows.push([x0 + x / k, y0 + y / k, z + 0.02 * (r() + r() - 1), 1000, ret, nret, cls, 1]);
  for (let i = 0; i < 1600 * per; i++) {
    const x = 40 * r(), y = 40 * r();
    if (x > 6 && x < 18 && y > 6 && y < 16) put(x, y, 106, 1, 1, 1);
    else if (x > 26 && x < 30 && y > 6 && y < 10) put(x, y, 102.4 + 0.1 * (x - 26), 1, 1, 1);
    else if (Math.hypot(x - 28, y - 28) < 5 && r() < 0.7) { put(x, y, 104 + 5 * r(), 1, 2, 1); put(x, y, 100, 2, 2, 2); } else put(x, y, 100, 1, 1, 2);
  }
  return { rows, where: { box: [x0, y0, x0 + 40 / k, y0 + 40 / k], lat }, at: (x, y) => Math.floor(40 - y) * 40 + Math.floor(x) };
}

/** What a build made, as one string of bytes, to say whether two are the same to the last one. */
const bytes = (fin) => Object.keys(fin.arrays).sort().map((k) => k + (fin.arrays[k] ? Buffer.from(fin.arrays[k].buffer, fin.arrays[k].byteOffset, fin.arrays[k].byteLength).toString('base64') : '')).join('|');

export async function selftest() {
  const ok = (c, w) => { if (!c) throw new Error(`selftest: ${w}`); };
  const flatten = (rows) => Float64Array.from(rows.flat());
  const run = async (names, rows, where, green = null, proposals = PROPOSALS) => {
    const { dir, done } = shadeWith(names, PUBLIC, proposals);
    try { return await buildWith(dir, flatten(rows), where, { green, flight: 'off' }); } finally { done(); }
  };
  const light = (fin, k) => { const { nz, z0 } = fin.meta.layers; let t = 0; for (let l = 0; l < nz; l++) if (z0 + l + 0.5 > 100.5) t += fin.arrays.mu[k * nz + l]; return Math.exp(-t); };
  const { rows, where, at } = madeUp();
  const crown = [], shed = [];
  for (let y = 24; y < 33; y++) for (let x = 24; x < 33; x++) if (Math.hypot(x + 0.5 - 28, y + 0.5 - 28) < 4) crown.push(at(x + 0.5, y + 0.5));
  for (let y = 6; y < 10; y++) for (let x = 26; x < 30; x++) shed.push(at(x + 0.5, y + 0.5));
  const mean = (fin) => crown.reduce((a, k) => a + light(fin, k), 0) / crown.length;
  const site = await run([], rows, where);
  ok(site.arrays.kind[at(12, 11)] === 1, 'the house is a building');

  /* A copy with nothing changed in it builds what the site builds, to the last byte. */
  ok(bytes(site) === bytes(await run(['none'], rows, where, null, { none: { why: '', edits: [] } })), 'the copy is the site');
  let stopped = '';
  try { shadeWith(['bad'], PUBLIC, { bad: { why: '', edits: [['shade/canopy.js', 'words that stand nowhere', '']] } }); } catch (e) { stopped = e.message; }
  ok(/0 times/.test(stopped), 'words that are not found stop the run');

  /* CLASS 18. A lot without it: not a byte moves. The other half of the pulses named 17 and 18 (an overlapping flight line): off, the crown darkens; on, it is the lot's own again. */
  ok(bytes(site) === bytes(await run(['overlap18'], rows, where)), 'no class 18, nothing moves');
  const lap = rows.map((q) => [...q]);
  let pulse = 0;
  for (const q of lap) { if (q[4] === 1) pulse++; if (pulse % 2) q[6] = q[6] === 2 ? 18 : 17; }
  const heard = await run(['overlap18'], lap, where), dropped = await run([], lap, where);
  ok(Math.abs(mean(heard) - mean(site)) < 0.005 && mean(dropped) < mean(site) - 0.04, `overlap: the site ${mean(site).toFixed(3)}, class 18 dropped ${mean(dropped).toFixed(3)}, heard ${mean(heard).toFixed(3)}`);
  /* High noise: birds and haze over the lot, echoes under it. Not a byte moves. */
  const noisy = [...rows.map((q) => [...q])];
  for (let i = 0; i < 400; i++) { const q = rows[(i * 11) % rows.length]; noisy.push([q[0], q[1], i % 3 ? 118 + (i % 40) : 92, 5, 1, 1, 18, 1]); }
  ok(bytes(await run([], noisy, where)) === bytes(await run(['overlap18'], noisy, where)), 'high noise stays noise');

  /* THE SHED in a thin flight (1.5 pulses a square metre), no photo to go by: a tree, off; a structure, on; and the crown and the house as they were. */
  const few = madeUp({ per: 1.5, seed: 2 }), thinSite = await run([], few.rows, where), flat = await run(['flatlow'], few.rows, where), n = (fin, l, v) => l.filter((k) => fin.arrays.kind[k] === v).length;
  ok(n(thinSite, shed, 4) === 0 && n(flat, shed, 4) >= 9, `the shed: ${n(thinSite, shed, 4)} of ${shed.length} columns a structure off, ${n(flat, shed, 4)} on`);
  ok(n(flat, crown, 4) === 0 && n(flat, crown, 2) === n(thinSite, crown, 2) && flat.meta.counts.building === thinSite.meta.counts.building, 'the crown and the house stand');

  /* The same shed under a bare crown 7 to 12 m up that splits one pulse in eight: whatever it is called, no crown over it is stood solid. */
  let turn = 0;
  const under = madeUp({ per: 3, seed: 3 }).rows.flatMap((q) => { const kx = Math.cos(where.lat * Math.PI / 180), x = (q[0] - where.box[0]) * kx, y = (q[1] - where.box[1]) * kx; return Math.hypot(x - 28, y - 8) < 4 && turn++ % 8 === 0 ? [[q[0], q[1], 107 + (turn % 6), 500, 1, 2, 1, 1], [...q.slice(0, 4), 2, 2, q[6], 1]] : [q]; });
  const tower = (fin) => { const { nz, z0 } = fin.meta.layers; let c = 0; for (const k of shed) for (let l = 0; l < nz; l++) if (z0 + l + 0.5 > 104 && fin.arrays.mu[k * nz + l] > 4) c++; return c; };
  const crowned = await run(['flatlow'], under, where);
  ok(tower(crowned) === 0 && n(crowned, shed, 4) >= 6 && tower(await run([], under, where)) === 0, `a crown over a shed stood solid: ${tower(crowned)} cubes`);

  /* THE CLOUD in the photo: the nearest frame is one grey; off it is taken, on the next one is. */
  const decodePng = async (b) => { const v = new Uint8Array(b)[0], w = 80, d = new Uint8ClampedArray(w * w * 4).fill(255); for (let i = 0; i < w * w; i++) { d[4 * i] = v ? (i % w < 40 ? 200 : 60) : 90; d[4 * i + 1] = v ? 60 : 120; } return { data: d, width: w, height: w }; };
  const world = { type: 'Polygon', coordinates: [[[-180, -80], [180, -80], [180, 80], [-180, 80], [-180, -80]]] };
  const fetchFn = async (u, i) => (i?.method === 'POST'
    ? { ok: true, json: async () => ({ features: [['cloud', '2020-05-01'], ['clear', '2019-07-01']].map(([id, d]) => ({ id, geometry: world, properties: { datetime: d, gsd: 0.6 } })) }) }
    : { ok: true, arrayBuffer: async () => new Uint8Array([/item=clear/.test(u) ? 1 : 0]).buffer });
  const took = {};
  for (const names of [[], ['cloudphoto']]) {
    const { dir, done } = shadeWith(names);
    try {
      const { greenOver } = await import(pathToFileURL(join(dir, 'shade', 'naip.js')).href), { gridOver } = await import(pathToFileURL(join(dir, 'shade', 'grid.js')).href);
      took[names.length] = (await greenOver(gridOver(where.box, 1, where.lat), { flownMs: Date.UTC(2020, 3, 1), fetchFn, decodePng })).frame.id;
    } finally { done(); }
  }
  ok(took[0] === 'cloud' && took[1] === 'clear', `the photo: ${took[0]} off, ${took[1]} on`);

  /* THE LAST ECHO: more light through the crown, the house as solid as it was. */
  const last = await run(['lastecho'], rows, where);
  ok(mean(last) > mean(site) + 0.1 && light(last, at(12, 11)) === light(site, at(12, 11)), `the last echo: ${mean(site).toFixed(3)} off, ${mean(last).toFixed(3)} on`);
  console.log(`lidar-public selftest: ok. Light through the made-up crown ${mean(site).toFixed(3)}; half its pulses named 17 and 18: ${mean(dropped).toFixed(3)} as now, ${mean(heard).toFixed(3)} with overlap18. The shed: ${n(thinSite, shed, 4)} of ${shed.length} columns a structure (${n(thinSite, shed, 2) + n(thinSite, shed, 3)} a tree), ${n(flat, shed, 4)} with flatlow. The photo: ${took[0]}, ${took[1]} with cloudphoto. lastecho ${mean(last).toFixed(3)}.`);
}

async function main(argv) {
  const opt = (n, d) => { const i = argv.indexOf(`--${n}`); return i < 0 ? d : argv[i + 1]; };
  if (argv[0] === '--selftest' || argv[0] === 'selftest') { await selftest(); return; }
  if (argv[0] === 'proposals') { for (const [n, p] of Object.entries(PROPOSALS)) console.log(`${n}: ${p.why}`); return; }
  if (argv[0] === 'build') {
    const [, pts, boxFile, outDir] = argv, b = readFileSync(pts);
    const f64 = new Float64Array(b.buffer.slice(b.byteOffset, b.byteOffset + b.byteLength));
    const where = JSON.parse(readFileSync(boxFile, 'utf8'));
    const { dir, done } = shadeWith(String(opt('try', '')).split(',').filter(Boolean));
    try {
      let green = null;
      if (opt('green', 'no') === 'yes') {
        const kept = `${boxFile}.green${String(opt('try', '')).includes('cloudphoto') ? '2' : ''}.f32`; // the summer photo, read once for a box
        if (existsSync(kept)) { const g = readFileSync(kept); green = new Float32Array(g.buffer.slice(g.byteOffset, g.byteOffset + g.byteLength)); }
        else { green = await photoFor(where.box, where.lat, dir); if (!green) throw new Error('the summer photo did not answer'); writeFileSync(kept, Buffer.from(green.buffer, green.byteOffset, green.byteLength)); }
      }
      const fin = await buildWith(dir, f64, where, { green, flight: opt('flight', undefined) });
      write(outDir, fin);
      console.log(JSON.stringify({ returns: f64.length / 8, try: opt('try', '') || null, photo: !!green, counts: fin.meta.counts }));
    } finally { done(); }
    return;
  }
  throw new Error('build <points.f64> <box.json> <out> | proposals | --selftest');
}

if (process.argv[1] && resolve(process.argv[1]) === fileURLToPath(import.meta.url)) await main(process.argv.slice(2));
