/**
 * STEP 1, THE LOW-SPOT MAP, END TO END (water session).
 *
 * points (lib/ept.js) -> ground surface and roofs (lib/surface.js) ->
 * low spots, flow, the ground beside each building (lib/hydro.js) ->
 * one plain object a page or a report can draw from.
 *
 * Positions in the result are grid cells; `lngLat(row, col)` turns one back
 * into a place. Nothing here knows or keeps an address.
 */

import { fromMerc } from './ept.js';
import { fuseOnGrid } from './walkground.js';
import { makeColumns } from './las.js';
import { gridFor, groundSurface, inpaint, buildingMask } from './surface.js';
import { lowSpots, flow, foundation, MIN_AREA } from './hydro.js';
import { nad83Correction } from './datum.js';
import { rng, gauss } from './synthetic.js';
import { sortSpots } from './kinds.js';
import { shadeRoofs, coreRoofs } from './roofs.js';
import { trunksOf } from './trunks.js';
import { alignBuildings } from './overture.js';

/**
 * HOW DEEP A SPOT PURE NOISE DIGS, ON THIS FLIGHT (the noise floor).
 *
 * Flat ground, the same box, the same number of ground points per square
 * meter and the same scatter as the real cloud, `runs` times over with fresh
 * noise; the deepest spot of MIN_AREA or more inside `within` (the lot, in
 * cells) in each run. The floor is the deepest of those: a real spot has to
 * beat what noise did in every one of the runs. Flat is the worst case --
 * noise digs deepest where nothing drains -- so on a sloping yard this
 * floor is cautious. It answers the owner's second bar (7 of 10 predicted
 * spots really wet) before the field check, not after it.
 */
export function noiseFloor(bbox, lat, groundPerM2, scatter, { runs = 8, within = null, seed = 7 } = {}) {
  const g = gridFor(bbox, lat);
  const n = Math.round(groundPerM2 * g.W * g.H * g.cell * g.cell);
  const deepest = [];
  for (let k = 0; k < runs; k++) {
    const r = rng(seed + 7919 * k);
    const cols = makeColumns(n);
    for (let i = 0; i < n; i++) {
      cols.x[i] = bbox[0] + r() * (bbox[2] - bbox[0]);
      cols.y[i] = bbox[1] + r() * (bbox[3] - bbox[1]);
      cols.z[i] = scatter * gauss(r);
      cols.cls[i] = 2; cols.nret[i] = 1;
    }
    const raw = groundSurface(g, cols);
    const z = inpaint(g, raw.z);
    const se = Float32Array.from(raw.se, (v) => (Number.isFinite(v) ? v : 0.05));
    const { spots } = lowSpots(g, z, se, new Uint8Array(g.W * g.H));
    let d = 0;
    for (const s of spots) {
      if (s.area < MIN_AREA) continue;
      if (within && !(s.col >= within[0] && s.col < within[2] && s.row >= within[1] && s.row < within[3])) continue;
      d = Math.max(d, s.depth);
    }
    deepest.push(d);
  }
  deepest.sort((a, b) => a - b);
  return { floor: deepest[deepest.length - 1], runs: deepest };
}

/**
 * cols: the cloud's columns over `bbox` (EPSG:3857). lat: the box's middle.
 * epoch: the flight's decimal year (for the datum, lib/datum.js), or null to
 * leave the cloud where the octree put it.
 */
/**
 * GREEN IS NOT A ROOF (owner, 2026-10-19: "the row of evergreens at the back of my property read as roofs").
 * A cell the lidar alone calls roof is dropped when the USDA photo's vegetation index there (lib/naip.js) is
 * at least GREEN_SHARE of the open low ground's in the same photo -- the scene's own green, so a photo flown
 * in a drier year or another season is judged against itself. On the owner's lot: roofs 0.02-0.13, the
 * evergreens 0.27-0.36, open ground 0.35.
 */
export const GREEN_SHARE = 0.6;
export function greenVeto(mask, ndvi, ref, keep = null) {
  if (!ndvi || !(ref > 0)) return mask;
  const cut = Math.max(0.12, GREEN_SHARE * ref);
  return Uint8Array.from(mask, (v, i) => (v && (keep?.[i] || !(ndvi[i] >= cut)) ? 1 : 0));
}

export function analyse(cols0, bbox, lat, { epoch = null, shift: givenShift = null, cell = 1, within = null, nullRuns = 8, floor = null, useShadeRoofs = cell === 1, overture = null, ndvi = null, roofRule = 'core', walkGround = null } = {}) {
  /* THE FRAME, THE SHADE MAP'S (owner, 2026-10-17: "make sure your system is the exact same as the shade
     map"): the cloud is moved onto the web map's ground BEFORE it is gridded, by the published NAD83 ->
     ITRF transformation at the flight's epoch (lib/datum.js), as the shade map's cellOf(..., shift) does.
     So a cell here is the same piece of ground as the same cell in the shade map's grid (gridOver, same
     box), and everything after -- roofs, low spots, places -- is already where the photo has it. */
  const g = gridFor(bbox, lat, cell);
  const [midLng0, midLat0] = fromMerc([(bbox[0] + bbox[2]) / 2, (bbox[1] + bbox[3]) / 2]);
  /* The shift: the one the shade map kept on this map (tools.shade.data.lidar.shift, [dx, dy] in 3857
     units: the datum plus its photo-match residual), when given -- so the two maps grid the same points
     the same way; otherwise the datum alone at the flight's epoch. */
  const datum = givenShift ? { east: givenShift[0] * g.k, north: givenShift[1] * g.k, fromShade: true }
    : epoch ? nad83Correction(midLat0, midLng0, epoch) : { east: 0, north: 0 };
  let cols = cols0;
  if (datum.east || datum.north) {
    cols = { ...cols0, x: Float64Array.from(cols0.x, (v) => v + datum.east / g.k), y: Float64Array.from(cols0.y, (v) => v + datum.north / g.k) };
  }
  const raw = groundSurface(g, cols);
  /* THE WALKS' GROUND FUSED IN, where the map's yard walks have ground the core's rule believes (lib/walkground.js,
     the core session's fuseGround; owner 2026-12-08). Everything below stands on the fused ground; the lidar's own is
     kept (zLidar) to say what the walks changed. */
  const zLidar = inpaint(g, raw.z);
  const fusedGround = walkGround ? fuseOnGrid(g, zLidar, walkGround) : null;
  const z = fusedGround ? fusedGround.z : zLidar;
  const { mask: ownRoofs, fromClass6 } = buildingMask(g, cols, raw.z, z);
  /* ROOFS: the water map's own finder OR the shade map's (lib/roofs.js). Scored on the Chesapeake land use
     (FINDINGS H13): either alone is IoU 0.71-0.72, but they miss different roofs; together they find 91% of
     roof cells (98% within 1 m) at 77% precision (86% within 1 m). A missed roof is the worse error here --
     it becomes a fake low spot and a hole in the walls -- so the union. */
  let wall = ownRoofs;
  let shadeRoof = null;
  /* THE CORE SESSION'S ROOF RULE (lib/roofs.js coreRoofs; owner 2026-10-22: "use the same setup as the core
     session for finding roofs ... I want to drop overture buildings"): the detector's own lidar rule, its 2 m
     cells fitted to this 1 m grid; Overture's buildings are no longer used (its road and sidewalk lines still
     are, for paving). roofRule 'union' keeps the earlier rule, for the tools that compare them (FINDINGS H32). */
  const core = roofRule === 'core';
  let coreRoof = null;
  if (core) { coreRoof = coreRoofs(g, cols, z); wall = coreRoof; overture = overture ? { ...overture, building: null } : overture; }
  let trunks = null, crowns = null;
  if (useShadeRoofs && cols.n) {
    // the summer photo's green (ndvi, the shade map's naip.js reading) goes to the shared rule too: its low structures need it
    const sh = shadeRoofs(cols, bbox, lat, { green: ndvi && ndvi.length === g.W * g.H ? ndvi : null });
    // the core's rule misses the roof's edge (it sits inside: H32), so the shade map's finder is added to it
    if (sh.w === g.W && sh.h === g.H) { shadeRoof = sh.roof; wall = Uint8Array.from(core ? coreRoof : ownRoofs, (v, i) => (v || sh.roof[i] ? 1 : 0)); }
    // the tree trunks (lib/trunks.js), from the same structures pass: for the tree-root draw and the readings check
    try { const tf = trunksOf(cols, bbox, lat, { built: sh.built }); trunks = tf.trunks; crowns = tf.w === g.W && tf.h === g.H ? { lab: tf.lab, list: tf.crowns } : null; } catch { trunks = null; crowns = null; }
  }
  /* WITH OVERTURE'S BUILDINGS (lib/overture.js; owner 2026-10-19, "use that on top of current system"):
     on the 23 Chesapeake squares its buildings alone found 89% of roof cells at 89% precision, against the
     lidar finders' 91% at 77% (FINDINGS H20). ROOF_RULE: its buildings, plus any roof both lidar finders
     agree on (a shed, or a house newer than the map data). */
  let aligned = null;
  if (!core && overture?.building && overture.building.length === g.W * g.H) {
    // Overture's outlines moved onto the lidar's roofs first (lib/overture.js alignBuildings; H101)
    const both = Uint8Array.from(ownRoofs, (v, i) => (v && (!shadeRoof || shadeRoof[i]) ? 1 : 0));
    aligned = alignBuildings(g, overture, both);
    overture = { ...overture, building: aligned.building };
    wall = Uint8Array.from(overture.building, (b, i) => (b || both[i] ? 1 : 0));
  }
  // the photo's green vetoes what only the lidar called roof (Overture's buildings stand)
  let groundGreen = null;
  if (ndvi && ndvi.length === g.W * g.H) {
    const gz = [];
    for (let i = 0; i < ndvi.length; i++) if (!wall[i] && Number.isFinite(raw.z[i]) && Number.isFinite(ndvi[i])) gz.push(ndvi[i]);
    gz.sort((a, b) => a - b);
    groundGreen = gz.length > 50 ? gz[gz.length >> 1] : null;
    // what the core's rule calls roof stands (no pulse got through it); the rest goes where the photo is green
    wall = greenVeto(wall, ndvi, groundGreen, coreRoof || overture?.building || null);
  }
  const groundOk = new Uint8Array(g.W * g.H);
  for (let i = 0; i < groundOk.length; i++) groundOk[i] = !wall[i] && Number.isFinite(raw.z[i]) ? 1 : 0;
  const se = Float32Array.from(raw.se, (v) => (Number.isFinite(v) ? v : 0.05));

  // the flight's own density and scatter, over open ground
  let ground = 0, open = 0;
  const sds = [];
  for (let i = 0; i < cols.n; i++) if (cols.cls[i] === 2) ground++;
  for (let i = 0; i < wall.length; i++) {
    if (wall[i]) continue;
    open++;
    if (Number.isFinite(raw.sd[i]) && raw.n[i] >= 4) sds.push(raw.sd[i]);
  }
  sds.sort((a, b) => a - b);
  const groundPerM2 = ground / Math.max(1, open * g.cell * g.cell);
  const scatter = sds.length ? sds[sds.length >> 1] : 0.03;
  const nf = floor !== null ? { floor, runs: [] } : nullRuns ? noiseFloor(bbox, lat, groundPerM2, scatter, { runs: nullRuns, within }) : { floor: 0, runs: [] };

  const spots = lowSpots(g, z, se, wall, { floor: nf.floor });
  /* WHAT THE WALKS' GROUND CHANGED: the same low-spot and wall readings on the lidar's ground alone, counted beside
     the fused ground's (cells that pond 1 cm or more; walls the ground now falls toward, or no longer does) */
  let groundChange = null;
  if (fusedGround) {
    const was = lowSpots(g, zLidar, se, wall, { floor: nf.floor });
    const wet = (d) => { let n = 0; for (let i = 0; i < d.length; i++) if (d[i] >= 0.01) n++; return n; };
    let gained = 0, lost = 0;
    for (let i = 0; i < z.length; i++) { const a = was.depth[i] >= 0.01, b = spots.depth[i] >= 0.01; if (b && !a) gained++; else if (a && !b) lost++; }
    groundChange = { cells: fusedGround.cells, walkedM2: Math.round(fusedGround.walkedM2), easedM2: Math.round(fusedGround.easedM2), upM: fusedGround.up, downM: fusedGround.down,
      spotsWas: was.spots.length, spotsNow: spots.spots.length, pondCellsWas: wet(was.depth), pondCellsNow: wet(spots.depth), pondGained: gained, pondLost: lost };
  }
  // every return per cell, and the survey's water (class 9): what kind of spot each is (lib/kinds.js)
  const N = g.W * g.H;
  const perCell = { all: new Uint16Array(N), single: new Uint16Array(N), class9: new Uint16Array(N), tall: new Uint16Array(N), groundI: new Float64Array(N), groundN: new Uint16Array(N), roofI: new Float64Array(N), roofN: new Uint16Array(N), groundP75: 0 };
  const gInt = [];
  for (let i = 0; i < cols.n; i++) {
    if (cols.cls[i] === 7 || cols.cls[i] === 18) continue; // noise
    const [fc, fr] = g.toCell(cols.x[i], cols.y[i]);
    const c = Math.floor(fc), r = Math.floor(fr);
    if (c < 0 || r < 0 || c >= g.W || r >= g.H) continue;
    const j = r * g.W + c;
    if (perCell.all[j] < 65535) perCell.all[j]++;
    if (cols.nret[i] <= 1 && perCell.single[j] < 65535) perCell.single[j]++;
    if (cols.cls[i] === 9 && perCell.class9[j] < 65535) perCell.class9[j]++;
    if (cols.cls[i] === 2) { perCell.groundI[j] += cols.intensity[i]; perCell.groundN[j]++; if (!wall[j]) gInt.push(cols.intensity[i]); }
    else if (wall[j]) { perCell.roofI[j] += cols.intensity[i]; perCell.roofN[j]++; }
    else if (!wall[j] && cols.z[i] - z[j] >= 2 && perCell.tall[j] < 65535) perCell.tall[j]++;
  }
  gInt.sort((a, b) => a - b);
  perCell.groundP75 = gInt.length ? gInt[Math.floor(gInt.length * 0.75)] : 0;
  sortSpots(g, spots.spots, spots.depth, perCell, wall);
  const runoff = flow(g, z, wall);
  const beside = foundation(g, z, groundOk, wall);
  if (groundChange) {
    const before = new Map(foundation(g, zLidar, groundOk, wall).walls.map((w) => [w.i, w.fallAway]));
    let flipped = 0;
    for (const w of beside.walls) { const b = before.get(w.i); if (Number.isFinite(b) && Number.isFinite(w.fallAway) && (b < 0) !== (w.fallAway < 0)) flipped++; }
    groundChange.wallsFlipped = flipped; groundChange.walls = beside.walls.length;
  }

  // places: the grid is already on the web map's ground (the datum was applied to the points)
  const shift = { east: 0, north: 0 };
  const lngLat = (row, col) => fromMerc(g.toMerc(col, row));

  const seVals = Array.from(raw.se).filter(Number.isFinite).sort((a, b) => a - b);

  return {
    grid: g, z, zLidar: fusedGround ? zLidar : null, groundChange, rawZ: raw.z, sd: raw.sd, se, wall, ownRoofs, groundOk, spots, runoff, beside, shift, datum, lngLat, perCell, points: cols, trunks, crowns,
    stats: {
      cells: g.W * g.H,
      groundPointsPerM2: groundPerM2,
      scatter,
      medianSe: seVals.length ? seVals[seVals.length >> 1] : null,
      noiseFloor: nf.floor,
      noiseRuns: nf.runs,
      buildingCells: wall.reduce((s, v) => s + v, 0),
      buildingsFromClass6: fromClass6,
      overtureShift: aligned ? { applied: aligned.applied, eastM: aligned.dxM, southM: aligned.dyM, iou0: aligned.iou0, iou: aligned.iou } : null,
      spotsFound: spots.spots.length,
      spotsReported: spots.spots.filter((s) => s.reported).length,
      hollows: spots.spots.filter((s) => s.reported && s.kind === 'hollow').length,
    },
  };
}

/** The spots worth showing, as plain records (no cell lists). */
export function spotRecords(result, { within = null } = {}) {
  const g = result.grid;
  return result.spots.spots.filter((s) => s.reported).filter((s) => {
    if (!within) return true;
    return s.row >= within[1] && s.row < within[3] && s.col >= within[0] && s.col < within[2];
  }).map((s) => ({
    depthCm: +(s.depth * 100).toFixed(1),
    errorCm: +(s.sigma * 100).toFixed(1),
    areaM2: +s.area.toFixed(1),
    volumeL: Math.round(s.volume * 1000),
    againstBuilding: s.againstBuilding,
    atEdge: s.atEdge,
    kind: s.kind,
    measures: s.measures && {
      returnRatio: +s.measures.returnRatio.toFixed(2), class9Share: +s.measures.class9Share.toFixed(2),
      treesShare: +s.measures.treesShare.toFixed(2), intensityRatio: s.measures.intensityRatio === null ? null : +s.measures.intensityRatio.toFixed(2),
      lengthM: +s.measures.length.toFixed(1), widthM: +s.measures.width.toFixed(1), elongation: +s.measures.elongation.toFixed(1),
    },
    row: s.row, col: s.col,
    lngLat: result.lngLat(s.row, s.col).map((v) => +v.toFixed(7)),
    cellSize: g.cell,
  }));
}
