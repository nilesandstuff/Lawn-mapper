/**
 * THE LIDAR REFINED BY A YARD WALK (owner, 2026-11-23): "I do actually want the AR to override/correct/refine the
 * lidar. The lidar is coarse, messes up the edges of canopy, and can even be off on position... AR, so far, hasn't
 * demonstrated being good at seeing high up from the ground, and AR won't be very good at conveying how much light
 * gets through a canopy in that same way that lidar brightness can. So my thought is that we use AR to improve the
 * existing lidar shapes (in position and dimensions), drawing over them... while maintaining the light that passes
 * through the canopies. Note: please make some use of the finer resolution of ar. And don't directly modify the
 * actual lidar files... This needs to be a separate file that fuses the rasterized lidar shapes AND the AR shapes."
 *
 * fuseModel(lidar, plants, origin) -> a NEW model file ({ meta, arrays }, lidar-model.js format) on a grid HALF a
 * metre square (FUSE_SUB = 2 per lidar metre), the lidar's own layers (z0, dz, nz). The lidar file is read, never
 * written. What each part is trusted for:
 *
 *   WHERE: the walk's plants (the scan tool's `plants`, docs/MAPS.md "scan": square-foot boxes from lo to hi
 *   decimetres over the ground, already fitted onto the lidar's frame by the walk's roof corners) say where the plant
 *   matter is, at a foot's grain, at every height the walk saw it (no cap: the owner, 2026-11-23, "I don't think we
 *   should be handicapping ourselves by arbitrarily ignoring distant points, unless you demonstrate that they're just
 *   plain wrong"; the core session's range study the same day found them coarser, not wrong).
 *
 *   HOW DENSE: the lidar says how much light a metre of canopy stops (canopy.js mu, from what the laser got through).
 *   Inside each lidar cube (1 m square, one layer) the walk only MOVES that density to where the plant is: each
 *   half-metre cell takes mu x (its share of the walk's plant) / (the cube's mean share), so the cube's mean
 *   extinction is the lidar's own. Concentrating it leaves gaps (more light through on average, as a real crown's
 *   gaps do), it does not invent shade.
 *
 *   NEW SHAPE: plant the walk saw where the lidar has nothing at that height (an edge the lidar's 1 m blocks missed,
 *   a hedge under its noise floor) takes the density of the lidar's own canopy nearest it at that height (within
 *   BORROW_M), else one of its own (unlent: a dense shrub's low down, a bare or a leafy crown's higher), scaled by how
 *   much of the cell the walk filled.
 *
 *   POSITION: a lidar tree (a clump of tree columns, 8-neighbour) that the walk saw well (CLUMP_MIN_CELLS half-metre
 *   cells of plant in the band both see, SHIFT_BAND_M) is moved, whole and at every height, to where its cubes best
 *   overlap the walk's plant in that band, by up to SHIFT_MAX_M in half-metre steps, when the best overlap beats
 *   the unmoved one by SHIFT_GAIN. A crown the lidar caught leaning or a season's growth away is put back over the
 *   trunk and branches the walk saw.
 *
 *   EDGES: where the walk saw OPEN AIR (plants.seen, the core session's, 2026-11-23: per 2 ft square, the
 *   decimetres seen open from the ground up, up to 8 ft; openFromSeen), a lidar cube's density in the part seen open
 *   is gone (OPEN_KEEPS), and a cube seen open over half of it (OPEN_TAKES), with no plant seen in it, is
 *   emptied: the lidar's 1 m blocks (and the pooling of a sparse flight) spread a crown's skirt, a hedge's side or a
 *   low limb over air the phone looked through. Nothing is trimmed above what was seen open, or where the record
 *   says no claim (0) or not looked (255). ABOVE 8 FT (plants.seenHigh, a band of air seen open, openHighFromSeen)
 *   a cube is trimmed only after a walk in leaf, or where the lidar's cell is not a deciduous crown: in leaf-off
 *   months the phone sees straight through a bare crown, and that is not "no tree" (the owner, 2026-11-23).
 *
 *   AIR SEEN EMPTY IN ANY SEASON (plants.clearHigh, the core session's, 2026-11-24, docs/SCAN-PLAN.md 62; read by
 *   openHighFromSeen into `openBare`): above 8 ft, a half-metre block the walk's sight lines crossed for 8 m or more
 *   with NOTHING seen in it. A bare crown still stops some lines through it (0.58 a metre in the sparsest quarter of
 *   the crowns measured), so that is air in leaf-off months too, and it trims a lidar cube as `openHigh` does but
 *   with no season or deciduous test: the owner's three reasons to take lidar crown away (2026-11-24) are branches
 *   cut since the flight, whole trees gone, and lidar shapes drifted off the real canopy.
 *
 *   A TREE GONE (the owner, 2026-11-24: "Zero branches (or a trunk) seen within a certain distance of the ground
 *   where lidar says there should be tree, means that tree is gone"): a lidar tree clump (8-neighbour, so touching
 *   canopies are one clump and a woodline is never taken by this) with GONE_SHARE or more of its crown from 8 to 30 ft
 *   (GONE_MIN_CELLS half-metre cells of it at the least) in `openBare` air, and no plant the walk saw anywhere in its
 *   footprint, is taken away whole, every layer, its top above 30 ft too. Counted the way scan/lib/clear-measure.js
 *   counts it (half-metre cells of the lidar's cubes, a cell inside when half its layer is in the band).
 *
 *   THE LEAVES (owner, 2026-11-23: "seeing sky points through a tree canopy when the leaves are off should not be a
 *   signal that there's no tree there"): a walk made in leaf-off months (las.js leafOfMs: 1 November to 10 May) sees
 *   a deciduous crown's BRANCHES, not where its leaves will be, so inside a lidar cube of a deciduous crown (its summer
 *   copy muOn denser than mu) the density stays the lidar's, evenly, after such a walk; the walk may still move the
 *   tree and add plant the lidar did not have. A walk in leaf, or an evergreen, refines at every height.
 *
 *   BUILT THINGS THE WALKS SAW (plants.structures, the core session's, 2026-11-27; the owner: "add structures to the
 *   colors (and fused maps). There's 2 types of structures really. Solid structures, and structures like decks, that
 *   water can pass through"; structuresFromWalk): where the lidar has no roof or low structure, a SOLID square (a
 *   wall, a shed, a pillar) stands from the ground to the walk's top and stops all light over the share of the
 *   half-metre cell it covers (the area rule the plants use); a deck (OPEN) is a slab of boards at its walking surface
 *   stopping DECK_STOP of the light through it, and the ground under it is left as it is. Only ADDED: one walk's
 *   labels have not earned the right to remove a lidar roof or structure (the owner: overwrite only "if there's a high
 *   degree of confidence"). A cell takes the kind STRUCTURE (4), or OPEN_STRUCTURE (6, the fused file's only: rain
 *   passes) where no crown stands over it; under a crown the crown keeps the kind, and arrays.walk (4 a structure
 *   added, 5 a deck added) says what the walk put there either way.
 *
 *   A ROOF OVER OPEN AIR (structures.roofUnder, the core session's, 2026-12-31; docs/TWIN-TUNING.md 6.102; ROOF_OVER_AIR,
 *   OFF): an eave or a porch's roof the walks saw from below comes as a SOLID square like a wall, so it stood here from the
 *   ground up. The layer says how high its underside is. Switched on, a cell's share of such squares is open below the
 *   metre layer the underside is in and stands in that layer whole (blockShare: a slab a layer thick, so it may hang up to
 *   a layer lower than it is, never higher); the walls in the same cell stand from the ground as they did. Not over a
 *   lidar roof or structure, whose column is the lidar's. The kind stays 4: built, no rain comes through.
 *
 *   A DECK UNDER A CEILING (structures.deckUnder and deckRoof, the core session's, 2026-12-31; docs/TWIN-TUNING.md 6.104;
 *   DECK_UNDER_ROOF, OFF): where the walks saw a deck's boards AND a ceiling over them the record's kind is 4, so a block
 *   stood here from the ground to over the ceiling and the deck was lost. Switched on, that square's share is out of the
 *   block, its boards lie at their own height as any deck's do, and the ceiling stands as a layer at its underside where the
 *   block reached it, else not at all (whether it is real is not known). Not over a lidar roof or structure. The cell's kind
 *   is 4 where a roof or a wall stands in it, else 6 (a deck).
 *
 *   THE WALKS' VERDICT ON THE LIDAR'S BUILT SHAPES (the owner, 2026-11-27: "'lidar says there's a building here. Yup
 *   there is, but the shape is a bit off' or 'it's a deck, not a building'... lidar doesn't actually know how far in
 *   the walls sit, and it can get confused when trees touch the building"; the core session judges each lidar shape
 *   from the pooled walks, scan/tools/surfaces.py --lidar): where its squares cover BUILT_VERDICT_SHARE of a lidar
 *   roof or structure cell, kind 6 ("not built here": a tree read as a building, an edge past the walls under a
 *   touching crown) makes the cell no longer built, its opaque cubes (the built thing: seasonal.js stands a structure
 *   solid, a roof comes out opaque) taking the nearest lidar canopy's density at that height (BORROW_M) or PLANT_MU,
 *   so the refine then thins or moves it by what the walk saw; kind 5 ("a deck, not a building") clears the opaque
 *   cubes and lays the deck's slab. Kind 4 over a lidar roof changes nothing (eaves are roof).
 *
 *   THE WALKS' GROUND (the owner, 2026-12-08: "Can you explain why the ground height isn't being used for the other
 *   maps? That is, after-all, the whole point of this... To use the data from AR to improve the data given to the
 *   other maps"; walkGroundFromCover): the cover's `ground`, on the squares its `groundTrust` believes (two separate
 *   passes or more agreeing within 2 in, the core session's poolPasses), is fused with the lidar's ground by
 *   public/lib/walk-ground.js fuseGround and NO OTHER WAY (CLAUDE.md, "The walk's ground has one home too"): the walks'
 *   ground on believed squares, eased out over 8 squares, the lidar's everywhere else. Each half-metre cell takes the
 *   mean of the correction (fused less lidar) over the cover squares whose middles fall in it; a cell no correction
 *   reaches keeps the lidar's ground exactly. It is done FIRST, so everything that stands on the ground (the walk's
 *   plants, its walls and decks, the light's phone height) stands on the fused one. The lidar's cubes stay where the
 *   lidar put them (absolute heights). The tree-gone count and the tree move still read the lidar's own ground: they
 *   judge the lidar's crown in the lidar's place.
 *
 *   AS DENSE AS THE WALKS' PHOTOS SHOW IT (plants.solved, the core session's, 2026-12-24; docs/TWIN-TUNING.md 6.45, 6.46;
 *   solvedFromPlants, asSolved): a photo that looks up through a bare tree says how much light comes along each line, and
 *   where many lines from several places cross a block of plant (2 m a side), how dense that block is can be solved for,
 *   as a scanner does it (scan/tools/tune_thin.py). The record says, block by block, for the lidar's plant and the walks'
 *   own apart, what the block should stop; the cells that hold plant there are scaled to it, never past SOLVED_MOST times
 *   nor SOLVED_CAP a metre; plant is put where many dark lines cross and nothing stood; and a block with next to nothing
 *   left, crossed by many lines of which three in ten see clear sky, is emptied for good. It is asked of the BARE copy, for every photo there is was taken in
 *   December: in leaf only what is emptied for good goes too, what is put stands as dense as it does bare, and nothing
 *   scaled is left less dense in leaf than bare. Not touched: what is built, the ground, the walks' own plant under 6.6 ft
 *   (no picture looks through it against the sky), and all plant no photo saw from places enough. Done LAST, on the
 *   finished cells, for that is what the photos were asked about.
 *     WHAT IS KEPT IS WHAT A BLOCK STOPS IN ALL, not how dense its cells are: a line of sight measures the sum of what
 *   stands along it and knows nothing of how that is shared out among cells. So when the lidar is laid by another rule
 *   (fewer cells and denser, or more and thinner, or the same cells with another number) the block's cells are scaled to
 *   the same sum, and the light along the lines stays what the photos showed. BUT where the lidar was laid by the same rule
 *   as when it was asked (layingOf) and a block holds less than it did, somebody has taken a part of it away (the shade
 *   map's eraser, the owner's on a walk's plants): then what is left keeps the factor it was given, and the part taken away
 *   is not pressed into the rest.
 *
 * muOn (the summer copy) is fused the same way; what the walk adds takes that copy's own density of a crown near it, or unlent's.
 */
import { toMerc, mercScale } from './ept.js';
import { leafOfMs, LEAF_ON } from './las.js';
import { SOLID_MU } from './canopy.js';
import { walkGroundM, fuseGround, FROM, GROUND_NOT_SEEN } from '../lib/walk-ground.js';

/* AS DENSE AS THE WALKS' PHOTOS SHOW IT (plants.solved, above; core session, 2026-12-24). 1: read. 0, THE WAY BACK: not read, and the fusing's version goes back to 10 with it, so that every kept file is made again without it */
export const SOLVED_READ = 1;
export const SOLVED_MOST = 4;         // no cell is made so many times as dense as it was and more (tune_thin.py `most`)
export const SOLVED_CAP = 2.3;        // ...nor past so much a metre (its `cap`; a cell that is denser already is not thickened)
export const FUSE_SUB = 2;            // half-metre cells per lidar metre
export const PLANT_TRUST_M = Infinity; // no cap on the walk's heights (the owner, 2026-11-23)
export const PLANT_MU = 2.3;          // a cube of plant the lidar did not see: stops 90% of the light a metre
/* ...AND HIGH UP, WHERE THE PICTURES CAN TELL (core session, 2026-12-24; docs/TWIN-TUNING.md 6.38, 6.39): plant only the walks have, over PLANT_LOW_M up, with no lidar crown near it to say. A cell of it
   wholly filled stops 0.15 of the light a metre with the leaves off (asked of how much sky shows through it in two videos and in the photos of thirteen walks on two lots: 0.03 to 0.17), as the
   lidar's own bare plant does; at PLANT_MU it stood four times as dense as a summer crown. In leaf no picture says; as it stands bare as the lidar's plant does, it is given what the lidar's
   crowns are given in leaf (seasonal.js: G x LAD). 0: PLANT_MU, as before. Under PLANT_LOW_M no picture looks through it against the sky, and a hedge may well be dense: left as it was */
export const PLANT_BARE_MU = 0.15;
export const PLANT_LEAF_MU = 0.5;
export const PLANT_LOW_M = 2;
export const PLANT_LENT = 1;          // 0: no lidar crown lends its density (tune-score.mjs asks so how much of a cell the walks filled)
export const BORROW_M = 2;            // ...unless a lidar crown within this, at that height, says how dense it is
export const SHIFT_BAND_M = [1.5, Infinity]; // the heights both see, for moving a tree (from 5 ft up, every height)
export const SHIFT_MAX_M = 2;
export const SHIFT_GAIN = 1.3;        // the best overlap must beat the unmoved one by this much
/* AND THE WALK MUST HAVE SEEN PLANT IN THIS SHARE OF THE TREE'S CUBES where it is put (core session, 2026-12-23; docs/TWIN-TUNING.md 6.36). A "tree" here is every crown that
   touches another, so in a wood it is the wood: one walk's few hundred cubes of plant slid 100,000 of them by up to 2 m, and the light on a third of the lawn with it */
export const SHIFT_SHARE = 0.1;
export const CLUMP_MIN_CELLS = 12;    // half-metre cells of the walk's plant in the band, at the least, to move a tree
export const GONE_BAND_FT = [8, 30];  // a tree gone: judged on its crown in these heights (the walk's clearHigh reach)
export const GONE_SHARE = 0.9;        // ...this much of it in air the walk saw empty in any season
export const GONE_MIN_CELLS = 8;      // ...out of this many half-metre cells of crown in the band, at the least
export const OPEN_STRUCTURE = 6;      // the fused file's kind for a deck: built, off the ground, rain passes (lidar files: 0-5)
export const BUILT_VERDICT_SHARE = 0.5; // a walk's verdict on a lidar built cell (not built, a deck) holds where its squares cover this much of the half-metre cell
/* What becomes of a lidar cube the walk saw partly open (core session, 2026-12-24: docs/TWIN-TUNING.md 6.41, 6.42; asked of how much sky the videos show through the trees. 1 and 1 were the rule until fusing 10) */
export const OPEN_KEEPS = 0;          // the density of the open part: 1, all of it goes to the rest of the cube (its mean kept); 0, it is gone
export const OPEN_TAKES = 0.5;         // a cube seen open over this share is emptied whole (1: only one open all through)
export const PLANT_MOVES = 1;         // where the walk saw plant in part of a lidar cube: 1, the cube's density goes there from the rest; 0, the cube stands as the lidar has it
export const OPEN_HIGH_TRIMS = 1;     // plants.seenHigh trims (after a walk in leaf, or a cell not a deciduous crown): 1; only plants.clearHigh does: 0
export const DECK_STOP = 0.95;        // the share of the light a deck's boards stop (the gaps between boards pass the rest)
/* NOTHING THE WALKS SAW IS LEFT OUT BECAUSE THE LIDAR HAS A ROOF THERE (core session, 2026-12-25; docs/LIDAR-GATES.md rows 3, 4, 10, 17, 21): each asks who LOOKED there, never how near the
   lidar's shape is. LIVE SINCE 2026-12-25 (docs/TWIN-TUNING.md 6.68): UNBUILT_BY_LOOK 1 and BUILT_OVER_LIDAR 2; the rest 0, judged and refused or not asked. At 0, all of them, the file comes out as by 11 to the last bit.
   Which of them were on is written into meta.fused.switches. The two that are live have a part of their own in FUSE_VERSION; raise it with any other that ships */
export const UNBUILT_BY_LOOK = 1;     // 1: a lidar built cube the walks say is not built keeps plant only where the walks saw plant, or, where nobody saw air, as a lidar crown within BORROW_M at that height has it or over a tree the walks saw stand there; 0: plant all through, PLANT_MU where no crown is near
export const PLANT_BY_ROOF = 0;       // 1: beside a roof's own solid cubes and over them the walks' plant and air count as anywhere (the sky's too); 0: nothing they saw counts in a whole metre cube with a lidar roof in it
export const BUILT_OVER_LIDAR = 2;    // 1: a wall or a deck the walks saw higher than the lidar's roof or shed stands on over it, as high as the record's top (the taller of the lidar's and theirs, a filled square's its neighbours'); 2: only as high as they saw each square stand themselves (structures.seenTops; nothing over a roof where the record has no such layer); 0: the lidar's height is the last word
export const AIR_UNDER_ROOF = 0;      // 1: a cube of a lidar roof's column the walks saw open over OPEN_TAKES of its height is air (under eaves, a porch, past the roof's true edge), the rest of the column kept; 0: solid to the ground
export const SKY_OPENS_ROOFS = 0;     // 1: the sky two walks or more saw through a lidar roof (plants.skyOpen.openRoof, a layer of its own) opens it; 2: any sky the record has, for a trial (sky_open.py keeps that layer only where the lidar has a CROWN: no effect over a roof in the open is no answer); 0: never
export const DECK_KEEPS_ROOF = 0;     // 1: the verdict "a deck" clears the lidar's cubes up to a person's height over the boards, and on as far as air was seen; a roof over the deck stays; 0: it clears the whole column
/* A ROOF OVER OPEN AIR HANDED ON AS ONE (core session, 2026-12-31; docs/TWIN-TUNING.md 6.102; above). OFF: nothing here reads the layer, and the file comes out as before to the last bit, with the layer in the record or without. ITS WAY BACK IS 0 */
export const ROOF_OVER_AIR = 0;       // 1: open air under a roof the walks saw from below, and the roof stands as a layer at its underside; 2: open below, and nothing stands where nothing stood before (the roof only where the square's own block reached it); 0: a block from the ground up
/* A DECK UNDER A CEILING (core session, 2026-12-31; docs/TWIN-TUNING.md 6.104; above). OFF: nothing here reads the two layers, and the file comes out as before to the last bit. ITS WAY BACK IS 0 */
export const DECK_UNDER_ROOF = 0;     // 1: the boards the walks saw under a ceiling lie as a deck's, open over them, the ceiling a layer at its underside where the block reached it; 0: a block from the ground up. It goes with ROOF_OVER_AIR at any of its numbers
export const DECK_HEADROOM_M = 1.8;   // ...what stands lower than this over the boards is the lidar's own metre of the deck (a rail, a bench), no roof over it
export const SHIFT_LEAVES_OLD = 0;    // 1: a moved crown is taken from its old place only where air was seen there; 0: everywhere
export const COUNT_LOST = 0;          // 1: counts what the walks saw that has no place in this file (meta.fused.lost); changes nothing in it
/** The fusing's own build, written into meta.fused.version: bump it whenever what fuseModel makes changes. */
// (10, and 1 for the solve, and 2 for either of the two above that ask who looked: so each way back has a number of its own, and every kept file is made again with it)
export const FUSE_VERSION = 10 + (SOLVED_READ ? 1 : 0) + (UNBUILT_BY_LOOK || BUILT_OVER_LIDAR ? 2 : 0) + (ROOF_OVER_AIR ? 4 : 0) + (DECK_UNDER_ROOF ? 8 : 0); // (and 4 for a roof over open air: 17 with it; and 8 for a deck under a ceiling: 21 with it, 25 with both.) 13: a lidar building the walks saw through goes without leaving a thicket (UNBUILT_BY_LOOK), and the walks' walls stand over a low lidar roof as high as they were seen (BUILT_OVER_LIDAR 2). 12: those without the solve. 11: the plant as dense as the walks' photos show it, where the record says so (plants.solved); a record without it comes out as by 10 to the last bit. 10: the density of a lidar cube's open part is gone, not pressed into the rest, and a cube over half open is emptied (OPEN_KEEPS, OPEN_TAKES). 9: plant only the walks have, high up, no longer as dense as a hedge (PLANT_BARE_MU, PLANT_LEAF_MU). 8: a tree is moved only when the walk saw a tenth of it (SHIFT_SHARE). 7: the walks' believed ground (plants.cover ground, walk-ground.js fuseGround).2: no height cap; a deciduous crown's density kept even after a leaf-off walk. 3: open air above 8 ft (seenHigh). 4: air seen empty in any season (clearHigh), and a tree gone. 5: the walks' walls and decks (plants.structures). 6: the walks' verdicts on the lidar's built shapes (not built here; a deck)
const ROOF_UNDER_LEAST = 15, ROOF_UNDER_NOT_KNOWN = 255; // structures.roofUnder: under the first it is no height of a roof's underside (0: not a roof over open air), and at the last nobody knows it
const R_EARTH = 6378137;              // scan/lib/frames.js: the walk's local frame is a sphere of this radius

/** A walk's local metres east/north of `origin` [lng, lat] -> [lng, lat] (scan/lib/frames.js fromLocal). */
export function fromLocal(origin, [e, n]) {
  const k = Math.cos((origin[1] * Math.PI) / 180);
  return [origin[0] + (e / (R_EARTH * k)) * (180 / Math.PI), origin[1] + (n / R_EARTH) * (180 / Math.PI)];
}

/**
 * The walk's plants on the fused grid: per half-metre cell and lidar layer, the share of it (0..1) the walk saw
 * plant in (area x height). `grid` is the FINE grid (cell, cellY in 3857 units), `layers` the lidar's.
 */
export function plantShare(plants, origin, grid, layers, groundAt) {
  const { w, h } = grid, { z0, dz, nz } = layers;
  const share = new Float32Array(w * h * nz);
  const cm = plants.cellM || 0.3048;
  const cy = grid.cellY || grid.cell;
  const cellArea = grid.cell * cy;
  for (const [i, j, lo, hi] of plants.boxes || []) {
    /* The box's corners in 3857, through degrees (never metres added onto toMerc: that stretches by 1/cos lat). */
    const [x0, y0] = toMerc(fromLocal(origin, [i * cm, j * cm]));
    const [x1, y1] = toMerc(fromLocal(origin, [(i + 1) * cm, (j + 1) * cm]));
    const c0 = Math.floor((x0 - grid.x0) / grid.cell), c1 = Math.floor((x1 - grid.x0) / grid.cell);
    const r0 = Math.floor((grid.y1 - y1) / cy), r1 = Math.floor((grid.y1 - y0) / cy);
    for (let r = Math.max(0, r0); r <= Math.min(h - 1, r1); r++) for (let c = Math.max(0, c0); c <= Math.min(w - 1, c1); c++) {
      const ox = Math.min(x1, grid.x0 + (c + 1) * grid.cell) - Math.max(x0, grid.x0 + c * grid.cell);
      const oy = Math.min(y1, grid.y1 - r * cy) - Math.max(y0, grid.y1 - (r + 1) * cy);
      if (!(ox > 0 && oy > 0)) continue;
      const a = (ox * oy) / cellArea, g = groundAt(c, r);
      const zLo = g + Math.min(lo, PLANT_TRUST_M * 10) / 10, zHi = g + Math.min(hi, PLANT_TRUST_M * 10) / 10;
      if (!(zHi > zLo)) continue;
      for (let l = Math.max(0, Math.floor((zLo - z0) / dz)); l < nz && z0 + l * dz < zHi; l++) {
        const f = (Math.min(zHi, z0 + (l + 1) * dz) - Math.max(zLo, z0 + l * dz)) / dz;
        if (f > 0) share[(r * w + c) * nz + l] = Math.min(1, share[(r * w + c) * nz + l] + a * f);
      }
    }
  }
  return share;
}

/**
 * Where the walk saw open air (plants.seen) on the fused grid: metres open from the ground per half-metre cell, NaN
 * where the record makes no claim (0) or the walk never looked (255). Async: the bytes are deflated (zlib).
 */
export async function openFromSeen(seen, origin, grid, { inflate = null } = {}) {
  const out = new Float32Array(grid.w * grid.h).fill(NaN);
  if (!seen?.clearTo || !(seen.w > 0) || !(seen.h > 0)) return out;
  const raw = Uint8Array.from(atob(seen.clearTo), (ch) => ch.charCodeAt(0));
  const bytes = inflate ? await inflate(raw) : new Uint8Array(await new Response(new Blob([raw]).stream().pipeThrough(new DecompressionStream('deflate'))).arrayBuffer());
  if (bytes.length < seen.w * seen.h) return out;
  const cm = seen.cellM || 0.6096, cap = (seen.capDm ?? 24), notSeen = seen.notSeen ?? 255;
  const cy = grid.cellY || grid.cell;
  /* each fused cell reads the 2 ft square under its middle */
  const sw = toMerc(fromLocal(origin, [seen.i0 * cm, seen.j0 * cm]));
  const ne = toMerc(fromLocal(origin, [(seen.i0 + seen.w) * cm, (seen.j0 + seen.h) * cm]));
  for (let r = 0; r < grid.h; r++) for (let c = 0; c < grid.w; c++) {
    const x = grid.x0 + (c + 0.5) * grid.cell, y = grid.y1 - (r + 0.5) * cy;
    const sc = Math.floor(((x - sw[0]) / (ne[0] - sw[0])) * seen.w), sr = Math.floor(((y - sw[1]) / (ne[1] - sw[1])) * seen.h);
    if (sc < 0 || sr < 0 || sc >= seen.w || sr >= seen.h) continue;
    const b = bytes[sr * seen.w + sc];
    if (b === notSeen || b === 0) continue;
    out[r * grid.w + c] = Math.min(b, cap) / 10;
  }
  return out;
}

/**
 * Where the walk saw open air ABOVE 8 ft (plants.seenHigh, the core session's, 2026-11-23): per 2 ft square, the
 * biggest band of air seen open, lo..hi in units of unitDm (2 dm) over the ground. On the fused grid: { lo, hi },
 * metres over the ground per half-metre cell, NaN where the record makes no claim (0, 0) or the walk never looked
 * (255, 255). Async: the bytes are deflated (zlib).
 */
export async function openHighFromSeen(seenHigh, origin, grid, { inflate = null } = {}) {
  const lo = new Float32Array(grid.w * grid.h).fill(NaN), hi = new Float32Array(grid.w * grid.h).fill(NaN);
  const sh = seenHigh;
  if (!sh?.bands || !(sh.w > 0) || !(sh.h > 0)) return { lo, hi };
  const raw = Uint8Array.from(atob(sh.bands), (ch) => ch.charCodeAt(0));
  const bytes = inflate ? await inflate(raw) : new Uint8Array(await new Response(new Blob([raw]).stream().pipeThrough(new DecompressionStream('deflate'))).arrayBuffer());
  if (bytes.length < 2 * sh.w * sh.h) return { lo, hi };
  const cm = sh.cellM || 0.6096, unit = (sh.unitDm ?? 2) / 10, notSeen = sh.notSeen ?? 255;
  const cy = grid.cellY || grid.cell;
  const sw = toMerc(fromLocal(origin, [sh.i0 * cm, sh.j0 * cm]));
  const ne = toMerc(fromLocal(origin, [(sh.i0 + sh.w) * cm, (sh.j0 + sh.h) * cm]));
  for (let r = 0; r < grid.h; r++) for (let c = 0; c < grid.w; c++) {
    const x = grid.x0 + (c + 0.5) * grid.cell, y = grid.y1 - (r + 0.5) * cy;
    const sc = Math.floor(((x - sw[0]) / (ne[0] - sw[0])) * sh.w), sr = Math.floor(((y - sw[1]) / (ne[1] - sw[1])) * sh.h);
    if (sc < 0 || sr < 0 || sc >= sh.w || sr >= sh.h) continue;
    const q = 2 * (sr * sh.w + sc), a = bytes[q], b = bytes[q + 1];
    if ((a === notSeen && b === notSeen) || !(b > a)) continue;
    lo[r * grid.w + c] = a * unit; hi[r * grid.w + c] = b * unit;
  }
  return { lo, hi };
}

/**
 * THE AIR THE WALKS' PHOTOS SEE STRAIGHT THROUGH TO THE SKY (plants.skyOpen, the core session's, 2026-12-23; scan/tools/sky_open.py, docs/TWIN-TUNING.md
 * 6.29; the owner's idea: "draw rays... that find space that's definitely open. And use that to determine where trees definitely aren't"). A bit a metre layer over the ground
 * on 2 ft squares, once for the trees bare and once, asked of a wider hole, for the trees in leaf. -> { open(f, a, b), leaf(f, a, b) }: is the air a..b metres over the
 * ground of the fused cell f open all the way; or null. Async: the bytes are deflated (zlib). `openRoof`, where the record has it: the same bits, only where two walks or
 * more saw the sky, the lidar's roofs not left out -> roof(f, a, b); null without.
 */
export async function skyFromPlants(sky, origin, grid, { inflate = null } = {}) {
  if (!sky?.open || !(sky.w > 0) || !(sky.h > 0) || !(sky.layers > 0) || !(sky.layerM > 0)) return null;
  const by = Math.ceil(sky.layers / 8), n = sky.w * sky.h * by;
  const unpack = async (b64) => {
    const raw = Uint8Array.from(atob(b64), (ch) => ch.charCodeAt(0));
    return inflate ? inflate(raw) : new Uint8Array(await new Response(new Blob([raw]).stream().pipeThrough(new DecompressionStream('deflate'))).arrayBuffer());
  };
  const bare = await unpack(sky.open), leafy = sky.openLeaf ? await unpack(sky.openLeaf) : bare, two = sky.openRoof ? await unpack(sky.openRoof) : null;
  if (bare.length < n || leafy.length < n || (two && two.length < n)) return null;
  const cm = sky.cellM || 0.6096, cy = grid.cellY || grid.cell, sq = new Int32Array(grid.w * grid.h).fill(-1);
  const sw = toMerc(fromLocal(origin, [sky.i0 * cm, sky.j0 * cm])), ne = toMerc(fromLocal(origin, [(sky.i0 + sky.w) * cm, (sky.j0 + sky.h) * cm]));
  for (let r = 0; r < grid.h; r++) for (let c = 0; c < grid.w; c++) {
    const sc = Math.floor(((grid.x0 + (c + 0.5) * grid.cell - sw[0]) / (ne[0] - sw[0])) * sky.w), sr = Math.floor(((grid.y1 - (r + 0.5) * cy - sw[1]) / (ne[1] - sw[1])) * sky.h);
    if (sc >= 0 && sr >= 0 && sc < sky.w && sr < sky.h) sq[r * grid.w + c] = sr * sky.w + sc;
  }
  const from = sky.fromM || 0, lm = sky.layerM, ask = (bits) => (f, a, b) => {
    const q = sq[f]; if (q < 0 || !(b > a)) return false;
    const l0 = Math.floor((a - from) / lm + 1e-6), l1 = Math.ceil((b - from) / lm - 1e-6) - 1; if (l0 < 0 || l1 >= sky.layers) return false;
    for (let l = l0; l <= l1; l++) if (!(bits[q * by + (l >> 3)] & (1 << (l & 7)))) return false;
    return true;
  };
  return { open: ask(bare), leaf: ask(leafy), roof: two ? ask(two) : null }; // roof: seen open by two walks or more, over the lidar's roofs too (SKY_OPENS_ROOFS)
}

/**
 * The built things the walks saw (plants.structures, docs/MAPS.md) on the fused grid: per half-metre cell the share
 * (0..1) of it a SOLID square covers and the tallest such square's top (metres over the ground), the same for OPEN
 * squares (a deck: its walking surface), and the share kind-6 squares cover ("the lidar's built thing is not here", the
 * walks' verdict on a lidar shape). A solid or open square with no top (0) is left out: there is no height to stand it to.
 * `seen`, only where the record has the layer (structures.seenTops, 2026-12-25; surfaces.py's study word seen-tops): how high the WALKS themselves saw each square stand, by cell the
 * squares in it one by one, { solid, open } each a Map cell -> [metres over the ground, share of the cell, the next square's..] (BUILT_OVER_LIDAR 2).
 * `roofs`, only where the record has such a square (structures.roofUnder, 2026-12-31; surfaces.py's study word roof-open): the solid squares that are a roof over open air, by cell a Map
 * cell -> [its underside in metres over the ground, share of the cell, the next square's..]. They are in `solid` and `solidTop` too, as ever; only blockShare and builtTopAt read them so.
 * `decks`, only where the record has such a square (structures.deckUnder and deckRoof, 2026-12-31; its study word deck-under): the solid squares with a deck's boards under a ceiling, by cell a Map cell ->
 * [the boards in metres over the ground, share of the cell, the ceiling's underside or 0 where nobody knows it, 1 where the square is in `solid` and 0 where it has no top and stands nowhere, the next
 * square's four..]. A map of its own: never in `open`, whose half a cell is the verdict "a deck" on a lidar roof. Only blockShare, builtTopAt and boardsAt read it.
 * Async: the bytes are deflated (zlib).
 */
export async function structuresFromWalk(structures, origin, grid, { inflate = null } = {}) {
  const n = grid.w * grid.h;
  const out = { solid: new Float32Array(n), solidTop: new Float32Array(n), open: new Float32Array(n), openTop: new Float32Array(n), notBuilt: new Float32Array(n), squares: 0 };
  const st = structures;
  if (!st?.kinds || !st?.tops || !(st.w > 0) || !(st.h > 0)) return out;
  const unpack = async (b64) => {
    const raw = Uint8Array.from(atob(b64), (ch) => ch.charCodeAt(0));
    return inflate ? inflate(raw) : new Uint8Array(await new Response(new Blob([raw]).stream().pipeThrough(new DecompressionStream('deflate'))).arrayBuffer());
  };
  const kinds = await unpack(st.kinds), tops = await unpack(st.tops);
  if (kinds.length < st.w * st.h || tops.length < st.w * st.h) return out;
  const seen = st.seenTops ? await unpack(st.seenTops).catch(() => null) : null;
  if (seen?.length >= st.w * st.h) out.seen = { solid: new Map(), open: new Map() };
  const underB = st.roofUnder ? await unpack(st.roofUnder).catch(() => null) : null, under = underB?.length >= st.w * st.h ? underB : null, roofs = new Map(); // (one that cannot be read: none, as ever)
  const [boards, lids] = st.deckUnder && st.deckRoof ? await Promise.all([st.deckUnder, st.deckRoof].map((b) => unpack(b).catch(() => null))) : [], deckAt = boards?.length >= st.w * st.h && lids?.length >= st.w * st.h ? boards : null, decks = new Map(); // (both or none)
  const cm = st.cellM || 0.3048, unit = (st.unitDm ?? 1) / 10, cy = grid.cellY || grid.cell, cellArea = grid.cell * cy;
  for (let r = 0; r < st.h; r++) for (let c = 0; c < st.w; c++) {
    const q = r * st.w + c, k = kinds[q], t = tops[q] * unit;
    const stands = ((k === 4 || k === 5) && t > 0) || k === 6, deck = deckAt !== null && k === 4 && deckAt[q] > 0; // 6: the lidar's built thing is not here (no top needed)
    if (!stands && !deck) continue; // (a deck under a ceiling that has no top: only `decks` knows of it)
    if (stands) out.squares++;
    const [x0, y0] = toMerc(fromLocal(origin, [(st.i0 + c) * cm, (st.j0 + r) * cm]));
    const [x1, y1] = toMerc(fromLocal(origin, [(st.i0 + c + 1) * cm, (st.j0 + r + 1) * cm]));
    const c0 = Math.floor((x0 - grid.x0) / grid.cell), c1 = Math.floor((x1 - grid.x0) / grid.cell);
    const r0 = Math.floor((grid.y1 - y1) / cy), r1 = Math.floor((grid.y1 - y0) / cy);
    const share = k === 4 ? out.solid : k === 5 ? out.open : out.notBuilt, top = k === 4 ? out.solidTop : k === 5 ? out.openTop : null;
    const own = out.seen && k !== 6 && stands && seen[q] > 0 ? (k === 4 ? out.seen.solid : out.seen.open) : null;
    const air = under && k === 4 && stands && under[q] >= ROOF_UNDER_LEAST && under[q] < ROOF_UNDER_NOT_KNOWN;
    for (let rr = Math.max(0, r0); rr <= Math.min(grid.h - 1, r1); rr++) for (let cc = Math.max(0, c0); cc <= Math.min(grid.w - 1, c1); cc++) {
      const ox = Math.min(x1, grid.x0 + (cc + 1) * grid.cell) - Math.max(x0, grid.x0 + cc * grid.cell);
      const oy = Math.min(y1, grid.y1 - rr * cy) - Math.max(y0, grid.y1 - (rr + 1) * cy);
      if (!(ox > 0 && oy > 0)) continue;
      const f = rr * grid.w + cc;
      if (deck) { if (!decks.has(f)) decks.set(f, []); decks.get(f).push(deckAt[q] * unit, (ox * oy) / cellArea, lids[q] * unit, stands ? 1 : 0); }
      if (!stands) continue;
      share[f] = Math.min(1, share[f] + (ox * oy) / cellArea);
      if (top && t > top[f]) top[f] = t;
      if (own) { if (!own.has(f)) own.set(f, []); own.get(f).push(seen[q] * unit, (ox * oy) / cellArea); }
      if (air) { if (!roofs.has(f)) roofs.set(f, []); roofs.get(f).push(under[q] * unit, (ox * oy) / cellArea); }
    }
  }
  if (roofs.size) out.roofs = roofs;
  if (decks.size) out.decks = decks;
  return out;
}

/** The layer (from 0) the slab of a roof with this underside stands in, or -1: no place for it in the file, and its square stays the block it was. */
const slabLayer = (up, { g, z0, dz, nz }) => { const k = Math.floor((g + up + 0.01 - z0) / dz); return k >= 0 && k < nz && z0 + (k + 1) * dz > g ? k : -1; };

/** The layer a deck's boards lie in, just under their walking surface, or -1: no place for it in the file. */
const boardLayer = (up, { g, z0, dz, nz }) => { const k = Math.floor((g + up - 0.01 - z0) / dz); return k >= 0 && k < nz ? k : -1; };
/** Of the square at `q` of a cell's `decks`: the layer its ceiling stands in, -1 where no height of it is known, or null: its boards or its ceiling have no place in the file, and it stays the block it was. */
const ceilingLayer = (list, q, at) => { if (boardLayer(list[q], at) < 0) return null; if (!(list[q + 2] > 0)) return -1; const k = slabLayer(list[q + 2], at); return k < 0 ? null : k; };

/** (DECK_UNDER_ROOF) The boards the walks saw under a ceiling in cell `f`: [layer, share of the cell, metres over the ground] of each square. The caller asks no lidar roof or structure this. */
export function boardsAt(built, f, at, under = DECK_UNDER_ROOF) {
  const list = under ? built.decks?.get(f) : null, out = [];
  if (list) for (let q = 0; q < list.length; q += 4) if (ceilingLayer(list, q, at) !== null) out.push([boardLayer(list[q], at), list[q + 1], list[q]]);
  return out;
}

/**
 * How much of layer `l` of cell `f` the walks' solid squares fill, 0..1. `how` 0 (or a cell with no roof over open air in it): every solid square stands from the ground to the cell's tallest top.
 * 1 and 2 (ROOF_OVER_AIR): the share of the squares that are a roof over open air is out of the layers under the one its underside is in, and fills that one whole (2: only where the block
 * reached into it); over it, and for the rest of the squares, as with 0. `at`: { g the ground there, z0, dz, nz }. The caller asks no lidar roof or structure this.
 * `under` 1 (DECK_UNDER_ROOF): the squares with a deck's boards under a ceiling are out of it likewise, the ceiling always as with 2, and nothing of them where no height of it is known; the boards are not told here (boardsAt).
 */
export function blockShare(built, f, l, at, how = ROOF_OVER_AIR, under = DECK_UNDER_ROOF) {
  const { g, z0, dz } = at, s = built.solid[f], t = built.solidTop[f], fz = Math.max(0, (Math.min(z0 + (l + 1) * dz, g + t) - Math.max(z0 + l * dz, g)) / dz), list = how && t > 0 ? built.roofs?.get(f) : null, decks = under && t > 0 ? built.decks?.get(f) : null;
  if (!list && !decks) return t > 0 ? s * fz : 0;
  let roof = 0, a = 0;
  if (list) for (let q = 0; q < list.length; q += 2) {
    const k = slabLayer(list[q], at); if (k < 0) continue;
    roof += list[q + 1]; if (l > k) a += list[q + 1] * fz; else if (l === k && (how !== 2 || fz > 0)) a += list[q + 1];
  }
  if (decks) for (let q = 0; q < decks.length; q += 4) {
    const k = decks[q + 3] ? ceilingLayer(decks, q, at) : null; if (k === null) continue;
    roof += decks[q + 1]; if (k >= 0 && l >= k && fz > 0) a += decks[q + 1] * (l === k ? 1 : fz);
  }
  const rest = s - roof; // (the shares are kept to seven figures: what is left of a sum under a hundred-thousandth is no wall)
  return Math.min(1, a + (rest > 1e-5 ? rest * fz : 0));
}

/** The top of what blockShare stands in cell `f`, metres over the ground: the tallest solid square's, or the top of a roof's layer over it. */
export function builtTopAt(built, f, at, how = ROOF_OVER_AIR, under = DECK_UNDER_ROOF) {
  const t = built.solidTop[f], list = how && t > 0 ? built.roofs?.get(f) : null, decks = under && t > 0 ? built.decks?.get(f) : null; let top = t;
  if (list) for (let q = 0; q < list.length; q += 2) { const k = slabLayer(list[q], at); if (k >= 0 && (how !== 2 || at.z0 + k * at.dz < at.g + t)) top = Math.max(top, at.z0 + (k + 1) * at.dz - at.g); }
  if (decks) for (let q = 0; q < decks.length; q += 4) { const k = decks[q + 3] ? ceilingLayer(decks, q, at) : null; if (k !== null && k >= 0 && at.z0 + k * at.dz < at.g + t) top = Math.max(top, at.z0 + (k + 1) * at.dz - at.g); }
  return top;
}

/**
 * The walks' ground from the cover (plants.cover, docs/MAPS.md "THE COVER'S GROUND, SINCE 2026-12-08"), ready for
 * fuseModel: its own squares (the cover's cellM, i0, j0, w, h), the walk's ground in metres over groundFix.zeroM, the
 * trust byte per square, the fix fuseGround takes, and for every square the fused-grid cell its middle falls in (-1
 * off the grid). null when there is nothing to fuse: no ground or trust layer, a fix older than v 2, or one that does
 * not say believed (fuseGround would hand the lidar's ground back anyway). Async: the bytes are deflated (zlib).
 */
export async function walkGroundFromCover(cover, origin, grid, { inflate = null } = {}) {
  const fx = cover?.groundFix;
  if (!cover?.ground || !cover?.groundTrust || !fx || !(fx.v >= 2) || fx.believed !== true || !Number.isFinite(fx.zeroM)) return null;
  const gw = cover.w, gh = cover.h;
  if (!(gw > 0) || !(gh > 0)) return null;
  const unpack = async (b64) => {
    const raw = Uint8Array.from(atob(b64), (ch) => ch.charCodeAt(0));
    return inflate ? inflate(raw) : new Uint8Array(await new Response(new Blob([raw]).stream().pipeThrough(new DecompressionStream('deflate'))).arrayBuffer());
  };
  const bytes = await unpack(cover.ground), trust = await unpack(cover.groundTrust), nq = gw * gh;
  if (bytes.length < 2 * nq || trust.length < nq) return null;
  const walk = walkGroundM(bytes, gw, gh, cover.groundNotSeen ?? GROUND_NOT_SEEN);
  const cm = cover.cellM || 0.3048, cy = grid.cellY || grid.cell, cellOf = new Int32Array(nq).fill(-1);
  let believed = 0;
  for (let r = 0; r < gh; r++) for (let c = 0; c < gw; c++) {
    const q = r * gw + c;
    if (trust[q] && Number.isFinite(walk[q])) believed++;
    const [x, y] = toMerc(fromLocal(origin, [(cover.i0 + c + 0.5) * cm, (cover.j0 + r + 0.5) * cm]));
    const cc = Math.floor((x - grid.x0) / grid.cell), rr = Math.floor((grid.y1 - y) / cy);
    if (cc >= 0 && rr >= 0 && cc < grid.w && rr < grid.h) cellOf[q] = rr * grid.w + cc;
  }
  return { w: gw, h: gh, walk, trust, cellOf, believed, fix: { ok: true, offsetM: fx.zeroM, believed: true } };
}

/** By what rule, how fine, from which flight and set how far over (its shift onto the photo, to the decimetre) a lidar file's plant was laid. Two files that say the same differ only by where their grid begins and by what somebody has erased. */
export const layingOf = (meta) => { const m = mercScale(meta?.grid?.lat ?? 0), at = (v) => Math.round(10 * v * m) / 10 || 0, by = meta?.lidar?.shift; return [meta?.build ?? 0, meta?.layers?.dz ?? 1, Math.round(1000 * (meta?.grid?.cell ?? 1) * m) / 1000, meta?.lidar?.name || '', Array.isArray(by) ? by.map(at).join() : ''].join('|'); };

/* A density as a byte (plants.solved): 0 nothing, 254 `top`, and half of it every `steps` under that: 20 a doubling is a step of 3.5%, so no number is more than 1.8% off, down to a 6,000th of `top`. 255 is no number: "gone for good". */
export const SOLVED_STEPS = 20;
export const solvedCode = (v, top, steps = SOLVED_STEPS) => (v > 0 ? Math.max(1, Math.min(254, Math.round(254 + steps * Math.log2(v / top)))) : 0);
export const solvedValue = (code, top, steps = SOLVED_STEPS) => (code > 0 && code < 255 ? top * 2 ** ((code - 254) / steps) : 0);

/**
 * How dense the walks' photos show the bare plant to be (plants.solved, docs/MAPS.md; made by scan/tools/plants-solved.mjs), laid on the fused grid: which of its blocks each
 * half-metre column falls in, and what is asked of each block. By the metres of the map's point, never by the cells of the lidar model it was solved on, whose grid may begin
 * elsewhere the next time; its heights are the lidar's own metres (over the sea), not over the ground, for the lidar's cubes are too. null: nothing asked, not a record this
 * fusing knows, or one that cannot be read. Async: the bytes are deflated (zlib).
 */
export async function solvedFromPlants(solved, origin, grid, { inflate = null } = {}) {
  const s = solved;
  if (!SOLVED_READ || s?.v !== 1 || !(s.w > 0) || !(s.h > 0) || !(s.layers > 0) || !(s.cellM > 0) || !(s.layerM > 0) || !Number.isFinite(s.e0) || !Number.isFinite(s.n0) || !Number.isFinite(s.zM) || !((s.steps ?? SOLVED_STEPS) > 0)) return null;
  const unpack = async (b64) => {
    if (!b64) return new Uint8Array(0);
    const raw = Uint8Array.from(atob(b64), (ch) => ch.charCodeAt(0));
    return inflate ? inflate(raw) : new Uint8Array(await new Response(new Blob([raw]).stream().pipeThrough(new DecompressionStream('deflate'))).arrayBuffer());
  };
  const n = s.w * s.h * s.layers, [side, deep] = s.sub || [4, 2], maskBytes = Math.ceil((side * side * deep) / 8), T = s.tops || {};
  /* the blocks marked, numbered from 1 in the order their numbers come in */
  const number = (bits, m) => { const o = new Int32Array(m); let k = 0; for (let q = 0; q < m; q++) if (bits[q >> 3] & (1 << (q & 7))) o[q] = ++k; return [o, k]; };
  const bits = await unpack(s.at), by = await unpack(s.by), to = await unpack(s.to), putBits = await unpack(s.putAt), putCells = await unpack(s.putCells), putMu = await unpack(s.putMu);
  if (bits.length < Math.ceil((2 * n) / 8) || (putBits.length && putBits.length < Math.ceil(n / 8))) return null;
  const [slot, blocks] = number(bits, 2 * n), [put, puts] = number(putBits, putBits.length ? n : 0);
  if (by.length < blocks || to.length < blocks || putCells.length < puts * maskBytes || putMu.length < puts) return null;
  const any = new Uint8Array(s.w * s.h);
  for (let q = 0; q < s.w * s.h; q++) for (let l = 0; l < s.layers && !any[q]; l++) if (slot[q * s.layers + l] || slot[n + q * s.layers + l] || put[q * s.layers + l]) any[q] = 1;
  const col = new Int32Array(grid.w * grid.h).fill(-1), at = new Uint8Array(grid.w * grid.h), cy = grid.cellY || grid.cell;
  const sw = toMerc(fromLocal(origin, [s.e0, s.n0])), ne = toMerc(fromLocal(origin, [s.e0 + s.w * s.cellM, s.n0 + s.h * s.cellM]));
  for (let r = 0; r < grid.h; r++) {
    const v = ((grid.y1 - (r + 0.5) * cy - sw[1]) / (ne[1] - sw[1])) * s.h, R = Math.floor(v);
    if (R < 0 || R >= s.h) continue;
    for (let c = 0; c < grid.w; c++) {
      const u = ((grid.x0 + (c + 0.5) * grid.cell - sw[0]) / (ne[0] - sw[0])) * s.w, C = Math.floor(u);
      if (C < 0 || C >= s.w || !any[R * s.w + C]) continue;
      col[r * grid.w + c] = R * s.w + C; at[r * grid.w + c] = Math.floor((v - R) * side) * side + Math.floor((u - C) * side);
    }
  }
  const nums = (b, m, top) => Float32Array.from({ length: m }, (_, q) => solvedValue(b[q], top, s.steps));
  return {
    n, layers: s.layers, layerM: s.layerM, cellM: s.cellM, zM: s.zM, deep, maskBytes, col, at, slot, put, blocks, puts, putCells,
    gone: Uint8Array.from({ length: blocks }, (_, q) => (by[q] === 255 ? 1 : 0)), by: nums(by, blocks, T.by || SOLVED_MOST), to: nums(to, blocks, T.to || SOLID_MU), putMu: nums(putMu, puts, T.put || SOLVED_CAP),
    laid: s.on?.laid ?? null, fuse: s.on?.fuse ?? null, on: s.on || null,
  };
}

/**
 * The finished cells as dense as the photos show them (AS DENSE AS THE WALKS' PHOTOS SHOW IT, above): mu and muOn changed where they lie. A cell is the lidar's plant when the
 * lidar has any in its metre cube, as placed, else the walks' own (tune-score.mjs writeLight says it so, and the solve was asked of cells so called).
 */
function asSolved(s, { mu, muOn, muL, ground, hard, built, builtKind, w, h, nz, z0, dz, cellM, laying }) {
  const same = s.laid === laying && s.fuse === FUSE_VERSION; // laid as it was when it was asked: a block that stops less now has lost a part to somebody's eraser
  const layer = new Int32Array(nz).fill(-1), low = new Uint8Array(nz), S = FUSE_SUB, cells = ((s.cellM / cellM) ** 2 * s.layerM) / dz, sum = same ? null : new Float64Array(s.blocks);
  for (let l = 0; l < nz; l++) { const u = (z0 + (l + 0.5) * dz - s.zM) / s.layerM, L = Math.floor(u); if (L >= 0 && L < s.layers) { layer[l] = L; low[l] = Math.floor((u - L) * s.deep); } }
  const lidars = (f, l) => { const c = f % w, r = (f / w) | 0, o = (r - (r % S)) * w + c - (c % S); for (let y = 0; y < S; y++) for (let x = 0; x < S; x++) if (muL[(o + y * w + x) * nz + l] > 0) return true; return false; };
  const each = (plant, nothing) => {
    for (let f = 0; f < w * h; f++) {
      const q = s.col[f];
      if (q < 0) continue;
      const g = ground[f], roof = hard(f), wall = built && builtKind[f] % 100 === 4 ? ((ROOF_OVER_AIR || DECK_UNDER_ROOF) && !roof ? builtTopAt(built, f, { g, z0, dz, nz }) : built.solidTop[f]) : 0, under = DECK_UNDER_ROOF && built && builtKind[f] && !roof ? boardsAt(built, f, { g, z0, dz, nz }) : null, deck = built && builtKind[f] && built.open[f] > 0 && built.openTop[f] > 0 ? Math.floor((g + built.openTop[f] - 0.01 - z0) / dz) : -1;
      for (let l = 0; l < nz; l++) {
        const L = layer[l];
        if (L < 0 || z0 + (l + 1) * dz <= g || (wall > 0 && z0 + l * dz < g + wall) || l === deck || (under !== null && under.some((b) => b[0] === l))) continue; // under the ground, a wall the walks saw, a deck's boards
        const a = q * s.layers + L, ours = s.slot[a], walks = s.slot[s.n + a], p = s.put ? s.put[a] : 0;
        if (!ours && !walks && !p) continue;
        const i = f * nz + l, v = mu[i], up = z0 + (l + 0.5) * dz - g;
        if (v > 0) {
          if (roof && v >= SOLID_MU * 0.5) continue; // a roof, a shed
          const k = lidars(f, l) ? ours : up >= PLANT_LOW_M ? walks : 0;
          if (k) plant(i, k - 1, v);
        } else if (p && nothing && up >= PLANT_LOW_M) {
          const b = low[l] + s.deep * s.at[f];
          if (s.putCells[(p - 1) * s.maskBytes + (b >> 3)] & (1 << (b & 7))) nothing(i, p - 1, f);
        }
      }
    }
  };
  if (!same) each((i, k, v) => { sum[k] += v; });
  const did = { laid: same ? 'as it was asked' : 'anew since', blocks: s.blocks, thinner: 0, denser: 0, gone: 0, put: 0, on: s.on }, puts = new Uint8Array(w * h);
  let was = 0, is = 0;
  each((i, k, v) => {
    was += v;
    if (s.gone[k]) { mu[i] = 0; if (muOn) muOn[i] = 0; did.gone++; return; }
    const by = Math.min(SOLVED_MOST, same ? s.by[k] : (s.to[k] * cells) / sum[k]), a = by > 1 ? Math.min(v * by, Math.max(v, SOLVED_CAP)) : v * by;
    if (a < v) did.thinner++; else if (a > v) did.denser++;
    mu[i] = a; is += a;
    if (muOn && muOn[i] < mu[i]) muOn[i] = mu[i];
  }, (i, k, f) => {
    mu[i] = s.putMu[k]; is += mu[i]; if (muOn && muOn[i] < mu[i]) muOn[i] = mu[i];
    did.put++; puts[f] = 1;
  });
  did.stops = was > 0 ? Math.round((1000 * is) / was) / 1000 : null; // what the blocks it speaks of stop, of what they did (the plant put among it)
  return { did, puts };
}

/** The fused grid for a lidar file (the same corner, FUSE_SUB cells to the lidar's metre). */
export function fusedGrid(meta) {
  const G = meta.grid;
  return { w: G.w * FUSE_SUB, h: G.h * FUSE_SUB, x0: G.x0, y1: G.y1, cell: G.cell / FUSE_SUB, cellY: (G.cellY || G.cell) / FUSE_SUB, lat: G.lat };
}

/** The density of plant only the walks have where no lidar crown is near to lend it one. copy: 1 the bare one, 2 the summer one, 0 the only one there is; up: metres over the ground. */
export function unlent(copy, up) {
  const high = copy === 1 ? PLANT_BARE_MU : copy === 2 ? PLANT_LEAF_MU : 0;
  return high > 0 && up >= PLANT_LOW_M ? high : PLANT_MU;
}

/** The lidar's tree clumps (TREE 2 or SOLID_TREE 3 columns, 8-neighbour): an id per column, -1 elsewhere. */
function clumpsOf(kind, w, h) {
  const id = new Int32Array(w * h).fill(-1);
  let n = 0;
  for (let s = 0; s < w * h; s++) {
    if (!(kind[s] === 2 || kind[s] === 3) || id[s] >= 0) continue;
    const q = [s]; id[s] = n;
    for (let i = 0; i < q.length; i++) {
      const k = q[i], x = k % w, y = (k / w) | 0;
      for (let dy = -1; dy <= 1; dy++) for (let dx = -1; dx <= 1; dx++) {
        const xx = x + dx, yy = y + dy;
        if (xx < 0 || yy < 0 || xx >= w || yy >= h) continue;
        const j = yy * w + xx;
        if ((kind[j] === 2 || kind[j] === 3) && id[j] < 0) { id[j] = n; q.push(j); }
      }
    }
    n++;
  }
  return { id, n };
}

/**
 * The fused model: { meta, arrays } (lidar-model.js), the lidar file untouched. `lidar` is the shade map's file as
 * read ({ meta, arrays }, joined with any overflow), `plants` the scan tool's record, `origin` the map's [lng, lat]
 * (the point the walk's metres are measured from).
 */
export function fuseModel(lidar, plants, origin, { now = new Date(), open = null, openHigh = null, openBare = null, built = null, walkGround = null, sky = null, solved = null } = {}) {
  const { meta, arrays } = lidar;
  const G = meta.grid, { z0, dz, nz } = meta.layers;
  const W = G.w, H = G.h, S = FUSE_SUB, w = W * S, h = H * S;
  const grid = { w, h, x0: G.x0, y1: G.y1, cell: G.cell / S, cellY: (G.cellY || G.cell) / S, lat: G.lat };
  const parent = (c, r) => ((r / S) | 0) * W + ((c / S) | 0);
  const ground = new Float32Array(w * h);
  for (let r = 0; r < h; r++) for (let c = 0; c < w; c++) ground[r * w + c] = arrays.ground[parent(c, r)];

  /* THE WALKS' GROUND, first, so everything that stands on the ground stands on it (walkGroundFromCover; the one way
     to fuse it is walk-ground.js fuseGround). A cell takes the mean correction over the cover squares in it. */
  let groundFused = null;
  if (walkGround?.walk && walkGround.cellOf) {
    const { w: gw, h: gh, walk: wg, trust, cellOf, fix } = walkGround, nq = gw * gh;
    const lidarSq = new Float32Array(nq).fill(NaN);
    for (let q = 0; q < nq; q++) if (cellOf[q] >= 0) lidarSq[q] = ground[cellOf[q]];
    const fg = fuseGround(wg, lidarSq, gw, gh, fix, { trust });
    const sum = new Float64Array(w * h), cnt = new Uint16Array(w * h), how = new Uint8Array(w * h); // how: 2 walked, 1 eased
    for (let q = 0; q < nq; q++) {
      const f = cellOf[q]; if (f < 0) continue;
      cnt[f]++;
      const fr = fg.from[q], d = fg.ground[q] - lidarSq[q];
      if ((fr === FROM.WALK || fr === FROM.EASED) && Number.isFinite(d)) { sum[f] += d; how[f] = Math.max(how[f], fr === FROM.WALK ? 2 : 1); }
    }
    const shifts = [];
    let walkedCells = 0, easedCells = 0;
    for (let f = 0; f < w * h; f++) {
      if (!how[f] || !cnt[f] || !Number.isFinite(ground[f])) continue;
      const d = sum[f] / cnt[f];
      ground[f] += d;
      if (how[f] === 2) { walkedCells++; shifts.push(Math.abs(d)); } else easedCells++;
    }
    shifts.sort((a, b) => a - b);
    const at = (p) => (shifts.length ? +shifts[Math.min(shifts.length - 1, Math.round((shifts.length - 1) * p))].toFixed(3) : 0);
    groundFused = { believedSquares: walkGround.believed ?? fg.walked, walkedSquares: fg.walked, easedSquares: fg.eased, walkedCells, easedCells, shift50M: at(0.5), shift80M: at(0.8), shift95M: at(0.95), by: 'public/lib/walk-ground.js fuseGround on plants.cover ground and groundTrust' };
  }
  const share = plantShare(plants, origin, grid, { z0, dz, nz }, (c, r) => ground[r * w + c]);
  const layerOf = (m) => Math.floor((m - z0) / dz);
  const kind = arrays.kind || new Uint8Array(W * H);

  const { id: clump, n: nClumps } = clumpsOf(kind, W, H);

  /* 0. A TREE GONE: nearly all of its crown from 8 to 30 ft in air the walk saw empty in any season, and no plant the
     walk saw in its footprint (counted as scan/lib/clear-measure.js counts it, on the lidar's own place). */
  const gone = new Uint8Array(nClumps), removed = [];
  if (openBare) {
    const lower = new Float64Array(nClumps), lowerClear = new Float64Array(nClumps), plantIn = new Uint8Array(nClumps), cols = new Int32Array(nClumps);
    for (let k = 0; k < W * H; k++) if (clump[k] >= 0) cols[clump[k]]++;
    const [fa, fb] = GONE_BAND_FT.map((ft) => ft / 3.28084);
    for (let r = 0; r < h; r++) for (let c = 0; c < w; c++) {
      const f = r * w + c, p = parent(c, r), id = clump[p];
      if (id < 0) continue;
      for (let l = 0; l < nz; l++) if (share[f * nz + l] > 0) { plantIn[id] = 1; break; }
      const lo = openBare.lo[f], hi = openBare.hi[f], has = hi > lo, g = arrays.ground[p];
      for (let l = 0; l < nz; l++) {
        if (!(arrays.mu[p * nz + l] > 0)) continue;
        const zb = z0 + l * dz - g, zt = zb + dz, mid = (zb + zt) / 2;
        if (mid < fa || mid >= fb) continue;
        lower[id]++;
        if (has && Math.max(0, Math.min(zt, hi) - Math.max(zb, lo)) >= dz / 2) lowerClear[id]++;
      }
    }
    for (let id = 0; id < nClumps; id++) {
      if (plantIn[id] || lower[id] < GONE_MIN_CELLS || lowerClear[id] / lower[id] < GONE_SHARE) continue;
      gone[id] = 1;
      removed.push({ clump: id, columns: cols[id], crownCells: lower[id], clearShare: Math.round((lowerClear[id] / lower[id]) * 1000) / 1000 });
    }
  }
  const isGone = (k) => clump[k] >= 0 && gone[clump[k]] === 1;

  /* 1. POSITION: each lidar tree the walk saw well, moved (whole) to best overlap the walk's plant in the band both see. */
  const moveOf = new Array(nClumps).fill(null).map(() => [0, 0]);
  const steps = Math.round(SHIFT_MAX_M / (G.cell * mercScale(G.lat) / S));
  const band = (k, l) => { const zm = z0 + (l + 0.5) * dz - arrays.ground[k]; return zm >= SHIFT_BAND_M[0] && zm <= SHIFT_BAND_M[1]; };
  const moved = [];
  for (let id = 0; id < nClumps; id++) {
    if (gone[id]) continue;
    /* the clump's cubes in the band, on the fine grid */
    const cells = [];
    for (let k = 0; k < W * H; k++) {
      if (clump[k] !== id) continue;
      const X = k % W, Y = (k / W) | 0;
      for (let l = 0; l < nz; l++) if (arrays.mu[k * nz + l] > 0 && band(k, l)) for (let sy = 0; sy < S; sy++) for (let sx = 0; sx < S; sx++) cells.push((Y * S + sy) * w + X * S + sx, l);
    }
    if (cells.length < 2 * CLUMP_MIN_CELLS) continue;
    const overlap = (dx, dy) => {
      let s = 0, seen = 0;
      for (let q = 0; q < cells.length; q += 2) {
        const f = cells[q], l = cells[q + 1], c = (f % w) + dx, r = ((f / w) | 0) + dy;
        if (c < 0 || r < 0 || c >= w || r >= h) continue;
        const v = share[(r * w + c) * nz + l];
        if (v > 0) { s += v; seen++; }
      }
      return { s, seen };
    };
    const at0 = overlap(0, 0);
    let best = { ...at0, dx: 0, dy: 0 };
    let near = 0;
    for (let dy = -steps; dy <= steps; dy++) for (let dx = -steps; dx <= steps; dx++) {
      const o = overlap(dx, dy);
      /* the most of the walk's plant inside the tree; on a tie, the smaller move */
      if (o.s > best.s + 1e-6 || (Math.abs(o.s - best.s) <= 1e-6 && dx * dx + dy * dy < best.dx * best.dx + best.dy * best.dy)) best = { ...o, dx, dy };
      if (o.seen >= CLUMP_MIN_CELLS) near = Math.max(near, o.seen);
    }
    if (near < CLUMP_MIN_CELLS || (best.dx === 0 && best.dy === 0)) continue;
    if (!(best.s >= SHIFT_GAIN * at0.s && best.s > 0) || best.seen < SHIFT_SHARE * (cells.length / 2)) continue;
    moveOf[id] = [best.dx, best.dy];
    moved.push({ clump: id, east: best.dx * G.cell * mercScale(G.lat) / S, north: -best.dy * G.cell * mercScale(G.lat) / S });
  }

  /* what the walk saw open, asked from here on. decid: a deciduous crown's cell, known only once the lidar is laid (below) */
  const walkInLeaf = leafOfMs(Number(plants.walk)) === LEAF_ON;
  const decid = new Uint8Array(w * h);
  /* metres of layer l of fine cell f inside the band a..b over the ground (0 where there is no band: NaN, or b <= a) */
  const inBand = (f, l, a, b) => (b > a ? Math.max(0, Math.min(z0 + (l + 1) * dz, ground[f] + b) - Math.max(z0 + l * dz, ground[f] + a)) : 0);
  const bareShare = (f, l) => (openBare ? inBand(f, l, openBare.lo[f], openBare.hi[f]) / dz : 0);
  /* The share of layer l of fine cell f the walk saw open (0..1), from `open` (metres open from the ground, NaN: no
     claim), `openHigh` and `openBare` (bands over the ground; where both speak, their union, never counted twice).
     leaves: does `openHigh` speak here (below). */
  const openShare = (f, l, leaves = !decid[f]) => {
    const zl = z0 + l * dz;
    let sh = 0;
    const o = open ? open[f] : NaN;
    if (o > 0) sh += Math.max(0, Math.min(1, (ground[f] + o - zl) / dz));
    /* above 8 ft, seenHigh: only after a walk in leaf, or where the lidar's cell is not a deciduous crown (THE LEAVES);
       clearHigh: in any season (AIR SEEN EMPTY IN ANY SEASON) */
    const high = OPEN_HIGH_TRIMS && openHigh && leaves, a1 = high ? openHigh.lo[f] : NaN, b1 = high ? openHigh.hi[f] : NaN;
    const a2 = openBare ? openBare.lo[f] : NaN, b2 = openBare ? openBare.hi[f] : NaN;
    sh += (inBand(f, l, a1, b1) + inBand(f, l, a2, b2) - inBand(f, l, Math.max(a1, a2), Math.min(b1, b2))) / dz;
    return Math.min(1, sh);
  };
  /* Seen open over half of it. `stiff`: asked of something that never has leaves (a roof), so air seen through it is air in any month; else plant may stand there bare (THE LEAVES) */
  const seenOpen = (f, l, stiff = false) => openShare(f, l, stiff || walkInLeaf) > OPEN_TAKES;

  /* 2. The lidar on the fine grid, each tree where step 1 put it (a moved tree leaves its old place empty; a tree gone
     is not there at all). */
  let leftBehind = 0;
  const fuseOne = (src) => {
    if (!src) return null;
    const out = new Float32Array(w * h * nz);
    for (let k = 0; k < W * H; k++) {
      if (isGone(k)) continue;
      const X = k % W, Y = (k / W) | 0;
      const [mx, my] = clump[k] >= 0 ? moveOf[clump[k]] : [0, 0];
      for (let sy = 0; sy < S; sy++) for (let sx = 0; sx < S; sx++) {
        const c = X * S + sx + mx, r = Y * S + sy + my;
        if (c < 0 || r < 0 || c >= w || r >= h) continue;
        const f = r * w + c;
        for (let l = 0; l < nz; l++) { const v = src[k * nz + l]; if (v > out[f * nz + l]) out[f * nz + l] = v; }
      }
    }
    /* A MOVED TREE'S OLD PLACE is emptied only where somebody saw it empty: a crown seen from one side is moved by that side, and nobody has looked at the other */
    if (SHIFT_LEAVES_OLD && moved.length) for (let k = 0; k < W * H; k++) {
      if (clump[k] < 0 || (!moveOf[clump[k]][0] && !moveOf[clump[k]][1])) continue;
      const X = k % W, Y = (k / W) | 0;
      for (let q = 0; q < S * S; q++) { const f = (Y * S + ((q / S) | 0)) * w + X * S + (q % S); for (let l = 0; l < nz; l++) { const v = src[k * nz + l], i = f * nz + l; if (v > 0 && !(out[i] > 0) && (share[i] > 0 || !seenOpen(f, l))) { out[i] = v; if (src === arrays.mu) leftBehind++; } } }
    }
    return out;
  };
  const muL = fuseOne(arrays.mu), muOnL = fuseOne(arrays.muOn);
  /* The lidar's kinds as placed: roofs and low structures are the lidar's alone (a walk's plant is never folded
     into a roof, and a roof's density is never moved). */
  const placed = new Uint8Array(w * h);
  for (let k = 0; k < W * H; k++) {
    if (!kind[k] || isGone(k)) continue;
    const X = k % W, Y = (k / W) | 0, [mx, my] = clump[k] >= 0 ? moveOf[clump[k]] : [0, 0];
    for (let sy = 0; sy < S; sy++) for (let sx = 0; sx < S; sx++) {
      const c = X * S + sx + mx, r = Y * S + sy + my;
      if (c >= 0 && r >= 0 && c < w && r < h) placed[r * w + c] = kind[k];
    }
  }
  if (leftBehind) for (let r = 0; r < h; r++) for (let c = 0; c < w; c++) { const f = r * w + c; if (!placed[f] && kind[parent(c, r)]) for (let l = 0; l < nz; l++) if (muL[f * nz + l] > 0) { placed[f] = kind[parent(c, r)]; break; } }
  const hard = (f) => placed[f] === 1 || placed[f] === 4;
  /* 2b. THE WALKS' VERDICT ON THE LIDAR'S BUILT SHAPES: a lidar roof or structure cell the walks say is not built
     (kind 6) or is a deck (kind 5) stops being built; its opaque cubes are the built thing. */
  let notBuilt = 0, toDeck = 0, unbuiltLent = 0, unbuiltLeft = 0, deckKept = 0;
  const unbuilt = new Uint8Array(w * h); // 6: not built here, 5: a deck here
  if (built) {
    const opaque = (v) => v >= SOLID_MU * 0.99; // a built cube (a roof or structure stands at SOLID_MU, or within a hair of it)
    const borrowR0 = Math.max(1, Math.round(BORROW_M / (G.cell * mercScale(G.lat) / S)));
    const canopyNear = (src, c, r, l) => {
      let best = 0, bd = Infinity;
      for (let dy = -borrowR0; dy <= borrowR0; dy++) for (let dx = -borrowR0; dx <= borrowR0; dx++) {
        const cc = c + dx, rr = r + dy;
        if (cc < 0 || rr < 0 || cc >= w || rr >= h || hard(rr * w + cc)) continue;
        const v = src[(rr * w + cc) * nz + l], d = dx * dx + dy * dy;
        if (v > 0 && !opaque(v) && d < bd) { bd = d; best = v; }
      }
      return best || (UNBUILT_BY_LOOK ? 0 : PLANT_MU);
    };
    /* did the walks see plant stand PLANT_LOW_M and more over the ground within BORROW_M of here (UNBUILT_BY_LOOK) */
    const treeUnder = (f) => {
      const c = f % w, r = (f / w) | 0;
      for (let rr = Math.max(0, r - borrowR0); rr <= Math.min(h - 1, r + borrowR0); rr++) for (let cc = Math.max(0, c - borrowR0); cc <= Math.min(w - 1, c + borrowR0); cc++) {
        const j = rr * w + cc; for (let l = 0; l < nz; l++) if (share[j * nz + l] > 0 && z0 + (l + 0.5) * dz >= ground[j] + PLANT_LOW_M) return true;
      }
      return false;
    };
    const verdict = new Uint8Array(w * h);
    for (let f = 0; f < w * h; f++) {
      if (!hard(f)) continue;
      if (built.notBuilt?.[f] >= BUILT_VERDICT_SHARE) verdict[f] = 6;
      else if (built.open[f] >= BUILT_VERDICT_SHARE && built.openTop[f] > 0) verdict[f] = 5;
    }
    /* the borrowed densities are read before any cell changes (a cell is never lent by one just unbuilt) */
    const lend = [];
    for (let f = 0; f < w * h; f++) if (verdict[f] === 6) for (const src of [muL, muOnL]) if (src) for (let l = 0; l < nz; l++) if (opaque(src[f * nz + l])) {
      if (!UNBUILT_BY_LOOK) { lend.push(src, f * nz + l, canopyNear(src, f % w, (f / w) | 0, l)); continue; }
      /* by who looked (UNBUILT_BY_LOOK): the walk's own plant where plant was seen, by as much of the cell as it fills (as step 4 lays it: left to step 4 it was lost beside a broadleaf crown, whose cubes step 3
         does not touch); nothing where air was seen; where nobody looked, a crown's density where one stands beside it, or the walks' own plant's where they saw a tree stand under it (its top is over what a
         phone sees, not gone); else nothing: "not built here" is no word for a shrub 4 m tall */
      const sh = share[f * nz + l], air = !(sh > 0) && seenOpen(f, l), own = () => unlent(muOnL ? (src === muL ? 1 : 2) : 0, z0 + (l + 0.5) * dz - ground[f]);
      const v = air ? 0 : (canopyNear(src, f % w, (f / w) | 0, l) || (sh > 0 || treeUnder(f) ? own() : 0)) * (sh > 0 ? sh : 1);
      if (src === muL && !(sh > 0) && !air) { if (v > 0) unbuiltLent++; else unbuiltLeft++; }
      lend.push(src, f * nz + l, v);
    }
    /* a deck: how far up the lidar's cubes go (DECK_KEEPS_ROOF: over a person's height, only as far as air was seen) */
    const clearTo = (f) => {
      if (!DECK_KEEPS_ROOF || verdict[f] !== 5) return nz;
      let l = 0;
      while (l < nz && z0 + (l + 0.5) * dz < ground[f] + built.openTop[f] + DECK_HEADROOM_M) l++;
      while (l < nz && seenOpen(f, l, true)) l++;
      return l;
    };
    for (let f = 0; f < w * h; f++) {
      if (!verdict[f]) continue;
      const upTo = clearTo(f);
      for (const src of [muL, muOnL]) if (src) for (let l = 0; l < upTo; l++) if (opaque(src[f * nz + l])) src[f * nz + l] = 0;
    }
    for (let q = 0; q < lend.length; q += 3) lend[q][lend[q + 1]] = lend[q + 2];
    for (let f = 0; f < w * h; f++) {
      if (!verdict[f]) continue;
      let any = false, roofed = false;
      for (let l = 0; l < nz && !any; l++) if (muL[f * nz + l] > 0) any = true;
      if (DECK_KEEPS_ROOF && verdict[f] === 5) for (let l = 0; l < nz && !roofed; l++) roofed = opaque(muL[f * nz + l]);
      if (roofed) deckKept++; else placed[f] = any ? 2 : 0; // a roof over the deck keeps its kind
      unbuilt[f] = verdict[f];
      if (verdict[f] === 6) notBuilt++; else toDeck++;
    }
  }
  /* 2c. AIR THE WALKS SAW UNDER A LIDAR ROOF (AIR_UNDER_ROOF): the file stands a roof's column solid to the ground, eaves, porches and the metre past the true edge with it. What was seen open is air; what
     nobody looked at stays as the lidar has it. A column with nothing solid left is no roof. */
  const solidAt = (arr, i) => arr[i] >= SOLID_MU * 0.5, under = AIR_UNDER_ROOF || SKY_OPENS_ROOFS ? new Uint8Array(w * h) : null;
  const stillRoof = (arr, f) => { let any = false; for (let l = nz - 1; l >= 0; l--) { if (solidAt(arr, f * nz + l)) return; if (arr[f * nz + l] > 0) any = true; } placed[f] = any ? 2 : 0; };
  /* what a cube a roof is taken out of holds then: the walks' own plant, by as much of it as they saw it fill (the column is still a roof's, which step 4 passes by), or nothing */
  const plantAt = (f, l) => { const i = f * nz + l, up = z0 + (l + 0.5) * dz - ground[f]; muL[i] = share[i] > 0 ? share[i] * unlent(muOnL ? 1 : 0, up) : 0; if (muOnL) muOnL[i] = share[i] > 0 ? share[i] * unlent(2, up) : 0; };
  if (deckKept) for (let f = 0; f < w * h; f++) if (unbuilt[f] === 5 && hard(f)) for (let l = 0; l < nz; l++) if (share[f * nz + l] > 0 && !(muL[f * nz + l] > 0)) plantAt(f, l);
  let airUnder = 0;
  if (AIR_UNDER_ROOF && (open || openHigh || openBare)) for (let f = 0; f < w * h; f++) {
    if (!hard(f)) continue;
    for (let l = 0; l < nz; l++) { const i = f * nz + l; if (!solidAt(muL, i) || !seenOpen(f, l, true)) continue; plantAt(f, l); airUnder++; under[f] = 1; }
    if (under[f]) stillRoof(muL, f);
  }
  /* A deciduous crown's cell (its summer copy denser somewhere in the column) and whether the walk saw leaves. */
  if (muOnL && !walkInLeaf) for (let f = 0; f < w * h; f++) for (let l = 0; l < nz; l++) if (muOnL[f * nz + l] > muL[f * nz + l] + 1e-6) { decid[f] = 1; break; }

  /* 3. Within each lidar cube's footprint (S x S half-metre cells, one layer, as placed), the density moved to where
     the walk saw plant, its mean kept; 4. plant the lidar did not have, at a borrowed or a shrub's density. */
  const borrowR = Math.max(1, Math.round(BORROW_M / (G.cell * mercScale(G.lat) / S)));
  const borrow = (mu, c, r, l) => {
    let best = 0, bd = Infinity;
    for (let dy = -borrowR; dy <= borrowR; dy++) for (let dx = -borrowR; dx <= borrowR; dx++) {
      const cc = c + dx, rr = r + dy;
      if (cc < 0 || rr < 0 || cc >= w || rr >= h) continue;
      const v = mu[(rr * w + cc) * nz + l], d = dx * dx + dy * dy;
      if (v > 0 && v < SOLID_MU * 0.999 && d < bd) { bd = d; best = v; }
    }
    return best;
  };
  let added = 0, refined = 0, trimmed = 0, trimmedBare = 0;
  const refine = (mu) => {
    if (!mu) return null;
    const out = Float32Array.from(mu);
    const sh = new Float32Array(S * S), av = new Float32Array(S * S), shut = new Uint8Array(S * S);
    for (let R = 0; R < H; R++) for (let C = 0; C < W; C++) for (let l = 0; l < nz; l++) {
      let sumShare = 0, sumMu = 0, sumOpen = 0, isHard = false, isDecid = false, n = S * S; // n: the cube's cells that are not a roof's own
      for (let sy = 0; sy < S; sy++) for (let sx = 0; sx < S; sx++) {
        const q = sy * S + sx, f = (R * S + sy) * w + C * S + sx;
        if (PLANT_BY_ROOF && hard(f)) { if ((shut[q] = solidAt(mu, f * nz + l) ? 1 : 0)) { sh[q] = av[q] = 0; n--; continue; } } else { shut[q] = 0; if (hard(f)) isHard = true; }
        sh[q] = share[f * nz + l]; av[q] = 1 - openShare(f, l);
        sumShare += sh[q]; sumMu += mu[f * nz + l]; sumOpen += 1 - av[q]; if (decid[f]) isDecid = true;
      }
      if (isHard || !n || !(sumShare > 0 || (sumOpen > 0 && sumMu > 0))) continue; // a roof, or nothing the walk can say: the lidar as it is
      if (isDecid && sumMu > 0 && sumShare > 0) continue; // a deciduous crown seen leaf-off: its branches, not its leaves (THE LEAVES)
      if (!PLANT_MOVES && sumMu > 0 && sumShare > 0) continue;
      const meanMu = sumMu / n;
      /* where the density goes: where the walk saw plant, else where it did not see open air */
      const wts = sumShare > 0 ? sh : av;
      let sumW = 0; for (let q = 0; q < S * S; q++) sumW += wts[q];
      for (let sy = 0; sy < S; sy++) for (let sx = 0; sx < S; sx++) {
        const q = sy * S + sx, c = C * S + sx, r = R * S + sy, i = (r * w + c) * nz + l;
        if (shut[q]) continue;
        if (meanMu > 0) {
          const all = sumW > 0 ? n / sumW : 0, bare = !(sumShare > 0);
          out[i] = !all || (bare && sumOpen > OPEN_TAKES * n) ? 0 : Math.min(SOLID_MU, meanMu * wts[q] * (bare ? 1 + OPEN_KEEPS * (all - 1) : all));
          if (mu === muL) { if (sumShare > 0) refined++; else if (out[i] === 0) { trimmed++; if (bareShare(r * w + c, l) > 0) trimmedBare++; } }
        } else if (sh[q] > 0) { out[i] = Math.min(SOLID_MU, sh[q] * ((PLANT_LENT && borrow(mu, c, r, l)) || unlent(muOnL ? (mu === muL ? 1 : 2) : 0, z0 + (l + 0.5) * dz - ground[r * w + c]))); if (mu === muL) added++; }
      }
    }
    return out;
  };
  const mu = refine(muL), muOn = refine(muOnL);

  /* 4b. SHAVED BY THE SKY (plants.skyOpen, skyFromPlants; the core session's, 2026-12-23): a cell the walks' photos see straight through to the sky holds nothing, the
     lidar's crown and the walks' plant alike; the lidar's own roofs and structures are left alone. A cell goes whole or not at all: the middle four fifths of its height open.
     The summer copy asks a wider hole (a gap between bare twigs is full of leaves in June). Nothing here ever adds. */
  let shaved = 0, roofShaved = 0;
  const skyOverRoof = !sky || !SKY_OPENS_ROOFS ? null : SKY_OPENS_ROOFS === 2 ? sky.open : sky.roof; // (SKY_OPENS_ROOFS: a roof has no leaves, so both copies are opened alike)
  if (sky) for (let f = 0; f < w * h; f++) {
    const roofed = hard(f);
    if (roofed && !PLANT_BY_ROOF && !skyOverRoof) continue;
    let opened = false;
    for (let l = 0; l < nz; l++) {
      const i = f * nz + l; if (!(mu[i] > 0) && !(muOn && muOn[i] > 0)) continue;
      const a = z0 + (l + 0.1) * dz - ground[f], b = a + 0.8 * dz;
      if (roofed && solidAt(mu, i)) { if (skyOverRoof && skyOverRoof(f, a, b)) { mu[i] = 0; if (muOn) muOn[i] = 0; roofShaved++; opened = true; } continue; }
      if (roofed && !PLANT_BY_ROOF) continue;
      if (sky.open(f, a, b)) { if (mu[i] > 0) { mu[i] = 0; shaved++; } if (muOn && sky.leaf(f, a, b)) muOn[i] = 0; }
    }
    if (opened) { under[f] = 1; stillRoof(mu, f); }
  }

  /* 5. BUILT THINGS THE WALKS SAW: walls and decks added where the lidar has no roof or structure (only added). */
  const builtKind = new Uint8Array(w * h);
  let structuresAdded = 0, decksAdded = 0, builtOver = 0;
  const overAir = { cells: 0, opened: 0, stood: 0 }; // (ROOF_OVER_AIR) cells a roof over open air changes, those that hold less than the block did, those where a roof stands higher than the block did
  const deckUnder = { cells: 0, laid: 0, opened: 0, roof: 0, noRoof: 0, lidars: 0 }; // (DECK_UNDER_ROOF) cells with boards under a ceiling off the lidar's roofs; those they are laid in; that hold less than the block did; where a ceiling stands over them; where one is let go for want of a height; and cells on a lidar roof, left as they are
  if (built) {
    const deckMu = -Math.log(1 - DECK_STOP) / dz; // a layer's mean density that lets 1 - DECK_STOP through it straight down
    const crownOver = (f, zm) => { for (let l = 0; l < nz; l++) if (z0 + l * dz >= ground[f] + zm - 1e-6 && mu[f * nz + l] > 0) return true; return false; };
    for (let f = 0; f < w * h; f++) {
      /* the lidar's roof or structure stands as it is; the walks' own go on over it (BUILT_OVER_LIDAR), and in what they opened under it (2c, a deck under a roof, the sky) */
      const roofed = hard(f), below = roofed && (unbuilt[f] === 5 || (under !== null && under[f] === 1)), own = roofed && BUILT_OVER_LIDAR === 2 ? built.seen : null;
      if (DECK_UNDER_ROOF && roofed && built.decks?.has(f)) deckUnder.lidars++;
      if (roofed && BUILT_OVER_LIDAR !== 1 && !own && !below) continue;
      let lid = -1; if (roofed) for (let l = 0; l < nz; l++) if (solidAt(mu, f * nz + l)) lid = l;
      const mayAt = (l) => !roofed || (l > lid ? BUILT_OVER_LIDAR === 1 : below && !solidAt(mu, f * nz + l));
      let put = 0;
      const g = ground[f];
      const s = built.solid[f], t = built.solidTop[f];
      const boards = DECK_UNDER_ROOF && !roofed ? boardsAt(built, f, { g, z0, dz, nz }) : null;
      if (DECK_UNDER_ROOF && !roofed && built.decks?.has(f)) { const d = built.decks.get(f), at = { g, z0, dz, nz }; let roof = false, no = false; deckUnder.cells++; for (let q = 0; q < d.length; q += 4) { const k = d[q + 3] ? ceilingLayer(d, q, at) : null; if (k === -1) no = true; else if (k !== null && z0 + k * dz < g + t) roof = true; } if (roof) deckUnder.roof++; if (no) deckUnder.noRoof++; }
      if (!roofed && s > 0 && t > 0 && ((ROOF_OVER_AIR && built.roofs?.has(f)) || boards?.length)) {
        const at = { g, z0, dz, nz }, over = crownOver(f, builtTopAt(built, f, at)); let less = false, more = false;
        for (let l = 0; l < nz; l++) {
          const a = blockShare(built, f, l, at), was = blockShare(built, f, l, at, 0, 0);
          if (a < was - 1e-6) less = true; else if (a > was + 1e-6) more = true;
          if (!(a > 0)) continue;
          put++;
          for (const arr of [mu, muOn]) if (arr) arr[f * nz + l] = Math.min(SOLID_MU, a * SOLID_MU + (1 - a) * arr[f * nz + l]);
        }
        if (boards?.length && less) deckUnder.opened++;
        if (ROOF_OVER_AIR && built.roofs?.has(f)) { if (less || more) overAir.cells++; if (less) overAir.opened++; if (more) overAir.stood++; } // (a cell with a deck's boards in it too is counted in both)
        if (put) { structuresAdded++; builtKind[f] = over ? 104 : 4; }
      } else if (s > 0 && t > 0) {
        const over = crownOver(f, t), sq = own?.solid.get(f);
        for (let l = 0; l < nz; l++) {
          let a = 0;
          if (sq && l > lid) { /* over a roof by what was seen (2): each square's share to its own height, not the whole cell to its tallest square's */
            for (let q = 0; q < sq.length; q += 2) a += sq[q + 1] * Math.max(0, (Math.min(z0 + (l + 1) * dz, g + sq[q]) - Math.max(z0 + l * dz, g)) / dz);
            a = Math.min(1, a);
          } else {
            const fz = (Math.min(z0 + (l + 1) * dz, g + t) - Math.max(z0 + l * dz, g)) / dz;
            if (!(fz > 0) || !mayAt(l)) continue;
            a = s * fz;
          }
          if (!(a > 0)) continue;
          put++; if (roofed && l > lid) builtOver++;
          for (const arr of [mu, muOn]) if (arr) arr[f * nz + l] = Math.min(SOLID_MU, a * SOLID_MU + (1 - a) * arr[f * nz + l]);
        }
        if (!roofed || put) {
          structuresAdded++;
          builtKind[f] = over || roofed ? 104 : 4; // under a crown the crown keeps the kind, over a roof the roof does
        }
      }
      const so = built.open[f], to = built.openTop[f];
      if ((so > 0 && to > 0) || boards?.length) {
        const at = (up) => Math.floor((g + up - 0.01 - z0) / dz), l = at(to), lay = []; // the boards, just under the walking surface: [layer, how much of it]
        if (so > 0 && to > 0 && l >= 0 && l < nz && mayAt(l)) lay.push([l, so]);
        const sq = own?.open.get(f) || []; // over a roof by what was seen (2): each square's boards at the height they were seen at
        for (let q = 0; q < sq.length; q += 2) { const k = at(sq[q]); if (k > lid && k >= 0 && k < nz) lay.push([k, sq[q + 1]]); }
        if (boards?.length) { for (const b of boards) lay.push(b); deckUnder.laid++; } // under a ceiling (DECK_UNDER_ROOF): each square's own, at its own height
        if (lay.length) {
          const over = crownOver(f, boards?.length ? Math.max(to, ...boards.map((b) => b[2])) : to);
          for (const [k, sh] of lay) for (const arr of [mu, muOn]) if (arr) arr[f * nz + k] = Math.min(SOLID_MU, arr[f * nz + k] + sh * deckMu);
          decksAdded++;
          if (!builtKind[f]) builtKind[f] = over || roofed ? 106 : OPEN_STRUCTURE;
        }
      }
    }
  }

  /* 6. AS DENSE AS THE WALKS' PHOTOS SHOW IT (plants.solved): the finished cells' bare density, block by block. */
  const dense = SOLVED_READ && solved ? asSolved(solved, { mu, muOn, muL, ground, hard, built, builtKind, w, h, nz, z0, dz, cellM: grid.cell * mercScale(G.lat), laying: layingOf(meta) }) : null;

  /* The fine grid's kinds and tops, from the lidar's (as placed) and the walk's plant. */
  const kindF = Uint8Array.from(placed), top = new Float32Array(w * h).fill(NaN);
  for (let f = 0; f < w * h; f++) {
    let hi = -1;
    for (let l = nz - 1; l >= 0; l--) if (mu[f * nz + l] > 0) { hi = l; break; }
    if (hi >= 0) { top[f] = z0 + (hi + 1) * dz - ground[f]; if (!kindF[f]) kindF[f] = 2; }
    else if (kindF[f] === 2 || kindF[f] === 3) kindF[f] = 0;
    if (builtKind[f] === 4 || builtKind[f] === OPEN_STRUCTURE) kindF[f] = builtKind[f];
  }
  /* Per half-metre cell, what the walk did there: 1 it saw plant, 2 it saw open air and the lidar was trimmed, 3 a
     lidar tree stood here and is gone. */
  const walk = new Uint8Array(w * h);
  for (let f = 0; f < w * h; f++) for (let l = 0; l < nz; l++) if (share[f * nz + l] > 0) { walk[f] = 1; break; }
  if (dense) for (let f = 0; f < w * h; f++) if (dense.puts[f]) walk[f] = 1; // plant only the walks' photos know of
  const claims = (f) => (open && open[f] > 0) || (openHigh && openHigh.hi[f] > openHigh.lo[f]) || (openBare && openBare.hi[f] > openBare.lo[f]);
  if (muL) for (let f = 0; f < w * h; f++) if (!walk[f] && claims(f)) { for (let l = 0; l < nz; l++) if (muL[f * nz + l] > 0 && mu[f * nz + l] === 0) { walk[f] = 2; break; } }
  if (under) for (let f = 0; f < w * h; f++) if (under[f] && !walk[f]) walk[f] = 2; // air seen where the lidar has a roof's column
  for (let f = 0; f < w * h; f++) if (unbuilt[f] === 6) walk[f] = 6; // a lidar built thing taken away here
  for (let f = 0; f < w * h; f++) if (builtKind[f]) walk[f] = builtKind[f] % 100 === 4 ? 4 : 5; // what the walk built here
  if (removed.length) for (let r = 0; r < h; r++) for (let c = 0; c < w; c++) { const f = r * w + c; if (!walk[f] && isGone(parent(c, r)) && Number.isNaN(top[f])) walk[f] = 3; }
  /* WHAT THE WALKS SAW THAT HAS NO PLACE HERE (COUNT_LOST; docs/LIDAR-GATES.md row 21): the grid is the lidar's, as wide and as tall as the lidar found things to be */
  let lost = null;
  if (COUNT_LOST) {
    const roofM = z0 + nz * dz, bc = plants.cellM || 0.3048, cy = grid.cellY || grid.cell;
    lost = { boxes: (plants.boxes || []).length, plantOff: 0, plantOver: 0, plantOverM3: 0, wallOver: 0, deckOver: 0, underCrown: 0 };
    for (const [i, j, lo, hi] of plants.boxes || []) {
      const [x, y] = toMerc(fromLocal(origin, [(i + 0.5) * bc, (j + 0.5) * bc])), c = Math.floor((x - grid.x0) / grid.cell), r = Math.floor((grid.y1 - y) / cy);
      if (c < 0 || r < 0 || c >= w || r >= h) { lost.plantOff++; continue; }
      const over = ground[r * w + c] + hi / 10 - Math.max(roofM, ground[r * w + c] + lo / 10);
      if (over > 0) { lost.plantOver++; lost.plantOverM3 += over * bc * bc; }
    }
    lost.plantOverM3 = Math.round(lost.plantOverM3);
    if (built) for (let f = 0; f < w * h; f++) {
      if (built.solid[f] > 0 && built.solidTop[f] > 0 && ground[f] + built.solidTop[f] > roofM) lost.wallOver++;
      if (built.open[f] > 0 && built.openTop[f] > 0 && ground[f] + built.openTop[f] - 0.01 >= roofM) lost.deckOver++;
      if (builtKind[f] > 100 && !hard(f)) lost.underCrown++; // it stands in the file, but the cell is called tree
    }
  }
  const switches = Object.entries({ UNBUILT_BY_LOOK, PLANT_BY_ROOF, BUILT_OVER_LIDAR, AIR_UNDER_ROOF, SKY_OPENS_ROOFS, DECK_KEEPS_ROOF, SHIFT_LEAVES_OLD, ROOF_OVER_AIR, DECK_UNDER_ROOF }).filter(([, v]) => v);
  const out = {
    meta: {
      v: meta.v, tool: 'shade', build: meta.build, at: now.toISOString(), basedOn: meta.basedOn || null,
      fused: { version: FUSE_VERSION, from: 'the shade map\'s lidar model and one yard walk\'s plants (fuse.js)', lidarAt: meta.at, walk: plants.walk ?? null, walkAt: plants.at ?? null, walkFit: plants.fit || null, sub: S, walkInLeaf, refined, added, trimmed, trimmedBare, shaved, seenOpen: !!open, seenOpenHigh: !!openHigh, seenOpenBare: !!openBare, moved, removed, built: !!built, structuresAdded, decksAdded, notBuilt, toDeck, ground: groundFused, ...(dense ? { solved: dense.did } : {}), ...(switches.length ? { switches: Object.fromEntries(switches), unbuiltLent, unbuiltLeft, deckKept, airUnder, roofShaved, builtOver, leftBehind } : {}), ...(ROOF_OVER_AIR ? { roofsOverAir: overAir } : {}), ...(DECK_UNDER_ROOF ? { decksUnderCeilings: deckUnder } : {}), ...(lost ? { lost } : {}) },
      fences: meta.fences || [], grid, layers: { z0, dz, nz }, lidar: meta.lidar || null, photo: meta.photo || null, rule: meta.rule, leaves: meta.leaves,
    },
    arrays: { ground, kind: kindF, top, mu, walk },
  };
  if (muOn) out.arrays.muOn = muOn;
  return out;
}
