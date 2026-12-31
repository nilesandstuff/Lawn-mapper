/**
 * The shade map's pieces (public/shade/), without the network.
 *
 *   node tools/shade.test.js
 */
import { lasHeader, makeColumns, readRecord, gpsTimes, gpsMs, leafOfMs, LEAF_OFF, LEAF_ON } from '../public/shade/las.js';
import { onePass } from '../public/shade/passes.js';
import { structuresOf, structuresFrom, structuresFor, flagStrays, wallsOf, greenCut, WALL_INSET_M, NOTHING, BUILDING, TREE, SOLID_TREE, STRUCTURE, UNKNOWN } from '../public/shade/structures.js';
import { ndviFromBsq, ndviFromRgba, pickFrame, inPolygon, featureless, greenOver, STAC, CROP } from '../public/shade/naip.js';
import { PNG as PngJs } from 'pngjs';
import { kindOf as kindOfTrees } from '../public/shade/trees-ui.js';
import { nodeBox, walk, hierarchyReader, pointsIn, toMerc, fromMerc, mercScale, flownOf } from '../public/shade/ept.js';
import { nad83Correction, nadBox, yearOf } from '../public/shade/datum.js';
import { rankClouds, leafSeason, nameYear, flightOf } from '../public/shade/find.js';
import { gridOver, gridForFrame, gridBox, rasterise, fillGaps, resample } from '../public/shade/grid.js';
import { alignToPhoto, dilate } from '../public/shade/align.js';
import { kindOf, mercUnits } from '../public/shade/view3d.js';
import { aboutLocal, ramp } from '../public/shade/sun-ui.js';
import { niceStep, bandsFor, rasterOf, smooth, valueAt, boxStats } from '../public/shade/readout.js';
import { msOf, fromPush, fromExport, perSecond, baroPerSecond, poseOf, posePerSecond, joinTrack, splitVisits, usable, sunOrShade, sunOrShadeAround, sunOffFace, sunGain, compassOffset, operatorShadow, score, unzipText, metersBetween } from '../public/shade/truth.js';
import { deflateRawSync, inflateRawSync } from 'node:zlib';
import { DatabaseSync } from 'node:sqlite';
import { readFileSync } from 'node:fs';
import { tracedOn, lineUpAt } from '../public/shade/traced.js';
import { findTrucks, truckEffect, flatStretches } from '../public/shade/truck.js';
import { sunAt, solarNoon, sunPath, clearSky, airMass, parMol } from '../public/shade/sun.js';
import { buildCanopy } from '../public/shade/canopy.js';
import { seasonalCanopy, muWithLeaves, leafCalendar, G_OMEGA, LAI_MAX, LEAF_FALL_LEAD_DAYS } from '../public/shade/seasonal.js';
import { transmittance, skyView, sunlitNow, dayLight, samplePoints, groundAt, beamShare } from '../public/shade/rays.js';
import { dayIndex, typicalYear, growthPotential, growingSeason, dliOn, dayLabel, nwsDailyMeans, observedDays, yearAsItIs, periodDays, SEASON_GP, soilDormancyDay, trailingMean, SOIL_DORMANT_C } from '../public/shade/climate.js';
import { climateAt, climateNow } from '../worker/src/shade.js';
import { movedCorners } from '../public/lib/align.js';
import { frameCorners } from '../public/lib/mercator.js';
import { footprintEntry, covers, lidarAt, handleShade, isShadePath } from '../worker/src/shade.js';
import { metresPerPixel } from '../public/lib/mercator.js';
import { nearestOnLot, pullBack, zoomFloor, outerRings } from '../public/shade/leash.js';
import { cellsUnder, squareRing, Erased, rayHit, brushTargets } from '../public/shade/erase.js';
import { groundSurface, inpaint, groundOf } from '../public/shade/ground.js';
import { climateZone, rankGrasses, grassBands, plantingWindow, SPECIES, shareWords } from '../public/shade/grass.js';

let failures = 0;
const check = (name, ok, detail = '') => {
  if (!ok) failures++;
  console.log(`${ok ? 'PASS' : 'FAIL'}  ${name}${detail ? `\n      ${detail}` : ''}`);
};
const near = (a, b, tol) => Math.abs(a - b) <= tol;

/* ------------------------------------------------------------- LAS */

/** A LAS file in memory: a 375-byte 1.4 header and the given records. */
function lasFile(format, recordLength, points, { scale = 0.01, offset = [100, 200, 10], gpsAdjusted = false } = {}) {
  const head = 375;
  const buf = new ArrayBuffer(head + recordLength * points.length);
  const v = new DataView(buf);
  'LASF'.split('').forEach((c, i) => v.setUint8(i, c.charCodeAt(0)));
  v.setUint16(6, gpsAdjusted ? 1 : 0, true); // global encoding bit 0: adjusted standard GPS time
  v.setUint8(24, 1); v.setUint8(25, 4);
  v.setUint32(96, head, true);
  v.setUint8(104, format | 0x80);
  v.setUint16(105, recordLength, true);
  v.setUint32(107, 0, true);
  v.setBigUint64(247, BigInt(points.length), true);
  [scale, scale, scale].forEach((s, i) => v.setFloat64(131 + 8 * i, s, true));
  offset.forEach((o, i) => v.setFloat64(155 + 8 * i, o, true));
  points.forEach((p, i) => {
    const at = head + i * recordLength;
    v.setInt32(at, Math.round((p.x - offset[0]) / scale), true);
    v.setInt32(at + 4, Math.round((p.y - offset[1]) / scale), true);
    v.setInt32(at + 8, Math.round((p.z - offset[2]) / scale), true);
    v.setUint16(at + 12, p.i, true);
    if (p.t != null && format !== 0 && format !== 2) v.setFloat64(at + (format >= 6 ? 22 : 20), p.t, true); // adjusted standard GPS seconds
    if (format >= 6) {
      v.setUint8(at + 14, p.ret | (p.nret << 4));
      v.setUint8(at + 16, p.cls);
    } else {
      v.setUint8(at + 14, p.ret | (p.nret << 3));
      v.setUint8(at + 15, p.cls);
    }
  });
  return buf;
}

{
  const pts = [{ x: 101.5, y: 203.25, z: 12.5, i: 900, ret: 1, nret: 3, cls: 1 }, { x: 99, y: 199, z: 9, i: 40, ret: 3, nret: 3, cls: 2 }];
  for (const [format, L] of [[1, 28], [6, 30]]) {
    const buf = lasFile(format, L, pts);
    const h = lasHeader(buf);
    const cols = makeColumns(2);
    const dv = new DataView(buf, h.pointOffset);
    readRecord(dv, 0, h.format, h, cols, 0);
    readRecord(dv, L, h.format, h, cols, 1);
    check(`LAS format ${format}: header (1.4 count, scale, offset, compression bit masked)`,
      h.count === 2 && h.format === format && h.recordLength === L && h.offset[2] === 10);
    check(`LAS format ${format}: position, intensity, return of how many, class`,
      near(cols.x[0], 101.5, 1e-9) && near(cols.y[0], 203.25, 1e-9) && near(cols.z[0], 12.5, 1e-6)
      && cols.intensity[0] === 900 && cols.ret[0] === 1 && cols.nret[0] === 3 && cols.cls[0] === 1
      && cols.ret[1] === 3 && cols.cls[1] === 2, JSON.stringify([cols.x[0], cols.ret[1], cols.cls[1]]));
  }
}

/* ------------------------------------------------------------- EPT */

{
  const b = [0, 0, 0, 100, 100, 100];
  check('a node box halves per depth', JSON.stringify(nodeBox(b, '1-1-0-0')) === JSON.stringify([50, 0, 100, 50]));
  const [lng, lat] = fromMerc(toMerc([-85.86, 42.87]));
  check('3857 there and back', near(lng, -85.86, 1e-9) && near(lat, 42.87, 1e-9));
  check('a web-mercator meter is cos(lat) of a real one', near(mercScale(60), 0.5, 1e-12));

  /* A hierarchy whose depth-2 subtree lives in its own file (Entwine's -1). */
  const files = {
    '0-0-0-0': { '0-0-0-0': 10, '1-0-0-0': 5, '1-1-1-0': 5, '2-0-0-0': -1 },
    '2-0-0-0': { '2-0-0-0': 7, '3-0-0-0': 3 },
  };
  const asked = [];
  const read = hierarchyReader('B', async (url) => { const k = url.match(/([\d-]+)\.json$/)[1]; asked.push(k); return files[k] || null; });
  const got = await walk(b, [1, 1, 10, 10], read);
  const keys = got.map((n) => n.key).sort();
  check('walk: every node with points touching the box, subtree file followed',
    JSON.stringify(keys) === JSON.stringify(['0-0-0-0', '1-0-0-0', '2-0-0-0', '3-0-0-0']), JSON.stringify(keys));
  check('walk: a missing node is not fetched as a file', asked.length === 2, JSON.stringify(asked));

  /* pointsIn with fake I/O: two nodes, crop to the box. */
  const ept = { bounds: b, srs: { horizontal: '3857' } };
  const nodes = { '0-0-0-0': lasFile(6, 30, [{ x: 5, y: 5, z: 1, i: 1, ret: 1, nret: 1, cls: 2 }, { x: 80, y: 80, z: 1, i: 1, ret: 1, nret: 1, cls: 2 }], { offset: [0, 0, 0] }),
    '1-0-0-0': lasFile(6, 30, [{ x: 6, y: 7, z: 2, i: 1, ret: 1, nret: 1, cls: 1 }], { offset: [0, 0, 0] }) };
  const io = {
    getJson: async (url) => (url.endsWith('ept.json') ? ept : url.endsWith('0-0-0-0.json') ? { '0-0-0-0': 2, '1-0-0-0': 1 } : null),
    getBytes: async (url) => nodes[url.match(/([\d-]+)\.laz$/)[1]],
    decompress: async (buf) => { const h = lasHeader(buf); return { header: h, points: new Uint8Array(buf, h.pointOffset) }; },
  };
  const { cols } = await pointsIn('X/ept.json', [0, 0, 10, 10], io);
  check('pointsIn: points from every node, cropped to the box', cols.n === 2, `n=${cols.n}`);
  let threw = false;
  try { await pointsIn('X/ept.json', [0, 0, 1, 1], { ...io, getJson: async () => ({ ...ept, srs: { horizontal: '26916' } }) }); } catch { threw = true; }
  check('pointsIn refuses a cloud that is not EPSG:3857', threw);
}

/* ------------------------------------------------------------ datum */

{
  /* The predictions written into datum.js's header, which matched the
     measured offsets on four lots (2026-10-10); the points are rounded to
     about a kilometer, which moves the correction under a centimeter. */
  const cases = [[42.86, -87.96, 2017.5, -0.85, 0.90], [41.93, -70.62, 2021.5, -0.44, 1.14],
    [40.61, -75.52, 2019.5, -0.54, 1.04], [42.87, -85.86, 2016.5, -0.78, 0.93]];
  for (const [lat, lng, ep, e, n] of cases) {
    const c = nad83Correction(lat, lng, ep);
    check(`NAD83 -> WGS84 at ${lat}, ${lng}: ${e} E ${n} N`, near(c.east, e, 0.01) && near(c.north, n, 0.01), JSON.stringify(c));
  }
  const west = nad83Correction(37.8, -122.3, 2018), east = nad83Correction(37.8, -122.3, 2008);
  check('the correction is 1-2 m on the West Coast too, and plate motion moves it a few cm a year',
    Math.hypot(west.east, west.north) > 0.8 && Math.hypot(west.east, west.north) < 2.2
    && near(Math.hypot(west.east - east.east, west.north - east.north), 0.2, 0.15), JSON.stringify([west, east]));
}

/* ------------------------------------------------------------- find */

{
  const d = (s) => Date.parse(`${s}T00:00:00Z`);
  const box = (name, b, extra = {}) => ({ name, count: 1e9, km2: 100, bbox: b, ...extra });
  const index = { projects: [
    box('NV_USFSR4_2_D23', [-115, 39, -110, 42]),
    box('UT_StatewideNCentral_4_2020', [-112.5, 40, -111, 41.5]),
    box('USGS_LPC_UT_Wasatch_L4_2013_LAS_2016', [-112.2, 40, -111.5, 41]),
  ] };
  const wesm = { features: [
    { attributes: { workunit: 'UT_SALTLAKE_1X4M_2006', project: 'UT_SALTLAKE_1X4M_2006_Legacy_Data', ql: 'Other', collect_start: d('2006-04-01'), collect_end: d('2007-05-15') } },
    { attributes: { workunit: 'UT_Wasatch_L4_2013', project: 'Wasatch_Fault_UT_LiDAR', ql: 'QL 1', collect_start: d('2013-09-01'), collect_end: d('2014-03-22') } },
    { attributes: { workunit: 'UT_2023_SaltLakeCo_1_C24', project: 'UT_2023SaltLakeCo_C24', ql: 'QL 1', collect_start: d('2023-10-01'), collect_end: d('2023-11-05') } },
  ] };
  const { clouds, notOnAws } = rankClouds(index, wesm, -111.86, 40.57);
  check('a cloud USGS confirms by name comes first, with its flight epoch',
    clouds[0].name === 'USGS_LPC_UT_Wasatch_L4_2013_LAS_2016' && clouds[0].confirmed && near(clouds[0].epoch, 2013.9, 0.15), JSON.stringify(clouds[0]));
  check('box-only clouds follow, unconfirmed (the Nevada survey cannot win on its box)',
    clouds.slice(1).every((c) => !c.confirmed) && clouds.length === 3);
  check('a newer flight with no public octree is reported, legacy data is not',
    notOnAws.length === 1 && notOnAws[0].workunit === 'UT_2023_SaltLakeCo_1_C24', JSON.stringify(notOnAws.map((u) => u.workunit)));
  check('season from the flight dates', leafSeason(d('2013-11-01'), d('2014-03-22')) === 'off');
  check('years from names, including the new letter-and-year suffix', nameYear('USGS_LPC_MI_31Co_Kent_2016_LAS_2019') === 2016 && nameYear('RI_Statewide_1_D22') === 2022);

  /* The Worker's side: outlines, holes, and the whole answer with fake fetches. */
  const square = (x0, y0, x1, y1) => [[x0, y0], [x1, y0], [x1, y1], [x0, y1], [x0, y0]];
  const fp = footprintEntry({ properties: { name: 'X_2019', url: 'https://s3-us-west-2.amazonaws.com/usgs-lidar-public/X_2019/ept.json', count: 1000 },
    geometry: { type: 'MultiPolygon', coordinates: [[square(-1, 0, 1, 1), square(-0.5, 0.25, 0.5, 0.75)]] } });
  check('footprint entry: box, outline, area, no URL when it is the usual one',
    fp && !fp.url && fp.bbox.join() === '-1,0,1,1' && fp.km2 > 15000 && fp.km2 < 20000, JSON.stringify({ ...fp, polys: undefined }));
  check('a point in the outline is covered, one in its hole is not, one outside the box is not',
    covers(fp, 0.9, 0.9) && !covers(fp, 0, 0.5) && !covers(fp, 2, 0.5));
  const L = (name, ring) => ({ type: 'Feature', properties: { name, count: 1e9 }, geometry: { type: 'Polygon', coordinates: [ring] } });
  const fakeFetch = async (url) => ({
    ok: true,
    json: async () => (String(url).includes('resources.geojson')
      ? { features: [L('NV_USFSR4_2_D23', [[-115, 39], [-110, 39], [-114.9, 42], [-115, 42], [-115, 39]]),
        L('USGS_LPC_UT_Wasatch_L4_2013_LAS_2016', square(-112.2, 40, -111.5, 41))] }
      : wesm),
  });
  const at = await lidarAt(-111.86, 40.57, { fetchImpl: fakeFetch });
  check('the Worker drops a cloud whose BOX covers the point but whose OUTLINE does not',
    at.clouds.length === 1 && at.clouds[0].name === 'USGS_LPC_UT_Wasatch_L4_2013_LAS_2016' && at.clouds[0].confirmed && at.wesm,
    JSON.stringify(at.clouds.map((c) => c.name)));
  const json = (data, status) => ({ data, status });
  check('the route: /api/shade/ is ours, a bad point is a 400',
    isShadePath('/api/shade/lidar') && !isShadePath('/api/shader')
    && (await handleShade({ method: 'GET' }, new URL('https://x/api/shade/lidar?lng=abc'), {}, '', null, json)).status === 400);
}

/* ------------------------------------------------------------- grid */

{
  const frame = { lng: -85.86, lat: 42.87, zoom: 19, size: 640, height: 480 };
  const g = gridForFrame(frame, 64, 48);
  const [x0, , x1] = gridBox(g);
  const want = metresPerPixel(frame, 640) * 640;
  check('a frame grid spans exactly what the photo spans', near((x1 - x0) * mercScale(frame.lat), want, 1e-6), `${(x1 - x0) * mercScale(frame.lat)} vs ${want}`);

  const gg = gridOver([0, 0, 10, 10], 1, 0);
  const cols = makeColumns(4);
  [[0.5, 9.5, 5, 2, 1, 1, 100], [0.6, 9.4, 3, 2, 1, 1, 300], [0.5, 9.5, 12, 1, 1, 3, 50], [5.5, 5.5, 4, 7, 1, 1, 9]]
    .forEach(([x, y, z, c, r, nr, i], k) => { cols.x[k] = x; cols.y[k] = y; cols.z[k] = z; cols.cls[k] = c; cols.ret[k] = r; cols.nret[k] = nr; cols.intensity[k] = i; });
  const ras = rasterise(cols, gg);
  check('rasterise: top-left cell holds the ground minimum, the surface maximum, mean ground intensity',
    ras.n[0] === 3 && ras.zGround[0] === 3 && ras.zTop[0] === 12 && ras.iGround[0] === 200 && ras.nFirstOfMany[0] === 1);
  check('rasterise: noise (class 7) is ignored', ras.n[4 * 10 + 5] === 0);
  check('rasterise: a shift moves points between cells', rasterise(cols, gg, { shift: [1, 0] }).n[1] === 3);
  const filled = fillGaps(Float32Array.from([1, NaN, 3, NaN, NaN, NaN, 7, NaN, 9]), 3, 3, 1);
  check('fillGaps fills from neighbors', Number.isFinite(filled[4]) && Number.isFinite(filled[1]));
  check('resample keeps a constant constant', resample(new Float32Array(16).fill(5), 4, 4, 9, 9).every((v) => near(v, 5, 1e-6)));
  const m = new Uint8Array(25); m[12] = 1;
  check('dilate grows a cell into a cross', dilate(m, 5, 5, 1).reduce((a, b) => a + b, 0) === 5);
}

/* ------------------------------------------------------------ align */

{
  /* A made-up neighborhood: roads, drives and paths as bright bands on
     grass, curving and straight in every quarter, and two "houses" with no
     ground under them. The photo is that scene; the lidar is the same scene
     sampled at 4 points a square meter, offset by a known amount. Lining up
     must recover the offset and say it is sure. */
  const frame = { lng: -85.86, lat: 42.87, zoom: 19, size: 640, height: 640 };
  const k = mercScale(frame.lat);
  const g = gridForFrame(frame, 1, 1);
  const [bx0, by0, bx1, by1] = gridBox(g);
  const W = (bx1 - bx0) * k; // real meters across
  const bright = (ex, ny) => { // real meters east / north of the frame's SW corner
    const d1 = Math.abs(Math.hypot(ex - 10, ny - 5) - 40); // a curving road
    const d2 = Math.abs(ny - 0.35 * ex - 45); // a straight one
    const d3 = Math.abs(ex - 55); // a drive
    const path = Math.abs(Math.hypot(ex - 25, ny - 55) - 9);
    const yard = ((Math.floor(ex / 7) + Math.floor(ny / 9)) % 3 === 0) ? 15 : 0;
    return (d1 < 3.5 || d2 < 2.5 || d3 < 1.5 ? 200 : path < 0.8 ? 170 : 90) + yard;
  };
  const house = (ex, ny) => (ex > 14 && ex < 26 && ny > 14 && ny < 24) || (ex > 44 && ex < 54 && ny > 40 && ny < 50);

  const P = 640;
  const data = new Uint8ClampedArray(P * P * 4);
  for (let y = 0; y < P; y++) for (let x = 0; x < P; x++) {
    const ex = ((x + 0.5) / P) * W, ny = W - ((y + 0.5) / P) * W;
    const v = house(ex, ny) ? 60 : bright(ex, ny);
    const i = (y * P + x) * 4;
    data[i] = data[i + 1] = data[i + 2] = v; data[i + 3] = 255;
  }
  const photo = { data, width: P, height: P };

  const TRUE_E = 0.6, TRUE_N = -0.4; // the lidar sits this far off; the answer is the opposite
  /* mulberry32: a linear congruential step in plain JS numbers overflows the
     53-bit mantissa and lays the "random" points out in rows. */
  let seed = 7;
  const rnd = () => {
    seed = (seed + 0x6D2B79F5) | 0;
    let t = Math.imul(seed ^ (seed >>> 15), 1 | seed);
    t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
  const n = Math.round(W * W * 4);
  const cols = makeColumns(n);
  let j = 0;
  for (let t = 0; t < n; t++) {
    const ex = rnd() * W, ny = rnd() * W;
    const onRoof = house(ex, ny);
    cols.x[j] = bx0 + (ex + TRUE_E) / k; cols.y[j] = by0 + (ny + TRUE_N) / k;
    cols.z[j] = onRoof ? 108 : 100 + rnd() * 0.05;
    cols.cls[j] = onRoof ? 6 : 2; cols.ret[j] = 1; cols.nret[j] = 1;
    cols.intensity[j] = Math.max(0, Math.round(3 * bright(ex, ny) + (rnd() - 0.5) * 120));
    j++;
  }
  const a = alignToPhoto(cols, frame, photo);
  check('lining up recovers a known offset to 10 cm', a.east !== null && near(a.east, -TRUE_E, 0.1) && near(a.north, -TRUE_N, 0.1),
    `east ${a.east?.toFixed(3)} north ${a.north?.toFixed(3)} (${a.why})`);
  check('... and says it is sure', a.confident && a.shift && a.errorM < 0.2, a.why);

  const b = alignToPhoto(cols, frame, photo, { pre: [-TRUE_E / k, -TRUE_N / k] });
  check('with the offset applied first, almost nothing is left over', near(b.east, 0, 0.1) && near(b.north, 0, 0.1),
    `east ${b.east?.toFixed(3)} north ${b.north?.toFixed(3)}`);

  const flat = { data: new Uint8ClampedArray(P * P * 4).fill(128), width: P, height: P };
  const c = alignToPhoto(cols, frame, flat);
  check('a photo with nothing in it is "not measured", never a guess', !c.confident && c.shift === null, c.why);
}

/* ----------------------------------------------------------- traced */

{
  const frame = { lng: -87.96, lat: 42.86, zoom: 19.5, size: 900, height: 700 };
  const county = { provider: 'county', countySvc: 4123, countyAlign: { east: 0.4, north: 0.11, scale: 1.004, source: 'auto' }, frame, lng: -87.95, lat: 42.86 };
  const t = tracedOn(county);
  check('a map saved on a county photo is matched to that photo, with its saved line-up',
    t.provider === 'county' && t.svc === 4123 && t.align.east === 0.4 && t.about[0] === frame.lng);
  check('saved without a line-up (unsure): the county photo where the county put it',
    tracedOn({ ...county, countyAlign: null }).align === null && tracedOn({ ...county, countyAlign: null }).provider === 'county');
  check('Mapbox, NAIP and old saves without a service are on Mapbox\'s ground',
    tracedOn({ provider: 'mapbox' }).provider === 'mapbox' && tracedOn({ provider: 'naip' }).provider === 'mapbox'
    && tracedOn({ provider: 'county' }).provider === 'mapbox' && tracedOn(null).provider === 'mapbox');

  /* lineUpAt must move a point exactly as the editor's movedCorners moves
     the photo's corners (scale about the saved frame's center). */
  const corners = frameCorners(frame);
  const moved = movedCorners(corners, 0.4, 0.11, 1.004, [frame.lng, frame.lat]);
  let worst = 0;
  corners.forEach((c, i) => {
    const m = lineUpAt(t, c);
    const [x0, y0] = toMerc(c), [x1, y1] = toMerc(moved[i]);
    const kk = mercScale(c[1]);
    worst = Math.max(worst, Math.hypot((x1 - x0) * kk - m.east, (y1 - y0) * kk - m.north));
  });
  check('lineUpAt agrees with the editor\'s movedCorners at every corner, to a millimeter', worst < 0.001, `worst ${worst.toFixed(5)} m`);
  check('at the saved frame center the line-up is just its shift', near(lineUpAt(t, [frame.lng, frame.lat]).east, 0.4, 1e-9));
}

/* -------------------------------------------------------------- sun */

{
  const lat = 42.87, lng = -85.86;
  const at = (y, m, d) => sunAt(lat, lng, solarNoon(lng, Date.UTC(y, m, d, 17)));
  const eq = at(2026, 2, 20), su = at(2026, 5, 21), wi = at(2026, 11, 21);
  check('noon sun at 42.87 N: 90 - lat at the equinox, +/- 23.44 at the solstices (refraction included)',
    near(eq.elevation, 90 - lat, 0.15) && near(su.elevation, 90 - lat + 23.44, 0.1) && near(wi.elevation, 90 - lat - 23.44, 0.15)
    && near(eq.azimuth, 180, 0.2), `${eq.elevation.toFixed(2)} ${su.elevation.toFixed(2)} ${wi.elevation.toFixed(2)}`);
  const hours = (m, d) => sunPath(lat, lng, Date.UTC(2026, m, d, 17), 2).length * 2 / 60;
  check('daylight: ~12.1 h at the equinox, ~15.3 h midsummer, ~9.0 h midwinter',
    near(hours(2, 20), 12.1, 0.15) && near(hours(5, 21), 15.3, 0.15) && near(hours(11, 21), 9.0, 0.15),
    `${hours(2, 20).toFixed(2)} ${hours(5, 21).toFixed(2)} ${hours(11, 21).toFixed(2)}`);
  const p = sunPath(lat, lng, Date.UTC(2026, 2, 20, 17), 10);
  check('equinox: the sun rises close to due east and sets close to due west',
    near(p[0].azimuth, 90, 3) && near(p.at(-1).azimuth, 270, 3), `${p[0].azimuth.toFixed(1)} ${p.at(-1).azimuth.toFixed(1)}`);
  check('air mass is 1 overhead and about 2 at 30 degrees', near(airMass(90), 1, 0.01) && near(airMass(30), 2, 0.02));
  const mj = (m, d, hM) => sunPath(lat, lng, Date.UTC(2026, m, d, 17), 10).reduce((t, q) => t + clearSky(q.elevation, hM, q.R).ghi * 600, 0) / 1e6;
  check('clear-sky day at 42.87 N: ~30 MJ/m2 midsummer (~60 mol/m2 DLI), ~7-8 midwinter',
    near(mj(5, 21, 200), 30.5, 2) && near(mj(11, 21, 200), 7.5, 1.2) && near(parMol(1e6 / 86400, 86400), 2.04, 1e-9),
    `${mj(5, 21, 200).toFixed(1)} ${mj(11, 21, 200).toFixed(1)}`);
  check('higher ground gets more: 2,000 m up is 10-20% brighter than sea level on a clear day',
    mj(5, 21, 2000) / mj(5, 21, 0) > 1.1 && mj(5, 21, 2000) / mj(5, 21, 0) < 1.2);
}

check('about-local time: Milwaukee in October is UTC-5 (daylight time), in December UTC-6',
  aboutLocal(Date.UTC(2026, 9, 11, 12, 3), -87.95) === '7:03 am' && aboutLocal(Date.UTC(2026, 11, 21, 22, 15), -87.95) === '4:15 pm',
  `${aboutLocal(Date.UTC(2026, 9, 11, 12, 3), -87.95)} ${aboutLocal(Date.UTC(2026, 11, 21, 22, 15), -87.95)}`);
check('the color ramp runs dark to bright and clamps', ramp(-1).join() === '0,0,4' && ramp(2).join() === '252,255,164');
{
  const lum = ([r, g, b]) => 0.2126 * r + 0.7152 * g + 0.0722 * b;
  let up = true;
  for (let i = 1; i <= 20; i++) if (lum(ramp(i / 20)) <= lum(ramp((i - 1) / 20))) up = false;
  check('and gets brighter all the way, so shade reads darker than sun', up);
  check('round steps, at most seven bands: 51 DLI in 10s, 15.2 h in 2.5s, 0.8 in 0.2s',
    niceStep(51) === 10 && niceStep(15.2) === 2.5 && Math.abs(niceStep(0.8) - 0.2) < 1e-9, `${niceStep(51)} ${niceStep(15.2)} ${niceStep(0.8)}`);
  const b = bandsFor(51);
  check('bands run 0 to 60 in six, the ramp\'s ends at the ends, and a value finds its band',
    b.n === 6 && b.edges[6] === 60 && b.colors[0].join() === ramp(0).join() && b.colors[5].join() === ramp(1).join()
    && b.of(0) === 0 && b.of(9.99) === 0 && b.of(10) === 1 && b.of(59) === 5 && b.of(80) === 5 && b.of(-1) === 0);
  const hb = bandsFor(15.3, { step: 1 });
  check('hours of sun go by the hour: 16 bands to 16 h, the ramp from end to end',
    hb.n === 16 && hb.edges[16] === 16 && hb.of(2.99) === 2 && hb.of(3) === 3 && hb.colors[15].join() === ramp(1).join());
  /* 4 x 3 raster: a building (empty) in one corner. */
  const r = rasterOf([10, 20, 30, 40, 50, 60, 70, 80, 90, 100, 110], [0, 0, 0.5, 0, 1, 0, 1.5, 0, 0, 0.5, 0.5, 0.5, 1, 0.5, 1.5, 0.5, 0, 1, 0.5, 1, 1, 1], 4, 3);
  check('the answers land on their pixels, the rest empty', r[0] === 10 && r[3] === 40 && r[10] === 110 && Number.isNaN(r[11]));
  const sm = smooth(r, 4, 3, 1);
  check('smoothing averages over the neighbors that have a value, and the empty pixel stays empty',
    Math.abs(sm[0] - (10 + 20 + 50 + 60) / 4) < 1e-4 && Number.isNaN(sm[11]) && Math.abs(sm[10] - (60 + 70 + 80 + 100 + 110) / 5) < 1e-4, `${sm[0]} ${sm[10]}`);
  check('a pin on the empty pixel reads its nearest neighbor',
    valueAt(r, 4, 3, 3.5, 2.5) === 80 || valueAt(r, 4, 3, 3.5, 2.5) === 110, `${valueAt(r, 4, 3, 3.5, 2.5)}`);
  check('and one far outside reads nothing', Number.isNaN(valueAt(r, 4, 3, 10, 10)));
  const s = boxStats(r, 4, 3, [3.9, 2.9, 1, 1]);
  check('a box drawn either way round gives the lowest, highest and average of what is in it, skipping the empty pixel',
    s.n === 5 && s.min === 60 && s.max === 110 && Math.abs(s.mean - (60 + 70 + 80 + 100 + 110) / 5) < 1e-4, JSON.stringify(s));
  const t = boxStats(Float32Array.from([2, 2, 3, NaN]), 2, 2, [0, 0, 1, 1], { counts: true });
  check('and for the trees, the share of each kind', t.n === 3 && t.tally[2] === 2 && t.tally[3] === 1);
}

/* ---------------------------------------------------- canopy and rays */

{
  /* A long field-readings visit's box: 600 m square, 360,000 cells (the
     owner's "Maximum call stack size exceeded", 2026-10-14). */
  const lat = 43, k = mercScale(lat), grid = gridOver([0, 0, 600 / k, 600 / k], 1, lat);
  const cols = makeColumns(400);
  for (let i = 0; i < 400; i++) { cols.x[i] = ((i * 37) % 600) / k; cols.y[i] = ((i * 53) % 600) / k; cols.z[i] = 190 + (i % 7); cols.cls[i] = 2; cols.ret[i] = 1; cols.nret[i] = 1; }
  let ok = false, err = '';
  try { ok = buildCanopy(cols, grid).w === grid.w; } catch (e) { err = e.message; }
  check('the canopy builds over a 600 m box (360,000 cells) without overflowing the stack', ok, err);
}

{
  /* A 60 m square of flat lawn at 100 m with a 10 x 10 m, 10 m tall house
     in the middle and a round crown 5-10 m up, 4 m across in radius, that
     stops half the pulses (each stopped pulse returns once, from a random
     height in the crown). Pulses every 0.25 m. */
  const lat = 40, k = mercScale(lat);
  const box = [0, 0, 60 / k, 60 / k];
  const grid = gridOver(box, 1, lat);
  let seed = 3;
  const rnd = () => {
    seed = (seed + 0x6D2B79F5) | 0;
    let t = Math.imul(seed ^ (seed >>> 15), 1 | seed);
    t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
  const pts = [];
  const house = (e, n) => e >= 25 && e < 35 && n >= 25 && n < 35;
  const crown = (e, n) => Math.hypot(e - 45, n - 45) < 4;
  for (let e = 0.125; e < 60; e += 0.25) {
    for (let n = 0.125; n < 60; n += 0.25) {
      if (house(e, n)) pts.push([e, n, 110, 6]);
      else if (crown(e, n) && rnd() < 0.5) pts.push([e, n, 105 + rnd() * 5, 1]);
      else pts.push([e, n, 100, 2]);
    }
  }
  const cols = makeColumns(pts.length);
  pts.forEach(([e, n, z, c], i) => { cols.x[i] = e / k; cols.y[i] = n / k; cols.z[i] = z; cols.cls[i] = c; cols.ret[i] = 1; cols.nret[i] = 1; });
  const model = buildCanopy(cols, grid);
  /* A point at (east, north) meters, in grid cells (y runs south). */
  const P = (e, n) => [e, 60 - n];
  const T = (e, n, dir) => { const [gx, gy] = P(e, n); return transmittance(model, gx, gy, groundAt(model, gx, gy) + 0.1, dir); };
  const s45 = Math.SQRT1_2;
  const fromSouth = [0, -s45, s45]; // sun due south, 45 degrees up
  check('canopy: ground found flat at 100 m, model reaches the roof', near(groundAt(model, 10, 10), 100, 1e-3) && model.top >= 110 && model.top <= 112);
  check('a 10 m house throws a 10 m shadow with the sun 45 degrees up: 5 m north of it is dark, 15 m north is lit',
    T(30, 40, fromSouth) < 0.01 && T(30, 50, fromSouth) > 0.99, `${T(30, 40, fromSouth).toFixed(3)} ${T(30, 50, fromSouth).toFixed(3)}`);
  check('... and the sun behind the house from the north does not shade the south side',
    T(30, 20, [0, s45, s45]) < 0.01 && T(30, 20, fromSouth) > 0.99);
  const up = [0, 0, 1];
  /* Averaged over nine columns: one 1 m column holds only 16 pulses. */
  const mean = (f) => { let t = 0; for (let a = -1; a <= 1; a++) for (let b = -1; b <= 1; b++) t += f(a, b); return t / 9; };
  const vert = mean((a, b) => T(45 + a, 45 + b, up));
  check('a crown that stops half the pulses lets about half the overhead sun through', near(vert, 0.5, 0.08), vert.toFixed(3));
  /* Sun 30 degrees up in the south: the beam climbs the crown's 5 m depth over
     8.7 m, crossing ~10 m of crown -- twice the vertical path, so ~0.5^2. */
  const low = [0, -Math.cos(Math.PI / 6), 0.5];
  const slant = mean((a) => T(45 + a, 57.5, low));
  check('a beam crossing twice as much crown keeps about the square of it', slant < vert && near(slant, vert * vert, 0.1), `${slant.toFixed(3)} vs ${vert.toFixed(3)}^2`);
  check('the house is solid to the ground: a low sun does not shine under the roof',
    T(30, 37, [0, -Math.cos(10 * Math.PI / 180), Math.sin(10 * Math.PI / 180)]) < 0.01);
  const solid = buildCanopy(cols, grid, { opaqueCanopy: true });
  const vSolid = transmittance(solid, 45, 15, 100.1, up);
  check('"trees as solid" stops the overhead sun under the crown entirely', vSolid < 0.01, vSolid.toFixed(3));

  const xy = Float32Array.from([...P(10, 10), ...P(30, 36), ...P(45, 45)]);
  const svf = skyView(model, xy);
  /* A 10 m wall 1 m away hides most of its half of the sky (a long wall
     would leave (1 + cos 84 deg) / 2 = 0.55); a half-gap crown 5-10 m up and
     4 m across hides half of the sky within ~40 degrees of overhead (~0.8). */
  check('sky view: 1 in the open, ~0.55-0.7 hard by the house wall, ~0.8 under the crown',
    near(svf[0], 1, 0.02) && svf[1] > 0.5 && svf[1] < 0.72 && svf[2] > 0.7 && svf[2] < 0.9, Array.from(svf).map((v) => v.toFixed(2)).join(' '));
  const now = sunlitNow(model, xy, fromSouth);
  check('sunlit now: open lit, north of the house dark', now[0] > 0.99 && now[1] < 0.01);
  const path = sunPath(lat, -100, Date.UTC(2026, 5, 21, 18), 10);
  const day = dayLight(model, xy, path, { svf, heightM: 100 });
  check('a day in the open gets the open-sky DLI; beside the house and under the crown get less',
    near(day.dli[0], day.openDli, day.openDli * 0.02) && day.dli[1] < day.dli[0] && day.dli[2] < day.dli[0] * 0.8
    && day.sunHours[0] > 14.5, `${day.dli[0].toFixed(1)} / ${day.openDli.toFixed(1)}, ${day.dli[1].toFixed(1)}, ${day.dli[2].toFixed(1)}; sun h ${day.sunHours[0].toFixed(1)} ${day.sunHours[1].toFixed(1)}`);
  const bs = beamShare(model, xy, path, { heightM: 100 });
  check('beam share: 1 in the open, less north of the house and under the crown',
    near(bs[0], 1, 0.01) && bs[1] < 0.8 && bs[2] < 0.8, Array.from(bs).map((v) => v.toFixed(2)).join(' '));
  const mask = new Uint8Array(model.w * model.h); mask[0] = 1;
  check('sample points: sub x sub points per masked cell, at their centers', samplePoints(model, mask, 2).xy.length === 8 && samplePoints(model, mask, 2).xy[0] === 0.25);
}

/* --------------------------------------------------------- seasonal */

{
  /* A leaf-off flight over 60 m of flat lawn at 100 m: an evergreen-like
     crown (6 m across, 4-12 m up) where 60% of pulses stop in it, a bare
     deciduous crown (same size, 6-14 m up) where 8% do, each stopped pulse
     returning once from the crown and once more if it gets through (as
     the last return); a TANGLE (same size, 6-14 m up: vines or dead leaves
     on bare branches) that 30% of pulses stop in and nothing splits, so it
     keeps as many last returns up high as an evergreen but measures no
     denser than the bare crown; an OAK holding its dead leaves (12 m
     across, 6-14 m up, a dome) that stops pulses like the evergreen; a SPRUCE (8 m across in the middle, to 18 m up) that
     nothing gets through, every pulse splitting on it, whose skirt (out to
     7 m) splits every pulse in its needles, half of them then reaching the
     ground and half stopping under 4 m; a smaller one (6 m
     across) whose every pulse comes back once, off a cone; and a flat roof
     at 108 m. Pulses every 0.25 m. */
  const lat = 40, k = mercScale(lat);
  const grid = gridOver([0, 0, 60 / k, 60 / k], 1, lat);
  let seed = 11;
  const rnd = () => {
    seed = (seed + 0x6D2B79F5) | 0;
    let t = Math.imul(seed ^ (seed >>> 15), 1 | seed);
    t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
  let seed3 = 47; // the oak's own draws
  const rnd3 = () => {
    seed3 = (seed3 + 0x6D2B79F5) | 0;
    let t = Math.imul(seed3 ^ (seed3 >>> 15), 1 | seed3);
    t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
  let seed2 = 29; // the tangle's own draws, leaving rnd()'s to the others
  const rnd2 = () => {
    seed2 = (seed2 + 0x6D2B79F5) | 0;
    let t = Math.imul(seed2 ^ (seed2 >>> 15), 1 | seed2);
    t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
  const pts = [];
  const add = (e, n, z, c, ret, nret) => pts.push([e, n, z, c, ret, nret]);
  for (let e = 0.125; e < 60; e += 0.25) {
    for (let n = 0.125; n < 60; n += 0.25) {
      const ever = Math.hypot(e - 15, n - 15) < 6, bare = Math.hypot(e - 45, n - 15) < 6, tangle = Math.hypot(e - 15, n - 45) < 6, roof = e > 30 && e < 40 && n > 40 && n < 50;
      if (roof) { add(e, n, 108, 6, 1, 1); continue; }
      const r = Math.hypot(e - 50, n - 45);
      if (r < 4) { add(e, n, 118 - 2 * r, 1, 1, 2); add(e, n, 116 - 2 * r, 1, 2, 2); continue; }
      if (r < 7) { add(e, n, 118 - 2 * r, 1, 1, 3); add(e, n, 104.5, 1, 2, 3); add(e, n, (e + n) % 0.5 < 0.25 ? 101.5 : 100, (e + n) % 0.5 < 0.25 ? 1 : 2, 3, 3); continue; }
      const r2 = Math.hypot(e - 55, n - 56);
      if (r2 < 3) { add(e, n, 110 - 2.5 * r2, 1, 1, 1); continue; }
      const ro = Math.hypot(e - 30, n - 28);
      if (ro < 6 && rnd3() < 0.85) { add(e, n, 106 + rnd3() * (8 - 0.05 * ro * ro), 1, 1, 1); continue; }
      if (tangle && rnd2() < 0.3) { add(e, n, 106 + rnd2() * 8, 1, 1, 1); continue; }
      if (ever || bare) {
        const lo = ever ? 104 : 106, stop = ever ? 0.85 : 0.08;
        /* The evergreen is a cone: its top falls 1.2 m a meter from the tip. */
        const span = ever ? 8 - 1.2 * Math.hypot(e - 15, n - 15) : 8;
        if (rnd() < stop) { add(e, n, lo + rnd() * span, 1, 1, 1); continue; }
        if (rnd() < 0.5) { add(e, n, lo + rnd() * span, 1, 1, 2); add(e, n, 100, 2, 2, 2); continue; }
      }
      add(e, n, 100, 2, 1, 1);
    }
  }
  const cols = makeColumns(pts.length);
  pts.forEach(([e, n, z, c, r, nr], i) => { cols.x[i] = e / k; cols.y[i] = n / k; cols.z[i] = z; cols.cls[i] = c; cols.ret[i] = r; cols.nret[i] = nr; });
  const model = buildCanopy(cols, grid);
  const s = seasonalCanopy(cols, model);
  const T0 = (e, n) => transmittance(model, e, 60 - n, 100.1, [0, 0, 1]);
  const at = (e, n) => Math.floor(60 - n) * grid.w + Math.floor(e);
  check('seasons: a crown that stopped most pulses in winter reads evergreen, one that let them through deciduous, the roof a roof',
    s.kind[at(15, 15)] === 2 && s.kind[at(45, 15)] === 3 && s.kind[at(35, 45)] === 1 && s.kind[at(5, 50)] === 0,
    `${s.kind[at(15, 15)]} ${s.kind[at(45, 15)]} ${s.kind[at(35, 45)]}`);
  /* Over each crown's columns (one meter holds only 16 pulses): the share
     called evergreen, and the median overhead sun through it as measured. */
  const crown = (ce, cn) => {
    const ts = [];
    let ever = 0;
    for (let n = cn - 4.5; n <= cn + 4.5; n++) for (let e = ce - 4.5; e <= ce + 4.5; e++) {
      if (Math.hypot(e - ce, n - cn) > 4.5) continue;
      ts.push(T0(e, n));
      if (s.kind[at(e, n)] === 2) ever++;
    }
    ts.sort((a, b) => a - b);
    return { ever: ever / ts.length, through: ts[ts.length >> 1] };
  };
  const tangleC = crown(15, 45), everC = crown(15, 15), bareC = crown(45, 15);
  check('seasons: a tree nothing got through is solid like a roof but labelled evergreen, the roof still a roof',
    s.kind[at(50, 45)] === 2 && T0(50.5, 45.5) < 0.01 && s.kind[at(35, 45)] === 1, `${s.kind[at(50, 45)]}, through ${T0(50.5, 45.5).toFixed(3)}`);
  check('seasons: and its skirt, which the 4 m line alone would call bare, is the same tree',
    s.kind[at(56.5, 45)] === 2 && s.kind[at(43.5, 45)] === 2, `${s.kind[at(56.5, 45)]} ${s.kind[at(43.5, 45)]}`);
  check('seasons: so is a small one whose pulses all came back once, by its rough cone of a top',
    s.kind[at(55, 56)] === 2 && T0(55.5, 56.5) < 0.01, `${s.kind[at(55, 56)]}`);
  check('seasons: an oak holding its dead leaves, which stopped the laser like the evergreen, is a dome and not evergreen',
    s.kind[at(30, 28)] === 3 && s.kind[at(15, 15)] === 2 && s.counts.domed > 0, `${s.kind[at(30, 28)]} (domed ${s.counts.domed})`);
  check('seasons: a tangle that keeps returns up high but let most of the overhead sun through in winter is deciduous, unlike the evergreen; (was: a crown that keeps last returns up high but measured no denser than the bare one is not evergreen',
    tangleC.ever < 0.1 && everC.ever > 0.9 && tangleC.through > everC.through + 0.2,
    `evergreen share ${tangleC.ever.toFixed(2)} (the evergreen ${everC.ever.toFixed(2)}); through ${tangleC.through.toFixed(2)}, bare ${bareC.through.toFixed(2)}, evergreen ${everC.through.toFixed(2)}`);
  const T = (mu, e, n) => transmittance({ ...model, mu }, e, 60 - n, 100.1, [0, 0, 1]);
  const bareT = T(s.muOff, 45, 15), leafT = T(s.muOn, 45, 15);
  /* Bare: 8% of pulses stop in it and half the rest split, leaving half a
     pulse there each -- about 0.69 gets through. In leaf: the crown is ~7 m
     deep, so its leaf area index is capped at LAI_MAX and the sun straight
     down keeps exp(-G Omega LAI_MAX) ~ 0.105, times what the branches stop. */
  const full = Math.exp(-G_OMEGA * LAI_MAX);
  check(`seasons: the deciduous crown lets ~0.7 of the overhead sun through bare, ~${full.toFixed(2)} or a little less in leaf`,
    near(bareT, 0.69, 0.08) && leafT <= full * 1.05 && leafT > full * 0.6, `bare ${bareT.toFixed(2)}, in leaf ${leafT.toFixed(3)}`);
  check('seasons: a low sun crossing more of the crown in leaf keeps less than the overhead sun',
    transmittance({ ...model, mu: s.muOn }, 45, 60 - 22, 100.1, [0, -Math.cos(Math.PI / 4), Math.sin(Math.PI / 4)]) < leafT);
  check('seasons: the evergreen is as the laser measured it in every season (no leaves added)',
    near(T(s.muOff, 15, 15), T(s.muOn, 15, 15), 1e-6) && near(T(s.muOn, 15, 15), T(model.mu, 15, 15), 1e-6));
  check('seasons: in the leaf-off months every crown is as measured', s.muOff === model.mu);
  check('seasons: in leaf a crown keeps the edge the leaf-off laser found (the August NAIP shadows), and leaves its lawn open',
    T(s.muOn, 45 + 6.5, 15) > 0.99 && T(s.muOn, 45 + 5.5, 15) < 0.5, `${T(s.muOn, 45 + 6.5, 15).toFixed(2)} outside, ${T(s.muOn, 45 + 5.5, 15).toFixed(2)} at the edge`);
  check('seasons: half the leaves out sits between bare and full leaf',
    T(muWithLeaves(s, 0.5), 45, 15) < bareT && T(muWithLeaves(s, 0.5), 45, 15) > leafT && muWithLeaves(s, 0) === s.muOff && muWithLeaves(s, 1) === s.muOn);
  /* A bare tree over a winter shrub layer (honeysuckle, 1-3 m): half the
     pulses that get through its crown stop in the shrubs, not on the ground
     (on the owner's lot 18% of last returns did, 59% reached the ground).
     It is still deciduous (S36: a last return below 4 m got through). */
  const shrubbed = makeColumns(cols.n);
  for (const key of ['x', 'y', 'z', 'intensity', 'ret', 'nret', 'cls']) shrubbed[key].set(cols[key]);
  for (let i = 0; i < cols.n; i++) {
    const e = cols.x[i] * k, n = cols.y[i] * k;
    if (Math.hypot(e - 45, n - 15) < 6 && cols.cls[i] === 2 && i % 2) { shrubbed.z[i] = 101 + 2 * ((i * 7919) % 100) / 100; shrubbed.cls[i] = 1; }
  }
  const sh = seasonalCanopy(shrubbed, buildCanopy(shrubbed, grid));
  check('seasons: a bare tree over winter shrubs stays deciduous', sh.kind[at(45, 15)] === 3 && sh.kind[at(15, 15)] === 2, `${sh.kind[at(45, 15)]}`);
  const unclassified = seasonalCanopy(cols, model, { classify: false });
  check('seasons: without classification (a leaf-on flight) nothing is called evergreen',
    unclassified.kind[at(15, 15)] === 3 && unclassified.counts.evergreen === 0);
  check('seasons: on a leaf-on flight a building is still a building, and a crown nothing got through is a tree, not a building',
    unclassified.kind[at(35, 45)] === 1 && unclassified.kind[at(50, 45)] === 3 && kindOfTrees(unclassified, at(35, 45), false) === 'roof' && kindOfTrees(unclassified, at(50, 45), false) === 'other',
    `${unclassified.kind[at(35, 45)]} ${unclassified.kind[at(50, 45)]}`);
  /* PASSES (owner, 2026-10-29): the east half flown in leaf, the west half bare. */
  const dated = (east, west) => {
    const c = makeColumns(cols.n);
    for (const key of ['x', 'y', 'z', 'intensity', 'ret', 'nret', 'cls']) c[key].set(cols[key]);
    for (let i = 0; i < cols.n; i++) c.leaf[i] = cols.x[i] * k > 30 ? east : west;
    return c;
  };
  const half = dated(LEAF_ON, LEAF_OFF), hs = seasonalCanopy(half, buildCanopy(half, grid));
  const hT = (mu, e, n) => transmittance({ ...model, mu }, e, 60 - n, 100.1, [0, 0, 1]);
  check('seasons: a crown the laser saw in leaf takes no leaves (it already shows them); one it saw bare still does',
    hs.inLeaf[at(45, 15)] === 1 && near(hT(hs.muOn, 45, 15), hT(hs.muOff, 45, 15), 1e-9) && hT(hs.muOn, 45, 15) > 0.5
      && hs.inLeaf[at(15, 45)] === 0 && hT(hs.muOn, 15, 45) < hT(hs.muOff, 15, 45) - 0.05,
    `in leaf ${hT(hs.muOn, 45, 15).toFixed(2)} vs ${hT(hs.muOff, 45, 15).toFixed(2)}; bare tangle ${hT(hs.muOn, 15, 45).toFixed(2)} vs ${hT(hs.muOff, 15, 45).toFixed(2)}`);
  check('seasons: and is neither evergreen nor deciduous, but in leaf as flown; the bare half is sorted as before; the roof stays a roof',
    kindOfTrees(hs, at(45, 15), false) === 'other' && hs.kind[at(15, 15)] === 2 && hs.kind[at(35, 45)] === 1 && hs.inLeafColumns > 0,
    `${kindOfTrees(hs, at(45, 15), false)} ${hs.kind[at(15, 15)]}`);
  const allOn = dated(LEAF_ON, LEAF_ON), as = seasonalCanopy(allOn, buildCanopy(allOn, grid));
  let added = 0;
  for (let i = 0; i < as.muOn.length; i++) if (as.muOn[i] !== as.muOff[i]) added++;
  check('seasons: a lot flown wholly in leaf gets no leaves added anywhere', added === 0, `${added} cubes changed`);
  /* STRUCTURES (structures.js, the rule's one home; owner, 2026-11-03). */
  const so = structuresOf(cols, buildCanopy(cols, grid)); // a fresh model: seasonalCanopy trims the one it is given
  check('structures: the flat roof is a building by the flat-roof rule, the dense spruce a tree, the bare crown a tree, open lawn nothing',
    so.kind[at(35, 45)] === BUILDING && so.why[at(35, 45)] === 1 && so.kind[at(50, 45)] !== BUILDING && so.kind[at(50, 45)] !== NOTHING && so.kind[at(45, 15)] === TREE && so.kind[at(5, 50)] === NOTHING && so.counts.building > 0,
    `${so.kind[at(35, 45)]}/${so.why[at(35, 45)]} ${so.kind[at(50, 45)]} ${so.kind[at(45, 15)]} ${so.kind[at(5, 50)]}`);
  const sf = structuresFrom(cols, grid);
  let sameKinds = 0;
  for (let i = 0; i < sf.kind.length; i++) if (sf.kind[i] === so.kind[i]) sameKinds++;
  check('structures: from the points alone it builds the same model and gives the same answer', sameKinds === so.kind.length && sf.ground.length === so.kind.length);
  let agree = 0;
  for (let i = 0; i < so.kind.length; i++) if ((so.kind[i] === BUILDING) === (s.kind[i] === 1)) agree++;
  check('structures: the shade map\'s buildings are exactly its buildings', agree === so.kind.length, `${so.kind.length - agree} differ`);

  /* A typical year: -5 C in mid-January to 23 C in mid-July. */
  const tMean = Array.from({ length: 365 }, (_, d) => 9 - 14 * Math.cos(((d - 14) / 365) * 2 * Math.PI));
  const cal = leafCalendar(tMean);
  const greenUp = tMean.findIndex((t, d) => d > 14 && t >= 14.5), c10down = tMean.findIndex((t, d) => d > 196 && t < 10);
  check(`leaf calendar: half the shade 12 days after the typical mean passes 14.5 C (green-up), half gone ${LEAF_FALL_LEAD_DAYS} days before it drops below 10 C (lawn trees, finding 23; forests fitted 14)`,
    cal.halfOut === greenUp + 12 && cal.fall === c10down - LEAF_FALL_LEAD_DAYS && near(cal.share(cal.halfOut), 0.5, 0.03), `${dayLabel(cal.halfOut)} / ${dayLabel(cal.fall)}`);
  check('leaf calendar: bare in winter, five weeks to full leaf, full in July, half gone at the fall date, bare two weeks after',
    cal.share(10) === 0 && near(cal.share(cal.out + 7), 7 / 35, 1e-9) && cal.share(196) === 1
    && near(cal.share(cal.fall), 0.5, 0.04) && cal.share(cal.fall + 15) === 0, `${cal.share(cal.fall).toFixed(2)}`);
  /* A cool summer (warmest 15 C): green-up 7.5 C under it, not at 14.5. */
  const coolT = Array.from({ length: 365 }, (_, d) => 5 - 10 * Math.cos(((d - 14) / 365) * 2 * Math.PI));
  const cool = leafCalendar(coolT);
  check('leaf calendar: a cool summer greens 7.5 C under its warmest', cool.halfOut === coolT.findIndex((t, d) => d > 14 && t >= 7.5) + 12, `${dayLabel(cool.halfOut)}`);
  /* A short season (10 C passed for under three months) keeps its leaves for a while. */
  const short = leafCalendar(Array.from({ length: 365 }, (_, d) => 2 - 10 * Math.cos(((d - 14) / 365) * 2 * Math.PI)));
  check('leaf calendar: a short summer still gets full leaf', !short.always && !short.never && short.share(short.out + 36) === 1, `${dayLabel(short.out)} ${dayLabel(short.fall)}`);
  check('leaf calendar: always warm means always in leaf; never warm, never',
    leafCalendar(new Array(365).fill(20)).share(0) === 1 && leafCalendar(new Array(365).fill(0)).share(180) === 0);
}

/* ---------------------------------------------------------- climate */

{
  check('day of year: 1 Jan is 0, 31 Dec is 364 in any year, 29 Feb folds onto 28 Feb',
    dayIndex('20250101') === 0 && dayIndex('20251231') === 364 && dayIndex('20241231') === 364
    && dayIndex('20240229') === dayIndex('20240228') && dayIndex('20240301') === dayIndex('20250301'));
  /* Two made-up years: sunlight 10 + 10 sin(season), half of it diffuse,
     temperature -5 to 25 C, one fill value to ignore. */
  const days = {}, diff = {}, temp = {};
  for (const y of [2023, 2024]) {
    for (let t = Date.UTC(y, 0, 1); t < Date.UTC(y + 1, 0, 1); t += 86400000) {
      const d = new Date(t), key = `${y}${String(d.getUTCMonth() + 1).padStart(2, '0')}${String(d.getUTCDate()).padStart(2, '0')}`;
      const k = dayIndex(key), phase = Math.sin(((k - 80) / 365) * 2 * Math.PI);
      days[key] = 10 + 10 * phase; diff[key] = days[key] / 2; temp[key] = 10 + 15 * phase;
    }
  }
  days['20230615'] = -999;
  const ty = typicalYear({ header: { fill_value: -999 }, properties: { parameter: { ALLSKY_SFC_SW_DWN: days, ALLSKY_SFC_SW_DIFF: diff, T2M: temp } } });
  check('typical year: 365 days, the season\'s shape kept, fills ignored, diffuse share 0.5',
    ty.ghi.length === 365 && near(ty.ghi[171], 20, 0.2) && near(ty.ghi[354], 0.3, 0.5) && near(ty.diffuse[100], 0.5, 1e-6) && ty.years === 2,
    `${ty.ghi[171].toFixed(2)} ${ty.ghi[354].toFixed(2)}`);
  check('growth potential: 1 at the optimum, ~0.5 a little over one spread away, warm grass prefers 31 C',
    near(growthPotential(20, 'cool'), 1, 1e-9) && near(growthPotential(20 + 5.5 * 1.1774, 'cool'), 0.5, 0.01) && growthPotential(31, 'warm') > growthPotential(31, 'cool'));
  const s1 = growingSeason(ty.tMean, 'cool');
  /* 10 + 15 sin(...) reaches 10.1 C (GP 0.2, cool) about a day after day 80
     and leaves it about a day before day 262: days ~81 to ~261. */
  check('season: one run from ~day 81 to ~day 261 for cool-season grass in this made-up climate',
    near(s1.start, 81, 2) && near(s1.end, 261, 2) && s1.mainRun === s1.days.length, `${dayLabel(s1.start)} to ${dayLabel(s1.end)}`);
  const warmAll = growingSeason(new Array(365).fill(30), 'warm');
  const wrap = growingSeason(Array.from({ length: 365 }, (_, k) => (k < 60 || k > 300 ? 30 : 5)), 'warm');
  check('season: all year where it is always warm; a winter season wraps round New Year',
    warmAll.allYear && wrap.start > 300 && wrap.end < 60 && wrap.mainRun === wrap.days.length);
  /* Winter dormancy on the soil: a made-up soil year lagging the air by 20 days, its 5-day mean falling under 7 C about day 270. */
  const soil = Array.from({ length: 365 }, (_, k) => 10 + 12 * Math.sin(((k - 100) / 365) * 2 * Math.PI));
  const dormant = soilDormancyDay(soil, 'cool');
  const s2 = growingSeason(ty.tMean, 'cool', SEASON_GP, soil);
  check('dormancy: the first day after the summer peak whose 5-day mean soil temperature is under the cool-season point; the season ends the day before it and its days run from the GP start to that day',
    SOIL_DORMANT_C.cool === 7 && dormant !== null && near(dormant, 100 + 182.5 + 365 * Math.asin(0.25) / (2 * Math.PI) + 2, 3) && s2.soilEnd && s2.end === (dormant + 364) % 365 && s2.start === s1.start && s2.days.length === s2.mainRun && s2.days[0] === s2.start && s2.days.at(-1) === s2.end, `dormant ${dormant}, season ${dayLabel(s2.start)} to ${dayLabel(s2.end)}`);
  check('dormancy: warm-season grass goes dormant sooner (13 C); soil that never cools leaves the GP end; no soil, no change',
    soilDormancyDay(soil, 'warm') < dormant && soilDormancyDay(new Array(365).fill(20), 'cool') === null && !growingSeason(ty.tMean, 'cool', SEASON_GP, new Array(365).fill(20)).soilEnd && !growingSeason(ty.tMean, 'cool', SEASON_GP, null).soilEnd && near(trailingMean(soil)[200], soil[198], 0.3), '');
  const tySoil = typicalYear({ header: { fill_value: -999 }, properties: { parameter: { ALLSKY_SFC_SW_DWN: days, ALLSKY_SFC_SW_DIFF: diff, T2M: temp, TSOIL1: Object.fromEntries(Object.keys(temp).map((d) => [d, temp[d] - 1])) } } });
  check('typical year: the top soil layer folded like the air, null when POWER sent none', ty.tSoil === null && tySoil.tSoil.length === 365 && near(tySoil.tSoil[171], tySoil.tMean[171] - 1, 1e-6), '');
  check('a patch\'s light: open ground gets 2.04 mol per MJ; full shade under open sky keeps only its diffuse share',
    near(dliOn(20, 0.4, 1, 1), 40.8, 1e-9) && near(dliOn(20, 0.4, 0, 1), 2.04 * 8, 1e-9) && near(dliOn(20, 0.4, 0, 0.5), 2.04 * 4, 1e-9));
  const calls = [];
  const soilTyp = Object.fromEntries(Object.keys(temp).map((d) => [d, temp[d] - 1]));
  const fake = async (url) => { calls.push(String(url)); return { ok: true, json: async () => ({ header: { fill_value: -999 }, properties: { parameter: { ALLSKY_SFC_SW_DWN: days, ALLSKY_SFC_SW_DIFF: diff, T2M: temp, TSOIL1: soilTyp } } }) }; };
  const cl = await climateAt(-87.96, 42.86, { fetchImpl: fake, now: new Date(Date.UTC(2026, 9, 11)) });
  const power = calls.filter((u) => u.includes('power.larc.nasa.gov'));
  check('climate route: the last ten whole years from NASA POWER, the AG community, a 0.05 degree cell, 365 days back; outside IEMRE the soil is NASA\'s',
    power.length === 1 && power[0].includes('start=20160101') && cl.tSoilSource === 'nasa' && calls.filter((u) => u.includes('/iemre/multiday/')).length === 10 && calls[0].includes('end=20251231') && calls[0].includes('community=AG')
    && cl.lat === 42.85 && cl.lng === -87.95 && cl.ghi.length === 365 && cl.tMean.length === 365 && cl.tSoil?.length === 365 && power[0].includes('TSOIL1'), power[0]);
  /* Inside IEMRE's map its ten years are the soil (dormancy), here a steady 9 C. */
  const withIem = async (url) => {
    const u = String(url);
    const m = /multiday\/(\d{4}-\d{2}-\d{2})\/(\d{4}-\d{2}-\d{2})/.exec(u);
    if (!m) return fake(url);
    const data = [];
    for (let t = Date.parse(m[1]); t <= Date.parse(m[2]); t += 86400000) data.push({ date: new Date(t).toISOString().slice(0, 10), soil4t_high_f: 53.6, soil4t_low_f: 42.8 });
    return new Response(JSON.stringify({ iemre_domain: 'conus', data }), { status: 200 });
  };
  const ci = await climateAt(-87.96, 42.86, { fetchImpl: withIem, now: new Date(Date.UTC(2026, 9, 11)) });
  check('climate route: inside IEMRE the dormancy soil is its ten-year typical year, said so (tSoilSource)', ci.tSoilSource === 'iemre' && ci.tSoil.length === 365 && ci.tSoil.every((c) => c === 9) && ci.tMean.length === 365, JSON.stringify(ci.tSoil?.slice(0, 3)));
  /* This year's weather (worker weatherNow / climateNow): POWER's typical years, POWER's T2M for this year (3 days behind), NWS points then forecast. */
  const seen = [];
  const fake2 = async (url, init) => {
    const u = String(url); seen.push(u);
    const j = (body) => ({ ok: true, json: async () => body });
    if (u.includes('power.larc.nasa.gov') && u.includes('parameters=T2M%2CTSOIL1&')) {
      const t2m = {}, soil = {}; for (let k = 0; k < 281; k++) { const d = new Date(Date.UTC(2026, 0, 1 + k)); const key = `${d.getUTCFullYear()}${String(d.getUTCMonth() + 1).padStart(2, '0')}${String(d.getUTCDate()).padStart(2, '0')}`; t2m[key] = cl.tMean[k] + 3; soil[key] = cl.tMean[k] + 1; }
      t2m['20261009'] = -999; t2m['20261010'] = -999; t2m['20261011'] = -999; // the lag
      return j({ header: { fill_value: -999 }, properties: { parameter: { T2M: t2m, TSOIL1: soil } } });
    }
    if (u.includes('power.larc.nasa.gov')) return fake(url);
    if (u.includes('api.weather.gov/points/')) { if (!init?.headers?.['User-Agent']) throw new Error('NWS wants a User-Agent'); return j({ properties: { forecast: 'https://api.weather.gov/gridpoints/X/1,1/forecast' } }); }
    if (u.includes('/forecast')) return j({ properties: { periods: [12, 13, 14, 15, 16, 17, 18].flatMap((d) => [{ startTime: `2026-10-${d}T06:00:00-04:00`, isDaytime: true, temperature: 70, temperatureUnit: 'F' }, { startTime: `2026-10-${d}T18:00:00-04:00`, isDaytime: false, temperature: 50, temperatureUnit: 'F' }]) } });
    return { ok: false };
  };
  const now = await climateNow(-87.96, 42.86, { fetchImpl: fake2, now: new Date(Date.UTC(2026, 9, 11)) });
  check('climate route, this year: observed days through Oct 8 (POWER three days behind), the forecast to Oct 18, a +3 C anomaly, tMeanNow a year long and warmer than typical in the lived part',
    now.tMeanNow?.length === 365 && now.weather?.observedThrough === '2026-10-08' && now.weather?.forecastTo === '2026-10-18' && Math.abs(now.weather.anomaly - 3) < 0.15 && now.tMeanNow[200] > now.tMean[200] + 2.5 && now.tSoilNow?.length === 365 && seen.some((u) => u.includes('start=20260101') && u.includes('end=20261011')),
    JSON.stringify(now.weather));
  const broken = async (url, init) => (String(url).includes('parameters=T2M%2CTSOIL1&') ? { ok: false } : fake2(url, init));
  const typicalOnly = await climateNow(-87.96, 42.86, { fetchImpl: broken, now: new Date(Date.UTC(2026, 9, 11)) });
  check('climate route, this year: when POWER\'s daily data fails the answer is the typical year alone, not an error', typicalOnly.tMean.length === 365 && typicalOnly.tMeanNow === undefined, Object.keys(typicalOnly).join());
}

/* ------------------------------------------------------------- view */

check('kinds: ground, low, through (pulse went on), solid',
  kindOf(2, 1, 1, 0) === 'ground' && kindOf(1, 1, 1, 0.5) === 'low' && kindOf(1, 1, 3, 8) === 'through' && kindOf(1, 1, 1, 8) === 'solid' && kindOf(1, 3, 3, 8) === 'solid');
check('mercator units: the origin is the middle of the world', mercUnits(0, 0).every((v) => near(v, 0.5, 1e-12)));

/* ------------------------------------------------------ ground truth */

{
  check('Sensor Logger times: nanoseconds as a number or a string become milliseconds',
    msOf('1760270400123456789') === 1760270400123 && msOf(1760270400123456789) === 1760270400123 && msOf(1760270400123) === 1760270400123);
  const push = fromPush({ messageId: 3, sessionId: 'abc', deviceId: 'd', payload: [
    { name: 'location', time: 1760270400000000000, values: { latitude: 43.1, longitude: -85.5, horizontalAccuracy: 3, speed: 1.2, bearing: 90 } },
    { name: 'light', time: 1760270400200000000, values: { lux: 41000 } },
    { name: 'accelerometer', time: 1760270400300000000, values: { x: 1, y: 2, z: 3 } },
  ] });
  check('a push: its session, the fix and the light, nothing else',
    push.session === 'abc' && push.fix.length === 1 && push.fix[0][1] === 43.1 && push.fix[0][3] === 3 && push.lux.length === 1 && push.lux[0][1] === 41000, JSON.stringify(push));
  const exp = fromExport({
    'Location.csv': 'time,seconds_elapsed,bearingAccuracy,speedAccuracy,verticalAccuracy,horizontalAccuracy,speed,bearing,altitude,longitude,latitude\n1760270400000000000,0,1,1,2,3.5,1.1,45,200,-85.5,43.1\n',
    'Light.csv': 'time,seconds_elapsed,lux\n1760270400100000000,0.1,40000\n1760270400600000000,0.6,42000\n',
    'Accelerometer.csv': 'time,seconds_elapsed,z,y,x\n1760270400000000000,0,1,2,3\n',
  });
  check('an export: Location.csv for fixes, Light.csv for lux, other sensors ignored',
    exp.fix.length === 1 && exp.fix[0][3] === 3.5 && exp.lux.length === 2 && exp.lux[1][1] === 42000, JSON.stringify(exp));
  check('light per second is the second\'s median (a lone fleck of sun does not lift it), with its brightest sample',
    JSON.stringify(perSecond([[1000, 2000], [1250, 60000], [1500, 2100], [1750, 1900], [2100, 5]])) === '[[1000,2050,60000,4],[2000,5,5,1]]');
  /* A walk east at 1 m/s from sun into shade, a fill-up cut out, then a truck jump. */
  const fix = [], lux = [];
  const t0 = 1760270400000, m = 1 / 111320 / Math.cos(43.1 * Math.PI / 180);
  for (let i = 0; i < 120; i++) {
    fix.push([t0 + i * 1000, 43.1, -85.5 + i * m, 3, 1, 90]);
    lux.push([t0 + i * 1000 + 200, i < 60 ? 40000 + (i % 7) * 500 : 3000 + (i % 5) * 200]);
  }
  for (let i = 0; i < 40; i++) { fix.push([t0 + 400000 + i * 1000, 43.12, -85.5 + i * m, 3, 1, 90]); lux.push([t0 + 400000 + i * 1000, 39000]); }
  const track = joinTrack(fix, lux, { cuts: [[t0 + 10000, t0 + 19999]] });
  check('the track: each fix with its light, the cut seconds left out', track.length === 150 && !track.some((s) => s.t >= t0 + 10000 && s.t < t0 + 20000), track.length);
  const visits = splitVisits(track);
  check('visits: split where the track jumps 2 km', visits.length === 2 && visits[0].length === 110 && visits[1].length === 40, visits.map((v) => v.length).join(' '));
  const parked = [...Array(50)].map((_, i) => ({ t: t0 + i * 1000, lat: 43.1, lng: -85.5, acc: 3, speed: 0, bearing: null, lux: 1 }));
  const fast = [{ t: t0 + 60000, lat: 43.1, lng: -85.5 + 30 * m, acc: 3, speed: 15, bearing: 90, lux: 1 }];
  const u = usable([...parked, ...fast]);
  check('usable: a stop counts once, the truck not at all', u.length === 1, u.length);
  const u2 = usable(visits[0]);
  check('usable: walking at 1 m/s keeps one a meter, heading east', u2.length > 100 && near(u2[5].heading, 90, 1), `${u2.length} ${u2[5].heading}`);
  const so = sunOrShade(u2.map((s) => s.lux));
  check('sun or shade by the visit\'s own light: cut between 3,800 and 40,000, clear, the sun about 41,500',
    so.clear && so.cut > 3800 && so.cut < 40000 && near(so.sunLux, 41500, 1500) && so.sun[2] === true && so.sun[u2.length - 3] === false, `${so.cut} ${so.sunLux} ${so.contrast}`);
  const cloudy = sunOrShade([...Array(60)].map((_, i) => 12000 + (i % 9) * 900));
  check('a cloudy visit has no second group, and says so', !cloudy.clear, cloudy.contrast);
  check('the operator\'s shadow: heading east, sun in the west is behind him; sun in the south is not',
    operatorShadow(90, 270) && operatorShadow(90, 250) && !operatorShadow(90, 180) && !operatorShadow(null, 270));
  const sc = score([true, true, false, false, true], [0.9, 0.2, 0.1, 0.7, 0.8], [1, 1, 1, 1, 0]);
  check('the score: agreement and each way of disagreeing',
    sc.n === 4 && sc.sunSun === 1 && sc.shadeSun === 1 && sc.shadeShade === 1 && sc.sunShade === 1 && sc.agree === 0.5, JSON.stringify(sc));
  /* A two-file zip, one stored and one deflated, as an export arrives. */
  const enc = new TextEncoder();
  const files = [['Light.csv', enc.encode('time,lux\n1,2\n'), 0], ['dir/Location.csv', enc.encode('time,latitude,longitude\n1,43,-85\n'.repeat(20)), 8]];
  const parts = [], central = [];
  let off = 0;
  for (const [name, raw, method] of files) {
    const data = method === 8 ? deflateRawSync(raw) : raw, nm = enc.encode(name);
    const h = Buffer.alloc(30); h.writeUInt32LE(0x04034b50, 0); h.writeUInt16LE(method, 8); h.writeUInt32LE(data.length, 18); h.writeUInt32LE(raw.length, 22); h.writeUInt16LE(nm.length, 26);
    const c = Buffer.alloc(46); c.writeUInt32LE(0x02014b50, 0); c.writeUInt16LE(method, 10); c.writeUInt32LE(data.length, 20); c.writeUInt32LE(raw.length, 24); c.writeUInt16LE(nm.length, 28); c.writeUInt32LE(off, 42);
    parts.push(h, Buffer.from(nm), Buffer.from(data)); central.push(c, Buffer.from(nm));
    off += 30 + nm.length + data.length;
  }
  const cd = Buffer.concat(central), e = Buffer.alloc(22);
  e.writeUInt32LE(0x06054b50, 0); e.writeUInt16LE(files.length, 8); e.writeUInt16LE(files.length, 10); e.writeUInt32LE(cd.length, 12); e.writeUInt32LE(off, 16);
  const zipped = await unzipText(Buffer.concat([...parts, cd, e]), { inflate: async (d) => inflateRawSync(d) });
  check('a zip: stored and deflated entries, folders dropped from the names',
    zipped['Light.csv'] === 'time,lux\n1,2\n' && zipped['Location.csv']?.startsWith('time,latitude') && Object.keys(zipped).length === 2, Object.keys(zipped).join(','));
  check('meters between: 0.001 degree of latitude is about 111 m', near(metersBetween([43, -85], [43.001, -85]), 111.2, 0.2));

  /* Orientation (owner's first log, 2026-10-12: the phone tipped in the
     truck, flat on the hopper, its compass ~110 degrees off the travel). */
  const s15 = Math.sin(Math.PI / 12), c15 = Math.cos(Math.PI / 12);
  const flatNorth = poseOf({ qx: 0, qy: 0, qz: 0, qw: 1 }), flatEast = poseOf({ qx: 0, qy: 0, qz: -Math.SQRT1_2, qw: Math.SQRT1_2 }), tipped = poseOf({ qx: s15, qy: 0, qz: 0, qw: c15 });
  check('the pose: flat facing north, flat facing east, tipped 30 degrees',
    near(flatNorth[2], 1, 1e-9) && near(flatNorth[3], 0, 1e-9) && near(flatEast[2], 1, 1e-9) && near(flatEast[3], 90, 1e-6) && near(tipped[2], Math.cos(Math.PI / 6), 1e-9), JSON.stringify([flatNorth, flatEast, tipped]));
  const pushO = fromPush({ sessionId: 'o', payload: [{ name: 'orientation', time: 1760270400000000000, values: { qx: 0, qy: 0, qz: 0, qw: 1, roll: 0, pitch: 0, yaw: 0 } }] });
  const expO = fromExport({ 'Orientation.csv': 'time,seconds_elapsed,qz,qy,qx,qw,roll,pitch,yaw\n1760270400000000000,0,0,0,0,1,0,0,0\n1760270400010000000,0.01,-0.7071068,0,0,0.7071068,0,0,-1.57\n' });
  check('orientation from a push and from Orientation.csv', pushO.orient.length === 1 && expO.orient.length === 2 && near(expO.orient[1][4], 90, 1e-3), JSON.stringify(expO.orient));
  const ps = posePerSecond([[1000, 0, 0, 1, 359], [1500, 0, 0, 1, 3], [2000, 0.6, 0, 0.8, 90]]);
  check('pose per second: the heading averaged on the circle (359 and 3 make 1)', ps.length === 2 && near(ps[0][4], 1, 1e-6) && near(ps[1][1], 0.6, 1e-9), JSON.stringify(ps));
  const jo = joinTrack([[t0, 43.1, -85.5, 3, 1, 90], [t0 + 1000, 43.1, -85.5 + 2 * m, 3, 1, 90]], [[t0, 40000], [t0 + 1000, 41000]], { orient: [[t0, 0, 0, 1, 340], [t0 + 1000, 0.5, 0, 0.866, 340]] });
  check('the track carries the pose; usable drops the phone tipped 30 degrees', jo[0].face === 340 && jo[1].up[2] === 0.866 && usable(jo).length === 1, JSON.stringify(jo));
  const drive = [];
  for (let i = 0; i < 40; i++) drive.push({ t: t0 + i * 1000, lat: 43.1, lng: -85.5 + i * m, acc: 3, speed: 1, bearing: 90, lux: 40000 });
  for (let i = 0; i < 30; i++) drive.push({ t: t0 + 40000 + i * 1000, lat: 43.1, lng: -85.5 + (40 + 20 * i) * m, acc: 3, speed: 20, bearing: 90, lux: 40000 });
  for (let i = 0; i < 40; i++) drive.push({ t: t0 + 70000 + i * 1000, lat: 43.1, lng: -85.5 + (640 + i) * m, acc: 3, speed: 1, bearing: 90, lux: 40000 });
  check('visits: the truck at 20 m/s splits two stops even though it never jumps', splitVisits(drive).length === 2, splitVisits(drive).map((v) => v.length).join(' '));
  /* Two minutes of sun and shade, three of even shade (a tree line; clouds are not recorded), two of open sun. */
  const sky = [];
  for (let i = 0; i < 420; i++) sky.push({ t: t0 + i * 1000, lux: i < 120 ? (Math.floor(i / 10) % 2 ? 3000 : 40000) : i < 300 ? 5000 + (i % 7) * 150 : 40000 + (i % 5) * 300 });
  const around = sunOrShadeAround(sky);
  const strip = around.judged.slice(215, 295).every(Boolean) && around.sun.slice(215, 295).every((v) => v === false), early = around.sun[5] === true && around.sun[15] === false && around.judged[15], open = around.judged.slice(395).every(Boolean) && around.sun.slice(395).every(Boolean);
  check('judged around each reading: sun and shade early, a long strip of shade judged shade (not dropped as a cloud), open sun later still sun', strip && early && open, JSON.stringify({ strip, early, open }));
  /* The hopper tipping: sun read at 95,000 x cos^2.5 of its angle off the face plus 4,000 of sky, shade at 2,500. */
  check('sensor gain: cos^2.5 of the sun off the face, none from behind', near(sunGain(0), 1, 1e-9) && near(sunGain(60), 0.5 ** 2.5, 1e-9) && near(sunGain(60, 2), 0.25, 1e-9) && sunGain(95) === 0);
  const tip = [];
  for (let i = 0; i < 240; i++) {
    const off = i >= 200 ? 87 : 40 + (i * 37) % 32; // 40-71 degrees, then a face turned nearly edge-on
    const inSun = Math.floor(i / 8) % 2 === 0;
    tip.push({ t: t0 + i * 1000, gain: sunGain(off), lux: inSun ? 95000 * sunGain(off) + 4000 : 2500, inSun });
  }
  const tj = sunOrShadeAround(tip);
  const right = tip.slice(0, 200).every((s, i) => tj.judged[i] && tj.sun[i] === s.inSun);
  const edgeOn = tip.slice(200).every((s, i) => !tj.judged[200 + i] && tj.faint[200 + i]);
  check('with the angle known: every tipped reading judged right, the face-on sun found, edge-on readings left out as faint',
    right && edgeOn && Math.abs(tj.sunLux - 95000) < 8000 && Math.abs(tj.shadeLux - 2500) < 1, JSON.stringify({ right, edgeOn, sun: tj.sunLux, shade: tj.shadeLux }));
  {
    /* A stop: the phone set flat on the machine in the box (at rest 20 s), out the back (south) and round the lawn, back in, at rest, picked up. */
    const lat0 = 42.88, lng0 = -85.8, mN = 1 / 111195, mE = 1 / (111195 * Math.cos(lat0 * Math.PI / 180));
    const at = (e, n) => ({ lat: lat0 + n * mN, lng: lng0 + e * mE });
    const stop = [];
    let t = Date.parse('2026-10-13T15:00:00Z');
    const add = (e, n, up = [0, 0, 1]) => { stop.push({ t, ...at(e, n), lux: 500, up, acc: 4 }); t += 1000; };
    for (let i = 0; i < 15; i++) add(0.3 * (i % 3) - 0.3, 0.2 * (i % 2), [0.7, 0, 0.71]); // walking up, phone in hand
    for (let i = 0; i < 20; i++) add((i % 3) * 0.4 - 0.4, (i % 2) * 0.4);
    for (let i = 1; i <= 10; i++) add(0, -i); // down the ramp, south
    for (let i = 0; i < 120; i++) add(15 * Math.sin(i / 19), -10 - 15 * (1 - Math.cos(i / 19)));
    for (let i = 10; i >= 1; i--) add(0, -i);
    for (let i = 0; i < 20; i++) add((i % 2) * 0.5, -0.3 + (i % 3) * 0.3);
    for (let i = 0; i < 10; i++) add(0.5, 0, [0, 0.8, 0.6]); // picked up
    const tr = findTrucks(stop);
    const one = tr.length === 1 && Math.hypot((tr[0].lat - lat0) / mN, (tr[0].lng - lng0) / mE) < 1.5 && Math.abs(((tr[0].rear - 180 + 540) % 360) - 180) < 15;
    check('the truck from the routine: one truck where the phone rested, its back toward where the machine went out', one && flatStretches(stop).length === 1, JSON.stringify(tr.map(({ anchors, ...x }) => ({ ...x, anchors: anchors.length }))));
    const tm = stop[60].t;
    const near = truckEffect({ t: tm, ...at(2, 1) }, tr, { elevation: 30, azimuth: 180 });
    const north = (el) => truckEffect({ t: tm, ...at(0, 8) }, tr, { elevation: el, azimuth: 180 });
    const behind = truckEffect({ t: tm, ...at(0, -6) }, tr, { elevation: 15, azimuth: 180 });
    const later = truckEffect({ t: stop[stop.length - 1].t + 3600e3, ...at(2, 1) }, tr, { elevation: 30, azimuth: 180 });
    check('the truck\'s readings: beside it near, north of it in its shadow when the sun is low in the south, not at 30 degrees, not behind it on the sun side, not after it left',
      near === 'near' && north(15) === 'shadow' && north(30) === null && behind === null && later === null, JSON.stringify({ near, low: north(15), high: north(30), behind, later }));
  }
  check('the sun off the phone\'s face: flat with the sun 30 degrees up is 60; tipped toward it, less',
    near(sunOffFace(null, 30, 180), 60, 1e-6) && near(sunOffFace([0, -0.5, 0.866], 30, 180), 30, 0.1));
  const straight = [...Array(20)].map((_, i) => ({ t: t0 + i * 1000, speed: 2, bearing: 90, face: 340 + (i % 3) }));
  const wild = straight.map((s, i) => ({ ...s, face: (i * 97) % 360 }));
  const co = compassOffset(straight);
  check('the compass offset from straight runs (~110 degrees), none when the compass wanders', co && near(co.offset, 109, 1.5) && compassOffset(wild) === null, JSON.stringify(co));
}

{
  /* The readings routes over SQLite with the real schema (D1's prepare/bind/batch). */
  const sq = new DatabaseSync(':memory:');
  const schema = readFileSync(new URL('../worker/schema.sql', import.meta.url), 'utf8');
  sq.exec(schema.slice(schema.indexOf('CREATE TABLE IF NOT EXISTS shade_lux')));
  const stmt = (sql) => {
    const st = sq.prepare(sql);
    let args = [];
    const api = { bind(...a) { args = a; return api; }, first: async () => st.get(...args) ?? null, run: async () => ({ meta: { last_row_id: Number(st.run(...args).lastInsertRowid) } }), all: async () => ({ results: st.all(...args) }), go: () => st.run(...args) };
    return api;
  };
  const DB = { prepare: stmt, batch: async (list) => list.map((x) => x.go()) };
  sq.prepare('INSERT INTO shade_push_keys (key, created_at) VALUES (?, ?)').run('secret123', 'now');
  const json = (d, status) => new Response(JSON.stringify(d), { status });
  const call = (path, init) => handleShade(new Request(`https://x${path}`, init), new URL(`https://x${path}`), { DB }, '', null, json);
  const body = { messageId: 1, sessionId: 'day1', payload: [] };
  for (let i = 0; i < 40; i++) {
    body.payload.push({ name: 'location', time: String((1760270400000 + i * 1000) * 1e6), values: { latitude: 43.1, longitude: -85.5 + i * 1e-5, horizontalAccuracy: 3 } });
    body.payload.push({ name: 'light', time: String((1760270400000 + i * 1000 + 300) * 1e6), values: { lux: 40000 } });
    body.payload.push({ name: 'light', time: String((1760270400000 + i * 1000 + 700) * 1e6), values: { lux: 42000 } });
    for (let k = 0; k < 10; k++) body.payload.push({ name: 'orientation', time: String((1760270400000 + i * 1000 + k * 100) * 1e6), values: { qx: 0, qy: 0, qz: 0, qw: 1 } });
  }
  const r1 = await call('/api/shade/readings?key=secret123', { method: 'POST', body: JSON.stringify(body) });
  const j1 = await r1.json();
  const again = await (await call('/api/shade/readings?key=secret123', { method: 'POST', body: JSON.stringify(body) })).json();
  const rows = sq.prepare('SELECT COUNT(*) AS n FROM shade_fixes').get().n, lux = sq.prepare('SELECT lux FROM shade_lux LIMIT 1').get().lux;
  check('a push with the key is stored: 40 fixes, 40 seconds of light averaged, a repeat ignored',
    r1.status === 200 && j1.fix === 40 && j1.lux === 40 && rows === 40 && lux === 41000 && again.ok && sq.prepare('SELECT COUNT(*) AS n FROM shade_lux').get().n === 40, JSON.stringify(j1));
  const plog = sq.prepare('SELECT status, entries, lux, fix, orient FROM shade_push_log ORDER BY id').all();
  check('every push is logged: kept, with what it carried', plog.length === 2 && plog[0].status === 200 && plog[0].entries === 520 && plog[0].lux === 40 && plog[0].orient === 40, JSON.stringify(plog));
  check('the pose is stored one per second, flat', j1.orient === 40 && sq.prepare('SELECT COUNT(*) AS n FROM shade_orient').get().n === 40 && sq.prepare('SELECT nz FROM shade_orient LIMIT 1').get().nz === 1, JSON.stringify(j1));
  const bad = await call('/api/shade/readings?key=wrong', { method: 'POST', body: JSON.stringify(body) });
  const anon = await call('/api/shade/readings/sessions', { method: 'GET' });
  const anonPost = await call('/api/shade/readings', { method: 'POST', body: JSON.stringify(body) });
  check('a wrong key, or no sign-in, is a 404 like the console\'s routes', bad.status === 404 && anon.status === 404 && anonPost.status === 404, `${bad.status} ${anon.status} ${anonPost.status}`);
  const junk = await call('/api/shade/readings?key=secret123', { method: 'POST', body: '{nope' });
  check('bad JSON is a 400', junk.status === 400);
  const refused = sq.prepare("SELECT status, error FROM shade_push_log WHERE status <> 200 ORDER BY id").all();
  check('refused pushes are logged too: the wrong address and the bad JSON', refused.length === 2 && refused[0].status === 404 && refused[1].status === 400, JSON.stringify(refused));
  const { pushes } = await import('./shade-readings.js');
  const pl = pushes([{ at: new Date(Date.now() - 60e3).toISOString(), status: 500, entries: 10, bytes: 999, ms: 12, error: 'boom' }]);
  check('readings report: refused pushes are counted and say why', /REFUSED 500/.test(pl) && /boom/.test(pl) && /1 of these 1 refused/.test(pl), pl);
}

{
  /* Lawn trees (seasonal.js LAWN_CLUMP_M2; SHADE-FINDINGS 16): a small crown with a gap in it is
     not closed over and keeps its own top; the old fill (lawnClumpM2 0) closes the gap. */
  const lat = 40, k = mercScale(lat);
  const grid = gridOver([0, 0, 40 / k, 40 / k], 1, lat);
  const pts = [];
  for (let e = 0.125; e < 40; e += 0.25) for (let n = 0.125; n < 40; n += 0.25) {
    const r = Math.hypot(e - 20, n - 20), gap = Math.abs(e - 20) < 1.5 && Math.abs(n - 20) < 1.5;
    if (r < 6 && !gap && (Math.floor(e * 4) + Math.floor(n * 4)) % 3 === 0) { pts.push([e, n, 104 + (r < 3 ? 6 : 3), 1, 1, 2], [e, n, 100, 2, 2, 2]); continue; }
    pts.push([e, n, 100, 2, 1, 1]);
  }
  const cols = makeColumns(pts.length);
  pts.forEach(([e, n, z, c, r, nr], i) => { cols.x[i] = e / k; cols.y[i] = n / k; cols.z[i] = z; cols.cls[i] = c; cols.ret[i] = r; cols.nret[i] = nr; });
  const model = buildCanopy(cols, grid);
  const lawn = seasonalCanopy(cols, model), old = seasonalCanopy(cols, model, { fill: { lawnClumpM2: 0, edgeTopM: 0 } });
  const mid = Math.floor(40 - 20) * grid.w + 20;
  const leafAt = (s, kk) => { let t = 0; for (let l = 0; l < model.nz; l++) t += s.muOn[kk * model.nz + l] - s.muOff[kk * model.nz + l]; return t; };
  check('lawn trees: the gap in a small crown stays open (the old fill closed it over)', leafAt(lawn, mid) === 0 && leafAt(old, mid) > 0, `${leafAt(lawn, mid)} ${leafAt(old, mid)}`);
}

{
  /* Where the model's shade comes from along a low sun's ray (tools/shade-ray-check.js; owner,
     2026-10-14: is the leaf filling lowering the crowns?). A tall leaf-off tree, crown 8-16 m
     up, with a shrub at 2.5-3.5 m touching it -- one clump, so its leaves start at the shrub's
     height -- and a phone 12 m north of the trunk with the sun low in the south, its ray
     passing under the crown. */
  const { canopyParts, rayParts, branchFloor } = await import('./shade-ray-check.js');
  const lat = 40, k = mercScale(lat);
  const grid = gridOver([0, 0, 60 / k, 60 / k], 1, lat);
  let seed = 5;
  const rnd = () => { seed = (seed + 0x6D2B79F5) | 0; let t = Math.imul(seed ^ (seed >>> 15), 1 | seed); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; };
  const pts = [];
  for (let e = 0.125; e < 60; e += 0.25) for (let n = 0.125; n < 60; n += 0.25) {
    const inTree = Math.hypot(e - 30, n - 30) < 6, inShrub = e >= 35.5 && e < 40 && n >= 27 && n < 33;
    if (inTree && rnd() < 0.3) { pts.push([e, n, 108 + rnd() * 8, 1, 1, 2], [e, n, 100, 2, 2, 2]); continue; }
    if (inShrub && rnd() < 0.5) { pts.push([e, n, 102.5 + rnd(), 1, 1, 2], [e, n, 100, 2, 2, 2]); continue; }
    pts.push([e, n, 100, 2, 1, 1]);
  }
  const cols = makeColumns(pts.length);
  pts.forEach(([e, n, z, c, r, nr], i) => { cols.x[i] = e / k; cols.y[i] = n / k; cols.z[i] = z; cols.cls[i] = c; cols.ret[i] = r; cols.nret[i] = nr; });
  const model = buildCanopy(cols, grid);
  /* The fill as shipped before 2026-10-15 (leaves from the clump's base), which this check was written against; the defaults are checked after. */
  const season = seasonalCanopy(cols, model, { fill: { baseFrom: 'clump', unfill: false } });
  const site = { model, season, cols, grid, shift: null };
  const at = (e, n) => Math.floor(60 - n) * grid.w + Math.floor(e);
  const fl = branchFloor(site);
  check('ray check: the lowest branch the laser saw is the crown\'s, 8 m, under the tree and the shrub\'s under the shrub', Math.abs(fl[at(30, 30)] - 8) < 0.5 && fl[at(38, 30)] < 3.6, `${fl[at(30, 30)]} ${fl[at(38, 30)]}`);
  const cp = canopyParts(site, season.muOn);
  const R = Math.PI / 180, el = 20 * R, dir = [0, -Math.cos(el), Math.sin(el)]; // sun due south, 20 degrees up
  const gx = 30, gy = 60 - 42, z = groundAt(model, gx, gy) + 1.27;
  const asIs = transmittance({ ...model, mu: season.muOn }, gx, gy, z, dir), noLow = transmittance({ ...model, mu: cp.noLowLeaves }, gx, gy, z, dir);
  const rp = rayParts(model, cp.parts, gx, gy, z, dir);
  check('ray check: the old fill\'s leaves below the crown stop a low sun that passes under it; without them it reaches the phone',
    asIs < 0.5 && noLow > 0.9 && rp.tau.leafLow / rp.total > 0.9 && rp.heightOver > 2 && rp.heightOver < 8, `${asIs.toFixed(2)} ${noLow.toFixed(2)} ${JSON.stringify(rp)}`);
  const now = seasonalCanopy(cols, buildCanopy(cols, grid));
  check('ray check: by the defaults since 2026-10-15 (the branch floor) that ray reaches the phone', transmittance({ ...model, mu: now.muOn }, gx, gy, z, dir) > 0.9, transmittance({ ...model, mu: now.muOn }, gx, gy, z, dir));
  const sum = new Float32Array(cp.parts.measured.length);
  for (const p of Object.values(cp.parts)) for (let i = 0; i < sum.length; i++) sum[i] += p[i];
  let worst = 0;
  for (let i = 0; i < sum.length; i++) worst = Math.max(worst, Math.abs(sum[i] - season.muOn[i]));
  check('ray check: the parts add up to the model', worst < 1e-5, worst);
}

{
  /* The leaf fill against NEON's leaf-on lidar (tools/shade-check-leafon.js): the pure parts. */
  const { utmToLatLng, bestShift } = await import('./shade-check-leafon.js');
  const [la, lo] = utmToLatLng(500000, 4300000, 17);
  const [la2, lo2] = utmToLatLng(756500, 4337500, 17);
  /* 38.84882: where the meridian arc (integrated numerically, x0.9996) is 4,300,000 m. */
  check('leaf-on check: UTM to latitude and longitude (zone 17: the central meridian, and 256 km east of it)',
    Math.abs(lo + 81) < 1e-9 && Math.abs(la - 38.84882) < 1e-5 && Math.abs(lo2 + 78.0319) < 0.001 && Math.abs(la2 - 39.1489) < 0.001, `${la} ${lo} ${la2} ${lo2}`);
  const w = 40, h = 40, A = new Float32Array(w * h).fill(NaN), B = new Float32Array(w * h).fill(NaN);
  let sd = 3;
  for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) { sd = (sd * 1103515245 + 12345) % 2147483648; A[y * w + x] = 100 + (sd % 997) / 50; }
  for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) { const xs = x - 2, ys = y + 1; if (xs >= 0 && ys < h) B[y * w + x] = A[ys * w + xs]; }
  const bs = bestShift(A, B, w, h, 4);
  check('leaf-on check: the cloud move that fits the tops is found', bs.dx === 2 && bs.dy === -1, JSON.stringify(bs));
}

{
  /* The readings follow the lidar onto the photo (truth-ui.js moveTrack), and the field check's GPS offset scan. */
  const { moveTrack } = await import('../public/shade/truth-ui.js');
  const fx = [[1, 43, -85.5, 3, 1, 90]];
  const mv = moveTrack(fx, [1, -2]);
  check('check view: the track moves as the lidar did, meters east and north; no move leaves it alone',
    Math.abs((mv[0][1] - 43) * 111320 + 2) < 1e-6 && Math.abs((mv[0][2] + 85.5) * 111320 * Math.cos(43 * Math.PI / 180) - 1) < 1e-6 && mv[0][3] === 3 && moveTrack(fx, [0, 0]) === fx && moveTrack(fx, null) === fx);
  const { offsetScan, OFFSETS } = await import('./shade-field-check.js');
  const j = OFFSETS.findIndex(([e, n]) => e === 2 && n === -1);
  const scan = offsetScan([...Array(10)].map((_, i) => ({ phoneSun: i % 2 === 0, off: Float32Array.from(OFFSETS, (_, q) => (q === j ? (i % 2 === 0 ? 1 : 0) : 0.3)) })));
  check('field check: the GPS move that fits best is found, against the track as recorded', scan.best.e === 2 && scan.best.n === -1 && scan.best.agree === 10 && scan.atZero === 5, JSON.stringify(scan.best));
  const { gpsCeiling } = await import('./shade-field-check.js');
  const z0 = OFFSETS.findIndex(([e, n]) => !e && !n);
  const atEdge = { cls: 'edge', phoneSun: true, modelSun: true, acc: 3, off: Float32Array.from(OFFSETS, ([e]) => (e >= 0 ? 1 : 0)) };
  const inOpen = { cls: 'open', phoneSun: true, modelSun: true, acc: 3, off: new Float32Array(OFFSETS.length).fill(1) };
  const gc = gpsCeiling([atEdge, inOpen]);
  check('field check: a perfect model read through GPS error agrees everywhere in the open, little more than a coin toss on a shadow edge',
    gc.open.own === 1 && gc.edge.own > 0.5 && gc.edge.own < 0.7 && atEdge.off[z0] === 1, JSON.stringify(gc));
}

{
  /* The trees page (public/shade/trees-ui.js): the model's columns as runs of light-stopping cubes. */
  const { treeRuns, overhead, kindOf, BANDS } = await import('../public/shade/trees-ui.js');
  const nz = 20, model = { w: 2, h: 1, nz, dz: 1, z0: 100, ground: Float32Array.from([100, 100]) };
  const mu = new Float32Array(2 * nz);
  for (let l = 8; l < 16; l++) mu[l] = 0.2; // a crown 8-16 m up, about 82% a meter through
  for (let l = 14; l < 16; l++) mu[l] = 1.5; // its top 2 m dense
  for (let l = 0; l < 9; l++) mu[nz + l] = 4.6; // a roof 9 m tall, solid
  const season = { classified: true, kind: Uint8Array.from([3, 1]), muOn: mu, muOff: mu };
  const runs = treeRuns(model, mu, season);
  check('trees page: a crown is drawn from its lowest to its highest cube, split where its density changes; the roof from the ground',
    runs.length === 3 && runs[0].base === 8 && runs[0].top === 14 && runs[0].kind === 'deciduous' && runs[1].base === 14 && runs[1].top === 16 && runs[1].band === BANDS.length - 1
    && runs[2].kind === 'roof' && runs[2].base === 0 && runs[2].top === 9, JSON.stringify(runs));
  check('trees page: buildings can be left out, and everything below a height cut away',
    treeRuns(model, mu, season, { roofs: false }).length === 2 && treeRuns(model, mu, season, { cutBelow: 10 })[0].base === 10);
  check('trees page: the overhead sun through the crown, and a column with leaves filled in is told apart',
    Math.abs(overhead(model, mu, 0) - Math.exp(-(0.2 * 6 + 1.5 * 2))) < 1e-6 && kindOf({ classified: true, kind: [0] }, 0, true) === 'filled' && kindOf(null, 0, false) === 'other');
}

{
  /* Shade usage and errors (worker/src/shade-usage.js): visitors only, nothing that places anyone. */
  const { isAutomated, scrub, usageReport } = await import('../worker/src/shade-usage.js');
  const phone = 'Mozilla/5.0 (Linux; Android 14; SM-G998U) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/129.0 Mobile Safari/537.36';
  check('automated callers are told apart: headless Chrome, node, curl, GitHub, Claude, bots, no agent; a phone is a visitor',
    ['Mozilla/5.0 HeadlessChrome/129.0', 'node', 'undici', 'curl/8.5', 'python-requests/2.31', 'GitHub-Hookshot/1', 'Claude-User/1.0', 'Googlebot/2.1', ''].every(isAutomated) && !isAutomated(phone));
  check('error text keeps no coordinates or house numbers', scrub('No lidar at 12.34567,-98.76543 for 4321 Elm') === 'No lidar at #,# for # Elm', scrub('No lidar at 12.34567,-98.76543 for 4321 Elm'));
  const qs = scrub('Failed to fetch https://x/api/geocode?q=12%20Elm%20St%20Springfield (502) at shade.js:88');
  check('error text keeps no query string: a failing URL\'s address or point is cut', qs === 'Failed to fetch https://x/api/geocode?… (#) at shade.js:88' && !/Elm/.test(qs), qs);
  const sq = new DatabaseSync(':memory:');
  const schema = readFileSync(new URL('../worker/schema.sql', import.meta.url), 'utf8');
  sq.exec(schema.slice(schema.indexOf('CREATE TABLE IF NOT EXISTS shade_lux')));
  const stmt = (sql) => { const st = sq.prepare(sql); let args = []; const api = { bind(...a) { args = a; return api; }, first: async () => st.get(...args) ?? null, run: async () => ({}), all: async () => ({ results: st.all(...args) }) }; api.run = async () => { st.run(...args); return {}; }; return api; };
  const DB = { prepare: stmt };
  const json = (d, status) => new Response(JSON.stringify(d), { status });
  const call = (path, init, ua = phone) => handleShade(new Request(`https://x${path}`, { ...init, headers: { 'User-Agent': ua, 'Content-Type': 'application/json' } }), new URL(`https://x${path}`), { DB }, '', null, json);
  const post = (path, body, ua) => call(path, { method: 'POST', body: JSON.stringify(body) }, ua);
  const client = 'abcdef12-3456-7890-abcd-ef1234567890';
  const r1 = await post('/api/shade/event', { kind: 'open', detail: 'blank', client, page: 'shade' });
  await post('/api/shade/event', { kind: 'built', detail: '42 s, lined up', client });
  await post('/api/shade/event', { kind: 'open', client }, 'Mozilla/5.0 HeadlessChrome/129.0');
  await post('/api/shade/event', { kind: 'open', client, self: true });
  await post('/api/shade/error', { where: 'status', message: 'The map would not load at 12.34567,-98.76543', client });
  await post('/api/shade/error', { where: 'status', message: 'boom' }, 'node');
  const ev = sq.prepare('SELECT kind, client, detail FROM shade_events ORDER BY id').all(), er = sq.prepare('SELECT source, message FROM shade_errors').all();
  check('usage: a visitor\'s events and errors kept; automated callers and the owner\'s own device are not; numbers blanked',
    r1.status === 204 && ev.length === 2 && ev[0].kind === 'open' && ev[1].detail === '42 s, lined up' && er.length === 1 && er[0].message === 'The map would not load at #,#', JSON.stringify({ ev, er }));
  const bad = await post('/api/shade/event', { kind: '<script>' });
  const anon = await call('/api/shade/admin/usage', { method: 'GET' });
  check('usage: a junk kind is refused; the figures are a 404 to anyone not an admin', bad.status === 400 && anon.status === 404, `${bad.status} ${anon.status}`);
  const rep = await usageReport(DB);
  check('usage report: visitors, opens, builds and errors over 1/7/30 days, by kind and by day, latest rows',
    rep.totals.day.visitors === 1 && rep.totals.month.opens === 1 && rep.totals.month.builds === 1 && rep.totals.week.errors === 1 && rep.byKind.length === 2 && rep.byDay.length === 1 && rep.events.length === 2 && rep.errors.length === 1, JSON.stringify(rep.totals));
  const { usageHtml, errorsHtml } = await import('../public/shade/admin.js');
  const uh = usageHtml(rep), eh = errorsHtml(rep);
  check('admin page: tiles, bars, the kinds and the latest rows; the errors listed', /visitors today/.test(uh) && /class="bars"/.test(uh) && /built/.test(uh) && /abcdef/.test(uh) && /The map would not load at #,#/.test(eh), uh.slice(0, 200));

  /* An error carries its place in its own columns (owner, 2026-10-14), admin-only, blanked after 90 days. */
  const { placeOf, forgetOldPlaces, logServerError, PLACE_DAYS } = await import('../worker/src/shade-usage.js');
  check('error place: the address one line and short, the point to five decimals, junk points dropped',
    JSON.stringify(placeOf({ place: ' 12 Elm St,\n Springfield ', lng: -85.123456789, lat: 42.987654321 })) === '{"place":"12 Elm St, Springfield","lng":-85.12346,"lat":42.98765}'
    && placeOf({ lng: 'x', lat: 1 }).lng === null && placeOf({ lng: 10, lat: 89 }).lat === null && placeOf({ lng: null, lat: null }).lng === null && placeOf(null).place === null);
  await post('/api/shade/error', { where: 'status', message: 'No lidar answered', place: '12 Elm St, Springfield', lng: -85.123456, lat: 42.987654, client });
  await logServerError(new Request('https://x/', { headers: { 'User-Agent': phone } }), { DB }, 'lidar', 'The lidar index could not be read', { lng: -85.5, lat: 43.1 });
  const placed = sq.prepare('SELECT source, message, place, lng, lat FROM shade_errors WHERE lng IS NOT NULL ORDER BY id').all();
  check('error place: kept with a page error (address and point) and a server error (point); the message itself still blanks numbers',
    placed.length === 2 && placed[0].place === '12 Elm St, Springfield' && placed[0].lng === -85.12346 && placed[0].lat === 42.98765 && placed[1].source === 'server' && placed[1].lat === 43.1 && placed[1].place === null, JSON.stringify(placed));
  const rep2 = await usageReport(DB);
  check('error place: the admin report carries it', rep2.errors.some((e) => e.place === '12 Elm St, Springfield' && e.lat === 42.98765));
  sq.prepare("UPDATE shade_errors SET at = ? WHERE place = '12 Elm St, Springfield'").run(new Date(Date.now() - (PLACE_DAYS + 1) * 86400000).toISOString());
  await forgetOldPlaces(DB);
  const aged = sq.prepare("SELECT message, place, lng, lat FROM shade_errors WHERE message = 'No lidar answered'").get();
  const fresh = sq.prepare("SELECT lng FROM shade_errors WHERE source = 'server'").get();
  check(`error place: blanked after ${PLACE_DAYS} days, the error kept; a newer one untouched`, aged && aged.place === null && aged.lng === null && aged.lat === null && fresh.lng === -85.5, JSON.stringify(aged));
  const { placeHtml } = await import('../public/shade/admin.js');
  const ph = placeHtml({ place: '12 <b>Elm</b>', lng: -85.12346, lat: 42.98765 });
  check('admin page: an error\'s place escaped, its point a link that opens the shade map there; none is a dash',
    /12 &lt;b&gt;Elm/.test(ph) && /href="\/shade\?at=42\.98765%2C%20-85\.12346"/.test(ph) && /—/.test(placeHtml({ place: null, lng: null, lat: null })), ph);
}

{
  /* Tracing the property by hand when an address has no property line (shade/trace.js). */
  const { lotFeature, lotSqFt, lotProblem, lotParam, parseLot, spanM, MAX_SPAN_M } = await import('../public/shade/trace.js');
  const d = 30 / 111320, lat0 = 42.9, k = Math.cos(lat0 * Math.PI / 180);
  const sq30 = [[-85.5, lat0], [-85.5 + d / k, lat0], [-85.5 + d / k, lat0 + d], [-85.5, lat0 + d]];
  const f = lotFeature(sq30);
  check('trace: the corners close into a polygon; under three is nothing',
    f.geometry.type === 'Polygon' && f.geometry.coordinates[0].length === 5 && f.geometry.coordinates[0][4][0] === sq30[0][0] && lotFeature(sq30.slice(0, 2)) === null);
  check('trace: a 30 m square is about 9,700 sq ft and 30 m across', Math.abs(lotSqFt(sq30) - 9688) < 60 && Math.abs(spanM(sq30) - 30) < 0.5, `${lotSqFt(sq30)} ${spanM(sq30)}`);
  const big = sq30.map(([x, y]) => [-85.5 + (x + 85.5) * 12, lat0 + (y - lat0) * 12]);
  const line = [[-85.5, lat0], [-85.4999, lat0], [-85.4998, lat0]];
  check(`trace: refused when under three corners, over ${MAX_SPAN_M} m across, or with no area`,
    lotProblem(sq30) === null && /three/.test(lotProblem(sq30.slice(0, 2))) && /across/.test(lotProblem(big)) && /no area/.test(lotProblem(line)));
  const back = parseLot(lotParam(sq30));
  check('trace: the outline survives the link, to six decimals; a bad or oversized one is refused',
    back.length === 4 && back.every((p, i) => Math.abs(p[0] - sq30[i][0]) < 1e-6 && Math.abs(p[1] - sq30[i][1]) < 1e-6)
    && parseLot('1,2;3') === null && parseLot('') === null && parseLot(null) === null && parseLot(lotParam(big)) === null && parseLot('-85.5,42.9;x,y;1,1') === null);
}

{
  /* Workflow 35's report: counts and times, never a place. */
  const { report } = await import('./shade-readings.js');
  const now = Date.UTC(2026, 9, 13, 18, 0);
  const r = report([{ session: 'abc', first: now - 3600e3, last: now - 120e3, fixes: 3400, lux: 1500, lastLux: now - 125e3, orient: 1500 }], { n: 1, made: '2026-10-12' }, now);
  check('readings report: how long ago, the light share, orientation, and the sleepy sensor flagged',
    /newest reading 2 min ago/.test(r) && /Light came in for 43%/.test(r) && /LOW/.test(r) && /orientation is arriving/.test(r) && !/\d+\.\d{4}/.test(r), r);
  check('readings report: nothing yet says so', /nothing has arrived/.test(report([], { n: 0 }, now)));
  const { localMs, tiltWindow } = await import('./shade-readings.js');
  const noonish = Date.parse('2026-10-13T12:00:00Z');
  check('readings window: local times read in New York time (EDT in October)', localMs('12:38', noonish) === Date.parse('2026-10-13T16:38:00Z') && localMs('2026-01-05 09:00') === Date.parse('2026-01-05T14:00:00Z') && Number.isNaN(localMs('noon')));
  const tw = tiltWindow([[noonish, 50000], [noonish + 1000, 9000]], [[noonish, 0, 0, 1, 0], [noonish + 1000, 0, -Math.sin(Math.PI / 4), Math.cos(Math.PI / 4), 0]], () => ({ elevation: 45, azimuth: 180 }));
  check('readings window: tilt, face heading and the sun off the face, no places', /50000\s+0°\s+0°\s+45°/.test(tw) && /9000\s+45°\s+180°\s+0°/.test(tw) && /sun 45° up at 180°/.test(tw) && !/\d\.\d{3}/.test(tw), tw);
  const { sunLevels } = await import('./shade-readings.js');
  const lv = [];
  for (let i = 0; i < 200; i++) { const gain = 0.2 + (i % 9) * 0.05; lv.push({ t: noonish + i * 1000, el: 38, gain, lux: Math.floor(i / 8) % 2 ? 2000 : 90000 * gain + 4000 }); }
  const lt = sunLevels(lv);
  check('readings levels: face-on sun and shade per half hour, with the counts', /sun 38° up\s+200 readings\s+face-on sun\s+9\d,\d{3} \(brightest tenth\s+[\d,]+\), shade\s+2,000; \d+ sun, \d+ shade/.test(lt), lt);
  const { lidarAges } = await import('./shade-readings.js');
  const la = lidarAges([{ used: { year: 2016, end: Date.UTC(2018, 1, 5) }, newer: [] }, { used: { year: 2016, end: Date.UTC(2018, 1, 5) }, newer: [] }, { used: { year: 2015, end: null }, newer: [{ end: Date.UTC(2023, 3, 1), tiles: true }] }]);
  check('readings lidar: areas grouped by flight, a newer one not used called out, no names', /2 areas: flown to 2018-02; nothing newer/.test(la) && /1 area : flown in 2015; NEWER FLIGHT NOT USED: 2023 \(download tiles only\)/.test(la), la);
  const { sessionLabel } = await import('./shade-readings.js');
  check('readings: an uploaded file\'s name (maybe a street) never printed, Sensor Logger\'s uuid as is', /^upload #[0-9a-f]{8}$/.test(sessionLabel('upload a7f42cff-Some_Street-2026-10-12')) && sessionLabel('32676200-a76a-4dc1-b4c4-72b950a880e3') === '32676200-a76a-4dc1-b4c4-72b950a880e3' && !/Street/.test(report([{ session: 'upload Some_Street', first: 1, last: 2, fixes: 1, lux: 1, orient: 0 }], { n: 1, made: 'x' })));
  const { pickSessions } = await import('./shade-field-check.js');
  const picked = pickSessions([{ session: 'abc', a: 0, b: 100 }, { session: 'upload day', a: 50, b: 300 }, { session: 'later', a: 400, b: 500 }]).map((r) => r.session).join(',');
  check('field check: an uploaded day wins over the pushed recording it overlaps; others stay', picked === 'upload day,later', picked);
  const { addUp, sourceLine } = await import('./shade-field-photos.js');
  const tly = (n, photo, model, mo, po) => ({ n, photo, model, both: model - mo, modelOnly: mo, photoOnly: po, lit: n - model - po });
  const ph = addUp([{ source: 'county ImageService/Aerial2021', year: 2021, leaf: 'on', trees: tly(100, 10, 20, 12, 2), treesOtherSeason: tly(100, 10, 12, 5, 3) }, { source: 'mapbox', skip: 'buildings\' shadows only 1.4x darker' }, { source: 'county X', year: 2024, leaf: 'off', trees: tly(50, 4, 5, 2, 1), treesOtherSeason: tly(50, 4, 9, 6, 1) }]);
  const pl = [...ph].map(([k, a]) => sourceLine(k, a)).join('\n');
  check('photos against the lidar: by source year, the leafy and bare canopies both, skips counted, no places', /county 2021 \(1 square, read as 1 leaf-on\)/.test(pl) && /trees in leaf: model shade 20%, agree 86%, model only 12%, photo only 2%/.test(pl) && /county 2024[\s\S]*trees bare: model shade 10%, agree 94%/.test(pl) && /mapbox: not scored \(1 buildings' shadows only Nx darker\)/.test(pl) && !/Aerial|\d\.\d{4}/.test(pl), pl);
  const { timeline } = await import('./shade-readings.js');
  const tl = timeline([{ t: now, fixes: 290, lux: 280, orient: 295, speed: 1.3 }, { t: now + 300e3, fixes: 60, lux: 0, orient: 0, speed: null }]);
  check('readings timeline: five-minute steps with counts and mph, no places', /gps 290\s+light 280\s+orientation 295\s+3 mph/.test(tl) && /-\s*mph/.test(tl), tl);
}

{
  /* Overcast readings (tools/shade-overcast.js): the sky's drift taken out, a sky view that explains the light found; the barometer's drift fitted. */
  const { skyFit, baroFit, skyWeights } = await import('./shade-overcast.js');
  const sv = Array.from({ length: 120 }, (_, i) => 0.2 + 0.7 * (0.5 + 0.5 * Math.sin(i / 5)));
  const rows = sv.map((v, i) => ({ t: i * 1000, lux: 4000 * (1 - i / 400) * v }));
  const good = skyFit(rows, sv), flat = skyFit(rows, sv.map(() => 1)), wrong = skyFit(rows, sv.map((v, i) => sv[(i + 17) % sv.length]));
  check('overcast: a sky view that explains the light, under a darkening sky, fits it exactly; a wrong one does not', good.corr > 0.99 && good.miss < 1.05 && flat.miss > 1.3 && wrong.corr < 0.5, JSON.stringify({ good, flat, wrong }));
  const pts = Array.from({ length: 60 }, (_, i) => ({ t: i * 10000, g: 100 + 3 * Math.sin(i / 7), baro: 3 * Math.sin(i / 7) - 0.15 * (i / 6) + 5 }));
  const bf = baroFit(pts);
  check('overcast: the barometer against the ground with the weather\'s drift out', Math.abs(bf.drift + 0.15) < 1e-6 && bf.sd < 1e-6 && bf.corr > 0.999, JSON.stringify(bf));
  const w = skyWeights();
  const sums = Object.values(w).map((set) => set.reduce((a, d) => a + d.w, 0));
  check('overcast: each sky weighting sums to one; the phone\'s sees less of the low sky than the map\'s', sums.every((x) => Math.abs(x - 1) < 1e-9) && w.phone[0].w < w.map[0].w, sums.join(','));
}

{
  const { leafScan, leafScanLine, LEAF_SCAN } = await import('./shade-field-check.js');
  const mk = (Ton, Toff, phoneSun, scan) => ({ Ton, Toff, phoneSun, Tscan: Float32Array.from(scan) });
  const sc = leafScan([
    mk(0.1, 0.9, false, LEAF_SCAN.map((f) => (f >= 0.5 ? 0.2 : 0.8))), // leaves decide; phone shade: 50%+ right
    mk(0.9, 0.9, true, LEAF_SCAN.map(() => 0.9)), // open: every share right
    { Ton: 0.1, Toff: 0.9, phoneSun: true, Tscan: null }, // leaf-on flight: out
  ]);
  const ln = leafScanLine(sc);
  check('field check leaf scan: each share scored where the leaves decide and over all; leaf-on flights out', sc.leafy.n === 1 && sc.all.n === 2 && sc.leafy.agree.join() === '0,0,0,1,1,1,1' && sc.all.agree.join() === '1,1,1,2,2,2,2' && /decide \(1\): 0% 0, 15% 0, 30% 0, 50% 1/.test(ln), ln);
}

{
  /* THE BRANCH FLOOR (seasonal.js floor10, underFloor, unfill; owner, 2026-10-15: "a lone tree on top
     of a hill could be falsely predicted to have way more shadow when the sun is low"). The ray
     check's scene again -- a tall tree, crown 8-16 m, joined to a 3 m shrub -- plus a dense pine
     (crown 7-14 m, every pulse stopped in the needles, so canopy.js fills it solid to the grass) and a roof. */
  const lat = 40, k = mercScale(lat);
  const grid = gridOver([0, 0, 60 / k, 60 / k], 1, lat);
  let seed = 11;
  const rnd = () => { seed = (seed + 0x6D2B79F5) | 0; let t = Math.imul(seed ^ (seed >>> 15), 1 | seed); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; };
  const pts = [];
  for (let e = 0.125; e < 60; e += 0.25) for (let n = 0.125; n < 60; n += 0.25) {
    const inTree = Math.hypot(e - 30, n - 30) < 6, inShrub = e >= 35.5 && e < 40 && n >= 27 && n < 33, inPine = Math.hypot(e - 12, n - 12) < 5, roof = e > 45 && e < 55 && n > 45 && n < 55;
    if (roof) { pts.push([e, n, 106, 6, 1, 1]); continue; }
    if (inPine) { const z = 114 - 1.2 * Math.hypot(e - 12, n - 12) - rnd() * 2; pts.push([e, n, z, 1, 1, 2], [e, n, z - 1 - rnd(), 1, 2, 2]); continue; } // a cone; every pulse stopped in the needles, split
    if (inTree && rnd() < 0.3) { pts.push([e, n, 108 + rnd() * 8, 1, 1, 2], [e, n, 100, 2, 2, 2]); continue; }
    if (inShrub && rnd() < 0.5) { pts.push([e, n, 102.5 + rnd(), 1, 1, 2], [e, n, 100, 2, 2, 2]); continue; }
    pts.push([e, n, 100, 2, 1, 1]);
  }
  const cols = makeColumns(pts.length);
  pts.forEach(([e, n, z, c, r, nr], i) => { cols.x[i] = e / k; cols.y[i] = n / k; cols.z[i] = z; cols.cls[i] = c; cols.ret[i] = r; cols.nret[i] = nr; });
  const at = (e, n) => Math.floor(60 - n) * grid.w + Math.floor(e);
  const cube = (m, kk, hM) => m.mu[kk * m.nz + Math.floor((100 + hM - m.z0) / m.dz)];
  const fresh = () => buildCanopy(cols, grid);
  const m0 = fresh(), old = seasonalCanopy(cols, m0, { fill: { baseFrom: 'clump', unfill: false } }); // as shipped before 2026-10-15
  const m1 = fresh(), fixed = seasonalCanopy(cols, m1); // the defaults: baseFrom 'column10', unfill true
  check('branch floor: the pine is filled solid to the grass by canopy.js and recorded', m0.fills.some((f) => f.k === at(12, 12)) && cube(m0, at(12, 12), 4) > 4, `${m0.fills.length} ${cube(m0, at(12, 12), 4)}`);
  const through = (m, kk) => { let t = 0; for (let l = 0; l < m.nz; l++) if (m.z0 + (l + 0.5) * m.dz > 100.5) t += m.mu[kk * m.nz + l] * m.dz; return Math.exp(-t); };
  check('branch floor: a tree\'s fill ends at its lowest branches -- the pine\'s trunk space is open, the crown above still stops the sun; the roof stays solid to the grass',
    fixed.kind[at(12, 12)] === 2 && cube(m0, at(12, 12), 4) > 4 && cube(m1, at(12, 12), 4) < 0.5 && through(m1, at(12, 12)) < 0.05 && fixed.kind[at(50, 50)] === 1 && cube(m1, at(50, 50), 3) > 4 && fixed.unfilled > 0,
    `kind ${fixed.kind[at(12, 12)]} trunk before ${cube(m0, at(12, 12), 4)} after ${cube(m1, at(12, 12), 4)} through ${through(m1, at(12, 12))} roof ${fixed.kind[at(50, 50)]} ${cube(m1, at(50, 50), 3)} unfilled ${fixed.unfilled}`);
  const leafAt = (s, m, kk, hM) => s.muOn[kk * m.nz + Math.floor((100 + hM - m.z0) / m.dz)] - s.muOff[kk * m.nz + Math.floor((100 + hM - m.z0) / m.dz)];
  check('branch floor: the shipped fill hangs the tall tree\'s leaves from the shrub\'s height; the fix puts none below its lowest branch and keeps them in the crown',
    leafAt(old, m0, at(30, 30), 5) > 0 && leafAt(fixed, m1, at(30, 30), 5) === 0 && leafAt(fixed, m1, at(30, 30), 12) > 0,
    `old 5 m ${leafAt(old, m0, at(30, 30), 5)} fixed 5 m ${leafAt(fixed, m1, at(30, 30), 5)} fixed 12 m ${leafAt(fixed, m1, at(30, 30), 12)}`);
  const R = Math.PI / 180, el = 20 * R, dir = [0, -Math.cos(el), Math.sin(el)]; // sun due south, 20 degrees up
  const gx = 30, gy = 60 - 42, z = groundAt(m0, gx, gy) + 1.27;
  const tOld = transmittance({ ...m0, mu: old.muOn }, gx, gy, z, dir), tFix = transmittance({ ...m1, mu: fixed.muOn }, gx, gy, z, dir);
  check('branch floor: a low sun passing under the tall crown reaches the phone north of it; the shipped fill stopped it', tOld < 0.5 && tFix > 0.9, `${tOld.toFixed(2)} ${tFix.toFixed(2)}`);
  const overhead = (s, m, kk) => { let t = 0; for (let l = 0; l < m.nz; l++) if (m.z0 + (l + 0.5) * m.dz > 100.5) t += s.muOn[kk * m.nz + l] * m.dz; return Math.exp(-t); };
  check('branch floor: straight down through the tall crown the leaf area is unchanged (same shade from above)', Math.abs(overhead(old, m0, at(30, 30)) - overhead(fixed, m1, at(30, 30))) < 0.05, `${overhead(old, m0, at(30, 30)).toFixed(3)} ${overhead(fixed, m1, at(30, 30)).toFixed(3)}`);
}

{
  /* THE LASER'S OWN CLOCK (las.js gpsTimes, ept.js flownOf, find.js flightOf): the flight's
     dates from the points' GPS times, the catalogue's (WESM) only when the files keep none --
     WESM answered every query with an error on 2026-10-15, and its one wrong date of 145 said
     August for a March flight (SHADE-FINDINGS 18). 2016-03-26 12:00 UTC in adjusted standard
     GPS seconds: (ms since 1980-01-06) / 1000 - 1e9. */
  const gps = (iso) => (Date.parse(iso) - Date.UTC(1980, 0, 6)) / 1000 - 1e9;
  const pts = [{ x: 1, y: 2, z: 3, i: 1, ret: 1, nret: 1, cls: 2, t: gps('2016-03-26T12:00:00Z') }, { x: 1, y: 2, z: 4, i: 1, ret: 1, nret: 1, cls: 1, t: gps('2016-03-26T13:30:00Z') }];
  for (const [format, L] of [[1, 28], [6, 30]]) {
    const buf = lasFile(format, L, pts, { gpsAdjusted: true }), h = lasHeader(buf);
    const t = gpsTimes(h, new Uint8Array(buf, h.pointOffset));
    check(`laser clock: format ${format} keeps its GPS time at byte ${format >= 6 ? 22 : 20}, read as the day it was flown`,
      h.gpsAt === (format >= 6 ? 22 : 20) && h.gpsAdjusted && t.length === 2 && new Date(t[0]).toISOString().startsWith('2016-03-26T12:00') && new Date(t[1]).toISOString().startsWith('2016-03-26T13:30'), `${h.gpsAt} ${h.gpsAdjusted} ${t && t.map((x) => new Date(x).toISOString())}`);
  }
  /* Entwine's node files say week time in the header and hold adjusted standard time (2026-10-15), so the value decides. */
  const week = lasFile(1, 28, pts.map((p) => ({ ...p, t: 123456.5 }))), hw = lasHeader(week);
  const sameBitOff = lasFile(1, 28, pts), hb = lasHeader(sameBitOff);
  check('laser clock: time-of-week values are unusable and give null, as does format 0; the header\'s own bit is not trusted', gpsTimes(hw, new Uint8Array(week, hw.pointOffset)) === null && lasHeader(lasFile(0, 20, pts)).gpsAt === -1 && !hb.gpsAdjusted && gpsTimes(hb, new Uint8Array(sameBitOff, hb.pointOffset)).length === 2, `${hw.gpsAdjusted}`);
  check('laser clock: a 2008 flight\'s negative adjusted time, a 2020 one\'s, and raw standard time all read as their dates; week time and nonsense as NaN',
    new Date(gpsMs(gps('2008-06-01T00:00:00Z'))).toISOString().startsWith('2008-06-01') && new Date(gpsMs(290694599.5)).toISOString().startsWith('2020-11-29') && new Date(gpsMs(1290694599.5)).toISOString().startsWith('2020-11-29') && Number.isNaN(gpsMs(400000)) && Number.isNaN(gpsMs(5e9)) && Number.isNaN(gpsMs(NaN)),
    `${new Date(gpsMs(gps('2008-06-01T00:00:00Z'))).toISOString()} ${new Date(gpsMs(290694599.5)).toISOString()} ${new Date(gpsMs(1290694599.5)).toISOString()}`);
  const d = (iso) => Date.parse(iso);
  const flown = flownOf([d('2016-03-26T12:00Z'), d('2016-03-26T13:00Z'), d('2016-03-26T14:00Z'), d('2016-03-27T09:00Z'), d('2016-03-27T10:00Z'), d('2016-03-27T11:00Z')]);
  check('laser clock: a flight\'s span is the nodes\' first to last, its middle the median of their middles', flown.start === d('2016-03-26T12:00Z') && flown.end === d('2016-03-27T11:00Z') && flown.nodes === 2 && flown.mids.length === 2 && (flown.mid === d('2016-03-27T10:00Z') || flown.mid === d('2016-03-26T13:00Z')) && flownOf([]) === null, JSON.stringify(flown));
  /* Two flights in one project, April 2016 and April 2018 (Ottawa County, MI): a span over two years would read "mixed"; piece by piece it is leaf-off. Half in July: mixed. */
  const two = flownOf([d('2016-04-15'), d('2016-04-15'), d('2016-04-16'), d('2018-04-20'), d('2018-04-21'), d('2018-04-21')]);
  const half = flownOf([d('2016-04-15'), d('2016-04-15'), d('2016-04-16'), d('2018-07-20'), d('2018-07-21'), d('2018-07-21')]);
  check('laser clock: two April flights two years apart read leaf-off piece by piece (the span alone would say mixed); an April and a July one, mixed',
    flightOf(null, two).season === 'off' && leafSeason(two.start, two.end) === 'mixed' && flightOf(null, half).season === 'mixed', `${flightOf(null, two).season} ${leafSeason(two.start, two.end)} ${flightOf(null, half).season}`);
  const unit = { start: d('2016-08-23'), end: d('2016-08-23'), season: 'on', ql: 'QL2' };
  const f = flightOf(unit, flown), fromCat = flightOf(unit, null), none = flightOf(null, null), agreeing = flightOf({ start: d('2016-03-20'), end: d('2016-03-30'), season: 'off' }, flown);
  check('laser clock: the points\' clock wins over a catalogue that says August for a March flight; the catalogue serves when the files keep no time; none gives null',
    f.season === 'off' && f.source === 'laser' && f.agree === false && f.catalogue.season === 'on' && f.ql === 'QL2' && fromCat.season === 'on' && fromCat.source === 'catalogue' && none === null && agreeing.agree === true, JSON.stringify({ f, fromCat, agreeing }));
}

{
  /* THIS YEAR AS IT IS (climate.js yearAsItIs; owner, 2026-10-15: "leaf drop should be determined by weather"). */
  const periods = [
    { startTime: '2026-10-15T00:00:00-04:00', isDaytime: false, temperature: 47, temperatureUnit: 'F' },
    { startTime: '2026-10-15T06:00:00-04:00', isDaytime: true, temperature: 63, temperatureUnit: 'F' },
    { startTime: '2026-10-15T18:00:00-04:00', isDaytime: false, temperature: 48, temperatureUnit: 'F' },
    { startTime: '2026-10-16T06:00:00-04:00', isDaytime: true, temperature: 59, temperatureUnit: 'F' },
    { startTime: '2026-10-16T18:00:00-04:00', isDaytime: false, temperature: 10, temperatureUnit: 'C' },
    { startTime: 'junk', temperature: 50 },
  ];
  const nw = nwsDailyMeans(periods);
  const f = (x) => ((x - 32) * 5) / 9;
  check('this year: NWS periods become daily means in C (the day\'s periods averaged; C left alone; junk dropped)',
    Object.keys(nw).join() === '20261015,20261016' && Math.abs(nw['20261015'] - (f(47) + f(63) + f(48)) / 3) < 1e-9 && Math.abs(nw['20261016'] - (f(59) + 10) / 2) < 1e-9, JSON.stringify(nw));
  const pushB = fromPush({ sessionId: 's', payload: [{ name: 'barometer', time: '1792266775049820000', values: { pressure: 990.4, relativeAltitude: 0.2 } }, { name: 'barometer', time: '1792266775549820000', values: { pressure: 990.6 } }, { name: 'light', time: '1792266775049820000', values: { lux: 100 } }] });
  const exB = fromExport({ 'Barometer.csv': 'time,seconds_elapsed,relativeAltitude,pressure\n1792266775049820000,0.2,0,990.388\n1792266775249820000,0.4,0.05,990.4' });
  const perS = baroPerSecond([[1000, 990.0, 0], [1500, 991.0, 0.2], [2100, 992.0, NaN]]);
  check('barometer: a push and an export give [t, hPa, relative altitude], one median per second', pushB.baro.length === 2 && pushB.baro[0][1] === 990.4 && pushB.baro[0][2] === 0.2 && pushB.baro[1][2] === null && exB.baro.length === 2 && near(exB.baro[1][1], 990.4, 1e-9) && perS.length === 2 && near(perS[0][1], 991, 1e-9) && perS[1][2] === null, JSON.stringify([pushB.baro, exB.baro, perS]));
  const obs = observedDays({ header: { fill_value: -999 }, properties: { parameter: { T2M: { 20261001: 15, 20261002: -999, 20261003: 16 } } } });
  check('this year: POWER\'s fill values are dropped', Object.keys(obs).join() === '20261001,20261003', JSON.stringify(obs));
  /* A typical year: a cosine, coldest Jan 20 (-5 C), warmest Jul 20 (23 C); the mean drops below 10 C about Oct 19. */
  const typical = Array.from({ length: 365 }, (_, k) => 9 - 14 * Math.cos(((k - 19) / 365) * 2 * Math.PI));
  const { leafCalendar } = await import('../public/shade/seasonal.js');
  const base = leafCalendar(typical);
  /* Observed Jan 1 - Oct 11 (day 283): typical plus 4 C through September, plus 6 C in October; a forecast Oct 15-21 at typical + 5. */
  const observed = {}, forecast = {};
  const ymd = (k) => { const d = new Date(Date.UTC(2026, 0, 1 + k)); return `${d.getUTCFullYear()}${String(d.getUTCMonth() + 1).padStart(2, '0')}${String(d.getUTCDate()).padStart(2, '0')}`; };
  for (let k = 0; k <= 283; k++) observed[ymd(k)] = typical[k] + (k >= 273 ? 6 : 4);
  for (let k = 287; k <= 293; k++) forecast[ymd(k)] = typical[k] + 5;
  const y = yearAsItIs(typical, observed, forecast, { today: new Date(Date.UTC(2026, 9, 14)) });
  const warm = leafCalendar(y.tMean, { typical });
  /* The anomaly is the last 14 observed days (Sep 28 - Oct 11), the latest weighing most: 3 at +4 (weights 1-3) and 11 at +6 (weights 4-14), 5.89; the days between the last observed one and the forecast carry it too. */
  const wAnom = (4 * (1 + 2 + 3) + 6 * (4 + 5 + 6 + 7 + 8 + 9 + 10 + 11 + 12 + 13 + 14)) / 105;
  check('this year: observed days replace the typical ones, the forecast follows, and the recent anomaly carries on fading (5.9 C at Oct 11, about 0.7 C by Nov 22)',
    y.through === 283 && y.forecastTo === 293 && Math.abs(y.anomaly - wAnom) < 0.01 && Math.abs(y.tMean[200] - (typical[200] + 4)) < 0.3 && Math.abs(y.tMean[290] - (typical[290] + 5)) < 0.5 && Math.abs((y.tMean[325] - typical[325]) - y.anomaly * Math.exp(-(325 - 283) / 20)) < 0.3,
    JSON.stringify({ through: y.through, forecastTo: y.forecastTo, anomaly: y.anomaly, d200: y.tMean[200] - typical[200], d290: y.tMean[290] - typical[290], d325: y.tMean[325] - typical[325] }));
  check('this year: a warm fall puts half the shade gone later than the typical year did, and a warm spring brings the leaves out earlier',
    warm.halfFall > base.halfFall + 7 && warm.out < base.out, `fall ${base.halfFall} -> ${warm.halfFall}; out ${base.out} -> ${warm.out}`);
  /* A warm spell: the year observed as typical through Feb 25 except Feb 10-20 at 16 C (over the 14.5 C green-up line), winter again after; the calendar must not green on it. */
  const spell = {}; for (let k = 0; k <= 55; k++) spell[ymd(k)] = k >= 40 && k <= 50 ? 16 : typical[k];
  const ySpell = yearAsItIs(typical, spell, {}, { today: new Date(Date.UTC(2026, 1, 27)) });
  const calSpell = leafCalendar(ySpell.tMean, { typical });
  const typ2 = typical.map((t, k) => (k >= 255 && k <= 265 ? 12 : t)); // a mild cold snap Sep 12-22 at 12 C (typical ~17), then typical until the real crossing in mid-October
  const calSnap = leafCalendar(typ2, { typical });
  /* A mild winter hovering at the line: the typical year's December-January lifted to graze 10 C (Dallas). */
  const hover = typical.map((t, k) => (k >= 330 || k <= 20 ? Math.max(t, 10.2 - 0.3 * Math.sin(k)) : t));
  const calHover = leafCalendar(hover, { typical });
  check('this year, by heat sums: a February warm spell moves green-up by days, not a month; a mild September cold snap brings the fall forward by days, not weeks; a winter that hovers at 10 C does not push the fall into January',
    calSpell.out <= base.out && calSpell.out >= base.out - 10 && calSnap.halfFall <= base.halfFall && calSnap.halfFall >= base.halfFall - 10 && calHover.halfFall < base.halfFall + 14, `out ${base.out} spell ${calSpell.out}; half fall ${base.halfFall} snap ${calSnap.halfFall} hover ${calHover.halfFall}`);
  check('this year, by heat sums: the typical year read against itself gives its own days', (() => { const c = leafCalendar(typical, { typical }); return c.out === base.out && c.halfFall === base.halfFall; })(), '');
  const none = yearAsItIs(typical, {}, {}, { today: new Date(Date.UTC(2026, 9, 14)) });
  check('this year: with nothing observed the year is the typical one', none.through === null && none.anomaly === 0 && Math.abs(none.tMean[100] - typical[100]) < 0.05, `${none.tMean[100]} ${typical[100]}`);
}


/* ------------------------------------------------------- the camera leash */
{
  const ring = [[-86, 43], [-86.002, 43], [-86.002, 43.001], [-86, 43.001], [-86, 43]]; // about 163 x 111 m
  const lot = { type: 'Feature', geometry: { type: 'Polygon', coordinates: [ring] } };
  const rings = outerRings(lot.geometry);
  check('leash: a point inside the lot is 0 m from it; one 10 m outside the west side is 10 m from it', nearestOnLot(-86.001, 43.0005, rings).d === 0 && near(nearestOnLot(-86.002 - 10 / (111320 * Math.cos(43 * Math.PI / 180)), 43.0005, rings).d, 10, 0.1), '');
  const far = pullBack({ lng: -86.01, lat: 43.0005, alt: 3000 }, rings);
  const d = nearestOnLot(far.lng, far.lat, rings).d;
  check('leash: a camera 650 m west and 3 km up comes back to 500 m from the line, 2 km up, due west of where it crossed', near(d, 500, 0.5) && far.alt === 2000 && near(far.lat, 43.0005, 1e-6), JSON.stringify({ d, far }));
  check('leash: a camera within 500 m and under 2 km is left alone; one within 500 m but too high only comes down', pullBack({ lng: -86.004, lat: 43.0005, alt: 1500 }, rings) === null && (() => { const f = pullBack({ lng: -86.004, lat: 43.0005, alt: 2500 }, rings); return f.alt === 2000 && f.lng === -86.004; })(), '');
  const z = zoomFloor(43, 600);
  /* At that zoom the camera is 1.5 x 600 px = 900 px over the center, 2000 m: 2.22 m per px. */
  const mPerPx = (2 * Math.PI * 6378137 * Math.cos(43 * Math.PI / 180)) / (512 * 2 ** z);
  check('leash: the zoom floor puts a straight-down camera over a 600 px map exactly 2 km up', near(1.5 * 600 * mPerPx, 2000, 1), `zoom ${z.toFixed(2)}, ${(1.5 * 600 * mPerPx).toFixed(0)} m`);
  check('leash: a point lot leashes to the point; a MultiPolygon gives its outer rings', outerRings({ type: 'Point', coordinates: [-86, 43] }).length === 1 && near(nearestOnLot(-86, 43.001, outerRings({ type: 'Point', coordinates: [-86, 43] })).d, 111.3, 0.5) && outerRings({ type: 'MultiPolygon', coordinates: [[ring], [ring]] }).length === 2, '');
}

/* -------------------------------------------------------------- the eraser */
{
  const g = gridOver([0, 0, 20, 20], 1, 0);
  check('eraser: a 1 m brush at a cell\'s center takes that cell alone; 3 m takes the 3 x 3 round it; 6 m at a corner of the grid is clipped to the 3 x 3 inside', cellsUnder(g, 5.5, 5.5, 1).join() === String(14 * 20 + 5) && cellsUnder(g, 5.5, 5.5, 3).length === 9 && cellsUnder(g, 0.2, 0.2, 6).length === 9, `${cellsUnder(g, 5.5, 5.5, 1)} ${cellsUnder(g, 5.5, 5.5, 3).length}`);
  const ringM = squareRing(g, 5, 5, 3).map((p) => toMerc(p));
  check('eraser: the cursor ring is the brush\'s square on the ground', ringM.length === 5 && near(ringM[0][0], 3.5, 1e-6) && near(ringM[2][1], 6.5, 1e-6), JSON.stringify(ringM));
  const e = new Erased(400);
  const a = e.erase([1, 2]), b = e.erase([2, 3]);
  e.end();
  e.erase([7]);
  const u1 = e.undo(), u2 = e.undo();
  check('eraser: cells already erased are not erased again; undo gives back the last stroke, then the one before; then nothing is erased', a.length === 2 && b.length === 1 && u1.cols.join() === '7' && u2.cols.join() === '1,2,3' && !e.any && e.mask.every((v) => !v), '');
  e.erase([4]); e.end(); e.erase([5]);
  check('eraser: clear gives back every stroke', e.clear().cols.sort().join() === '4,5' && e.count === 0, '');
  /* The branches brush: single blocks, in the same strokes as columns, undone together. */
  const eb = new Erased(400, 10);
  const c1 = eb.eraseCubes([5 * 10 + 3, 5 * 10 + 4, 5 * 10 + 3, -1, 4000]);
  eb.erase([7]); eb.end();
  eb.eraseCubes([9]); eb.end();
  check('eraser: blocks are erased once each and only inside the model; a stroke may hold blocks and columns; the list is sorted', c1.join() === '53,54' && eb.cubeCount === 3 && eb.count === 1 && eb.cubeList().join() === '9,53,54' && eb.any, `${c1} ${eb.cubeList()}`);
  const ub = eb.undo();
  check('eraser: undo puts the last stroke\'s blocks back; clear empties both masks', ub.cubes.join() === '9' && eb.cubeCount === 2 && eb.cubes[9] === 0 && eb.cubes[53] === 1 && (eb.clear(), !eb.any && eb.cubes[53] === 0 && eb.mask[7] === 0), '');
  /* The block under the finger: the first a ray from the camera meets. A
     column at cell (5, 5) with blocks 2-4 m and 12-15 m up, 1 m layers on
     flat ground; a second column at (8, 5) 0-20 m. */
  {
    const w = 20, h = 20, nz = 30, filled = new Set();
    for (const l of [2, 3, 12, 13, 14]) filled.add((5 * w + 5) * nz + l);
    for (let l = 0; l < 20; l++) filled.add((5 * w + 8) * nz + l);
    const opts = (taken) => ({ w, h, nz, taken, cubeAt: (k, z) => (z >= 0 && z < nz ? Math.floor(z) : -1), visible: (k, l) => filled.has(k * nz + l) });
    const above = rayHit([5.5, 5.5, 100], [5.5, 5.5, 0], opts());
    const low = rayHit([5.5, 30, 2.5], [5.5, 5.5, 2.5], opts());
    /* A tilted camera 20 m south and 20 m up, the finger on the crown at 13.5 m: the ground under the finger is 36 m behind the tree. */
    const tilted = rayHit([5.5, 25.5, 20], [5.5, 25.5 - 20 * 20 / 6.5, 0], opts());
    check('eraser ray: from above the top block of the column; from a low camera the low block facing it; aimed at the crown, not the ground behind it',
      above?.k === 5 * w + 5 && above.l === 14 && low?.k === 5 * w + 5 && low.l === 2 && tilted?.k === 5 * w + 5 && tilted.l >= 12, JSON.stringify([above, low, tilted]));
    const stop = rayHit([5.5, 5.5, 100], [5.5, 5.5, 0], opts(new Set([(5 * w + 5) * nz + 14])));
    const past = rayHit([5.5, 5.5, 100], [5.5, 5.5, 0], { ...opts(), visible: (k, l) => filled.has(k * nz + l) && l !== 14 });
    check('eraser ray: a block taken in this stroke stops the ray (one layer per stroke); once it is gone the next stroke reaches the one under it',
      stop === null && past?.l === 13, JSON.stringify([stop, past]));
    const side = rayHit([30, 5.5, 5.5], [0, 5.5, 5.5], opts());
    check('eraser ray: the nearer column hides the one behind it; a ray that misses the grid hits nothing', side?.k === 5 * w + 8 && rayHit([-10, -10, 5], [-20, -10, 5], opts()) === null, JSON.stringify(side));
    const t = brushTargets([0, -50, 50], [0, 0, 5], 3);
    const span = Math.max(...t.map((p) => p[0])) - Math.min(...t.map((p) => p[0]));
    check('eraser brush: about two rays a metre each way, spread across the line of sight around the hit', t.length === 36 && Math.abs(span - 2.5) < 1e-9 && t.every((p) => Math.abs(p[1] * 50 + (p[2] - 5) * -45) < 1e-9), String(span));
  }
}

/* ------------------------------------------------------------- fences */
{
  const F = await import('../public/shade/fences.js');
  const R = await import('../public/shade/rays.js');
  const { sunPath } = await import('../public/shade/sun.js');
  const deg = Math.PI / 180;
  check('fences: a solid fence passes nothing; spaced boards half the beam straight on and less at a slant; a shadowbox nothing straight on and a little at a slant',
    F.lightThrough('solid', 0) === 0 && F.lightThrough('spaced', 0) === 0.5 && F.lightThrough('spaced', 60 * deg) < 0.4 && F.lightThrough('spaced', 60 * deg) > 0.2
    && F.lightThrough('shadowbox', 0) === 0 && F.lightThrough('shadowbox', 60 * deg) > 0.05 && F.skyThrough('shadowbox') < 0.1 && F.skyThrough('spaced') > 0.3, '');
  const rec = F.fenceRecord({ line: [[-86.229, 43.0636], [-86.2285, 43.0636]], heightM: 1.83, style: 'spaced', material: 'vinyl', color: 'white' });
  check('fences: a record carries its light, wind and surface for the water map; a short line, an unknown build or a silly height is refused; kept records are rebuilt from their fields',
    rec.light.straight === 0.5 && rec.wind.porosity === 0.5 && rec.surface.solarReflectance === 0.7 && rec.surface.absorptance === 0.3 && Math.abs(F.fenceLengthM(rec) - 40.7) < 0.3
    && F.fenceRecord({ line: [[0, 0]], heightM: 2, style: 'solid', material: 'wood' }) === null && F.fenceRecord({ line: rec.line, heightM: 2, style: 'chainlink', material: 'wood' }) === null
    && F.fenceRecord({ line: rec.line, heightM: 9, style: 'solid', material: 'wood' }) === null
    && F.cleanFences([{ ...rec, light: { straight: 0.9 } }, null, { bad: 1 }])[0].light.straight === 0.5 && F.cleanFences([{ ...rec, light: 1 }]).length === 1, JSON.stringify(rec));
  /* A bare, flat 30 x 30 m grid at the equator (1 m cells), a 2 m solid fence along y = 15 from x = 5 to 25. */
  const w = 30, h = 30, nz = 10;
  const model = { grid: { cell: 1, lat: 0 }, w, h, nz, dz: 1, z0: 0, mu: new Float32Array(w * h * nz), ground: new Float32Array(w * h), top: 10 };
  const fenced = { ...model, fences: F.fencesOnGrid([F.fenceRecord({ line: [[5, 15], [25, 15]], heightM: 2, style: 'solid', material: 'vinyl', color: 'white' })], ([x, y]) => [x, y], () => 0, 1) };
  const sunS = [0, -Math.cos(30 * deg), Math.sin(30 * deg)];
  const pts = Float32Array.from([15, 17, 15, 18.5, 15, 13, 2, 17]); // 2 m south of it, 3.5 m south, 2 m north, and south but past its end
  const lit = R.sunlitNow(fenced, pts, sunS);
  check('fences in the light: with the sun 30 degrees up in the south, a 2 m fence shades 3.46 m north of it and nothing past its end or on its sunny side',
    lit[0] === 1 && lit[1] === 1 && lit[2] === 0 && lit[3] === 1 && R.sunlitNow(fenced, Float32Array.from([15, 12]), sunS)[0] === 0 && R.sunlitNow(fenced, Float32Array.from([15, 11.4]), sunS)[0] === 1, Array.from(lit).join());
  const sv0 = R.skyView(model, Float32Array.from([15, 16, 15, 14])), sv1 = R.skyView(fenced, Float32Array.from([15, 16, 15, 14]));
  check('fences in the light: a fence a metre away hides much of the sky on its side, and its white face gives some back',
    sv1[0] < sv0[0] - 0.1 && sv1[0] > 0.5 && sv1[1] < sv0[1] - 0.1, `${sv0[0].toFixed(3)} ${sv1[0].toFixed(3)}`);
  /* The March equinox at 40 N: the sun crosses the south, so the fence's south face is the lit one. */
  const m40 = { ...model, grid: { cell: 1 / Math.cos(40 * deg), lat: 40 } };
  const f40 = { ...m40, fences: F.fencesOnGrid([F.fenceRecord({ line: [[5, 15], [25, 15]], heightM: 2, style: 'solid', material: 'vinyl', color: 'white' })], ([x, y]) => [x, y], () => 0, 1) };
  const path = sunPath(40, 0, Date.UTC(2026, 2, 20, 12), 20);
  const p2 = Float32Array.from([15, 15.6, 15, 25]);
  const a = R.beamAndHours(m40, p2, path), b = R.beamAndHours(f40, p2, path);
  check('fences in the light: in front of a sunlit white fence the light rises above open ground (its reflection) while the hours of sun do not; far away nothing changes',
    b.share[0] > a.share[0] + 0.05 && Math.abs(b.hours[0] - a.hours[0]) < 0.01 && Math.abs(b.share[1] - a.share[1]) < 1e-6, `${a.share[0].toFixed(3)} -> ${b.share[0].toFixed(3)}`);
}

/* ------------------------------------------------------- soil temperature */
{
  const { soilFrames, trailingAverage, shadedSoil, tempBands, dayOfYmd, SOIL_SHADE_C_PER_MJ } = await import('../public/shade/soil.js');
  /* A northern year: coldest about Jan 25, warmest about Jul 26, 0 to 24 C. */
  const year = Array.from({ length: 365 }, (_, k) => 12 - 12 * Math.cos((2 * Math.PI * (k - 25)) / 365));
  const f = soilFrames(year);
  const kinds = f.map((x) => x.kind).join(',');
  const roundYear = [0, 1, 2, 3].map((i) => [...f.slice(i), ...f.slice(0, i)].map((x) => x.kind).join(','));
  const covered = f.reduce((n, x) => n + x.days.length, 0);
  const warming = f.find((x) => x.kind === 'warming'), warm = f.find((x) => x.kind === 'warm');
  check('soil frames: a northern year goes round cold, warming, warm, cooling, every day in exactly one frame, starting with the frame that holds 1 January',
    roundYear.includes('cold,warming,warm,cooling') && f.length === 4 && covered === 365 && new Set(f.flatMap((x) => x.days)).size === 365 && f[0].days.includes(0)
    && warming.rate > 0 && warm.days.includes(206) && f.every((x) => x.days.length >= 28), `${kinds} ${f.map((x) => `${x.start}-${x.end}`)}`);
  check('soil frames: a place whose soil hardly swings is one frame, steady all year; no data, no frames',
    soilFrames(year.map((v) => 20 + v / 10)).map((x) => x.kind).join() === 'steady' && soilFrames(null).length === 0 && soilFrames(year.slice(0, 300)).length === 0, '');
  const daily = { 20261015: 10, 20261016: 11, 20261017: 12, 20261018: 13, 20261019: 14, 20261020: 15, 20261021: 16 };
  const t = trailingAverage(daily);
  check('soil: the 5-day average is the last five days there are; too few or too spread out, none',
    t.mean === 14 && t.through === '20261021' && t.days.join() === '20261017,20261018,20261019,20261020,20261021'
    && trailingAverage({ 20261001: 1, 20261021: 2 }) === null && trailingAverage({ 20261001: 1, 20261005: 1, 20261010: 1, 20261015: 1, 20261021: 1 }) === null, JSON.stringify(t));
  /* Open ground 20 C under 40 mol a day (about 19.6 MJ); a spot getting a quarter of it has lost 30 mol, about 14.7 MJ. */
  check('soil: shade cools the soil by the sunlight it takes; full sun is the open ground; more light is never warmer than open',
    Math.abs(shadedSoil(20, 40, 10) - (20 - SOIL_SHADE_C_PER_MJ * 30 / 2.04)) < 1e-9 && shadedSoil(20, 40, 40) === 20 && shadedSoil(20, 40, 45) === 20, String(shadedSoil(20, 40, 10)));
  const b = tempBands(48.2, 53.7);
  check('soil: colour bands in whole degrees cover the range; a wide range takes wider steps',
    b.step === 1 && b.lo === 48 && b.hi === 54 && b.of(48.2) === 0 && b.of(53.7) === b.n - 1 && tempBands(40, 80).step === 10 && dayOfYmd('20261021') === 293, JSON.stringify(b));
  /* The route, outside IEMRE's maps: NASA's daily and hourly soil, the latest hour picked, fill values dropped. */
  const { soilNow, foldYear } = await import('../worker/src/shade.js');
  const urls = [];
  const fake = async (u) => {
    urls.push(u);
    if (u.includes('mesonet.agron.iastate.edu')) return new Response('not found', { status: 404 });
    const hourly = u.includes('/hourly/');
    const parameter = { TSOIL1: hourly ? { 2026102221: 15.9, 2026102222: 15.5, 2026102223: -999 } : { 20261020: 11.52, 20261021: 11.59, 20261022: -999 } };
    return new Response(JSON.stringify({ header: { fill_value: -999 }, properties: { parameter } }), { status: 200 });
  };
  const sn = await soilNow(151.2, -33.9, { fetchImpl: fake, now: new Date(Date.UTC(2026, 9, 26, 13)) });
  check('soil route: outside IEMRE, NASA\'s last year of daily soil and its latest hour, rounded, fill values dropped',
    sn.source === 'nasa' && sn.daily['20261021'] === 11.6 && !('20261022' in sn.daily) && sn.latest.c === 15.5 && sn.latest.t === Date.UTC(2026, 9, 22, 22)
    && urls.some((u) => /power.*daily.*start=20251026/.test(u)) && sn.trail === null, JSON.stringify(sn));
  /* Inside: IEMRE's days (the mean of the 4-inch high and low), its hours to now for the 120-hour average and the latest, ten years folded. */
  const now = Date.UTC(2026, 9, 26, 13);
  const ie = async (u) => {
    const m = /multiday\/(\d{4}-\d{2}-\d{2})\/(\d{4}-\d{2}-\d{2})/.exec(u);
    if (m) {
      const data = [];
      for (let t = Date.parse(m[1]); t <= Date.parse(m[2]); t += 86400000) data.push({ date: new Date(t).toISOString().slice(0, 10), soil4t_high_f: 59, soil4t_low_f: 41 });
      return new Response(JSON.stringify({ iemre_domain: 'conus', data }), { status: 200 });
    }
    const h = /hourly\/(\d{4}-\d{2}-\d{2})/.exec(u);
    if (h) {
      const data = Array.from({ length: 24 }, (_, i) => ({ valid_utc: new Date(Date.parse(h[1]) + i * 3600000).toISOString().slice(0, 16) + 'Z', soil4t_f: Date.parse(h[1]) + i * 3600000 <= now ? 50 + (i % 2) * 3.6 : 99 }));
      return new Response(JSON.stringify({ data }), { status: 200 });
    }
    return new Response('?', { status: 404 });
  };
  const si = await soilNow(-86.2284, 43.0637, { fetchImpl: ie, now: new Date(now) });
  check('soil route: inside IEMRE, its daily soil (10 C here), the last 120 hours to now averaged (11 C), the latest hour, and a typical year from ten years; forecast hours never count',
    si.source === 'iemre' && si.domain === 'conus' && si.daily['20261021'] === 10 && si.trail?.hours === 120 && si.trail.mean === 11 && si.trail.to === now
    && si.latest.t === now && si.typical?.length === 365 && si.typical.every((c) => c === 10), JSON.stringify({ ...si, daily: undefined, typical: si.typical?.slice(0, 3) }));
  check('soil route: a typical year needs every day of the year; one year folds, a gap leaves none',
    foldYear(Object.fromEntries(Array.from({ length: 365 }, (_, k) => [new Date(Date.UTC(2025, 0, 1 + k)).toISOString().slice(0, 10).replace(/-/g, ''), k % 2]))).length === 365
    && foldYear({ 20250101: 1 }) === null, '');
}

/* ------------------------------------------------------- the shade subdomain */
{
  const site = (await import('../shade-site/src/index.js')).default;
  const { shadePage, isShadePage } = await import('../worker/src/shade.js');
  const { pointAtShade, wranglerFor: shadeToml } = await import('./shade-prepare.js');
  const seen = [];
  const env = {
    LAWNMAP_HOST: 'lawnmap.example.org',
    LAWNMAP: { fetch: async (req) => { seen.push(['api', req.url, req.headers.get('Cookie')]); return new Response('{}', { status: 200 }); } },
    ASSETS: { fetch: async (req) => { seen.push(['asset', new URL(req.url).pathname]); return new Response('<html>', { status: 200, headers: { 'Content-Type': 'text/html' } }); } },
  };
  const get = (u, init) => site.fetch(new Request(u, init), env);
  const root = await get('https://shade.example.org/?map=abc');
  const old = await get('https://shade.example.org/shade.html?at=1,2&truth=x');
  const trees = await get('https://shade.example.org/shade-trees');
  const api = await get('https://shade.example.org/api/maps/one?id=7', { headers: { Cookie: 'lm_guest=g' } });
  const mod = await get('https://shade.example.org/shade/sun-ui.js');
  const other = await get('https://shade.example.org/mywork');
  const man = await get('https://shade.example.org/manifest.webmanifest');
  const manJson = await man.json().catch(() => null);
  check('shade subdomain: its own manifest, from its own host (the pages link /manifest.webmanifest)', man.status === 200 && manJson?.start_url === '/' && /manifest/.test(man.headers.get('Content-Type')) && manJson.icons.length === 3, JSON.stringify(manJson));
  check('shade subdomain: the map at /, the old names sent to the new ones with their query, /api/ to Lawn Mapper with the cookie, modules served, Lawn Mapper pages sent home',
    root.status === 200 && seen.some((x) => x[0] === 'asset' && x[1] === '/shade')
    && old.status === 301 && old.headers.get('Location') === 'https://shade.example.org/?at=1,2&truth=x'
    && trees.headers.get('Location') === 'https://shade.example.org/trees'
    && api.status === 200 && seen.some((x) => x[0] === 'api' && x[1] === 'https://lawnmap.example.org/api/maps/one?id=7' && x[2] === 'lm_guest=g')
    && mod.status === 200 && seen.some((x) => x[1] === '/shade/sun-ui.js')
    && other.status === 301 && other.headers.get('Location') === 'https://lawnmap.example.org/mywork', JSON.stringify(seen));
  const assets = { fetch: async () => new Response('page', { status: 200 }) };
  const up = await shadePage(new Request('https://lawnmap.example.org/shade?map=9'), new URL('https://lawnmap.example.org/shade?map=9'), { SHADE_HOST: 'shade.example.org', ASSETS: assets });
  const down = await shadePage(new Request('https://lawnmap.example.org/shade-log.html'), new URL('https://lawnmap.example.org/shade-log.html'), { ASSETS: assets });
  check('shade subdomain: Lawn Mapper sends its old shade pages there only when the deploy says it is up, and serves them itself otherwise',
    up.status === 301 && up.headers.get('Location') === 'https://shade.example.org/?map=9' && down.status === 200 && isShadePage('/shade-admin.html') && !isShadePage('/shade/sun-ui.js'), up.headers.get('Location'));
  check('shade subdomain: the build points the page\'s canonical at the subdomain, and its Worker reaches Lawn Mapper by a service binding',
    pointAtShade('<link rel="canonical" href="https://lawnmap.example.org/shade">', 'lawnmap.example.org', 'shade.example.org') === '<link rel="canonical" href="https://shade.example.org/">'
    && /service = "lawn-mapper"/.test(shadeToml('shade.example.org', 'lawnmap.example.org')) && /pattern = "shade.example.org"/.test(shadeToml('shade.example.org', 'lawnmap.example.org')), '');
}

/* --------------------------------------------------------------- the ground */
{
  /* A 20 x 20 m box of ground points on a 2% slope, one every 0.7 m with 3 cm of noise, a 6 m roof hole in the middle. */
  const g = gridOver([0, 0, 20 / mercScale(43), 20 / mercScale(43)], 1, 43);
  const pts = [];
  let seed = 7; const rnd = () => { seed = (seed * 48271) % 2147483647; return seed / 2147483647; };
  for (let y = 0.35; y < 20; y += 0.7) for (let x = 0.35; x < 20; x += 0.7) { if (x > 7 && x < 13 && y > 7 && y < 13) continue; pts.push([x, y, 100 + 0.02 * x + (rnd() - 0.5) * 0.06]); }
  const cols = { n: pts.length, x: Float32Array.from(pts, (p) => p[0] / mercScale(43)), y: Float32Array.from(pts, (p) => 20 / mercScale(43) - p[1] / mercScale(43)), z: Float32Array.from(pts, (p) => p[2]), cls: new Uint8Array(pts.length).fill(2), ret: new Uint8Array(pts.length).fill(1), nret: new Uint8Array(pts.length).fill(1), intensity: new Uint16Array(pts.length) };
  const gs = groundSurface(cols, g);
  const mid = 10 * g.w + 10, open = 3 * g.w + 3;
  const lowest = buildCanopy(cols, g, { ground: 'lowest' }).ground, smooth = buildCanopy(cols, g).ground;
  const rough = (a) => { const d = []; for (let y = 1; y < g.h - 1; y++) for (let x = 1; x < g.w - 1; x++) { const k = y * g.w + x; if (x > 7 && x < 13 && y > 7 && y < 13) continue; let s = 0; for (const [dx, dy] of [[1, 0], [-1, 0], [0, 1], [0, -1]]) s += a[(y + dy) * g.w + x + dx]; d.push(Math.abs(a[k] - s / 4)); } d.sort((u, v) => u - v); return d[d.length >> 1]; };
  check('ground: the smooth surface reads the slope to a centimetre, is NaN under the roof until inpainted, carries an error bar, and is smoother than the lowest return', near(gs.z[open], 100 + 0.02 * 3.5, 0.015) && Number.isNaN(gs.z[mid]) && Number.isFinite(inpaint(g, gs.z)[mid]) && gs.se[open] > 0 && gs.se[open] < 0.03 && gs.n[open] > 10 && rough(smooth) < rough(lowest) && near(smooth[open], lowest[open], 0.06), `${gs.z[open]} se ${gs.se[open]} n ${gs.n[open]} rough ${rough(smooth)} vs ${rough(lowest)}`);
  check('ground: groundOf fills every cell and keeps the raw surface with its holes', groundOf(cols, g).z.every(Number.isFinite) && Number.isNaN(groundOf(cols, g).raw[mid]), '');
}

/* ------------------------------------------------------------- the periods */
{
  /* A growing season Apr 10 (99) to Oct 20 (292), leaves half out May 5 (124) and half gone Oct 10 (282). */
  const season = []; for (let k = 99; k <= 292; k++) season.push(k);
  const cal = { halfOut: 124, halfFall: 282 };
  const before = periodDays(season, cal, 'beforeLeaves'), leaf = periodDays(season, cal, 'inLeaf'), after = periodDays(season, cal, 'afterLeaves');
  check('periods: before leaf-out runs from the season\'s start to half out, in leaf to half fallen, after leaf-fall to the season\'s end; the three make the season', before[0] === 99 && before.at(-1) === 123 && leaf[0] === 124 && leaf.at(-1) === 281 && after[0] === 282 && after.at(-1) === 292 && before.length + leaf.length + after.length === season.length && periodDays(season, cal, 'season').length === season.length, `${before.length} ${leaf.length} ${after.length}`);
  check('periods: without a calendar, or with leaves all year, only the season has days', periodDays(season, null, 'inLeaf').length === 0 && periodDays(season, { always: true }, 'beforeLeaves').length === 0 && periodDays(season, null, 'season').length === season.length, '');
  /* A warm place whose season wraps New Year (Nov to Mar off... here on all but Jun-Aug) and leaves out Mar 1 (59) to Nov 20 (323). */
  const wrap = []; for (let k = 0; k < 365; k++) if (k < 150 || k > 240) wrap.push(k);
  const wb = periodDays(wrap, { halfOut: 59, halfFall: 323 }, 'beforeLeaves'), wa = periodDays(wrap, { halfOut: 59, halfFall: 323 }, 'afterLeaves');
  check('periods: round New Year the bare run from leaf-fall to leaf-out is split at its middle: the half nearer leaf-out is "before", the rest "after"', wb.every((k) => k < 59 && k >= 9) && wb.length === 50 && wa.length === 51 && wa.filter((k) => k >= 323).length === 42 && wa.filter((k) => k < 9).length === 9, `${wb.length} ${wa.length}`);
  check('the growing season is counted from 20% growth potential', SEASON_GP === 0.2 && growthPotential(12, 'cool') > 0.2 && growthPotential(9, 'cool') < 0.2, `${growthPotential(12, 'cool')} ${growthPotential(9, 'cool')}`);
}

/* ----------------------------------------------------------- which grass */
{
  const year = (cold, warm) => Array.from({ length: 365 }, (_, k) => (cold + warm) / 2 - ((warm - cold) / 2) * Math.cos(((k - 15) / 365) * 2 * Math.PI));
  const mn = climateZone(year(-8, 22)), tx = climateZone(year(8, 29)), tn = climateZone(year(2, 26)), sf = climateZone(year(10, 18));
  check('grass: a Minneapolis year is cool-season, a Dallas year warm-season, a Nashville year the transition zone, a cool coast cool-season', mn.zone === 'cool' && tx.zone === 'warm' && tn.zone === 'transition' && sf.zone === 'cool', `${mn.zone} ${tx.zone} ${tn.zone} ${sf.zone}`);
  const pts = [5, 9, 13, 17, 21, 25, 30];
  const cool = rankGrasses(pts, 'cool'), both = rankGrasses(pts, 'transition');
  check('grass: the most shade-tolerant comes first and holds the most of the lawn; the transition zone lists both kinds', cool[0].id === 'finefescue' && cool[0].share > cool[cool.length - 1].share && cool.every((s) => s.season === 'cool') && both.some((s) => s.season === 'warm') && both.some((s) => s.season === 'cool'), cool.map((s) => `${s.id} ${s.share.toFixed(2)}`).join(', '));
  const expect = (id) => pts.filter((v) => v >= SPECIES.find((s) => s.id === id).dli).length / pts.length;
  check('grass: the shares are the points at or over each species\' lowest light', near(cool.find((s) => s.id === 'kbg').share, expect('kbg'), 1e-9) && near(rankGrasses(pts, 'warm').find((s) => s.id === 'bermuda').share, expect('bermuda'), 1e-9) && rankGrasses([], 'cool')[0].share === null, '');
  check('grass: the minimums as set: fine fescues about 7, tall fescue 9, ryegrass 20 and zoysia 14 (the owner\'s calls), Kentucky bluegrass 22-26, St. Augustine 11-16, bermudagrass 24-26', (() => { const d = (id) => SPECIES.find((s) => s.id === id).dli; return d('finefescue') >= 6 && d('finefescue') <= 8 && d('tallfescue') === 9 && d('rye') === 20 && d('zoysia') === 14 && d('kbg') >= 22 && d('kbg') <= 26 && d('staug') >= 11 && d('staug') <= 16 && d('bermuda') >= 24 && d('bermuda') <= 26 && d('finefescue') < d('tallfescue') && d('tallfescue') < d('kbg') && d('staug') < d('zoysia') && d('zoysia') < d('bermuda'); })(), '');
  /* The fallbacks: a sunny lawn (fine and tall fescue hold it) lists neither Poa; a dark one (only the fine fescues hold most of it) lists both. */
  const sunny = rankGrasses([18, 22, 26, 30], 'cool'), dark = rankGrasses([4, 6, 8, 9], 'cool');
  check('grass: rough and supina bluegrass are listed only when fewer than two regular grasses hold most of the lawn', !sunny.some((s) => s.fallback) && dark.some((s) => s.id === 'supina') && dark.some((s) => s.id === 'roughblue') && dark[0].id === 'supina' && !rankGrasses([4, 6], 'warm').some((s) => s.fallback), `${sunny.map((s) => s.id)} | ${dark.map((s) => s.id)}`);
  check('grass: every species names its source and kind, and the words for a share read right', SPECIES.every((s) => s.source && (s.season === 'cool' || s.season === 'warm') && s.dli < s.full) && shareWords(1) === 'all of it' && shareWords(0.6) === 'most of it' && shareWords(0) === 'none of it', '');
  /* The lawn by its light: the sunny part gets every grass, the sun-lovers first; a shady part only what takes it, the least tolerant first; the darkest part nothing. */
  const bands = grassBands([30, 26, 24, 12, 10, 8, 4, 3], 'cool');
  const sunB = bands[0], darkB = bands.at(-1), mid = bands.find((b) => b.lo === 9);
  check('grass bands: cut at the species\' lowest lights, brightest first, only bands with lawn in them', sunB.hi === Infinity && sunB.lo === 23 && sunB.n === 3 && darkB.lo === 0 && darkB.n === 2 && bands.every((b) => b.n > 0) && bands.map((b) => b.lo).join() === '23,9,7.5,0', JSON.stringify(bands.map((b) => [b.lo, b.hi, b.n])));
  check('grass bands: the sunny part lists every cool-season grass, Kentucky bluegrass first; the 9-20 band tall fescue first then fine fescue; the darkest band nothing', sunB.grasses[0].id === 'kbg' && sunB.grasses.length === 4 && mid.grasses.map((s) => s.id).join() === 'tallfescue,finefescue' && darkB.grasses.length === 0, `${sunB.grasses.map((s) => s.id)} | ${mid.grasses.map((s) => s.id)}`);
  const dim = grassBands([7.6, 7.8], 'cool');
  check('grass bands: rough and supina bluegrass appear only where fewer than two regular grasses hold', dim[0].lo === 7.5 && dim[0].grasses.map((s) => s.id).join() === 'finefescue,roughblue,supina' && !sunB.grasses.some((s) => s.fallback), dim[0].grasses.map((s) => s.id).join());
  const season = growingSeason(year(-8, 22), 'cool');
  const w = plantingWindow(season, 'cool');
  check('grass: cool-season planting is six to eight weeks before growth stops; warm-season early in its season; all year says so', /six to eight weeks before growth stops around/.test(w) && /early in the growing season/.test(plantingWindow(growingSeason(year(8, 29), 'warm'), 'warm')) && /late summer/.test(plantingWindow({ allYear: true, days: [] }, 'cool')) && plantingWindow({ days: [], start: null }, 'cool') === null, w);
}

/* A STEEP ROOF (structures.js): a gable 10 x 12 m rising 2 m a meter (about 63 degrees), every pulse back once off the shingles. Within a 1 m column its returns spread 2 m, so the flat-roof rule (1.5 m) misses it; nothing reaching the ground finds it. (An ordinary pitch spreads under 1.5 m a column and the flat rule takes it.) */
{
  const lat = 40, k = mercScale(lat);
  const grid = gridOver([0, 0, 40 / k, 40 / k], 1, lat);
  const pts = [];
  for (let e = 0.125; e < 40; e += 0.25) for (let n = 0.125; n < 40; n += 0.25) {
    const roof = e > 15 && e < 25 && n > 14 && n < 26;
    pts.push(roof ? [e, n, 104 + 10 - Math.abs(e - 20) * 2, 6] : [e, n, 100, 2]);
  }
  const cols = makeColumns(pts.length);
  pts.forEach(([e, n, z, c], i) => { cols.x[i] = e / k; cols.y[i] = n / k; cols.z[i] = z; cols.cls[i] = c; cols.ret[i] = 1; cols.nret[i] = 1; });
  const st = structuresFrom(cols, grid);
  const at = (e, n) => Math.floor(40 - n) * grid.w + Math.floor(e);
  let inside = 0, built = 0;
  for (let n = 15; n < 25; n++) for (let e = 16; e < 24; e++) { inside++; if (st.kind[at(e + 0.5, n + 0.5)] === BUILDING) built++; }
  check('structures: a steep roof is a building, by nothing getting through, though its returns spread over more than 1.5 m a column',
    built === inside && st.why[at(17.5, 20.5)] === 2 && st.kind[at(5, 5)] === NOTHING && st.counts.solidTree === 0, `${built} of ${inside}`);
}

/* LOW STRUCTURES AND WALLS (structures.js 6; owner, 2026-11-03: short structures drawn as trees; walls 2 ft in under the eaves). A sparse flight, 2 pulses a square meter: a shed 2.5 m tall, a stone wall 1.7 m tall and 1 m wide, a parked truck, a bare tree, and a spruce whose low skirt every pulse hits once. */
{
  const lat = 43, k = mercScale(lat);
  const grid = gridOver([0, 0, 60 / k, 60 / k], 1, lat);
  let seed = 5;
  const rnd = () => { seed = (seed * 16807) % 2147483647; return seed / 2147483647; };
  const pts = [];
  for (let e = 0.35; e < 60; e += 0.7) for (let n = 0.35; n < 60; n += 0.7) {
    const shed = e > 5 && e < 10 && n > 5 && n < 12, wall = e > 20 && e < 21 && n > 5 && n < 20, truck = e > 30 && e < 32.5 && n > 5 && n < 11;
    const rT = Math.hypot(e - 45, n - 15), rS = Math.hypot(e - 15, n - 45), rG = Math.hypot(e - 45, n - 45);
    /* A low, flat-topped crown (4.5 m) whose edge pulses each clip one twig at 3.5 m: the rise rule alone misses that edge. */
    if (rG < 3.5) { if (rnd() < 0.6) { pts.push([e, n, 104.5, 1, 1, 2], [e, n, 100, 2, 2, 2]); } else pts.push([e, n, 100, 2, 1, 1]); continue; }
    if (rG < 5) { pts.push([e, n, 103.5, 1, 1, 1]); continue; }
    if (shed) { pts.push([e, n, 102.5, 1, 1, 1]); continue; }
    if (wall) { pts.push([e, n, 101.7, 1, 1, 1]); continue; }
    if (truck) { pts.push([e, n, 101.8 + 0.4 * (e > 31.5), 1, 1, 1]); continue; }
    if (rT < 5) { if (rnd() < 0.5) { pts.push([e, n, 106 + rnd() * 8, 1, 1, 2], [e, n, 100, 2, 2, 2]); } else pts.push([e, n, 100, 2, 1, 1]); continue; }
    if (rS < 2) { pts.push([e, n, 112 - rS * 2, 1, 1, 1]); continue; }
    if (rS < 4) { pts.push([e, n, 101.5 + (4 - rS), 1, 1, 1]); continue; }
    pts.push([e, n, 100, 2, 1, 1]);
  }
  const cols = makeColumns(pts.length);
  pts.forEach(([e, n, z, c, r, nr], i) => { cols.x[i] = e / k; cols.y[i] = n / k; cols.z[i] = z; cols.cls[i] = c; cols.ret[i] = r; cols.nret[i] = nr; });
  /* The summer photo (naip.js): the trees green, the lawn less so, the shed, wall and truck not at all. */
  const photo = (greenAt) => Float32Array.from({ length: grid.w * grid.h }, (_, kk) => { const e = (kk % grid.w) + 0.5, n = 60 - (Math.floor(kk / grid.w) + 0.5); return greenAt(e, n); });
  const treeGreen = (e, n) => (Math.hypot(e - 45, n - 15) < 5.5 || Math.hypot(e - 15, n - 45) < 4.5 || Math.hypot(e - 45, n - 45) < 5.5 ? 0.55 : null);
  const green = photo((e, n) => treeGreen(e, n) ?? ((e > 5 && e < 10 && n > 5 && n < 12) || (e > 20 && e < 21 && n > 5 && n < 20) || (e > 30 && e < 32.5 && n > 5 && n < 11) ? 0.05 : 0.35));
  const st = structuresFrom(cols, grid, { green });
  const at = (e, n) => Math.floor(60 - n) * grid.w + Math.floor(e);
  const share = (e0, e1, n0, n1, want) => { let a = 0, b = 0; for (let n = n0; n < n1; n++) for (let e = e0; e < e1; e++) { b++; if (want.includes(st.kind[at(e + 0.5, n + 0.5)])) a++; } return a / b; };
  check('structures: a 2.5 m shed, a 1.7 m stone wall and a parked truck on a sparse flight are low structures, not trees',
    share(6, 9, 6, 11, [STRUCTURE, BUILDING]) > 0.8 && share(20, 21, 6, 19, [STRUCTURE]) > 0.8 && share(30, 32, 6, 10, [STRUCTURE]) > 0.8 && st.why[at(20.5, 12.5)] === 8,
    `shed ${share(6, 9, 6, 11, [STRUCTURE, BUILDING]).toFixed(2)} wall ${share(20, 21, 6, 19, [STRUCTURE]).toFixed(2)} truck ${share(30, 32, 6, 10, [STRUCTURE]).toFixed(2)}`);
  let ringStruct = 0;
  for (let n = 39; n < 51; n++) for (let e = 39; e < 51; e++) if (st.kind[at(e + 0.5, n + 0.5)] === STRUCTURE) ringStruct++;
  check('structures: the edge of a low crown, where each pulse clipped one twig, is not a ring of structures round it (owner, 2026-11-03)', ringStruct === 0, `${ringStruct} columns`);
  const { besideOf, kindOf: drawnKind } = await import('../public/shade/trees-ui.js');
  const besideKinds = Uint8Array.from([3, 0, 0, 0, 0, 0]);
  const bes = besideOf(besideKinds, null, 6, 1);
  const unk = Uint8Array.from([0, 1, 0, 0, 1, 0]);
  check('drawing: what the laser hit and no rule named is drawn brown as unknown, never left out and never a tree (owner, 2026-11-04)',
    bes[1] === 3 && drawnKind({ kind: besideKinds, unknown: unk, classified: true }, 1, false) === 'unknown' && drawnKind({ kind: besideKinds, unknown: unk, classified: false }, 4, false) === 'unknown' && drawnKind({ kind: besideKinds, unknown: unk, classified: true }, 0, false) === 'deciduous' && besideOf(Uint8Array.from([0, 0, 0]), Uint8Array.from([1, 0, 0]), 3, 1)[1] === 6 && drawnKind({ kind: Uint8Array.from([0, 0]), unknown: Uint8Array.from([1, 0]), beside: Uint8Array.from([0, 6]), classified: true }, 1, false) === 'unknown', `${[...bes]}`);
  check('structures: the bare tree stays a tree and the spruce\'s solid-looking skirt stays with its tree',
    share(43, 47, 13, 17, [STRUCTURE]) === 0 && share(12, 18, 42, 48, [STRUCTURE]) === 0 && st.kind[at(15.5, 45.5)] !== NOTHING, `${share(12, 18, 42, 48, [STRUCTURE])}`);
  const inLeaf = makeColumns(cols.n);
  for (const key of ['x', 'y', 'z', 'intensity', 'ret', 'nret', 'cls']) inLeaf[key].set(cols[key]);
  inLeaf.leaf.fill(2);
  check('structures: on a flight in leaf the single-echo test is not used (a crown in leaf stops pulses whole too)',
    structuresFrom(inLeaf, grid, { green }).counts.structure === 0);
  const oneReturn = makeColumns(cols.n);
  for (const key of ['x', 'y', 'z', 'intensity', 'ret', 'cls']) oneReturn[key].set(cols[key]);
  oneReturn.nret.fill(1); oneReturn.ret.fill(1);
  check('structures: nor on a flight that kept one return a pulse (nothing to tell a hard surface by)',
    structuresFrom(oneReturn, grid, { green }).counts.structure === 0);
  const bsq = new Uint8Array(4 * 4 * 4 * 4); // 2 x 2 columns at 2 pixels each: red 40 everywhere, NIR 120 in the first column only
  for (let i = 0; i < 16; i++) bsq[i] = 40;
  for (let r = 0; r < 4; r++) for (let c = 0; c < 4; c++) bsq[3 * 16 + r * 4 + c] = c < 2 ? 120 : 40;
  const nd = ndviFromBsq(bsq, 2, 2);
  check('naip: the photo\'s four planes become one vegetation index per column; an all-black frame is no photo',
    Math.abs(nd[0] - 0.5) < 1e-6 && Math.abs(nd[1]) < 1e-6 && Math.abs(nd[2] - 0.5) < 1e-6 && ndviFromBsq(new Uint8Array(64), 2, 2) === null, `${[...nd]}`);
  /* The one call (structuresFor) reads the photo itself: here a stand-in for the NAIP service built from the same green. */
  const bsqOf = (gv) => { const W = grid.w * 2, Hh = grid.h * 2, b = new Uint8Array(W * Hh * 4); for (let r = 0; r < Hh; r++) for (let c = 0; c < W; c++) { const g = gv[(r >> 1) * grid.w + (c >> 1)], p = r * W + c; b[p] = 50; b[3 * W * Hh + p] = Math.min(255, Math.round((50 * (1 + g)) / (1 - g))); } return b; };
  let calls = 0;
  /* The stand-in photo service: no frame from Planetary Computer (STAC answers 500), so the USGS mosaic is read. */
  const fakeNaip = async (u) => { calls++; if (u === STAC) return { ok: false, status: 500 }; return { ok: true, arrayBuffer: async () => bsqOf(green).buffer }; };
  const sfor = await structuresFor(cols, grid, { fetchFn: fakeNaip });
  const sfor2 = await structuresFor(cols, grid, { fetchFn: fakeNaip });
  check('structures: the one call reads the summer photo itself (once per lot) and judges as with it handed in',
    sfor.photo && sfor.counts.structure === st.counts.structure && sfor.kind.every((v, i) => v === st.kind[i]) && calls === 2 && sfor2.counts.structure === st.counts.structure, `${sfor.counts.structure} vs ${st.counts.structure}, ${calls} request(s)`);
  /* THE FRAME OF THE LIDAR'S YEAR (owner, 2026-11-04): STAC lists a 2018 and a 2022 frame covering the lot and a 2016 one that does not; the flight was 2017-11. */
  const big = { type: 'Polygon', coordinates: [[[-180, -85], [180, -85], [180, 85], [-180, 85], [-180, -85]]] };
  const tiny = { type: 'Polygon', coordinates: [[[0, 0], [0.0001, 0], [0.0001, 0.0001], [0, 0.0001], [0, 0]]] };
  const stacItems = [
    { id: 'f2022', properties: { datetime: '2022-09-08T00:00:00Z', gsd: 0.6 }, geometry: big },
    { id: 'f2018', properties: { datetime: '2018-07-06T00:00:00Z', gsd: 0.6 }, geometry: big },
    { id: 'f2016', properties: { datetime: '2016-07-27T00:00:00Z', gsd: 1 }, geometry: tiny },
  ];
  const pngOf = (gv) => { const W = grid.w * 2, Hh = grid.h * 2, png = new PngJs({ width: W, height: Hh }); for (let r = 0; r < Hh; r++) for (let c = 0; c < W; c++) { const g = gv[(r >> 1) * grid.w + (c >> 1)], o = (r * W + c) * 4; png.data[o] = Math.min(255, Math.round((50 * (1 + g)) / (1 - g))); png.data[o + 1] = 50; png.data[o + 2] = 40; png.data[o + 3] = 255; } return PngJs.sync.write(png); };
  const decodePng = async (buf) => { const png = PngJs.sync.read(Buffer.from(buf)); return { data: png.data, width: png.width, height: png.height }; };
  let cropUrl = null;
  const fakePc = async (u) => { if (u === STAC) return { ok: true, json: async () => ({ features: stacItems }) }; if (String(u).startsWith(CROP)) { cropUrl = u; const b = pngOf(green); return { ok: true, arrayBuffer: async () => b.buffer.slice(b.byteOffset, b.byteOffset + b.byteLength) }; } return { ok: false, status: 404 }; };
  const sYear = await structuresFor(cols, grid, { flownMs: Date.UTC(2017, 10, 1), fetchFn: fakePc, decodePng }); // a date of its own: a fresh photo request, not the cached one
  check('naip: with the flight\'s date the frame nearest it that covers the whole lot is read (2018, not 2022 nor the 2016 one that misses it), bands NIR,red,green, and the check comes out the same',
    /item=f2018/.test(cropUrl) && /4,1,2/.test(cropUrl) && sYear.photo && sYear.counts.structure === st.counts.structure, `${cropUrl && cropUrl.slice(0, 80)}; ${sYear.counts.structure} vs ${st.counts.structure}`);
  const ring = [[0.01, 0.01], [0.02, 0.01], [0.02, 0.02], [0.01, 0.02]];
  const its = stacItems.map((f) => ({ id: f.id, date: Date.parse(f.properties.datetime), gsd: f.properties.gsd, geometry: f.geometry }));
  check('naip: without a date the newest covering frame; a flight far from every frame takes the newest; no covering frame, none',
    pickFrame(its, ring).id === 'f2022' && pickFrame(its, ring, Date.UTC(2019, 5, 1)).id === 'f2018' && pickFrame(its, ring, Date.UTC(2005, 5, 1)).id === 'f2022' && pickFrame(its.filter((i) => i.id === 'f2016'), ring) === null && inPolygon([0.00005, 0.00005], tiny) && !inPolygon([1, 1], tiny), '');
  /* A FRAME UNDER SOLID CLOUD (core session, 2026-12-25): the nearest reads the same everywhere, so the next nearest is read. */
  const cloudy = async (clouds, { dead = [], flownMs }) => {
    const got = [], day = (id, d) => ({ id, properties: { datetime: d, gsd: 0.6 }, geometry: big });
    const items = [day('a', '2018-07-06T15:00:00Z'), day('a2', '2018-07-06T15:04:00Z'), day('b', '2019-07-06T00:00:00Z'), day('c', '2020-07-06T00:00:00Z'), day('d', '2021-07-06T00:00:00Z'), day('e', '2022-07-06T00:00:00Z')];
    const fetchFn = async (u) => {
      if (u === STAC) return { ok: true, json: async () => ({ features: items }) };
      const id = (/item=(\w+)/.exec(String(u)) || [])[1]; got.push(id);
      if (dead.includes(id)) throw new Error('timed out');
      const b = pngOf(clouds.includes(id) ? photo((e) => -0.28 + 0.0005 * e) : green);
      return { ok: true, arrayBuffer: async () => b.buffer.slice(b.byteOffset, b.byteOffset + b.byteLength) };
    };
    const g = await greenOver(grid, { flownMs, fetchFn, decodePng });
    return `${got.join('')}>${g?.frame?.id}`;
  };
  const month = (m) => ({ flownMs: Date.UTC(2018, m, 1) }); // a date of its own each, or the kept answer comes back
  const cl = [await cloudy([], month(0)), await cloudy(['a', 'a2'], month(1)), await cloudy(['a', 'a2'], { ...month(2), dead: ['b'] }), await cloudy(['a', 'a2', 'b', 'c', 'd', 'e'], month(3))];
  check('naip: a frame under solid cloud is passed over for the next nearest (not its neighbour of the same day), one that does not answer costs nothing, four are asked at most (the newest once the flight\'s own years are used up), and when all are alike the nearest stands',
    /^a2?>a2?$/.test(cl[0]) && /^a2?b>b$/.test(cl[1]) && /^a2?bc>c$/.test(cl[2]) && /^a2?bce>a2?$/.test(cl[3]) && !featureless(green) && featureless(photo(() => 0.3)), cl.join(' '));
  /* THE PHOTO UNDER COLUMNS MOVED ONTO THE MAP (core session, 2026-12-26): Planetary Computer's NAIP stands in NAD83, so the box asked for lies the datum's move away; columns left in the cloud's own frame, and the USGS mosaic, ask for their own box. */
  const g45 = gridOver([-1e7, 5.6e6, -1e7 + 60, 5.6e6 + 60], 1, 44.9), boxOf = (u) => /(?:item\/bbox\/|bbox=)([-\d.,]+)/.exec(u)[1].split(',').map(Number);
  const boxFor = async (o, dead = false) => { let got = null; await greenOver(g45, { flownMs: Date.UTC(2018, 5, 1), ...o, decodePng: async () => null, fetchFn: async (u) => { if (u === STAC) return { ok: true, json: async () => ({ features: dead ? [] : stacItems }) }; got = got || boxOf(String(u)); return { ok: false }; } }); return got; };
  const [bMap, bCloud, bUsgs] = [await boxFor({ onMap: true }), await boxFor({}), await boxFor({ onMap: true }, true)];
  const lat45 = fromMerc([-1e7, 5.6e6 + 30])[1], k45 = Math.cos((lat45 * Math.PI) / 180), off = bMap.map((v, i) => (v - bCloud[i]) * k45), mv = nad83Correction(lat45, fromMerc([-1e7 + 30, 5.6e6])[0], yearOf('2018-07-06'));
  check('naip: under columns moved onto the map the photo is asked for the datum\'s move away (east and south, about a meter); under the cloud\'s own columns, and of the USGS mosaic, the box itself',
    Math.abs(off[0] + mv.east) < 0.02 && Math.abs(off[1] + mv.north) < 0.02 && Math.abs(off[2] - off[0]) < 0.02 && off[0] > 0.3 && off[1] < -0.5 && Math.abs(bCloud[0] + 1e7) < 0.02 && Math.abs(bUsgs[0] - bCloud[0]) < 0.02 && Math.abs(bUsgs[3] - bCloud[3]) < 0.02,
    `${off.map((v) => v.toFixed(2))} against ${mv.east.toFixed(2)}, ${mv.north.toFixed(2)}`);
  check('datum: nadBox goes the other way from the move, in the map\'s stretched meters; a day is a decimal year', nadBox([0, 0, 10, 10], 60, { east: -1, north: 1 }).map((v) => +v.toFixed(6)).join() === '2,-2,12,8' && Math.abs(yearOf('2022-07-02') - 2022.5) < 0.01 && yearOf(Date.parse('2022-07-02')) === yearOf('2022-07-02') && yearOf('nothing') === 2015.5);
  const noPhoto = await structuresFor(cols, gridOver([0, 0, 61 / k, 60 / k], 1, lat), { fetchFn: async () => ({ ok: false }) });
  /* A STRAY THE SURVEY MISSED (owner, 2026-11-04): one return 46 m up over open lawn, class 1; and a real 25 m tree top with its crown under it. */
  const strayCols = makeColumns(cols.n + 14);
  for (const key of ['x', 'y', 'z', 'intensity', 'ret', 'nret', 'cls']) strayCols[key].set(cols[key]);
  const extra = [[5, 50, 146.5, 1], [6, 52, 140.9, 1], [30, 30, 125, 1], [30.4, 30.4, 122, 1], [30.2, 30.1, 118, 1], [30.1, 30.3, 110, 1], [25.5, 55.5, 113.3, 1], [5.5, 30.5, 105.3, 1], [5.6, 30.6, 104.2, 1], [7.5, 32.5, 113.8, 1], [57.5, 30.5, 124, 1], [57.6, 30.4, 116, 1], [57.4, 30.6, 108, 1], [57.5, 30.6, 103, 1]]; // a bird's two echoes; a tall tree's top four returns; a lone echo 13 m up alone in its cell; a 5 m shrub with an echo 13.8 m up 3 m away; a 24 m tree whose flight caught it at 24, 16, 8 and 3 m
  extra.forEach(([e, n, z, c], j) => { const i = cols.n + j; strayCols.x[i] = e / k; strayCols.y[i] = n / k; strayCols.z[i] = z; strayCols.cls[i] = c; strayCols.ret[i] = 1; strayCols.nret[i] = 1; });
  for (let i = 0; i < cols.n; i++) { const e = cols.x[i] * k, n = cols.y[i] * k; if (e >= 25 && e < 26 && n >= 55 && n < 56) strayCols.cls[i] = 7; } // that cell's own ground returns set aside: the stray is alone in it
  const nStray = flagStrays(strayCols, grid);
  check('structures: a bird\'s two echoes 41 and 46 m over open lawn, a lone echo 13 m up alone in its cell, and an echo 13.8 m over a 5 m shrub are flagged as the survey\'s high noise; a tall tree\'s top with its crown under it, and a 24 m tree caught at 8 m steps, are not',
    nStray === 4 && strayCols.cls[cols.n] === 18 && strayCols.cls[cols.n + 1] === 18 && strayCols.cls[cols.n + 6] === 18 && strayCols.cls[cols.n + 9] === 18 && strayCols.cls[cols.n + 2] === 1 && strayCols.cls[cols.n + 3] === 1 && strayCols.cls[cols.n + 7] === 1 && strayCols.cls[cols.n + 10] === 1 && strayCols.cls[cols.n + 11] === 1 && flagStrays(strayCols, grid) === 0, `${nStray} flagged; shrub ${strayCols.cls[cols.n + 7]}, echo over it ${strayCols.cls[cols.n + 9]}, 24 m tree top ${strayCols.cls[cols.n + 10]}`);
  check('structures: and the spruce\'s own top (a tree whose crown stands under it) is never a stray', structuresFrom(strayCols, grid, { green }).kind[at(15.5, 45.5)] !== NOTHING && [...strayCols.cls].filter((c) => c === 18).length === 4);
  check('structures: and when the photo service does not answer, no low structures', !noPhoto.photo && noPhoto.counts.structure === 0);
  const bare = structuresFrom(cols, grid);
  check('structures: with no summer photo no low structures are called (owner, 2026-11-04: no structures where there are none)',
    bare.counts.structure === 0 && st.counts.structure > 0);
  check('structures: and the wall the laser hit is then UNKNOWN, not nothing and not a tree: in the light as measured (owner, 2026-11-04)',
    bare.kind[at(20.5, 12.5)] === UNKNOWN && bare.why[at(20.5, 12.5)] === 9 && bare.counts.unknown > 0 && bare.kind[at(5.5, 50.5)] === NOTHING, `${bare.kind[at(20.5, 12.5)]}/${bare.why[at(20.5, 12.5)]}`);
  const scBare = seasonalCanopy(cols, buildCanopy(cols, grid));
  { const wk2 = at(20.5, 12.5), nz2 = scBare.muOff.length / (grid.w * grid.h); let same = true; for (let l = 0; l < nz2; l++) if (scBare.muOn[wk2 * nz2 + l] !== scBare.muOff[wk2 * nz2 + l]) same = false;
    check('seasons: an unknown column is kind 0 with the unknown mark, gets no leaves, and keeps the laser\'s own light', scBare.kind[wk2] === 0 && scBare.unknown[wk2] === 1 && same && scBare.counts.unknown > 0, `${scBare.kind[wk2]} ${scBare.unknown[wk2]}`); }
  const greenTruck = photo((e, n) => treeGreen(e, n) ?? ((e > 30 && e < 32.5 && n > 5 && n < 11) ? 0.6 : (e > 5 && e < 10 && n > 5 && n < 12) || (e > 20 && e < 21 && n > 5 && n < 20) ? 0.05 : 0.35));
  const gs = structuresFrom(cols, grid, { green: greenTruck });
  check('structures: a patch the photo shows green (a small tree that looks like a truck or a shed to the laser) is not a structure; the wall still is',
    share(30, 32, 6, 10, [STRUCTURE]) > 0.8 && (() => { let a = 0; for (let n = 6; n < 10; n++) for (let e = 30; e < 32; e++) if (gs.kind[at(e + 0.5, n + 0.5)] === STRUCTURE) a++; return a; })() === 0 && gs.kind[at(20.5, 12.5)] === STRUCTURE, '');
  check('structures: the green line is the property\'s own, halfway between its roofs and its trees in the same photo; none without trees to calibrate on',
    Math.abs(greenCut(Uint8Array.from([...Array(25).fill(1), ...Array(25).fill(2)]), Float32Array.from([...Array(25).fill(0.1), ...Array(25).fill(0.5)])) - 0.3) < 1e-6
      && greenCut(Uint8Array.from(Array(25).fill(1)), new Float32Array(25)) === null, '');
  const scModel = buildCanopy(cols, grid);
  const sc = seasonalCanopy(cols, scModel, { green });
  const wk = at(20.5, 12.5), nz = scModel.nz;
  let noLeaves = true, solidLow = false;
  for (let l = 0; l < nz; l++) {
    if (sc.muOn[wk * nz + l] !== sc.muOff[wk * nz + l]) noLeaves = false;
    const mid = scModel.z0 + (l + 0.5) * scModel.dz - scModel.ground[wk];
    if (mid > 0.5 && mid < 1.7 && sc.muOff[wk * nz + l] >= -Math.log(0.01) * 0.999) solidLow = true;
  }
  /* A low sun from the east across the wall, 1 m up just west of it: the wall stops it. */
  const across = transmittance({ ...scModel, mu: sc.muOn }, 21.5, 60 - 12.5, scModel.ground[at(21.5, 12.5)] + 1, [-Math.cos(0.2), 0, Math.sin(0.2)]);
  check('seasons: a low structure is kind 4, takes no leaves, and is solid from the grass up',
    sc.kind[wk] === 4 && sc.counts.structure > 0 && noLeaves && solidLow && across < 0.05, `kind ${sc.kind[wk]}, through the wall ${across.toFixed(3)}`);
  /* Walls: a 6 x 4 m roof on 1 m columns, at 0.25 m. */
  const mask = new Uint8Array(10 * 10);
  for (let y = 3; y < 7; y++) for (let x = 2; x < 8; x++) mask[y * 10 + x] = 1;
  const wl = wallsOf(mask, 10, 10);
  let wallN = 0, eaveN = 0;
  for (let i = 0; i < wl.walls.length; i++) { wallN += wl.walls[i]; eaveN += wl.eaves[i]; }
  /* Inside the walls: the roof less 2 ft all round, about (6 - 1.22) x (4 - 1.22) m. */
  const wallM2 = wallN * wl.cellM * wl.cellM;
  check('walls: under a roof the walls stand 2 ft in from its edge; the band outside them is eave',
    wl.cellM === 0.25 && Math.abs(wallM2 - (6 - 2 * 0.61) * (4 - 2 * 0.61)) < 3 && wallN + eaveN === 24 * 16 && WALL_INSET_M === 0.61, `${wallM2.toFixed(1)} m2 inside, ${(eaveN * 0.0625).toFixed(1)} m2 eave`);
}

/* THE FINISHED MODEL FILE (model-out.js; owner, 2026-11-04: one base set of 3D files). */
{
  const { finishedModel, modelBytes } = await import('../public/shade/model-out.js');
  const { unpackModel, modelUsable, columnAt } = await import('../public/lib/lidar-model.js');
  const lat = 43, k = mercScale(lat);
  const grid = gridOver([0, 0, 30 / k, 30 / k], 1, lat);
  const pts = [];
  for (let e = 0.25; e < 30; e += 0.5) for (let n = 0.25; n < 30; n += 0.5) {
    const roof = e > 4 && e < 10 && n > 4 && n < 10, r = Math.hypot(e - 20, n - 20);
    if (roof) pts.push([e, n, 104, 6, 1, 1]);
    else if (r < 4 && (e * 7 + n * 13) % 1 < 0.5) pts.push([e, n, 108 - r, 1, 1, 2], [e, n, 100, 2, 2, 2]);
    else pts.push([e, n, 100, 2, 1, 1]);
  }
  const cols = makeColumns(pts.length);
  pts.forEach(([e, n, z, c, r, nr], i) => { cols.x[i] = e / k; cols.y[i] = n / k; cols.z[i] = z; cols.cls[i] = c; cols.ret[i] = r; cols.nret[i] = nr; });
  const model = buildCanopy(cols, grid), season = seasonalCanopy(cols, model);
  const at = (e, n) => Math.floor(30 - n) * grid.w + Math.floor(e);
  const erasedMask = new Uint8Array(grid.w * grid.h); erasedMask[at(20.5, 20.5)] = 1;
  const fin = finishedModel({ model, season, cols, erasedMask, erasedCubes: [at(18.5, 20.5) * model.nz + 6], lidar: { url: 'u', name: 'n', epoch: 2018, shift: [0.1, 0.2], fit: null }, flown: { start: 1, mid: 2, end: 3 }, photo: { id: 'f', date: '2018-07-06', source: 'planetary-computer' }, basedOn: 'then' });
  const bytes = new Uint8Array(await modelBytes(fin));
  const back = await unpackModel(bytes);
  check('model file: sent gzipped, a small part of the raw size', bytes[0] === 0x1f && bytes[1] === 0x8b && bytes.byteLength < 0.5 * Object.values(back.arrays).reduce((a, x) => a + x.byteLength, 0), `${bytes.byteLength} bytes`);
  const { meta, arrays } = back;
  check('model file: the finished model round-trips through lidar-model.js, usable, with the grid, layers, lidar, photo and kind codes in its header',
    modelUsable(back) && meta.tool === 'shade' && meta.grid.w === grid.w && meta.layers.nz === model.nz && meta.lidar.flown.end === 3 && meta.photo.date === '2018-07-06' && meta.rule.kinds.BUILDING === 1 && meta.basedOn === 'then' && arrays.mu.length === grid.w * grid.h * model.nz && arrays.muOn.length === arrays.mu.length, JSON.stringify(Object.keys(arrays)));
  check('model file: a building column is BUILDING with its top; a tree column TREE; the erased column is NOTHING with its cubes emptied; the erased cube alone is empty; summer leaves only add',
    arrays.kind[at(7.5, 7.5)] === BUILDING && Math.abs(arrays.top[at(7.5, 7.5)] - 4) < 0.6 && arrays.kind[at(19.5, 20.5)] === TREE && arrays.kind[at(20.5, 20.5)] === 0 && Number.isNaN(arrays.top[at(20.5, 20.5)])
      && arrays.mu.subarray(at(20.5, 20.5) * model.nz, (at(20.5, 20.5) + 1) * model.nz).every((v) => v === 0) && arrays.mu[at(18.5, 20.5) * model.nz + 6] === 0 && meta.erased === 1
      && arrays.muOn.every((v, i) => v >= arrays.mu[i] - 1e-6) && Math.abs(arrays.top[at(2.5, 25.5)]) < 0.3 && columnAt(meta.grid, (7.5 / k) + grid.x0, grid.y1 - 22.5 / k) === at(7.5, 7.5),
    `kinds ${arrays.kind[at(7.5, 7.5)]} ${arrays.kind[at(19.5, 20.5)]} ${arrays.kind[at(20.5, 20.5)]}; roof top ${arrays.top[at(7.5, 7.5)]}; open top ${arrays.top[at(2.5, 25.5)]}; cube ${arrays.mu[at(18.5, 20.5) * model.nz + 6]}; erased col zero ${arrays.mu.subarray(at(20.5, 20.5) * model.nz, (at(20.5, 20.5) + 1) * model.nz).every((v) => v === 0)}; muOn>=mu ${arrays.muOn.every((v, i) => v >= arrays.mu[i] - 1e-6)}; columnAt ${columnAt(meta.grid, (7.5 / k) + grid.x0, grid.y1 - 22.5 / k)} vs ${at(7.5, 7.5)}`);
  /* OVERFLOW, NOT LOSS (owner, 2026-11-16): over the size the server takes, parts beside the main file; read back whole. */
  const { modelFiles, putModelFiles } = await import('../public/shade/model-out.js');
  const { loadModel, mergeOverflow } = await import('../public/lib/lidar-model.js');
  const whole = await unpackModel(bytes);
  const sameAs = (got) => Object.keys(whole.arrays).every((n) => got.arrays[n] && got.arrays[n].length === whole.arrays[n].length && got.arrays[n].every((v, i) => Object.is(v, whole.arrays[n][i])));
  const store = new Map();
  const fakeFetch = async (url, init = {}) => {
    const u = new URL(url, 'https://x'), key = u.searchParams.get('part') || '0';
    if (init.method === 'PUT') { store.set(key, new Uint8Array(init.body)); return new Response('{}', { status: 200 }); }
    return store.has(key) ? new Response(store.get(key), { status: 200 }) : new Response('{}', { status: 404 });
  };
  const over = await modelFiles(fin, { maxBytes: bytes.byteLength - 1 });
  const put1 = await putModelFiles(fakeFetch, '', 'm1', over);
  const back1 = await loadModel(fakeFetch, '/api/maps/model?id=m1&tool=shade');
  check('model file: over the size the server takes, the per-cube returns go to an overflow file, the main file fits, and read back with its parts nothing is missing',
    over.parts.length === 1 && over.main.byteLength <= bytes.byteLength - 1 && put1.ok && sameAs(back1) && back1.meta.joined === 1 && modelUsable(back1),
    `parts ${over.parts.length}; main ${over.main.byteLength} of ${bytes.byteLength}; same ${sameAs(back1)}`);
  store.clear();
  const cap = Math.ceil(bytes.byteLength / 6);
  const many = await modelFiles(fin, { maxBytes: cap });
  const mainMeta = (await unpackModel(many.main)).meta;
  await putModelFiles(fakeFetch, '', 'm2', many);
  const back2 = await loadModel(fakeFetch, '/api/maps/model?id=m2&tool=shade');
  const ptRuns = mainMeta.overflow.filter((o) => o.points).length;
  check('model file: far over, the points are split over as many overflow files as they need, each within the limit, and the whole model comes back exactly',
    ptRuns >= 2 && many.parts.every((p) => p.byteLength <= cap) && sameAs(back2) && back2.arrays.ptX.length === whole.arrays.ptX.length,
    `parts ${many.parts.length} (${ptRuns} of points), largest ${Math.max(...many.parts.map((p) => p.byteLength))} of ${cap}; same ${sameAs(back2)}`);
  /* What a fused file was made from goes with every PUT of it (X-Model-Made-From), and the main PUT's `at` comes back. */
  const sent = [];
  const hdrFetch = async (url, init = {}) => { sent.push([url, init.headers?.['X-Model-Made-From'] || null]); return new Response(JSON.stringify({ at: 'T1' }), { status: 200 }); };
  const putF = await putModelFiles(hdrFetch, '', 'm3', many, 'fused', { madeFrom: 'L|W|1' });
  check('model file: a fused file\'s PUTs (parts and main) carry what it was made from and go to file=fused; the server\'s write time comes back',
    sent.length === many.parts.length + 1 && sent.every(([u, h]) => /&file=fused/.test(u) && h === 'L|W|1') && putF.at === 'T1', `${sent.length} PUTs; at ${putF.at}`);
  const stale = await unpackModel(many.parts[0]);
  let refused = false;
  try { mergeOverflow(await unpackModel(many.main), [{ ...stale, meta: { ...stale.meta, overflowOf: 'an older save' } }]); } catch { refused = true; }
  check('model file: an overflow file from another save is refused, not joined', refused);

  /* WHAT THE LASER HIT IN THIS VERY METRE (the AR's blue walls, 2026-11-04): a
     sparse flight (one return a square metre, so every column is pooled with
     the 3 x 3 round it) with one trunk return 1.5 m up. mu gives the trunk's
     neighbours a low cube too; `returns` and `low` give it to the trunk alone. */
  const pts2 = [];
  for (let e = 0.5; e < 12; e += 1) for (let n = 0.5; n < 12; n += 1) pts2.push([e, n, 100, 2, 1, 1]);
  pts2.push([6.5, 6.5, 101.5, 1, 1, 2]);
  const cols2 = makeColumns(pts2.length);
  pts2.forEach(([e, n, z, c, r, nr], i) => { cols2.x[i] = e / k; cols2.y[i] = n / k; cols2.z[i] = z; cols2.cls[i] = c; cols2.ret[i] = r; cols2.nret[i] = nr; });
  const grid2 = gridOver([0, 0, 12 / k, 12 / k], 1, lat);
  const model2 = buildCanopy(cols2, grid2), season2 = seasonalCanopy(cols2, model2);
  const at2 = (e, n) => Math.floor(12 - n) * grid2.w + Math.floor(e);
  const cube = (j) => j * model2.nz + Math.floor((101.5 - model2.z0) / model2.dz);
  const own2 = (await unpackModel(await modelBytes(finishedModel({ model: model2, season: season2, cols: cols2 })))).arrays;
  const trunk = at2(6.5, 6.5), beside = at2(7.5, 6.5);
  check('model file: on a sparse flight the trunk\'s neighbour has a pooled low cube in mu but no return of its own; the trunk has one, its lowest 1.5 m up exactly',
    model2.mu[cube(beside)] > 0 && own2.returns[cube(beside)] === 0 && Number.isNaN(own2.low[beside]) && own2.returns[cube(trunk)] === 1 && Math.abs(own2.low[trunk] - 1.5) < 1e-3,
    `mu beside ${model2.mu[cube(beside)]}; returns beside ${own2.returns[cube(beside)]}, trunk ${own2.returns[cube(trunk)]}; low ${own2.low[trunk]}`);
  const er2 = (await unpackModel(await modelBytes(finishedModel({ model: model2, season: season2, cols: cols2, erasedCubes: [cube(trunk)] })))).arrays;
  check('model file: an erased cube takes its own returns with it', er2.returns[cube(trunk)] === 0 && Number.isNaN(er2.low[trunk]));
  /* Where in its metre a trunk stands (lowDx/lowDy; the AR's thin posts, 2026-11-05): one more return 1.2 m up,
     30 cm east and 30 cm south of a column's centre; the centred trunk reads 0, 0. */
  const cols3 = makeColumns(pts2.length + 1);
  [...pts2, [3.8, 6.2, 101.2, 1, 1, 1]].forEach(([e, n, z, c, r, nr], i) => { cols3.x[i] = e / k; cols3.y[i] = n / k; cols3.z[i] = z; cols3.cls[i] = c; cols3.ret[i] = r; cols3.nret[i] = nr; });
  const model3 = buildCanopy(cols3, grid2), season3 = seasonalCanopy(cols3, model3);
  const own3 = (await unpackModel(await modelBytes(finishedModel({ model: model3, season: season3, cols: cols3 })))).arrays;
  const off = at2(3.8, 6.2);
  check('model file: a trunk 30 cm east and 30 cm south of its column\'s centre reads +30, -30 cm; a centred one 0, 0; an empty column 0, 0',
    own3.lowDx instanceof Int16Array && own3.lowDx[off] === 30 && own3.lowDy[off] === -30 && own3.lowDx[trunk] === 0 && own3.lowDy[trunk] === 0 && own3.lowDx[at2(1.5, 1.5)] === 0,
    `off ${own3.lowDx[off]}, ${own3.lowDy[off]}; trunk ${own3.lowDx[trunk]}, ${own3.lowDy[trunk]}`);
  /* THE POINTS THEMSELVES (core session, 2026-11-06; the owner: "pass along all of that at the highest resolution
     possible"): every kept return, cleaned, with its column's kind; an erased column keeps only its ground. */
  const ptsP = [...pts2, [6.5, 6.5, 140, 1, 1, 1]]; // the trunk return from before, and one bird 40 m up
  const colsP = makeColumns(ptsP.length);
  ptsP.forEach(([e, n, z, c, r, nr], i) => { colsP.x[i] = e / k; colsP.y[i] = n / k; colsP.z[i] = z; colsP.cls[i] = c; colsP.ret[i] = r; colsP.nret[i] = nr; colsP.intensity[i] = 7; });
  flagStrays(colsP, grid2);
  const modelP = buildCanopy(colsP, grid2), seasonP = seasonalCanopy(colsP, modelP);
  const fp = await unpackModel(await modelBytes(finishedModel({ model: modelP, season: seasonP, cols: colsP, shift: [0.1, -0.2] })));
  const P = fp.arrays, mp = fp.meta.points;
  const tr = Array.from(P.ptZ).findIndex((z) => z === 10150);
  const colOf = (j) => Math.floor(P.ptY[j] / mp.cellYCm) * grid2.w + Math.floor(P.ptX[j] / mp.cellCm);
  check('model file: the points, cleaned: every return but the bird, the trunk return at its own column with its kind, return 1 of 2, intensity, shift applied',
    mp.n === pts2.length && P.ptX.length === mp.n && tr >= 0 && P.ptRet[tr] === ((1 << 4) | 2) && P.ptCls[tr] === 1 && P.ptI[tr] === 7 && P.ptKind[tr] === fp.arrays.kind[colOf(tr)]
      && Math.abs(P.ptX[tr] - Math.round((6.5 / k + 0.1 - grid2.x0) * 100)) <= 1 && Math.abs(P.ptY[tr] - Math.round((grid2.y1 - (6.5 / k - 0.2)) * 100)) <= 1 && !Array.from(P.ptZ).includes(14000),
    `n ${mp.n} of ${pts2.length}; trunk at ${tr}, ret ${P.ptRet[tr]}, kind ${P.ptKind[tr]} vs ${fp.arrays.kind[colOf(tr)]}`);
  const eM = new Uint8Array(grid2.w * grid2.h); eM[trunk] = 1;
  const fe = (await unpackModel(await modelBytes(finishedModel({ model: modelP, season: seasonP, cols: colsP, erasedMask: eM })))).arrays;
  check('model file: in an erased column the points above the ground go and its ground return stays',
    !Array.from(fe.ptZ).includes(10150) && fe.ptZ.length === pts2.length - 1);

  /* The ground's brightness (intensity/gIntens; core session, 2026-11-06, pavement edges for placing an AR walk):
     a strip of pavement (east of 8 m, intensity 200) beside grass (50); one grass column with two more ground
     returns (10 and 90) reads the median of 10, 50, 90; a cloud with no intensity writes neither array. */
  const pts4 = [...pts2, [2.3, 2.3, 100, 2, 1, 1], [2.7, 2.7, 100, 2, 1, 1]];
  const cols4 = makeColumns(pts4.length);
  pts4.forEach(([e, n, z, c, r, nr], i) => { cols4.x[i] = e / k; cols4.y[i] = n / k; cols4.z[i] = z; cols4.cls[i] = c; cols4.ret[i] = r; cols4.nret[i] = nr; cols4.intensity[i] = c !== 2 ? 999 : e > 8 ? 200 : 50; });
  cols4.intensity[pts2.length] = 10; cols4.intensity[pts2.length + 1] = 90;
  const model4 = buildCanopy(cols4, grid2), season4 = seasonalCanopy(cols4, model4);
  const f4 = await unpackModel(await modelBytes(finishedModel({ model: model4, season: season4, cols: cols4 })));
  const a4 = f4.arrays;
  check('model file: the ground\'s brightness per column: pavement 200, grass 50, a column of 10/50/90 reads 50 from 3 returns; the trunk\'s 999 is not ground; the lot median is in the header; no intensity, no arrays',
    a4.intensity instanceof Uint16Array && a4.intensity[at2(9.5, 5.5)] === 200 && a4.intensity[at2(4.5, 5.5)] === 50 && a4.intensity[at2(2.5, 2.5)] === 50 && a4.gIntens[at2(2.5, 2.5)] === 3 && a4.gIntens[at2(9.5, 5.5)] === 1
      && a4.intensity[trunk] === 50 && f4.meta.own.intensityMedian === 50 && !own2.intensity && !own2.gIntens,
    `pave ${a4.intensity?.[at2(9.5, 5.5)]}, grass ${a4.intensity?.[at2(4.5, 5.5)]}, mixed ${a4.intensity?.[at2(2.5, 2.5)]} from ${a4.gIntens?.[at2(2.5, 2.5)]}, trunk col ${a4.intensity?.[trunk]}, lot ${f4.meta.own?.intensityMedian}`);
}

/* THE BLOCK AROUND THE LOT (surround.js; core session, 2026-11-06, the AR's skyline). */
{
  const { surroundGrids, surroundBox } = await import('../public/shade/surround.js');
  const { finishedModel, modelBytes } = await import('../public/shade/model-out.js');
  const { unpackModel } = await import('../public/lib/lidar-model.js');
  const { walk } = await import('../public/shade/ept.js');
  const lat = 43, k = mercScale(lat);
  /* 60 x 60 m at a point a square meter: ground 100 m (class 2), a 10 x 10 m roof 8 m up from (30, 30), one bird 60 m up. */
  const pts = [];
  for (let e = 0.5; e < 60; e += 1) for (let n = 0.5; n < 60; n += 1) {
    if (e > 30 && e < 40 && n > 30 && n < 40) pts.push([e, n, 108, 6]); else pts.push([e, n, 100, 2]);
  }
  pts.push([10.5, 50.5, 160, 1]);
  const cols = makeColumns(pts.length);
  pts.forEach(([e, n, z, c], i) => { cols.x[i] = e / k; cols.y[i] = n / k; cols.z[i] = z; cols.cls[i] = c; cols.ret[i] = 1; cols.nret[i] = 1; });
  const box = [0, 0, 60 / k, 60 / k];
  const sur = surroundGrids(cols, box, lat);
  const at = (e, n) => Math.floor((60 - n) / 2) * sur.grid.w + Math.floor(e / 2);
  check('surround: 2 m cells; the ground 100 m, filled under the roof; the roof 8 m over it; the bird flagged, not a tower',
    sur.grid.w === 30 && Math.abs(sur.ground[at(5, 5)] - 100) < 1e-3 && Math.abs(sur.ground[at(35, 35)] - 100) < 1e-3 && Math.abs(sur.top[at(35, 35)] - 8) < 1e-3 && sur.top[at(10.5, 50.5)] < 1 && cols.cls[pts.length - 1] === 18,
    `w ${sur.grid.w}; ground ${sur.ground[at(5, 5)]}, under roof ${sur.ground[at(35, 35)]}; roof ${sur.top[at(35, 35)]}; bird cell ${sur.top[at(10.5, 50.5)]}`);
  const wide = surroundBox(box, lat, 100);
  check('surround: the box is 100 real meters wider each way', Math.abs((wide[2] - wide[0]) * k - 260) < 1e-6);
  /* in the model file, with its own grid in the header */
  const grid2 = gridOver([0, 0, 12 / k, 12 / k], 1, lat);
  const c2 = makeColumns(144);
  let i2 = 0; for (let e = 0.5; e < 12; e += 1) for (let n = 0.5; n < 12; n += 1, i2++) { c2.x[i2] = e / k; c2.y[i2] = n / k; c2.z[i2] = 100; c2.cls[i2] = 2; c2.ret[i2] = 1; c2.nret[i2] = 1; }
  const m2 = buildCanopy(c2, grid2), s2 = seasonalCanopy(c2, m2);
  const f = await unpackModel(await modelBytes(finishedModel({ model: m2, season: s2, cols: c2, surround: { ...sur, aroundM: 100 } })));
  const f0 = await unpackModel(await modelBytes(finishedModel({ model: m2, season: s2, cols: c2 })));
  check('surround: written as surroundGround / surroundTop with its grid in the header; absent until read',
    f.arrays.surroundGround?.length === sur.grid.w * sur.grid.h && f.arrays.surroundTop?.length === sur.grid.w * sur.grid.h && f.meta.surround.grid.w === 30 && f.meta.surround.cellM === 2 && f.meta.surround.aroundM === 100 && !f0.arrays.surroundGround && f0.meta.surround === null);
  /* ept.js walk: a depth limit keeps to the coarse levels (the surround's thin read) */
  const count = async () => 1;
  const all = await walk([0, 0, 0, 8, 8, 8], [0, 0, 8, 8], count, { maxDepth: 1, maxNodes: 5000 });
  check('ept: a depth limit of 1 reads the root and its 8 children only', all.length === 9 && all.every((n) => Number(n.key.split('-')[0]) <= 1), `${all.length} nodes`);
}

/* THE MODEL KEPT CURRENT (build.js, site.js, rebuild.js; core session, 2026-11-09: the AR rebuilds an out-of-date model). */
{
  const { SHADE_BUILD } = await import('../public/shade/build.js');
  const { siteFromSave, siteBounds, partFits } = await import('../public/shade/site.js');
  const { rebuildModel, NOT_IN_SHADE_MAP } = await import('../public/shade/rebuild.js');
  const { finishedModel, modelBytes } = await import('../public/shade/model-out.js');
  const { unpackModel } = await import('../public/lib/lidar-model.js');
  const lat = 43, k = mercScale(lat);
  const grid = gridOver([0, 0, 12 / k, 12 / k], 1, lat);
  const c = makeColumns(144);
  let i = 0; for (let e = 0.5; e < 12; e += 1) for (let n = 0.5; n < 12; n += 1, i++) { c.x[i] = e / k; c.y[i] = n / k; c.z[i] = 100; c.cls[i] = 2; c.ret[i] = 1; c.nret[i] = 1; }
  const m = buildCanopy(c, grid), s = seasonalCanopy(c, m);
  const fence = { line: [[-85.7, 42.78], [-85.6999, 42.78]], heightM: 1.8, style: 'solid', material: 'vinyl', color: 'white' };
  const f = await unpackModel(await modelBytes(finishedModel({ model: m, season: s, cols: c, fences: [fence, { line: [[0, 0]] }] })));
  check('rebuild: every saved model carries the build stamp and the person\'s fences (a broken one dropped)',
    Number.isInteger(SHADE_BUILD) && SHADE_BUILD >= 1 && f.meta.build === SHADE_BUILD && f.meta.fences.length === 1 && f.meta.fences[0].style === 'solid' && f.meta.fences[0].heightM === 1.8);
  const rec = { id: 'm1', address: 'x', lng: -85.7, lat: 42.78, at: '2026-11-09T00:00:00Z', parcel: { type: 'Polygon', coordinates: [[[-85.701, 42.779], [-85.699, 42.779], [-85.699, 42.781], [-85.701, 42.779]]] }, shapes: [], tools: { shade: { data: { fences: [fence], erased: [3], grid: { w: grid.w, h: grid.h, x0: grid.x0, y1: grid.y1, nz: m.nz } } } } };
  const site = siteFromSave(rec), b = siteBounds(site);
  check('rebuild: a saved map read as the page reads it (site.js): its parcel, bounds, and its edits fit only the grid they were made on',
    site.map.id === 'm1' && site.parcel?.type === 'Feature' && Math.abs(b[0] + 85.701) < 1e-9 && Math.abs(b[3] - 42.781) < 1e-9
      && partFits(rec.tools.shade.data, grid, m.nz) && !partFits(rec.tools.shade.data, gridOver([0, 0, 13 / k, 12 / k], 1, lat), m.nz) && !partFits(rec.tools.shade.data, grid, m.nz + 1));
  const fake = (body, status = 200) => async () => ({ ok: status < 300, status, json: async () => body });
  const never = await rebuildModel('m1', { fetchFn: fake({ map: rec }) });
  const gone = await rebuildModel('m1', { fetchFn: fake({}, 404) });
  check('rebuild: a map never opened in the shade map (no lidar kept) is not guessed at: it says so; a missing map says so',
    never.ok === false && never.why === NOT_IN_SHADE_MAP && /shade map/.test(never.words) && gone.ok === false && /not found/.test(gone.why), JSON.stringify(never));
}

/* THE LIDAR DRAWN AT 0.5 M (fine-view.js; owner, 2026-11-09: "I would like to change [the view] to .5m"). */
{
  const { fineCells, fineRuns, fineRing } = await import('../public/shade/fine-view.js');
  const lat = 43, k = mercScale(lat);
  const grid = gridOver([0, 0, 4 / k, 4 / k], 1, lat);
  /* A roof whose returns cover only the west half of one 1 m column (x 1.0-1.5), 6 m up; a branch 3.2 m up and one
     4.1 m up in another half meter; ground everywhere (it draws nothing). */
  const pts = [];
  for (let e = 0.1; e < 4; e += 0.25) for (let n = 0.1; n < 4; n += 0.25) pts.push([e, n, 100, 2]);
  for (let e = 1.05; e < 1.5; e += 0.1) for (let n = 2.05; n < 3; n += 0.1) pts.push([e, n, 106, 6]);
  pts.push([3.2, 0.7, 103.2, 1], [3.2, 0.7, 104.1, 1]);
  const cols = makeColumns(pts.length);
  pts.forEach(([e, n, z, c], i) => { cols.x[i] = e / k; cols.y[i] = n / k; cols.z[i] = z; cols.cls[i] = c; cols.ret[i] = 1; cols.nret[i] = 1; });
  const ground = new Float32Array(grid.w * grid.h).fill(100);
  const fc = fineCells(cols, grid, null, ground);
  const roofK = 1 * grid.w + 1, treeK = 3 * grid.w + 3;
  const runs = fineRuns(fc, { kindAt: (kk) => (kk === roofK ? 'roof' : 'deciduous') });
  const roofRuns = runs.filter((r) => r.k === roofK), treeRuns_ = runs.filter((r) => r.k === treeK);
  const westHalf = roofRuns.every((r) => fineRing(fc, r.fi)[0][0] * k < 1.5 + 1e-6);
  check('fine view: half-meter cells; a roof drawn only over the half meters its returns cover, solid from the ground to 6 m',
    fc.f === 2 && fc.W === 8 && roofRuns.length === 2 && westHalf && roofRuns.every((r) => r.base === 0 && Math.abs(r.top - 6.5) < 1e-9),
    `${roofRuns.length} roof cells, west half ${westHalf}, ${JSON.stringify(roofRuns.map((r) => [r.base, r.top]))}`);
  check('fine view: a tree drawn where its returns are, two half-meter blocks with air between; no ground drawn',
    treeRuns_.length === 2 && treeRuns_[0].base === 3 && treeRuns_[1].base === 4 && runs.length === 4, JSON.stringify(treeRuns_.map((r) => [r.base, r.top])));
  const hidden = fineRuns(fc, { kindAt: (kk) => (kk === roofK ? 'roof' : 'deciduous'), gone: (kk) => kk === treeK, roofs: false });
  const cutUp = fineRuns(fc, { kindAt: () => 'deciduous', cut: 3.5, cubeGone: (kk, over) => over > 6 });
  check('fine view: an erased column, buildings switched off, a cut and an erased block all hide what they should',
    hidden.length === 0 && cutUp.filter((r) => r.k === treeK).length === 1 && cutUp.filter((r) => r.k === roofK).length === 0, `${hidden.length}, ${cutUp.length}`);
}

/* WHICH LIDAR, OVER WHICH BOX, LINED UP HOW (lineup.js; shared by the page and the server's first build, 2026-11-11). */
{
  const { alignFrame, lotOf, lotDensity, modelBox, fitFrom, shiftFrom, MARGIN_M, MIN_DENSITY } = await import('../public/shade/lineup.js');
  const lat = 42.78, k = mercScale(lat);
  const site = { lat, lng: -85.7 };
  const bounds = [-85.7005, 42.7797, -85.6995, 42.7803];
  const frame = alignFrame(site, bounds);
  const { lot, lotM2 } = lotOf(bounds, lat);
  const box = modelBox(lot, frame, lat);
  check('lineup: the photo frame is centred on the lot, 1280 px, zoom 15-19; the box holds the lot plus the margin and the frame',
    Math.abs(frame.lng + 85.7) < 1e-9 && Math.abs(frame.lat - 42.78) < 1e-6 && frame.size === 1280 && frame.zoom >= 15 && frame.zoom <= 19
      && box[0] <= lot[0] - MARGIN_M / k + 1e-6 && box[3] >= lot[3] + MARGIN_M / k - 1e-6 && lotM2 > 0);
  const c = makeColumns(3); [[0, 0], [lot[0] + 1, lot[1] + 1], [lot[2] - 1, lot[3] - 1]].forEach(([x, y], i) => { c.x[i] = x; c.y[i] = y; });
  check('lineup: points over the lot counted per square meter', Math.abs(lotDensity(c, lot, lotM2) - 2 / lotM2) < 1e-12 && MIN_DENSITY === 0.5);
  const county = { fit: { east: 0.3, north: -0.2, confident: true } }, mapbox = { fit: { east: 1, north: 1, confident: true } };
  const f1 = fitFrom({ onCounty: county, onMapbox: mapbox, move: { east: 0.1, north: 0.1 } }), f2 = fitFrom({ onCounty: { error: 'x' }, onMapbox: mapbox });
  check('lineup: the county photo\'s match plus the editor\'s move wins; else Mapbox\'s; a loose match moves nothing',
    Math.abs(f1.east - 0.4) < 1e-12 && Math.abs(f1.north + 0.1) < 1e-12 && f2.east === 1
      && JSON.stringify(shiftFrom([1, 2], { east: 0.5, north: 0.5, confident: false }, lat)) === '[1,2]' && Math.abs(shiftFrom([0, 0], { east: k, north: 0, confident: true }, lat)[0] - 1) < 1e-12);
  /* An unsure county match: a lined-up county photo sits on Mapbox's ground, so Mapbox's confident match stands in; without a line-up it does not. */
  const unsure = { fit: { east: 0.9, north: 0.9, confident: false, why: 'loose' } };
  const f3 = fitFrom({ onCounty: unsure, onMapbox: mapbox, move: { east: 0.1, north: 0.1 }, linedUp: true });
  const f4 = fitFrom({ onCounty: unsure, onMapbox: mapbox, move: { east: 0.1, north: 0.1 }, linedUp: false });
  const f5 = fitFrom({ onCounty: unsure, onMapbox: { fit: { east: 1, north: 1, confident: false } }, linedUp: true });
  check('lineup: an unsure county match on a lined-up photo takes Mapbox\'s confident match (no line-up move added); without a line-up, or with Mapbox unsure too, the datum alone; the answer says which photo',
    f3.on === 'mapbox' && f3.confident && f3.east === 1 && f3.north === 1 && f4.on === 'county' && !f4.confident && f5.on === 'county' && !f5.confident && f1.on === 'county' && f2.on === 'mapbox',
    `f3 ${f3.on} ${f3.east}; f4 ${f4.on} ${f4.confident}; f5 ${f5.on}`);
}

/* THE SERVER'S SHADE BUILD FOR ADMIN SAVES (worker/src/shade-server-build.js; owner, 2026-11-11). */
{
  const { buildShadeOnServer } = await import('../worker/src/shade-server-build.js');
  const unbound = await buildShadeOnServer({}, { kind: 'user', id: 1 }, 'k', { base: 'https://x' });
  const noBase = await buildShadeOnServer({ SHADE_BUILDER: {} }, { kind: 'user', id: 1 }, 'k', {});
  check('server build: without the builder bound, or without the site origin, it says so and touches nothing',
    unbound.ok === false && /not bound/.test(unbound.why) && noBase.ok === false && /origin/.test(noBase.why));
  /* A fake database answering one map, flagged or not; the builder must never be called for an ordinary map. */
  const fakeEnv = (adminSave) => {
    let called = 0;
    const row = { key: 'k', user_id: 1, payload: JSON.stringify({ id: 'k', lng: -85.7, lat: 42.78, shapes: [], ...(adminSave ? { adminSave: true } : {}) }), updated_at: '2026-11-11', created_at: '2026-11-11' };
    const stmt = { bind: () => stmt, first: async () => row, all: async () => ({ results: [] }), run: async () => ({}) };
    return { env: { DB: { prepare: () => stmt }, SHADE_BUILDER: { fetch: async () => { called++; return new Response(JSON.stringify({ ok: false, why: 'test' })); } } }, calls: () => called };
  };
  const pub = fakeEnv(false), adm = fakeEnv(true);
  const rPub = await buildShadeOnServer(pub.env, { kind: 'user', id: 1 }, 'k', { base: 'https://x' });
  const rAdm = await buildShadeOnServer(adm.env, { kind: 'user', id: 1 }, 'k', { base: 'https://x' });
  check('server build: an ordinary map is refused before the builder is called; an admin save goes to it',
    rPub.ok === false && /admin saves only/.test(rPub.why) && pub.calls() === 0 && adm.calls() === 1, `${JSON.stringify(rPub)} / calls ${pub.calls()}, ${adm.calls()}; admin answer ${JSON.stringify(rAdm)}`);
}

/* A ROOF UNDER A CROWN (structures.js roofUnderCrown; the owner's admin save, 2026-11-12: a house under a big tree read
   as a solid tree). Two pulses a square meter. A 10 x 8 m roof 7 m up under a crown at 16-19 m: three pulses in four
   split (the branch first, the roof last), the rest end on the roof; none reaches the ground. A dense crown beside it,
   nothing through either, but its last echoes scattered from 3 to 12 m. */
{
  const { structuresOf, BUILDING, SOLID_TREE } = await import('../public/shade/structures.js');
  const lat = 43, k = mercScale(lat);
  const grid = gridOver([0, 0, 40 / k, 20 / k], 1, lat);
  const pts = [];
  let s = 1;
  const rnd = () => { s = (s * 16807) % 2147483647; return s / 2147483647; };
  for (let e = 0.25; e < 40; e += 0.5) for (let n = 0.25; n < 20; n += 1) {
    const roof = e > 4 && e < 14 && n > 6 && n < 14, crown = Math.hypot(e - 28, n - 10) < 6;
    if (roof) { if (rnd() < 0.75) { pts.push([e, n, 116 + 3 * rnd(), 1, 1, 2], [e, n, 107, 1, 2, 2]); } else pts.push([e, n, 107, 1, 1, 1]); }
    else if (crown) { pts.push([e, n, 112 + 4 * rnd(), 1, 1, 2], [e, n, 103 + 9 * rnd(), 1, 2, 2]); }
    else pts.push([e, n, 100, 2, 1, 1]);
  }
  const cols = makeColumns(pts.length);
  pts.forEach(([e, n, z, c, r, nr], i) => { cols.x[i] = e / k; cols.y[i] = n / k; cols.z[i] = z; cols.cls[i] = c; cols.ret[i] = r; cols.nret[i] = nr; });
  const model = buildCanopy(cols, grid);
  const at = (e, n) => Math.floor(20 - n) * grid.w + Math.floor(e);
  const on = structuresOf(cols, model), off = structuresOf(cols, model, { roofFloor: false });
  check('structures: a roof under a crown is a building (its last echoes stop on one flat surface); without the floor test it was a solid tree; a dense crown beside it stays a solid tree',
    on.kind[at(9, 10)] === BUILDING && on.why[at(9, 10)] === 10 && off.kind[at(9, 10)] === SOLID_TREE && on.kind[at(28, 10)] !== BUILDING,
    `roof ${on.kind[at(9, 10)]}/${on.why[at(9, 10)]} (was ${off.kind[at(9, 10)]}/${off.why[at(9, 10)]}); crown ${on.kind[at(28, 10)]}/${on.why[at(28, 10)]}`);
  /* Above that roof it is the tree: its height kept, leaves added there in summer and not below, drawn as a tree. */
  const season = seasonalCanopy(cols, buildCanopy(cols, grid));
  const kk = at(9, 10), m2 = buildCanopy(cols, grid), nz = m2.nz;
  const cubeAt = (over) => kk * nz + Math.floor((m2.ground[kk] + over - m2.z0) / m2.dz);
  const { fineCells, fineRuns } = await import('../public/shade/fine-view.js');
  const fc = fineCells(cols, grid, null, m2.ground);
  const runs = fineRuns(fc, { kindAt: (j) => (on.kind[j] === BUILDING ? 'roof' : 'deciduous'), roofTopAt: (j) => season.roofTop[j] }).filter((r) => r.k === kk);
  const { finishedModel, modelBytes } = await import('../public/shade/model-out.js');
  const { unpackModel } = await import('../public/lib/lidar-model.js');
  const file = (await unpackModel(await modelBytes(finishedModel({ model: m2, season, cols })))).arrays;
  check('structures: a roof under a crown keeps its roof height (7 m); the crown above takes summer leaves, the roof below and the air between none; drawn solid to the roof and as a tree above; the file\'s roof is 7 m, its top the crown\'s',
    Math.abs(on.roofTop[kk] - 7) < 0.05 && [16.5, 17.5, 18.5].some((h) => season.muOn[cubeAt(h)] > season.muOff[cubeAt(h)]) && season.muOn[cubeAt(3.5)] === season.muOff[cubeAt(3.5)] && season.muOn[cubeAt(11.5)] === season.muOff[cubeAt(11.5)]
      && runs.some((r) => r.kind === 'roof' && Math.abs(r.top - 7) < 0.6 && r.base === 0) && runs.some((r) => r.kind === 'deciduous' && r.base >= 7)
      && Math.abs(file.roof[kk] - 7) < 0.05 && file.top[kk] > 15 && Number.isNaN(file.roof[at(28, 10)]),
    `roofTop ${on.roofTop[kk]}; leaves ${[16.5, 17.5, 11.5].map((h) => season.muOff[cubeAt(h)].toFixed(2) + '->' + season.muOn[cubeAt(h)].toFixed(2)).join(' ')}; runs ${JSON.stringify(runs.map((r) => [r.kind, r.base, r.top]))}; file roof ${file.roof[kk]} top ${file.top[kk]}`);
}

/* A ROOF EDGE UNDER A CROWN (structures.js edgeUnderCrown; the owner's house, 2026-11-16: a crown touching the roof cut a
   notch out of the garage). Shaped on the model's own print of that corner: a roof 4.4-6 m up, single echoes at
   brightness ~8000; a crown at 7-9 m south of it whose pulses also reach the ground; along the eave, columns holding
   one or two single echoes at roof height and roof brightness. One more column holds a single echo at roof height as
   bright as leaves (20000): it stays a tree. */
{
  const { structuresOf, BUILDING, TREE } = await import('../public/shade/structures.js');
  const lat = 43, k = mercScale(lat);
  const grid = gridOver([0, 0, 20 / k, 16 / k], 1, lat);
  const pts = [];
  const add = (e, n, z, c, r, nr, I) => pts.push([e, n, z, c, r, nr, I]);
  for (let e = 0.25; e < 20; e += 0.5) for (let n = 0.25; n < 16; n += 0.5) {
    if (e > 4 && e < 16 && n > 10 && n < 16) add(e, n, 104.4 + (e - 4) * 0.13, 1, 1, 1, 7800 + ((e * 7 + n * 3) % 1) * 1200); // the roof, rising to the east
    else if (n > 5 && n <= 10 && e > 2 && e < 18) { if ((e + n) % 1 < 0.5) { add(e, n, 107.5 + ((e * 13 + n) % 1.5), 1, 1, 2, 9000 + ((e * 5) % 1) * 8000); add(e, n, 100.05, 2, 2, 2, 36000); } else add(e, n, 100, 2, 1, 1, 38000); } // the crown, the ground under it
    else add(e, n, 100, 2, 1, 1, 38000);
  }
  /* the eave under the crown: single echoes off the roof in the first two rows south of it (n 8-10), at roof brightness;
     the second row is turned only by a second pass (EDGE_PASSES is 1) */
  for (const e of [5.5, 6.5, 7.5, 8.5]) { add(e, 9.6, 104.3 + (e - 4) * 0.13, 1, 1, 1, 8100); add(e, 8.6, 104.1 + (e - 4) * 0.13, 1, 1, 1, 7600); }
  add(12.5, 9.6, 104.5 + 8.5 * 0.13, 1, 1, 1, 20000); // as bright as leaves: not a roof
  const cols = makeColumns(pts.length);
  pts.forEach(([e, n, z, c, r, nr, I], i) => { cols.x[i] = e / k; cols.y[i] = n / k; cols.z[i] = z; cols.cls[i] = c; cols.ret[i] = r; cols.nret[i] = nr; cols.intensity[i] = I; });
  const model = buildCanopy(cols, grid);
  const at = (e, n) => Math.floor(16 - n) * grid.w + Math.floor(e);
  const on = structuresOf(cols, model), off = structuresOf(cols, model, { edges: false });
  const eave = [5.5, 6.5, 7.5, 8.5].map((e) => at(e, 9.6)), second = [5.5, 6.5, 7.5, 8.5].map((e) => at(e, 8.6));
  const two = structuresOf(cols, model, { edges: { passes: 2 } });
  check('structures: a roof edge under a crown keeps its roof (single echoes at the roof\'s height and brightness), one column out (two when asked); the crown beyond and a leaf-bright echo stay trees; without the step they were trees',
    eave.every((j) => on.kind[j] === BUILDING && on.why[j] === 11) && eave.every((j) => off.kind[j] !== BUILDING) && second.every((j) => on.kind[j] === TREE && two.kind[j] === BUILDING && two.why[j] === 11)
      && on.kind[at(6.5, 6.5)] === TREE && on.kind[at(12.5, 9.6)] !== BUILDING && eave.every((j) => Math.abs(on.roofTop[j] - 4.5) < 0.8),
    `eave ${eave.map((j) => on.kind[j] + '/' + on.why[j]).join(' ')}; second ${second.map((j) => on.kind[j] + '|' + two.kind[j]).join(' ')}; off ${eave.map((j) => off.kind[j]).join('')}; crown ${on.kind[at(6.5, 6.5)]}; bright ${on.kind[at(12.5, 9.6)]}/${on.why[at(12.5, 9.6)]}; roofTop ${eave.map((j) => on.roofTop[j]?.toFixed(1)).join(' ')}`);
}

/* A DARK ROOF AMONG BRIGHT ONES (the owner's house, 2026-11-16, build 4: its roof's singles a median 8,427, the grid's
   buildings' 16,218, so a band from the whole grid, 11,162-29,790, turned no column of its eave). The same garage and
   crown as above, beside a big bright building (singles at 25,000) that outnumbers it: each building is judged by
   its own singles, so the eave turns; by the whole grid's, it did not. */
{
  const { structuresOf, BUILDING, TREE } = await import('../public/shade/structures.js');
  const lat = 43, k = mercScale(lat);
  const grid = gridOver([0, 0, 40 / k, 16 / k], 1, lat);
  const pts = [];
  const add = (e, n, z, c, r, nr, I) => pts.push([e, n, z, c, r, nr, I]);
  for (let e = 0.25; e < 20; e += 0.5) for (let n = 0.25; n < 16; n += 0.5) {
    if (e > 4 && e < 16 && n > 10 && n < 16) add(e, n, 104.4 + (e - 4) * 0.13, 1, 1, 1, 7800 + ((e * 7 + n * 3) % 1) * 1200);
    else if (n > 5 && n <= 10 && e > 2 && e < 18) { if ((e + n) % 1 < 0.5) { add(e, n, 107.5 + ((e * 13 + n) % 1.5), 1, 1, 2, 9000 + ((e * 5) % 1) * 8000); add(e, n, 100.05, 2, 2, 2, 36000); } else add(e, n, 100, 2, 1, 1, 38000); }
    else add(e, n, 100, 2, 1, 1, 38000);
  }
  for (let e = 20.125; e < 40; e += 0.25) for (let n = 0.125; n < 16; n += 0.25) {
    if (e > 22 && e < 38) add(e, n, 106, 1, 1, 1, 24000 + ((e * 4 + n * 4) % 2) * 1000); // the bright building
    else add(e, n, 100, 2, 1, 1, 38000);
  }
  for (const e of [5.5, 6.5, 7.5, 8.5]) add(e, 9.6, 104.3 + (e - 4) * 0.13, 1, 1, 1, 8100);
  const cols = makeColumns(pts.length);
  pts.forEach(([e, n, z, c, r, nr, I], i) => { cols.x[i] = e / k; cols.y[i] = n / k; cols.z[i] = z; cols.cls[i] = c; cols.ret[i] = r; cols.nret[i] = nr; cols.intensity[i] = I; });
  const model = buildCanopy(cols, grid);
  const at = (e, n) => Math.floor(16 - n) * grid.w + Math.floor(e);
  const own = structuresOf(cols, model), whole = structuresOf(cols, model, { edges: { perBuilding: false } });
  const eave = [5.5, 6.5, 7.5, 8.5].map((e) => at(e, 9.6));
  check('structures: a dark roof\'s eave under a crown beside a bright building: judged by its own roof\'s brightness it turns; by the whole grid\'s it did not; the bright building stays a building',
    eave.every((j) => own.kind[j] === BUILDING && own.why[j] === 11) && eave.every((j) => whole.kind[j] === TREE) && own.kind[at(30, 8)] === BUILDING && own.kind[at(6.5, 6.5)] === TREE,
    `own ${eave.map((j) => own.kind[j] + '/' + own.why[j]).join(' ')}; whole ${eave.map((j) => whole.kind[j]).join('')}; bright ${own.kind[at(30, 8)]}`);
}

/* A BRIGHT EDGE WITH NOTHING ABOVE IT (the owner's garage, east side, 2026-11-16, build 5: beside a roof 3.7 m up whose
   singles are ~7,000, a column of single echoes at 3.2-3.3 m twice as bright -- a gutter or fascia -- and a pulse
   through to the ground, so a tree; the brightness band kept it out). With nothing over the roof's height in the
   column there is no leaf to tell it from, so it turns; the same bright echo under a crown stays a tree. */
{
  const { structuresOf, BUILDING, TREE } = await import('../public/shade/structures.js');
  const lat = 43, k = mercScale(lat);
  const grid = gridOver([0, 0, 20 / k, 12 / k], 1, lat);
  const pts = [];
  const add = (e, n, z, c, r, nr, I) => pts.push([e, n, z, c, r, nr, I]);
  for (let e = 0.25; e < 20; e += 0.5) for (let n = 0.25; n < 12; n += 0.5) {
    if (e > 2 && e < 9 && n > 2 && n < 10) add(e, n, 103.7, 1, 1, 1, 6800 + ((e * 3 + n * 7) % 1) * 800); // the garage, flat at 3.7 m
    else if (e > 9 && e < 10 && n > 2 && n < 10) { if (n % 1 < 0.5) add(e, n, 103.6, 1, 1, 1, 7000); else { add(e, n, 103.6, 1, 1, 2, 7000); add(e, n, 100.02, 2, 2, 2, 36000); } } // its edge column, an eave (step 4)
    else if (!(e > 9 && e < 11 && n > 2 && n < 10)) add(e, n, 100, 2, 1, 1, 38000);
  }
  /* the east edge, x 10-11: at n 3-5 a bright single at 3.3 m and a pulse through to the ground; at n 7-9 the same under a crown at 7 m */
  for (const n of [3.5, 4.5, 5.5]) { add(10.3, n, 103.3, 1, 1, 1, 22000); add(10.7, n, 103.25, 1, 1, 2, 21000); add(10.7, n, 100.02, 2, 2, 2, 36000); }
  for (const n of [7.5, 8.5, 9.5]) { add(10.3, n, 103.3, 1, 1, 1, 22000); add(10.7, n, 107, 1, 1, 2, 12000); add(10.7, n, 100.02, 2, 2, 2, 36000); }
  const cols = makeColumns(pts.length);
  pts.forEach(([e, n, z, c, r, nr, I], i) => { cols.x[i] = e / k; cols.y[i] = n / k; cols.z[i] = z; cols.cls[i] = c; cols.ret[i] = r; cols.nret[i] = nr; cols.intensity[i] = I; });
  const model = buildCanopy(cols, grid);
  const at = (e, n) => Math.floor(12 - n) * grid.w + Math.floor(e);
  const on = structuresOf(cols, model), off = structuresOf(cols, model, { edges: { bareEdge: false } });
  const bare = [3.5, 4.5, 5.5].map((n) => at(10.5, n)), covered = [7.5, 8.5, 9.5].map((n) => at(10.5, n));
  check('structures: a bright single at a roof\'s edge height with nothing above it (a gutter), beside an eave, turns to building; under a crown the same echo stays a tree; with the brightness test alone it was a tree',
    bare.every((j) => on.kind[j] === BUILDING && on.why[j] === 11) && covered.every((j) => on.kind[j] === TREE) && bare.every((j) => off.kind[j] === TREE),
    `bare ${bare.map((j) => on.kind[j] + '/' + on.why[j]).join(' ')}; covered ${covered.map((j) => on.kind[j] + '/' + on.why[j]).join(' ')}; before ${bare.map((j) => off.kind[j]).join('')}`);
}

/* A HOLE IN A ROOF (structures.js roofHoles, why 12; owner, 2026-11-16: "yes"). A flat roof 4 m up with one 1 m column
   that holds no return at all, and a notch at its edge (roof on three sides): the hole becomes roof at its neighbours'
   height, solid in the light from the grass to the roof; the notch stays open. */
{
  const { structuresOf, BUILDING, NOTHING } = await import('../public/shade/structures.js');
  const lat = 43, k = mercScale(lat);
  const grid = gridOver([0, 0, 16 / k, 16 / k], 1, lat);
  const hole = (e, n) => Math.floor(e) === 7 && Math.floor(n) === 8, notch = (e, n) => Math.floor(e) === 11 && Math.floor(n) === 8;
  const pts = [];
  for (let e = 0.25; e < 16; e += 0.5) for (let n = 0.25; n < 16; n += 0.5) {
    if (hole(e, n) || notch(e, n)) continue; // no return at all
    if (e > 3 && e < 12 && n > 4 && n < 12) pts.push([e, n, 104, 1]); else pts.push([e, n, 100, 2]);
  }
  const cols = makeColumns(pts.length);
  pts.forEach(([e, n, z, c], i) => { cols.x[i] = e / k; cols.y[i] = n / k; cols.z[i] = z; cols.cls[i] = c; cols.ret[i] = 1; cols.nret[i] = 1; cols.intensity[i] = c === 1 ? 8000 : 38000; });
  const model = buildCanopy(cols, grid);
  const at = (e, n) => Math.floor(16 - n) * grid.w + Math.floor(e);
  const on = structuresOf(cols, model), off = structuresOf(cols, model, { holes: false });
  const season = seasonalCanopy(cols, buildCanopy(cols, grid));
  const kh = at(7.5, 8.5), { nz, dz, z0 } = model;
  const solid = [1.5, 2.5, 3.5].every((hgt) => season.muOff[kh * nz + Math.floor((model.ground[kh] + hgt - z0) / dz)] >= 4);
  check('structures: a 1 m column with no return inside a roof is roof (why 12) at its neighbours\' height and solid below it; a notch open on one side stays empty; without the step the hole was nothing',
    on.kind[kh] === BUILDING && on.why[kh] === 12 && Math.abs(on.roofTop[kh] - 4) < 0.1 && solid && on.kind[at(11.5, 8.5)] === NOTHING && off.kind[kh] === NOTHING,
    `hole ${on.kind[kh]}/${on.why[kh]} roof ${on.roofTop[kh]} solid ${solid}; notch ${on.kind[at(11.5, 8.5)]}; before ${off.kind[kh]}`);
}

/* THE LIGHT FROM THE FINISHED FILE (light-worker.js 'model'; the water session, 2026-11-16: every tool reads the shade
   map's finished model, none rebuilds the lidar). A roof and a crown, built from the points ('build') and from the
   file the shade map would save of the same canopy ('model'): the same sun hours, day and months, in leaf and out. */
{
  const { finishedModel, modelBytes } = await import('../public/shade/model-out.js');
  const lat = 43, k = mercScale(lat), box = [0, 0, 30 / k, 30 / k];
  const grid = gridOver(box, 1, lat);
  const pts = [];
  for (let e = 0.25; e < 30; e += 0.5) for (let n = 0.25; n < 30; n += 0.5) {
    const roof = e > 4 && e < 10 && n > 4 && n < 10, r = Math.hypot(e - 20, n - 20);
    if (roof) pts.push([e, n, 104, 6, 1, 1]);
    else if (r < 4 && (e * 7 + n * 13) % 1 < 0.5) pts.push([e, n, 108 - r, 1, 1, 2], [e, n, 100, 2, 2, 2]);
    else pts.push([e, n, 100, 2, 1, 1]);
  }
  const cols = makeColumns(pts.length);
  pts.forEach(([e, n, z, c, r, nr], i) => { cols.x[i] = e / k; cols.y[i] = n / k; cols.z[i] = z; cols.cls[i] = c; cols.ret[i] = r; cols.nret[i] = nr; });
  const model = buildCanopy(cols, grid), season = seasonalCanopy(cols, model, { classify: true });
  const bytes = await modelBytes(finishedModel({ model, season, cols }));
  const got = [];
  globalThis.self = { postMessage: (msg) => got.push(msg) };
  await import('../public/shade/light-worker.js?model-test');
  const ask = async (msg) => { got.length = 0; self.onmessage({ data: msg }); for (let i = 0; i < 200 && !got.some((g) => g.type === 'built' || g.type === 'error' || g.type === msg.type); i++) await new Promise((r) => setTimeout(r, 10)); return got.find((g) => g.type !== 'progress'); };
  const tMean = Array.from({ length: 365 }, (_, d) => 10 - 14 * Math.cos(2 * Math.PI * (d - 15) / 365));
  const base = { lat, lng: -85, heightM: 0, canopy: 'seasonal', tMean };
  const day = Date.UTC(2025, 6, 1, 12), dayW = Date.UTC(2025, 0, 15, 12);
  const a = await ask({ ...base, type: 'build', cols, box, shift: null, flight: 'off' });
  const aDay = await ask({ type: 'day', dayMs: day }), aWin = await ask({ type: 'day', dayMs: dayW }), aMon = await ask({ type: 'months', year: 2025 });
  const b = await ask({ ...base, type: 'model', bytes });
  const bDay = await ask({ type: 'day', dayMs: day }), bWin = await ask({ type: 'day', dayMs: dayW }), bMon = await ask({ type: 'months', year: 2025 });
  const maxDiff = (p, q) => { let d = 0; for (let i = 0; i < p.length; i++) d = Math.max(d, Math.abs(p[i] - q[i])); return d; };
  const monDiff = Math.max(...aMon.rows.map((r, i) => Math.abs(r.sunHours - bMon.rows[i].sunHours)));
  const kindsSame = a.kinds.every((v, i) => v === b.kinds[i]);
  check("light worker: the finished file gives the same light as the points ('model' against 'build'): sun hours (shaded and open alike) in July and January and the months within 0.05 h, the same kinds, seasonal both ways",
    a.type === 'built' && b.type === 'built' && a.canopy === 'seasonal' && b.canopy === 'seasonal' && aDay.sunHours.length === bDay.sunHours.length
      && Math.min(...aDay.sunHours) < Math.max(...aDay.sunHours) - 2 && maxDiff(aDay.sunHours, bDay.sunHours) < 0.05 && maxDiff(aWin.sunHours, bWin.sunHours) < 0.05 && monDiff < 0.05 && kindsSame,
    `${a.type}/${b.type} ${a.canopy}/${b.canopy}${b.message ? ' ' + b.message : ''}; July ${aDay.sunHours && bDay.sunHours ? maxDiff(aDay.sunHours, bDay.sunHours).toFixed(3) : '-'}; January ${aWin.sunHours && bWin.sunHours ? maxDiff(aWin.sunHours, bWin.sunHours).toFixed(3) : '-'}; months ${monDiff?.toFixed?.(3)}; kinds same ${kindsSame}`);
  delete globalThis.self;
}

/* THE LIDAR REFINED BY A YARD WALK (fuse.js; owner, 2026-11-23). A 30 m lot: a tree the lidar caught 1.5 m west of
   where the walk saw its trunk and low crown, a hedge the lidar never saw, a roof the walk saw a plant over. */
{
  const { fuseModel, PLANT_MU } = await import('../public/shade/fuse.js');
  const { toMerc: tm, fromMerc: fm } = await import('../public/shade/ept.js');
  const lat = 43, k = mercScale(lat), [bx, by] = tm([-85, lat]);
  const g = gridOver([bx, by, bx + 30 / k, by + 30 / k], 1, lat);
  const W = g.w, H = g.h, nz = 15, z0 = 98, dz = 1;
  const ground = new Float32Array(W * H).fill(100), kind = new Uint8Array(W * H), mu = new Float32Array(W * H * nz);
  const colAt = (e, n) => Math.floor(H - n) * W + Math.floor(e);
  for (let e = 0.5; e < 30; e++) for (let n = 0.5; n < 30; n++) {
    const c = colAt(e, n);
    if (Math.hypot(e - 10, n - 15) <= 3) { kind[c] = 2; for (let z = 1.5; z <= 9; z++) mu[c * nz + Math.floor(100 + z - z0)] = 1.0; }
    if (e > 20 && e < 26 && n > 3 && n < 9) { kind[c] = 1; for (let z = 0; z < 5; z++) mu[c * nz + Math.floor(100 + z + 0.5 - z0)] = 4.6; }
  }
  const lidar = { meta: { v: 1, at: 'L', grid: { w: W, h: H, x0: g.x0, y1: g.y1, cell: g.cell, cellY: g.cellY || g.cell, lat }, layers: { z0, dz, nz }, fences: [] }, arrays: { ground, kind, mu, muOn: Float32Array.from(mu) } };
  const lidarBefore = Float32Array.from(mu);
  const origin = fm([g.x0, g.y1 - H * (g.cellY || g.cell)]);
  const cm = 0.3048, boxes = [];
  for (let i = 0; i < 100; i++) for (let j = 0; j < 100; j++) {
    const e = (i + 0.5) * cm, n = (j + 0.5) * cm;
    if (Math.hypot(e - 11.5, n - 15) <= 3) boxes.push([i, j, 15, 40]);
    if (e > 2 && e < 6 && n > 24 && n < 25) boxes.push([i, j, 0, 15]);
    if (e > 21 && e < 23 && n > 4 && n < 6) boxes.push([i, j, 10, 30]);
  }
  const out = fuseModel(lidar, { cellM: cm, boxes, walk: 'w1', at: 'A' }, origin);
  const w = out.meta.grid.w, fAt = (e, n) => Math.floor((H - n) * 2) * w + Math.floor(e * 2), L = (z) => Math.floor(100 + z - z0);
  const m = out.arrays.mu;
  const mv = out.meta.fused.moved[0];
  check('fuse: the walk moves a lidar tree to where it saw the trunk and low crown (1.5 m east), the whole tree, above the walk\'s reach too',
    out.meta.fused.moved.length === 1 && Math.abs(mv.east - 1.5) < 0.01 && Math.abs(mv.north) < 0.01 && m[fAt(11.5, 15) * nz + L(6)] === 1 && m[fAt(7.25, 15) * nz + L(6)] === 0 && m[fAt(14.25, 15) * nz + L(6)] === 1,
    JSON.stringify(out.meta.fused.moved));
  check('fuse: a hedge the lidar never saw is added at a shrub\'s density for the share of the cell it fills; a plant over a roof is not, and the roof is the lidar\'s; the grid is half a metre',
    m[fAt(4, 24.5) * nz + L(1)] > 0 && m[fAt(4, 24.5) * nz + L(1)] <= PLANT_MU && out.arrays.kind[fAt(4, 24.5)] === 2 && Math.abs(m[fAt(22, 5) * nz + L(2)] - 4.6) < 1e-3 && out.arrays.kind[fAt(22, 5)] === 1 && w === 2 * W,
    `hedge ${m[fAt(4, 24.5) * nz + L(1)]}; roof ${m[fAt(22, 5) * nz + L(2)]}`);
  /* The light kept: where the walk saw part of a lidar cube, the cube's mean density is the lidar's. */
  const cubeMean = (e, n, z) => { let s = 0; for (const [a, b] of [[0.25, 0.25], [0.75, 0.25], [0.25, 0.75], [0.75, 0.75]]) s += m[fAt(e + a, n + b) * nz + L(z)]; return s / 4; };
  const kept = [[11, 15, 3], [12, 16, 2], [10, 14, 3]].map(([e, n, z]) => cubeMean(e, n, z));
  const worst = Math.max(...kept.map((v) => Math.abs(v - 1)));
  check('fuse: inside a lidar cube the walk only moves the density to where it saw plant; the cube\'s mean, the light it stops, is the lidar\'s', worst < 1e-5, kept.map((v) => v.toFixed(3)).join(' '));
  check('fuse: the lidar file is not written', mu.every((v, i) => v === lidarBefore[i]) && lidar.meta.grid.w === W);

  /* THE WALKS' ROOF EDGES (plants.roofEdges, docs/MAPS.md; core session, 2026-12-28; docs/TWIN-TUNING.md 6.87) are lines to be drawn, and the fusing knows nothing of them: a record with them and one without give
     one fused file, byte for byte, sent by the scan page's own road (fuse-walk.js) as it stands. An edge right over the roof, one over the hedge and one where the lidar has nothing. */
  {
    const F = await import('../public/shade/fuse.js'), { fuseWalk } = await import('../scan/lib/fuse-walk.js'), { packModel, loadModel } = await import('../public/lib/lidar-model.js'), { modelFiles } = await import('../public/shade/model-out.js');
    const file = new Uint8Array(await packModel(lidar.meta, lidar.arrays)), edge = (id, a, b) => ({ id, walk: '1', laid: true, borne: true, a, b, over: [5, 5], out: [0, 1], slope: 0, ends: ['ends', 'ends'], runs: [{ cls: 'depth', from: 0, to: 10, photos: 9, walks: 2, past: 'sky', wall_in: 0.3, beside: null }] });
    const lines = [edge('1:0', [20, 9, 105], [26, 9, 105]), edge('1:1', [2, 25, 101], [6, 25, 101]), edge('1:2', [15, 20, 104], [19, 20, 104])];
    // (the moment it was made at is in the file: held still, for it is no part of the question)
    const still = { ...F, fuseModel: (l, p, o, x) => F.fuseModel(l, p, o, { ...x, now: new Date(0) }) }, sent = async (more) => { const got = []; const r = await fuseWalk({ map: 'm', origin, F: still, loadModel, modelFiles, plants: { cellM: cm, boxes, walk: 'w1', at: 'A', ...more }, fetchFn: async (u, i = {}) => { if (i.method === 'PUT') { got.push([String(u), i.headers['X-Model-Made-From'], Buffer.from(i.body).toString('base64')]); return new Response('{}'); } return /file=fused/.test(u) ? new Response(null, { status: 404 }) : new Response(i.method === 'HEAD' ? null : file, { headers: { 'X-Model-At': 'L' } }); } }); return { r, got }; };
    const none = await sent({}), with_ = await sent({ roofEdges: { v: 1, zero: "the lidar's own metres", by: 'the walks', at: 'A', rule: '6.85 A', lines, corners: [[20, 9, 105]] } }), less = await sent({ boxes: boxes.slice(9) });
    check('fuse: a record with the walks\' roof edges and one without give one fused file, byte for byte (and a record short of nine boxes another)',
      none.r.made && with_.r.made && none.got.length > 0 && JSON.stringify(none.got) === JSON.stringify(with_.got) && JSON.stringify(none.got) !== JSON.stringify(less.got) && F.FUSE_VERSION === 13 && !/roofEdges/.test(readFileSync(new URL('../public/shade/fuse.js', import.meta.url), 'utf8')),
      `${none.got.length} file(s), ${none.got[0]?.[2].length} characters; ${none.r.why || ''}${with_.r.why || ''}`);
  }

  /* THE LEAVES: the same lot with its tree deciduous (summer copy denser): a walk in November saw branches, so inside
     the crown's cubes the density stays even; a walk in July refines it; a box 8 m up counts (no height cap). */
  const decidL = { ...lidar, arrays: { ...lidar.arrays, muOn: Float32Array.from(mu, (v) => (v > 0 && v < 4 ? v + 0.8 : v)) } };
  const crownBox = [];
  for (let i = 0; i < 100; i++) for (let j = 0; j < 100; j++) { const e = (i + 0.5) * cm, n = (j + 0.5) * cm; if (Math.hypot(e - 10, n - 15) <= 3 && e < 10.4) crownBox.push([i, j, 70, 85]); }
  const nov = fuseModel(decidL, { cellM: cm, boxes: crownBox, walk: Date.UTC(2025, 10, 20) }, origin);
  const jul = fuseModel(decidL, { cellM: cm, boxes: crownBox, walk: Date.UTC(2025, 6, 20) }, origin);
  const at8 = (o, e, n) => o.arrays.mu[fAt(e, n) * nz + L(8)];
  check('fuse: after a leaf-off walk a deciduous crown keeps the lidar\'s density evenly (the walk saw branches); after a walk in leaf the density moves to where it saw plant, 8 m up too',
    at8(nov, 10.25, 15.25) === 1 && at8(nov, 10.75, 15.25) === 1 && at8(jul, 10.25, 15.25) > 1.2 && at8(jul, 10.75, 15.25) < 0.8 && nov.meta.fused.walkInLeaf === false && jul.meta.fused.walkInLeaf === true,
    `nov ${at8(nov, 10.25, 15.25)}/${at8(nov, 10.75, 15.25)}; jul ${at8(jul, 10.25, 15.25)}/${at8(jul, 10.75, 15.25)}`);

  /* OPEN AIR ABOVE 8 FT (plants.seenHigh): a band seen open 3-5 m up on the tree's west side. After a leaf-off walk a
     deciduous crown is not trimmed by it (the phone sees through bare branches); after a walk in leaf, or in an
     evergreen, it is. */
  const { openHighFromSeen, fusedGrid: fusedGridH } = await import('../public/shade/fuse.js');
  const { deflateSync: zdef2 } = await import('node:zlib');
  const hw = 60, hh = 60, hb = new Uint8Array(2 * hw * hh).fill(255);
  for (let r = 0; r < hh; r++) for (let c = 0; c < hw; c++) { const e = (c + 0.5) * 0.6096, n = (r + 0.5) * 0.6096; if (e > 7 && e < 9 && n > 13 && n < 17) { hb[2 * (r * hw + c)] = 15; hb[2 * (r * hw + c) + 1] = 25; } }
  const seenHigh = { cellM: 0.6096, i0: 0, j0: 0, w: hw, h: hh, unitDm: 2, notSeen: 255, enc: 'zlib+base64', bands: zdef2(Buffer.from(hb)).toString('base64') };
  const openHigh = await openHighFromSeen(seenHigh, origin, fusedGridH(lidar.meta));
  const hiNov = fuseModel(decidL, { cellM: cm, boxes: [], walk: Date.UTC(2025, 10, 20) }, origin, { openHigh });
  const hiJul = fuseModel(decidL, { cellM: cm, boxes: [], walk: Date.UTC(2025, 6, 20) }, origin, { openHigh });
  const hiEver = fuseModel(lidar, { cellM: cm, boxes: [], walk: Date.UTC(2025, 10, 20) }, origin, { openHigh });
  const at4 = (o) => [[0.25, 0.25], [0.75, 0.25], [0.25, 0.75], [0.75, 0.75]].map(([a, b]) => o.arrays.mu[fAt(8 + a, 15 + b) * nz + L(3.5)]);
  check('fuse: open air seen 3-5 m up trims a lidar crown after a walk in leaf, or in an evergreen; after a leaf-off walk a deciduous crown is not trimmed by it; above the band the lidar stands',
    Math.abs(openHigh.lo[fAt(8, 15)] - 3) < 1e-6 && Math.abs(openHigh.hi[fAt(8, 15)] - 5) < 1e-6
      && at4(hiNov).every((v) => v === 1) && at4(hiJul).every((v) => v === 0) && at4(hiEver).every((v) => v === 0) && hiJul.arrays.mu[fAt(8.25, 15.25) * nz + L(6.5)] === 1,
    `nov ${at4(hiNov)}; jul ${at4(hiJul)}; evergreen ${at4(hiEver)}; above ${hiJul.arrays.mu[fAt(8.25, 15.25) * nz + L(6.5)]}`);

  /* AIR SEEN EMPTY IN ANY SEASON (plants.clearHigh, decimetres, fusing 4): the same band 3-5 m up on the tree's west
     side, but seen empty by lines a bare crown would have stopped some of: it trims the deciduous crown after a
     leaf-off walk too; above it the lidar stands, and the tree is not taken away for so small a part. */
  const bandsOf = (inside, lo, hi, unitDm) => {
    const b = new Uint8Array(2 * hw * hh).fill(255);
    for (let r = 0; r < hh; r++) for (let c = 0; c < hw; c++) { const e = (c + 0.5) * 0.6096, n = (r + 0.5) * 0.6096; if (inside(e, n)) { b[2 * (r * hw + c)] = lo; b[2 * (r * hw + c) + 1] = hi; } }
    return { cellM: 0.6096, i0: 0, j0: 0, w: hw, h: hh, unitDm, needM: 8, notSeen: 255, enc: 'zlib+base64', bands: zdef2(Buffer.from(b)).toString('base64') };
  };
  const openBare = await openHighFromSeen(bandsOf((e, n) => e > 7 && e < 9 && n > 13 && n < 17, 30, 50, 1), origin, fusedGridH(lidar.meta));
  const bareNov = fuseModel(decidL, { cellM: cm, boxes: [], walk: Date.UTC(2025, 10, 20) }, origin, { openHigh, openBare });
  check('fuse: air seen empty in any season (clearHigh, 3-5 m up) trims a deciduous crown after a leaf-off walk too (seenHigh alone does not); above it the lidar stands; so small a part takes no tree away',
    Math.abs(openBare.lo[fAt(8, 15)] - 3) < 1e-6 && at4(bareNov).every((v) => v === 0) && at4(hiNov).every((v) => v === 1) && bareNov.arrays.mu[fAt(8.25, 15.25) * nz + L(6.5)] === 1
      && bareNov.meta.fused.trimmedBare > 0 && bareNov.meta.fused.removed.length === 0 && bareNov.meta.fused.seenOpenBare === true && bareNov.meta.fused.version >= 4 && bareNov.arrays.walk[fAt(8.25, 15.25)] === 2,
    `bare ${at4(bareNov)}; seenHigh alone ${at4(hiNov)}; trimmedBare ${bareNov.meta.fused.trimmedBare}; removed ${bareNov.meta.fused.removed.length}`);
  /* A TREE GONE (the owner, 2026-11-24): its whole crown from 8 to 30 ft seen empty and no plant seen in its footprint
     -> taken away, every layer (the 1.5 m layer under the band too); the roof is the lidar's. With one plant seen in
     its footprint, or a second tree touching it that the walk did not see through (one clump: a woodline), it stays. */
  const overTree = (e, n) => e > 6.5 && e < 13.5 && n > 11.5 && n < 18.5;
  const bareAll = await openHighFromSeen(bandsOf(overTree, 24, 92, 1), origin, fusedGridH(lidar.meta));
  const goneOut = fuseModel(decidL, { cellM: cm, boxes: [], walk: Date.UTC(2025, 10, 20) }, origin, { openBare: bareAll });
  const treeLeft = (o) => { let s = 0; for (let e = 7.25; e < 13; e += 0.5) for (let n = 12.25; n < 18; n += 0.5) for (let l = 0; l < nz; l++) s += o.arrays.mu[fAt(e, n) * nz + l] + (o.arrays.muOn ? o.arrays.muOn[fAt(e, n) * nz + l] : 0); return s; };
  const { lidarInClear } = await import('../scan/lib/clear-measure.js');
  const measured = lidarInClear(decidL, bareAll, 2);
  const plantIn = fuseModel(decidL, { cellM: cm, boxes: [[33, 49, 0, 15]], walk: Date.UTC(2025, 10, 20) }, origin, { openBare: bareAll });
  const twoMu = Float32Array.from(decidL.arrays.mu), twoOn = Float32Array.from(decidL.arrays.muOn), twoKind = Uint8Array.from(kind);
  for (let e = 0.5; e < 30; e++) for (let n = 0.5; n < 30; n++) { const c = colAt(e, n); if (Math.hypot(e - 16, n - 15) <= 3) { twoKind[c] = 2; for (let z = 1.5; z <= 9; z++) { twoMu[c * nz + Math.floor(100 + z - z0)] = 1.0; twoOn[c * nz + Math.floor(100 + z - z0)] = 1.8; } } }
  const woodline = fuseModel({ meta: lidar.meta, arrays: { ground, kind: twoKind, mu: twoMu, muOn: twoOn } }, { cellM: cm, boxes: [], walk: Date.UTC(2025, 10, 20) }, origin, { openBare: bareAll });
  check('fuse: a lidar tree whose crown from 8 to 30 ft the walk saw clean through, with no plant seen under it, is taken away whole, every layer, both copies; counted as clear-measure.js counts it; the roof stands; one plant seen under it, or a touching tree not seen through, keeps it',
    goneOut.meta.fused.removed.length === 1 && treeLeft(goneOut) === 0 && goneOut.arrays.kind[fAt(10.25, 15.25)] === 0 && goneOut.arrays.walk[fAt(10.25, 15.25)] === 3
      && measured.clumps.mostlyClear.length === 1 && Math.abs(goneOut.arrays.mu[fAt(22, 5) * nz + L(2)] - 4.6) < 1e-3
      && plantIn.meta.fused.removed.length === 0 && treeLeft(plantIn) > 0 && woodline.meta.fused.removed.length === 0 && woodline.arrays.mu[fAt(16.25, 15.25) * nz + L(5)] === 1,
    `removed ${JSON.stringify(goneOut.meta.fused.removed)}; left ${treeLeft(goneOut)}; clear-measure ${measured.clumps.mostlyClear.length}; with a plant ${plantIn.meta.fused.removed.length}; woodline ${woodline.meta.fused.removed.length}`);

  /* BUILT THINGS THE WALKS SAW (plants.structures, fusing 5): a wall 1 ft thick and 2 m tall in open lawn, a deck
     3 m square 0.6 m up, a wall square under the lidar roof (left as the roof), a wall under the tree's crown (the
     crown keeps the kind), and a square with no top (left out). */
  const { structuresFromWalk, OPEN_STRUCTURE, DECK_STOP } = await import('../public/shade/fuse.js');
  const { SOLID_MU: SMU, solidAtGrass } = await import('../public/shade/canopy.js');
  const sk = 0.3048, sw2 = 100, sh3 = 100, kb = new Uint8Array(sw2 * sh3), tb = new Uint8Array(sw2 * sh3);
  for (let r = 0; r < sh3; r++) for (let c = 0; c < sw2; c++) {
    const e = (c + 0.5) * sk, n = (r + 0.5) * sk, q = r * sw2 + c;
    if (Math.abs(e - 18.15) < 0.15 && n > 20 && n < 26) { kb[q] = 4; tb[q] = 20; }       // the wall, one square wide, 2 m
    if (e > 14 && e < 17 && n > 24 && n < 27) { kb[q] = 5; tb[q] = 6; }                    // the deck, 0.6 m up
    if (e > 22 && e < 24 && n > 5 && n < 7) { kb[q] = 4; tb[q] = 30; }                     // under the lidar roof
    if (e > 9.5 && e < 10.5 && n > 14.5 && n < 15.5) { kb[q] = 4; tb[q] = 10; }            // under the tree's crown
    if (e > 2 && e < 3 && n > 2 && n < 3) { kb[q] = 4; tb[q] = 0; }                        // no top
  }
  const stc = { cellM: sk, i0: 0, j0: 0, w: sw2, h: sh3, enc: 'zlib+base64', notSeen: 255, unitDm: 1, kinds: zdef2(Buffer.from(kb)).toString('base64'), tops: zdef2(Buffer.from(tb)).toString('base64') };
  const built = await structuresFromWalk(stc, origin, fusedGridH(lidar.meta));
  const bo = fuseModel(lidar, { cellM: cm, boxes: [], walk: Date.UTC(2025, 6, 20) }, origin, { built });
  const bm = bo.arrays.mu, bk = bo.arrays.kind, bw = bo.arrays.walk;
  const wallF = fAt(18.25, 23.25), deckF = fAt(15.25, 25.25), roofF = fAt(23.25, 6.25), crownF = fAt(10.25, 15.25), noTopF = fAt(2.25, 2.25);
  const wallShare = built.solid[wallF];
  const solidModel = { ground: bo.arrays.ground, mu: bm, z0, dz, nz };
  check('fuse: a wall the walk saw stands from the ground to its top and stops its share of the half-metre cell\'s light; a deck is a slab of boards at its surface; both take a built kind, and the walk array says so',
    wallShare > 0.5 && wallShare <= 1 && Math.abs(bm[wallF * nz + L(0.5)] - Math.min(SMU, wallShare * SMU)) < 1e-4 && bm[wallF * nz + L(1.5)] > 0 && bm[wallF * nz + L(2.5)] === 0
      && bk[wallF] === 4 && bw[wallF] === 4 && bk[deckF] === OPEN_STRUCTURE && bw[deckF] === 5 && Math.abs(bm[deckF * nz + L(0.5)] + Math.log(1 - DECK_STOP) / dz) < 1e-4 && bm[deckF * nz + L(1.5)] === 0
      && !solidAtGrass(solidModel, deckF) && bo.meta.fused.structuresAdded > 0 && bo.meta.fused.decksAdded > 0 && bo.meta.fused.version >= 5,
    `wall share ${wallShare.toFixed(2)}, mu ${bm[wallF * nz + L(0.5)]}/${bm[wallF * nz + L(1.5)]}/${bm[wallF * nz + L(2.5)]}, kind ${bk[wallF]}, walk ${bw[wallF]}; deck mu ${bm[deckF * nz + L(0.5)]}, kind ${bk[deckF]}; added ${bo.meta.fused.structuresAdded}/${bo.meta.fused.decksAdded}`);
  /* Each fused once: fused anew for every cell compared, this check alone took four minutes. */
  const plainMu = fuseModel(lidar, { cellM: cm, boxes: [] }, origin).arrays.mu, builtMu = fuseModel(lidar, { cellM: cm, boxes: [] }, origin, { built: { solid: new Float32Array(w * w), solidTop: new Float32Array(w * w), open: new Float32Array(w * w), openTop: new Float32Array(w * w) } }).arrays.mu;
  const sameMu = plainMu.length === builtMu.length && plainMu.every((v, i) => v === builtMu[i]);
  check('fuse: the walk never changes a lidar roof; under a crown the wall fills only its own height and the crown keeps the kind; a square with no top is left out; with no structures the file is as before',
    Math.abs(bm[roofF * nz + L(2)] - 4.6) < 1e-3 && bk[roofF] === 1 && bw[roofF] !== 4
      && bm[crownF * nz + L(0.5)] > 0 && bm[crownF * nz + L(6)] === 1 && (bk[crownF] === 2 || bk[crownF] === 3) && bw[crownF] === 4
      && bw[noTopF] === 0 && bm[noTopF * nz + L(0.5)] === 0 && sameMu,
    `roof ${bm[roofF * nz + L(2)]}/${bk[roofF]}; crown low ${bm[crownF * nz + L(0.5)]}, high ${bm[crownF * nz + L(6)]}, kind ${bk[crownF]}; no top ${bw[noTopF]}`);

  /* THE WALKS' VERDICT ON THE LIDAR'S BUILT SHAPES (fusing 6): the lidar roof's east metre "not built here" (a tree
     read as a building) -> tree density (none to borrow within 2 m: a shrub's), its kind a tree; its west metre "a
     deck, not a building" -> the roof's cubes cleared and a deck's slab at 0.6 m; a verdict covering under half a cell
     changes nothing; the rest of the roof stands. */
  const vk = new Uint8Array(sw2 * sh3), vt = new Uint8Array(sw2 * sh3);
  for (let r = 0; r < sh3; r++) for (let c = 0; c < sw2; c++) {
    const e = (c + 0.5) * sk, n = (r + 0.5) * sk, q = r * sw2 + c;
    if (e > 25 && e < 26 && n > 3 && n < 9) vk[q] = 6;
    if (e > 20 && e < 21 && n > 3 && n < 9) { vk[q] = 5; vt[q] = 6; }
    if (e > 23 && e < 23.2 && n > 3 && n < 9) vk[q] = 6; // a sliver
  }
  const vst = { ...stc, kinds: zdef2(Buffer.from(vk)).toString('base64'), tops: zdef2(Buffer.from(vt)).toString('base64') };
  const vb = await structuresFromWalk(vst, origin, fusedGridH(lidar.meta));
  const vo = fuseModel(lidar, { cellM: cm, boxes: [], walk: Date.UTC(2025, 6, 20) }, origin, { built: vb });
  const vm = vo.arrays.mu, vkd = vo.arrays.kind, vw = vo.arrays.walk;
  const eastF = fAt(25.25, 5.25), westF = fAt(20.25, 5.25), midF = fAt(22.25, 5.25), sliverF = fAt(23.25, 5.25);
  const colOf = (f) => Array.from({ length: nz }, (_, l) => +vm[f * nz + l].toFixed(3));
  check('fuse: the walks\' verdict "not built here" takes a lidar roof cell away, and leaves no plant where nobody saw any (until fusing 13: a thicket of its height); "a deck, not a building" clears it and lays a deck; a sliver of a verdict, and the rest of the roof, stand',
    vkd[eastF] === 0 && vw[eastF] === 6 && colOf(eastF).every((v) => v === 0)
      && vkd[westF] === OPEN_STRUCTURE && vw[westF] === 5 && vb.open[westF] >= 0.5 && Math.abs(vm[westF * nz + L(0.5)] + vb.open[westF] * Math.log(1 - DECK_STOP) / dz) < 1e-4 && vm[westF * nz + L(3)] === 0
      && vkd[midF] === 1 && Math.abs(vm[midF * nz + L(2)] - 4.6) < 1e-3 && vkd[sliverF] === 1 && Math.abs(vm[sliverF * nz + L(2)] - 4.6) < 1e-3
      && vo.meta.fused.notBuilt > 0 && vo.meta.fused.toDeck > 0 && vo.meta.fused.version >= 6,
    `east kind ${vkd[eastF]} walk ${vw[eastF]} col ${colOf(eastF)}; west kind ${vkd[westF]} col ${colOf(westF)}; mid ${vkd[midF]}; sliver ${vkd[sliverF]} share ${vb.notBuilt[sliverF].toFixed(2)}; ${vo.meta.fused.notBuilt}/${vo.meta.fused.toDeck}`);

  /* THE WALKS' GROUND (plants.cover ground + groundTrust, fusing 7; the owner, 2026-12-08): a bank rising 30 cm east
     across a walked patch (e 2-8 m, n 20-26 m), believed there (trust 3); a strip just east of it walked but NOT
     believed (trust 0; looked at on its first square: the easing lets go over four, walk-ground.js EASE). The fused ground is the walks' on the patch, eased back to the lidar's (100 m) round it, the
     lidar's far off; the lidar file is not written; a fix that is not believed, or older than v 2, fuses nothing. */
  const { walkGroundFromCover } = await import('../public/shade/fuse.js');
  const gq = 100, zeroM = 99.5, gBytes = new Uint8Array(2 * gq * gq), gTrust = new Uint8Array(gq * gq);
  for (let q = 0; q < gq * gq; q++) { gBytes[2 * q] = 0xff; gBytes[2 * q + 1] = 0xff; }
  const bankAt = (e) => 100 + 0.05 * (e - 2);
  for (let j = 0; j < gq; j++) for (let i = 0; i < gq; i++) {
    const e = (i + 0.5) * cm, n = (j + 0.5) * cm, q = j * gq + i;
    if (n > 20 && n < 26 && e > 2 && e < 10) {
      const v = Math.round((bankAt(e) - zeroM) * 100); gBytes[2 * q] = v & 255; gBytes[2 * q + 1] = v >> 8;
      gTrust[q] = e < 8 ? 3 : 0;
    }
  }
  const coverOf = (fix) => ({ cellM: cm, i0: 0, j0: 0, w: gq, h: gq, enc: 'zlib+base64', ground: zdef2(Buffer.from(gBytes)).toString('base64'), groundNotSeen: 65535, groundTrust: zdef2(Buffer.from(gTrust)).toString('base64'), groundFix: fix });
  const wgOk = await walkGroundFromCover(coverOf({ v: 2, zeroM, believed: true }), origin, fusedGridH(lidar.meta));
  const wgNo = await walkGroundFromCover(coverOf({ v: 2, zeroM, believed: false }), origin, fusedGridH(lidar.meta));
  const wgOld = await walkGroundFromCover(coverOf({ v: 1, zeroM, believed: true }), origin, fusedGridH(lidar.meta));
  const gOut = fuseModel(lidar, { cellM: cm, boxes: [] }, origin, { walkGround: wgOk });
  const gG = gOut.arrays.ground, gf = gOut.meta.fused.ground;
  const mid = gG[fAt(5.25, 23.25)], eastMid = gG[fAt(7.25, 23.25)], far = gG[fAt(25.25, 20.25)], strip = gG[fAt(8.25, 23.25)], ease = gG[fAt(5.25, 26.75)];
  check('fuse: the walks\' believed ground (plants.cover, walk-ground.js fuseGround) stands the fused ground on the walked bank; a strip walked but not believed only leans on it; eased back to the lidar\'s round it; the lidar\'s far off and in the lidar file; a fix not believed or older than v 2 fuses nothing',
    wgOk && wgNo === null && wgOld === null && wgOk.believed > 0
      && Math.abs(mid - bankAt(5.25)) < 0.02 && Math.abs(eastMid - bankAt(7.25)) < 0.02 && far === 100
      && strip > 100 && Math.abs(strip - bankAt(8.25)) > 0.02 && ease > 100 && ease < bankAt(5.25)
      && lidar.arrays.ground.every((v) => v === 100) && gOut.meta.fused.version >= 7
      && gf && gf.walkedCells > 0 && gf.easedCells > 0 && Math.abs(gf.shift95M - 0.3) < 0.05
      && fuseModel(lidar, { cellM: cm, boxes: [] }, origin).meta.fused.ground === null,
    `mid ${mid?.toFixed(3)} want ${bankAt(5.25).toFixed(3)}; east ${eastMid?.toFixed(3)} want ${bankAt(7.25).toFixed(3)}; strip ${strip?.toFixed(3)} (bank ${bankAt(8.25).toFixed(3)}); eased ${ease?.toFixed(3)}; far ${far}; ${JSON.stringify(gf)}`);

  /* WHERE THE WALK SAW OPEN AIR (plants.seen): the lidar's skirt under the tree, 1.5-2.5 m up on its east side, seen open
     to 2.4 m -> emptied there; a cube seen open in half its cells holds nothing there and the lidar's own in the other half. */
  const { openFromSeen, fusedGrid } = await import('../public/shade/fuse.js');
  const { deflateSync: zdef } = await import('node:zlib');
  const sc = 0.6096, sw = 60, sh2 = 60, bytes = new Uint8Array(sw * sh2).fill(255);
  for (let r = 0; r < sh2; r++) for (let c = 0; c < sw; c++) {
    const e = (c + 0.5) * sc, n = (r + 0.5) * sc;
    if (e > 11.5 && e < 13.5 && n > 13 && n < 17) bytes[r * sw + c] = 24; // open to 8 ft under the lidar tree's east side
    if (e > 1 && e < 3 && n > 1 && n < 3) bytes[r * sw + c] = 0;        // no claim
  }
  const seen = { cellM: sc, i0: 0, j0: 0, w: sw, h: sh2, capDm: 24, notSeen: 255, enc: 'zlib+base64', clearTo: zdef(Buffer.from(bytes)).toString('base64') };
  const open = await openFromSeen(seen, origin, fusedGrid(lidar.meta));
  const noBoxes = fuseModel(lidar, { cellM: cm, boxes: [] }, origin, { open });
  const nm = noBoxes.arrays.mu;
  const lidarAt = (e, n, z) => mu[colAt(e, n) * nz + L(z)];
  const cubeOf = (arr, e, n, z) => [[0.25, 0.25], [0.75, 0.25], [0.25, 0.75], [0.75, 0.75]].map(([a, b]) => arr[fAt(e + a, n + b) * nz + L(z)]);
  const whole = cubeOf(nm, 12, 15, 1.5), half = cubeOf(nm, 11, 15, 1.5), above = cubeOf(nm, 12, 15, 3);
  const halfMean = half.reduce((a, b) => a + b, 0) / 4;
  check('fuse: where the walk saw open air (to 8 ft) all through a lidar cube it is emptied; half open, the open half holds nothing and the other stands as the lidar has it (fusing 10; docs/TWIN-TUNING.md 6.42), not denser; above what was seen open, and where the record makes no claim, the lidar stands',
    lidarAt(12.5, 15.5, 1.5) === 1 && whole.every((v) => v === 0) && Math.abs(halfMean - 0.5) < 1e-5 && half.every((v) => v === 0 || v === 1) && above.every((v) => v === 1)
      && noBoxes.meta.fused.trimmed > 0 && Number.isNaN(open[fAt(2, 2)]) && Math.abs(open[fAt(12.5, 15)] - 2.4) < 1e-6,
    `whole ${whole}; half ${half}; above ${above}; trimmed ${noBoxes.meta.fused.trimmed}`);

  /* NOTHING THE WALKS SAW IS LEFT OUT BECAUSE THE LIDAR HAS A ROOF THERE (2026-12-25; docs/LIDAR-GATES.md rows 3, 4, 10, 17, 21): each switch off (as it ships) and on, in a copy of
     fuse.js with the one number changed. The lot's garage: 20-26 m east, 3-9 north, five layers solid. */
  {
    const { readFileSync, writeFileSync, mkdtempSync, rmSync } = await import('node:fs'), { join } = await import('node:path'), { tmpdir } = await import('node:os'), { pathToFileURL } = await import('node:url');
    const names = ['UNBUILT_BY_LOOK', 'PLANT_BY_ROOF', 'BUILT_OVER_LIDAR', 'AIR_UNDER_ROOF', 'SKY_OPENS_ROOFS', 'DECK_KEEPS_ROOF', 'SHIFT_LEAVES_OLD', 'COUNT_LOST', 'ROOF_OVER_AIR', 'DECK_UNDER_ROOF'], home = new URL('../public/shade/fuse.js', import.meta.url), src = readFileSync(home, 'utf8'), tmp = mkdtempSync(join(tmpdir(), 'fuse-'));
    let copies = 0;
    const copyOf = async (set = {}) => {
      let t = src;
      for (const nm of names) { const re = new RegExp(`export const ${nm} = -?[\\d.]+;`, 'g'); if ((t.match(re) || []).length !== 1) throw new Error(`fuse.js: ${nm}`); t = t.replace(re, `export const ${nm} = ${set[nm] ?? 0};`); }
      const at = join(tmp, `f${copies++}.mjs`); writeFileSync(at, t.replace(/from '(\.\.?\/[^']+)'/g, (_, q) => `from '${new URL(q, home).href}'`)); return (await import(pathToFileURL(at).href)).fuseModel;
    };
    const off = await copyOf(), NOV = Date.UTC(2025, 10, 20), n4 = 4 * W * H, arr = (inside, v, none = 0) => { const o = new Float32Array(n4).fill(none); for (let e = 0.25; e < 30; e += 0.5) for (let n = 0.25; n < 30; n += 0.5) if (inside(e, n)) o[fAt(e, n)] = v; return o; };
    const garage = (e, n) => e > 20 && e < 26 && n > 3 && n < 9, B = (o) => ({ solid: new Float32Array(n4), solidTop: new Float32Array(n4), open: new Float32Array(n4), openTop: new Float32Array(n4), notBuilt: new Float32Array(n4), squares: 1, ...o });
    const boxesOf = (inside, lo, hi) => { const o = []; for (let i = 0; i < 99; i++) for (let j = 0; j < 99; j++) if (inside((i + 0.5) * cm, (j + 0.5) * cm)) o.push([i, j, lo, hi]); return o; };
    const col = (o, e, n) => Array.from({ length: 10 }, (_, z) => +o.arrays.mu[fAt(e, n) * nz + L(z)].toFixed(2)), of = (o, e, n) => [o.arrays.kind[fAt(e, n)], o.arrays.walk[fAt(e, n)]], is = (x, y) => JSON.stringify(x) === JSON.stringify(y), S5 = [4.6, 4.6, 4.6, 4.6, 4.6], Z = (k) => new Array(k).fill(0);
    const run = (fm_, side = {}, bxs = [], lid = lidar, walk = NOV) => fm_(lid, { cellM: cm, boxes: bxs, walk }, origin, side);

    /* row 3: "not built here" */
    const byLook = await copyOf({ UNBUILT_BY_LOOK: 1 }), gone6 = { built: B({ notBuilt: arr(garage, 1) }) }, plantLow = boxesOf(garage, 0, 30);
    const besideMu = Float32Array.from(mu), besideKind = Uint8Array.from(kind); for (let e = 13.5; e < 15; e++) for (const n of [14.5, 15.5]) { besideKind[colAt(e, n)] = 1; for (let z = 0; z < 5; z++) besideMu[colAt(e, n) * nz + L(z)] = 4.6; }
    const beside = { ...lidar, arrays: { ...lidar.arrays, kind: besideKind, mu: besideMu, muOn: Float32Array.from(besideMu) } }, by6 = B({ notBuilt: arr((e, n) => e > 13 && e < 15 && n > 14 && n < 16, 1) }), g0 = run(off, gone6), g1 = run(byLook, gone6), t1 = run(byLook, gone6, plantLow), t2 = run(byLook, { ...gone6, openBare: { lo: arr(garage, 3, NaN), hi: arr(garage, 6, NaN) } }, plantLow), t3 = run(byLook, gone6, boxesOf(garage, 0, 10)), c1 = run(byLook, { built: by6 }, [], beside), c2 = run(byLook, { built: by6, open: arr(() => true, 2.4, NaN) }, [], beside);
    check('fuse, UNBUILT_BY_LOOK: a garage gone leaves no shrub 5 m tall (off: PLANT_MU on every layer); where the walks saw a tree stand 3 m up its top, which nobody looked at, stays as thin plant, and goes where air was seen; over a shrub of 1 m nothing stays; a lidar crown beside lends its density, but not to air seen open',
      is(col(g0, 23.25, 5.25), [2.3, 2.3, 2.3, 2.3, 2.3, ...Z(5)]) && is(col(g1, 23.25, 5.25), Z(10)) && is(of(g1, 23.25, 5.25), [0, 6]) && g1.meta.fused.unbuiltLeft === 144 * 5
        && is(col(t1, 23.25, 5.25), [2.3, 2.3, 0.15, 0.15, 0.15, ...Z(5)]) && is(col(t2, 23.25, 5.25), [2.3, 2.3, 0.15, ...Z(7)]) && is(col(t3, 23.25, 5.25), [2.3, ...Z(9)]) && is(col(c1, 13.25, 15.25), [0, 1, 1, 1, 1, ...Z(5)]) && is(col(c2, 13.25, 15.25), [0, 0, 0.6, 1, 1, ...Z(5)]),
      `gone ${col(g0, 23.25, 5.25)} -> ${col(g1, 23.25, 5.25)}, left ${g1.meta.fused.unbuiltLeft}; plant ${col(t1, 23.25, 5.25)}; crown beside ${col(c1, 13.25, 15.25)}, and open ${col(c2, 13.25, 15.25)}`);

    /* the same beside a broadleaf crown (denser in June), the walks' plant in half of the metre: that half is lent the crown's as the rest is, and is not lost for being seen */
    { const on2 = Float32Array.from(besideMu, (v) => (v > 0 && v < 4 ? v * 2 : v)), lid2 = { ...beside, arrays: { ...beside.arrays, muOn: on2 } }, b1 = run(byLook, { built: by6 }, boxesOf((e, n) => e > 13 && e < 13.5 && n > 15 && n < 16, 20, 40), lid2);
      check('fuse, UNBUILT_BY_LOOK: plant the walks saw in half of a metre beside a broadleaf crown stands, as the half nobody saw does', col(b1, 13.25, 15.25)[3] > 0 && col(b1, 13.75, 15.25)[3] > 0, `seen ${col(b1, 13.25, 15.25)}; not seen ${col(b1, 13.75, 15.25)}`); }

    /* row 4a: plant over a roof, and in the half of a metre that is no roof */
    const byRoof = await copyOf({ PLANT_BY_ROOF: 1 }), over = boxesOf(garage, 30, 90), half = { built: B({ notBuilt: arr((e, n) => e > 25.5 && e < 26 && n > 3 && n < 9, 1) }) }, p0 = run(off, {}, over), p1 = run(byRoof, {}, over), h0 = run(off, half, boxesOf((e, n) => e > 25 && e < 26.6 && n > 3 && n < 9, 60, 80)), h1 = run(byRoof, half, boxesOf((e, n) => e > 25 && e < 26.6 && n > 3 && n < 9, 60, 80)), skyAll = { open: () => true, leaf: () => true, roof: null }, ps = run(byRoof, { sky: skyAll }, over);
    check('fuse, PLANT_BY_ROOF: a limb the walks saw over a garage stands over it (off: gone), the garage as it was; so does plant in the half metre the walks said is not built; sky seen through the limb takes it and leaves the garage',
      is(col(p0, 23.25, 5.25), [...S5, ...Z(5)]) && is(col(p1, 23.25, 5.25), [...S5, 0.15, 0.15, 0.15, 0.15, 0]) && of(p1, 23.25, 5.25)[0] === 1 && col(h0, 25.75, 5.25)[6] === 0 && col(h1, 25.75, 5.25)[6] === 0.15 && is(col(h1, 25.25, 5.25).slice(0, 5), S5) && is(col(ps, 23.25, 5.25), [...S5, ...Z(5)]),
      `over ${col(p0, 23.25, 5.25)} -> ${col(p1, 23.25, 5.25)}; half ${col(h0, 25.75, 5.25)} -> ${col(h1, 25.75, 5.25)}; with sky ${col(ps, 23.25, 5.25)}`);

    /* row 4b: a wall taller than the lidar's roof */
    const overL = await copyOf({ BUILT_OVER_LIDAR: 1 }), tall = { built: B({ solid: arr(garage, 1), solidTop: arr(garage, 8) }) }, low = { built: B({ solid: arr(garage, 1), solidTop: arr(garage, 3) }) }, w0 = run(off, tall), w1 = run(overL, tall), w2 = run(overL, low);
    check('fuse, BUILT_OVER_LIDAR: a wall the walks saw 8 m tall stands 8 m tall over a lidar roof of 5 (off: 5), still a roof by kind, the walks\' by arrays.walk; a lower one changes nothing',
      is(col(w0, 23.25, 5.25), [...S5, ...Z(5)]) && col(w1, 23.25, 5.25).slice(5).every((v, z) => (z < 3 ? v > 4.5 : v === 0)) && is(of(w1, 23.25, 5.25), [1, 4]) && w1.arrays.top[fAt(23.25, 5.25)] === 8 && is(col(w2, 23.25, 5.25), [...S5, ...Z(5)]) && of(w2, 23.25, 5.25)[1] === 0,
      `${col(w0, 23.25, 5.25)} -> ${col(w1, 23.25, 5.25)}, kind and walk ${of(w1, 23.25, 5.25)}; low ${col(w2, 23.25, 5.25)}`);

    /* row 4b, only as high as it was seen (2; 2026-12-25): the record's top is 8 m, the lidar's height or a neighbour's; the walks saw one half of each cell stand 6.5 m and the other 8 */
    { const over2 = await copyOf({ BUILT_OVER_LIDAR: 2 }), { structuresFromWalk } = await import('../public/shade/fuse.js'), each = (o, v) => { const m = new Map(); for (let f = 0; f < n4; f++) if (o[f] > 0) m.set(f, v); return m; }, none = new Map();
      const wall = arr(garage, 1), seen2 = { built: { ...tall.built, seen: { solid: each(wall, [6.5, 0.5, 8, 0.5]), open: none } } }, seen1 = { built: { ...tall.built, seen: { solid: each(wall, [6.5, 0.5]), open: none } } }, lower = { built: { ...tall.built, seen: { solid: each(wall, [3, 1]), open: none } } };
      const same = (x, y) => ['mu', 'muOn', 'kind', 'top', 'walk', 'ground'].every((k) => Buffer.from(x.arrays[k].buffer).equals(Buffer.from(y.arrays[k].buffer))), x0 = run(over2, tall), x2 = run(over2, seen2), x1 = run(over2, seen1), x3 = run(over2, lower), q = (v) => v.map((x) => +(x / 4.6).toFixed(2));
      check('fuse, BUILT_OVER_LIDAR 2: over a roof each square stands as high as the walks saw it, by its own share of the cell (1: the whole cell to the tallest top); what they saw no higher than the roof adds nothing; a record without the layer comes out as with the switch off',
        same(x0, w0) && x0.meta.fused.builtOver === 0 && is(q(col(x2, 23.25, 5.25)), [1, 1, 1, 1, 1, 1, 0.75, 0.5, 0, 0]) && is(q(col(x1, 23.25, 5.25)), [1, 1, 1, 1, 1, 0.5, 0.25, 0, 0, 0]) && is(of(x2, 23.25, 5.25), [1, 4]) && x2.meta.fused.builtOver === 144 * 3 && same(x3, w0),
        `${q(col(x2, 23.25, 5.25))}; half never seen ${q(col(x1, 23.25, 5.25))}; without the layer ${q(col(x0, 23.25, 5.25))}`);
      /* off the roofs step 5 is what it was, whatever the layer says; a deck's boards over a roof, each where it was seen */
      const lawn = (e, n) => e > 2 && e < 5 && n > 3 && n < 6, off1 = { built: B({ solid: arr(lawn, 0.8), solidTop: arr(lawn, 3) }) }, off2 = { built: { ...off1.built, seen: { solid: each(arr(lawn, 1), [1, 0.8]), open: none } } };
      const bd = +(-Math.log(1 - DECK_STOP) / dz).toFixed(2), high = B({ open: arr(garage, 0.4), openTop: arr(garage, 8) }), y0 = run(over2, { built: high }), y1 = run(over2, { built: { ...high, seen: { solid: none, open: each(high.open, [6, 0.2, 8, 0.1]) } } }), y2 = run(overL, { built: high });
      check('fuse, BUILT_OVER_LIDAR 2: off the roofs nothing changes; a deck over a roof has its boards where they were seen (1: all at the tallest)',
        same(run(over2, off2), run(off, off1)) && same(run(over2, off1), run(off, off1)) && same(y0, run(off, { built: high })) && is(col(y1, 23.25, 5.25).slice(5), [0.2, 0, 0.1, 0, 0].map((v) => +(v * bd).toFixed(2))) && is(col(y2, 23.25, 5.25).slice(5), [0, 0, 0.4, 0, 0].map((v) => +(v * bd).toFixed(2))) && of(y1, 23.25, 5.25)[1] === 5,
        `boards ${col(y1, 23.25, 5.25)}, by the tallest ${col(y2, 23.25, 5.25)}`);
      /* the record's layer read: four squares, the third with nothing of the walks' own; and a layer that cannot be read costs nothing else */
      const pk4 = (b) => zdef2(Buffer.from(b)).toString('base64'), rec = { cellM: cm, i0: 72, j0: 14, w: 2, h: 2, unitDm: 1, notSeen: 255, kinds: pk4([4, 4, 4, 5]), tops: pk4([80, 80, 80, 6]) }, G2 = fusedGridH(lidar.meta), z0_ = await structuresFromWalk(rec, origin, G2), z1 = await structuresFromWalk({ ...rec, seenTops: pk4([65, 30, 0, 5]) }, origin, G2), z2 = await structuresFromWalk({ ...rec, seenTops: pk4([65]) }, origin, G2), z3 = await structuresFromWalk({ ...rec, seenTops: 'AAAA' }, origin, G2);
      const sum = (o) => o.reduce((s, v) => s + v, 0), tot = (m, h) => { let t = 0; for (const v of m.values()) for (let k = 0; k < v.length; k += 2) if (Math.abs(v[k] - h) < 1e-6) t += v[k + 1]; return t; }, plain4 = (o) => ['solid', 'solidTop', 'open', 'openTop', 'notBuilt'].every((k) => Buffer.from(o[k].buffer).equals(Buffer.from(z0_[k].buffer)));
      check('fuse: structures.seenTops is read square by square beside the tops, which stay as they are; without it, too short or broken, the built things are read without', !('seen' in z0_) && !('seen' in z2) && !('seen' in z3) && [z1, z2, z3].every(plain4) && z1.squares === 4 && Math.abs(tot(z1.seen.solid, 6.5) + tot(z1.seen.solid, 3) - (2 * sum(z0_.solid)) / 3) < 1e-4 && Math.abs(tot(z1.seen.open, 0.5) - sum(z0_.open)) < 1e-4,
        `${tot(z1.seen.solid, 6.5).toFixed(3)} + ${tot(z1.seen.solid, 3).toFixed(3)} of ${sum(z0_.solid).toFixed(3)}; open ${tot(z1.seen.open, 0.5).toFixed(3)} of ${sum(z0_.open).toFixed(3)}`);
    }

    /* row 4c: air under a roof */
    const air = await copyOf({ AIR_UNDER_ROOF: 1 }), eave = (e, n) => e > 25 && e < 26 && n > 3 && n < 9, o24 = arr(eave, 2.4, NaN), all = { open: o24, openBare: { lo: arr(eave, 2, NaN), hi: arr(eave, 9, NaN) } }, a0 = run(off, { open: o24 }), a1 = run(air, { open: o24 }), a2 = run(air, all), a3 = run(air, { open: o24, built: B({ solid: arr(eave, 0.5), solidTop: arr(eave, 2) }) });
    check('fuse, AIR_UNDER_ROOF: under eaves seen open to 8 ft the two layers are air and the roof over them stands (off: solid to the ground); a metre seen open all the way up is no roof; a wall seen in it stands in what was opened; the rest of the garage is as it was',
      is(col(a0, 25.25, 5.25), [...S5, ...Z(5)]) && is(col(a1, 25.25, 5.25), [0, 0, 4.6, 4.6, 4.6, ...Z(5)]) && is(of(a1, 25.25, 5.25), [1, 2]) && is(col(a2, 25.25, 5.25), Z(10)) && is(of(a2, 25.25, 5.25), [0, 2])
        && Math.abs(col(a3, 25.25, 5.25)[0] - 2.3) < 0.02 && col(a3, 25.25, 5.25)[2] === 4.6 && is(col(a1, 22.25, 5.25), [...S5, ...Z(5)]),
      `eaves ${col(a0, 25.25, 5.25)} -> ${col(a1, 25.25, 5.25)}; open all through ${col(a2, 25.25, 5.25)}, kind ${of(a2, 25.25, 5.25)}; a wall there ${col(a3, 25.25, 5.25)}`);

    { /* a shrub under those eaves, and one on a roofed deck: the column is still a roof's, and what was opened in it holds what the walks saw there */
      const e1 = run(air, { open: o24 }, boxesOf(eave, 0, 10)), e2 = run(await copyOf({ DECK_KEEPS_ROOF: 1 }), { built: B({ open: arr(garage, 1), openTop: arr(garage, 0.6) }) }, boxesOf(garage, 10, 20));
      check('fuse, AIR_UNDER_ROOF and DECK_KEEPS_ROOF: plant the walks saw in what a roof is taken out of stands there', is(col(e1, 25.25, 5.25), [2.3, 0, 4.6, 4.6, 4.6, ...Z(5)]) && col(e2, 23.25, 5.25)[1] === 2.3 && col(e2, 23.25, 5.25)[3] === 4.6, `under eaves ${col(e1, 25.25, 5.25)}; on a deck ${col(e2, 23.25, 5.25)}`);
    }

    /* row 4d: the sky seen through a roof */
    const sky1 = await copyOf({ SKY_OPENS_ROOFS: 1 }), sky2 = await copyOf({ SKY_OPENS_ROOFS: 2 }), two = { ...skyAll, roof: (f, za) => za > 2 }, s0 = run(off, { sky: two }), s1 = run(sky1, { sky: skyAll }), s2 = run(sky1, { sky: two }), s3 = run(sky2, { sky: skyAll });
    check('fuse, SKY_OPENS_ROOFS: 1 opens a lidar roof only where two walks saw the sky through it (the record\'s own layer; without it nothing), 2 by any sky the record has, off never',
      [s0, s1].every((o) => is(col(o, 23.25, 5.25), [...S5, ...Z(5)])) && is(col(s2, 23.25, 5.25), [4.6, 4.6, ...Z(8)]) && of(s2, 23.25, 5.25)[0] === 1 && is(col(s3, 23.25, 5.25), Z(10)) && of(s3, 23.25, 5.25)[0] === 0,
      `off ${col(s0, 23.25, 5.25)}; one walk's ${col(s1, 23.25, 5.25)}; two walks' ${col(s2, 23.25, 5.25)}; trial ${col(s3, 23.25, 5.25)}`);
    { /* and the record's layer is read: bits from 2 m up on one square, in openRoof alone */
      const { skyFromPlants } = await import('../public/shade/fuse.js'), none = new Uint8Array(60 * 60 * 2), some = Uint8Array.from(none, (_, q) => (q % 2 ? 255 : 252)), pk = (b) => zdef2(Buffer.from(b)).toString('base64'), rec2 = { w: 60, h: 60, layers: 16, layerM: 1, cellM: 0.6096, i0: 0, j0: 0, open: pk(none) }, y0 = await skyFromPlants(rec2, origin, fusedGridH(lidar.meta)), y1 = await skyFromPlants({ ...rec2, openRoof: pk(some) }, origin, fusedGridH(lidar.meta)), q = fAt(23.25, 5.25);
      check('fuse: plants.skyOpen.openRoof is read beside the sky\'s own layer; a record without it has none', y0.roof === null && y1.roof(q, 2.1, 2.9) === true && y1.roof(q, 1.1, 1.9) === false && y1.open(q, 2.1, 2.9) === false, `${y0.roof} ${y1.roof(q, 2.1, 2.9)} ${y1.roof(q, 1.1, 1.9)}`);
    }

    /* row 10c: a deck under a roof */
    const deckR = await copyOf({ DECK_KEEPS_ROOF: 1 }), dk = { built: B({ open: arr(garage, 1), openTop: arr(garage, 0.6) }) }, d0 = run(off, dk), d1 = run(deckR, dk), d2 = run(deckR, { ...dk, openBare: { lo: arr(garage, 2, NaN), hi: arr(garage, 4, NaN) } }), boards = +(-Math.log(1 - DECK_STOP) / dz).toFixed(2);
    const lowMu = Float32Array.from(mu, (v, i) => (kind[Math.floor(i / nz)] === 1 && i % nz >= L(2) ? 0 : v)), d3 = run(deckR, dk, [], { ...lidar, arrays: { ...lidar.arrays, mu: lowMu, muOn: Float32Array.from(lowMu) } });
    check('fuse, DECK_KEEPS_ROOF: a deck under a roof keeps the roof (off: the whole column goes), a person\'s height over the boards is air, and more where air was seen; a deck the lidar drew as a low block is a deck as before',
      is(col(d0, 23.25, 5.25), [boards, ...Z(9)]) && is(col(d1, 23.25, 5.25), [boards, 0, 4.6, 4.6, 4.6, ...Z(5)]) && is(of(d1, 23.25, 5.25), [1, 5]) && is(col(d2, 23.25, 5.25), [boards, 0, 0, 0, 4.6, ...Z(5)]) && is(col(d3, 23.25, 5.25), [boards, ...Z(9)]) && of(d3, 23.25, 5.25)[0] === OPEN_STRUCTURE,
      `${col(d0, 23.25, 5.25)} -> ${col(d1, 23.25, 5.25)}, kind and walk ${of(d1, 23.25, 5.25)}; with air seen ${col(d2, 23.25, 5.25)}; a low block ${col(d3, 23.25, 5.25)}, kind ${of(d3, 23.25, 5.25)[0]}`);

    /* row 17: a moved crown's old place (the tree of the first case, moved 1.5 m east) */
    const leaves = await copyOf({ SHIFT_LEAVES_OLD: 1 }), side17 = { openBare: { lo: arr((e, n) => e < 8.5 && n > 15, 3, NaN), hi: arr((e, n) => e < 8.5 && n > 15, 9, NaN) } }, m0 = run(off, side17, boxes), m1 = run(leaves, side17, boxes), six = (o, e, n) => o.arrays.mu[fAt(e, n) * nz + L(6)];
    check('fuse, SHIFT_LEAVES_OLD: a moved crown leaves its old place empty only where air was seen (its north-west); its south-west, which nobody looked at, stands as the lidar had it (off: emptied); the moved crown is where it was put',
      m0.meta.fused.moved.length === 1 && m1.meta.fused.moved.length === 1 && six(m0, 7.75, 14.25) === 0 && six(m1, 7.75, 14.25) === 1 && m1.arrays.kind[fAt(7.75, 14.25)] === 2 && six(m1, 7.75, 15.75) === 0 && six(m0, 7.75, 15.75) === 0 && six(m1, 14.25, 15) === 1 && m1.meta.fused.leftBehind > 0,
      `never looked at ${six(m0, 7.75, 14.25)} -> ${six(m1, 7.75, 14.25)}; seen open ${six(m1, 7.75, 15.75)}; left ${m1.meta.fused.leftBehind}`);

    /* row 21: what has no place in the file, counted; and nothing else */
    const count = await copyOf({ COUNT_LOST: 1 }), bx21 = [[10, 10, 100, 160], [10, 11, 0, 50], [500, 10, 0, 20]], sd21 = { built: B({ solid: arr((e, n) => e < 1 && n < 0.5, 1), solidTop: arr((e, n) => e < 1 && n < 0.5, 14), open: arr((e, n) => e < 0.5 && n > 29.5, 1), openTop: arr((e, n) => e < 0.5 && n > 29.5, 13.5) }) }, l0 = run(off, sd21, bx21), l1 = run(count, sd21, bx21), lo = l1.meta.fused.lost;
    check('fuse, COUNT_LOST: a limb and a wall past the top of the lidar\'s grid, a deck over it and a plant off its side are counted, and the file is the same',
      lo && lo.plantOver === 1 && lo.plantOff === 1 && lo.wallOver === 2 && lo.deckOver === 1 && l1.arrays.mu.every((v, i) => v === l0.arrays.mu[i]) && l0.meta.fused.lost === undefined && l0.meta.fused.switches === undefined, JSON.stringify(lo));
    rmSync(tmp, { recursive: true });
  }

  /* The light worker reads a fused file as it reads the lidar's: a walk that saw nothing gives the same light. */
  const empty = fuseModel(lidar, { cellM: cm, boxes: [] }, origin);
  const got = [];
  globalThis.self = { postMessage: (msg) => got.push(msg) };
  await import('../public/shade/light-worker.js?fuse-test');
  const ask = async (msg) => { got.length = 0; self.onmessage({ data: msg }); for (let i = 0; i < 400 && !got.some((x) => x.type === 'built' || x.type === 'error' || x.type === msg.type); i++) await new Promise((r) => setTimeout(r, 10)); return got.find((x) => x.type !== 'progress'); };
  const day = Date.UTC(2025, 6, 1, 12), base = { lat, lng: -85, heightM: 0, canopy: 'measured' };
  const a = await ask({ ...base, type: 'model', file: lidar }); const aDay = await ask({ type: 'day', dayMs: day });
  const b = await ask({ ...base, type: 'model', file: empty }); const bDay = await ask({ type: 'day', dayMs: day });
  const c = await ask({ ...base, type: 'model', file: out }); const cDay = await ask({ type: 'day', dayMs: day });
  check('light worker: a fused file (half-metre grid) with nothing from the walk gives the lidar\'s light, on as many points; with the walk, the light follows the moved tree',
    a.type === 'built' && b.type === 'built' && c.type === 'built' && aDay.sunHours.length === bDay.sunHours.length && Math.abs(aDay.meanSun - bDay.meanSun) < 0.05 && Math.abs(aDay.areaM2.shade - bDay.areaM2.shade) < 2 && cDay.meanSun > 0,
    `points ${aDay.sunHours?.length}/${bDay.sunHours?.length}; mean sun ${aDay.meanSun?.toFixed(2)}/${bDay.meanSun?.toFixed(2)}/${cDay.meanSun?.toFixed(2)}; shade m2 ${aDay.areaM2?.shade}/${bDay.areaM2?.shade}; ${b.message || ''}`);
  delete globalThis.self;
}

/* ONE LEAF STATE PER LOT (passes.js; owner, 2026-10-29). */
{
  check('passes: a point fired 9 May or in November is leaf-off; 11 May, July and an undated one are not',
    leafOfMs(Date.UTC(2024, 4, 9)) === LEAF_OFF && leafOfMs(Date.UTC(2023, 10, 2)) === LEAF_OFF && leafOfMs(Date.UTC(2024, 4, 11)) === LEAF_ON && leafOfMs(Date.UTC(2023, 6, 1)) === LEAF_ON && leafOfMs(NaN) === 0);
  /* A 20 x 20 lot, a point every half meter from pass A; pass B over all of it, or only its east half. */
  const lotOf = (bOver, aLeaf, bLeaf) => {
    const xs = [];
    for (let x = 0.25; x < 20; x += 0.5) for (let y = 0.25; y < 20; y += 0.5) {
      xs.push([x, y, aLeaf]);
      if (x >= 20 - bOver) xs.push([x + 0.1, y, bLeaf]);
    }
    const c = makeColumns(xs.length);
    xs.forEach(([x, y, l], i) => { c.x[i] = x; c.y[i] = y; c.leaf[i] = l; });
    return c;
  };
  const one = onePass(lotOf(0, LEAF_ON, LEAF_OFF), [0, 0, 20, 20]);
  check('passes: a lot flown wholly in leaf is in leaf, and nothing is dropped', one.season === 'on' && one.dropped === 0 && one.cols.n === 1600);
  const seam = onePass(lotOf(10, LEAF_ON, LEAF_OFF), [0, 0, 20, 20]);
  check('passes: a summer pass over the whole lot and a spring pass over half: mixed, and every point of both kept (owner, 2026-11-04: never remove a lidar return)',
    seam.season === 'mixed' && seam.dropped === 0 && seam.cols.n === 2400 && seam.cols === seam.cols, `${seam.season} kept ${seam.cols.n}`);
  /* Two passes that each cover only half the lot: nothing to drop. */
  const xs = [];
  for (let x = 0.25; x < 20; x += 0.5) for (let y = 0.25; y < 20; y += 0.5) xs.push([x, y, x < 10 ? LEAF_OFF : LEAF_ON]);
  const split = makeColumns(xs.length);
  xs.forEach(([x, y, l], i) => { split.x[i] = x; split.y[i] = y; split.leaf[i] = l; });
  const mixed = onePass(split, [0, 0, 20, 20]);
  check('passes: a lot half flown bare and half in leaf, neither covering it, is mixed and keeps every point', mixed.season === 'mixed' && mixed.cols === split && mixed.off === 800 && mixed.on === 800, `${mixed.season} cover ${mixed.cover}`);
  const undated = makeColumns(10);
  check('passes: points that keep no date leave the season to the flight\'s dates', onePass(undated, [0, 0, 20, 20]).season === null);
}

if (failures) { console.log(`\n${failures} check(s) FAILED.`); process.exit(1); }
console.log('\nshade map: ok');
