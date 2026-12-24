/**
 * THE PHONE'S LIGHT READINGS AGAINST THE FUSED MODEL (features session, 2026-12-24; asked by the core session). The
 * density given in leaf to plant only the walks have (fuse.js PLANT_LEAF_MU, 0.5) has nothing behind it but the
 * literature. Do the owner's readings, taken with leaves on, come nearer with it, or with the old 2.3?
 *
 *   node tools/shade-fused-readings.js       (workflow 35, fused: yes)
 *
 * For every map with walks' plants kept: the readings that lie inside its lidar model, day by day; the fused model made
 * once per density (a copy of fuse.js with the one number changed, thrown away after); each reading judged as the field
 * check judges it (shade-field-check.js). Only a reading whose ray passes such plant can tell, so those are counted
 * apart, with how many separate places they come from (readings a step apart are not separate looks).
 *
 * The logs are public: counts, shares, dates and metres only. No place, no id, and an error says only which step failed
 * (a refused query's text would hold the box it asked for).
 */
import { readFileSync, rmSync, writeFileSync } from 'node:fs';
import { createHash } from 'node:crypto';
import { transmittance, groundAt } from '../public/shade/rays.js';
import { muWithLeaves } from '../public/shade/seasonal.js';
import { toMerc } from '../public/shade/ept.js';
import { sunAt } from '../public/shade/sun.js';
import { usable, splitVisits, joinTrack, compassOffset, operatorShadow, sunOffFace, sunGain, sunOrShadeAround } from '../public/shade/truth.js';

/* 2.3 is what PLANT_LEAF_MU 0 gives (PLANT_MU). */
export const DENSITIES = [2.3, 1, 0.5, 0.25, 0.15];
export const LEAVES = [0.15, 0.3, 0.5, 0.75, 1];
export const ON_FOOT = new Set(['2026-10-17']); // held 1.07 m up and tilted at the sun (SHADE-FINDINGS 25); other days: the hopper
const EDGE_M = 5, MATTERS = 0.02;

/** A fused file as rays.js reads it, with its two canopies (light-worker.js does the same). */
export function asModel({ meta, arrays }) {
  const { grid, layers: { z0, dz, nz } } = meta, { w, h } = grid;
  const muOff = arrays.mu, muOn = arrays.muOn || arrays.mu;
  let top = z0;
  for (let k = 0; k < w * h; k++) for (let l = nz - 1; l >= 0; l--) if (muOff[k * nz + l] > 0 || muOn[k * nz + l] > 0) { top = Math.max(top, z0 + (l + 1) * dz); break; }
  return { model: { w, h, nz, dz, z0, ground: arrays.ground, top, mu: muOff, grid, fences: meta.fences || [] }, season: { muOff, muOn } };
}

/** One visit's readings: what the phone said, and the beam by the model at every density and share of leaves. */
export function judge(visit, models, { foot = false } = {}) {
  const phoneM = foot ? 1.07 : 1.27;
  const u = usable(visit, foot ? { maxTiltDeg: 90, maxAcc: 15 } : {});
  if (u.length < 20) return { usable: u.length, rows: [] };
  const mount = foot ? null : compassOffset(u), R = Math.PI / 180, G = models[0].model.grid, { w, h } = models[0].model;
  const rows = [];
  for (const s of u) {
    const sun = sunAt(s.lat, s.lng, s.t);
    if (sun.elevation <= 2) continue;
    const [X, Y] = toMerc([s.lng, s.lat]), gx = (X - G.x0) / G.cell, gy = (G.y1 - Y) / (G.cellY || G.cell);
    if (Math.min(gx, gy, w - gx, h - gy) < 2 * EDGE_M) continue;
    if (!foot && operatorShadow(mount && s.face != null ? (s.face + mount.offset) % 360 : s.heading, sun.azimuth)) continue;
    const ce = Math.cos(sun.elevation * R), dir = [Math.sin(sun.azimuth * R) * ce, Math.cos(sun.azimuth * R) * ce, Math.sin(sun.elevation * R)];
    const T = models.map((m) => m.leaves.map((mu) => { const q = { ...m.model, mu }; return transmittance(q, gx, gy, groundAt(q, gx, gy) + phoneM, dir); }));
    rows.push({ t: s.t, lux: s.lux, gain: sunGain(sunOffFace(s.up, sun.elevation, sun.azimuth)), T, spot: `${Math.floor(gx / 10)},${Math.floor(gy / 10)}` });
  }
  const so = sunOrShadeAround(rows);
  return { usable: u.length, inside: rows.length, clear: so.clear, rows: so.clear ? rows.flatMap((r, i) => (so.judged[i] ? [{ ...r, sun: so.sun[i] }] : [])) : [] };
}

/** Agreement by density (rows) and share of leaves (columns), over the readings where the density matters at that share, and where it changes the verdict. */
export function table(rows) {
  return LEAVES.map((f, j) => {
    const span = (r) => { const v = r.T.map((d) => d[j]); return Math.max(...v) - Math.min(...v); };
    const touched = rows.filter((r) => span(r) > MATTERS);
    const turned = touched.filter((r) => new Set(r.T.map((d) => d[j] >= 0.5)).size > 1);
    const spots = (l) => new Set(l.map((r) => r.spot)).size;
    return {
      leaves: f, all: rows.length, touched: touched.length, touchedSpots: spots(touched), touchedSun: touched.filter((r) => r.sun).length, turned: turned.length, turnedSpots: spots(turned), turnedSun: turned.filter((r) => r.sun).length,
      agree: DENSITIES.map((d, i) => ({ d, all: rows.filter((r) => (r.T[i][j] >= 0.5) === r.sun).length, turned: turned.filter((r) => (r.T[i][j] >= 0.5) === r.sun).length })),
    };
  });
}

let step = 'starting';
async function main() {
  const { query } = await import('./corpus-db.js');
  const { BUCKET, CORPUS_BUCKET, API, account, list, readObject } = await import('../scan/tools/twin-r2.mjs');
  const { loadModel } = await import('../public/lib/lidar-model.js');
  const token = process.env.CLOUDFLARE_API_TOKEN;
  /* The fusing at each density: fuse.js itself with the one number changed, beside it so its imports hold. */
  const src = readFileSync(new URL('../public/shade/fuse.js', import.meta.url), 'utf8'), line = /export const PLANT_LEAF_MU = [\d.]+;/;
  if (!line.test(src)) throw new Error('no PLANT_LEAF_MU');
  const made = [], F = [];
  try {
    for (const d of DENSITIES) { const u = new URL(`../public/shade/_leafmu_${String(d).replace('.', '_')}.js`, import.meta.url); writeFileSync(u, src.replace(line, `export const PLANT_LEAF_MU = ${d};`)); made.push(u); F.push(await import(u.href)); }
  } finally { for (const u of made) rmSync(u, { force: true }); }
  step = 'listing the kept plants';
  const base = (b) => account(token).then((a) => `${API}/accounts/${a}/r2/buckets/${b}`);
  const kept = (await list(await base(BUCKET), token, 'plants/')).filter((o) => /^plants\/[^/]+\.json$/.test(o.key));
  console.log(`\nTHE PHONE'S LIGHT READINGS AGAINST THE FUSED MODEL: ${kept.length} map(s) with walks' plants kept.`);
  let n = 0;
  for (const o of kept) {
    const name = `Map ${++n}`;
    step = `${name}: its record`;
    const key = o.key.slice(7, -5).replace(/'/g, "''");
    const m = query(`SELECT user_id, lng, lat FROM maps WHERE key = '${key}' LIMIT 1`)[0];
    if (!m) { console.log(`${name}: not among the signed-in maps.`); continue; }
    step = `${name}: its lidar model`;
    const at = `models/user/${m.user_id}/${createHash('sha256').update(o.key.slice(7, -5)).digest('hex')}/shade`;
    const lidar = await loadModel(async (u) => {
      const part = /[?&]part=(\d+)/.exec(u)?.[1], b = await readObject(CORPUS_BUCKET, `${at}${part ? `.${part}` : ''}.bin`);
      return b ? { ok: true, status: 200, arrayBuffer: async () => b.buffer.slice(b.byteOffset, b.byteOffset + b.byteLength) } : { ok: false, status: 404 };
    }, 'model').catch(() => null);
    if (!lidar?.meta) { console.log(`${name}: no lidar model kept.`); continue; }
    step = `${name}: the readings inside it`;
    const G = lidar.meta.grid, R = 6378137, D = 180 / Math.PI;
    const lng = (x) => (x / R) * D, lat = (y) => (2 * Math.atan(Math.exp(y / R)) - Math.PI / 2) * D;
    const box = `lng > ${lng(G.x0)} AND lng < ${lng(G.x0 + G.w * G.cell)} AND lat < ${lat(G.y1)} AND lat > ${lat(G.y1 - G.h * (G.cellY || G.cell))}`;
    const spans = query(`SELECT session, MIN(t) AS a, MAX(t) AS b, COUNT(*) AS n FROM shade_fixes WHERE ${box} GROUP BY session`).filter((r) => r.n >= 30);
    if (!spans.length) { console.log(`${name}: no light readings inside its model.`); continue; }
    /* an uploaded export wins over the pushed recording it repeats (shade-field-check.js pickSessions) */
    const up = spans.filter((r) => /^upload /.test(String(r.session))), use = spans.filter((r) => up.includes(r) || !up.some((q) => q.a <= r.b && r.a <= q.b));
    step = `${name}: the fusing`;
    const plants = JSON.parse((await readObject(BUCKET, o.key)).toString()), origin = Array.isArray(plants.origin) && plants.origin.every(Number.isFinite) ? plants.origin : [m.lng, m.lat];
    const models = [];
    for (const f of F) {
      const g = f.fusedGrid(lidar.meta), got = async (v, fn) => (v ? fn(v, origin, g).catch(() => null) : null);
      const opts = { open: await got(plants.seen, f.openFromSeen), openHigh: await got(plants.seenHigh, f.openHighFromSeen), openBare: await got(plants.clearHigh, f.openHighFromSeen), built: await got(plants.structures, f.structuresFromWalk), walkGround: await got(plants.cover, f.walkGroundFromCover), sky: await got(plants.skyOpen, f.skyFromPlants) };
      const { model, season } = asModel(f.fuseModel(lidar, plants, origin, opts));
      models.push({ model, leaves: LEAVES.map((s) => muWithLeaves(season, s)), on: season.muOn });
    }
    const M = models[0].model; let differ = 0, cells = 0;
    for (let k = 0; k < M.w * M.h; k++) { let any = false; for (let l = 0; l < M.nz; l++) if (models[0].on[k * M.nz + l] !== models[2].on[k * M.nz + l]) { differ++; any = true; } if (any) cells++; }
    console.log(`${name}: ${lidar.arrays.muOn ? '' : 'NO SUMMER COPY; '}${differ.toLocaleString('en-US')} cubes over ${cells.toLocaleString('en-US')} half-metre cells take the leaf density under test.`);
    step = `${name}: the scoring`;
    const days = new Map();
    for (const r of use) {
      const s = String(r.session).replace(/'/g, "''"), fix = [], lux = [], ori = [];
      for (let a = r.a; a <= r.b; a += 7200000) {
        const p = `session = '${s}' AND t >= ${a} AND t < ${Math.min(r.b + 1, a + 7200000)}`;
        fix.push(...query(`SELECT t, lat, lng, acc, speed, bearing FROM shade_fixes WHERE ${p} AND ${box} ORDER BY t`).map((q) => [q.t, q.lat, q.lng, q.acc, q.speed, q.bearing]));
        lux.push(...query(`SELECT t, lux FROM shade_lux WHERE ${p} ORDER BY t`).map((q) => [q.t, q.lux]));
        ori.push(...query(`SELECT t, nx, ny, nz, head FROM shade_orient WHERE ${p} ORDER BY t`).map((q) => [q.t, q.nx, q.ny, q.nz, q.head]));
      }
      for (const v of splitVisits(joinTrack(fix, lux, { orient: ori }))) {
        const day = new Date(v[0].t).toLocaleDateString('en-CA', { timeZone: 'America/New_York' });
        if (!days.has(day)) days.set(day, []);
        days.get(day).push(v);
      }
    }
    const all = [];
    for (const [day, visits] of [...days].sort()) {
      const rows = [];
      let us = 0, dull = 0;
      for (const v of visits) { const j = judge(v, models, { foot: ON_FOOT.has(day) }); us += j.usable; if (!j.clear) dull++; rows.push(...j.rows.map((r) => ({ ...r, spot: `${day} ${r.spot}` }))); }
      console.log(`  ${day}${ON_FOOT.has(day) ? ' (on foot)' : ''}: ${visits.length} visit(s), ${us} usable readings, ${rows.length} judged${dull ? `; ${dull} visit(s) with no clear split into sun and shade` : ''}.`);
      if (rows.length) print(table(rows)); all.push(...rows);
    }
    if (days.size > 1 && all.length) { console.log('  ALL DAYS:'); print(table(all)); }
  }
}
function print(tb) {
  for (const t of tb) console.log(`    leaves ${Math.round(t.leaves * 100)}% on: the density matters to ${t.touched} of ${t.all} (${t.touchedSpots} places of 16 ft; the phone read sun at ${t.touchedSun}), changes the verdict at ${t.turned} (${t.turnedSpots} places; sun at ${t.turnedSun}). Agree, of those ${t.turned} / of all: ${t.agree.map((a) => `at ${a.d}: ${a.turned} / ${a.all}`).join('; ')}`);
}
if (import.meta.url === `file://${process.argv[1]}`) main().catch(() => { console.log(`Failed while: ${step}. (The error's own words are not printed: they could hold a place.)`); process.exit(1); });
