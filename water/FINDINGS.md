# What we know about water on a lawn

**The water tool's memory (water session).** Read it before changing a
threshold or interpreting a result, and add to it after every measurement.

Same rules as docs/DETECTOR-FINDINGS.md, which this file copies the form of:

- **HARD FINDING** — measured here (with how to repeat it), or measured by
  the core session and said so, or cited with a link.
- **SPECULATION** — a theory that fits and has not been tested. It may be
  worth acting on. It is not worth asserting.
- **THE PLAN** — what the owner decided. A decision, not a result.
- **THE BAR** — what a step must reach, written down BEFORE it is measured.

Every finding carries its date and what it was measured on. Addresses never
go in this file (or anywhere in the repository): lots are named by a label.

---

## Where things stand

*Kept current so a fresh session can pick up without the conversation.*

- **2026-11-02: the white paper** (public/paper.html, /paper) describes the live model for homeowners and a turf
  scientist, and is the current summary of what the model does and what has been checked; keep it true to the code
  (water/TODO.md, Rules). Parts of the list below are older than H53-H74 (roots by species, the Kc table, the water
  table, perched water, the moisture page): the paper and those entries win where they differ.

- **THE WATERING PLAN (owner's vision, VISION.md, 2026-10-18) is live on the
  admin-only site**: soil survey + ten years of weather + the daily water
  balance per square metre -> zones, how much and how often each month, this
  week's next watering, ground left too wet or dry; downspouts, gutters and
  the 4 in topsoil choice saved with the map; shade from the shade map's own
  light worker; the hillside reading (S10). H16, S8-S10; sources in
  PARAMS-SOURCES.md. Root zone 8 in (owner, 2026-10-20; was 12), cool/warm season (owner);
  at most two soak cycles a day, and depths put down with the IA scheduling multiplier (H24). Paving
  heat as an estimate (S8). SAM 3 on Replicate scored for paving and
  lost to the free lidar + photo (H18); so did IGNF's FLAIR, with or without
  lidar height (H19). Overture's buildings (with roofs both lidar finders
  agree on) and its road and sidewalk bands are on top since 2026-10-19 (H20).
- **Step 1, the low-spot map, works offline** (2026-10-16): water/lib/ reads
  a lot's lidar from the public octrees, builds a 1 m ground surface, finds
  roofs, fills low spots, traces runoff and measures the ground beside each
  building, in 2-5 s a lot. `node water/tools/lowspots.mjs` with WATER_LOTS;
  workflow "Water" runs it and the tests.
- **Over the 104-map corpus (H9)** it runs on 98, and reports a low spot on
  59% of lawns -- many of them far too deep to be lawn hollows (S5).
- **Sorting spots by kind (H10)**: from the points alone, only 2 of 11
  "hollows" in a blind photo check were on open ground (the rest pavement,
  roofs, trees). So only hollows on a saved map's traced lawn count as lawn
  problems; trees are sorted out well (4 of 5).
- **Paving and roofs (H12)**: paving is judged from the laser's brightness
  calibrated on the map's own traced lawn (AUC 0.90 against the Chesapeake
  land use on squares it was not fitted on); roofs are found 85%, 80%
  precise. The map shows the lot's cover and runoff weighted by surface.
- **Roofs (H13)**: the water map's finder OR the shade map's: 91% of roof
  found (98% within 1 m), 77% precise (86% within 1 m).
- **The site is admin only** until it ships (owner, 2026-10-16), and the
  dashboard card is asked of the core session.
- **What it can see is now measured on made-up ground (H8), not yet on real
  wet spots.** Roughly: a spot holding 5 cm or more of water, 8 m or more
  across, is found most of the time; anything 3 m across, or holding under
  3 cm, is not. The field check (THE BAR below) has not happened.
- **The site is live** (2026-10-16, 4:05 PM EDT): water.<home domain>. An
  address (or "where I am") -> the county's property line -> the lidar,
  read in the browser -> the low-spot map over the photo. Finding the
  property is the shade map's way, through the water Worker, which asks
  Lawn Mapper's public routes server-side (they answer only Lawn Mapper's
  origin in a browser). Nothing is saved. Reading a signed-in visitor's
  saved Lawn Mapper maps (lawn outlines included) needs Lawn Mapper to let
  this site ask for them: not built, to be asked of the core session.
- **The owner's spreader barometer (H15)** follows a yard's overall slope
  (r 0.89-0.97) but is off by 19-50 cm even on flat ground, so it cannot
  check centimetre hollows.
- **Waiting on:** the first real rain, for the field check.

---

## THE PLAN (owner, 2026-10-15; relayed by the core session 2026-10-16)

Model how rain and irrigation behave on one lawn, so a person can tune their
watering and see problems worth fixing. "I don't want to do it if it can't
work well, and it has to be nearly free." Each step passes a bar written
down before it is measured, or the work stops and says so.

1. Low-spot map (lidar ground -> surface -> filled depressions, flow, grade
   beside the house), checked against the owner's GPS photos of standing
   water after a real rain.
2. A watering schedule per zone: a daily water balance, calibrated by a
   can-and-ruler soak test, checked against a soil moisture meter.
3. Recommendations, only for what 1 and 2 have proven, worded "likely" until
   a soak test confirms them.

## THE BAR for step 1 (owner's suggestion, written 2026-10-16, before any field data)

- At least **7 of 10 real wet spots found**, and at least **7 of 10 reported
  spots really wet**, over the lots the owner checks after the next real rain.
- "Found" means a reported spot whose wet area comes within **5 m** of the
  photo's GPS position (a phone's fix is good to 3-5 m under open sky).
  "Really wet" means standing water or ground that squishes underfoot inside
  or within 5 m of the reported spot.
- Only spots on the lot count, and only spots the map can be asked about:
  the photo has to be on open ground the lidar saw (not under a deck, not
  where the house has been extended since the flight).
- Fixed before the check: the kernel (0.8 m), MIN_DEPTH 3 cm, MIN_AREA 4 m^2,
  and the noise floor rule (lib/lowspots.js). If the check fails, say so;
  re-tuning on the same photos and re-scoring them is not a pass.

---

## HARD FINDINGS

### H1. Lidar ground density and scatter (core session, 2026-10-15/16)

USGS 3DEP, the same Entwine octrees the shade map reads; ground is class 2.
On 11 corpus lots: **1-9 ground points per m^2**. The points within each 1 m
cell scatter **1.2-3.5 cm** (median standard deviation). So a low spot needs
to be at least ~2 m across and 3-5 cm deep to tell from noise. Swath seams
could be checked on only one flight (a **2 cm step**), because Entwine keeps
a single point_source_id on most clouds. The lidar is as old as its flight;
regrading since then is invisible.

### H2. The soil survey over the corpus (core session, 2026-10-15/16)

USDA Soil Data Access (https://sdmdataaccess.sc.egov.usda.gov/Tabular/post.rest,
SQL with SDA_Get_Mukey_from_intersection_with_WktWgs84). Of the 104 locked
corpus lots (tools/locked-lawns.json): **103 have a named soil with a
drainage class**; 24 are "Urban land-X complexes" with a named soil listed;
1 is Urban land only. Drainage class of the top component: **51 well, 21
moderately well, 15 poorly, 8 somewhat poorly, 4 somewhat excessively, 2
very poorly, 2 excessively drained.** **53 have a water-table depth**
(muaggatt.wtdepannmin). The top horizon carries ksat_r (um/s), awc_r, sand
and clay. CAVEAT: the survey maps the native soil; a lawn is usually graded
fill and compacted topsoil, so infiltration can be far below the survey's
ksat.

### H3. Groundwater wells (core session, 2026-10-15/16)

USGS NWIS lists **zero active groundwater wells** over roughly Holland to
Ionia. The practical substitute is the soil survey's water-table depth.

### H4. Weather and storms (core session, 2026-10-15/16)

NASA POWER daily, no key: PRECTOTCORR, T2M, RH2M, WS2M, ALLSKY_SFC_SW_DWN,
EVPTRNS -- enough for FAO-56 reference ET. NWS has the forecast. POWER's
rain is a coarse grid that misses local storms; until Turf Tools answers
(https://claude.ai/artifact/QDLx1YVwoysn1XysfGt3rS), a user enters their own
gauge or controller totals. NOAA Atlas 14 storm sizes answer with no key,
e.g. https://hdsc.nws.noaa.gov/cgi-bin/new/cgi_readH5.py?lat=..&lon=..&type=pf&data=intensity&units=english&series=pds

### H5. Shade (core session, 2026-10-16)

The shade map's per-cell light is readable from the live site (its public
/api/shade/* routes and modules under /shade/). Shaded turf uses less water.

### H6. The first three West Michigan points (water session, 2026-10-16)

Three development points (a Hudsonville-area street, a Wyoming-area street,
central Grandville; coordinates not kept), each a 50 m lot plus 40 m round
it, read by water/tools/lowspots.mjs:

| flight (octree)                       | flown (laser clock) | ground pts/m^2 over open ground | scatter* | noise floor |
|---------------------------------------|---------------------|-----|--------|--------|
| USGS_LPC_MI_31Co_Ottawa_2016_LAS_2019 | 2017-11-26          | 2.90 | 3.6 cm | 4.4 cm |
| USGS_LPC_MI_31Co_Kent_2016_LAS_2019   | 2017-11-26          | 3.38 | 3.0 cm | 3.3 cm |
| USGS_LPC_MI_31Co_Kent_2016_LAS_2019   | 2017-11-27          | 1.70 | 3.5 cm | 4.3 cm |

\* median standard deviation of the ground points within 2 m of each cell
(lib/surface.js `sd`). This includes the ground's own slope and texture
across those 4 m, so it reads higher than H1's within-1 m-cell figure.

- **Neither octree classes buildings.** All three boxes held classes 1, 2
  and 7 only (e.g. 16,863 ground, 9,498 unclassified, 6 noise in the first
  Kent box; 42,568 / 54,666 / 18 in the Ottawa one). Roofs are
  found from the points instead (lib/surface.js): no ground, 2 m+ up,
  80%+ single returns. Looked right on all three maps by eye; not measured.
- **Both flights are late November**, leaves off: ground under deciduous
  trees is seen. (USGS's own dates for these work units run Nov 2017 - May
  2018, and the datum correction uses that window's middle.)
- Each lot took 2-5 s on one CPU, the network included.

### H7. Noise alone digs low spots several error bars deep (water session, 2026-10-16)

On flat made-up ground (1.2 ground pts/m^2, 2 cm scatter, 80 m square), the
filled surface showed spurious spots 2.3-2.8 cm deep whose own error bars
(the bottom's and the rim's standard errors combined) were 1.2-1.8 cm.
Filling picks the lowest bottom and the highest spill path the noise offers,
so "depth over its error bar" is not a test: a 3-sigma rule passed noise.
Replaced by a noise floor measured per flight (lib/lowspots.js noiseFloor):
eight runs of flat ground with the lot's own density and scatter; a real spot
must be deeper than the deepest spot noise dug in any of them.

### H8. What the map can find, on made-up ground (water session, 2026-10-16)

`SEEDS=10 node water/tools/limits.mjs`. Smooth dishes 3-12 m across and
3-12 cm deep, on flat ground and ground falling 0.5% and 1%, alone in a 50 m
lot, 10 noise seeds each; binned by the water each dish REALLY holds (a dish
on a slope spills on its low side). Share of dishes reported, with the
number of trials:

    1.2 ground pts/m^2, 2.5 cm scatter: noise floor 4.2 cm, 0.017 false spots per lot
      water held      3 m      5 m      8 m     12 m across
      2.0-3.0 cm   0% (20)  0% (20)  0% (10)  0% (30)
      3.0-4.5 cm   0% (20)  0% (10)  0% (20)     -
      4.5-6.5 cm   0% (20) 10% (20) 65% (20) 85% (20)
      6.5-9.0 cm   5% (20) 40% (20) 95% (20) 85% (20)
      9.0-20 cm   23% (30) 70% (30)100% (20)100% (20)

    1.2 ground pts/m^2, 3.5 cm scatter: noise floor 5.9 cm, 0.017 false spots per lot
      2.0-3.0 cm   0% (20)  0% (20)  0% (10)  0% (30)
      3.0-4.5 cm   0% (20)  0% (10)  0% (20)     -
      4.5-6.5 cm   0% (20)  0% (20) 15% (20) 35% (20)
      6.5-9.0 cm   0% (20)  5% (20) 55% (20) 50% (20)
      9.0-20 cm    7% (30) 37% (30) 90% (20)100% (20)

    3 ground pts/m^2, 2.5 cm scatter: noise floor 2.1 cm, 0.000 false spots per lot
      2.0-3.0 cm   0% (20)  0% (20)  0% (10) 20% (30)
      3.0-4.5 cm   0% (20)  0% (10) 20% (20)     -
      4.5-6.5 cm   0% (20) 35% (20)100% (20)100% (20)
      6.5-9.0 cm  15% (20) 70% (20)100% (20)100% (20)
      9.0-20 cm   40% (30) 97% (30)100% (20)100% (20)

    3 ground pts/m^2, 3.5 cm scatter: noise floor 3.0 cm, 0.015 false spots per lot
      2.0-3.0 cm   0% (20)  0% (20) 20% (10) 47% (30)
      3.0-4.5 cm   0% (20) 10% (10) 35% (20)     -
      4.5-6.5 cm  10% (20) 40% (20)100% (20)100% (20)
      6.5-9.0 cm  20% (20) 80% (20)100% (20)100% (20)
      9.0-20 cm   37% (30) 97% (30)100% (20)100% (20)

Read plainly: **on these flights a spot 3 m across is nearly invisible, a
spot 5 m across is a coin toss unless it holds 7 cm or more, and a spot 8 m
or more across holding 5 cm or more is found most of the time.** Noise
alone makes under 2 false spots per 100 lots. The reported depth runs
shallow -- smoothing takes 1-3 cm off -- so a reported depth is a "at least".

Also measured and NOT adopted: a narrower kernel for denser flights (sigma
down to 0.5 m at 3 pts/m^2). At 2.5 cm scatter it helped (5 m spots holding
4.5-6.5 cm: 35% -> 50%); at 3.5 cm, which is what the real lots show (H6),
it hurt (the same row: 40% -> 10%; 5 m, 6.5-9 cm: 80% -> 45%), because the
noise floor rose faster than the spots got deeper.

These are made-up dishes in Gaussian noise. Real ground has texture, swath
seams (H1: a 2 cm step), and things that are not ground at all; real
detection will be lower and false spots higher. H8 is the ceiling, not the
forecast.

### H9. The low-spot map over the locked corpus (water session, 2026-10-16)

Workflow "W. Water tool", task corpus, run 38962100110 (4:28 PM EDT): the
locked set, 104 maps (fingerprint 131u7jm), each its property line plus
30 m, the lidar picked by the shade map's own lidarAt. Maps are numbered,
never named.

- **Ran on 98 of 104**; 6 have no public lidar on AWS. 49 different
  flights in 23 states; **only 13 maps are in West Michigan** (Kent 2016 x9,
  Ottawa 2016 x4). The corpus is a national sample, not the owner's area.
- Ground points per m^2 over open ground: **median 3.2** (10th-90th 1.5-9.0).
  Scatter (H6's measure): **median 4.4 cm**, worst 11.5 cm. Noise floor:
  **median 3.4 cm** (10th-90th 1.6-6.7 cm); 4 lots over 10 cm, where the
  map can see almost nothing.
- **58 of 98 lawns (59%) carry at least one reported low spot**: 133 spots
  on lawns, 205 on the lots. Where there is one, it covers a median 4% of
  the lawn.
- **Many are deep**: the deepest spot on a lawn is over 25 cm on at least 28
  lawns (counted from #18-#104 of the log), up to 104 cm. A lawn hollow does not hold a meter of water; these
  are almost certainly built or wet features -- ponds, ditches and swales,
  in-ground pools, window wells, a creek -- or ground the flight misread.
  S5 below. **Not yet separated from real lawn hollows.**
- Beside the house (91 lots with a roof on the lot): ground falls toward the
  house along a median **8%** of the outline; **10 lots** have a quarter or
  more falling toward it; a median **22%** of the outline meets the code's
  5% fall. See S6 before reading that last number as a fact about houses.
- 1.7 s a lot (median) on GitHub's runner.

Lawn Mapper's zone answered **403 to every request from GitHub's runner**
(the first corpus run, 38958512969: 0 of 104), so the workflow tools pick
the lidar by importing worker/src/shade.js's lidarAt instead of asking
/api/shade/lidar. The water Worker (on Cloudflare) is not refused.

### H10. Telling a lawn hollow from everything else (water session, 2026-10-16)

water/lib/kinds.js sorts each reported spot by what the points say about
it: water (few returns, or class 9), trees (canopy over it), paved (under
0.45 of the open ground's returns, or dark ground returns), ditch (long and
narrow), built (deep against a wall), deep (over 25 cm), else hollow.

**Development set**: 12 squares of 200 m round Grand Rapids, 247 reported
spots; 34 photographed and looked at. Of the spots first called water,
only 1 of 8 was water (a pond); the rest were roads and driveways. Of those
called hollow, most were in woods or under conifers. The trees and paved
rules were added and the water ratio lowered from 0.35 to 0.15, LOOKING AT
THESE 34, so they score nothing.

**Blind test**: 12 other squares in the owner's work area (Rockford, Byron
Center, Caledonia, Jenison, Walker, Wayland, Kentwood, Wyoming, Comstock
Park, Ada, Allendale, Hudsonville; 209 spots: 82 hollow, 80 trees, 21 ditch,
18 paved, 8 deep). 30 photographed, unlabelled; what each showed was written
down BEFORE the rules' answers were revealed:

| rules said | n  | right | what the photos showed instead |
|------------|----|-------|--------------------------------|
| hollow     | 11 | **2** | pavement 4, roofs the roof-finder missed 2, a tree, a gap between buildings |
| trees      | 5  | **4** | a roof |
| paved      | 5  | **2** | open ground, trees 2 |
| ditch      | 5  | 0 of 5 truly ditches | open ground 3, trees, pavement |
| deep       | 4  | --    | 3 on open ground (a field basin, a dirt arena, a dark patch), a roof |

So **the points alone cannot tell a lawn hollow from pavement or a roof**:
2 of 11 "hollows" were on open ground. The **trees** rule works (4 of 5).
**Roofs are missed** often enough to matter (4 of 30 photos were on a
roof): the roof-finder's rule (no ground, 2 m up, 80% single returns) lets
some roofs through.

What follows, and is built: a spot counts as a lawn problem only when it is
a hollow AND on the traced lawn of a saved map; everything else is shown
faint as "low, but not a lawn problem". Without a traced lawn the page says
some spots may be on pavement or a roof. Whether hollows ON a traced lawn
are real is still the field check's question.

**Over the locked corpus with the kinds** (workflow "W. Water tool", task
corpus, run 38981476880, 7:30 PM EDT; 98 of 104 maps, as H9): the 133 spots
touching a traced lawn sort as **40 hollow, 35 trees, 30 ditch, 14 deep,
14 paved**. **25 of 98 lawns (26%) have a lawn hollow** (H9's 59% counted
every kind); the deepest hollow on a lawn is a median 12.8 cm, at most
22.3 cm. The ditch rule scored 0 of 5 in the blind check, so the 30
"ditches" on lawns are unsorted: some will be yard swales, which do hold
water after rain.

### H11. The laser's brightness, and the rest, for "is this cell lawn" (water session, 2026-10-17)

Owner's question: is the return brightness used to tell pavement and water
apart? water/lib/cells.js measures every 1 m cell from the points alone,
each relative to its own box: ground brightness (over the box's 75th
percentile), return density, canopy share, single-return share, roughness,
how far the ground stands over its surroundings (a flat roof called
ground), no ground return. water/tools/surfaces.mjs, workflow "W. Water
tool" task surfaces, run 2026-10-17 9:48 PM EDT: inside the property line
and off the roofs of the locked corpus, a cell is LAWN if inside the traced
lawn; maps split odd/even, fitted on 48 (61,925 cells), scored on 50
(64,347 cells, 63% lawn).

AUC on the test half (0.5 = a coin, 1 = perfect):

| measure | AUC |
|---|---|
| **brightness** | **0.70** (0.705 where the cell has a ground return) |
| single returns | 0.58 |
| return density | 0.45 (i.e. 0.55 the other way) |
| canopy | 0.42 (0.58 the other way: trees are not lawn) |
| roughness, raised, no-return | 0.49-0.51 (nothing) |
| all together, logistic | **0.69** -- no better than brightness alone |

**For the low-spot map with no traced lawn** (test half): 21 spots called
hollow inside property lines, 14 (67%) on the traced lawn. Adding "its
cells look like lawn" (cut 0.5, chosen on the fit half) kept 20, 14 on the
lawn (70%): one spot removed, none of the real ones lost. Nothing worth
shipping; LAWN_MODEL stays null and the map does not use it.

Read plainly: **brightness carries a real but weak signal** -- grass is
brighter than asphalt, but concrete, mulch, beds and bare soil overlap it,
and the traced lawns are themselves loose at the edges. The other measures
add nothing a straight-line model can use. **Water was not measured**: the
corpus has no water labels; the water rule stays on return density and
class 9 (H10). Also from this run: inside property lines, 67% of the
spots the kinds call hollow ARE on the traced lawn -- far better than the
2 of 11 in H10's photo check, which counted roads and parking lots outside
any property line.

### H12. Roofs, and how impervious the rest is, on the Chesapeake land use (water session, 2026-10-17)

Owner, 2026-10-17: the lawn is always traced by the time a map reaches the
water map, so judge how impervious the NON-lawn ground is, by the laser's
brightness calibrated per map on the traced lawn (and roofs).

Answer key: the Chesapeake Bay Program's 1 m land use (lib/chesapeake.js;
the service the core's landcover.js reads), read onto the water map's grid
with the lidar's datum shift. `SQUARES=24 node water/tools/impervious.mjs`
(also workflow "W. Water tool", task impervious), run 2026-10-17 about
11:40 PM EDT: 23 residential squares of 160 m kept from 96 drawn in
Fairfax, Montgomery, Howard, Chesterfield, Lancaster, York and Dauphin
counties; 6 flights. The land use's turf stands in for the traced lawn.

**Roofs** (the water map's finder, lib/surface.js, against "Structures"):
**85% of roof cells found, 80% of what it calls roof is roof, IoU 0.71.**
Worst on VA_Sandy_2014 (Chesterfield, 6 squares): 54-78% precision.

**Paving**, ground-return brightness (3 x 3 cells) of open, non-roof cells;
"Roads" + "Other Impervious" against the pervious classes; AUC pooled over
all squares, i.e. one threshold for every map:

| brightness | paved vs beds/bare | paved vs turf | paved vs both |
|---|---|---|---|
| raw (flights record 8-bit ~160 or 16-bit ~50,000 for grass) | 0.60 | 0.71 | 0.70 |
| over the box's 75th percentile (H11) | 0.77 | 0.84 | 0.84 |
| **over this map's lawn** | 0.77 | **0.86** | 0.86 |
| roof = 0, lawn = 1 | 0.76 | 0.80 | 0.80 |

Roofs as a second calibration point make it WORSE: roof brightness swings
with the roofing (on 6 of 23 squares the roofs came back as bright as the
lawn or brighter). Not used.

**Fitted on 12 squares, tested on the other 11** (logistic):

| model | paved vs both | paved vs beds/bare |
|---|---|---|
| brightness over the lawn alone | 0.890 | 0.802 |
| + ground scatter, single-return share, return density | **0.896** | **0.840** |

The second is shipped (lib/impervious.js PAVED_MODEL): every non-lawn,
non-roof cell with ground returns and under half canopy gets P(paved);
cells mostly under trees are left unjudged. On one Fairfax square, by
land-use class, median P(paved): other impervious 0.95, roads 0.93,
canopy over turf 0.09, forest 0.07, pervious 0.13.

What it feeds: the lot's cover (lawn, roofs, likely paving, other ground),
and runoff weighted by what each surface sheds (textbook runoff
coefficients: roof 0.9, paving 0.85, other ground 0.3, lawn 0.15), roof
water let off at each roof's lowest edge because the downspouts are not in
the lidar. The weights and the downspout guess are NOT measured.

### H13. Roofs: the water map's finder, the shade map's, and both (water session, 2026-10-17)

The shade map's building classifier (public/shade/ seasonalCanopy with
classify: true, on buildCanopy's model; copied unchanged into
water/lib/shade/ on the features session's advice, 2026-10-17 11:12 PM
EDT) against the water map's own (lib/surface.js), on H12's 23 squares and
answer key ("Structures"; canopy over impervious left out). Cells; pooled;
exact | within 1 m. `SQUARES=24 node water/tools/impervious.mjs`, run
2026-10-17 about 12:30 AM EDT:

| finder | found | precise | IoU |
|---|---|---|---|
| water map (surface.js) | 85% \| 96% | 80% \| 87% | 0.71 |
| shade: H38 flat-roof rule alone | 46% \| 84% | 89% \| 92% | 0.44 |
| shade: + solid at the grass (pitched roofs) + eaves | 87% \| 96% | 73% \| 82% | 0.66 |
| shade: + tree-vs-roof patch test (as shipped) | 83% \| 91% | 85% \| 94% | 0.72 |
| **either says roof (adopted)** | **91% \| 98%** | 77% \| 86% | 0.72 |
| both say roof | 77% \| 89% | 90% \| 96% | 0.71 |
| water map less the shade map's evergreens | 84% \| 95% | 82% \| 89% | 0.71 |

By flight, IoU water / shade: VA_Sandy_2014 0.58 / **0.70** (the water
map calls evergreens roofs there); PA_Dauphin_2016 **0.72** / 0.60;
VA_UpperMiddleNeck_2018 0.86 / 0.86; PA_Northcentral_2019 0.75 / 0.78;
VA_NorthernVA_2022 **0.75** / 0.59; PA_South_Central_2017 0.59 / 0.62.

The first footprint measurement of the shade map's classifier; sent to
the features session by stage, as it asked. The flat rule alone is
precise but finds under half the roof (pitched roofs are the rest); the
pitched-roof catch finds them and brings in trees; the patch test takes
most of the trees back out.

**Adopted: either says roof** (lib/lowspots.js). Each alone is IoU 0.71-0.72
but they miss different roofs; together they find 98% of roof cells within
1 m. A missed roof is the worse error for the water map (a fake low spot,
a hole in the walls); the cost is that about 1 roof cell in 7 within 1 m
is a tree or eave edge.

Over the locked corpus with the union (workflow task corpus, run
38998726182, 2026-10-17 11:29 PM EDT): spots touching traced lawns 129
(was 133): 42 hollow, 29 trees, 29 ditch, 16 paved, 12 deep, 1 water;
**lawns with a lawn hollow still 25 of 98**. Traced lawns rarely overlap
roofs, so better roofs change little ON the lawn; the roof-made false
hollows of H10's photo check were off any traced lawn. Beside the house:
ground falls toward it on a median 10% of the outline (was 8%), 13 lots a
quarter or more (was 10).

### H14. One ground and one frame with the shade map (water session, 2026-10-17)

Owner, 2026-10-17: "copy the shade map's way of building the ground ...
Make sure your system is the exact same as the shade map (if the shade map
has to change to accommodate you, tell it that)."

The two grounds, on 6 squares of 160 m (Kent 2016 x3, Ottawa 2016,
Northern VA 2022, PA Northcentral 2019), open ground with roofs left out:
the shade map's (buildCanopy: the LOWEST class-2 return per 1 m column,
filled outward) against the water map's (surface.js: Gaussian-weighted
MEAN of the class-2 returns within 2 m, sigma 0.8 m, with an error bar):

| | shade map's | water map's |
|---|---|---|
| height (shade minus water) | median -1.3 to -3.1 cm (10th-90th -9.5 to +2.6) | -- |
| cell-to-cell roughness (median \|z - mean of 8 neighbours\|) | 1.5-2.6 cm | 0.4-0.9 cm |
| low spots over 3 cm per square | 8-67 | 5-34 |

The lowest of a few noisy returns sits low and rough; on it the low-spot
map finds 1.5-3x the spots, the extra ones noise. So the water map keeps
its ground, and asked the features session (2026-10-17 5:15 PM EDT) to
take the water map's ground into a shared public/shade/ground.js that both
maps use -- for light, a 2 cm smoother ground should change nothing
against GRASS_M 0.5 m, but that is for its own readings checks to say.

**Done, 2026-10-17 (features session, commits up to de5b4c7):** the
shade map took the water map's ground into public/shade/ground.js and made
it its default after its own check (its Finding 26: 3,133 of 3,913 field
readings scored the same with the smooth ground as with the lowest
return). The water map copied ground.js (and the canopy.js that uses it)
back unchanged into lib/shade/; lib/surface.js's groundSurface and inpaint
now hand over to it. Checked: the water map's outputs on a Fairfax test lot
came out identical, number for number, before and after.

When a map carries the shade map's part, the water map takes the cloud,
box and shift the shade map kept there (tools.shade.data.lidar), so a cell
index means the same piece of ground in both parts.

The frame IS now the shade map's: the cloud is moved by the datum
correction BEFORE it is gridded (lib/lowspots.js; as the shade map's
cellOf shift), so a cell is the same ground in both maps' grids. Asked the
features session for its exact box rule for a saved map, so cell indices
match too.

---

### H15. The owner's barometer against the lidar ground (water session, 2026-10-17)

Owner, 2026-10-17: the phone rode the fertilizer spreader with the
barometer on; subtract the hopper height and compare with the lidar.
Read through the shade map's field-reading tables (shade_baro, shade_fixes,
shade_orient, shade_cuts; the features session's instructions), visit by
visit, by water/tools/baro.mjs (workflow "W. Water tool", task baro). Only
spreader visits count (median moving speed 2 m/s or more; the phone was
carried on the slower ones). Fit per visit: barometer height minus 1.27 m
= lidar ground + an offset + a straight-line weather drift, at the best
barometer lag (searched to 15 s).

Recordings re-uploaded by 6:39 PM EDT: 17 (13 after uploads replace what
they cover), 5 with the barometer, 7 visits; 4 compared (1 carried, 1 with
no usable barometer seconds, 1 over 400 m long).

| visit | lidar relief | residual | shape r | bumps r (20 s) | GPS error worth | flat ground (<3%), smoothed 5 s |
|---|---|---|---|---|---|---|
| #2 | 444 cm | 73 cm | 0.91 | 0.36 | 33 cm | 50 cm (46 s) |
| #4 | 173 cm | 27 cm | 0.89 | 0.63 | 16 cm | 24 cm (158 s) |
| #6 | 261 cm | 24 cm | 0.97 | 0.80 | 24 cm | 19 cm (52 s) |
| #7 | 84 cm | 35 cm | 0.69 | 0.48 | 15 cm | 40 cm (153 s) |

- **The yard's overall shape agrees**: correlation 0.89-0.97 on three of
  four passes. On the flattest yard (84 cm of relief) it is 0.69.
- **The leftover is 24-73 cm, and most of it is the barometer's, not the
  GPS's.** The GPS (3.8-4.6 m median) is worth 15-33 cm on these slopes,
  but where the ground is nearly flat, and a wrong fix costs almost nothing,
  the barometer still disagrees by 19-50 cm after 5 s smoothing. The
  barometer's lag is 0-1 s, so it is not that.
- **Weather drift is large and uneven**: 6-48 cm a minute. A straight line
  over 8-25 minutes cannot follow it; a wigglier fit would start to eat the
  ground's own shape, so it was not tried.
- **So the barometer cannot check the low-spot map.** A lawn hollow is
  3-25 cm deep; the barometer's own error on flat ground is about the
  same size or bigger. It confirms the lidar's slope across a yard, which
  was never in doubt. The field check stays THE BAR's: wet spots after a
  real rain.

Four visits from one batch of re-uploads; more uploads can be read by the
same task without changes, and would firm up the numbers but would not
close a gap this wide.

---

### H16. The watering plan: what it rests on, and its first runs (water session, 2026-10-18)

The owner's vision (water/VISION.md, verbatim, 2026-10-18): how much AND how
often to water each area of a lawn, from slope, soil drainage, rain and ET
(Kc 0.8). Built in lib/soil.js, et.js, weather.js, balance.js, gutters.js,
zones.js, plan.js; every parameter's source is in water/PARAMS-SOURCES.md.

Checked, not just built:
- **ET0** matches FAO-56's own worked example (Brussels, 6 July: 3.88 against
  3.9 mm/day) and Ra example 8 (32.2 MJ/m2).
- **The balance conserves water**: on a made-up lot with a roof, rain = use +
  drained + run off the grid + held, to 0.1% (test/plan.test.js).
- **Sand vs silt loam** on one made-up lawn: two zones, the sand watered more
  often and less each time.
- **A zone watered on the morning its use would cross the readily available
  water** never stresses; first written as "the day after", it logged one
  dry day per cycle -- 12% of the season on a lot that was never dry (fixed).

First runs on corpus maps (stand-in lawn: open ground within 20 m of the map's
point; numbers only; FAO p 0.4, 6 in root zone), typical July (median of ten):
| map | soil | per watering (readily available water) | July |
|---|---|---|---|
| #55 | somewhat poorly / moderately well drained, D | 0.50 in | 5x |
| #60 | urban land - sand, A (two zones) | 0.17 / 0.26 in | 24x / 13x |
| #80 | poorly / somewhat poorly drained, C/D, D (two zones) | 0.40 / 0.52 in | 7x / 4x |
| #3 (Colorado) | somewhat poorly drained, C | 0.38 in | 16x |
Colorado's 16 x 0.38 in is about 1.4 in a week, the usual Front Range
figure. Michigan's 5 x 0.50 in on a silt loam is under KSU's "1/2 in three
times a week" for bluegrass in midsummer, because July rain there nearly
matches the grass's use (110 mm against 112 mm, POWER, ten years). The page
adds the day's own use to each watering, so it shows about 0.05 in more.

Data speed: NASA POWER ten years daily in about 1 s; Soil Data Access
usually under 1 s a query, but once 211 s (now: 20 s timeout, 3 tries).
POWER's newest days lag 3-4 days (sunshine longest); the nearest NWS
station fills them.

Owner's answers, 2026-10-18 (later the same day): root zone **12 in** ("varies
based on species. But let's call it 12 inches for now") -- now used; a
**warm-season** choice (p 0.5, the shade map's warm-season growing season) --
on the page, saved with the map; his own Kc numbers to come. The table above
was run at 6 in. Also changed then: water running over the ground now spreads
to every lower neighbour (Freeman 1991, slope^1.1) instead of one line, so a
downspout's water fans out (test: 10+ cells wetter); and "run-on" is now
measured by volume (cells getting a quarter or more again of their rain).

Open choices with a large effect (as asked, before the answers):
- **The root zone depth.** 6 in (15 cm) was used; practice runs 6-12 in and
  the irrigation industry's controller protocol uses 10 in for tall fescue.
  On sand (#60) a 6 in root zone holds 0.41 in, so the plan waters nearly
  daily in July at 0.17 in; at 10 in it would hold 0.68 in and water about
  every other day at 0.27 in.
- **Loam topsoil's conductivity**: 13.2 mm/h (Rawls 1982/1993) or 3.4 mm/h
  (the Green-Ampt effective value, Rawls 1983); the slower is used, for a
  packed lawn.

---

### H17. Paving: the lidar and the USDA photo together (water session, 2026-10-18)

Owner, 2026-10-18: paving by "whatever is most accurate and fastest", a paid
vision model allowed if it is best. First the free candidates: NAIP, the
USDA's aerial photo with a near-infrared band (lib/naip.js; USGS image
service, no key, open to browsers, one request per lot, about 0.3 m averaged
onto the 1 m grid). Scored like H12 on the Chesapeake 1 m land use: 23
residential squares, fitted on 12, tested on 11, open ground cells only
(roofs apart), each model on the same 162,288 test cells:

| features | right | finds paving | precise | AUC paved vs rest |
|---|---|---|---|---|
| lidar brightness over the lawn | 78.5% | 62% | 87% | 0.891 |
| lidar: + scatter, single returns, density (was in use) | 84.5% | 75% | 89% | 0.898 |
| photo: vegetation index | 83.8% | 81% | 83% | 0.883 |
| photo: + brightness, blueness | 84.8% | 81% | 85% | 0.905 |
| lidar + photo, all eight | 86.6% | 84% | 86% | 0.925 |
| **lidar + photo, all against the lawn (in use)** | **85.2%** | **82%** | **85%** | -- |
| lidar brightness + photo greenness and brightness, against the lawn | 83.9% | 82% | 82% | -- |

So the photo alone is about as good as the lidar alone, and together they
are better than either: 9 more points of the paving found. Against beds and
bare ground the gain is small (0.843 -> 0.854): bare soil and gravel have no
green, like paving, and are not bright like concrete. IN USE: the
against-the-lawn seven (no raw vegetation index), 1.4 points under all
eight, because a photo flown in a dry or late season would read a whole
lawn as paving, and these 23 squares are one region's photos (VA/PA); on a
Michigan test lot with a stand-in "lawn" that included driveway, the raw
index moved the paved share from 14% to 36%. lib/impervious.js
PAVED_MODEL_PHOTO; the lidar-only model stays for when the photo does not
answer. A first 4-square run said the photo was worse (0.84): small samples
mislead here as in the detector's findings.
Still to measure before anything paid: a vision model on Replicate needs the
owner's API token (a GitHub secret) and costs per image; its bar is now
85.2% right / 82% found (86.6% / 84% for the region-fitted eight) on these
same squares.

---

### H18. SAM 3 on Replicate does not beat the free lidar and photo for paving (water session, 2026-10-18)

Owner, 2026-10-18: "whatever is most accurate and fastest", his Replicate
token offered. The paid candidate: SAM 3 (mattsays/sam3-image, the model the
main site asks for "grass"), asked for "pavement", "driveway" and "road" one
at a time (one concept per prompt, as the core found), masks unioned, on the
same NAIP photo at 3 px a metre, scored on the same 23 Chesapeake squares as
H17 (workflow task paving-sam; 66 predictions, none failed, 8 s of GPU in all).
On the test squares' cells it saw (148,647):

| | right | finds paving | precise |
|---|---|---|---|
| SAM 3 alone (half the cell or more in its masks) | 79.5% | 60% | 89% |
| lidar + photo against the lawn (in use), same cells | 84.9% | 81% | 83% |
| lidar + photo + SAM 3 | 84.3% | 77% | 85% |

SAM 3 is precise but misses 40% of the paving, and as a ninth input it made
the fit slightly worse. So the free lidar + photo stays. CAVEAT: the model saw
NAIP (0.3-0.6 m); the main site's Mapbox photos are sharper, and a runner
cannot fetch them (the lawnmap 403) -- SAM 3 on a sharper photo is untested.

---

### H19. IGNF's FLAIR land-cover U-Nets, out of the box, lose to the water map's own finders (water session, 2026-10-19)

Owner, 2026-10-18: any models that take lidar and RGB (NIR if need be) and
segment roofs and concrete/blacktop with no training on our part? The core
session found IGNF's FLAIR (Etalab 2.0; FLAIR-INC_{rgb,rgbi,rgbie}_15cl
_resnet34-unet; trained on French photos at 0.2 m; "e" adds height above
ground) and scored it on its own lots (DETECTOR-FINDINGS H100; message
2026-10-19). Here, the fair test it suggested: water/tools/flair_score.py
(workflow task flair) on the water map's held-out Chesapeake squares (9 of the
H17 test squares had everything), NAIP at 0.2 m, height above ground from the
same lidar, the same open-ground cells as H17 for paving, every judged cell for
roofs (exact | within 1 m):

| | paving: right | finds | precise | roofs: found | precise |
|---|---|---|---|---|---|
| in use: lidar + photo (paving), lidar roof finders, either (roofs) | 84.0% | 82% | 86% | 91% / 97% | 78% / 83% |
| FLAIR rgb | 78.5% | 68% | 86% | 75% / 80% | 82% / 88% |
| FLAIR rgbi (+ NAIP NIR) | 77.6% | 62% | 90% | 52% / 58% | 87% / 94% |
| FLAIR rgbie (+ NIR + lidar height) | 77.7% | 63% | 90% | 72% / 78% | 87% / 94% |

FLAIR is precise but misses a third of the paving and a quarter or more of
the roofs; NAIP's near-infrared makes it call roofs paving (rgb: 15.5% of
roof called paving), likely because US NAIP infrared is not French IRC
photography. Nothing changes in the map. CAVEAT, as in H18: NAIP is softer
than the main site's Mapbox photos (the core's run used ~10 cm Mapbox and got
paving 73-79% found); a runner cannot fetch Mapbox (the lawnmap 403).

---

### H20. Overture's buildings, roads and sidewalks on top (water session, 2026-10-19)

Owner, 2026-10-19: Overture "even shows sidewalks ... let's use that on top of
current system. It doesn't show driveways, so we'll still have to use the
current system to find driveways." lib/overture.js reads the latest release's
PMTiles (transportation and buildings themes; STAC catalog for the release;
range requests, open to browsers, about 1.5 s a lot) with no library; a road
segment becomes a paved band of a typical width for its class (residential
8 m, sidewalk/footway 1.5 m, service 4 m...). Scored on the 23 Chesapeake
squares as H12/H17 (roofs: every judged cell, exact | within 1 m; paving: the
H17 test cells, 162,288):

| roofs | found | precise | IoU |
|---|---|---|---|
| lidar finders, either (was in use) | 91% / 98% | 77% / 86% | 0.71 |
| Overture buildings alone | 89% / 96% | 89% / 96% | 0.79 |
| either, and Overture | 84% / 95% | 94% / 99% | 0.80 |
| either, or Overture | 96% / 99% | 74% / 85% | 0.72 |
| **Overture, or both lidar finders agree (in use)** | **92% / 98%** | **85% / 94%** | **0.79** |

| paving | right | finds | precise |
|---|---|---|---|
| lidar + photo against the lawn (H17) | 85.2% | 82% | 85% |
| Overture road and sidewalk bands alone | 68.9% | 35% | 90% |
| **in use OR an Overture band (in use)** | **85.5%** | **85%** | **83%** |
| in use + the bands as two more inputs | 85.3% | 82% | 85% |

90% of the cells under an Overture band are paved in the land use. The bands
add little on these squares (most of their road was found already); they
matter most under trees, where the laser and photo see least. Overture had 49
driveways round one Michigan test lot, so some driveways come from it too.
Band widths are a first cut, not tuned. Also live since 2026-10-19: a saved
map is drawn on the photo it was saved with (the county photo and the
editor's line-up, or Mapbox; the shade map's traced.js).

---

### H21. The owner's first check on his own lot: rain read high, reference ET reads high (water session, 2026-10-19)

The owner checked the plan on the owner's lot. His sources against the app's typical months (medians of ten):

| | app (before) | owner's sources |
|---|---|---|
| June rain | 3.4 in | 3.0-3.9 in |
| July rain | 3.95 in | 2.7-3.4 in |
| June grass use (ET0 x 0.8) | 4.1 in | Enviroweather 4.0-4.4 in |
| July grass use | 4.4 in | Enviroweather 4.4-4.8 in |

RAIN, FIXED: NASA POWER's rain is a ~50 km grid. PRISM's daily 4 km grid
(built from the gauges; ACIS GridData grid 21, free, open to browsers) gives,
for the same place, ten Junes median 2.80 in and ten Julys 2.94 in (POWER 3.22
and 3.94). Rain now comes from PRISM for the typical years and the recent
weeks (lib/weather.js prismRain); POWER keeps temperature, humidity, wind and
sunshine. Days neither POWER nor the station has yet take PRISM's rain and the
last three days' water use.

ET, OPEN: Enviroweather's "Potential ET" is the REFERENCE (FAO-56 / ASCE
grass) ET, before any grass coefficient (MSU Extension). The app's reference
there: June 5.09 in, July 5.39 in (medians; by year 4.12-5.29 June,
5.07-5.65 July) -- about 15-20% ABOVE Enviroweather's reference, not below it;
the 0.8 grass coefficient made the app's grass use land close to
Enviroweather's reference. Not NASA's sunshine (estimating sunshine from the
temperature range instead moves June by -2%) and not the wind (2 m/s fixed:
-1%). Asked of the owner how the 0.8 should apply to a reference that
matches Enviroweather's. The weather card now shows the reference beside the
grass's use.

Also from his check: the roof count asked about every roof in the analysis
box, 30 m past the property line (21 roofs): now only roofs on the property
(or within 5 m of the lawn), 6 m2 or more. The map zooms (pinch, drag, wheel,
buttons; a drag is never a tap). Paving black, roofs white. Plainer labels. A
soil choice (sand ... heavy clay: Rawls 1982 texture averages, TR-55 group) for
when the owner knows the survey is wrong -- his lot is heavy clay where the
survey says loam; heavy clay takes 0.10-0.20 in an hour (USDA table), so the
plan splits a watering into runs of an hour's worth, an hour apart. The soil
card no longer mentions topsoil unless it was chosen, and says 12 in.

---

### H22. The owner's second check: the soil read wrong in one place, evergreens, a deck, zones that moved (water session, 2026-10-19)

SOIL. Owner: "i don't want to override the tool by putting in my own soil
type ... are we sure that we're reading the info right?" Under the owner's lot
the survey has Filer loam (90%; Capac, Parkhill, Metea, Oshtemo minor): Ap
0-23 cm loam (sand 50, clay 15, Ksat 1 um/s, AWC 0.21), B/E and Bt 23-92 cm
clay loam (clay 28, Ksat 0.55 um/s), C loam to 203 cm. Read right: the water
the roots can use (2.35 in in the top 12 in), group C, well drained. Read
WRONG: how fast it takes water. The survey's own Ksat for the top layer is
3.6 mm/h = 0.14 in/h (slow -- what the owner sees); the plan said 1.25 in/h
because the old rule put a loam on the 50%-sand line in the USDA slope
table's "light sandy loam" row and never looked at the measured Ksat. Now:
the USDA texture triangle, and no more than the survey's measured Ksat of the
top 6 in (lib/soil.js maxSprinklerRate, textureClass). The soil card lists
the layers (loam over clay loam). The soil menu is gone (no override).

ROOFS. His evergreen row read as roof. On his lot the pieces the lidar
alone calls roof that are evergreens have a NAIP vegetation index of 0.27-0.36,
real roofs 0.02-0.13, open ground 0.35. Lidar-only roof cells at 60% or more
of the scene's open-ground green are now dropped (lib/lowspots.js greenVeto;
Overture's buildings stand). Chesapeake squares with the photo (21):

| roofs | found | precise | IoU |
|---|---|---|---|
| Overture, or both lidar finders agree | 92% / 98% | 85% / 94% | 0.79 |
| **that, less what the photo shows green (in use)** | **92% / 98%** | **86% / 96%** | **0.80** |
| either lidar finder (when Overture fails) | 91% / 98% | 77% / 86% | 0.71 |
| either, less what the photo shows green | 85% / 94% | 87% / 96% | 0.75 |

DECK. A 5 ft wooden deck and a hot tub read as blacktop. The flight over
his lot has 2-3 points per square meter, and no flat raised surface stood out
there (a search for flat surfaces 0.4-2.5 m up found only scattered cells).
So the person marks it: an area tool -- deck with gaps (the ground under it,
dried at 0.3 of the open lawn's rate), brick or paver patio (TR-55 gravel
curve numbers), solid surface, roof, lawn, bed -- saved with the map, over
every finder.

ZONES THAT MOVED. "The map loads a bit differently each time... there wasn't
a zone 3 this time." Causes: the plan was shown first in full sun, then again
with shade; a source that failed silently (Overture, the photo, soil,
weather); and k-means zones, where a small change anywhere moved every zone
(a marked deck took one zone from 1,873 to 205 sq ft). Now: each source asked
three times and named on the page when it still fails; the plan shown once,
shade in; zones are fixed bands of days between waterings in the thirstiest
month (2, 3, 4.5, 7, 10), small bands joined to a neighbour, close ones
merged -- the same deck now leaves two zones untouched and takes from the
other two about its own area (test: a 3 x 3 m bed moves at most 20 cells).

Owner, same day: "i do want the tool to be sensitive in the sense that changes
to map inputs do have knock-on effects in the same way that a real lawn is
affected by many different things." They are: the bands change where zone
LINES are drawn, not what each square metre gets. Every cell's need comes from
the daily balance with everything that reaches it. Test (plan.test.js,
"knock-on"): moving a downspout from the east side of a house to the west sends
the roof's water round the north side -- that band of lawn needs > 5 mm less a
July -- and leaves the old east outlet's lawn > 5 mm drier; a corner the water
never reaches changes by < 1 mm. A zone line moves wherever a cell's need
crosses a band edge, knock-ons included; each zone's schedule and its too-wet /
still-dry ground follow its cells' needs even when no line moves. The page has
a "water need, square by square" layer: each lawn square's own watering in the
thirstiest month.

---

### H23. Overture's buildings sit about a metre off the roofs; moved onto the lidar's, a small gain (water session, 2026-10-20)

Source: the core session's H101 (docs/DETECTOR-FINDINGS.md; on 104 lots Overture's buildings are a median
0.87 m from the lidar's roofs, one shift per lot, in a direction that changes lot by lot). lib/overture.js
alignBuildings moves all of a box's outlines by the one shift, at a quarter metre within 4 m, that best
overlaps the roofs both lidar finders agree on, scored only within reach of Overture's buildings; used when
the overlap is at least 0.3 and gains at least 0.02.

- Scored only near Overture's buildings, or the lidar's roofs it does not have (sheds, newer houses) dilute
  every shift alike: on the owner's lot the fit read 0.32 -> 0.34 (not applied) over the whole box and
  0.74 -> 0.77 near its buildings, about 0.7 m (applied). Every lidar reference (water finder, shade
  finder, both, either) gave the same shift there to within a quarter metre.
- 23 Chesapeake squares (workflow W run 39, task impervious): applied on 11 of 20 with Overture, shifts
  0.5 to 2.0 m. Pooled roof IoU: Overture alone 0.79 -> 0.80 (precise within 1 m 96% -> 97%); the
  map's rule (Overture, or both lidar finders) 0.79 -> 0.80; with the green veto 0.81 -> 0.81. Found
  unchanged (89%, 92%, 91-92%).
- Read: a small gain, and nothing lost. The Chesapeake truth is drawn on aerial photos itself, so it may
  share part of the offset the fit removes, and could understate the gain; that is not measured.
  In the plan, the gain is where it matters most: the strip of lawn against the house, which as published
  was partly a roof on one side and missing a roof edge on the other.

### H24. "Too efficient with water": three causes, and the owner's dry-week figure (water session, 2026-10-20)

The owner: the front yard (full sun) needs about 1 in a week in late June and July, over 2 or 3 waterings,
to look good; the plan asked for less, less often. The balance is the owner's equation,
dS = (P + I + CR) - (ETc + R + D), plus water running on from roofs, paving and uphill; CR (capillary rise
from a water table) is the one term it does not have. On the owner's lot, a stand-in lawn (the lot's
open ground; his traced lawn is not readable from here), typical July (rain 3.31 in, grass use 4.32 in):

| | each | July waterings | July total | a week with no rain |
|---|---|---|---|---|
| before: 12 in roots, refill to full, depths as reaching the grass | 1.00 in | 3 (2-4) | 2.93 in | (not shown) |
| 8 in roots, two cycles a day, scheduling multiplier 1.27 | 0.28 in | 11 (7-15) | 3.12 in | about 1.2 in, 4 waterings |

- Root depth 8 in (owner): the soil holds 1.68 in there, the readily available water 0.67 in.
- At most two soak cycles a day (owner), each at most an hour's intake: the survey's top-6-in rate here is
  0.14 in/h, so a day puts down 0.28 in. That, not the root zone, sets the depth and the rhythm on this
  clay. Watering lightly as soon as the soil had dried by a cycle's worth was tried and kept the root zone
  full, so the rain ran off: 5.67 in in July, 1.3 in a week. Kept: wait for the readily available water,
  then put back what a day allows -- the root zone keeps its room for rain.
- The Irrigation Association's scheduling multiplier 1 / (0.4 + 0.6 DU), DU 0.65 (a typical home spray
  system): 1.27. Before, depths were what reaches the grass.
- The dry-week figure is the one comparable to the owner's 1 in: 1.2 in. The reference ET reads 15-20%
  above Enviroweather's (H21, deferred by the owner); with that, about 1.0 in. The 4 waterings against his
  2-3 come from the 0.14 in/h intake and the one-hour cycle, an assumption a soak test would check.

### H25. The sprinkler catalogue: makers' charts, checked against their own printed rates (water session, 2026-10-20)

lib/heads/*.json, transcribed by five research agents from the makers' performance charts (schema and
rules: lib/heads/SCHEMA.md; each family names its source; each file's "notes" lists its doubts).
lib/heads.js reads them: a head's flow and throw at the pressure reaching it (linear between the chart's
rows, held at its ends), for its arc; a zone's flow and rate; pipes; GPS.

- Rain Bird sprays (55 nozzles: MPR, VAN, HE-VAN, U, R-VAN, strips), Rain Bird rotors (78), Hunter rotors
  (77), Hunter sprays and MP Rotator (57), Toro and K-Rain (305): 572 nozzles on 152 bodies. Orbit
  publishes no flow chart that could be found (its site gives radius only), so its Voyager II is not
  offered until one is.
- Adjustable nozzles whose charts print a row per arc (Toro TVAN and PRN-TA, K-Rain KVF / KV / rotary,
  Rain Bird VAN and R-VAN, Hunter Pro Adjustable and MP Rotator) are read at their own arc: a Toro TVAN8 at
  a quarter puts out 0.71 gpm at 30 psi, where its full circle scaled down would say 0.38.
- Checked: the tool's rate for a Rain Bird 5000 3.0 nozzle at 45 psi, half circle, 0.39 in/h, and a Hunter
  PGP Ultra blue 3.0 at 45 psi, 0.40 in/h, are the charts' own printed rates (0.39, 0.40).
- Small VAN nozzles (4, 6, 8, 10) do not put out flow in proportion to the arc (a 4-VAN at 90 degrees puts
  out more per degree than at 330): their per-arc tables are read, between the printed arcs.
- Rain Bird's 5000 PRS chart is printed by the pressure coming in, so a PRS body's regulation is not
  applied on top of it (pressureIs: inlet).
- Hunter's original Hunter-hosted PDFs answered 403 to the agent; its numbers are Hunter's own documents
  as distributors host them, cross-checked against a second Hunter edition.
- The pressure at a zone's heads is an estimate: what comes in, less 8 psi for the backflow preventer
  and valve, and friction in an assumed 50 ft of supply line and 50 ft of zone line (Hazen-Williams).
  GPS placing averages each head's fixes after a calibration on a known spot; not yet measured in the
  field.

### H26. The pressure at every head: how it is worked out, and what is measured vs estimated (water session, 2026-10-20)

The owner asked for the pressure at each head from a likely layout of the lines, their sizes, the ground's
rise and fall, the real flows and the pressure at the backflow preventer, with scale as an option.
lib/hydraulics.js, from three research files in lib/hydraulics/ (devices.json, pipes.json, PRACTICE.md):

- Devices (HARD, the makers' own charts): 74 backflow preventers, valves and meters, 573 points. A typical
  1 in PVB loses 2.7 psi at 10 gpm, a typical 1 in valve 3.1 psi (medians of the makers'). Every backflow
  curve was read off a chart image (about +/-0.3 psi; the method checked on Badger's meter curves, within 0.4
  of its printed table); valves and the meter table are printed values.
- Friction (HARD formula, chosen): Darcy-Weisbach at 60 F, not the industry's Hazen-Williams C 150, which reads
  5-25% low in 1/2-1 in plastic pipe (Keller & Bliesner; checked: 3/4 in Class 200 at 4 gpm, 1.02 psi per 100
  ft as derived in pipes.json; Rain Bird's own 2 in main within 10% of its chart). IDs are the Irrigation
  Association's average-wall IDs.
- Fittings: each lateral tee counted (Spears' PVC equivalents, published; poly's barbed inserts from the ASTM
  D2609 minimum bore, DERIVED and an upper bound); the supply and street lines take Rain Bird's and Hunter's
  10%. Swing joints: Hunter's SJ curve for sprays (it agrees with designers' 1-2 psi; Rain Bird's SA figure is
  a third of it -- the unpublished barb bores decide), Rain Bird TSJ for rotors.
- Heads: the charts are at the base of the head (Toro states it; Rain Bird's 5000 graph agrees), so no body
  loss. Past a chart, flow as pressure^0.52 (sprays) or ^0.53 (rotors), fitted on this catalogue's charts.
  Regulated bodies: Rain Bird 1800 PRS holds its setting from 5 psi above it, below that loses 5 (its spec:
  at most 6); Hunter PRB rotors need 15.
- Layout (SPECULATION, untested against real trenches -- none in hand): a tree from the valve where a head
  joins at the least pipe plus half its distance back along the pipe (Prim-Dijkstra), so the flow splits near
  the valve as Rain Bird and Hunter say and Hunter's WRONG snake is not drawn; under paving costs 2x, through
  a building 4x. Pipe sized by design flow under 5 ft/s from 3/4 in.
- Elevation (HARD): the lidar ground at the PVB (gauge 0.3 m up), the laterals 8 in down, nozzles 4 in up.
- Scale: nothing published gives a number for scale in PVC, PE, PEX or copper, so they stay smooth; old
  galvanized roughens at Kamerstein's rates by water type (measured on mains; ESTIMATE for a home line). The
  water questions otherwise give care, not numbers: staining where heads reach paving or walls, iron bacteria,
  lime on nozzles.
- Checked in the browser on a test lot: 60 psi static -> 53.8 psi at Zone 1's farthest head on flat ground
  (meter 0.3, street line 0.5, PVB 2.7, supply 0.1, valve 1.7, laterals 0.2, swing joint 0.7), 57.0 with the
  lidar's 3.2 psi of fall to it.
- Not yet: valve-box depth and riser losses; the IA's 10% and others' 20% spread rules both shown; a field
  check with a gauge on a head (a pitot on a nozzle) is the bar this has not met.

### H27. Gauge readings, the head picker, arcs and coverage (water session, 2026-10-20)

- GAUGE READINGS: a reading at a head replaces the estimate there, worked back to the head's inlet (a pitot
  reads the nozzle, after any regulator: under its setting the inlet is the reading plus what the regulator
  needs; a riser gauge reads the lateral with that head shut: the inlet is that less its swing joint), and the
  zone's other heads move by the zone's average miss. Each reading is kept with the model's own prediction
  in the water Worker's D1 "lawn-water" (made by the deploy, 2026-10-20); /admin shows the model's misses.
  No readings yet: the model's accuracy is UNMEASURED.
- HEAD PICKER: four sections (rotary nozzles on a spray body; fixed spray / shrub; gear-driven rotors;
  impact). A rotary nozzle defaults onto the body made for it whose regulator is nearest its design pressure
  (an R-VAN on Rain Bird's 45 psi body, as Rain Bird recommends).
- ARCS (lib/arcs.js): rays every 5 degrees to each head's throw at its own pressure; an adjustable nozzle
  takes the widest run of lawn that spares buildings and paving, a fixed pattern is turned to the most lawn,
  the throw is shortened (not under 75%) where the arc can't be turned off a hard surface. Choosing between
  a narrower arc and a shorter throw is by lawn area watered (an adjustable head 3 m from a drive takes a
  260 degree arc at full throw rather than a full circle cut to 75%). Tested on a square lawn: corner 90,
  edge 180, middle 360.
- COVERAGE (lib/precip.js): each head's flow laid over its arc and throw by its kind's radial profile;
  conserves each head's gpm to within 4% on a 0.25 m grid (tested). Shown as each zone run to its own
  average depth, summed: dry (under 60%), missed, overlapping (over 150%), with the lawn's lower-quarter DU.
  The radial profiles (lib/hydraulics/profiles.json): MEASURED for gear rotors, low-angle rotors, rotary
  nozzles and high-efficiency sprays (Fresno State CIT's zero-wind tests: Hunter I-20 and PGJ, Rain Bird 5000,
  Toro T5 and PRN; CIT grids of Toro Precision and Rain Bird HE-VAN; Hunter's MP curves), impact from farm
  heads; ASSUMED for conventional sprays (no profile found: a wedge with a dry ring about 2 ft round the head,
  from a Rain Bird patent). Near-head spikes (one catch can) clamped at 3x the mean. Check: rotors at
  head-to-head spacing, zero wind, DU 73% -- inside the research's own simulated 69-90% and the makers' claims;
  real audits run about 50% (Mecham 2004). Not modelled: the profile's shift with pressure (measured: water
  moves inward as pressure rises; a doughnut forms at 25-30 psi on rotors), wind, ragged arc edges.

### H28. No per-map lining up: the water map shows a finished map as it was saved (water session, 2026-10-20)

Owner, 2026-10-20: "the water map will only ever receive finished maps via the unified save, so you won't
need to do any lining up. So don't apply any shifts." A per-map photo-onto-lidar move (ground matcher, then
roof fit, then the core's lots) was built, shipped and taken out the same day (commits cee6feb and its
revert). The water map draws the saved map's photo and trace as saved, and reads the lidar in the frame the
shade map and the detector share (the datum move, S35; the shade map's own kept shift when it has one).
The core session reached the same place independently: with the datum move the lidar's GROUND sits within
0.1-0.5 m of the photo on every lot its ground matcher measures, and its 1-3 m roof-fit offsets are roof
lean (docs/DETECTOR-FINDINGS.md H107, S46). What the water session measured on the way, kept for the record
(moves of the photo onto the RAW lidar, metres, before the datum move):
  Fargo C20 (Mapbox)       ground matcher E +1.18 N -0.62; driveway edges by hand E +0.7..+1.1; roof fit E +3.00 N -1.00
  the owner's lot (Mapbox) ground matcher E +0.43 N -1.01; road and driveway edges by hand E +0.65 N -1.05; roof fit unsure
The datum move alone, as a move of the photo, is E +1.16 N -0.80 at Fargo (flight 2022) and E +0.77 N -0.94
on the owner's lot (2016): within about 0.35 m of the ground numbers above, which is why the ground sits on
the photo after it.

### H29. The head picker asks only what can be seen; adjustable arcs are fitted together (water session, 2026-10-21)

Owner: "most homeowners only know what they can learn by looking at the actual head while it's installed"; "the
spray body only matters here in terms of A. how high it pops up. B. if it's pressure regulated"; "for heads with
an adjustable arc, let's automatically try to fit the correct arc for best head to head coverage and max coverage
of the lawn ... tap the head to adjust the arc, so there's not overlapping drag handles".

- PICKER. Spray and rotary nozzles: what's on top when it runs; the nozzle's brand; the nozzle by the name printed
  on it; how high it pops up (2, 3, 4, 6, 12 in, or a shrub riser); whether the body says PRS/PR/P30/P40/P45 (no
  or can't tell, 30, 40, 45 psi). One generic spray body per height and setting (lib/heads.js sprayBodyId) takes
  every swappable spray and rotary nozzle: a check valve, side inlet, stainless stem or the maker change nothing
  the model computes. Rotors and impacts: the series on the cap (named by hand, lib/heads.js seriesOf: "PGP Ultra
  or I-20", "5000 series"...), a regulator if that series has one, the nozzle's number, the pop-up height. The
  arc is no longer asked. The pop-up height now sets the nozzle's height in the pressure model (was 4 in for all).
  Older saves keep their exact bodies.
- ARCS (lib/arcs.js fitArcs). The lawn round the heads in half-metre cells; a cell is worth, by how many heads
  reach it, 1 for the first, 0.5 the second (head to head), 0.3 a third, 0.1 more; -2 a head on a building or
  paving; -0.4 on other ground. Each adjustable head takes the arc (within its nozzle's range) AND the throw (full
  down to 75%, the radius screw) that add the most given every other head; fixed patterns are only turned; three
  rounds. On a 12 x 9 m test lawn with heads at the corners and mid-sides: every corner 90 deg and every side
  180 deg, facing in; the sides next to a house throw 85% rather than narrow (water/test/heads.test.js). On the
  owner's real map (30 R-VAN24 heads, read with the saved-maps key, nothing written back): fitted in the page in
  well under a second; arcs 130-270 deg, half of them at the nozzle's 270 max. Not yet checked against what the
  owner's heads are actually set to.
- EDITING. In the arcs step, tapping a head selects it; only that head shows handles: a white dot on each edge
  of its arc (one for a strip, which it turns) and a yellow square at the end of its throw. Dragging an edge
  moves that edge alone, within the nozzle's range; a fixed pattern turns. The head is then "set by you" and
  the others fit round it.

### H30. Placing on a grid, arcs last, the radius screw, valves by series, and pipe laid as installers lay it (water session, 2026-10-21/22)

Owner's notes, 2026-10-21 (snap to grid; arcs only once fitted and last, with the diffuser screw; a check on heads
with a model; adjustment right after the fit; woods and beds may be watered; "do the valve models actually make
a difference"; lines not through houses or under trees, and "big improvements ... research how that is usually
done"). Two research passes (subagents, sources below) and the core session asked about houses, roads and drives
(its answer pending when this was written).

- GRID (lib/heads.js longestEdgeInSight, snapToGrid). Made when the first head goes down, through it, its lines
  along the traced lawn's longest straight edge (the outline straightened by Douglas-Peucker at 0.3 m) whose
  middle the first head can see. Snap is a checkbox in placing and checking, every 0.5-10 ft (1 by default);
  taps and drags snap, GPS fixes stay where measured. On the owner's map: four heads at whole 5 ft steps of it.
- ARCS LAST. The steps end on the arcs: they are fitted first ("Fitting every head's arc to your lawn..."), and
  no arc is drawn anywhere before that; then tap-and-drag adjustment, with the coverage map as a toggle in the
  same step. Beds, woods and other ground now cost a sprinkler nothing much (-0.05 a head, ties only); buildings
  and paving -2. Each head of the same zone a head's water reaches is worth 4 m2 of lawn (head to head), so
  edge heads keep reaching their neighbours: on the 12 x 9 m test lawn, corners 90, sides 180, facing in.
- THE RADIUS SCREW [P = published]. Every maker allows 25% (K-Rain 30%) [P: Rain Bird spray countermat D41550,
  HE-VAN, R-VAN, 5000; Toro TVAN, MPR Plus, PRN, Super 800; Hunter MP]. Flow: rotary nozzles keep matched
  precipitation, gpm ~ R^2 [P: Hunter MP, Rain Bird R-VAN, Toro PRN, K-Rain RN; consistent with the MP2000's own
  pressure table, n 1.86]; rotors and impacts keep their flow, the screw sitting in the stream [P: Toro Super 800
  "this does not reduce the flow"], so the rate rises 1/k^2; sprays throttle at the inlet, gpm ~ R^0.85 (an
  inference from Rain Bird HE-VAN pressure tables, n 0.73-0.97: no maker prints flow at a reduced radius).
  Distribution: a rotor screwed from 42 to 30 ft doubled the rate 10-20 ft out and left the first 10 ft about the
  same [P: Hunter Irrigation Notes LIT-085]; modelled as the full spread at rho k raised by 1/k^2 past 3 m (or a
  third of the throw), volume kept (lib/precip.js screwedProfile). Rotary nozzles cut 25% for 25% closer spacing
  kept DU 0.72 [P: Kumar et al., IA 2014]. No published DU against reduction for sprays or rotors. Flow and
  throw both follow the screw now, in the pressure model too (lib/heads.js headWater THROW_GPM_EXP).
- VALVES. They differ: at 1 in and 10 gpm the makers' charts run from about 1 psi (Hunter PGV angle) to 6 psi
  (Rain Bird PGA), and that reaches every head on the zone. Within a series the globe, angle, barb and jar-top
  bodies are close, so the choice is now brand, series and size (37 entries to 24), each its plain body's chart.
  Pressure-regulating modules (PRS-Dial, Accu-Sync) are not in the device list yet.
- PIPE LAYOUT (lib/layout.js). Published practice [P]: "the most direct route with the fewest turns" (Hunter,
  Residential System Design Guide LIT-226); a trunk with spurs, at most two pipes at a head (Stryker, Irrigation
  Tutorials); the main kept short, sharing trenches (Rain Bird, Landscape Irrigation Design Manual pp. 57-60);
  "keep the trenches out from under the canopy" (Stryker); paving crossed by one sleeve, perpendicular (Michigan
  State spec). No commercial tool was found that auto-routes residential laterals. Built: a 0.5 m grid along the
  lawn's long edge; buildings impassable, canopy x6, paving 25 a cell and no turning on it, a band 0.5-1 m inside
  the lawn's edge 0.7; a search over (cell, heading) with 3 cells a turn; the main first, then each zone as a tree
  from its valve (a spine to its farthest head, then each head from the nearest point of the tree, reached
  anywhere within 0.9 m: its swing pipe); a cell another line runs along costs 0.3 of itself (one trench),
  crossing one 15; zones farthest first, then each again with the others in place. The costs are the research's
  guesses (its own words), to tune. On a 30 x 20 m test lot with a house, a tree and a drive: no run through the
  house or under the tree, every run square, a trunk along the lawn's edges with short stubs (water/test/
  layout.test.js). Not yet: feeding a zone from its middle (Rain Bird's split-length rule), tree trunk keep-out
  discs (no trunk sizes), a measured comparison with a real system's pipe.

### H31. Houses, drives and roads for the arcs: the core session's advice, applied (water session, 2026-10-22)

Asked on the owner's word ("minimizing contact with houses, roads, and driveways ... Ask core session for
advice"); the core's answer, 2026-10-21, with its measurements (docs/DETECTOR-FINDINGS.md H103, H104, H107, H108,
H111). What it advised, and what the water map does with it:
- WALLS: the lidar's footprint, not the photo's roof, which leans 1.5-3 m on Mapbox lots in some towns (Fargo
  1.75 m W, Kentucky 3 m, Louisiana 3-4 m; H107, H111). The water map's walls are the lidar roof finders with
  Overture's buildings aligned onto them (H20, H23); the core reports the owner scrapped Overture shapes for the
  lawn map (H105). NOT CHANGED YET: whether to drop Overture from the water map's walls is the owner's call.
- DRIVES AND WALKS: the photo's edge where visible, the lidar's ground brightness where not; within ~0.5 m of the
  photo on most lots (H108 median 0.50 m, 81 lots), a tail of 2-3 m on a few (H111, C71). Overture lines are
  centrelines only, never widths. ROADS: outside the parcel line, then ground brightness.
- MARGINS: 0.5 m off a lidar-derived edge; 1 m where sources disagree by more than a metre.
- SCORING, applied (lib/arcs.js): a wall -3, paving on the lot -2, paving outside the property line (the road)
  -1.5 a head; lawn within a metre of a wall or paving pays a quarter of that, a soft band instead of a flip;
  the throw a spread: a hard surface out to 1.15x the throw costs 0.3 of itself, so arcs that run beside a drive
  beat arcs that point at it. On the 12 x 9 m test lawn the side heads now throw 80% (was 85%) off the house.
- Nothing over HTTP marks drive, walk, road or house per pixel today; the core offered to add a roof/void mask
  to the live server's answer if the owner wants it.

### H32. Roofs by the core's lidar rule; zones fed from their middle; trunks from the crowns (water session, 2026-10-22)

Owner, 2026-10-22: "can't you use the same setup as the core session for finding roofs? Yes I want to drop overture
buildings"; "If fed from middle is the advice, then yes let's do that"; "can we find trunks with lidar?"

- ROOFS (lib/roofs.js coreRoofs). The detector's training rule (tools/lidar_frame.py masks_from): no ground return,
  3+ returns, the top 2.5 m+ over the ground, every return within 1.5 m, on 2 m cells; then fitted to the water
  map's 1 m grid (trimmed where a 1 m cell's own top is under 2 m and the ground was hit; grown into neighbours the
  laser never got through that are 2.5 m+ up; one-cell holes filled). Overture's buildings are no longer used;
  its road and sidewalk lines still are, for paving. Scored on the 23 Chesapeake squares (cells found exactly |
  within 1 m; correct exactly | within 1 m; IoU): the core's rule 73% | 91%, 93% | 97%, 0.69; with the photo's
  green veto 66% | 86%, 95% | 98%, 0.64; the rule before (Overture moved onto the lidar's roofs, or both lidar
  finders agree) 92% | 98%, 86% | 95%, 0.80. The core's rule is the most PRECISE roof finder here but misses
  about a quarter of the roof cells (it sits inside the roof, as the core found: H111). Lidar-only ways to
  win the edge back, same squares: its 1 m growth widened (4 rounds, one stray ground hit) 0.71; or both lidar
  finders agree 0.74; or the shade map's finder 0.74 (86% | 96% found, 84% | 93% correct); or either 0.72. IN USE:
  the core's rule, or the shade map's finder where the photo is not green (the core's own cells stand: a pulse
  that never reached the ground is no evergreen's) -- 83% | 95% found, 87% | 95% correct, IoU 0.74 on the 19
  squares where the photo answered. Dropping Overture's buildings costs 0.06 IoU on these squares (0.80 to
  0.74), mostly roof edges; the owner chose it, the core having found Overture's shapes plain wrong in places
  (DETECTOR-FINDINGS H105).
- PIPE FED FROM THE MIDDLE (lib/layout.js zoneTree). Rain Bird: "the valve serving a group of sprinklers should be
  at the center of the group to balance the flow and size of lateral pipe" (Landscape Irrigation Design Manual
  pp. 57-60). The valve box is where it is, so each zone's heads are joined first, as one tree grown from the head
  nearest their middle; then the valve's line, a run of its own (the heads' pipe costs it 20 cells to cross, so it
  cannot slip along it), joins where the cost to get there plus the farthest head's run from that point is least.
  On the 30 x 20 m test lot (11 heads round a house) the valve's line now joins the middle of the west run and
  splits both ways (it had joined at the end of the south run), for 272 ft of pipe against 264.
- TRUNKS (lib/roofs.js treeTrunks). Airborne lidar at 2-10 returns a square metre hits few trunks and nothing of
  their thickness; it finds each crown's top well, and an open-grown tree's top stands over its trunk. Trunks are
  placed at crown tops (the shade map's crown method: local maxima of a pit-free 1 m canopy height model, 4 m and
  taller, a search radius growing with height, crowns flooded downhill); pipe never crosses a disc of 40% of the
  crown's radius, at least 1 m (the layout research's stand-in for the arborists' foot-per-inch-of-trunk rule,
  21 NCAC 23 .0406, when the trunk's size is unknown), and canopy beyond costs x6 as before. Checked against the
  core's hand-traced crowns (data/labelled-crowns.csv, single crowns of 8-150 m2: 80 on 29 maps): a lidar
  treetop inside the traced crown for 42 (53%); 48 (60%) counting trees from 2.5 m; within 2 m of the traced
  crown's centre for 23; median distance 3.8 m. Evergreens 2.6 m, broadleaf 3.9 m. Not a measure of trunks
  themselves (a crown traced on a photo, years from the flight, leaning, against a lidar crown top): of the
  water map's trunk positions only that they sit in the right crown about half to three-fifths of the time.

### H33. Trees dropped; straight runs; how heads join the pipe; the pressure measured at the heads (water session, 2026-10-22)

Owner, 2026-10-22: "Scratch the tree rules completely, and stop showing trunks on the map"; on the pipe looking
gridded, "let's not do that unless the grid is genuinely the best practice way"; "Are you accounting for heads being
connected ... with a short .5 inch swing pipe... Except zone 5, which are on saddles"; and two more ways to get the
pressure at the heads, "skip as much other info as possible (especially stuff that's buried or in valve boxes)".

- TREES: no canopy cost, no trunk discs, no trunks drawn; lib/roofs.js treeTrunks removed. H32's crown-top
  measurement stands as a record (53% of hand-traced crowns had a lidar top inside them).
- STRAIGHT RUNS: the pipe had come out square for two reasons, neither the practice: the router's grid steps only
  square, and its grid was turned to the PLACING grid's angle when one was set. Now the router's own lines follow
  the lawn's longest straight edge (never the placing grid), and every corner is taken out where the straight line
  between the points either side costs no more to trench (never through a house, across paving no more than
  before): "the most direct route with the fewest turns" (Hunter). Runs along the lawn's edge stay there where that
  band is cheaper (installers run laterals there); across open lawn they go straight.
- HOW HEADS JOIN THE PIPE, per zone: flexible 1/2 in swing pipe (Hunter's SJ curve: 1.7 psi at 2 gpm), rigid
  swing joints (Rain Bird TSJ), or saddles -- a clamp-on tee with the head on a short nipple, its loss an ESTIMATE
  (a tee branch, K 1.8 from Crane TP-410, at a 1/2 in schedule 80 bore: 0.09 psi at 2 gpm; no maker publishes
  one), standing in for the lateral's tee too. Not knowing keeps the old default (sprays swing pipe, rotors rigid).
- MEASURED PRESSURE (lib/measured.js). A step after the heads asks how to find the pressure: worked out from the
  pipes and water supply (as before), a gauge reading, or how far a head throws. The two measured ways skip the
  backflow preventer, valve box, water supply, pipes and water quality (8 steps instead of 12). One reading a
  zone: a pitot tube (the nozzle's pressure; on a regulated body under its setting, the inlet is that plus what
  the regulator needs, at its setting only "at least") or a gauge in place of the nozzle (the inlet); or a throw,
  by tape or by two GPS fixes (at the head, then where its water stops: their drift largely cancels), read back
  through the nozzle's chart to the inlet pressure that throws that far (flagged "at least" where the chart stops
  gaining throw: the R-VAN24 reaches 24 ft at 50 psi and holds it to 55). Every other head of the zone gets the
  readings' pressure moved by the lidar's height between them (0.433 psi a foot), weighted to the nearest; a zone
  with no reading borrows the others', flagged. What this leaves out is friction along the zone (a few psi end
  to end), so a head midway along is the one to measure ("pick a head" chooses the one nearest the zone's middle).
  On the owner's map, four zones read by throw (19-22 ft) gave 30-41 psi at their heads; one zone borrowed.

### H34. Rust and scale in poly pipe: looked for again, still no number to use (water session, 2026-10-22)

The owner asked for a second look at friction from rust and mineral scale in poly (H26 left PE, PVC, PEX and
copper smooth). What was found, by kind of build-up:

- Rust: none. Polyethylene and PVC do not corrode. Rain Bird's and the Irrigation Association's charts give PE
  C 140 (PVC 150) with no ageing allowance (lib/hydraulics/pipes.json).
- Old plastic, measured: the one field test found is an 8 in PVC main in service 46 years, C 164 at 3.9 ft/s
  (Uni-Bell 2022, "Testing Confirms PVC Pipe Hydraulic Coefficients" -- the PVC trade group's own test). A
  calibrated city network model put PVC over 20 years old at C 130-140 (Water 2019, 11, 2378; fitted, not
  measured; it would mean 14-30% more friction loss than C 150). Nothing found for poly roll pipe, and nothing
  for any pipe as small as a lawn's.
- Slime (biofilm), measured in polyethylene: Cowle, Babatunde & Bockelmann-Evans (2017, J. Hydraulic
  Research 55(2), accepted manuscript read) grew it in a 100 mm HDPE pipe for 20 days. Friction rose within
  25 h, settled after 180 h at a friction factor of 0.026-0.034, and the slower the water the rougher the
  film; at the same pressure drop that is 15-22% less flow (their figure). Their water was synthetic sewage,
  far richer than chlorinated tap water, so it is an upper bound, not a lawn line's value.
- Iron from well water, measured in polyethylene: Gong, Erkelens, Lambert & Forward (2019, J. Water Resour.
  Plann. Manage. 145(9)) followed HDPE pipelines carrying iron-bacteria ground water in South Australia. Head
  loss rose steadily, faster in smaller pipes and at higher speeds; the deposit (iron oxide strands from
  Mariprofundus) narrows the bore as well as roughening it (about 2 mm off the diameter for each 1 mm of
  roughness). The paper is paywalled and its rates were not readable, so no number is taken from it.
- Lime scale: hard water drops it where it becomes supersaturated -- warmed, losing CO2, or evaporating. The
  scaling study found on HDPE (AQUA 2021, 70(8), 1204) had to heat the water to 30-50 C and degas it to get
  scale. Cold mains water in a buried line is not that; nozzles, screens and the wetted ground are (H26).

So the model is unchanged: poly stays smooth; iron-bearing well water stays a flag. On a lawn's pipe the
largest of these would be a slow, unmeasured loss. The pressure measured at the heads (H33) already includes
whatever the pipes have become, which makes it the better answer for an old system.

### H35. Smoother arcs, measured pressure shown by zone, what to change, when to water, one map view at a time (water session, 2026-10-23)

The owner's notes of 2026-10-23, all built and checked in a browser on the owner's real map (the readings typed
there were test values on a local copy; nothing was saved to the real map):

- ARC DRAG: it re-solved the whole system, pipe layout included, on every finger move, and redrew on every
  pointer event; the edge not being dragged was rebuilt from rounded numbers each move, so it crept. Now the
  pressures hold still during a drag (a head's own flow at its arc is still recomputed, so the fan follows), the
  layout is kept until a head, a valve box or the backflow preventer moves, the canvas redraws once a frame, and
  the edge follows the finger's unwrapped turn since it took hold. Checked: swept 300 degrees past an R-VAN24's
  270 maximum it stays at 270; swept back past its 45 minimum it stops at 45; the other edge stays put (to half a
  degree once let go).
- MEASURE STEP: each head keeps its zone's colour, with the zone's number in it; its pressure is a ring outside a
  black line (green in its chart, orange under, purple over); a check beside each measured head and in the table.
  A zone with no reading of its own shows no pressure until the person chooses to go on without one ("Go on with
  the estimate"); then it borrows the others', as before. The pressure step's dots are drawn the same way. Note:
  zones 3, 4 and 5's colours are the ring's green, orange and purple; the black line keeps them apart.
- WHAT COULD BE BETTER (lib/fixes.js, new step after the arcs). The line drawn: a run time can give a zone as a
  whole more or less (zones at different rates, ground slower than the heads: the schedule's), so only what it
  cannot fix is listed, each with its change: pressure over a chart (regulating bodies or a valve module), under
  it (less flow on the zone: rotary nozzles on spray bodies, smaller nozzles, or a split zone), rotors and sprays
  on one valve, a head laying down 1.7x or 1/1.7 its zone-mates' rate (matched precipitation), lawn no head
  reaches or that gets under half (turn or open an arc, a wider nozzle, head-to-head spacing, or heads of its own
  if it is lawn meant to be watered), and a fifth or more of a head's water on the house or paving. Numbered on
  the map; "Show it" marks the heads; a button takes the person to the step that changes it. Uniformity is now
  given over the lawn the heads reach (the owner's map: an unwatered west lawn made the whole-lawn DU 0%).
- WHEN TO WATER (lib/schedule.js, the last step). Each valve's lawn is where its heads put down the most (the
  coverage model on the plan's own grid); the ten-year plan is run again with those as its zones (the analysis
  worker); then per zone: the plan's depth over its multiplier for a typical system (DU 0.65), times the IA
  scheduling multiplier on that zone's own lower-quarter DU (held to 0.4-0.9), in minutes at the zone's own mean
  rate; one run, or cycle and soak (at most two, an hour apart) where the zone waters faster than its slowest tenth
  of ground takes in; how often from the plan's typical-year count, month by month, grouped Spring / Summer / Fall
  / Winter. Also: rain that skips a watering, a dry week in the peak month, the next watering from this week's
  weather, and the part of a zone that still dries out or gets too wet (a run time cannot fix it). On the owner's
  map with test readings: R-VAN24 zones at 0.20-0.28 in/h, 30-37% even (heads 22-36 ft apart throwing 19-21 ft),
  2 runs of 37-51 min, 1-2 days a week in summer; every zone on one day would be about 7.5 hours, so the page says
  to give zones different days and let the other zones' runs be each one's soak. The rates and evenness are the
  coverage model's (S-level for conventional sprays, H27); a catch-cup test would measure them.
- MAP VIEWS: one at a time (watering zones, water need, soil, standing water and runoff, slope, sprinklers), each
  with only its own key and a line saying what it shows; roofs and paving and the photo stay as switches. New:
  the SOIL view (the survey's units on the property, and each described: texture on top, water held in the root
  zone, how fast it takes water in, drainage, runoff group, water table, and what that means for watering) and a
  SLOPE view (rise over about 4 m from the lidar, on the property, in classes from 2% up, with the beside-the-house
  strip). The sprinklers view crashed after a measured route (it drew pipe that was never laid): fixed.

### H36. Open to everyone; a menu of saved maps in place of an address (water session, 2026-10-23)

- The owner: "Make the water map accessible to everyone now". water/tools/prepare.mjs writes ADMIN_ONLY "0"
  (the gate in water/src/index.js stays, for closing it again; /admin stays the admin's). The dashboard's Water
  map card was admin-only in worker/src/unified.js (`admin: true`); asked of the core session, which dropped it
  and deployed (commit cc1525f, deploy 40025746662), with a note on the card at the owner's word: "Highly
  experimental and early in development." (commit 435c0cf).
  The footer links Lawn Mapper's privacy and contact page.
- The owner: "get rid of the address entry and the 'use where I am' and replace it with a drop down menu to load
  other saved maps that have completed lawn and shade maps". lib/maps.js: from GET /api/maps, a map whose
  squareFeet is over 0 and whose shade part is kept (the dashboard's own rules); choosing one reopens the page on
  it, sending any change not yet saved first. With none, the page says to finish them from the dashboard.

### H37. Drains and water from the county's and the nation's maps; they line up as served (water session, 2026-10-24)

The owner: "build it and ask the core session for anything you need ... you'll be attaching them to the unified
saves ... So you're responsible for ensuring alignment". The core session's route (docs/WATER-LAYERS.md, GET
/api/water/layers) is forwarded by the water Worker; lib/layers.js and a "Drains and water" view use it.

- ALIGNMENT (HARD, measured): the expectation was that county servers, queried with outSR 4326 and no datum
  transformation, would serve NAD83 read as WGS84, a metre off the photo like the lidar (lib/datum.js). They do
  not, for Kent County, MI: 28 storm inlets over four subdivisions, each on a zoom-20 Mapbox photo centred on it.
  In the 15 close-ups where a grate could be seen, the inlet AS SERVED sat on it to about 0.2 m. Moved by the
  NAD83 correction (0.83 m W, 0.94 m N), every one was over a metre off. So layers are drawn as served, on the
  photo's ground like the traced lawn, and never moved by the lidar's shift. The analysis grid is already on the
  photo's ground (lowspots.js applies the datum to the points), so spots and layers compare directly. Checked
  on the page: a Kent storm main runs down the street's middle, its manhole in the road, inlets at both curbs.
  Other counties: not checked. The national layers' own accuracy (NWI, FEMA, NHD: tens of feet) dwarfs a metre.
- KEPT WITH THE MAP: the map's own box (at most 1,100 m across); each feature with only the fields the page reads
  (no ids, no coded subtypes, which Kent serves as bare numbers: asked of the core session to resolve);
  coordinates to 6 decimals. Under a budget of what the water part's 64 KB leaves after the person's entries, at
  most 30 KB: past it, the least useful kind's farthest features go first (watershed, districts, easements,
  wetlands ... inlets last). A copy under 30 days old with every source answered is used as it is; otherwise
  asked again on opening (a source still working: again a minute later, twice). A Kent test lot: 3 inlets, 2
  manholes, 6 pipe runs, a district and a watershed, 3.3 KB.
- USED: the view (areas, lines, points; the key lists only the kinds present; a tap shows a feature's fields in
  words); a summary under it (the storm sewer and the nearest inlet to the lawn, a flood hazard zone or wetland on
  or near it, the drain district, an easement across it); and in the low-spot cards, a storm inlet, manhole,
  outfall, culvert, open drain or basin mapped within a spot's radius (+1.5 m, at least 3 m) marks it as built to
  collect water, not a hollow (S2's worry, now answered where the county maps its drains).
- USGS NHD "Waterbody - Large Scale" was failed or pending on every box asked near Grand Rapids; told to the core
  session, which dropped it (the wetlands inventory's open water carries the same ponds; commit 3b03a2d). Also
  at the water session's ask, codes come as names (subtypes, coded-value domains, or the layer's map style):
  the water map keeps a named type, shows it as words, draws a storm "pipe" typed Culvert as a culvert and one
  typed OpenChannel or FloodRoute as an open drain, and asks again for every copy kept before (SAVED_V 2).
- 2026-10-24, the core session: a place's county and city layers are now searched for when someone first looks
  there (docs/WATER-LAYERS.md "Found while people look"), so a first answer may be national only. The page asks
  again 20 s after an answer with no county layer (and after a minute while a source is pending), and keeps a
  copy with no county layer for two days, not thirty.

### H38. A 3D view of the ground (water session, 2026-10-25)

The owner: "the map should have a 2d top down view, and a 3d view that shows the literal slope of the ground".
public/view3d.js (raw WebGL; the shade map's viewer is a Mapbox layer this page does not load): the analysis
grid's ground (the lidar's, already on the photo's ground) as a mesh of at most 250 cells a side, holes (roofs,
water) filled from the ground round them, lit from the south-west so slopes read under the photo. Its texture is
the 2D map as drawn, redrawn whenever it changes, so every view and every step shows in 3D too. Heights are
stretched 1-10x (3 by default), labelled with the ground's own rise across the map. One finger turns and tilts,
two pinch and move, the wheel zooms; it is for looking (taps edit in the top-down view). Checked in a browser on
the owner's map: the photo, property line and traced lawn sit on the ground; the map's area rises about 25 ft.

### H39. How fast the recent rains fell (water session, 2026-10-25)

The owner: "we should try to find out the rate of rainfall, at least for short term 'past week' type looks".

- SOURCE: the Iowa Environmental Mesonet's reanalysis (IEMRE), hourly at a point, free, open to browsers
  (mesonet.agron.iastate.edu/iemre/hourly/{date}/{lat}/{lon}/json). Its hourly rain is the NWS Stage IV radar
  analysis, gauge bias-corrected, adjusted to PRISM (its own page; ERA5-Land before 1997). It also carries soil
  temperature at about 4 in (ECMWF/ERA5-Land): for the soil-cooling item (TODO 6).
- WHICH 24 HOURS A PRISM DAY IS (HARD, measured on the owner's lot, 14 days with 2.5 mm or more, Aug 27 - Oct 16
  2026): the 24 hours ENDING 12:00 UTC on its date. That window's radar total tracked PRISM's (e.g. 28.7 vs 31.5
  mm, 15.2 vs 17.8, 13.5 vs 15.5, 8.1 vs 9.7; worst 24.6 vs 14.2), the UTC day and the window after did not (35.8
  vs 15.5; 34.3 vs 19.6). Radar and gauges disagree locally by up to a factor of about 1.7 on single days.
- USE: PRISM's daily total is kept; the radar gives its hours (scaled to the total). For the last 12 rainy days
  (2.5 mm or more) of the recent-weeks run ("this week"), the day's runoff on each cell is the larger of the curve
  number's (on the total) and Horton's infiltration excess (each hour's rain over what that ground takes in an
  hour: the rate the cycle-and-soak advice uses, from the survey's intake, the texture and the slope). Water
  running on from uphill still comes as the day's sum. Tested: 25 mm in one hour on ground taking 8 mm/h sheds over
  10 mm a cell; the same over 24 hours sheds what the daily total did.
- ON THE OWNER'S LOT: the lawn takes about 0.14 in an hour (Filer loam); Oct 2 brought 1.24 in, up to 0.33 in an
  hour; Sep 4, 0.61 in, up to 0.40 -- both partly ran off. A page card lists the recent rains with their hourly
  peaks. Fetching the hours took about 3 s. The ten-year plan still runs on daily totals (TODO 7).

### H40. Trees using the lawn's water: researched, nothing built (water session, 2026-10-25)

The owner: "research trees before doing anything". The notes, with sources and tags, are water/research-trees.md.
In short (HARD, sourced there): tree roots reach 1.7-3.8x the crown's radius (Gilman 1988, young trees only); in
forests 38-50% of tree roots lie in the top 20 cm (Jackson 1996), and turf suppresses tree roots in that layer
(Watson 1988), so a lawn tree likely draws less of it; a tree's water use per m2 of crown is about 0.3x ET0
(suburban sap flow, Minnesota: Peters 2010) to about 1.0x (a sizing rule: Lindsey & Bassuk 1991), with 0.7 the
extension figure for humid climates (Pittenger & Shaw 2013). No study measured soil moisture outward from a trunk
in a lawn. The proposed model (shade as now, plus a root draw K_t x ET0 x crown area x f spread as a cone to k x
the crown radius) is SPECULATION; at its middle values a tree adds about 5% to the turf's use over its disc and
the shade under the crown outweighs the roots, at the top of every range it takes about 3 mm a day near the trunk.
A soil-moisture probe transect, north and south of a maple and a spruce over a dry week, would settle it.

### H41. Soil temperature now: IEMRE against two NOAA reference stations, one week (water session, 2026-10-26)

Asked by the features session (the owner wants a soil-temperature view on the shade map), measured here: IEMRE's
hourly soil temperature ("4 inch (cough 0-10 or 0-7cm)", ECMWF IFS short-range until ERA5-Land arrives), free and
open to browsers, against the measured 5 and 10 cm soil temperature of the two U.S. Climate Reference Network
stations in Michigan (NCEI hourly02 files), 168 hours, Oct 18-24 2026:

| station | IEMRE minus 5 cm, mean | mean absolute | minus 10 cm, mean / abs | week's range, IEMRE / 5 cm |
|---|---|---|---|---|
| Gaylord 9 SSW | +0.1 C | 1.5 C | +0.1 / 2.2 C | 11.7 / 6.7 C |
| Chatham 1 SE | +2.6 C | 2.8 C | +2.4 / 2.6 C | 9.1 / 5.1 C |

So: daily means within about 1-4 C of the station; its daily swing near twice the 5 cm sensor's (it behaves like a
shallower layer, consistent with 0-7 cm). One week in late October at two points: not enough for a season's
verdict. Not compared: Open-Meteo, USDA SCAN.

### H42. The watering season's soil is IEMRE's now, as the shade map's (water session, 2026-10-26)

The owner (in the features session): "switch to the Iowa model as long as it holds true to other locations". The
features session tested it (SHADE-FINDINGS 29: dormancy within a median 4 days of 111 U.S. reference stations'
against NASA's 7-8; closer at 12 of 13 German stations) and moved /api/shade/climate's tSoil to IEMRE. The water
plan did NOT read that route: it fetched NASA POWER itself (analyse.js) into its own copy of climate.js. Now it
reads /api/shade/climate through its Worker (the same typical year, ghi, diffuse, tMean, tSoil), NASA directly only
when that does not answer, so the two maps' growing seasons agree.

On the owner's lot (the shade route's own code, run here; the water copy's growingSeason):

| grass | NASA soil | IEMRE soil |
|---|---|---|
| cool-season | 190 days, Apr 30 - Nov 5 | 193 days, May 2 - Nov 10 |
| warm-season | 126 days, Jun 9 - Oct 12 | 130 days, Jun 9 - Oct 16 |

November's typical soil: NASA 4.0 C, IEMRE 5.3; December-February: NASA -1.1, IEMRE 0.2 -- the cold bias the
stations showed. Both seasons end on the soil, so the end moved; the start's two days come from the route's own
0.05-degree rounding of the point.

### H43. Shade and the air: the air's share of the grass's use, and cooler air near trees (water session, 2026-10-26)

The owner: "shade cooling soil isn't the important part for the water map... It's the effect of shade on air
temps, and therefore the effect on evapotranspiration." The research: research-shade-air.md (a research
agent, its sources tagged read / second-hand); the checks below are this session's own.

**The floor under shade, from the source itself.** Danielson & Feldhake 1981 (Colorado WRRI Completion Report 106,
full text read): black shade cloth on hoops about 62 cm up, open at the sides "to have minimal disturbance of air
flow", over weighing lysimeters in an irrigated bluegrass field, Fort Collins, 1979-80. No trees, no buildings.
ET is linear in radiation; at none "approximately 2 mm per day... the component resulting from advective energy.
This value would of course vary with the amount of wind received." The abstract's "30%" is that floor; the same
report also says halving the radiation cut ET about 30% (a floor nearer 40%), and lysimeters fully covered for a
day used 42-46% of the open ones'. Fitted here from its Appendix F (39 rain-free periods, checked against the
tables): a = 2.08 mm/d, a share of 0.36, on the authors' radiation axis (the sunlight with the hot cloth's own
infrared added); a = 2.37, 0.41, on the sunlight passed (71, 51, 27%) -- the axis this plan's light share is on.
Each period on its own: 0.21-0.61. The cloths could not cool the field's air: the floor is open-field air at
open-field wind.

**That floor is the air's term of Penman-Monteith.** The same weeks (18 June - 11 September) of NASA POWER's
1981-90 Fort Collins weather, split by this plan's own equation (et.js pmParts): ET0 5.51 mm/d, the air's term 2.39
(a share of 0.43; days 0.30-0.55) -- against the lysimeters' 2.08-2.37 mm (0.36-0.41). Climate, not the same days
(POWER begins 1981; its cell is 50 km and reaches the mountains), but it agrees, and it is what the report says the
floor is. At the owner's lot, 2016-25: June-August 0.26 (days 0.16-0.39), May 0.31, September 0.38. So the plan's
fixed 0.3 is replaced by each day's own share; on a day without humidity, wind and sunshine (a forecast short of
them) it stays 0.3.

**Air under and near trees, measured** (the research agent's reading): Ziter et al. 2019 (PNAS 116:7575, Madison,
bicycle at 1.5 m, summer afternoons about 29 C): no canopy to full lowered the air 0.7 C within 10 m, 1.3 within
30 m, over 1.5 within 60-90; at night 0.3-0.5. Souch & Souch 1993 (Bloomington): 0.7-1.3 C under trees, early
afternoon, cooler and more humid under every tree, no relation to leaf area. Rahman et al. 2018 (Munich): 0.5-1.8 C,
about 1 C less at 1.5 m than in the crown. Heisler 1990: wind at 2 m 22% below the airport's with buildings alone,
70% below at 77% tree cover. No vapour-pressure numbers under canopy were found.

**One degree cooler, the vapour held:** the air's term falls about 9% on a July day here (28/16 C, 60% RH, 2 m/s;
the low cooled 0.3 as much), ET0 about 3%.

**What is built** (lib/balance.js etToday, canopyAround; et.js airShare):
use = ET0 x Kc x heat x ((1 - s) x L + s x A); s the day's air share, L the cell's summer sunlight share (as before),
A = 1 - perC x 1.3 C x canopy x sunny: canopy the share of ground within 30 m under crowns (lidar returns 2 m or
more above the ground at least a tenth of a cell's), sunny = the day's sunshine against 0.75 of clear sky, capped at
1, and only in the growing season.

On the owner's lot (flown 27 November 2017, leaves off; crowns at a tenth of the returns and at a fifth agree,
38.2 and 38.1% of the grid): open lawn has 21% canopy within 30 m at its tenth, 31% median, 54% at its ninth tenth.
Ten May-September seasons:

| cell | old | the day's own share | and the trees' cooler air |
|---|---|---|---|
| full sun, median cover | 17.82 in | 17.82 | 17.53 (-1.6%) |
| full sun, 90th-percentile cover | 17.82 | 17.82 | 17.32 (-2.8%) |
| 40% sun, median cover | 10.33 | 10.22 (-1.1%) | 9.94 (-2.8% more) |
| 40% sun, 90th-percentile cover | 10.33 | 10.22 | 9.72 (-4.9%) |
| 10% sun, 90th-percentile cover | 6.59 | 6.42 (-2.6%) | 5.92 (-7.8%) |

Small, as the research said it would be: a few percent, smaller than the floor's own spread. The day-to-day share
matters more on single days (a humid still day 0.16, a dry windy one 0.4) than over a season.

### H44. Shade, again: the trees in summer leaf, the erased trees, and the yard's wind (water session, 2026-10-27)

The owner: "it really seems like grass in shade uses much less water than that, let's keep digging in, I'm sure
wind is part of it, so yes let's deal with that." The research: research-shade-wind.md (a research agent; its
sources tagged read / second-hand / trade press). Two things were found wrong in the water map itself, and one
measured effect added.

**1. The water map drew the summer shade from bare branches (a bug, fixed).** It asked the shade map's light worker
for the canopy "as measured" with no flight season (analyse.js, since 2026-10-18), so a leaf-off flight's
deciduous crowns stood bare all summer. The shade map asks for 'seasonal' with the flight's season and the typical
temperatures, and gets the leaves back. The water map now asks the same (lib/leaf.js: the shade map's leafSeason,
copied). The owner's lot (flown 27 November 2017, 'off'), the lawn's summer daylight share, the same worker run in
node:

| | median | shadiest quarter | shadiest tenth | lawn under 0.3 |
|---|---|---|---|---|
| as flown (bare) | 0.84 | 0.72 | 0.58 | 1% |
| in leaf | 0.73 | 0.51 | 0.31 | 10% |
| in leaf, erased trees gone | 0.74 | 0.52 | 0.32 | 9% |

**2. The trees erased on the shade map stood in the water map (fixed).** The shade part keeps the erased cells
and blocks (docs/MAPS.md); the water map ignored them. With the shade map's lidar saved, the water grid is the
shade map's own (site.js), so they carry over cell for cell: 213 of 213 cells and 42 blocks on the owner's map.
On another grid they go by position, without the blocks
(and the page says the blocks could not come over).

CHECKED 2026-10-27 (owner: "when a user erases tree cells due to trimming back branches in real life, that gets
saved to the unified save file. We need to make sure the water map is using those edits"). The blocks are the
branch brush's: single cubes of the shade map's 3D canopy, by index (column x 31 layers + layer). The water map's
own model of the same points on the same grid: 251 x 172 x 31 layers, as saved. All 42 saved blocks fall on cubes
holding canopy, where only 48 of the 961 cubes in their 31 columns do (5%; by chance 42 of 42 would be about
1e-55). With the whole-tree cells erased, adding the blocks lightens 43 lawn cells by a point of summer light or
more, 12 by five or more, the most by 33 points; none darker. The page now names both edits.

**3. The yard's wind (measured, added).** The weather's wind is open ground's: NASA POWER's WS2M against the
nearest major airport station's 10 m wind brought to 2 m (FAO-56 eq. 47), June-August 2022-25, 368 days: 2.31
against 2.41 m/s (0.96; correlation 0.92). A small airfield nearer the lot read 1.72 (92 days). Heisler 1990
(ASHRAE Trans. 96(1):1389, read in full: 2 m wind at 15 houses in State College PA against the airport's 2 m,
summer and winter days): buildings alone cut it 22%, 77% tree cover 70% in summer; his curve through the summer
means, reduction = 100x / (24 + 1.1x) percent, x = buildings' + tree crowns' percent of the ground within 0-91 m.
Each cell's x is counted from the lidar within 90 m (clipped to the grid, 30 m past the lot); each day's
Penman-Monteith is worked out again at that wind (et.js airShare winds; balance.js windShare, etToday). The
owner's lawn: 38% cover (30-53%), wind 0.42 of open (0.47-0.36). On the same July day less wind shrinks the air's
term and lifts the sun's a little (the equation's denominator).

**Together, the owner's lawn, ten May-September seasons, as a share of open full sun at open wind** (2,633 lawn
cells; the trees' cooler air, H43, in all three):

| | lawn mean | median | shadiest tenth | shadiest 2% |
|---|---|---|---|---|
| before (bare crowns, open wind) | 0.84 | 0.87 | 0.69 | 0.56 |
| in leaf, erased trees gone | 0.75 | 0.80 | 0.51 | 0.35 |
| and the yard's wind | 0.67 | 0.73 | 0.39 | 0.22 |

**4. Shade is the shade map's (owner, 2026-10-27: "you should follow the output of the shade map... we don't want to
start any tree models or shade calculations from scratch here").** The crowns for the cooler air (H43) and the yard's
wind were the water map's own reading of the lidar (returns 2 m up); they are now the shade map's: the kinds its light
worker returns for every cell (seasonal.js: roof, evergreen, deciduous), its roofs as the buildings. The water map's
copies of the shade code are now links to the shade map's files (lib/shade/*.js -> public/shade/, lib/lib/mask.js ->
public/lib/mask.js; the build copies what they point to), so the two cannot drift -- mask.js already had. On the
owner's lawn the shade map's crowns give the same answer: cover within 90 m median 38% (35-45%), wind 0.42; the last
table's shadiest 2% 0.23 for 0.22, the rest unchanged.

**5. Buildings count in both (checked 2026-10-27; owner: "is building shade also cutting water usage due to shade and
wind, because it should be").** The shade map's light worker run on the owner's lawn with every tree column erased
(its own kinds 2 and 3), so only roofs shade: buildings alone take 15% or more of the summer light from 824 of 2,639
lawn cells (31%), down to 0.26 of open sky at the most; those cells' mean light 0.71, and their water use 0.77 of
open sun at open wind (no trees: no cooler air, wind from the roofs alone). The wind's cover counts the shade map's
roofs with its crowns: roofs a median 5% of the ground within 90 m (wind 0.83 from them alone), crowns 34% (0.42
together). Not in it: the lee of a house, sheltered more than its 5% of a 90 m disc says (no measured table of wind
behind a house was found, S12), and cooler air from building shade (H43 counts only crowns, as the measurements did).

The owner was right that shade used less than the map said, and most of it was the bare branches. **Measured
outdoors in deep shade** (the research's table): 0.33-0.5 (Wilfong et al. 2024, JAWRA, lawn chambers in three
cities), 0.61 (Litvak & Pataki 2016, Los Angeles, full tree cover), about 0.57 (Danielson & Feldhake 1981, cloth at
27% sun), 0.45-0.63 (Cheary et al., warm-season grasses under cloth, trade press); tall fescue in a greenhouse
under 55% cloth 0.87 (Duan & Fontanier 2022). The shadiest tenth (0.39) is inside that; the shadiest 2% (0.22) is
below it -- see S12.

### H45. Shade through the year, as the shade map works it out (water session, 2026-10-27)

The owner: "Are we correctly factoring in the way that shade changes throughout the year as canopy cover changes and
the position of the sun changes (again, the shade map does that)". We were not: the water map asked the shade map's
light worker for one share per cell, June-August, and used it every day of the season. It now asks the same worker
for every third day of each month as well ('period'; the leaves as its calendar has them that day, the sun where it
is), and each day of the balance takes its month's share (balance.js etToday). The summer share stays for the zones
and the report. Twelve more periods: about 2 s in node on the owner's map.

The owner's lawn (2,633 cells; the shade map's calendar there: leaves out from day 131, full by 166, half fallen by
288, bare by 302), light as a share of open sky:

| | Apr | May | Jun | Jul | Aug | Sep | Oct | Nov | the summer share, used before |
|---|---|---|---|---|---|---|---|---|---|
| lawn median | 0.83 | 0.81 | 0.75 | 0.74 | 0.73 | 0.71 | 0.71 | 0.74 | 0.74 |
| shadiest tenth | 0.55 | 0.52 | 0.34 | 0.32 | 0.28 | 0.24 | 0.32 | 0.50 | 0.32 |

Water use of the tenth shadiest in summer, ten seasons, as a share of open sun (with the yard's wind and the trees'
cooler air): April 0.34 -> 0.55, May 0.30 -> 0.47, June-September unchanged within 0.02, October 0.37 -> 0.43,
November 0.43 -> 0.55; April-November 0.30 -> 0.35. The lawn's median moves 0.72 -> 0.73. The shady parts dry
faster in spring and fall than the summer share said.

### H46. Which effects are worked out spot by spot, which are averaged over an area, and whether the averages hold (water session, 2026-10-27)

The owner: "out of all of the effects of shade on cooling and canopy/building wind blocking, which effects are
averaged over a larger area, and do those averages reflect reality?" Measured on the owner's lawn (2,639 cells of the
shade map's grid, 251 x 172 m):

| effect | worked out over | spread over the lawn | does it reflect reality |
|---|---|---|---|
| sunlight (trees, buildings) | each half-metre point, month by month: the shade map's light worker (H45) | shadiest tenth 0.24 (Sep) to 0.55 (Apr) of open sky | yes, spot by spot: the shade map is held to light sensors under canopy and the owner's phone readings (SHADE-FINDINGS 1, 25) |
| cooler air near trees (H43) | the shade map's crowns within 30 m (a square of the 30 m disc's area) | crown cover 0.15-0.48; cut in the grass's use 1.6-2.8% in sun, more in shade | reasonably, for the air: it mixes, and Ziter et al. 2019 measured the 1.3 C at this 30 m scale; under single crowns Souch & Souch 1993 found a like 0.7-1.3 C. Not the still-air pocket under one crown (TODO 18) |
| the yard's wind (H44) | roofs and crowns within 90 m (Heisler 1990's 0-91 m band) | 0.37-0.45 of open wind: nearly one figure for the whole lawn | as a yard average, roughly; spot by spot, no -- see below |

Why the wind does not hold spot by spot:
- The lee of a house, a hedge, a fence or a tree row is calmer than the yard's figure (a solid fence: about a quarter
  of open wind out to 5 heights, Brandle et al. 2009), and corners and the sides of a house can be windier (Heisler's
  isolated house: 0.37-1.11 of the approach wind at one height away). Heisler's "approach wind" had each house's own
  effect taken out, so his curve gives the yard and not the spot.
- The 90 m window (161 m square) is clipped to the grid, which reaches only 30 m past the lot: for every lawn cell it
  is the lot and 30 m round it, not the neighbourhood -- the owner's 34% crown cover is what is in view.
- Heisler counted the cover upwind; the water map counts it in every direction.
- Heisler's curve itself scatters: residuals up to 40 points, R2 0.73-0.82.
So the spot behind the house is likely planned as using somewhat more water than it does, a windy corner somewhat
less (TODO 17).

### H47. A spot's own radiation: near-infrared through crowns, skylight in building shade, the sky it loses its heat to (water session, 2026-10-27)

The owner: "can't we infer that by total light and referencing available research? The shade map doesn't need to make
these specific judgements regarding infrared, so this part belongs to the water map" -- separate the near and the
far infrared; the canopy is "solid objects with variable transparency" so "we'll have to make some averages"; and
"tree canopies and buildings block radiant cooling at night". The research: research-infrared.md.

Before, the whole radiation term of Penman-Monteith (net radiation, the sun's shortwave less the longwave lost to
the sky) was scaled by the spot's visible-light share. Now each day, each spot (balance.js etToday, radiationModel):

    net = (1 - 0.06) Rs x visible share + (1 - 0.40) Rs x near-infrared share - Rnl_open x sky view

- From the shade map's own worker, with no new shade calculation: for each month, the share of the sun's BEAM and
  of the SKY each spot sees (the same 'period' asked with all of the day's sun as beam, then all as sky: the second
  is its sky view), with the trees and with the buildings alone (every crown column erased, as its eraser does).
- Visible light: the shade map's, as it is (held to sensors under canopy, SHADE-FINDINGS 1, 25).
- Near-infrared: the buildings' part as the visible; through the crowns' part a crown passing T of the visible
  passes T^0.8 of it.
- The day split into beam and sky by its clearness (Spitters et al. 1986), the visible part more of it sky.
- Turf reflects 0.06 of the visible and 0.40 of the near-infrared (0.23 together in the open, FAO-56's).
- Longwave: the open lawn's net loss, Rnl, times the spot's sky view -- trees and walls at about the air's
  temperature give back what the grass sends them, day and night.
- The open lawn is unchanged: the parts add back to the day's own ET0 (tested).

Measured, from the research (HARD; tags in the file):
- Under oak-hickory forest the visible share of shortwave fell from 0.49 above to 0.27 at the floor (Baldocchi et
  al. 1984): the floor's shortwave share 1.8 times its visible share. Under beech, the near-infrared excess largest
  in the darkest spots and flat in the gappy ones (Goodfellow & Barkham 1974). Under one urban tree, about 0.1 of
  both (Heisler, Grant & Gao 2003): little excess.
- Kentucky bluegrass and tall fescue reflect 3.6-10.7% at 661 nm and 44-59% at 935 nm (Bremer et al. 2011).
- Night cooling, surface below air on clear summer nights: open pasture (90% sky) 6.7 C, closed forest (10% sky)
  0.7 C -- the same ratio as the sky (Feldhake 2009). North of a hedge, no sun, a clear sky: net radiation at or
  below zero all day (Stoutjesdijk 1974). Under canopy, needles and branches within 0.1 C of the air at night and
  under cloud (Pomeroy et al. 2009).

The owner's lawn (2,639 cells; the shade map's July shares: the shadiest tenth's visible light 0.18 against sky view
0.24; the cells with building shade beside the house, beam 0.76 and sky view 0.66), use April-November as a share of
open sun, with the wind and the cooler air:

| near-infrared through crowns, T^x | lawn median | shadiest tenth | building shade (40 cells) |
|---|---|---|---|
| before (visible share x all radiation) | 0.730 | 0.351 | 0.693 |
| x 1.0 (no excess) | 0.734 | 0.341 | 0.694 |
| **x 0.8 (built)** | **0.744** | **0.361** | **0.699** |
| x 0.7 | 0.750 | 0.374 | 0.701 |

Small: +1 to +3%. The near-infrared lifts crown shade a little; the sky view cuts both ways: where a spot sees
less sky than sun (beside a house, the owner's 40 cells) it loses less heat and uses a little more; north of a house
(sun blocked, sky seen) it uses less -- the research's July example, 11% less (-0.38 mm) there, none of it on the
owner's traced lawn. The page now says each spot's own warmth is counted (checked in a browser on the owner's map).

### H48. The local wind: the nearest airport station's ten years (water session, 2026-10-27)

The owner: "it'll be necessary to find local weather data to see how windy the area is and what the trends are in
regards to wind speed, direction, and other stats." The Iowa Environmental Mesonet archives every US ASOS/AWOS
station's hourly reports, free, no key, open to browsers (checked: Access-Control-Allow-Origin *). Its station list
(AZOS, 3.6 MB worldwide) is cut by tools/stations.mjs to the 2,365 US stations with ten or more years of record
(public/data/asos-stations.json, 144 KB, 54 KB compressed). The page takes the nearest within 80 km with a whole
record (lib/wind.js localWind), ten years of routine hourly reports (about 87,000 rows, 3 MB, 6 s), and keeps the
summary with the map (the water part) for half a year.

The owner's nearest major station, 24 km away, 2016-2025 (87,327 hours), at 2 m over open grass (FAO-56 eq. 47):
daytime (8-20 solar) mean 3.56 m/s (8 mph), all hours 3.07; calm (under 3 kt) 8% of the hours, 13% in August; the
daytime wind from the west and west-south-west most of all (July: W 19%, WSW 17%), east winds in spring (March-May:
E 11-12%); windiest February-April (daytime 4.0-4.1 m/s), calmest August (2.95); gusts, at the mast, nine in ten
below 29 mph in July-August, 37 in winter. Year by year 2.91-3.19 m/s, a trend of -0.11 m/s a decade over these ten
years (anemometer changes and siting can move a station's record by as much: a trend, not a finding).
The plan uses only the DIRECTIONS (by month, the daytime wind weighted by its speed) for each spot's shelter (H50);
the day-to-day speed stays the weather's (NASA POWER, the open-airport wind: 0.96 of this station's, H44).

### H49. Fences' radiant heat on the grass (water session, 2026-10-27)

The owner: "Integrate fences now. Shade, radiant heat (warming and cooling), and wind." The fences are the shade
map's (drawn there, its part v 3, merged 2026-10-27). Their shade and a pale face's reflected sun are in the shade
map's light, which the water map now asks with the fences (light-worker 'build' fences). What the water map adds
(lib/fenceheat.js, on the shade map's own fencesOnGrid, faceViews, reflectedSky and sun path):
- Cooling blocked: the sky a fence fills is sky the grass does not lose its heat to, day and night -- the shade
  map's sky view with the fence in it, less the reflected skylight it counts as sky (rho x F x 0.5), for the
  longwave.
- Warming: a sunlit board (thin: one temperature both faces) runs above the air by absorptance x sun on it / h,
  h = 2 (5.7 + 3.8 u + 4 eps sigma T^3) (McAdams' flat-plate convection, u 1.5 m/s at the fence, radiation
  linearised: about 33 W/m2/K); the grass a face fills F of the sky of gets F x 4 eps sigma T^3 x dT more
  longwave: 0.157 MJ per MJ the board absorbs, per unit F.
A test fence on the owner's lawn (6 ft, solid, natural wood, 79 m east-west along the lawn's south edge; the
shade map's worker, ten May-November seasons, use as a share of open sun):

| | without | fence shade only | shade and radiant heat |
|---|---|---|---|
| 1 m south (its sunny side) | 0.537 | 0.522 | 0.559 |
| 1 m north (its shaded side) | 0.575 | 0.555 | 0.591 |
| 3 m north | 0.627 | 0.625 | 0.635 |
| 9 m north | 0.740 | 0.739 | 0.739 |

Its shade alone takes up to 4%; with its warmth and the sky it hides, the grass within a metre or two uses 2-4%
more than without it, both sides; nothing by three heights away. Its wind is in H50.
CHECKED 2026-10-29 (H58 point 1): true at midsummer in the open, false in spring and fall; the board's one
temperature and its full sun under trees overstate the shady side's warmth, most of all on this tree-shaded edge. Both fixed
(H59): with them this fence is about even on its shaded side and +1.9% on its sunny side.

### H50. Each spot's own wind: what stands upwind of it, by direction (water session, 2026-10-27)

The owner: "looking into wind so that we get true localized effects rather than broad area averages. If you have
to pull a wider area for lidar than you currently do, do what you need to do." The research: research-wind-local.md.

Built (lib/shelter.js, lib/obstacles.js):
- A WIDER LOOK: the lidar's coarse levels (down to about 1.8 m between points: ept.js pointsIn spacingM) 150 m round
  the grid, and Overture's building outlines there: on the owner's lot a 551 m box, 716,714 points, 511 outlines,
  5 s. This survey classes only ground and the rest (classes 1, 2, 7), so a 4 m cell is a building under an
  Overture outline, vegetation when 40% or more of its returns stand 1.5 m above its ground -- calibrated on the
  shade map's own crowns over its grid: 40.4% against its 39.1%, the same call on 85% of 2,624 cells (30%: 48% and
  87%; 50%: 30% and 78%). Within the shade map's grid its own kinds (roof, evergreen, deciduous) are used, with the
  heights from the full-density lidar.
- PER SPOT, PER DIRECTION: 16 directions x 3 rays, out to 150 m; fences, hedges and crowns by the USDA wind-erosion
  model's fitted barrier curve (WEPS, Agric. Handbook 727, 2020; reproduced: 0.18/0.55/0.83 of the open wind at
  5/10/15 heights behind a solid barrier, 0.40/0.29 at 2/5 behind one half open); houses by the Rockle zones
  (QUIC-URB; a 6 m house 12 m across: 0.47 of the wind 3 heights behind, 0.66 at 4); a crown lifted off the ground
  shelters nothing for 3 tree heights (Mayaud et al. 2016); the strongest shelter is taken. Leaves on and off apart
  (the shade map's leaf calendar by month); directions weighted by the station's daytime wind (H48).
- HELD TO HEISLER: one factor per month brings the lawn's mean to Heisler 1990's measured yard figure for the cover
  within 90 m (now the full 90 m: H46's clipping undone), so the pattern is the obstacles' and the level is measured.

The owner's lawn (2,639 cells; 1.6 s): cover within 90 m 38%, Heisler's yard 0.42. July, as a share of the open
wind: before, 0.37-0.45 over the whole lawn; now median 0.45, the calmest tenth 0.22, the windiest tenth 0.56
(January: 0.35 / 0.43 / 0.49, the leaves off). By direction (leaves on, the lawn's median) 0.41 from the ESE to 0.62
from the NE. Use April-November as a share of open sun: the calmest tenth 0.493 -> 0.459, the windiest tenth 0.834 ->
0.848, the lawn's median 0.744 -> 0.750. A Wind view shows July's figure per spot (checked in a browser with a test
fence: the page's own run, 55 s).

### H51. Pressure-regulated heads: the model held them; the page showed the pressure coming in (water session, 2026-10-27)

The owner: "A user had a 30 psi regulated sprinkler body that was showing up as 35 psi, not sure if that's actually
accurate or not." The model (lib/hydraulics.js regulatedOut) holds a regulated body's nozzle at its setting once the
pressure coming in is its setting plus the regulator's need (5 psi for spray bodies, Rain Bird's 1800 PRS: "below 35
psi the pressure loss shall not exceed 6 psi"; 15 for Hunter's PRB rotors): a 30 psi body fed 35 or 50 psi -> 30 at
the nozzle; fed 32 -> 27. The page, though, showed the pressure COMING INTO the body: the label over each head on the
map, the zones' "at the heads" column, the measure step's table, and a head's details (which put the nozzle's 30
second). So a 30 psi body fed 35 read "35 psi". Now all four show the nozzle's pressure for a regulated head ("30 psi
(reg.)" on the map), the details say what comes in and when the regulator runs short of its setting, and the
farthest head's worksheet ends "coming into the head", then "at the nozzle, held by its body's regulator".

### H52. The ten-year plan's rain, hour by hour (water session, 2026-10-27)

To-do 7: the typical-year plan ran on daily totals, so a cloudburst soaked in like a drizzle. Now each of the ten
years' rainy days (2.5 mm or more) takes the hourly shape of the rain at the nearest airport station that day (IEM's
ASOS archive, the hour's rain p01i, the same station as the wind: H48), in its window (a PRISM day's 24 hours ending
12:00 UTC: H39), scaled to the day's own total; the hours then run off where they fall faster than the ground takes
water (Horton's excess, as this week's plan: balance.js). Where the station had no rain in the window the day keeps
its daily total.

The owner's lot, 2016-2025: the station's 7,051 wet hours shaped 799 of the 825 rainy days; their wettest hour a
median 0.13 in, nine in ten under 0.41, the most 1.70. On one lawn cell, flat, the ten years watered ideally:

| the ground takes | runoff, share of the rain | watering over ten years |
|---|---|---|
| 0.14 in/h (the owner's lawn) | 13.9% -> 26.8% | 137.8 -> 145.3 in (+5.4%) |
| 0.3 in/h | 13.9% -> 17.4% | +1.0% |
| 0.6 in/h | 13.9% -> 14.2% | 0.0% |

A station 24 km away times a storm that may have passed the lot at another hour, or missed it (the day then keeps
its total alone): the shapes are the station's, the totals PRISM's 4 km.

### H53. The roots: by species, and through the season from the soil's warmth (water session, 2026-10-28)

The owner: "tackle the seasonal root adjustments, and add species specific root depths... generalized for cool
season, and separately for warm season, since species data lacks... users will need to check boxes to indicate their
planted species. When multiple species are planted, pick the average root depths (but choose the most generous
reasonable working depths per species)." The owner's brief (research-roots-brief.md, from another session's three
literature passes) and a second pass on its gaps (research-roots-ryegrass.md).

**Depth, by species** (lib/roots.js SPECIES; the plan's root zone was one 8 in for every lawn since 2026-10-20):

| species | working depth | from |
|---|---|---|
| Kentucky bluegrass | 8 in | 95% of its root mass in the top 5 in at fairway height, active roots to 12-18 in (Sprague 1932; Sheffer et al. 1987); extension's 6-8 in (K-State, UC) at its top |
| perennial ryegrass | 8 in | the deepest roots of five cool-season grasses in April (13 in, Koski 1983, Ohio State rhizotron), but a mean root life of 46 days (Gibbs & Reid 1992), so the season's model takes them down by summer |
| tall fescue | 12 in | two thirds of its root length in the top 12 in, useful roots to 30 (Wu 1985); 10 in in the Irrigation Association's test lawns |
| fine fescues | 8 in (general) | hard fescue rooted deepest in Sprague's trial; no data for the rest |
| bentgrass | 6 in | 93% of its root mass in the top 3 in at a green's cut (Sprague 1932) |
| bermudagrass | 12 in | the densest roots at 8-24 in of seven grasses (Carrow 1996); 8-9 in in the IA's test lawns |
| zoysiagrass, St. Augustinegrass | 8 in | shallower than bermuda; St. Augustine 75-87% of its roots in the top 6 in |
| bahiagrass, buffalograss | 12 in | 76% and 62% of their roots in the top 12 in |
| centipedegrass | 10 in (general) | no depth data |
| a cool-season lawn, not sure | 8 in | extension's 6-8 in |
| a warm-season lawn, not sure | 10 in | the IA's 8-9 in, UC's "some warm-season deeper" |

Species checked on the page (a checklist, saved with the map) are averaged (bluegrass and tall fescue: 10 in);
the group (cool or warm: the growing season, Kc, the depletion allowed) follows the majority of them.

**The season.** The brief's two-part model: production P(T) (Yin's beta function between a base, an optimum and a
maximum soil temperature) and a daily standing-root index R with heat-driven loss, R(t) = R(t-1) + g P(T) - m(T)
R(t-1), m = m0 + k max(0, T - Tcrit); fitted on creeping bentgrass (chamber and green data), threshold estimates
for bluegrass (the cool-season group) and bermudagrass (warm), and now ryegrass from its measured root lives.
The root zone is the working depth times the index, never under 0.4 of it. Driven by IEMRE's daily "4-inch" soil
temperature -- ERA5-Land's modelled 0-7 cm layer, the layer most of a lawn's roots are in -- for each of the
plan's ten years and this one (lib/weather.js soilDaysOver: eleven requests, about a second each, open to
browsers; all of 2016-2025 answered at the owner's lot), the typical year's from the shade map's climate route.
Each day of the balance then draws on that day's root zone (balance.js simulate; the depletion scaled with it).

Two of this session's own choices in it (S15): the baseline turnover eases with cold soil as production does, and
the loss term goes by the day's HIGH soil temperature (production by its mean). Without the first, a Michigan
winter near 0 C halved the index by March and the year peaked in October, against the brief's own table (roots
alive at 70-90% through winter, the peak in late spring); without the second, a Great Lakes summer never reached
the loss zone (the mean of the layer crosses 25 C on about 20 days a summer at the owner's lot, its high on 80-100)
and the late-summer low the brief and the Rhode Island cores (Stetson & Sullivan 1997) describe did not appear.

The owner's lot, ten actual years, the root zone by month, inches:

| | Jan | Mar | May | Jun | Jul | Aug | Sep | Oct | Nov |
|---|---|---|---|---|---|---|---|---|---|
| bluegrass (8 in) | 6.2 | 6.2 | 6.8 | 6.8 | 6.1 | 5.4 | 5.3 | 5.6 | 6.0 |
| tall fescue (12 in) | 9.2 | 9.4 | 10.2 | 10.2 | 9.1 | 8.1 | 8.0 | 8.5 | 9.0 |
| bluegrass + ryegrass + tall fescue (9.3 in) | 7.5 | 7.6 | 8.3 | 8.0 | 6.8 | 5.8 | 5.9 | 6.5 | 7.2 |

Late summer about 80% of the June peak for bluegrass (the brief's lawn estimate: 50-75%); ryegrass alone 8 in in
spring to 4.9 in August on the typical year. The plan on the owner's lawn: the slow ground caps each watering at
about 0.3 in whatever the roots, so the roots show as frequency -- one more watering in August and in September.
Over the whole parcel as lawn, the year's watering 10.5 in at the fixed 8 in -> 12.5 for bluegrass by each year's
own soil (+19%), 9.4 for tall fescue (-11%), 11.3 for the three-grass mix. Checked in a browser on the owner's
map: the checklist, the re-plan on a change (59 s), the sentence on the report, the species saved (11.6 KB part).

### H54. How much to water: normal, deficit or dormancy, each a crop coefficient by species (water session, 2026-10-28, redone 2026-10-29)

The owner: "Show the normal values by default, and present the choices to switch to deficit or dormancy watering.
Just before asking if the user has irrigation. Describe them like this: Normal: replace 100% of the grass that water
uses. High quality and high maintenance. Deficit: water just enough to avoid stress. Moderate maintenance. Dormancy:
water just enough to keep grass alive. Low maintenance." And, with a table of per-species crop coefficients (the
Kc values of the Irrigation tool on lawn-answers.com, app 1.17.3; water/kc-table.md): "just use the average of the
range given but save this table in case we need to come back to that... Use these numbers rather than the ones you
came up with." (Their origin, owner 2026-11-02: the owner's own weighted average of various studies, weighted to
apply to residential turf, which the owner supplied to that tool; the studies' citations have been lost.) The choice sits on the page just above the sprinklers card and again on the sprinklers' first step,
is kept with the map (`mode`), and re-plans.

**The table** (lib/roots.js KC), Kc low-high by level:

| species | normal | deficit | dormancy |
|---|---|---|---|
| Kentucky bluegrass | 0.80-1.00 | 0.65-0.80 | 0.50 |
| tall fescue | 0.80-1.00 | 0.60-0.80 | 0.50 |
| perennial ryegrass | 0.85-0.95 | 0.65-0.75 | 0.40-0.50 |
| fine fescues | 0.70-0.80 | 0.50-0.70 | 0.25-0.50 |
| bermudagrass | 0.65-0.80 | 0.45-0.65 | 0.20-0.40 |
| zoysiagrass | 0.60-0.75 | 0.40-0.60 | 0.20-0.35 |
| St. Augustinegrass | 0.70-0.85 | 0.50-0.70 | 0.25-0.45 |
| centipedegrass | 0.55-0.70 | 0.40-0.55 | 0.15-0.30 |

**How the plan uses it** (roots.js kcFor; plan.js; balance.js withMode). The grass's daily use is reference ET
times the coefficient for the level chosen: the middle of each checked species' range, averaged over the species
(bluegrass alone: 0.90 normal, 0.725 deficit, 0.50 dormancy). The grasses the table does not name (bentgrass,
bahia, buffalo, and "not sure which") take their group's species averaged (cool 0.86 / 0.69 / 0.46, warm
0.70 / 0.51 / 0.28). The watering logic is the same at every level: back to full the morning the day's use
would pass the readily available water. Before this table the one coefficient was 0.8 for every lawn (et.js KC,
kept as the fallback when the plan is given parameters whole). The report names the figure and the ranges it came
from.

**What this replaced** (built 2026-10-28, withdrawn the next day on the owner's table): deficit as three quarters of
normal's amounts on normal's days with the soil let into FAO-56's stress zone (NTEP's 2018-20 deficit trial: tall
fescue acceptable at 71-95% of reference ET, bluegrass 81-110%; Colorado lysimeters 77%), and dormancy as half an
inch once 21 days had passed without that much rain (Michigan State E3180). Those sources stand as a check on the
table: bluegrass's deficit middle, 0.725, is 0.81 of its normal 0.90, inside NTEP's span; the table's dormancy is a
steady half-rate use rather than survival waterings. Two things found on the way stay fixed: the sprinkler-zone
schedule was keyed on the heads and the pressure solve alone and kept the old run times through a mode change (or a
change of grasses); and a save could go out before the sprinklers were restored from the map (loadLayers landing
before heads.open) and carry an empty sprinkler map over the real one.

**The owner's lawn** (the page on the owner's map, local build, 2026-10-29; no grass checked on that saved map, so
the cool-season average: 0.86 normal, 0.68 deficit, 0.46 dormancy). Every watering there is the day's soak cap, 7.2
mm on the grass (0.35 in from the heads, 2 runs of 41 min on zone 1), at every level; the levels differ in how often:

| | normal (0.86) | deficit (0.68) | dormancy (0.46) |
|---|---|---|---|
| zone 1 in July | 2 days a week | 1 day a week | every 16 days |
| the thirstiest area, July | 10 waterings, 72 mm | 7 waterings, 50 mm | 1 watering, 7 mm |
| a July week with no rain | 0.95 in over 3 waterings | 0.80 in over 3 | (June) 0.45 in over 2 |
| watering areas | 3 | 3 | 1 |

Deficit's July is 0.70 of normal's for a coefficient 0.79 of it: at the lower rate the soil has more room, and more of
July's rain stays. At the dormancy rate a typical July's rain nearly covers the lawn (one watering); the ten-year
range still has dry Julys that want more, which the "how often" column's range shows.

### H55. Dew: measured elsewhere, not in the rain the tool reads, and not added (water session, 2026-10-28)

The owner asked whether dew counts: "I'm not sure if dew counts in rain gauges... often the dew on grass comes from
humidity in its own microclimate... some turf areas, especially areas in shade, still have really moist soil because
we're smashing dew points every night." A research pass (research-dew.md, sources tagged read / second-hand):

- **How much.** Twelve years of micro-lysimeters on Dutch grassland: **37 +/- 8 mm of dew a year** against 820 mm of
  rain, 250 dew nights, **about 0.15 mm a dew night**, 3.1 mm a month through the year (Jacobs, Heusinkveld &
  Berkowicz 2006). German weighing lysimeters: 27-32 mm a year, at most 0.5-0.6 mm a night (Xiao et al. 2009).
  Eleven US grasslands on NEON's radiometers: dew on 15-95% of growing-season nights, rising with night humidity
  above about 75% RH, almost only in wind under 4 m/s, **0.14 +/- 0.12 mm a night** (Ritter, Berkelhammer &
  Beysens 2019). The ceiling is physics: dewfall rates at most 0.05-0.06 mm/h (Monteith 1957; Garratt & Segal
  1988), 0.4-0.5 mm for a long night. No Michigan or Great Lakes dew measurement exists in anything found.
- **Rain gauges do not count it.** The NWS cooperative observer's instructions: "Condensation from fog/dew and
  frost does not count as precip" (enter 0.00 or a trace). PRISM's daily rain, which the tool reads, is built from
  those gauges, so **dew is not in the tool's rain**. Weighing lysimeters do weigh it, so turf ET measured that way
  (H43's figures) is already net of dew.
- **Where it goes.** Every source treats dew on grass as evaporating off the blades by mid-morning (up to six hours
  after sunrise in shade): it is not a gain to the soil but a cut in that morning's draw on it. FAO-56's daily ET0
  already debits the whole night's longwave loss (Rnl from Tmax and Tmin) from the day's energy and has no dew
  term; 0.15 mm of condensation releases 0.37 MJ/m2 against a clear July night's 3-5 MJ/m2 of loss, so a dew term
  on top of it would partly double count.
- **Dew is largest in the open, not in shade.** Grass that sees the whole sky cools fastest and gathers the most
  dew; it falls with sky view (Richards & Oke 2002; Price & Clark 2014: open canopies in one field got up to twice
  the dew of closed ones), and under crowns there is less of it, lasting longer where the morning sun does not
  reach (H47's Stoutjesdijk hedge). So the moist shaded soil after a dry spell is not dew's doing: it is the shade's
  lower radiation (H45, H47), smaller sky loss, less wind (H44, H50) and cooler, wetter air (H43), all in the
  balance already and putting the shadiest tenth at about a third of open use; the humid spell lowers every cell's
  use through the air term (et.js pmParts).

**Size for a lawn here:** at 3.1 mm a month, a May-September season is 12-18 mm of dew against about 450 mm of
open-lawn use (H43): 3-4%, one or two days of ET, and most of it already inside the daily ET0. NOT ADDED. If it is
ever wanted, the defensible form is a cap on the next morning's use per cell (dew = min(0.15 mm, 8 h x 0.06 mm/h x
sky view x a humidity factor x a wind factor)), about 10-15 mm a season on open cells and 3-5 mm on the shadiest,
smaller than H44's wind correction and inside PRISM's day-to-day noise. What would settle it on this lawn: a
blotting-paper or balance dew reading on the open lawn against the lawn north of the house on one clear calm night
(H47's to-do), and a soil probe in both spots that afternoon.

### H56. The lidar's leaf state, point by point, read as the shade map reads it (water session, 2026-10-29)

The shade map (features session, 0e10807, SHADE-FINDINGS 32) now dates every lidar point by its own GPS day and
reads the lot's leaf state from the points: all one state, that state; two passes where the larger alone covers
the lot, that state and the other pass's points left out; otherwise 'mixed', each column judged by its own crown
returns, and a crown the laser saw in leaf takes no leaves. Buildings are found on every flight. The water map
builds the light worker's columns from its own lidar reader (lib/las.js, lib/ept.js, copies of the shade map's),
which until now carried no leaf state, so on a lot flown in leaf, or in two passes, the two maps would have
judged the canopy differently. Ported the same day: each kept point's state from its GPS day (lib/ept.js
cropRecords, as the shade map's), the `leaf` column through joining and filtering, and the shade map's own
onePass (lib/shade/passes.js, linked like its other modules) run on the analysis box before the build, with the
report saying when the lot was flown in leaf or in two passes. Without a GPS time nothing changes. A test of the
reader against the pass rule (plan.test.js). The owner's lot (local build, 2026-10-29): all 125,677 points over the analysis box dated leaf-off, one pass, nothing dropped, no column in leaf; the lawn's middle at 74% of open-sky summer light, as before the change.

### H57. Deficit and dormancy show their stress (water session, 2026-10-29)

The owner: "deficit watering is meant to be somewhat stressful." Since H54 the lower levels lowered the grass's
modelled use itself, so the balance showed no stress at all. Now the schedule waters for the level's coefficient on a
depletion of its own (lib/balance.js: idealIrrigation and zoneIrrigation keep Dv -- the level's use in, the rain that
soaked in the day before out, emptied at each watering), while the grass draws at its own, normal's, coefficient: the
gap runs the root zone past its readily available water, where FAO-56's Ks cuts the grass's use. Counted per cell
over the season: the grass's use against its full use, the days past the readily available water, and the days badly
short (past halfway to the wilting point, Ks under one half). The report gives them against rain alone; the map's
yellow marks at a lower level only the spots drier than the rest of the lawn; each sprinkler zone's note gives its
days. A one-cell test (roots.test.js, no rain, bluegrass): normal waters 645 mm for the grass's 540 and is never short;
deficit waters 435 (0.81 of the grass's use, the coefficients' 0.725 / 0.9), the grass gets 0.83 of its use; dormancy
300 (0.56), less again, badly short far more often.

**The owner's lawn** (no grass checked, cool-season average: normal 0.86, deficit 0.68, dormancy 0.46; ten seasons,
the lawn's middle cell; local build, 2026-10-29):

| | the grass gets of its full use | days past the readily available water | badly short |
|---|---|---|---|
| deficit | 96% | 53 | 1 |
| dormancy | 88% | 70 | 20 |
| rain alone | 84% | -- | 28 |

Rain does most of the work here: without a drop of watering the grass gets 84% of what it would use in a typical
season, so deficit's watering is spent on the dry spells and keeps it out of serious stress (one bad day a season
against 28), and dormancy's saves only 8 of the 28. By sprinkler zone, deficit: 64, 58, 63, 25 and 6 days past the
readily available water (zone 5, the shadiest, barely).

### H58. Sanity checks of the water map's surprises (water session, 2026-10-29)

The owner: "find some interesting and unexpected things that the water map (and the associated research) reveals.
Then do a sanity check on those things... you previously pointed out that the shade of a fence isn't enough to
overpower the radiant heat from a fence... we're not treating fences as perfect black bodies, right?"

**1. A fence warms the grass near it more than it shades it (H49): true in midsummer, false in spring and fall, and the
model's board is too simple.** Worked out for a 6 ft solid natural-wood fence (reflectance 0.4) running east-west in
the open at 43 N, clear days, the grass 1 m away (tools/fence-day.mjs; the shade map's sun path and clear sky):

| clear day, 1 m north (its shady side) | Apr 15 | May 15 | Jul 15 | Aug 15 | Sep 15 |
|---|---|---|---|---|---|
| sun lost to the fence's shade, MJ/m2 | 11.6 | 0.0 | 0.0 | 4.8 | 13.1 |
| the fence's warmth, the model now | 0.50 | 0.48 | 0.48 | 0.49 | 0.53 |
| the fence's warmth, two faces | 0.34 | 0.39 | 0.41 | 0.36 | 0.33 |
| sky hidden: less heat lost, day and night | 1.15 | 1.15 | 1.15 | 1.15 | 1.15 |

- Geometry, not heat, is the surprise: from mid-May to late July the sun at noon is 66-70 degrees up and a 6 ft east-west
  fence's noon shadow reaches only 0.7 m north; morning and evening the sun is north of east and west and the shadow
  falls on the SOUTH side (0.6-0.9 MJ lost there). So at midsummer the north side loses no sun at all and gains about
  1.7 MJ (warmth, reflected sun off the board's lit north face in the morning and evening, and the sky it hides): about
  9% of its net radiation. From mid-August the noon shadow passes 1 m and the shade wins by ten to one.
- Not black bodies. Sunlight: the board absorbs 1 - reflectance (the shade map's figure for the material and colour,
  0.6 for natural wood) and the rest is thrown back to the side the sun is on (the shade map's reflectedBeam, a matte
  face: rho x view factor x the sun on it) -- the owner's "reflected to the side that light hits", as built. Far
  infrared: emissivity 0.9, which is what wood and paint are (0.85-0.95); near-black in the far infrared is real.
- Convection, yes: per face the air carries off 11.4 W/m2/K (McAdams at 1.5 m/s) against 5.4 radiated, so about two
  thirds of what the board absorbs rises away in the air and is not counted on the grass.
- WRONG 1, one temperature for both faces. Wood is an insulator (19 mm, 6.3 W/m2/K through it against 16.8 off each
  face): the sunlit face runs 15-20 C over the air, the back 8 C. The model splits the heat evenly, so it gives the
  shady side 20-60% too much (more in spring and fall, when only one face is lit) and the sunny side 10-40% too little.
  The total is right. (A metal panel is one temperature; vinyl, hollow, is closer to wood.)
- WRONG 2, the board always in full sun. fenceheat.js lights the board by the open sky's beam whatever stands over it;
  the shade map knows when trees shade it (reflectedBeam takes a lit test). H49's test fence ran along the owner's
  tree-shaded south edge, where the grass 1 m north used 0.575 of open sun before any fence: there the warmth is
  overstated, and that is why H49 found the fence's own shade "only 4%" and its warmth winning on both sides.
- Proposed (not built, the owner to decide): each face its own temperature (the grass sees the face on its side), and
  the board's sun through the trees at the fence (the shade map's beam share with the trees over the buildings-only
  one, beam / beamB, along the fence's cells). Expected: little change on an open lot in July, the shady side's
  spring and fall water use lower, the owner's tree-shaded edge lower on both sides.

**2. Deep shade has a floor: the air dries grass with no sun at all (H43).** The air's term of Penman-Monteith is about
a quarter of a summer day's reference ET here (0.26, days 0.16-0.39), so the shadiest grass at open wind still uses
about a third of open grass's. Checked: Danielson & Feldhake's lysimeters fully covered for a day used 42-46% of the
open ones'; outdoor deep shade measures 0.33-0.6 (H44). Holds. But with the yard's wind on top the shadiest 2% of the
owner's lawn comes out at 0.22, below every measurement (S12): plausible physics (less wind shrinks the air's term
too), unmeasured; treat as the low end.

**3. The shady lawn dries fastest in spring and fall (H45).** With the leaves off, the shadiest tenth gets 0.55 of open
light in April against 0.28 in August, and uses 0.55 of open grass's water in April against about 0.3 in summer.
Holds: it is the shade map's own leaf calendar and sun, and it is why a shady zone needs water in May before a sunny
one would expect it to.

**4. A cloudburst waters a clay lawn less than its total (H52).** On ground taking 0.14 in an hour, timing each rainy
day by the airport's hours doubles the share of rain that runs off (14% to 27%) and adds 5% to ten years' watering;
on 0.6 in/h ground it changes nothing. Holds, and likely understates: an hour's mean hides the minutes that run off
hardest, and the station's storm is 24 km away.

**5. Rain covers most of a Michigan lawn (H57).** With no watering at all the owner's grass gets 84% of its full use in
a typical season. Plausible: May-September rain here is about 15-17 in against about 20 in of grass use, most of it
caught on a lawn that is dry when it falls.

**6. The deficit level saves more than its coefficient (H54, H57).** At 0.68 against 0.86 (0.79) July's watering fell to
0.70: the drier soil catches more of the rain. Holds; it is the known effect of deficit irrigation on effective rainfall.

**7. Dew is largest in the open, not in shade (H55).** Holds (sky view sets it; measured in Vancouver and at
Cardington). The moist shaded soil is the shade's lower use, not dew.

**8. OPEN (cause withdrawn by H60: POWER's sunlight is not high): the reference ET reads 15-20% above Michigan's own network (H21, deferred since 2026-10-19).** The plan's
June and July reference (NASA POWER's weather, FAO-56) is 5.1 and 5.4 in against MSU Enviroweather's station-based
4.0-4.4 and 4.4-4.8. Studies comparing POWER with ground stations find its solar radiation overestimated in most
climates, which pushes Penman-Monteith up (Rosa et al. 2023, 21 Brazilian stations; Portugal and Sicily
comparisons). With the owner's coefficients now 0.86 for an unknown cool-season lawn (0.90 bluegrass) where it was
0.8, the plan's normal water use sits about 20% above what the local stations' reference would give. This is the
largest single error left in the plan. A fix: scale POWER's sunshine (or its ET0) by month to the nearest
Enviroweather or other ASCE station over the same days.

**9. KEPT AS IS (owner, 2026-10-29: "watering happens in the morning, so the most draw will actually happen after drainage (as long as we're actually factoring in drainage rates... areas can be over 100% in real life if there's nowhere for the overflow to go)"; they are: each cell drains at the rate of the layer under its roots by its drainage class, at most 60% of its gravity water a day, holds up to a tenth of its depth above field capacity before it ponds, and drains at 5% over a shallow water table). Was: normal watering loses a fifth of itself to drainage where the soak cap does not bind.** A watering puts
back the depletion and the day's use ("back to full, today's use included"), so the day's use sits above field
capacity, and the day drains 60% of gravity water before the grass draws (balance.js simulate). One cell, loam, no
rain, no cap: 645 mm watered for 540 used, 105 drained. On the owner's clay every watering is capped at 7.2 mm and
nothing drains, so his plan is untouched; on a loam or sand lawn the normal plan likely asks 10-20% more than the
grass uses. A fix would let the grass and the drainage draw on the day's gravity water together (or water to field
capacity only).

### H59. The fence's two faces, and its sun through the trees (water session, 2026-10-29)

The owner, on H58 point 1: "good catch on the shady side running too warm and ignoring shade, fix both of those."
lib/fenceheat.js now:
- Gives each face its own temperature. Per face h = 5.7 + 3.8 u + 4 eps sigma T^3 (16.8 W/m2/K at 1.5 m/s), the board's
  conductance K face to face (a 19 mm wood board 6.3 W/m2/K; a hollow vinyl panel about 5, two 2.5 mm walls round a
  25 mm air space); a face's warmth from what it absorbs (S1) and the far face absorbs (S2):
  x1 = (S1 (h + K) + S2 K) / (h (h + 2K)). The grass sees the face on its side (the shade map's faceViews gives the
  side). The two faces' mean is the old one-temperature board, so the fence's total heat is unchanged; only its
  split moves, toward the lit face.
- Lights the board through the trees: per length and month, the shade map's beam with the trees over its beam with
  the buildings alone (both with the fence in, so its own shade cancels), summed over the lawn 1.5-2.5 m either side
  of it; the same for the sky. 1 where no lawn lies beside it.
Tests (wind.test.js): the lit face's share 2.5 times the far face's or more; in September the grass 1 m south of an
east-west fence warmed more than twice the grass 1 m north; the beam at 30% under trees cuts the board's sun to 30%.

**The owner's lawn, H49's test fence again** (6 ft solid natural wood, 79 m east-west along the tree-shaded south
edge; ten April-November seasons, use as a share of open sun; the shade map's worker in node):

| | without | its shade only | heat as before | two faces | and the trees over the board |
|---|---|---|---|---|---|
| 1 m south (sunny side) | 0.537 | 0.522 | 0.559 | 0.563 | 0.547 |
| 1 m north (shaded side) | 0.575 | 0.555 | 0.591 | 0.588 | 0.577 |
| 2 m north | 0.620 | 0.614 | 0.632 | 0.630 | 0.624 |
| 3 m north | 0.627 | 0.625 | 0.635 | 0.634 | 0.631 |

The trees there let 0.22 (September) to 0.56 (winter) of the beam reach the board. Corrected, the fence comes out
about even on its shaded side (+0.3% against +2.8% before) and +1.9% on its sunny side (+4.1% before). Two faces alone
moves a season's total little on this east-west fence, because from May to July both faces see the sun (H58); it
matters on the shaded side in spring and fall, and on fences running north-south or standing in the open.

### H60. NASA POWER's sunlight is not biased high; the gap to Enviroweather is not POWER's (water session, 2026-10-29)

The owner: "if you're sure that nasa power overestimates light, can you apply an offset that corrects that? Be really
sure... find out if there's regional trends." Measured (research-power-sunlight.md; 115 Climate Reference Network
stations and 7 SURFRAD research radiometers, April-October 2018-2024; the Michigan and Great Lakes figures and the
latitude fit re-checked by this session from the per-station table):
- POWER against SURFRAD: 0.991 pooled, 0.975-1.007 by site, 0.984-0.999 by month. Not high.
- POWER reads 8% above the Reference Network (1.080, Great Lakes 1.063, Gaylord 1.086, Chatham 1.078), but where the
  two networks stand together the Reference Network reads 0.944 of SURFRAD, lower each year since 2022: allowing for
  it, POWER is about +2% (Great Lakes +0.3%), the size of the scatter between stations sharing one POWER cell.
- No regional trend: against latitude R2 0.05 (-0.002 per degree), longitude 0.00, elevation 0.03, East/West 0.002.
- In Michigan, POWER's ET0 comes out 4-8% BELOW the stations' own inputs in June-July: its humidity about 7 points
  high (-6 to -7 points of ET0) and its daily high cool (-1 to -3) outweigh its sunlight (+1).
- FAO-56 on the nearest stations' measured weather gives 4.8-5.9 in in June and 4.7-5.7 in July: at or above the
  app's 5.09 / 5.39, and above Enviroweather's 4.0-4.4 / 4.4-4.8.
So NO correction is applied to POWER's sunlight. The 15-20% gap of H21 lies between FAO-56 on measured weather and
Enviroweather's figure, a matter of Enviroweather's method (unknown here), not of NASA's data. H58 point 8's "POWER's
sunshine" is withdrawn as the cause.

### H61. Groundwater sources: 3DHP has none; Michigan's own records and maps do (water session, 2026-10-31)

The owner: "Look into the potential to use 3dhp for ground water/water table data. And see if there's any older
programs that may also be of use. That's a big missing piece of the puzzle." research-groundwater.md (a research
agent; re-checked by this session where marked there). Tested:
- 3DHP holds no groundwater or water-table field, and no lidar-derived lines in Michigan yet (10 lidar-derived work
  units nationally, none over the test points; Kent and Ottawa get the old NHD lines with zero heights). Michigan is
  funded to finish by 2028.
- Wellogic (EGLE) has 1.18 million well records with a static level at drilling, browser-readable: 66 within 2 km of
  Hudsonville, median 3.7 m, a tenth within 1.2 m, 18 within 2 m (re-checked); 267 near Rockford, median 18 m; 4 in
  central Grand Rapids. It also serves owners' names and addresses, which the tool must never ask for.
- EGLE's regional water-table contours (Kent 2021; Ottawa from GWIM 2005), EGLE's 17 Allegan monitoring wells (daily
  since 2023, 16-45 km from the test points), and three national models (Ma et al. 2026 30 m, Zell & Sanford 2020 250
  m, Fan 2017 about 1 km monthly) all answer, at a point or by download.
- At Hudsonville the sources disagree by metres: soil survey 0.54 m, contours 2.7, wells 3.7, Zell 4.0, Fan 4.15, Ma
  4.85. Shallow unconfined wells swing only 0.3-1.2 m month to month, shallowest March-June.
- The water map's balance reads the soil survey's MAIN component's wet layers: at Hudsonville (Spinks 50%, none listed)
  it sees no water table, where Fern (25%) lists 54 cm. Central Grand Rapids and Rockford fall on "Urban land" units
  with no water table at all.
Owner, 2026-10-31: read the soil as finely as possible (built: H62); well records only if they are available in most
places (they are not: Wellogic is Michigan's, USGS's national levels near the lots are single readings from 1950-74),
so no wells; more on streams and flood plains (H63).

### H62. Each soil of a map unit in its own place (water session, 2026-10-31)

The owner: "if we're not reading the soil as granularly as possible, we should." The soil survey maps units, each a
mix of named soils by percentage with no map of which lies where (Spinks-Fern complex: Spinks 50%, well drained, no
water table; Fern 25%, somewhat poorly drained, wet from 54 cm; minor soils). The balance took the unit's main soil
for all of it, so a lawn on such a unit never saw Fern's water table. Now (lib/soilplace.js) each unit's described
soils are placed by the topographic wetness index of the USGS 3DEP 10 m ground 600 m round the lot -- the hillside
reading's own ground, now fetched beside the lidar: across the unit's own ground in that window, the driest soil (by
drainage class, then its water table) takes the driest share of the cells, and so on, each its percentage in the
survey; each lawn cell takes the soil its wetness falls to, with that soil's own layers, intake, hydrologic group,
drainage and month-by-month water table in the balance. Where the survey maps "Urban land" (no soil described) the
nearest unit in the window with soils lends them, placed the same way. Without the 10 m ground or the window's soil
map, the main soil as before. The soil reader now keeps every soil's own water table, minor soils included (it read
the major soils' only). The soil card lists each placed soil with its share of the lawn.

Tests (soilplace.test.js, plan.test.js): on made-up ground a 25% wet soil takes 25% of the unit, along the valley; a
unit's two soils get their own cells, water table and water holding in the plan; urban land borrows its neighbour's.

**On real ground** (live survey and 10 m ground; 120 m circles at public points):

| | before (the main soil) | placed |
|---|---|---|
| the owner's lawn: Filer loam, 2-6% (Filer 90%, Capac 6% wet from 15 cm, Parkhill 2% wet from the surface) | Filer | Filer, all of it: none of the lawn lies in the unit's wettest 8% across the window |
| Hudsonville area (42.87, -85.86): Spinks-Fern and Brems-Spinks complexes | Spinks; Brems | Spinks 37%, Fern 17%, Brems 20%, Tekenink 13%, Covert 5%, Thetford 3%, Capac 3% |
| 42.90, -85.80: Boyer loamy sand with a gravel pit unit | Boyer; the pit unit with no soil | Boyer 98%, Spinks 2%; the pit borrows Boyer's soils |

Not checked against a soil pit on a lawn (S18).

### H63. Streams and the flood plain against the lawn's own ground (water session, 2026-10-31)

The owner: "I do think we need more data about streams and flood plains. It seems like there should be more data about
elevation regarding ground water, but I don't know where we'd find that." Where groundwater meets the surface its
height IS measured: a stream that flows all year runs at the water table, and under rising ground beside it the water
table stands at or above the stream's level. So the lawn's height above the nearest perennial stream's water is an
upper bound on the depth to the water table there. Built (lib/streams.js; a card "Streams and the flood plain", on the
page only, after the hillside reading):
- The streams within 1 km from USGS NHDPlus HR (perennial, intermittent, ditch or canal; name; land drained), through
  the water site's own Worker (src/streams.js: asked up to three times, kept at the edge 30 days -- the service timed out
  at Rockford and Grand Rapids). The nearest stream's water from the USGS 10 m ground (its lowest within 15-20 m of the
  stream's nearest point); the lawn's height from its own lidar (median of its cells).
- FEMA's National Flood Hazard Layer (open to browsers): the zones over the lawn by share of its cells, and on studied
  streams the 1%-chance flood's water elevation (cross-sections and base flood elevation lines, NAVD88 like the lidar),
  between the nearest and the next nearest within 2 m of it (two streams' sections can both lie near: Hudsonville has
  613 and 640 ft sections within 1 km); the share of the lawn under it and the depth.
Tested on 30 m circles at public points (ground from the 10 m model, not lidar):

| | the nearest perennial stream | the lawn above its water | FEMA zone | the 1% flood's water | the lawn above it |
|---|---|---|---|---|---|
| Hudsonville area | unnamed, 176 m | 14.4 ft | X (minimal) | 626.8 ft, from sections 7 and 12 m away | 9.3 ft at its lowest |
| Rockford area | (stream map timed out: now cached in the Worker) | -- | X (minimal) | 694.6 ft, sections 39 and 52 m away | 3.7 ft at its lowest |

The owner's lawn (local build, its lidar): the Rogue River, 0.38 mi away and draining 650 km2, the nearest perennial
stream; the lawn's middle about 153 ft above its water (the river lies past the 10 m window, so its water is read from
USGS's point elevation service, 1 m there); an unnamed ditch 690 ft away, 24 ft below the lawn; FEMA zone X, so no
flood level is quoted (the river's sections lie 590 m off and 139 ft below: shown only in or by the flood plain, a
section within 150 m or an A or 0.2% zone over the lawn).
Not in the balance (S19). Not built yet: a stream gauge's level through the year (USGS's water data API answers
without a key) for lawns on a flood plain.

### H64. Placing heads in AR: the admin test page is built; not yet tried on a lawn (water session, 2026-10-31)

The owner, on a Galaxy S21 Ultra: after calibrating, "walk 25 feet, and then the dot is still 10 feet away... Drifting
in different directions that a simple offset couldn't fix" -- the GPS wanders by metres, which no one offset can
correct (TODO 10). Their idea: walk the lawn, point a crosshair at each head, tap, and a pin goes on the map. Built as
an admin-only page first, as they asked (water.<home>/ar?map=<id>; src/index.js turns away anyone else, even with the
site open):
- Chrome on Android's WebXR "immersive-ar" session (ARCore): hit-test says where the crosshair's ray meets the ground
  ARCore has found, in metres, in a level frame of its own (origin where the session began, heading wherever the phone
  pointed). No GPS at all.
- That frame is lined up with the map by references marked twice: tapped on the saved map's photo before going out,
  then aimed at and marked in AR (house or patio corners at ground level, a driveway corner, a mapped head). A turn and
  a shift, least squares over every reference (lib/ar-align.js, 2D Kabsch); AR's own scale is kept, and its ratio to
  the map's is reported as a check. Then each Place head is a pin on the map.
- Check points, marked on both but left out of the fit, measure the whole chain (photo, map tracing, AR); their errors
  are the page's result, with "Copy results" (no map id, address or coordinates in it).
- A new AR session forgets earlier marks (its frame is new); points and pins are kept on the phone per map; nothing is
  written to the map yet.
Tested in headless Chromium with a fake AR session (turned 40 degrees and shifted, the crosshair's ground point
jittered by up to 3 cm): two references 91 m apart on the owner's lawn, two check points 0-1 in off, a placed head
4-12 mm from its true place; test/ar-align.test.js (5) and the gate in site.test.js. That proves the arithmetic and the
page, nothing about a phone on grass: how close it lands outdoors is S20 until the owner's first walk.

### H65. The first walk with AR: drift, not the arithmetic; re-marking as you go (water session, 2026-10-31)

The owner walked their lawn with the H64 page (Galaxy S21 Ultra, Chrome), two references and three check points, all on
the east (front) side of the house: "accuracy was not terrible in the front yard, not great, but reasonable. I went
into the backyard though, and it was like 20 feet off... when I returned to the front, it was even more off than it
was when I first hit the checkpoints" -- a head placed on C1 landed on the driveway 6-8 ft away. "I think turning
around and walking long distances throws it off. Its difficult to turn 90 degrees or more without doing it kinda
quickly." Heads placed in the back landed on and beside the house. The shape of it (good where the references were,
worst far from them in walking, worse again on returning) is ARCore's frame drifting with the walk, not the fit:
the fit was exact for the two references, and a fixed fit cannot be right in the front at first and wrong there later.
The first walk's copied results (old page, before the changes below): R1 and R2 31.3 m apart on the photo, AR measuring
them 4.4% shorter (scale 1.0436), so each reference sat 0.65 m from fitting within 27 s of walking; check points C1
2.21 m, C2 1.53 m, C3 2.73 m off, all in the front, marked 2-4 minutes after the references. So the references
themselves disagreed by 1.3 m before any long walk: a reference misplaced on the unzoomable photo, a far aim on the slope, or AR's own scale -- two references cannot
say which. (Corrected: an earlier line here said R2 was at a tree; the owner placed every point on the ground, and every
reference, check point and head is to be taken as on the ground.) The page now
tests each reference against the others (where its mark lands when the rest line it up) and reports AR's distances
against the photo's (S21).
(The yard falls about 6 ft from front to back; that does not move a level reading by feet -- S21.)
Changed (lib/ar-align.js fitAt; public/ar.js):
- References can be marked again any number of times (tap one on the small map, then Mark; with everything marked, the
  next is the reference nearest the phone). The page keeps how far the phone has walked; each moment, each head and
  each check point is lined up by the reference marks the shortest walk from it, before or after, weighted
  1 / (1 + (d / 12 m)^2). Losing tracking adds 10 m to the walk; ARCore resetting its frame adds 1000 m (what came
  before counts for nothing). The HUD asks for a reference after 20 m (66 ft) without one.
- Each mark and head is an ARCore anchor where Chrome grants them, so ARCore's own map corrections move it; how far
  each anchor moved is in the copied results.
- Warnings: aiming at ground over 3.5 m (11 ft) away, turning faster than 90 degrees a second (the heading read from the
  camera and the phone's top edge together, so it holds when aimed straight down), lost tracking.
- The setup map zooms (pinch, +/-, wheel; drag to move round); the buttons sit a quarter of the way up the screen,
  clear of Chrome's full-screen notice along the bottom (the owner's screenshot), with a button to move them down.
Tested with a fake AR frame drifting 3 cm sideways and 0.05 degrees per metre walked (harsher than ARCore is said to
be): a back check 115 m into the walk 18 ft 5 in off before a back reference was marked, 1 ft 6 in after; the front
check on returning 33 ft off, 1 ft 1 in after re-marking R1; a head placed in the back 0.41-0.46 m off and unmoved by
the later front marks. test/ar-align.test.js (7). How it does on grass: the owner's next walk.

### H66. The second walk: AR measures about 4% short; the walk count was hand sway (water session, 2026-10-31)

The owner's second walk (the H65 page; Galaxy S21 Ultra, Chrome): three references R1-R3 each marked from 1.4-1.6 m,
R3 marked again at the end; five check points; one head placed seven times (the mapped heads beside it, placed by hand
earlier, are off and were ignored). Copied results:
- AR measured the references 3.6% shorter than the photo (scale 1.0359); the first walk 4.4% (1.0436). Every reference,
  tested against the other two, landed 1.7-2.0 m from its place: about equally, the mark of a scale error rather than
  one misplaced point (3.6% of the 30-70 m between them is 1.1-2.5 m).
- Check points: C4 0.01 m, C5 0.70 m, C1 1.23 m, C2 1.47 m, C3 2.56 m (C3 the farthest in the walk from a reference
  mark). No tracking lost, no frame resets, five fast turns.
- Anchors moved 0.19-0.67 m from where they were made: ARCore's own corrections are that large.
- The walk counted 508 m in ten minutes: the hand's sway counted as walking (every 5 cm move), so older marks lost their
  weight far too fast.
- The seven placings of one head were not in the copy (only a count). They are kept on the phone; the copy now gives
  each head's position relative to the latest walk's heads (no coordinates), so copying again shows the spread.
Changed (lib/ar-align.js fitDrift, pairScale; public/ar.js):
- The walk counts moves of 0.5 m or more. Old marks fall off as 1 / (1 + (d / 12 m)^4).
- AR's scale is measured between references marked one after the other (a nearly straight walk between them, 8 m or
  more apart), kept per phone over the last six walks, and held in the fit. Fitting it freely in the alignment was
  tried and soaked up drift (a fake 4% short AR with 0.9%-a-metre drift: check point 3 ft 8 in off became 10 ft 4 in).
- The turn comes from pairs of marks made one after the other (two references, or one edge twice a few steps apart),
  the shift from the marks nearest in the walk (fitDrift): a slide of the frame no longer reads as a turn of the lawn.
  A unit test: after a 1.7 m slide, one fresh reference puts a head 60 m away 0.11 m off, against 0.8 m and more for
  one rigid fit.
- Edges: two taps along a straight edge on the ground on the photo (driveway, sidewalk, patio, drawn on the photo's
  edge, not the lawn outline, which is a little fuzzy); in AR any spot along it is marked, and the fit keeps the mark
  on the line (across it only); an edge counts half a point.
- The setup no longer snaps to mapped heads (they can be off).
Fake-AR drive (AR 4% short): with no drift every check point within an inch and the scale found at 4.0%; with a steady
0.9%-a-metre slide the check points 1-5 ft off, bounded by the walk since the last reference and by that slide's bias
on the scale (5.4%). The test drift pushes one way always; a phone's wanders. The next walk says which this phone is.

### H67. One head placed seven times: half a metre from close by; one anchor carried a head 21 m (water session, 2026-10-31)

The second walk's seven placings of one head (copied again afterwards with the H66 page; positions relative to the
seven's middle, the walk's events matched by time):
- The last four, aimed from 0.4-2.6 m within 37 s after R3 was marked again: within about 0.45 m of each other.
- The first, placed about 5 minutes and much walking earlier (before R3 was marked again): within about 0.5 m of them.
- One aimed from 4.2 m: 2.2 m south of the group.
- One aimed from 0.7 m: 21 m off. Not the fit: check point C2, marked seconds later with the same marks around it, was
  1.5 m off. The only thing that moves a placed head is its ARCore anchor (a head followed its anchor), so ARCore carried
  that anchor about 20 m -- most likely the plane it was made on was merged or re-found elsewhere. The references'
  anchors moved 0.19-0.67 m that walk.
How close those placings were to the head itself is not measured (the mapped head beside it is known to be off).
Changed (public/ar.js): an anchor that moves more than 1.5 m is ignored (the reading as made is kept, and the copy says
so); placing a head from farther than 3.5 m takes a second tap within 3 s; the copy gives each head's anchor shift.
Fake-AR drive: an anchor moved 20 m left its head where it was placed and logged the jump; one moved 0.3 m moved its head
0.31 m; from 16 ft the first tap only warned.

### H68. "You are here" from the lidar: Chrome gives the depth; built; on the owner's lot in simulation (water session, 2026-11-01)

The owner: "arcore builds a 3d space using the camera right? And thanks to 3dep, imagery, and lawn traces, we have a
virtual 3d map of lawns... So can we compare features of the arcore space with our own 3d map to place one on top of
the other?" -- and it has to be "easy and faster than just manually placing the dots".
- The sensor check (the owner's phone, Chrome 156, indoors, 2026-11-01): Chrome granted depth-sensing (52 of 53
  frames with a depth picture, 0.32-3.31 m in a room), camera-access (every frame read, 864 x 1920), plane-detection,
  anchors. The phone has no lidar sensor: ARCore's depth is from the camera's motion.
- Built (lib/ar-lidar.js; public/ar-lidar-worker.js; public/ar.js): the lot's 3DEP cloud (the shade map's kept cloud
  and shift) gridded at 0.25 m in a worker: the bare ground, and what stands at chest height (lidar points 0.25-2.5 m
  above the ground, and the house's walls: its roof found by the water map's own rule -- tall, no ground return, 80%
  single echoes -- pulled in 0.5 m for the eaves, its outline). In AR, the depth picture four times a second as points
  round the phone (to 8 m), kept on a 0.2 m grid, sorted into ground and standing (0.4-2.4 m up). Every 1.5 s the
  last 25 m of the walk's points go to the worker, which searches turn and shift (from GPS with any turn at first, then
  from the last fix) for where the standing points land on the solid cells and the ground follows the lidar's shape;
  truncated costs; a fix only when at least half the standing points land and no clearly different place fits within
  25%. A fix stands for 20 m of the walk; heads and check points use the fix nearest them in the walk. References are
  optional; the phone's scale held as before.
- The owner's cloud (Kent County 2016) is thin: 28,692 points over the lawn and 20 m round it, about 3 a square metre,
  classed only ground, unclassified and noise (no buildings, no trees) -- which is why the roof rule was needed.
- Simulated on the owner's lot (scratchpad only; optimistic: every solid cell within reach seen, no occlusion, the lidar
  as the world; the phone's frame turned at random, 4% short, GPS 8 m off): from 80 random spots on the lawn, each a
  6 m walk, reach 8 m and 30 standing points wanted: 39% fixed, every fix within 2 cm, none wrong; the rest too far
  from anything standing (48) or ambiguous (1). With 6 m reach 33%.
- tests: test/ar-lidar.test.js (7; a made-up lot: from a GPS guess 8 m off and any turn, 15 cm or better; a straight
  fence alone refused). In the browser (fake depth): the cloud read and gridded in 2 s; a fix asked and answered
  (refused: a fake wall round the phone fits nowhere in particular).
Not known: how it does with a real depth picture on grass -- the depth's noise at 5-8 m, things the 2016 lidar does not
have (new fences, cars, people), and leaves on trees flown bare. Check points will say.

### H69. A lawn wet weeks after rain in a dry month: groundwater, and why the map does not show it (water session, 2026-11-01)

The owner, of a customer's lawn in Kent County (address kept out of the repository) and several neighbours east of it
on the same side of the road: the back lawn "really really wet" in late October, a dry month, no watering all month,
weeks after the last rain; the water map's balance showing only a small surplus. Read from the free sources (this
session, scratchpad; the geocoder matched the street, so the point may be a few lots off):
- Soil survey: Glendora loamy sand at the point -- poorly drained, hydric, a flood-plain soil, a water table at 15 cm
  November-June and NONE listed July-October; round it Ceresco (46 cm, Sep-May) and Cohoctah (15 cm), flood-plain soils.
- Water: an NHD ditch or canal about 20 m away; a 7.5-acre excavated pond (NWI PUBHx) about 100 m; a 20-acre emergent
  wetland about 340 m; Buck Creek (perennial) 640 m.
- Kent County's regional water-table contours: 700 ft at 190 m, 690 ft at 330 m, rising to 730 ft within 1.4 km.
- Wellogic: 175 records within 1.5 km; shallow drift wells 250-450 m off found water 1-9 ft down when drilled
  (ground 691-702 ft).
- Lidar (Kent 2016, 2 m ground): the point at 704 ft on a raised edge; the ground falls 6-8 ft within 40-60 m to the
  east, south-east and south, onto a valley floor at 696-697 ft; the pond's edge at about 688 ft, 87 m away.
Why the map shows nothing: the balance takes the water table from the soil survey's monthly calendar, which for
Glendora has none in July-October; and it treats a water table only as stopping drainage, never as supplying water
upward. A lawn fed from below cannot appear. What feeds it is SPECULATION (S23).

### H70. The water table under each square metre, water rising from it, and seeps: built and checked against wells (water session, 2026-11-01)

The owner: "Yes build all 3. We're really trying to make this as true to life as possible" -- the height above the
nearest water, water rising from a shallow water table into the roots, and seeps (after the wet lawn of H69).
Measured first (scratchpad; Wellogic static levels as a check only, never an input -- they are Michigan's alone):
- 11 public areas in Kent and Ottawa (Hudsonville, Rockford, central Grand Rapids, Byron Center, Kentwood, Lowell,
  Cedar Springs, Allendale, Sparta, Caledonia, Grandville), 1.5 km round each: the 3DEP 10 m ground, NHDPlus HR streams
  and waterbodies, NWI wetlands (outlines simplified to about 3 m -- the service answers 500 to full outlines for a
  hundred wetlands), and shallow wells (60 ft deep or less, not flowing, a static level 0-100 ft): 227-241 wells.
- Height above the nearest water down the flow path (HAND) against the measured depth to water: rank correlation 0.56-
  0.59 (the wetness index the map used before: 0.01-0.02). Best fits: depth = 2.4 + 0.48 x HAND (MAE 1.74 m, 43% within
  1 m) and 2.25 x HAND^0.50; a constant does MAE 2.18-2.23 m, 28-31% within 1 m. The national stream lines sit 10-30 m
  off the 10 m ground's groove, so the water is burned 5 m into the ground for the routing (the wet lawn's path ran
  174 cells past Buck Creek without touching it).
- The water level round each point instead (the mapped water within 1 km, inverse-distance weighted): depth = 2.4 +
  0.52 x (height above it), MAE 1.71 m, 47% within 1 m; the same information, but it also sees a pond to the side,
  which a flow path does not.
- Both say the water table rises about half as fast as the ground (0.48-0.52 m a metre). Both put it about 2.4 m
  deeper than that even at the water: the drillers' level in a well screened 10-18 m down, deeper than the water table
  near the surface where water soaks down. So the RATE is taken, not the depth.
Built (lib/groundwater.js; analyse.js fetches the water beside the lidar, through src/streams.js's cached route, now
with &layer=bodies and &layer=wetlands; plan.js; balance.js; a card and a "Water table" map view):
- The water: NHD perennial streams and rivers, lakes and ponds, NWI lakes, rivers, open-water ponds and wetlands
  flooded most of the year hold it all year; NWI seasonal wetlands, intermittent streams, ditches and canals (county
  drains can run dry in late summer) in the wet half; the ground's own channels for the routing only.
- Each lawn square metre: the water levels round it (all of it; the permanent alone); its April depth half its lidar
  height above the first, or the soil survey's listed depth if shallower; each month 0.75 m deeper by a cosine from
  April to October (shallow wells swing 0.3-1.2 m, H61), but never past half its height above the permanent water;
  any month the survey lists shallower, the survey.
- The balance: that depth sets the month's drainage block (it was the survey's alone), and each day water rises into
  the roots by FAO AquaCrop's capillary rise for the slowest soil layer between them and the water table
  (research-caprise.md: CR = exp((ln z - b)/a), four soil classes by Ksat, clamped to each class's range, clay's to 35
  mm/day), no more than refills them, shutting off as they wet (1 - w^16), none on a draining day. A water table in
  the roots fills them; one within 5 cm of the surface keeps them soaked (a seep). The schedule waters less there.
- The wet lawn of H69 (scratchpad; its valley floor, Glendora): the water table 6 in down November-June and only
  2.5-3 ft in September-October (the pond and the water round it hold it up), able to lift 7-13 mm a day into 6 in
  roots in October against the grass's 1-1.5 mm: kept wet from below whatever the rain. Without the survey's wet
  listing it comes out nearly the same. On the raised edge above it: 4-6.5 ft, 0.4 mm a day.
- The owner's lot (local build, live sources): about 12 ft down at the highest, deeper than 13 ft most months; the
  nearest year-round water 411 m away; under 1 mm a year lifted.
- tests: test/groundwater.test.js (6: NWI codes; the water on a made-up ground and the height above it; the levels; the
  months; AquaCrop against the research note's table; in the plan, a lawn over a 40 cm table lifted water and less
  short of it).

### H71. Water perched on a slow layer: what the soil survey holds for it (water session, 2026-11-01)

The owner: apply the surface's pool-or-flow-downhill rule to the layers below -- where water drains through one layer
faster than the next accepts it, it builds up on the boundary and flows downhill along it -- and estimate the slow
layer's shape across the lot (clay 6 ft down at the top of a hill, 2 ft at the bottom). Researched first
(research-perched.md, a research agent; live Soil Data Access queries by it):
- Kent County's soil survey has NO restrictive-layer rows (corestrictions); Ottawa has 8. In West Michigan a slow
  layer has to be read from the horizons' own conductivity.
- Of the 107 distinct major soils of Kent and Ottawa, 27 drop at least tenfold in Ksat from one horizon to the next, 11
  of them to 1 um/s or less (NRCS "moderately low" or slower).
- No SSURGO table says whether a water table is perched or apparent (cosoilmoist has depths and Dry/Moist/Wet/Frozen
  only); the Official Series Description text does (Allendale: "The water tends to perch at the interface between the
  sandy and clayey materials"), readable from NRCS's public repository.
- Wellogic's logs are too coarse for a layer 1-2 m down: the first logged interval is a median 15-20 ft thick, and
  drillers call loam till "clay" (round Allendale the median log puts clay at 15 ft where the survey says 86 cm).
- The published method that fits a daily 1 m grid: a layered bucket with the perched water routed cell to cell along
  the top of the slow layer (the Soil Moisture Routing model, Frankenberger et al. 1999, built for soils over
  fragipans), solved as a linear reservoir (stable at any step); Boussinesq and HYDRUS as the checks, not the model.
- Lateral travel above a slow layer on lawn slopes (1-8%), by Jackson's travel-distance formula on West Michigan soils:
  under 1 m for most, 1-3 m for a sandy loam over clay, 2-17 m for sand over clay (8-66 m with hillslope conductivity
  4 x the survey's). Seventeen published hillslopes: about 1 m to a few hundred, most under 25-50 m. On most lawns
  perched water pools in place and leaks down; sand over clay moves it far.
Not built yet: waiting on the owner's go.

### H72. Build-up at a layer boundary, and fine soil over coarse: what the survey holds (water session, 2026-11-02)

The owner: minerals and organic matter that collect where a fast layer sits on a slow one slow the water further --
does the survey hold it? And: does a slow layer under flat ground keep the soil saturated for long? (It does, in the
H71 design: on flat ground the perched water leaves only down through the slow layer and up through the grass.)
Researched (research-interface.md, a research agent; live Soil Data Access queries of Kent MI081 and Ottawa MI139):
- The survey names these layers: horizon suffixes (chdesgnsuffix: t clay, h organic matter, s iron and aluminium, m
  cemented, x fragipan), numeral prefixes for a change of material (2Bt), and "E and Bt" / "E&Bt" for clay bands
  (lamellae). About half the mapped area of both counties (Kent 49%, Ottawa 46%) has only unnamed H1/H2/H3 horizons.
- Where a band is genuinely slow the survey already gives it its own low Ksat; where it does not, it mostly does not
  matter. Ksat of the horizon above over the named one: clay bands (n 67) never 10 x (at most 6 x); Bs/Bhs without
  cementing (78) equal in 97%; cemented ortstein (Bhsm, 4) 10 x or more in 3 of 4 (Saugatuck 0.5 under 50 um/s); B/E,
  E/B (74) a median 2.5 x. At the 80 changes of material Ksat drops 10 x or more at 29.
- Measured: ortstein 0.0085-1.42 um/s in place (Florida, 13 tests); Michigan's Saugatuck ortstein 10-30 cm thick over
  75-100% of each profile (Mokma et al. 1990). No measured Ksat found for iron crusts (placic), clay bands or clay skins.
- Kent has no restrictive-layer rows; Ottawa's include Ortstein (Saugatuck, Jebavy), one of which gives the cemented
  horizon the sand's 282 um/s.
- Fine over coarse (a capillary barrier): by the class-average water curves, every finer class over sand or loamy sand
  breaks through at only 10-18 cm of suction; 10-20 cm of loam over sand holds about 22-40 mm more than the survey's
  field capacity, roughly doubling that topsoil's available water. Native cases in the two counties sit 76-109 cm down
  (2-3% of the area strictly, 7-10% loosely); a lawn's own topsoil or sod over sand is in no dataset.
Built (owner, 2026-11-02: "Yes build it"): H73.

### H73. Water perched on a slow layer: built (water session, 2026-11-02)

lib/perched.js, in the daily balance (lib/balance.js) and the plan (lib/plan.js); test/perched.test.js (7 tests).
The design is research-perched.md section 5 (the Soil Moisture Routing model's perched store, Frankenberger et al.
1999) with research-interface.md's band and barrier:
- **Which soils.** A horizon at 1.0 um/s or slower and at most a tenth of the fastest above it; else a restriction row
  (fragipan, ortstein, densic...) or a cemented horizon (an m suffix) the survey gives no slower Ksat, as a thin band
  (ortstein 0.5 um/s over 10 cm, R 2.3 days; fragipan 1 mm/day). Clay bands in sand (E and Bt), Bs/Bhs without the m,
  and a plain change of material add nothing.
- **The store.** What drains out of the roots goes into a store on the layer at the survey's own rate down to it
  (the drainage class's factor is dropped there: it already held the perching). Each day, uphill first: down through
  the layer by Jackson's L = (h + C) / R (none where the water table already stands above the layer's base, or the
  week's mean temperature is at or below 0 C); sideways along the layer's filled surface as an exact linear
  reservoir, a = K S / (phid L), to the lower neighbours by slope; what the room between the roots and the layer
  cannot hold up into the roots, then out at the surface (a seep, which runs on as surface water the next day).
  Water rises from perched water into the roots by AquaCrop's rise, as from the water table, from whichever is nearer.
  The survey's wet months no longer stand in for the water table over a slow layer (the store holds that water).
- **The layer's shape.** The soil's depth plus beta times the ground's height above its 40 m average (smoothed at
  5 m first): deeper under rises, shallower under hollows; beta from the survey's range of depths for that horizon
  (low to high against four standard deviations of the ground's relief over that soil), else 0.5.
- **The survey as the check.** Where the survey's wet months put water above the slow layer, the layer is held to
  the rate that would keep perched water at the survey's depth under those months' mean surplus of rain over the
  grass's use (K = surplus x C / (h + C)); never faster than the survey's own Ksat. This is the calibration the
  research note named as the check ("never perching there means K_L is too high; it is the least known number").
- **The capillary barrier.** The 4 in loamy topsoil put on a soil whose top is sand or loamy sand: +2.2 mm per cm of
  topsoil (22 mm) on its available water, and no water rises across it.
Measured on the page (the local build, the live sources):
- The owner's lot: no slow layer. Filer loam is slow all the way down (Ap 1 um/s over 0.55 um/s), a contrast of 2,
  not 10; its 1% Metea inclusion would perch (2Bt2 at 81 cm) but is not placed on the lawn. Unchanged plan.
- The wet lawn (S23): of its map units only Rimer loamy fine sand perches (clay at 81 cm, 0.91 um/s,
  79 mm a day). The survey records Rimer wet at 53 cm January to April, which at 79 mm a day could never happen; the
  check slows it to 1.2 mm a day. Perched water then peaks about 22 cm down in late winter and stays below the roots
  in the growing season. Rimer is 1.3% of the test window there; most of it is Glendora (sand, no layer).
- A layer passing the survey's 0.5-1 um/s (43-86 mm a day under its own weight) perches water only under storms and
  snowmelt; daily rain never builds it. Perching through a season needs a layer near 1 mm a day (a fragipan), or the
  survey's wet months to say so.
- Uniform loam, sand, and the owner's Filer: no store, and every earlier test unchanged (plan 25, groundwater 6).

### H74. Soil moisture readings in the field: the page and the store (water session, 2026-11-02)

The owner: "I tap a location button, it pulls my gps to see which property I'm at (and I can move the pin if needed),
all that's loaded is the aerial imagery... tap a dot, then it prompts me for the reading... Then later we can run the
simulation and see how it holds up." Built: /moisture (public/moisture.html, moisture.js), the admin only. The phone's
position finds the county property line (Lawn Mapper's /api/parcel) and a saved map on it if any; one Mapbox photo round
the line; drag, pinch or the buttons to move and zoom; a tap asks for the reading; a visit is kept on the phone until
saved, then in the water database (moisture_visits, moisture_readings: the parcel number and the points, never a
street), saved again whole each time. Earlier visits' spots come back as grey rings; reading one again keeps its spot id,
so a spot can be followed from visit to visit. Each visit also keeps the meter, what it reads, the probe's depth and
the last two days' rain or watering. Workflow task "moisture" prints what is kept, visits #1, #2..., numbers only.
Checked in a phone-sized browser with a made-up position (find, three readings, save, a new visit re-reading a spot,
a reload bringing back an unsaved reading) and in test/site.test.js (the routes and the admin-only gate).
The meter (a research agent, 2026-11-02): no hand meter under $50 reads calibrated water content; the Ecowitt WH51L
(about $40, dielectric, its own display) reads a relative 0-99% from its counts between air and water, +/-5%. Its
readings are a ranking, wetter or drier, unless set against oven-dried cores; the comparison with the model is to be
done on ranks (which spots are wettest), not on percentages. The page's default unit is that relative scale.

### H75. The stress line moves with the week's use and the soil (FAO-56's p adjustments): built (water session, 2026-11-02)

The owner, after asking whether grass "suffers under 40% moisture": yes to FAO-56's adjustments (PARAMS-SOURCES 2b).
lib/balance.js: each day p = p_soil + 0.04 (5 - ETc), held to 0.1-0.8, ETc the cell's past-week mean (ET0 x Kc x
its etFactor); p_soil = p_table x 1.075 for sand and loamy sand, x 0.925 for clay, silty clay and sandy clay (FAO's
5-10% taken at 7.5%), by the root zone's top layer. The zones' depths after a run read p at 5 mm/day.
PARAMS.pAdjust switches it. test/plan.test.js: 0.40 at 5 mm/day, 0.32 at 7, 0.50 at 2.5; 0.43 sand, 0.37 clay.
On the owner's lawn (the page, ten years): the year's watering, lawn-weighted, 7.12 -> 5.96 in (-16%); July
waterings 7.07 -> 6.12; the sunniest zone's July unchanged at 10. Zones 3 -> 4 (shares 0.53/0.27/0.21 ->
0.39/0.27/0.06/0.28). Days past the line, planned 3.3% -> 4.1% of the season; rain alone 38.7% -> 32.4%. Why it
mostly LOWERS watering here: Michigan lawn use is mostly under FAO's 5 mm/day reference point (shade, the owner's
Kc), so p sits above 0.4 most days; it falls below 0.4 only on hot, sunny weeks in open lawn. Not measured: the
moisture readings (H74) are the check.

### H76. The first moisture readings against the model: rank 0.31 over 27 lawn spots, p about 0.11 (water session, 2026-11-04; corrected the same day)

One visit, the owner's lot, the evening of 2026-11-03: Ecowitt WH51L, the meter's own 0-99 scale, 3 in deep after
a knife slit, 27 spots; the owner waited for each reading to refresh, zeroed between spots, and reports no air gaps
(so the readings are taken as sound). The visit's note: no real rain for weeks, the grass evenly green. Readings
16-64, SD 11, far wider than the meter's +-5%, so the spread is the soil's, not the meter's.
THE CORRECTION. The first run (the morning of the 4th) read each dot off its 1 m grid cell and called 4 of 27 "not
lawn". The owner: "Zero spots were in beds, all were on traced lawn", one (#27) put 2 in onto the driveway by
mistake. Checked against the traced polygon itself in plain lng/lat: 3 dots fall outside it, by 0.06, 0.45 and
0.40 m, and a shift of 0.6 m east puts 26 of 27 inside. The dots were placed on Mapbox's photo; the lawn was traced
on the county photo; the two photos sit about half a meter apart here (speculation as to which is right). The
check now judges "on the lawn" by the trace with a 0.6 m allowance and takes the model as the mean of the lawn
cells within 1 m of the dot (else the nearest within 2 m); the readings page now shows the photo the map was traced
on with the trace drawn over it, and records which photo the dots went on (placed_on).
THE RESULT, corrected. The model: the page's own plan (public/app.js moistureCard, lib/plan.js snapshots), rain
alone (no sprinkler in the record), root zone 203 mm, the root zone's water over field capacity on 2026-11-03:
0.40-0.89. All 27 on lawn. Spearman rho, reading against wetness: 0.31 (permutation p 0.11, 20,000 shuffles);
leaving any one spot out, 0.23-0.38; without the two dots whose model came from a lawn cell 1.1-1.2 m away, 0.27.
Against the peak month's watering need instead (sun, trees, slope) 0.14.
By watering area: area 1 (open lawn) n 7, reading mean 39.1, model 0.49, within-area rho 0.40; area 2 n 11, 40.0
against 0.63, rho 0.61; area 3 (the shaded part, the least watering) n 9, 38.8 against 0.77, rho 0.55. So the model
ORDERS spots within an area fairly well, and gets the areas' order wrong: it has the shaded part much wetter than
the open lawn (0.77 against 0.49) where the meter has them level (38.8 against 39.1). The model's nine wettest
spots (0.75+) read a median 38; its eleven driest (under 0.60) a median 36.
What it does not show: timing (one visit), the root zone below 3 in, or summer. A weak positive with one specific
mismatch (S26). The readings came out through the key-gated export (src/moisture.js); the comparison ran in the
sandbox on the page itself; no place is written here.

### H77. Roofs read from the shared tree-versus-building rule (water session, 2026-11-04)

The owner: "Yes" to reading the shade map's roofs from public/shade/structures.js, the rule's one home (CLAUDE.md,
"One way to read lidar"), and no re-measure on the Chesapeake squares ("you don't need to check against
Chesapeake"). lib/roofs.js shadeRoofs now calls structuresFrom directly (before, the same rule reached it through
seasonal.js seasonalCanopy, so its BUILDING cells are unchanged) and adds the rule's low STRUCTUREs (sheds, walls,
stone bins: hard surfaces that shed rain). The scoring tools' parts (flat, solid, evergreen) still run the shade
map's seasonal pass. Not re-scored, by the owner's word; H32's IoU 0.74 was for the union before this.

### H78. Tree trunks from the lidar: built, not yet measured (water session, 2026-11-04)

The owner: "Yes let's do tree roots. A pre requisite to that is knowing where tree trunks are. Can you interpret
where trunks are without changing anything on the shade map's side?" Yes: lib/trunks.js reads the shade map's own
crown finder (shade/crowns.js, linked unchanged: local maxima of the pit-free canopy height model on the columns
the shared rule does not call built, flooded downhill) and adds what it does not look for, the STEM under the
crown: returns 0.5-3 m over the ground (and under 0.4 of the crown's height) inside the crown's columns, counted
in 3 x 3 m blocks. A block of 3 or more whose returns stand within 1 m RMS of each other is a stem and the trunk
is their mean; without one the crown's top stands in (marked 'top'). A crown may hold several stems 3 m or more
apart, each at least half as strong as the first, at most one per 25 m2 of crown (a wide leaf-off crown is often
two or three trees the canopy model cannot part); the crown's area is shared among them.
ON THE OWNER'S LOT (Kent 2016 cloud, flown 2017-11-27, leaf-off, the page's whole analysis box of about 250 x
170 m): 287 crowns; one stem per crown found 198 of them a stem, 33 of the 34 crowns within 35 m of the house
(a leaf-off flight sees under the crowns); with several stems per crown, 528 trunks, 437 from stems, 75 within
35 m of the house (84 before the 25 m2 cap). Where a stem was found it stands a median 5.0 m (quartiles 3.0-7.7)
from the crown's top, which is how far a top-only trunk would have been wrong by on this flight. UNMEASURED: 75
trunks in 70 x 70 m is a wood's density; shrubs, fence posts and low branches under crowns pass the stem rule too,
and the readings page's trunk marks (moisture_marks; the owner marks the trunks on the lot) are the ground truth
the water map's card scores it against (nearest found trunk per mark). H32's crown-top score stands as the floor.
Tests: test/trunks.test.js on made-up clouds (a stem found and placed within 0.7 m; a tree without one placed at
its top within 1.5 m; a roof is no tree; two trees the canopy model merges give two trunks sharing the crown).
Under CLAUDE.md "One way to read lidar" this rule goes to the shade session to adopt once it is measured, and the
water map imports it back from there; nothing on the shade map's side changed.

### H79. The trunk finder against the owner's 7 marked trunks: 7 of 7 within 2.1 m, after a rule fitted on them (water session, 2026-11-05)

The owner marked 7 trunks on the readings page (on the county photo the lawn was traced on; one visit of marks
alone). Scored against lib/trunks.js on the owner's lot (Kent 2016 cloud, leaf-off), nearest found trunk per mark:
- As built in H78: 1.1, 1.6, 7.1, 11.4, 1.2, 1.6, 0.9 m; median 1.6, 5 of 7 within 2 m. The two misses: the stem
  picked stood 7.8 and 8.9-12.6 m from its crown's top, out toward the crown's edge, where nothing was marked; the
  marked trunks stood 2.1 and 3.8 m from the top. The crown's top alone would have given 1.1, 2.1, 2.1, 3.8, 2.6,
  4.9, 0.9 (median 2.1, 2 of 7 within 2 m): the stem helps where it is near the top.
- Every stem 4.6 m or more from its crown's top matched no mark; the matched ones stood 1.6-3.4 m from it. So a
  stem now counts only within max(3 m, 0.4 R) of the top: 1.1, 1.6, 2.1, 1.4, 1.2, 1.6, 0.9 m, median 1.4, 7 of
  7 within 2.1 m. FITTED ON THESE 7 MARKS: not yet checked on any other lot or marks.
- Marks 5 and 6 are two trunks 2.4 m apart under one crown; one found trunk stands 1.2 and 1.6 m from them, so
  the finder sees one tree there (6 trunks found for 7 marked).
- Over the whole analysis box 326 trunks (185 from stems), from 528. Inside the marks' own box (+5 m) 22 found
  trunks against 7 marks: if the owner marked every trunk there, about two-thirds are false (shrubs, posts, low
  limbs); not known whether every trunk there was marked. Asked.
For the tree-root draw this is enough: its disc runs to about twice the crown radius (H40), 10-20 m here, so a
1-2 m error in the trunk moves its edge little.

### H80. The heat view; and the live plans ran WITHOUT the shade from 2026-11-04 midday to 2026-11-07 (water session, 2026-11-07)

THE SHADE WAS OFF. Commit 881aa60 (2026-11-04, passing the summer photo's green to the shade map's light worker)
read `r.green` inside analyse.js lawnLight, where no `r` exists; the ReferenceError was caught by the shade step's
retry and the plan went on "taken as in full sun" with only a line in its trouble list. Every water plan opened from
then until this fix (site.green, set beside site.cloudSeason) had no trees, buildings, sky view, fences' heat, tree
cooling or yard wind. Found while building the heat view (its sun term was 0 everywhere). The trouble line now names
the error. The 2026-11-04 readings check (H76: rho 0.31) and the trunk scores (H79) were run before it or do not use
the shade, and stand.
THE HEAT VIEW (owner: "a view that represents the overall push and pull of the various factors that affect soil
temps and air temps"), lib/heat.js, test/heat.test.js: no new physics, a read-out of the balance's own terms for a
typical day of a chosen month (the ten years' days of it), each lawn square against open lawn: sun (visible and
near-infrared through what stands over it, less turf's reflection), sky (FAO-56's net longwave, in proportion to the
sky not seen), fences (H49), paving (S8's edge heat as the energy of the extra water it drives off), net; the night
loss to the sky as the spot's own; and the air's afternoon cooling from trees (H43). On the owner's lot in July:
the open lawn absorbs 200 W/m2 of sunshine (24-hour mean) and loses 39 W/m2 to the sky; across the traced lawn the
sun term is a median -52 W/m2 (5th-95th -159 to -20), the sky +12 (+5.9 to +30), paving 0 (to +6.1), net -38 (-129
to -13); the air -0.3 C (-0.5 to -0.2). October: sun -23, sky +8.9, net -13 W/m2. So on this lot no square of lawn is
open lawn: the trees round it take more sun than they keep heat from the sky, every month shown.
NIGHT COOLING (the owner: "if nighttime cooling from radiation is not affected by cloud cover and humidity, it
should be"): it is, through FAO-56 eq. 39 (vapour pressure and the day's sunshine against a clear day's); the test
checks it falls in damper air and under cloud. Its limit: night cloud is read from the day's sunshine, not measured.

### H81. Sun-facing slopes, pavers, and cooling from any shade (water session, 2026-11-07)

The owner: "Add all of the missing things, wind, how wet the ground is, angled slopes to and away from sun, pavers"
and "we've been treating tree cover as an air cooling trigger. But I feel like it should really be any shade".
- SLOPES. The shade map's beam share is against open, level ground and angles the sun onto the ground's own slope
  (rays.js beamShare: over 1 facing the sun, under 1 facing away). balance.js radiationModel held it to 1, so a
  slope facing the sun got no more than flat open lawn; it now keeps up to PARAMS.beamMax 1.6 (slopes facing away
  were never held). The sky view stays at most 1.
- PAVERS (kind 4) now count beside paving and walls for the edge heat (S8).
- ANY SHADE. canopyAround counts the shade map's buildings and low structures with its crowns, within 30 m, held to
  1 (PARAMS.coolFromAnyShade; S27: Ziter's 1.3 C was measured against canopy only).
On the owner's lawn (the page, ten years, the shade in): the year's watering, lawn-weighted, 6.00 -> 6.01 in; July
waterings 6.28 -> 6.35; zones 3 -> 4 (shares 0.39/0.34/0.27 -> 0.38/0.28/0.06/0.28). Small: the lawn is mostly flat
and its shade was already mostly trees. test/plan.test.js: a 1.3 beam kept, 0.7 kept, 2.5 held to 1.6; a building
cools the air beside it, not by canopy alone.

### H82. The surface temperature: an estimate, built, unmeasured (water session, 2026-11-07)

lib/heat.js surfaceOfMonth, on the Heat view: Ts - Ta = (Rn - G - LE) / (rho cp / ra + 4 e s Ta^3) at a sunny
afternoon's peak and before dawn of a typical day of the month; Rn from the square's own sun (its slope, through
what stands over it), sky view, fences and paving; G 0.1 Rn by day, 0.5 Rn by night (FAO-56 hourly); LE by
Priestley & Taylor (1.26) cut by the plan's Ks, kept watered (1) or rain alone (each square's mean Ks that month
from the ten-year run without sprinklers, stressByMonth); ra = 208 / u2, u2 the month's mean open wind times the
square's own share (H50), at least 0.5 m/s. Test (heat.test.js): watered open lawn 0.7 C over 28 C air; the same at
Ks 0.3, 43 C; a sheltered square hotter by day and colder before dawn; shade cooler by day, warmer before dawn.
On the owner's lawn, July: air 81 F; afternoon surface kept watered 81-83 F (5th-95th of the lawn), rain alone
81-102 F (median 93), the open east lawn hottest; before dawn 59-61 F against 62 F air. Its lawn wind 20-60% of the
open (median 45%); with rain alone the grass keeps up 64-100% of its water use in July (median 78%). NOT CHECKED
against any thermometer (S28).

### H83. Trees drink from the lawn, centred on their crowns: built (water session, 2026-11-09)

The owner: "Do we even need trunks? It's really the canopy that matters, right?" -- agreed: the root draw centres on
each crown's middle; the trunk finder (H78, H79) is shelved, not deleted, and not offered to the shared rule.
lib/treeroots.js builds research-trees.md's proposed model as written (every parameter SPECULATION, S29): a tree's
day T = K_t x ET0 (capped at 5 mm) x crown area, K_t 0.4 broadleaf, 0.5 conifer (most of the crown's columns the
shade map's evergreen); f = 0.4 of it from the turf's root zone; spread as a cone to 2 crown radii from the crown's
middle, shared over the cells that are not buildings and taken from lawn and other ground only; broadleaf by the
shade map's leaf calendar (its share of leaves out that day), conifers on days the soil is not frozen; cut by the
cell's Ks. The crowns are the shade map's crownsOf on the water map's own structures pass (to-do 27 moves it to the
shade map's model file). simulate adds it after the turf's own use (tot.tree).
On the owner's lawn (ten years, as watered): 287 crowns over the analysis box; 80% of the lawn within some crown's
reach; the lawn's draw a median 25 mm a year (1.0 in), its thirstiest tenth 61 mm (2.4 in), at most 120 mm; with rain
alone 19 mm (the grass and trees both short). The year's watering, lawn-weighted, 6.01 -> 6.96 in (+16%); July
waterings 6.35 -> 7.37; areas 0.38/0.28/0.06/0.28 -> 0.52/0.23/0.08/0.17.
Against the readings (H76): rho 0.31 -> 0.33. The model's shadier half of the spots (by need) 0.71 -> 0.65 of field
capacity, its sunnier half 0.58 -> 0.56; the meter has the shadier half DRIER (36.5 against 42.1). So the draw
narrows S26's mismatch from 0.13 to 0.09 and does not turn it: the trees at the model's defaults do not explain it.
Test: treeroots.test.js (the cone, buildings, conifers); plan.test.js (a 6 m crown: up to 89 mm a year under it,
the zone watered more over the year, drier under it). The peak month alone moved the other way in that test (one
refill fewer in July on the made-up weather): the per-month need is lumpy and is not the measure of it.

### H84. Surface temperatures on the readings page, checked on the visit day's own weather: built (water session, 2026-11-09)

The owner will read the grass surface with an infrared thermometer or a phone thermal camera and the air with a
cheap thermometer in the shade. The readings page's meter list has "surface temperature, F" (moisture_visits.unit
'surface_f', readings -40 to 200 F) and, for such a visit, the air's temperature then (moisture_visits.air_f, schema
and migration). The water map's worker (analyse.js surfCheck) runs lib/heat.js's surface model on the visit day's own
weather from the plan's recent weeks, the air set to the visitor's reading, the ground as wet as that day's rain-alone
run left it, at the afternoon peak (a visit 10 am-5 pm) or before dawn (9 pm-8 am; anything else is not compared);
a recent day's missing sunshine is FAO-56's from the cloud cover or the temperature range (eq. 50, kRs 0.16), its
humidity from the night's low, its wind 2 m/s, and the card says which. Each spot is compared as surface minus air:
Spearman rho over the lawn spots and the mean gap, measured against modelled; the numbers-only check is kept with
the visit's. A made-up visit (random 56-66 F readings, 55 F air, 2026-11-08 at 2 pm on the owner's lot) ran through:
the model put the lawn at +4.3 F over the air (open, level, watered +3.5 F). No real temperatures yet.
2026-11-11, the owner: a "watered" box. The readings page's one rain-or-watering menu is now rain only, and a box
"The sprinklers ran in the last 3 days" sits beside it; both go in the visit's weather JSON (lastTwoDays, sprinklers:
true), no new column. A ticked visit is compared with the ground kept watered (Ks 1 everywhere) instead of the
rain-alone run; a visit from before, whose menu said 'watered', counts as ticked. Rain needs no box: the rain-alone run
already has the stations' rain for the 60 days up to the visit (a storm the stations missed is the one gap). The
same made-up visit, ticked and not: identical model temperatures, as they should be in November, when rain alone
leaves every lawn square at Ks 1. Watering moves the surface only where the soil was drying (H82: July, rain alone
81-102 F against 81-83 F watered); wet leaves cool it for a few hours after any watering, which the model does not
carry, so a reading within hours of the sprinklers is still not a fair one.

### H85. Thermal walks by property, and the surface at the walk's own minute: built, unmeasured (water session, 2026-11-15)

The owner: "split up by property, so that any walk is permanently associated to a property so we can make refinements
to the surface temperature predictions and compare the accuracy across the accumulated walks", "once a walk comes in,
we'll have the current weather data we need for the time and place of the walk", and finer weather "at least for the
ground truth comparisons" (low cost allowed there, the live app kept cheap).
- THE MODEL AT A MINUTE (lib/surfacenow.js, MODEL_VERSION 'surface-now 1 (2026-11-15)'): heat.js's balance with the
  moment's own inputs: the sun's position (shade sun.js); the direct beam's share at the spot at that minute through
  the canopy as it stood that day (the light worker's 'samples', asked again: analyse.js lightSession, split out of
  lawnLight unchanged); measured sunshine split by Erbs (1982), else the clear sky under cloud (Kasten & Czeplak
  1980); the sky's longwave by Brutsaert (1975) clear and Crawford & Duchon (1999) cloud, the unseen sky radiating
  at the air's temperature; the month's diffuse shares, wind shelter, fences and paving as before; G 0.1 / 0.5 of
  Rn; Priestley-Taylor LE x Ks by day, none by night. test/surfacenow.test.js: a clear July noon 948 W/m2; watered
  grass +1.0 C over 28 C air, Ks 0.2 +27 C, shaded +0.1 C; a clear night -3.6 C, overcast 0.0 C.
  NOT IN IT: the slope for the beam at the minute (level ground; the month model has it), heat stored in the soil
  from the hours before, dew, a stable night's still air.
- THE STORE (src/truth.js; schema truth_walks, truth_weather, truth_results; new tables, no ALTER needed): a walk is
  tied for good to its map and, when the map has one, its parcel; its notes (the walker's air readings, wet grass,
  sprinklers, cloud, the sky sweep's summary, the angle cut, the camera) kept without coordinates; the weather of its
  minutes FROZEN at first comparison (?refresh=1 to fetch again); every comparison kept per walk, per kind (surface
  now, moisture and wind to come) and per model version. test/truth.test.js on node:sqlite with the real schema.
- THE WEATHER OF THE MOMENT (lib/momentweather.js), from the research agent's survey (2026-11-15): the nearest
  ASOS station (IEM, free; air, humidity, 10 m wind to 2 m, sky cover as a cloud fraction), Open-Meteo's satellite
  sunshine (GOES GHI, 2 km, 10 min, archived from April 2025, free non-commercial, CC BY 4.0) and its HRRR (3 km,
  15 min). Each quantity from its best source (PREFER: the air the walker's, then the station's; sunshine the
  satellite's; HRRR where nothing measured answers). OPEN-METEO'S FREE SHARE IS COUNTED BY ADDRESS: this sandbox was
  refused after a few calls on 2026-11-15 ("Daily API request limit exceeded") and a Worker's address is shared too,
  so the PAGE fetches Open-Meteo from the admin's own address and hands the rows to the Worker, which checks them,
  adds the station's and freezes them. Its HRRR model is to be discontinued at the end of November 2026 per
  Open-Meteo (NOAA's RRFS replaces it); the satellite and the station are the sources that matter here.
- THE CARD (app.js walkCards; the admin only): every walk of the property pooled by model version (mean, RMS, median
  rank, measured minus modelled, F), and each walk: sun against shade, the angle bands against the model (their
  difference from 0-60 degrees is the angle's own effect), what was used for air, cloud and wetness, the sources.
A MADE-UP WALK on the owner's map (scratchpad only: 3,544 records over the traced lawn, a smooth gradient plus
noise, 2026-11-08 2 pm, 55 F walker's air, a 40% sweep) ran through the real page with the store on a local SQLite:
2,759 lawn squares at 0-60 degrees scored, measured sunshine 434 W/m2 from the satellite at mid-walk, the open lawn
58 F, the station 24 km away; HRRR refused from the sandbox's address and skipped. The numbers mean nothing (the
temperatures were invented); the path does. NO REAL WALK YET (the core's /api/maps/thermal is not built).

### H86. The weather from Open-Meteo instead of NASA POWER: closer to two airports, about 12% more ET0 (water session, 2026-11-15)

The owner: "Currently there are no plans to commercialize any aspect of the site, so let's pull the trigger on the
finer resolution" (Open-Meteo's free API is for non-commercial use; data CC BY 4.0, named on the page and in the paper).
lib/weather.js: typicalYears reads Open-Meteo's historical archive (best match: ECMWF IFS 9 km, ERA5-Land 11 km),
thisWeek its forecast API's past days (its best model: HRRR and NBM, 3 km in the US) up to yesterday; temperatures,
mean humidity, 10 m wind (x 0.748 to 2 m), sunshine; ET0 by FAO-56 as before. NASA POWER is the fallback (most of the
ten years missing, or fewer than a week of recent days). The RAIN stays PRISM's; on the newest days PRISM has not
reached, the nearest NWS station's measured rain goes before Open-Meteo's model rain. test/weather.test.js.
AGAINST MEASURED WEATHER (IEM ASOS, May-September 2024, 153 days each; daily max/min, mean RH, mean wind to 2 m), mean
absolute error, Open-Meteo against POWER:
  GRR  temperature 0.88 against 1.06 C (bias +0.03 against -0.38), RH 3.0 against 5.2 points, wind 0.44 against 0.31 m/s
  MKG  temperature 1.91 against 2.53 C (bias -1.19 against -1.20), RH 8.5 against 8.3 points, wind 0.27 against 0.80 m/s
(LAN and AZO answered no usable days.) Open-Meteo is closer on temperature at both, on humidity at GRR, on wind at MKG.
Two stations, one season: a lean, not a settlement.
THE CHANGE IN DEMAND: ten years (2016-2025) at a point near the owner's lot, ET0 883 mm a year from Open-Meteo against
787 from POWER (+12%); July 4.74 against 4.39 mm/day (+8%), May 3.72 against 3.26, September 2.94 against 2.85;
mostly the air: May RH 66 against 75%, July tmax 28.2 against 27.1 C. The plan's summer amounts rise about as much.
The open question the paper already carries (section 5: the model's June-July ET0 15-20% above Enviroweather's
figures) WIDENS by about 8% in July; FAO-56 on stations' own measured weather sits at or above the model's, and
Open-Meteo matched those stations better, so the higher figure may be the closer one (SPECULATION until a station's
own PM ET0 is set against both over a season).

### H87. Admin saves are the measurements' maps; a measurements page brings them up to date (water session, 2026-11-16)

The owner: "the water map isn't recognizing that the shade maps done through the admin save route are actually
finished", "make it so that the measurements are tied to those admin saves... retroactively reassigning my 27 soil
moisture measurements", "make an admin page for this", and "I don't want to have to open each map every time a
thermal walk comes in... I tried to do that, but I'm not seeing the things you said id see".
- WHY ADMIN SAVES LOOKED UNFINISHED: for the administrator GET /api/maps leaves admin saves out (docs/MAPS.md); the
  water map's menu and the readings page asked that list alone, so a test map never counted as done and readings
  taken on the lot went onto the ordinary map. Both now also ask GET /api/maps?admin=1 and put the test maps first;
  one is ready once its lawn is traced (lib/maps.js ready: the water map reads the lidar itself). test/advice.test.js.
- WHY THE WALK SHOWED NOTHING: moistureCard returned before the walks when the map had no readings -- and the test
  map had none, its readings being on the ordinary map -- so the walk card was never drawn and the walk never scored.
  Fixed: the walks show and are scored on any map.
- MOVING READINGS: POST /api/water/moisture/move { from, to } moves a map's visits (readings and marks go with
  them; the old map's checks are cleared, to be worked out again on the new map). test/truth.test.js on SQLite.
- THE MEASUREMENTS PAGE (/measurements, the admin only): every map's visits with their checks and every thermal walk
  with the core's conversion status (converted, waiting, failed) and the current model's score, the test maps first;
  readings on an ordinary map within 80 m of a test map are offered a one-tap move; and on opening it runs each test
  map that has a converted walk not yet scored by the current model, or an unchecked visit, in a hidden frame
  (/?map=..&auto=1, app.js autoDone), one after another: one page, not each map. NOT unattended: a scheduled run
  without any page open would need the whole water map headless in CI, which the zone's 403 to GitHub's runners and
  the map records' sign-in stand in the way of; not built.
Checked in a phone-sized browser against the real store code on SQLite with made-up maps: the move (1 visit, 27
readings) and the hidden run's start. The hidden run itself is the water map unchanged; not run here on a real map.

### H88. The shared roof rule's new edge step, carried in (water session, 2026-11-16)

The features session (2026-11-16, d9e8b99, shade findings 37): public/shade/structures.js gained edgeUnderCrown (WHY
11): a tree column one out from a roof, holding a single echo 0.8 m under to 0.4 m over the roof and within the
property's building singles' brightness, becomes building -- 1,676 columns on its 49 labelled lots, mostly roof
outlines. The water map reads its roofs through that module (roofs.js shadeRoofs, H77; lib/shade/structures.js is a
link to it, copied at build), so its roofs gain the same edges from this deploy; the default settings, unchanged.
Not re-measured on the Chesapeake squares (owner, 2026-11-04: no Chesapeake re-check for roofs); the water tests pass.

### H89. Walks scored with no page open: the water builder (water session, 2026-11-16)

The owner declined a robot browser and asked the core session for "a better automatic fix, hopefully similar to the
way the shade map does it"; the core proposed and the owner said "Yes" to: a water builder Container, pushes from the
main site's timer over service bindings to named entrypoints, no token and no robot session.
- THE PUSHES: the water Worker's entrypoint Internal (src/worker.js) takes modelChanged(id, modelAt) and
  walkReady(id, walk) and keeps them in kit_jobs (src/jobs.js); the main site's Internal (saveOf, thermalOf,
  adminSaves; the core session's half) gives the record and the walk. Both bindings switch on as each half deploys.
- THE BUILDER (water/builder/): the page's own analysis worker (public/analyse.js) and the shade light worker, run
  in Node, unchanged (headless.mjs: self, Worker as worker_threads, '/lib/' paths, fetch to the live site's public
  routes), in a Cloudflare Container fronted by a Durable Object (the shade builder's pattern: workers_dev false,
  one instance, /health build check). So a walk is scored exactly as opening its map scores it. STAGE 1: the canopy
  from the lidar as the page builds it today; stage 2 (to-do 27) moves the page and the builder together to the shade
  map's finished model (the light worker cannot load one yet: asked of the features session).
- THE TIMER (src/autoscore.js, every five minutes): one queued walk a run, kept as a page keeps it (truth.js putWalk,
  putWeather, putResult; weather frozen once); not converted yet waits up to two days; a failed conversion is kept with
  its reason; a changed shade model queues its map's walks again; every six hours a sweep catches lost pushes.
- A BUG ON THE WAY: the light worker thread dropped the "build" message sent before its module had loaded, and the
  plan went on without shade after two four-minute timeouts. Early messages are now held and delivered in order;
  a plan with a shade fault is refused (no score rather than a full-sun one).
On a public corpus lot with a stand-in lawn and a made-up walk (3,000 records at 0.5 m, 11 C air, 30% sky sweep): the
plan with its shade in 27 s, the walk scored in 31 s in all (2,293 lawn squares at 0-60 degrees, 652 at 60-70; 179 in
sun, 1,608 in shade at that November minute), sunshine 145 W/m2 measured by the satellite, Open-Meteo answering from
this sandbox today. Test data; the numbers mean nothing but the path. test/autoscore.test.js.

### H90. The live water map ran without its shade for 14 minutes; stage 2 is the target (water session, 2026-11-16)

THE OUTAGE: the features session's light-worker 'model' message (9ae24aa, merged 2026-11-16) made
public/shade/light-worker.js import ../lib/lidar-model.js. The water site carries lib/shade/ as links to the shade map's
files but water/lib/lib/ held only mask.js, so the water deploy of 63cf978 (19:12 UTC) shipped a light worker whose
import failed: every water plan opened from 19:12 to 19:26 UTC ran with the lawn in full sun (the trouble list said
the shade could not be worked out). Fixed in d78d900 (the link added, deployed 19:26). test/imports.test.js now fails
the deploy when any relative import in the water library does not resolve (checked: it fails without the link). The
water builder's image (f5c1e7e) predates the change and was not affected.
STAGE 2 IS THE TARGET, NOT AN OPTION (the core session, 2026-11-16, citing the owner's rule of 2026-11-04: every tool
reads the shade map's finished model, none rebuilds the lidar): the light worker's 'model' message now exists
(features session; same 'built' answer and state as 'build', identical sun hours on its test lot). The water page and
the builder move to it together: the page through GET /api/maps/model?id=&tool=shade (the canopy from the lidar only
where a map has no shade model), the builder through the main site's modelOf. The water map's own reading of the ground
and the wider area (hollows, paving, wind obstacles) stays its own (the owner's split, 2026-11-05).

### H91. The first two real thermal walks, scored with no page open: the model about 4 F warm, rank 0.48 (water session, 2026-11-16)

Scored by the water builder (H89) after three fixes on the day: the core's AR site filing walks under ids with spaces
and commas (57849dd), the builder image's linked modules copied in as files (455faa4), and a 4 GiB instance (af1220e;
the 1 GiB one lost its connection mid-plan on a real lot). Model surface-now 1 (2026-11-15). Measured minus modelled,
F, half-metre squares at their own minute; the readings report (workflow task readings) prints them:
  W1  2026-11-15 22:15 UTC (dusk), 3 min, overcast (sky sweep cloud 1.0): 159 squares at 0-60 degrees, all in shade
      at that minute; mean -5.1, RMS 5.1, rank - (too uniform); 60-70 degrees -5.7 (269), 70-80 -6.0 (718).
  W2  2026-11-16 18:56 UTC (early afternoon), 4 min, sky sweep cloud 0.58: 741 squares; mean -3.7, RMS 4.9,
      RANK 0.48; in sun -3.0 (451), in shade -5.6 (224); 60-70 degrees -3.5 (1,134), 70-80 -3.9 (2,102).
  Pooled: 2 walks, 900 squares, mean -3.9 F, RMS 4.9 F.
WHAT THIS SAYS, AS MEASURED: the model's surface is warmer than the camera's by about 4-5 F on both walks, by day and
at dusk; on the afternoon walk it ranks the squares in the right order more often than not (0.48); its shaded squares
are further off than its sunny ones (-5.6 against -3.0); the steeper bands differ from straight-down by under 1 F, so
the angle effect on this grass is small at these numbers. Two short November walks on two lots: a first look, not a
calibration. The weather each was scored on is frozen with it (H85).

### H92. Each spot's own soil column, tied both ways to the surface: built and checked on made-up walks (water session, 2026-11-17)

The owner, 2026-11-17: "We don't currently have any sort of modelling of soil temperature differences between spots.
Soil temps certainly affect surface temperatures, and surface temps affect soil temps. So we have to find out how to
model that feedback loop." A research survey the same day (ECMWF IFS/HTESSEL, CLM5, PALM, Noah-MP and the turf
literature) chose what the large land models do, and that is what was built (lib/soiltemp.js; model surface-now 2,
soil columns): 8 layers 2, 3, 5, 10, 15, 25, 40, 50 cm to 1.5 m; backward Euler, one-hour steps, a tridiagonal solve
per spot; a skin with no heat capacity tied to the top layer by 10 W/m2/K (IFS low vegetation) and solved together
with it, 5% of the net sunshine straight to the top layer; conductivity Johansen (as CLM5 writes it), heat capacity
de Vries, field capacity, wilting and pore space Saxton & Rawls 2006 from the survey's root-zone texture; the root
zone as full as the daily water account has it, field capacity below; the bottom held to the year's wave fitted to
IEMRE's 4-inch series, damped and delayed to 1.5 m (2.4 m annual damping depth); every column started on that wave
45 days before the walk and run on Open-Meteo's archived hours (historical-forecast API, best_match) with the spot's
own beam each daylight hour (light worker 'samples', leaves by day of year), Ks and wetness each day, its own wind.
At each record the column is carried from the walk's hour to the record's minute under the moment's own forcing.
Version 1 (G a share of Rn) is still worked out on every walk and kept beside it in the result (detail.v1).
MEASURED SO FAR, ONLY ON THE PROPERTIES AND MADE-UP INPUTS (test/soiltemp.test.js, 11 tests): Saxton & Rawls'
loam reproduced (wilting 0.12, field capacity 0.27, saturation 0.45); a loam's conductivity 0.9 drier to 2.0 W/m/K
wet; the day's swing damped with a depth of 10-20 cm; a cycle's heat in equal to the heat out at the bottom within
3 W/m2; one-hour steps within 0.8 C RMS of quarter-hour ones; 30 days at a fifth of the sun leave the 10 cm layer
over 1 C colder than full sun and the surface colder at night. On a corpus lot with a made-up walk (headless, the
builder's code): the spin-up adds 2-4 s; at 2 pm in mid-November the soil column's surface came out 0.1-0.3 C below
version 1's, at 10 pm under a clear sky 1.4 C (2.5 F) below. Whether it closes H91's 4-5 F on the real walks is the
next entry: both walks are re-scored by the builder under the new version.

### H93. The soil columns on the two real walks: the afternoon walk closer, the dusk walk further off (water session, 2026-11-17)

Both walks re-scored by the builder at 03:03 and 03:10 UTC under surface-now 2 (H92); the same frozen weather as H91.
Measured minus modelled, F (version 1 -> version 2):
  W1  dusk, overcast, all squares in shade: mean -5.1 -> -6.0, RMS 5.1 -> 6.0; rank - -> 0.32 (version 1's squares
      were too alike to rank; the columns now differ spot to spot); 60-70 degrees -5.7 -> -6.5, 70-80 -6.0 -> -6.8.
  W2  early afternoon, partly cloudy: mean -3.7 -> -3.0, RMS 4.9 -> 4.3, rank 0.48 -> 0.49; sun -3.0 -> -2.8 (451),
      SHADE -5.6 -> -4.1 (224); 60-70 -3.5 -> -2.8, 70-80 -3.9 -> -3.3.
  Pooled, 900 squares: mean -3.9 -> -3.5, RMS 4.9 -> 4.6, median rank 0.48 -> 0.49.
WHAT THIS SAYS, AS MEASURED: the soil columns took a fifth off the afternoon walk's gap and most of the gap between
its shaded and sunny squares (2.6 F -> 1.3 F), but made the overcast dusk walk 0.9 F worse: at dusk the modelled
soil gives back more heat than the old fixed share did, so the model's soil under that lawn is warmer than the
camera's surface allows. Two November walks; the model is still 3-6 F warm. Nothing was tuned to them.
THE TWO WALKS ARE ON TWO DIFFERENT PROPERTIES (W1 property 1, W2 property 2): dusk against afternoon is confounded
with one lot against another (its turf, thatch, soil, the station 24 km off). Nothing here separates time of day from
place; a dusk and an afternoon walk on the same lot would.

### H94. The walker's air on the two walks was WARMER than the station's, and it is what the scores used (water session, 2026-11-17)

The readings report (task readings) now sets the walker's thermometer beside the airport station and Open-Meteo at
each walk's middle. W1 (dusk): walker 44.6 / 44.6 F, station 42.0 F (24 min off), Open-Meteo 43.0 F. W2 (early
afternoon, partly sunny): walker 59.5 / 59.2 F, station 50.0 F (3 min off), Open-Meteo 50.7 F. Both scores (H91, H93)
used the walker's thermometer at each record's minute, as designed (the station's humidity and wind beside it); the
soil columns' 45 days before use Open-Meteo's air. The owner remembered the walker's air as cooler than the station;
the records say warmer, by 2.6 F at dusk and 9.5 F in the afternoon sun. How and where the air was read is not
recorded with the walk. A thermometer in sunlight reads high, and the model's surface follows the air it is given
almost degree for degree, so the afternoon walk's air is a candidate for part of its 3 F (S30); not measured.

### H95. Both walks scored on the walker's air and on the station's (water session, 2026-11-17)

The owner, 2026-11-17: the thermometer "was kept in shade for several minutes and I waited for the reading to
stabilize"; "we should score it both ways... the prediction can't be any more accurate than the station's". Every
walk is now scored twice (SCORING 2): the walker's air at each record's minute, and the airport station's alone (the
station's humidity, wind and the cloud the same in both; the soil columns' weeks on Open-Meteo's air in both).
Re-scored by the builder 12:02 and 12:09 UTC. Model surface-now 2. Measured minus modelled, F:
  W1  dusk, overcast, property 1: walker's air (44.6 F) mean -6.0, RMS 6.0, rank 0.32; station's (40.8 F at
      mid-walk) mean -4.0, RMS 4.0, rank 0.37.
  W2  early afternoon, property 2: walker's air (59.4 F) mean -3.0, RMS 4.3, rank 0.49; station's (50.3 F) mean +3.8,
      RMS 4.9, rank 0.49; sun +3.6, shade +3.4.
  Pooled, 900 squares: walker's -3.5 (RMS 4.6); station's +2.4 (RMS 4.7).
WHAT THIS SAYS, AS MEASURED: the air given moves the model's surface about 0.7 F per F (W2: 9.1 F of air, 6.8 F of
surface). On the station's air the afternoon walk turns from 3 F warm to 4 F cool, so the live map (station air only)
missed it by about as much as it does on the walker's air, in the other direction; the ranking of the squares is the
same either way (0.49), since the air is one number for the whole lot. The dusk walk stays warm on either air (4-6 F).
The lot's own air was warmer than the stations 24 km away on both walks (2.6 F, 9.1-9.5 F). Two walks, two lots.

### H96. The second score made the live map's own prediction (station air and satellite cloud) (water session, 2026-11-17)

The owner: "have the station run be the same as the live map prediction". From SCORING 3 the second score has nothing
of the walker's in it but the time and place: the station's air, humidity and wind, and the cloud from the satellite's
sunshine (else the station's sky cover), not the walker's word or sky sweep. Re-scored 15:03 and 15:11 UTC. Measured
minus modelled, F, live map's own (the walker's-air score, H95, unchanged beside it):
  W1  dusk, overcast by the sweep (cloud 1.0): mean +1.5, RMS 1.8, rank 0.35 (walker's air and sweep: -6.0, RMS 6.0).
  W2  early afternoon: mean +4.1, RMS 5.1, rank 0.49; sun +3.9, shade +3.8 (walker's: -3.0, RMS 4.3).
  Pooled, 900 squares: +3.7, RMS 4.7 (walker's: -3.5, RMS 4.6).
WHAT THIS SAYS, AS MEASURED: at the overcast dusk the live map came within 1.5 F, closer than on the walker's own air
and sky; on the afternoon walk it ran 4 F cool, the lot's air 9 F above the station's. Between H95 and this, the
walker's cloud against the live map's moved W1 by about 5.5 F (the air by 3.8 F of it at most): the sky's cloud is
as large an input at dusk as the air. Two walks, two lots; nothing tuned.

### H97. The third walk scored on the plan's own lawn; grass by distance from paving on all three (water session, 2026-11-17)

W3 (the owner's third lot, a whole property saved as lawn, early afternoon, cloud 0.40 by the sweep) could not be
scored until 23:03 UTC: the builder's walk placement called a lookup it never had, so on a whole-property save every
record counted as off the lawn (fixed: the analysis worker's cellsAt). Now 1394 squares (14 on paving dropped).
Measured minus modelled, F:
  W3  walker's air (59.2 F): mean +0.6, RMS 6.6, rank 0.59; sun +1.1 (846), shade -2.1 (356).
      live map's own (station 53.0 F): mean +5.3, RMS 8.3, rank 0.60; sun +5.6, shade +3.2.
      Its weather is not yet frozen (not complete when scored; the sweep fetches it again until 6 h after the walk).
  Pooled, three walks, 2294 squares: walker's air -1.0, RMS 5.9; the live map's own +4.7, RMS 7.1.
W1 and W2 unchanged by the re-score.
THE GRASS BY DISTANCE FROM PAVING (SCORING 5; chamfer distance to paving and pavers cells; walker's-air score;
squares in brackets):
  W1 dusk, all shade:  0-1 m -6.9 (2)   1-3 m -6.8 (28)   3-7 m -6.0 (72)   7+ m -5.5 (57)
  W2 afternoon, sun:   0-1 m -0.7       1-3 m -1.8        3-7 m -3.2        7+ m -2.8     (all: -3.4 / -2.9 / -3.0 / -2.8)
  W3 afternoon, sun:   0-1 m none       1-3 m +3.2 (68)   3-7 m -1.7        7+ m +1.2     (all: - / +3.2 / -1.2 / +0.6)
WHAT THIS SAYS, AS MEASURED: on both sunny walks the sunny grass nearest paving read about 2 F warmer, against the
model, than sunny grass 7 m and more away (W2 within 1 m, W3 at 1-3 m), over the model's own paving term. Not a
smooth fall with distance (W3's 3-7 m band runs the other way), the near bands are small, and at dusk (W1) the grass
near paving was if anything cooler than the model. Two sunny walks, two lots: a hint the edge term is short in sun,
not a measured size.
THE SOIL THERMOMETER (check 3): the visit attached to W3's map (5 readings, 41-50 F, with the 52.3 F air reading)
lies about 4.1-4.2 km from that map's box, so no reading can be compared; the other soil visit of the day (42-51 F)
is not on a test map. The two look swapped in the move; nothing about the model is learned from them yet.

### H98. The first soil thermometer readings against the soil columns: rank 0.97, 2 F warm of the model (water session, 2026-11-18)

Once the readings were lined up by place (lib/lineup.js; the visit H97 found on W3's map had been taken at another lot,
4 km away, and the day's other soil visit was the one taken on W3's lot), check 3 at 00:06 UTC: five spots at 3 in,
on W3's lot, about the walk's time, all on the plan's own lawn cells. Measured minus modelled: mean +2.2 F, RMS 3.6 F,
rank 0.97 (the model's air 55.0 F, Open-Meteo's archived hours). Spot by spot, read / modelled F: 50 / 46.0,
51 / 46.2, 51 / 46.4, 44 / 44.2, 42 / 43.9: the three warm spots read 4-5 F above the model, the two cool ones within
2 F. WHAT THIS SAYS, AS MEASURED: the columns put the five spots in the right order and spread them by 2.5 F where
the probe spread them by 9 F. One lot, one visit, five spots, a probe the owner doubts ("some concerns about the
accuracy of the soil probe thermometer"); nothing tuned.

### H99. The first residual analysis over every scored square: the error is patches a few metres across, not a setting (water session, 2026-11-18)

The owner: "come up with a way to actually track the trends in how the model is different from the measurements...
So far we're just guessing." Built: every square of a walk kept with what went into its prediction and how far each
of 12 pieces of the physics, nudged alone, would move it (lib/residuals.js, truth_squares, SCORING 6), and the
workflow's "analysis" task (tools/residuals.py). Checked first on made-up walks with a fault planted (sunshine 15% too
high, and a 5 m warm patch): it gave 15.3% back and the patch's size. First run on the real walks, 05:25 UTC:
3 walks, 3 lots, 2294 squares, on the walker's air.
  - 16% of the mean square error is a per-walk offset, 84% is spread within lots (RMS 5.4 F). On the live map's own
    prediction 45% is the offset (the station's air).
  - IN SPACE: two squares' errors correlate +0.72 at 0.5-2 m apart, +0.42 at 2-4 m, +0.14 at 4-8 m, none past 8 m.
    After the best mix of knobs: +0.71, +0.57, +0.27, +0.07.
  - THE KNOBS: all together explain 15% of the within-lot error and cut a walk they were not fitted on by 1.5%. The
    best alone (net longwave) cuts it 4%, at a size no physics allows (about nine times the longwave). Several
    cannot be told apart on these walks (wind~evaporation, sun~sun through the turf, air~soil: correlation 1.00).
  - TRENDS every walk agrees on: the less sky a square sees, the more it reads above the model (lowest fifth of sky
    view +2.8 F, highest -1.4 F; rank -0.31, 3 of 3 walks); the same with canopy (3 of 3, weaker) and direct sun (3 of
    3: no beam -0.7 F... full sun +0.5 F).
  - A LEARNED MODEL (boosted trees on 27 factors) fitted on two lots explains less than nothing on the third (-15%).
WHAT THIS SAYS, AS MEASURED: no change to a constant, the same everywhere, accounts for the error; most of it sits in
patches 2-4 m across that none of the model's own factors explain, on any lot. The one pattern all three walks share
is that enclosed squares (little sky) read warmer than modelled and open ones cooler. Three walks, three lots, one
of them all shade; nothing tuned. Why is S31.

### H100. Each walk slid over the model: placement explains a quarter of the spread at most (water session, 2026-11-18)

S31's first candidate, tested on the squares already kept (tools/residuals.py section 7: each walk's measured squares
against the model's squares 0-4 m east and north of them; a planted 2 m offset on made-up walks is found, 74% less
spread). The real walks, 12:05 UTC, spread of measured minus modelled within the walk:
  W1  as laid 0.6 F; best 0.6 F at (0, -1 m): 6% less.   (62 model squares, all shade)
  W2  as laid 2.9 F; best 2.5 F at (-1, +1 m): 14% less; the next best within a metre of it.
  W3  as laid 6.6 F; best 5.1 F at (-2, -1 m): 23% less; the next best within a metre of it.
RULED OUT BY READING THE CODE: the walk scorer and the page do place a reading alike. The water map moves the lidar's
points by the shade map's kept shift before gridding (lib/lowspots.js), so its grid's own shift is zero; the page's
extra subtraction is of zero. (S31 named this as a suspect.)
WHAT THIS SAYS, AS MEASURED: the best of 81 offsets always beats zero a little, so 6% and 14% are not evidence; W3's
23% at about 2 m, with its neighbours agreeing, may be a real offset of the walk on that lot (the AR's own place, or
the map's line-up; each score now records how its map's lidar was lined up, SCORING 7). Even there three quarters
of the spread remains: the patches of H99 are mostly not a simple offset.

### H101. The first walks scored on the fused model and on the lidar alone: no difference these walks can show (water session, 2026-11-24)

The owner, 2026-11-24: "make it use the fused map when available. Not all lawns will have fused maps, so we need to
support both... you'll still get shade as it's calculated by the shade map." Built that day: the shade map's light
worker stands on the fused file (the lidar refined by a yard walk, half-metre grid; docs/MAPS.md) where a map has
one, on the lidar's points otherwise; each walk on a fused map is scored twice. First real run, 03:40-04:21 UTC: one
lot has a fused model (fusing version 3), with five walks on it. Measured minus modelled, F, the walker's air:
  walk   squares   on the fused model        on the lidar alone
  W1     159       -5.9, RMS 5.9, rank 0.29   -5.9, RMS 6.0, rank 0.27
  W4      10       -3.9, RMS 4.0, rank 0.80   -1.0, RMS 3.4, rank -0.05
  W5     643       -3.5, RMS 6.1, rank 0.62   -3.2, RMS 6.0, rank 0.61
  W6     255       -6.1, RMS 7.2, rank 0.68   -5.9, RMS 7.0, rank 0.73
  W7    2285       -6.7, RMS 7.1, rank 0.02   -7.0, RMS 7.4, rank -0.07
WHAT THIS SAYS, AS MEASURED: the two agree to within 0.3 F RMS on every walk of more than ten squares, neither
ahead. THESE WALKS CANNOT TELL THEM APART: all five were made at dusk or after (no square of any had the sun's beam
on it; one of 2285 on W7), and what the fused model changes first is where plants throw shade in direct sun. What
differs without the beam is the sky each square sees and the weeks of shade behind its soil, and that came to a few
tenths. A walk in direct sun on this lot is the test. The whole path ran: the file handed to the builder, the
worker's 'model' path on the finer grid, both scores kept, no fused file set aside.

### H102. The green photo under the roofs was a metre off the grid; moving it changes the roof score by nothing (water session, 2026-12-26)

The core session found (docs/TWIN-TUNING.md 6.77) that Microsoft's copy of NAIP is drawn in NAD83, 1.0-1.3 m off the
web map, and the USGS service's copy is on the map. The water map moves the cloud onto the web map before gridding
(lib/lowspots.js), so the shade map's greenOver (Microsoft's), which the live page uses for the roofs' green veto and
hands to the light worker's low-structure rule, has been about a metre off its columns; its own USGS mosaic (paving)
was right. The features session's mend is greenOver(grid, { onMap: true }) (on the default branch since 2026-12-26).
MEASURED on the Chesapeake land use, 21 residential squares of 160 m (96 tried), the water map's live roof rule
(analyse's wall) with each green under it; found | found within 1 m, precise | precise within 1 m, IoU:
  the USGS mosaic's green (on the map), 13 squares with a photo:   88% | 96%   82% | 90%   0.74
  the shade map's green as it was (a metre off), 21 squares:        89% | 97%   83% | 92%   0.75
  the shade map's green moved onto the map, 21 squares:             89% | 97%   83% | 91%   0.75
WHAT THIS SAYS, AS MEASURED: a metre's move of the green changes the roofs by nothing this test can see (one point of
"precise within 1 m", the other way). H32's 0.74 was measured with the USGS green, on the squares that had one; the
live page's own green gives 0.75 on all 21. onMap is switched on in lib/site.js because it is the right place for the
photo, not because the score asked for it. NOT MEASURED: the low structures (sheds, walls), where the features session
saw about 8% fewer columns in the shade map; this truth has no class for them. The server's scorer does not read
greenOver at all (no picture decoder there: it falls to the USGS mosaic), so the page and the scorer differ in which
green they use, as before.

## SPECULATION

### S8. Paving beside a lawn raises the lawn's water use at its edge

The literature (water/PARAMS-SOURCES.md 1c): turf beside hardscape uses
about 5-11% more water at the edge, fading to under 5% by about 7 m; the
afternoon-facing edge is the strongest (Brown 2005, a desert field edge;
WUCOLS gives 1.1-1.4 as an expert microclimate factor). Not measured on a
lawn by orientation anywhere found. IN THE MODEL since 2026-10-18 (owner asked
about "thermal effects of impervious surfaces"), as an ESTIMATE: grass
within 7 m of paving or a roof uses up to 8% more at the edge, fading to
nothing at 7 m, half as much when the hot surface is north or east of it
(lib/balance.js edgeBoost). Unmeasured on a lawn; the page says "an
estimate". Paving's own runoff and evaporation ARE in it: curve
number 98, a 1 mm film that evaporates (measured 0.4-1 mm, Zhou 2021).

### S10. Ground water from the land above a lawn (the hillside reading)

Owner, 2026-10-18: "known details about the water table if possible,
especially in areas below steep hills." lib/upslope.js reads the USGS 3DEP
10 m ground 600 m round the lot (the elevation service's raw float format,
6-13 s) and gives: the land draining toward the lawn and its slope; the
lawn's topographic wetness index as a percentile of its surroundings; its
height above the nearest drainage line (HAND; Agren et al. 2014: wet if 1 m
or less). Graded likely / possible / unlikely; on the page only, NOT in the
water balance.
On ten corpus lots: a 4 ha channel threshold marked street gutters (two lots
"10 m from a channel" with nothing draining onto them), so 20 ha; the lawn's
median, not its wettest cell (the wettest made every lawn rank 72-98th).
Then: #40 (7.5 ha of 16% slope above it, 93rd percentile) likely; the other
nine unlikely. No ground truth yet: a wet spring on lawns it calls likely and
unlikely is the check. The soil survey's own monthly water table (lib/soil.js,
"Wet" layers) IS in the balance: it stops drainage and makes dual-group soils
the wetter group in those months.




### S25. What the perched-water model leaves out (2026-11-02, with H73)

- The layer's speed is the least known number. The survey's horizon Ksat is a class figure; the check against the
  survey's wet months fixes it only where the survey records wet months above the layer. A slow layer with no wet
  months keeps the survey's speed, which is likely too fast for a dense till.
- The layer's shape is a guess from the ground and the survey's range: a soil probe pushed down until it stops, at a
  few spots, would fix it (kriging the readings is the next step, not built).
- Sideways flow uses the survey's Ksat of the soil above the layer; hillslopes measured 3-14 times that (Brooks 2004).
  PERCH.kLatMult is 1 until a seep on a real lawn says otherwise.
- Perched water from a neighbour's yard uphill is not seen: the window is the lot and a little round it.
- Foundation drains, sump pits and gravel-filled trenches catch perched water; none is in any dataset.
- Below the survey's 1.5-2 m nothing is known. Clay 3-10 m down (Wellogic logs) could perch water too, out of reach.

### S24. What the water-table model leaves out (2026-11-01, with H70)

- The half-rate and the 0.75 m swing are Kent and Ottawa's glacial drift; a clay till or bedrock country may keep the
  water table higher (or perched) or swing it more. Wells elsewhere would say.
- A stormwater pond can be lined or perched above the water table; the model takes every mapped pond as the water
  table's level.
- A seep is found only where the model puts the water table at the surface: water coming out at the foot of a slope
  from a perched layer above the water table (clay under sand) is not modelled; nor are sump pumps emptying onto lawns.
- AquaCrop's rise is for crops; under turf, with its thatch and dense shallow roots, it has not been measured here.
- The wells' 2.4 m offset is read as the drillers' deeper heads; part of it may be the houses standing on higher spots
  than the 10 m cell's average.

### S23. What keeps that lawn wet (2026-11-01, with H69)

Most likely, in some mix: (1) a groundwater discharge zone -- the valley floor of Buck Creek, where groundwater from
the higher outwash to the west and north (the contours' rise) comes up near the surface, held there by the pond, the
ditch and the creek, on a timescale of months, not days; (2) seepage at the foot of the slope -- where the ground
breaks from the raised edge to the flat, water moving sideways through sand comes out, which would wet a row of
back yards along the same edge (as the owner saw); (3) sump pumps -- houses on ground like this run their footing-drain
sumps all season, and many discharge onto the back lawn, carrying the groundwater to the surface. Not wet from rain:
the month's surplus was small. A hole dug or augered 2 ft and left an hour shows the water table where water stands in
it. Built since: the water table, water rising from it, and seeps where it reaches the surface (H70); water perched on a slow layer and its seeps (H73) -- there only Rimer perches, below the roots, so (2) still rests on the sand over the water table, not on a slow layer.

### S22. A passive "you are here": matching what the phone senses to the lidar (2026-10-31, owner's idea)

The owner: "This ar thing only works if its easy and faster than just manually placing the dots... compare the visual
results of the lidar with the camera input to provide an accurate 'you are here'" (and the lawn traces may be used).
The depth picture was granted and the wall, fence and ground matching is built (H68); the rest below is not.
What could be matched, most promising first:
- Walls: the house's (and a shed's) walls from the lidar's building points, measured straight down, so without the
  photo's lean, against the walls the phone sees (its depth picture, ARCore's 0.5-8 m, or the crosshair landing on a
  wall). Two walls at an angle fix both the position and the turn. Needs the depth picture or wall hits.
- The ground's shape: the lidar's 1 m ground against the ground heights the crosshair finds as the owner walks (the
  owner's lawn falls about 6 ft); it pins the position along the slope, not across it. Needs nothing more than now.
- The lawn's edge: grass or not under the crosshair (the camera picture's colour there) against the lawn trace and
  paving; many crossings average out the trace's fuzz. Needs the camera picture.
- Trees: trunks from the shade map's trees against what the depth picture sees.
A filter would start from a rough guess (GPS and compass, or one tap) and tighten as these come in, so that placing a
head is walk, aim, tap. The skyline (roof and trees against the sky, against the lidar's heights) is also distinctive,
but needs the camera pointed up; left out. What accuracy any of this reaches is unknown until the sensor check says
what the phone gives.

### S21. Why the back went wrong, and what else could fix the frame (2026-10-31, with H65)

- Slope: ARCore finds level planes; on a 6 ft fall across the lawn, the plane under the crosshair can sit a few inches
  off the true ground where the crosshair lands. The level error that makes is that height error divided by the tangent
  of the angle the phone looks down: about 1.6 times it at 8 ft ahead with the phone at chest height, 5 times at 25 ft.
  Inches, not 20 ft; it is why the page asks for aim within about 10 ft.
- Drift: often quoted near 1% of the distance walked, more with fast turns, plain grass and changing light. The owner's
  20 ft is more than 1% of any walk on one lawn, so probably a relocalisation jump or a lost-tracking spell; the page
  now counts both (copied results), which will say.
- AR's scale: 4.4% and 3.6% short on two walks. Now measured and held (H66); whether it is this phone's camera or the
  photo's scale is not known (the photo's own scale has not been checked against a tape on the ground).
- Fixes not built: (a) edges -- built (H66); (b) reference corners taken from the lidar (a
  shed's or house's footprint where its walls meet the ground: lidar is measured straight down, with none of the
  photo's lean on tall things; paving corners on the photo have no lean either, being on the ground); (c) ARCore's
  Geospatial API (Street View-based positioning) is native-app only, not in Chrome's WebXR.

### S20. How close AR placing will be on a real lawn (2026-10-31, with H64)

- Unmeasured. Expected from what ARCore is known for, not from a test here: the ground point to a few centimetres when
  the crosshair is a few metres off, worse at a grazing angle (a head 10 m away is seen nearly edge-on); its frame drifts
  as the phone walks, often quoted as about 1% of the distance, more over plain lawn with little texture. So a third
  reference far from the first two, and re-marking after a long walk, may matter more than the fit's arithmetic.
- The references' own error on the photo (a roof edge drawn where a wall meets the ground; the photo's lean on a tall
  house) goes straight into every pin. Ground-level corners and mapped heads should be better references than a house.
- Check points answer all of this; what the owner reads on the page after a walk replaces this entry.

### S19. Streams and flood maps as groundwater evidence (2026-10-31, with H63)

- The height above a perennial stream bounds the water table's depth from above only; under a hillside the water table
  rises with the ground, so a lawn 4 m above a creek 200 m away may have its water table 1 m down or 4 m down.
- The stream's water from 10 m ground: a hydro-flattened river carries its surface; a small creek's 10 m cell mixes bank
  and channel, about half a metre either way.
- FEMA's 1% flood water is a modelled flood level, not the water table; where it lies over the lawn, the soil is
  waterlogged in a flood year, which the plan does not model.
- A ditch can hold the water table down near it; an intermittent stream marks where it reaches the surface in wet
  seasons only. The card says so; nothing is computed from them.

### S18. Placing a unit's soils by wetness (2026-10-31, with H62)

- The survey's soils are placed by one index (wetness, ln(a / tan b) on 10 m ground); the survey's own descriptions
  also use slope and landform position (summit, footslope, depression), parent material and erosion, not used here.
- Ranking by drainage class assumes the wetter soil holds the wetter ground; a soil wet because of a perched layer
  over till can sit on a rise. Equal shares are kept unit-wide across the 1.2 km window, so a lot entirely on a knoll
  gets none of the wet soil, which is the point, but a lot whose unit barely enters the window is placed by the
  window's wetness as a whole.
- 10 m ground: each soil's patch is at least about 10 m across; finer swales are the lot's own lidar's (the low spots).
- Urban land borrows the nearest unit's soils: a guess that a lawn on fill is like the soils round it.

### S17. The water table under a lawn: how the sources might be used (2026-10-31, with H61)

None is checked against a real water table at a lawn. The research's order: (1) the soil survey stays in the balance,
read by component share rather than the main soil alone, with a fallback on Urban land; (2) Wellogic's drift wells
within 1-2 km as a page note and check; (3) a regional water-table height (EGLE contours, Ma 30 m elsewhere) less the
lot's lidar ground, as a flag only where another source agrees; (4) the measured seasonal swing (0.3-1.2 m, highest
March-June) as a constant; (5) NHDPlus HR perennial streams as a second target for the hillside reading. A check that
would settle much: a soil probe or a hand auger to the water table at a few lawns in April and August.

### S16. The watering levels: what is estimated in them (2026-10-28, redone 2026-10-29, with H54)

- The table's coefficients are the owner's app's, not measured here; the middle of a range is a choice, and a
  lawn's own coefficient moves with the season (UC's monthly Kc for cool-season turf runs 0.6 in winter to 1.04 in
  April, PARAMS-SOURCES 2a). The plan applies one figure all season.
- The grasses the table does not name take their group's average: bentgrass as a cool-season lawn, bahia and
  buffalo as warm-season ones, though buffalograss in particular uses less water than bermuda.
- Deficit and dormancy here lower the grass's modelled use and water to replace that; the real grass's demand
  is still the full one, and the difference is stress the balance does not show (its Ks sits at 1 while the
  modelled depletion stays under the readily available water). A deficit trial's grass is also cut higher and
  fertilised less; the tool changes nothing else.

### S15. The roots: what is estimated in them (2026-10-28, with H53)

- No monthly root dataset exists at lawn height in a cool-humid climate (the brief and the second pass agree):
  the bluegrass, bermudagrass and ryegrass parameters are thresholds and measured root lives, not fitted curves;
  the Rhode Island cores (Stetson & Sullivan 1997) say "heavy in spring, ceased at the start of summer, resumed in
  fall" with no numbers. The brief's lawn column (late summer 50-75% of the peak) is its own estimate.
- The two adjustments to the brief's model are this session's (cold soil easing the turnover; the loss by the
  day's high); the mapping of the standing-root index to the ROOT ZONE (depth = working depth x index, floor 0.4)
  is this session's too -- the index is root mass or length, and the top 7.5 cm keeps most of it whatever the
  season, so the zone likely falls less than the index. Crookston's modelled 12 -> 7 in with less frequent
  watering and K-State's midsummer "3/4 in twice a week" for tall fescue point the same way.
- IEMRE's "4-inch" soil is ERA5-Land's modelled 0-7 cm layer, not a probe; the model's thresholds come from 5 cm
  (Fagerness) and 10 cm (Schlossberg) data. The offset of 3.3 C (high over mean) for series with means only is the
  owner's lot's median.
- Ryegrass: Tb 2, To 16, Tm 35, g = m0 0.015, k 0.004, Tcrit 24 (research-roots-ryegrass.md): the lives are
  measured (46 days mean in pasture; summer roots about 60, autumn 180), the temperatures inferred from bluegrass's
  and its lesser heat tolerance (Wehner & Watschke 1981). No chamber series of ryegrass root growth against soil
  temperature was found.
- The warm-season spring root decline (the index to 0.2, no growth for three weeks after green-up following a cold
  winter) is the brief's event, tied here to the growing season's first day; its trigger temperature is unverified.
- Moisture, nitrogen, mowing height and compaction are not in the model (compaction alone: -60% of bluegrass roots
  at 7.5-15 cm, Dest et al. 2017). What would settle it: cup-cutter cores (0-7.5, 7.5-15, 15-30 cm) every three or
  four weeks April-November on the owner's lawn, with a soil thermometer at 4 in.

### S14. Fences' warmth and each spot's wind: the estimates in them (2026-10-27, with H49, H50)

- A fence's surface reflectance is the shade map's typical value for its material and color, not measured; the
  board's temperature is a flat-plate energy balance at 1.5 m/s with no shading of the board by trees (overstates
  the warmth under trees); no warming of the air beside it.
- The shelter curves are fitted on field windbreaks and wind tunnels, none on a yard: WEPS gives near-surface
  friction velocity, the Rockle zones the wind at 2 m. No corner speed-up (none measured for a low house; Heisler's
  isolated house 0.37-1.11 at one height); no gaps between houses funnelling the wind.
- Crowns pass 0.2 of the wind in leaf and 0.5 bare (second-hand ranges); the wide box's vegetation taken as
  deciduous; a crown "lifted" when its lowest standing returns are 2.5 m or more up (a leaf-off flight sees branches).
- The calibration holds the lawn's mean to Heisler's summer yards in every month; his winter reductions were
  smaller where trees are few (Table 3).
- Penman-Monteith at the spot's wind, the air's temperature and vapour held: sheltered air is warmer and more humid
  (Cleugh et al. 2002), so the cut may be too big (as S12).
- What would settle it: a handheld anemometer at 1-2 m in the calmest and the windiest spots of the Wind view and in
  the open, on a few windy afternoons, against the airport's wind; and a surface thermometer on a sunny fence.

### S13. The spot's own radiation: the averages in it (2026-10-27, with H47)

- The near-infrared exponent, 0.8 (range 0.7-1.0), is inferred across forests (Campbell & Norman's turbid medium 0.5;
  Baldocchi's floor about 0.7-0.8) and one single tree that showed almost none (Heisler et al. 2003, an abstract's
  "about 0.1" for both). Applied to the crowns' whole visible transmission, gaps included, which the forest fits
  partly carry; the shade map gives no share of rays that hit no leaf.
- The sky view is the shade map's, through crowns with their visible-light transparency; leaves are nearly black to
  longwave, so the longwave sky view is a little smaller -- the loss a little overstated under crowns.
- Leaves and walls taken at the air's temperature: by day sunlit crowns and walls run warmer (5-15 C in sparse stands,
  Pomeroy), at night walls and trunks stay warm -- both make the loss smaller still than SVF x Rnl. Sunlit walls are
  the paving-and-wall heat of S8 and TODO 4.
- The visible part's skylight share (1.4 times the whole's under a clear sky, 1 under cloud) is eased between by a
  rule of this session's, from Spitters et al.'s clear-sky ratio.
- What would settle it: a pyranometer beside a PAR sensor under one of the owner's crowns, and a radiometer (or the
  dew) on open lawn against lawn north of the house on a clear night.

### S12. Where the shade numbers may now run low (2026-10-27, with H44; first point withdrawn the same day)

- **Light through leaves: WITHDRAWN 2026-10-27.** This said the shade map's light share takes leaves as black. It
  does not, in what it gives: it is held to measured light under real canopy -- NEON's ground PAR line sensors under
  full summer leaf, within about a point at the hardwood sites (SHADE-FINDINGS 1), and the owner's phone readings on
  the lot (SHADE-FINDINGS 25) -- so light coming through and round the leaves is in it. The water session repeated
  the research agent's reading of canopy.js without reading SHADE-FINDINGS; the owner corrected it. What is left is
  narrower and unmeasured here: those sensors read visible light (PAR, lux), and the grass's water use goes by all
  the sun's energy, about half of it near-infrared, which leaves pass more of than visible light -- and which grass
  also reflects more of. Owner, 2026-10-27: this part belongs to the water map -- built from the shade map's output, H47 and S13.
- **Shelter is not only less wind.** The day is worked out again at the yard's wind with the air's temperature and
  vapour held; air in shelter is warmer and more humid, and turf transpiration there "relatively insensitive" to it
  (Cleugh et al. 2002). The wind's cut may be too big.
- Heisler's curve is neighbourhood-scale (15 houses, residuals up to 40 points); it is applied per cell from a 90 m
  disc, which mostly smooths it to the yard's. No per-crown shelter term (under a single high crown the wind
  squeezes through: Mayaud et al. 2016).
- No lower Kc for shade-thinned turf: grass grown in shade used what grass grown in sun did while it covered the
  ground (Feldhake, Butler & Danielson 1985, abstract); tall fescue at a tenth of full light under trees had 60%
  fewer tillers (Gardner, trade press).
- What would settle it: the soil-moisture pair of S11 (open lawn, lawn under a tree, a dry July week), and a
  handheld anemometer in the yard against the airport's wind.

### S11. Shade's cooler air, and what was left out (2026-10-26, with H43)

- The cooling's size (1.3 C at full cover within 30 m) is one city's summer afternoons (Ziter), applied to the
  daily high, a third of it to the low; linear in cover, though Ziter found it grows faster above about 40%.
- Building shade does not cool the air here: only tree crowns count, since the measurements tie it to canopy.
- Vapour held constant under trees; Souch found the air there more humid, which would cut the use a little more.
- LEFT OUT, the larger lever: wind. Under and among trees wind at 2 m is a fifth to two-thirds lower (Heisler), and
  the air's term is linear in it; the weather's wind is open-ground wind. A whole-yard wind correction from the
  neighbourhood's tree cover could move every cell's use several percent, sun and shade alike. Not built.
- LEFT OUT: the floor against light share may be 0.41 under a cloth (H43), against the 0.26-0.43 the day's own
  split gives here; part of the cloth's extra is its own heat (black, 50 C), which a leaf canopy at air temperature
  gives much less of. The only lawns measured under real trees (Litvak & Pataki 2016, Los Angeles: 0.90 - 0.35 x
  canopy cover) show shade cutting the use less than the cloth's line does -- another climate, and cover is not
  light share.
- What would settle it: two soil-moisture probes, one in open lawn, one in lawn shaded by a tree, through a dry
  July week.

### S9. Shaded lawn needs less water, but less than the shade suggests

(SUPERSEDED 2026-10-26 by H43: the 0.3 is now each day's own air share, and trees cool the air near them.)
ET = full-sun ET x (0.3 + 0.7 x the share of sunlight received)
(Danielson & Feldhake 1981): about 30% of the use comes with warm dry air,
which shade does not stop. In lib/balance.js (shadeFactor). WIRED IN
2026-10-18: on a map with a traced lawn the page runs the shade map's own
light worker (copied unchanged, lib/shade/light-worker.js) over the lawn for
the summer days of the growing season, and each cell's share is its daily
light against the open sky's (NASA's clouds). On the dev test lot: 4 s, the
lawn's middle at 52% of open sky, zones at 45-67%; the plan went from two
zones to three. The growing season is now the shade map's (climate.js
growingSeason, the owner's 20% GP rule), about 190 days there, for both maps.

### S1. Many real wet spots may not be low spots at all

Ground that stays wet because the soil is compacted or poorly drained (H2:
25 of 103 corpus lots are poorly to very poorly drained, natively), because
a downspout empties there, or because a spot under 5 m across holds water
(H8: invisible), will not be on a lidar low-spot map. If so, the "7 of 10
real wet spots found" bar is at risk from step 1 alone, and the soil (step
2's soak test, H2) carries part of the answer. Untested: the field check is
what tests it.

### S2. Storm inlets and yard drains will look like ponds

A catch basin or yard drain sits in a low spot by design and drains it
through a pipe the lidar cannot see. The first maps show water "standing"
along curbs and at street low points. On a lawn, a reported spot with a
drain grate in it is a false positive of this kind; the field check should
note grates.

### S3. The noise floor is cautious on sloping yards

It is measured on flat noise (the worst case), and the scatter it uses
includes each cell's own slope (H6 footnote). Both push the floor up on a
sloping lot. Not measured how much recall that costs.

### S4. Roofs found from the points

The roof rule (no ground, 2 m+ up, mostly single returns) looked right on
three maps by eye. Not measured against footprints. A low-hanging conifer
with no ground under it could pass as a roof; a flat roof covered by
overhanging bare branches could fail.

### S5. The deep spots on lawns are features, not hollows

H9: at least 28 of 98 lawns have a "low spot" over 25 cm deep. Lawns do not
hold that; retention ponds, roadside ditches, swales, pools, window wells
and creek banks do, and a flight with 8-11 cm scatter can invent one. If
so, the map's raw count overstates lawn problems badly, and a depth cap or
a check against the photo (open water, a pool's edge) belongs before the
field check scores it. Untested: no picture of these lots has been looked
at (the log names none, on purpose).

### S6. The fall beside the house reads flatter than it is

Only a median 22% of house outlines "meet 5%" (H9). The slope is a plane
through 5 x 5 m of the smoothed surface around each point 0.5-3 m out, so
part of that window often lies on the flatter yard beyond the foundation
strip, and the 0.8 m kernel softens the strip's own slope. Both push the
measure toward flat. The "falls toward the house" share (median 8%) is the
safer number to act on; neither is checked against a level and a tape.

### S26. Under mature trees the lawn may be drier than the model thinks (2026-11-04, with H76)

The model has the shaded watering area wetter than the open lawn (0.77 against 0.49 of field capacity, H76 as
corrected) because shade cuts the grass's use; the meter had them level (38.8 against 39.1), and spots the model
puts among its wettest read no higher than the rest.
Trees drinking from the lawn's root zone would do exactly that, and the model does not take tree uptake from the
lawn (the research is done, the build is not: TODO). Other readings fit too: rain caught by the crowns (the model
does take interception, but not by species), the meter's top 3 in drying where the model's bucket is deeper, or
late-season dew on open grass. One visit cannot tell them apart; a second visit a day or two after real rain, and
one in summer, would.

### S27. A building's shade cools the air as a tree's does (owner's call, 2026-11-07, with H81)

The air's afternoon cooling (Ziter et al. 2019: up to 1.3 C at full canopy within 30 m) now counts buildings and
low structures with crowns. Ziter measured canopy; trees cool by transpiring as well as by shading, and a roof
heats in the sun, so a building's cooling of the air is likely smaller than a crown's, perhaps none. Unmeasured
here; a thermometer walk past the owner's house on a still, sunny afternoon would size it.

### S28. The surface temperatures (H82) are physics, not measurements

Every coefficient in surfaceOfMonth is textbook (FAO-56's hourly soil heat and grass resistance; Priestley & Taylor;
Stefan-Boltzmann), none fitted here. Weak points, in rough order: the day's sun share used at the afternoon peak (a
square shaded only in the morning reads as part-shaded at the peak); the month's MEAN longwave loss used for the
night (a clear, calm night loses two to three times that, so the pre-dawn figures are a typical night's, not a frost
night's); the wind's mean used at night (nights are calmer); no heat stored in paving. An infrared thermometer at
the afternoon peak and before dawn, open lawn against shade and a dry patch, would check it.

### S29. The trees' draw is three guesses multiplied (2026-11-09, with H83)

K_t (0.25-0.8 broadleaf), f (0.25-0.55) and k (1.5-3) are each the middle of a published range with no lawn
measurement behind it (research-trees.md); the draw scales with K_t x f and spreads as 1/k^2. At the top of all three
it is about 3 times H83's, at the bottom about a fifth. It added 16% to the owner's watering at the middle values.
The probe transect in research-trees.md (0.5R to 3R, north and south of one maple and one spruce, over a dry week)
measures the three together. The readings so far (H76) say shade runs drier than the model has it even with the draw.

### S30. Why the model ran about 4 F warm on the first walks (2026-11-16, with H91)

THE CAMERA IS NOT ONE (owner, 2026-11-16: "the thermal camera is accurate, no further testing is needed"): its
readings are taken as true, and the gap is the model's. Unmeasured candidates, in no settled order: (2) November soil colder than the air: the
model has no heat stored in the ground (G is a share of Rn, FAO-56 hourly), so a cold soil that pulls the grass
surface below the air is not in it, and the shaded squares -- with less sun to outweigh the soil -- being further off
fits that; (3) the sky: the night and dusk cooling uses Brutsaert's clear sky with the sweep's cloud, and an overcast
dusk (W1) still came out 5 F warm. A summer walk would weaken (2); a still, clear night would test (3). (2) is IN THE MODEL since 2026-11-17 (H92, each spot's soil column); whether it was the cause is measured by re-scoring both walks. MEASURED (H93): it explains part of the afternoon
walk and the shade's extra gap there, not the dusk walk, which got worse. Still unmeasured, in no settled order: (4) the
still air of evening: ra stays the neutral 208/u2, while a calm, stable dusk carries less of the air's heat down to
the grass, so the model's surface cools too slowly after sunset -- it would act most on W1; (5) the turf and thatch
insulate the soil from the surface more than IFS's 10 W/m2/K (a lower conductance cools the skin faster at night and
lets less of the soil's heat up); (6) the spin-up's soil itself too warm (Open-Meteo's archived air, or the IEMRE
wave the column starts on). A soil thermometer at 2 in read during a walk would separate (5)-(6) from (4).

### S31. What the 2-4 m patches of H99 might be (2026-11-18; none measured)

Candidates, each with the test that would tell:
  - THE WALK LAID A LITTLE OFF THE MAP. A record a metre or two from where it was read puts a shadow's edge, a tree's
    footprint or a paving edge on the wrong squares, and that makes patches of exactly this size. One known cause to
    rule out first: the page places a reading with the lidar's alignment shift (res.shift) and the walk scorer
    (analyse.js walkCheck) and pointsAt place theirs without it. Test: score each walk again slid by -3..+3 m east and
    north; a clear best away from zero is a placement error, and its size.
  - THE SURROUNDINGS ARE WARMER THAN THE AIR. The model has trees, walls and fences at the air's temperature; in sun
    they run above it, which would warm exactly the low-sky squares (the trend of H99). Test: the sky-view trend
    should vanish on an overcast or dusk walk (W1, all shade, is one: its trend alone).
  - SOMETHING ON THE GROUND THE MODEL DOES NOT KNOW: thin or dormant grass, bare soil, leaf litter, mulch (November).
    Test: the walk's own photos at the worst patches.
  - THE CAMERA'S VIEW: a square seen at a slant, or with a wall or trunk in it. Test: the residual by view angle
    within the main band, and by pass.
