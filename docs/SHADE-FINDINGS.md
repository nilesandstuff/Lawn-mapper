# Shade map: what has been measured

The shade map's own record (features session), kept the way
docs/DETECTOR-FINDINGS.md keeps the detector's: HARD FINDINGS are measured,
with their data named, and SPECULATION is labelled as such. A result without
its data is not a result. Scripts are in tools/ (shade-check-*.js), so any
of this can be run again.

## Hard findings

### 1. Under a full summer canopy, the model's light is right (NEON, 2022 and 2023)

NEON's ground light sensors (DP1.00066.001, a 1 m line sensor at the soil
under the canopy, every 30 minutes) against the tower top (DP1.00024.001),
on clear days only (the tower's light at least 85% of its best within two
weeks), against the page's own DLI share at the same spot from the same 3DEP
lidar (tools/shade-check-neon.js). Days with the leaves fully out:

| Site | 2023 measured / model | 2022 measured / model |
|---|---|---|
| SCBI (VA) | 2.4% / 2.4% | 2.2% / 2.3% |
| ORNL (TN) | 3.3% / 3.2% | 3.4% / 3.3% |
| HARV (MA) | 2.8% / 1.5% | 1.6% / 1.6% |
| BART (NH) | 1.2% / 0.8% | 1.0% / 0.8% |
| DELA (AL) | 3.6% / 4.2% | 4.0% / 3.4% |
| UKFS (KS) | 3.9% / 3.0% | 5.8% / 2.9% |
| GRSM (TN) | 2.4% / 1.7% | 2.8% / 1.6% |
| MLBS (VA) | 7.3% / 2.2% | 7.5% / 2.2% |

Within about a point at most hardwood sites. Forest floors, not lawns: this
tests the canopy's transmittance, which lawn trees share.

### 2. The leaf calendar was early in spring and late in fall; recalibrated

Measured the day half the leaves' shade arrived and half was gone, from the
ground sensors (geometric midpoint between winter and summer light, 21-day
running median), at eleven deciduous NEON sites, in 2022 and 2023. The old
rule (shade starting when the typical mean passes 10 C, half gone when it
drops back below 10 C) was 16-18 days early in spring on average (2-6 weeks
early in the South, about right in the North) and 13-16 days late in fall.

PhenoCam (canopy greenness cameras; 119 deciduous sites across the lower 48,
956 site-years, the 50% transitions of gcc_90) showed green-up near the old
date and green fading three weeks before the old fall date: the canopy
greens about 12 days before it shades, and the light comes back in fall as
the leaves turn, before they drop.

New rule (seasonal.js, 5), each part tested on data it was not fitted on:

| | spring error | fall error |
|---|---|---|
| old rule, NEON 2022 / 2023 | 21 / 19 days | 15 / 19 days |
| new rule, NEON 2022 / 2023 | 10 / 9 days (lag from the other year) | 12.5 / 11 days |
| PhenoCam green-up, each site from the other 118 | 7.2 days (old 10.7) | - |

- Spring: green-up when the typical mean passes 14.5 C, or 7.5 C under the
  summer's warmest where summers are cool (fitted on PhenoCam), and the
  shade half there 12 days later (NEON).
- Fall: half the shade gone two weeks before the 10 C day (NEON). A fitted
  fall shape did no better at NEON than the plain shift.
- A fixed spring temperature (15.2 C) fitted NEON's eastern forests well but
  put Seattle's leaves out in June: rejected.
- KNOWN WEAK: the Pacific Northwest. One PhenoCam site there; Portland comes
  out in early June, April in life (old rule: mid-May).

### 3. Southern pines are called deciduous and given summer leaves

At TALL (AL), JERC (GA) and OSBS (FL), pine forests, every tree within 20 m
of every ground sensor is called deciduous by the evergreen rule (sparse
pine crowns pass more than 0.2 of the winter sun). The model adds leaves
the pines never grow: in summer it passes 2-12% of the light where the
sensors measured 16-37%, in both years. The bare model is close at TALL in
winter (19% measured, 18% model). Hardwood sites are classified correctly
(no evergreens called at SCBI or ORNL).

### 4. In winter, the bare model is neither consistently bright nor dark

Leaves fully off, no snow (southern and mid-latitude sites): ORNL 27-41%
measured against 52-61% model, SCBI 24-34% against 38-51%, UKFS 29-41%
against 34-47%, but GRSM 25-40% against 21-24% and MLBS 24-38% against
22-33%. Northern sites (BART, TREE, STEI, UNDE, HARV in deep winter) read
near zero under snow and say nothing about trees.

### 5. Trees' summer shadows on lawns: right on average (NAIP, 53 photo-years)

USDA NAIP photos (Microsoft Planetary Computer, every leaf-on year, 60 cm
to 1 m) of the corpus lots (data/labelled-crowns.csv's 60 lots; 29 lots in
13 states had lidar, a crisp photo and enough buildings), against the model
at the moment of each photo (tools/shade-check-naip.js). The sun's position
and the photo's offset fitted on BUILDINGS' shadows only (open ground near
a roof that no tree touches at that sun); what shadow looks like in each
photo read off buildings too (grass inside a building's full shadow against
grass in full sun; shade = under half the direct beam, the model's own
definition); photos whose buildings' shadows are under 1.8x darker than sun
(haze) left out -- most of the 288 photo-years. Then the trees, with nothing
tuned on them, on grass the buildings leave in sun:

| summer, leaves on | photo | model |
|---|---|---|
| tree-reachable grass in shade | 16.4% | 18.4% |
| mean share of the direct beam there | 0.769 | 0.791 |
| agreement, cell by cell | 85.5% (90.5% off shadow edges) | |

Per photo, agreement has a median of 86% (10th percentile 70%). The
differences lean both ways (model darker by count of cells, brighter by
beam), so nothing to correct. The same photos scored with the BARE model
show 7.9% in shade: the leaves are what the photos see, and the model's
summer leaves are about the right density.

Newer lidar (the core session, 2026-10-13): nine of the corpus lots now
have a newer USGS flight published only as download tiles, which the shade
map cannot read (C81, C79, C24, C23, B25, B26, C30, C29, C39). Four of them
gave 5 of the 53 photo-years above, scored on the older octree. Without them,
48 photo-years: photo 16.6%, model 18.2%, agreement 85.8% -- no change. (For
a photo, the nearer flight in time is the right one, not the newest: four
of the five photos are closer to the old flight than to the new.)

### 6. Leaf-off photos are darker near bare trees than the bare model, but not as shadow

County photos (66 leaf-off frames) and Mapbox (13), read for leaf state
from the photo itself (crowns as green as the lawn, or not), the sun's
direction fitted on buildings (tools/shade-check-imagery.js): near bare
trees the photos are darker than the bare model in 69 of 79 (mean beam
share 0.873 model against 0.805 photo, county). But making the bare crowns
denser does not fit (tools/shade-check-bare.js, 37 frames): even 4x
denser leaves half the lots still too bright, and every step lowers the
cell-by-cell agreement (84.5% at 1x, 81.6% at 4x) -- the extra darkness is
not where the crowns' shadows fall. Most likely the ground under trees is
darker in spring (leaf litter, mulch, browner grass), not shaded. No change.

Unresolved: ten county photos that read as leaf-on put the model darker
than the photo (0.62 against 0.73); NAIP's 53 summer photos do not. They
may be spring flights with the leaves part out.

### 7. No better evergreen rule found (pines), tested four ways (2026-10-13)

Labelled trees: NEON's mapped stems with species (DP1.10098.001; 6,434
living canopy trees over 8 m on 426 plots at 16 sites, placed from survey
points good to ~0.2 m; evergreen by genus or species, larch and bald cypress
deciduous, live oaks and hollies evergreen), matched to their lidar crowns
(2,370 crowns, tools/shade-crown-features.js), plus the core's labelled lawn
crowns (186 matched). Scored with each site held out, by the light cost of
a mistake (9 per broadleaf left bare, 2 per evergreen given leaves):

| rule | cost | evergreens right | deciduous right |
|---|---|---|---|
| today's (winter-dense, not a dome) | 1538 | 71/516 | 1657/1729 |
| + crowns brighter than their neighbors | 1585 | 79/516 | 1650/1729 |
| + a bright group when a scene's crowns split in two | 1853 | 98/516 | 1604/1717 |
| almost none evergreen | 1079 | 8/516 | 1722/1729 |

- Within any one flight, evergreens return the laser 1.5-5x brighter than
  bare crowns (AUC 0.88-0.98 at 9 of 11 sites) and split fewer pulses; but
  the levels differ from flight to flight (bare crowns 0.06-0.61 of the
  ground), and a pine stand has no bare neighbors to be brighter than.
- In a leaf-off photo, an evergreen crown's green against the lawn's: AUC
  0.74 over 458 lawn-crown photos -- grass shows through bare crowns.
- Southern pines stay called deciduous; nothing here does better.
- Today's rule calls 72 bare deciduous crowns evergreen, nearly all on
  MIXED-season flights (HARV 46, BART 11, TREE 4): part of those scans saw
  leaves, so the crowns look winter-dense.

### 8. The phone's light sensor takes in the sun as about cos^2.5 of its angle (tilt tests, 2026-10-13)

The owner stood in the open and tilted the phone (Galaxy S21 Ultra, bare,
in hand) slowly in every direction, sun 38 degrees up, mostly clear: first
12:38-12:42 EDT with the screen on, then 12:43-12:46 with it off (as it is
at work). Workflow 35's window gave lux and orientation each second
(tools/shade-readings.js). The brightest readings (90th percentile) at each
angle between the sun and the screen's face, compass offset -14:

| sun off the face | 0-10 | 20-30 | 30-40 | 40-50 | 50-60 | 60-70 | 70-80 |
|---|---|---|---|---|---|---|---|
| screen on | 91k | 81k | 74k | 72k | 38k | 28k | 13k |
| screen off | 99k | 77k | 60k | 51k | 30k | 11k | 6k |
| 95k x cos^2.5 + 5k | 99k | 84k | 70k | 54k | 37k | 21k | 9k |

- Fitted with a loss that lets clouds only dim: power 2-2.5 best with the
  screen on, 2.5-3 with it off; plain cosine clearly worse in both. Face-on
  sun 90,000-110,000, sky 4,000-6,000, lux and orientation in step to the
  second. Adopted: 2.5, within a hair of the best in both.
- The phone's compass: the best fit turned its heading 26 degrees (screen
  on) and 14 (screen off) from true north. On the hopper the fitted
  mounting angle absorbs this for the heading; the face's tilt there is
  small (under 20 degrees), so the error in the sun's angle stays small.
- Adopted (truth.js sunGain, sunOrShadeAround): each reading judged
  against what sun and shade would read at its own angle (sun and shade
  levels fitted per 90-second window, so the day's haze drops out); readings where the two would differ by under 3x are left out,
  replacing the fixed 65 degree cut.
- On the one field visit at hand (2026-10-12's last, late afternoon): 82% of
  45 readings agree with the model, against 67% of 30 with the fixed cut
  (the same at power 2 and 2.5; 78% with the phone modelled at its true
  height, 50 inches, not 1 m -- two readings flip). One visit; not yet a
  result.
- On that visit the face-on sun came out at about 31,000 lux (median), a
  third of the tilt tests'; the owner confirms clouds were popping up after
  4 PM and it was late in the day.
- CLEAR-DAY FIELD CHECK (2026-10-13, the owner's work day, the phone bare on
  the hopper cover, one patch of cloud left out of the recording): each
  reading judged at its own angle (cos^2.5), half an hour at a time
  (workflow 35, levels):

| time (EDT) | sun up | face-on sun, median | brightest tenth | readings judged sun / shade |
|---|---|---|---|---|
| 10:00 | 23 | 50,400 | 78,800 | 481 / 80 |
| 10:30 | 27 | 39,300 | 67,200 | 107 / 142 |
| 11:00 | 30 | 45,400 | 64,600 | 164 / 52 |
| 11:30 | 35 | 61,700 | 88,900 | 103 / 33 |
| 12:00 | 36 | 63,600 | 91,500 | 288 / 72 |
| 12:30 | 38 | 63,300 | 90,200 | 262 / 142 |
| 13:00 | 39 | 71,000 | 94,500 | 356 / 22 |

  With the sun 35-39 degrees up, the brightest tenth of the field readings,
  brought to face-on by cos^2.5, is 89,000-95,000: the tilt tests' level
  (90,000-100,000, same sun height). The curve carries over from the hand
  to the hopper. The median sits about a third lower than the brightest
  tenth (dappled light and part-shade among the readings judged sun). At
  the same sun height (26-31 degrees), yesterday's cloudy late afternoon
  read 31,000 against today's 39,000-45,000.

### 9. The phone agrees with the model 95% where the model is sure of sun and 89% behind buildings (field check, 2026-10-13)

The owner's full working day (clear, one patch of cloud left out of the
recording; 23 visits, 3,883 readings judged), scored by
tools/shade-field-check.js (workflow 35, check). The truck was found from his
routine at each stop and its readings left out (public/shade/truck.js). The
sun was placed for each reading's time and place, each reading was judged at
its own angle, and the phone's angle on the hopper was fitted per stop (it
ranged 234-302 degrees; one fit for the whole day failed). Lidar: the
2016-18 leaf-off flight under every stop. Leaves by the calendar: 21% on.
The model's confidence, from the beam at the reading and at 8 points 3 m
around it (GPS error):

| where | readings | phone agrees | the misses |
|---|---|---|---|
| open: model sure of sun | 1,879 | 95% | all "model too bright" (phone read shade) |
| behind a building (no leaves involved) | 84 | 89% | all "model too dark" |
| deep tree shade | 33 | 33% | all "model too dark" (phone read sun) |
| edges, thin crowns (model unsure) | 1,887 | 67% | too dark 414, too bright 207 |
| all | 3,883 | 81% | |

- The phone method is sound: where the answer is known without trees
  (open lawn, building shadows), it agrees 89-95%. The open misses (5%) are
  shade the 2018 lidar does not hold, or the operator; the building misses
  are GPS within a few meters of a wall.
- Near trees the model is too dark twice as often as too bright; a third of
  those misses (127 of 414) are one new build the lidar predates.
- WITHOUT THE CLOUD RULE (2026-10-14; the owner records only in clear sun,
  so a run of shade over a minute is no longer dropped as a likely cloud):
  the same day, 4,078 readings scored (195 more), agreement 81% still;
  open 95% of 1,899, behind a building 87% of 86, deep tree shade 55% of
  51 (from 33% of 33: the long shade the rule dropped was real shade),
  edges 68%. Where the leaves decide (466): calendar 284, full 252, bare
  214.
- FLECKS OF SUN ARE RARE (2026-10-14; the owner re-uploaded the day's
  exports, stored the new way: each second's median and brightest of ~4
  samples): of 22,917 seconds, 133 (0.6%) had a brightest sample over 3x
  the median and over 10,000 lux. Scored on medians: 3,913 readings, 80%
  agree (81% on means); open 95%, behind a building 91%, deep tree shade
  49% of 57, edges 66%. So averaging flecks into shade is not why the
  phone reads sun in deep tree shade. The 4:05 PM stop (tree line along
  one side) did not split clearly into sun and shade on medians and was
  not scored.
- The truck: at every stop the anchors where the phone is set down and
  picked up agreed within 0-2.5 m (one spot per stop). Its shadow, with
  the sun 25-39 degrees up, falls almost entirely inside the 10 ft margin.
- WHERE THE LEAVES DECIDE (the model's full and bare canopies disagree; 389
  readings): the phone agreed with the calendar's 21% at 221, with full
  leaves at 181, with bare trees at 208. One stop (1:00-1:26 PM) gave 102 of
  its 104 to bare trees: a NEW BUILD (owner), built after the 2016-18
  flight, so the model there still holds what stood before (trees since
  cleared, no house); its near-tree misses were 127 too dark, 3 too
  bright. Without it: calendar 208, full 179, bare 106 of 285. Stop by stop it varies: some fit full leaves (2:44, 4:05), one fits
  bare. The owner saw most trees still holding most of their leaves, with
  one lot losing many (its trees to the south). As finding 2 found at NEON,
  the shade goes before the leaves fall.

### 10. The owner's stops: newer photos agree with the 2016-18 lidar; one stop flags thinner trees (2026-10-14)

Every stop of 2026-10-13 in 120 m squares, against the county's own flights
(Ottawa 2024, 2021, 2018, 5.6 cm) and Mapbox, the sun and offset fitted on
buildings' shadows, shade cell by cell on grass the trees reach, each photo
scored against the lidar's trees bare and in leaf (workflow 35, photos;
tools/shade-field-photos.js; fetched straight from the sources -- the live
site refuses GitHub's runners):

| photo | squares | read as | agree, trees bare | agree, trees in leaf |
|---|---|---|---|---|
| county 2024 | 31 | all leaf-off | 92% | 87% |
| county 2021 | 19 (18 hazy) | 15 leaf-off, 3 mixed, 1 on | 87% | 82% |
| county 2018 | 23 | all leaf-off | 91% | 85% |
| Mapbox | 6 (31 hazy) | leaf-off | 81% | 79% |

- No usable leaf-on photo over his stops: the 2021 flight, leaf-on by eye
  over one park, reads leaf-off at 15 of 19 squares here (the crowns not yet
  as green as the lawn: early spring). So the summer canopy cannot be
  checked from photos in his area; NAIP (finding 5) remains the summer test.
- Bare-tree shade agrees 87-96% stop by stop: no wholesale change since the
  flight. The one stop that stands out is 4:28 PM: the lidar has shade the
  photos do not show on 9-13% of grass (2018, 2021, 2024 alike), against
  1-4% elsewhere -- the same stop where the phone read sun at 19 of 24
  readings in the model's deep tree shade (finding 9). Thinner or fewer
  trees there than the lidar holds is the likely reading.
- The new build (1:00 PM) shows 3-9% shade in the photos the lidar lacks;
  not a clear signal at this scale.

### 11. The tree misses are not the leaf filling, the solid fill, or a low sun (field check, 2026-10-14)

Owner's question, looking at the 4:28 PM stop: is the leaf filling putting
crowns lower than they stand, and is each reading judged at its own time?
Workflow 35 (check, 2026-10-13; tools/shade-ray-check.js), 3,913 readings:

- TIME: each reading's sun is placed at its own second and spot; 4:28 PM on
  Oct 13 checked by hand (24.7 degrees up, azimuth 230), agreeing with sun.js to 0.1.
- On the 430 rays the model calls shade and the phone read lit, the optical
  depth by source (median shares): the laser's own leaf-off branches 78%,
  leaves among those branches 12%, leaves BELOW the lowest branch 0%, the
  solid fill under dense crowns 0%. Stopped a median 5.8 m up and 7 m away.
- Removing the low leaves changes 3 readings in 3,913; the fill, 1. Bare
  trees would turn 117 of the 430 to sun (92 of them the new build's).
- Crowns clumped (x0.7, x0.5 per meter, Beer's law along a long slant): no
  better (3,134 and 3,164 against 3,143).
- Through trees, by sun height: under 25 degrees 201/359 agree, 25-32 173/266,
  over 32 464/793. No fall-off as the sun drops.
- 4:28 PM alone: the misses' light was stopped 8.4 m up, 17 m away, sun 23
  degrees: mid-crown in trees the photos (10) already show thinner than the
  2018 flight.

The mechanism the owner suspected is real (seasonal.js fills a clump's
leaves from its 10th-percentile return height, so a shrub joined to a tall
tree starts the tree's leaves low; tested on a synthetic tree), but on
these readings it carries none of the error.

### 12. No steady GPS bias; the stops' best moves are small and scattered (field check, 2026-10-14)

Owner: "my gps should also be adjusted to match our version of reality."
FRAMES: the lidar is moved from NAD83 into the global frame the phone's GPS
uses (datum.js, about 1 m); the plate's drift since the 2018 flight is
about 15 cm. The check view also moved the lidar onto the photo (the
match's left-over move) but NOT the readings; fixed 2026-10-14 (truth-ui.js
moveTrack). The field check never applies the photo move, so its numbers
(9, 11) were in one frame all along.
GPS BIAS: each stop's whole track moved in 1 m steps up to 4 m, scored
against the same model (2026-10-13, workflow 35):
- the day as a whole fits best NOT moved (3,143 of 3,913);
- stop by stop the best move scatters: 1E 1N, 4E 4N (the new build), 2W 1S,
  none, none, 2E 1N, 1E 1S, 1W 1N, 1E 3N, 1E 4N, none;
- gains are small, 0-13 readings a stop (the best of 81 moves always gains
  a little by chance). 4:28 PM: 113 to 126 of 195 at 1E 3N, still 65%.
So a phone GPS that wanders a meter or few from stop to stop, and no
correction that fits the day. Fitting each stop's move to the readings
would score the model against itself; not done.

### 13. Against leaf-on lidar: the fill is close; open ground near trees a little dark (NEON, 2026-10-14, CORRECTED)

Owner: "how trees are being filled in ... compare our fill model with hard
reality." tools/shade-check-leafon.js: the page's model from the 3DEP
leaf-off cloud with full summer leaves (OURS) against the same canopy maths
on NEON's peak-greenness lidar of the same trees (LEAF-ON; nothing filled),
flights a year or less apart: UKFS (KS, 2015/2016-07), SCBI and BLAN (VA,
2020-21/2021-08), ORNL (TN, 2015-16/2016-06); MLBS found no tile at 25-60%
tree cover. 32 windows of 250 m, 2 NEON tiles a site picked for 25-60%
cover; clouds lined up by canopy and roof tops (all within a meter). Light
at 1.27 m for the sun 20-65 degrees up from five directions.

CORRECTION, same day: the first numbers here (open ground 85%, our crowns
24% wider) were a bug in the check, not the model -- NEON points in the
overlap of neighbouring windows went to the first window only, leaving 40 m
strips of the others with no leaf-on data, read as open ground. Fixed in
readTile; the numbers below are from the fixed run.

The leaf-on model is scored two ways, because under a dense leaf-on layer
the laser saw nothing and canopy.js fills solid to the grass (right under a
roof, a guess under a tree): with that fill (A), and with it under roofs
only (B, the fairer one for trees).

| Place | agree (B) | ours too dark / too bright (B) | mean beam leaf-on / ours (B) | agree (A) |
|---|---|---|---|---|
| OPEN, within 20 m of trees | 93% | 6% / 1% | 0.85 / 0.80 | 93% |
| under a crown edge (3 m) | 83% | 12% / 5% | 0.39 / 0.33 | 85% |
| deep under canopy | 92% | 7% / 1% | 0.12 / 0.06 | 97% |
| under a small crown (<300 m2, ~400 points) | 76% | 20% / 4% | 0.46 / 0.34 | 75% |

- FOOTPRINT: ours covers 102% of the leaf-on crown columns (7% of ours
  where leaf-on has none) -- right, within the flights' year apart.
- The lawn's case, open ground near trees, agrees 93%, leaning dark: ours
  passes 0.80 of the beam where leaf-on passes 0.85.
- Fill changes scored on the same windows (B), none worth more than a
  point or two anywhere: no footprint widening (open 93%, beam 0.81; edge
  84%), crowns thinned over 2 m to the edge (93%, 0.81; small crowns 77%),
  leaves where the winter branches are (93%, 0.81), crown base per column
  (93%, 0.80; small crowns worse, 73%), each column's own top (93%, 0.82;
  edge 82%).

### 14. The shipped fill is the best of those tried; GPS error explains about 20 of the 34 missing points at shadow edges (2026-10-14)

FILL CHOICES (seasonal.js `fill`; all scored on finding 13's 32 NEON
windows, leaf-on model without fill in trees). None beat the shipped fill by
more than a point or two at open ground near trees; the most balanced, no
footprint widening plus each column's own top (open beam 0.84 against
leaf-on 0.85, edges 0.42/0.39, deep 0.11/0.12), was then held to NEON's
GROUND LIGHT SENSORS (finding 1's eight sites, 2023, clear leaf-on days,
same code):

| Site | measured | shipped fill | no widening + own top |
|---|---|---|---|
| SCBI | 1.9% | 2.4% | 8.9% |
| ORNL | 3.1% | 3.3% | 6.1% |
| HARV | 2.8% | 1.6% | 2.7% |
| BART | 1.2% | 0.8% | 1.8% |
| DELA | 2.4% | 4.3% | 6.4% |
| UKFS | 3.4% | 3.0% | 6.9% |
| GRSM | 1.5% | 1.8% | 2.8% |
| MLBS | 5.6% | 2.3% | 4.0% |

Mean miss 1.0 point shipped, 2.6 the alternative: the closing and the
tallest-neighbour top are what make a closed canopy's floor right. On the
owner's 2026-10-13 readings (21% leaves) the alternative gained 45 of 3,913
(80% to 81%). Not shipped. Also tried: crowns thinned to the edge, leaves
where the winter branches are, crown base per column, a lower leaf-area cap
(4, 3), own top only within 2-4 m of the edge -- none moved open ground by
more than 0.02 of the beam.

GPS CEILING (tools/shade-field-check.js gpsCeiling; 2026-10-13): if the
model were exact and the phone's fix wandered by its own reported accuracy
(median 3.8 m), agreement would be at most: open 100% (actual 95%),
behind buildings 99% (91%), deep tree shade 100% (49%), shadow edges ~80%
(66%). So at edges GPS costs about 20 of the 34 missing points; deep tree
shade's misses are not GPS at all (the trees; see 9, 10).

OPEN SUN READ AS SHADE (95 of 1,910 on 2026-10-13): spread evenly over
where the sun stood from behind the operator (2-8% in every 15-degree band
from 30 to 180 degrees; 8% with the sun in front), the tilt gain, sun height and
speed the same as the open readings read right. No pile-up just past the
35-degree rule: the operator's shadow is not wider than the rule; these
look like scattered misses (GPS near things the 2018 lidar lacks, the
odd vehicle), not a flaw of the method.

NO LAG between the light and the GPS (2026-10-13, lagScan): the phone's
verdict against the model at the track k seconds later agrees 73.7, 75.5,
77.8, 80.3, 80.5, 78.7, 76.7% for k = -3..+3 (edges 55.0 to 65.8%, best at 0):
the two streams line up to within about half a second. (A lag would run
along the way the mower goes, which the whole-track moves of finding 12
cannot see.)

3D GROUND: the light has always been computed on the lidar's ground (each
ray starts at its point's ground height; the beam falls on the ground's own
slope; hillsides shade themselves). Tested on bare slopes of 6-31 degrees with
the sun 10-35 degrees up: self-shadow exactly where the sun is behind the
slope, none from the 1 m grid's steps. Only the picture lay flat; since
2026-10-14 it drapes on the lidar ground when the map is tilted.

Also seen (not acted on): in NEON's leaf-off and in-between seasons the
model is far too bright on forest floors (SCBI leaf-off 24.6% measured,
45.7% model; ORNL 27.9% / 58.2%; between: SCBI 5.9% / 10.3%, ORNL 6.8% /
16.1%) -- finding 4's winter question, and October is "between".

### 15. Bare forest floors in winter: mostly too bright, and wood seen from the side fits 9 of 11 sites (NEON, 2026-10-14)

NEON's ground light sensors on clear leaf-off days, 2023 (tools/shade-check-
neon.js), the shipped model against one where bare wood stops more of a low
sun than the near-vertical laser saw (rays.js woodScale: 60% of the wood
area upright like trunks, G = 0.2 + 0.38 sin(zenith) against the laser's
G at 10 degrees; leaf-off days only). Measured / shipped / wood-from-the-side, % of
the open sky's light:

| Site | 3DEP flight ends | measured | shipped | wood 0.6 |
|---|---|---|---|---|
| SCBI | 2021-01 | 24.6 | 45.7 | 31.7 |
| ORNL | 2016-01 | 27.9 | 58.2 | 38.6 |
| DELA | 2021-01 | 21.8 | 49.8 | 31.4 |
| UKFS | 2015-03 | 29.3 | 39.1 | 21.3 |
| TALL | 2017-03 | 21.0 | 26.3 | 16.7 |
| LENO | 2023-03 | 17.0 | 29.4 | 13.8 |
| JERC | 2018 (mixed) | 17.0 | 23.6 | 13.0 |
| HARV | 2014-12 (mixed) | 15.9 | 23.1 | 12.4 |
| BART | 2018-05 (mixed) | 3.0 | 5.2 | 3.7 |
| GRSM | 2016-04 | 25.7 | 22.1 | 11.0 |
| MLBS | 2017-04 | 31.7 | 27.8 | 14.2 |

Mean miss 11.9 points shipped, 7.6 with the wood from the side (30%
upright: 10.2 over the first eight). The two it makes worse are the two
flown in April in the mountains -- where buds and early leaves may already
be in the "leaf-off" cloud, so the model is dark there before any
correction. Left out: STEI and TREE (northern Wisconsin; sensors near dark
all winter, snow on them most likely), BLAN (its sensors disagree with the
model even in summer, 6% against 50%: not under the trees the lidar shows),
SERC and CLBJ (no 3DEP lidar at the sensors). Also the ratio of shipped to
measured falls as the winter sun climbs at the southern sites (ORNL 2.6x in
December, 1.6x in March) -- what wood seen from the side predicts.

NOT SHIPPED: it would need a rule by flight month, the leaf-off season
hardly matters to a growing lawn, and the owner's October lawns lean the
other way (too dark near trees, 9, 11, 14). Noted in passing: in the pine
savannas the model is far too DARK in summer (TALL 16% measured, 5% model;
JERC 22% / 3%; OSBS 30% / 13%) -- the pines question of finding 7. With
no leaves added at all (the canopy as flown, SHADE_NOLEAVES), May to
September: TALL 16.9% measured, 42.1% model; JERC 24.3% / 41.6%; OSBS
32.7% / 67.7%. The truth lies between: the summer leaves are going onto
trees that should not get them (pines called deciduous), or too many.
CONFIRMED for the first: within 40 m of the sensors 0% of the crown columns
are called evergreen at TALL and OSBS, 0-2% at JERC (pines 19-24 m tall):
open pine crowns pass more than the 0.2 of the winter sun the rule (2)
asks of an evergreen, so they get a deciduous crown's full summer leaves.
Finding 7 found no better rule four ways; this puts a number on what it
costs in pine country (10-20 points of the day's light under the canopy).
Finding 7's rules were rescored with each crown's OWN cost of a mistake
(either mistake puts a crown at the other of its two lights, bare as flown
or in full leaf, so it costs ln(winter share / 0.064) whichever way; the
old fixed 9:2 came from the two classes' medians). Today's rule 958, none
evergreen 958, adding "a crown carried high on its trunk" (pines' crown base
sits 0.39-0.44 up the tree against 0.22-0.31 for the broadleaf at the same
sites) 1,000-1,027: it catches up to 39 of TALL's 152 pines but calls more
lawn broadleaf evergreen (112 of 134 right, against 133). The verdict stands:
the winter laser alone cannot tell an open pine from a bare broadleaf -- in
pine country the pines are MORE see-through in winter (median 0.52-0.72)
than the broadleaf beside them. A map of forest types (pine regions) as a
prior is the next idea, TRIED the same day: the US Forest Service's forest
type groups (FIA Forest Atlas, 250 m, imagery.geoplatform.gov ImageServer
USFS_EDW_FIA_ForestAtlas_TreeSpecies_109; TALL and OSBS read longleaf/
slash pine, JERC oak-pine, SCBI oak-hickory, HARV maple-beech-birch). Rule:
in a loblolly/shortleaf, longleaf/slash or oak-pine pixel, a crown carried
high (crown base over 0.35 of its height) is evergreen; elsewhere today's.
Per-crown cost 958 -> 651 over all labelled crowns (TALL 315 -> 137, OSBS
264 -> 160, JERC 115 -> 78) -- but on LAWNS 53 -> 65: of the 17 labelled
lawn crowns in mapped pine country 16 are broadleaf yard trees, and 5 of
them carry their crowns high and flip. Not shipped: the map is for lawns,
and the lawn sample there is small. More labelled Southern lawn trees would
decide it.

### 16. Lawn trees filled their own way; the phone's bounce is not the problem (2026-10-14)

Owner, 2026-10-14: "forest canopies behave differently from lawn canopies
... We care much more about lawn trees." The fill change that finding 14
turned down (no widening + each column's own top) won on both lawn-like
tests and lost only under closed forest. So, by crown: a crown in a clump
under 2,000 m2 keeps its own top and is not widened by the closing, and so
do a big canopy's columns within 3 m of its edge; inside closed canopy the
closing and the tallest-neighbour top stay (seasonal.js LAWN_CLUMP_M2,
LAWN_EDGE_TOP_M; SHIPPED as the default 2026-10-14). On the three yardsticks:

| | shipped before | lawn-tree fill |
|---|---|---|
| NEON leaf-on, open ground near trees (beam; leaf-on 0.85) | 0.80 | 0.83 |
| NEON leaf-on, under a crown edge (beam; leaf-on 0.39) | 0.33 | 0.38 |
| NEON leaf-on, deep canopy (beam) | 0.06 | 0.07 |
| NEON ground sensors in leaf, hardwood sites (8) | 1.0 pt mean miss | unchanged (SCBI 2.4, ORNL 3.3, UKFS 3.0...) |
| NEON ground sensors in leaf, TALL pine savanna (16.2% measured) | 4.8% | 6.7% |
| owner's readings 2026-10-13 (21% leaves) | 3,143 / 3,913 | 3,157 / 3,913 |

Small, and nowhere worse.

PHONE BOUNCE (owner: the phone is taped to a vinyl hopper cover that bounces
on rough lawns). 2026-10-13: judged as if the phone lay flat (no
orientation at all) 81% of 3,836, with its orientation 80% of 3,913 -- the
orientation neither helps nor hurts measurably (the face is within 10
degrees of level 93% of the time). By how far the face swung since the
second before: 0-2 degrees 82% (1,716 readings), 2-5 79% (1,518), 5-10 78%
(218), over 10 (12, too few). Shadow edges 65-67% at every swing. The light is a
per-second median of ~4 samples, which damps a bounce; the bumpy seconds
cost a few points, not the edge misses.

### 17. Overcast readings: the barometer reads the lidar's ground to 0.17 m; the sky view explains the light; the leaves were still mostly on (2026-10-14)

Owner, 2026-10-14: an overcast day, two short recordings kept off the site,
with the barometer and compass added. tools/shade-overcast.js (counts and
fits only). Both recordings are short -- one yard with trees (about 4.5
minutes moving, 254 readings, ~40 m across) and one open lawn (4 minutes) --
and readings a second apart are not independent: the barometer result is
hard; the leaf result is one yard and goes under speculation.

BAROMETER. The phone's relative altitude against the lidar ground under
each GPS fix, with a straight-line drift for the weather (-0.15 m/min,
measured at the same time): off by 0.17 m (SD) over 3.5 m of relief,
correlation 0.98. GPS altitude: 0.54 m, 0.82. Shifting the track up to 6 m
each way, the best fit is at no shift (0, 0): the GPS track sits on the
lidar's ground where it says it does, here within about 1-2 m north-south
(the slope's direction), poorly fixed east-west (the yard is flat that way).
An independent check of the GPS-to-lidar frame (12), with no photo in it.

COMPASS: adds nothing. Sensor Logger's compass bearing against the
orientation sensor's heading: spread +-90 degrees (it reads the magnet in
the phone's own frame; the orientation sensor already fuses it with the
gyro, which is what the checks use).

SKY VIEW. With no sun every lux comes from the sky at large, so the
readings test the diffuse half of the light (climate.js dliOn x skyView) --
which sunny readings cannot. The sky darkened 35% in nine minutes while the
phone stood still, so each reading is set against its neighbours within 45 s.
In the yard with trees, how well the model's sky view explains the light's
rises and falls along the track (correlation of the detrended logs):

| sky view | corr | median miss |
|---|---|---|
| none (light = sky alone) | - | x1.41 |
| the map's (even sky, level surface), the calendar's 14% leaves | 0.49 | x1.22 |
| CIE overcast sky | 0.51 | x1.22 |
| CIE sky through the phone's cos^2.5 sensor | 0.56 | x1.20 |
| the top 30 degrees only | 0.65 | x1.15 |
| phone's, leaves 0% / 30% / 50% / 70% / 100% on | 0.47 / 0.63 / 0.70 / 0.74 / 0.77 | x1.24 / 1.19 / 1.16 / 1.17 / 1.21 |

The model's sky view does explain the light under trees (0.49-0.77, against
nothing without it). The phone's narrower sensor fits better than the map's
cosine, as finding 8 says it should: a phone reading weights the sky
overhead more than grass does, so comparisons must use the phone's
weighting; the map's own (for the grass) stands. On the open lawn the sky
view barely varies (median 0.83-1.0) and explains little (corr 0.1-0.2).

LEAVES, FROM THE SUNNY READINGS (2026-10-13, workflow 35's new leaf share
scan; the owner, 2026-10-14: "the vast majority of trees have probably 75%
of their leaves, not sure I've seen any in lawns that were below 50%").
Agreement at each leaf share, without the new-build stop (whose trees are
gone, finding 9):

| leaves on | 0% | 15% | 30% | 50% | 70% | 85% | 100% |
|---|---|---|---|---|---|---|---|
| where the leaves decide (134) | 36 | 72 | 89 | 91 | 92 | 95 | 98 |
| all scored (3,588) | 2,918 | 2,954 | 2,971 | 2,973 | 2,974 | 2,977 | 2,980 |

Rising all the way to full leaves; the calendar's 21% sits near 15-30%.
(Finding 9's count, which favoured the calendar over full leaves, was made
before the lawn-tree fill, 16.) With the new-build stop the day favours
bare trees (124 of 225), all of it that one stop.

### 18. Twice-flown streets: none in broadleaf towns; the catalogue's seasons are right (2026-10-15)

The bookmarked test (owner, 2026-10-14), tools/shade-check-twice.js. Every
pair of 3DEP flights whose outlines overlap, one flown June-September and
one leaf-off by WESM's dates, within 3 years, east of 100 W: 47 pairs, and
every one is Florida, the Gulf coast, the Plains or Nebraska river work.
Windows in Census urban areas with houses (3%+ roofs) and trees (10%+):
6, all Florida (Jacksonville 2007, Palm Beach 2018-19), 2007-era densities.

| Florida, 6 windows | leaf-on flight | ours (from the bare flight) |
|---|---|---|
| open ground within 20 m of trees, mean beam | 0.84 | 0.85 (agree 89%) |
| under a crown edge | 0.44 | 0.60 (agree 64%) |
| deep under canopy | 0.21 | 0.51 |
| sky view, open near trees | 0.82 | 0.83 |
| sky view, under a crown edge | 0.43 | 0.59 |

Open ground near trees right; under crowns too bright. Weak evidence for a
Michigan lawn: the bare flight itself already passes 0.56 of the beam under
deep canopy that the summer flight has at 0.21, so the winter laser saw
sparse crowns the summer laser saw dense -- old low-density flights,
evergreens called from a thin winter cloud, or cypress and other Southern
deciduous trees; not separable from six windows.

A second pass sampled 60 eastern and midwestern metros by the POINTS' OWN
GPS CLOCKS (flightDays), not WESM's dates: no sample point anywhere had a
summer flight and a bare flight within 3 years. The test the owner asked
for cannot be run on northern broadleaf streets from the public catalogue.

WESM'S SEASON LABELS ARE RIGHT: of 145 flights sampled whose WESM season
was on or off, the points' clocks agreed on 144. The one miss is
USGS_LPC_PA_Allentown_2016_LAS_2017, listed as August 2016 and flown on
2016-03-26 (leaf-off). The map's season call (find.js leafSeason from
WESM) stands; no change needed.

SATELLITE LEAF-FALL DATES (MODIS MCD12Q2 MidGreendown, 500 m, median of
2014-2023, 3 x 3 pixels) against the calendar's half-shade-gone day:

| | satellite | calendar | satellite minus calendar |
|---|---|---|---|
| HARV / BART / UNDE / TREE (northern forests) | Oct 7 / Oct 3 / Sep 24 / Sep 21 | Oct 10 / Sep 26 / Sep 24 / Sep 24 | -3 / +7 / 0 / -3 |
| SCBI / SERC / BLAN / UKFS / MLBS / GRSM | Oct 7 / 12 / 20 / 2 / 1 / 14 | Oct 22 / 27 / 22 / 18 / 16 / 24 | -15 / -15 / -2 / -16 / -15 / -10 |
| ORNL / DELA (south) | Oct 5 / Sep 28 | Oct 29 / Nov 19 | -24 / -52 |
| the owner's neighbourhood | Oct 27 | Oct 5 | +22 |

At forests the satellite runs 0-15 days EARLIER than the calendar (colour
fades before the shade goes, finding 2); at the owner's it runs 22 days
LATER, so about a month later than forest behaviour predicts. CAVEAT: a
500 m suburban pixel is half lawn, which stays green to frost and drags
the green-down date late; the satellite cannot separate the trees from
the grass there. The owner's eyes, the overcast sky view and the sunny
leaf scan (17) remain the evidence that the lawn trees were in leaf.

### 19. The branch floor: leaves and a tree's solid fill end at its lowest branches; the laser's own clock dates each flight (2026-10-15)

Owner, 2026-10-15: "just because we didn't measure a real world example
where that caused issues, doesn't mean we shouldn't fix it... A lone tree
on top of a hill could be falsely predicted to have way more shadow when
the sun is low." Rule adopted: a change toward how trees are is made
unless a measurement shows it hurts.

THE FIX (seasonal.js, SHIPPED as the default): a column's leaves start at
its BRANCH FLOOR, the height under which only a tenth of the crown returns
within 2 m fall (the tenth, not the lowest: the lowest-return rule made
small crowns 6 points too dark on NEON's leaf-on laser, one stray return
dragging a crown's leaves to the grass), not at its clump's base; and a
tree's solid fill under a layer nothing got through ends at that floor too
(a pine's trunk in open air; a spruce reaching the grass stays solid;
roofs untouched; canopy.js now records what it filled). In the test scene
(a tall tree, crown 8-16 m, joined to a 3 m shrub, the sun 20 degrees up
passing under the crown) the old fill let 4% of the sun reach the phone
behind it, the fix 100%; straight down through the crown the shade is
unchanged.

MEASURED, each part alone and together (the three yardsticks):

| | NEON leaf-on laser (open / edge / deep / small crown, beam vs truth) | NEON forest floors in leaf (measured 1.9 / 3.1 / 3.4 / 2.8%) | owner's readings 2026-10-13 |
|---|---|---|---|
| shipped before | 0.83/0.85, 0.38/0.39, 0.07/0.12, 75% 0.38/0.46 | 2.4 / 3.3 / 3.0 / 1.6 | 3,157 of 3,913 |
| floor (10th pct) alone | 0.83, 0.39, 0.07, 76% 0.38 | 3.5 / 3.1 / 3.3 / 2.0 | - |
| unfill alone | 0.83, 0.38, 0.07, 76% 0.40 | 2.4 / 3.3 / 3.0 / 1.6 | - |
| leaves where the branches were (spread) | 0.83, 0.39, 0.08, 76% 0.40 | 5.2 / 5.0 / 3.9 / 2.2 | - |
| floor + unfill (SHIPPED) | 0.83, 0.39, 0.08, 77% 0.40 | 3.5 / 3.1 / 3.3 / 2.1 | 3,153 |
| floor + spread + unfill | 0.83, 0.39, 0.09, 77% 0.41 | 5.5 / 4.9 / 4.2 / 2.5 | 3,153 |

"Leaves where the branches were" (muOn weighted by the leaf-off returns
per cube) brightens closed forest floors by 2-3 points: the winter laser
sees a canopy's top branches far more than its lower ones, so leaves
weighted by returns sit too high in a forest. Not used. The shipped pair
is better or equal on the laser, neutral on the floors (3 of 4 sites
nearer; mean miss 0.60 against 0.58 points), and 4 readings of 3,913 lower
on the owner's day: within noise all three ways.

CROWN "CLUMPING" (x0.7, x0.5 per meter) is not shipped and is not a
missing piece of physics: the model is a 3D block model, so a ray through a
crown's edge already crosses fewer leafy blocks; the test only thinned
every crown. The leaf density per block is an effective value that already
holds within-crown clumping (seasonal.js 3), and two yardsticks put it
about right (edges 0.39 = 0.39; forest floors within a point).

THE LASER'S OWN CLOCK (las.js gpsMs, gpsTimes; ept.js flown; find.js
flightOf; the page and shade-site.js). WESM, the catalogue the map asked
for a flight's dates, answered every query with an error body for hours
on 2026-10-15; with no season the light worker added no leaves and every
tree stood bare. Now each flight's dates come from the points' GPS times
(right for 144 of 145 flights sampled across 60 metros, 18); WESM is the
fallback for files with no usable time. Entwine's node files on AWS say
"week time" in the header and hold adjusted standard time, so the value
decides (under a week: unusable; else standard). One project can hold two
flights years apart in one box (Ottawa County: April 2016 and April 2018),
so the season is judged node by node.

### 20. The leaf calendar runs on this year's weather (2026-10-15)

Owner: "leaf drop should be determined by weather." Until now the calendar
(seasonal.js leafCalendar, 2 and 5) ran on the typical year alone: ten
years of NASA POWER pooled day by day. Now (climate.js yearAsItIs;
worker/src/shade.js weatherNow, in the /api/shade/climate answer as
tMeanNow and weather) the year it runs on is:

- the days already lived, as NASA POWER observed them (daily T2M, three
  days behind on 2026-10-15);
- the week ahead from the NWS point forecast (api.weather.gov; US only,
  skipped where it does not answer; day and night periods averaged);
- beyond that the typical mean plus the anomaly of the last 14 observed
  days, fading with a 20-day e-folding (a warm fortnight makes a warm week
  likely, less so next month);
- then a +-7-day running mean, as the typical year is pooled, so one hot
  day greens no canopy.

What it did on 2026-10-15 (the day the leaves come out / half the shade
gone / bare; share of the leaves' shade on Oct 14):

| | typical year | this year as it is |
|---|---|---|
| the owner's county (lake side; the last 14 days +0.3 C) | May 21 / Oct 12 / Oct 26; 0.43 | May 22 / Oct 15 / Oct 29; 0.54 |
| Minneapolis (the last 14 days +3.8 C) | May 11 / Sep 28 / Oct 12; 0.00 | May 12 / Oct 11 / Oct 25; 0.39 |
| Atlanta (+0.2 C; a warm February) | Mar 25 / Nov 5 / Nov 19 | Feb 25 / Nov 6 / Nov 20 |

The owner's county, by POWER: +3 C in early September, -3 C from Sep 19 to
Oct 6, +2 to +4 C from Oct 7. A 30-day memory averaged that to -0.7 C and
moved nothing; 14 days is the persistence window used. Atlanta's February
green-up is the spring rule reacting to a warm February: PhenoCam's
cameras fitted that rule on typical years, and a warm spell in February
greening Atlanta's oaks on Feb 25 is early by a month or more -- the
spring side wants a check against this year's PhenoCam before the
anomaly is trusted there (SPECULATION below).

HOW THE YEAR IS READ (same day, after two false starts): by HEAT SUMS.
Green-up is the day this year's warmth accumulated since the typical
coldest day (degree-days over 5 C) reaches what the typical year had
accumulated by its own green-up day; leaf-fall the day the cooling (under
15 C) accumulated since the typical warmest day reaches the typical year's
at its own 10 C crossing. The thresholds are the typical year's own, so
the typical year reads the same either way, and each sum only grows, so
there is one crossing. The first version took the crossings as the
typical year does (the first day over the line): a warm February greened
Atlanta on Feb 25. The second took the LAST day over the line before
midsummer or midwinter: Dallas's winter hovers at 10 C for weeks and its
fall moved to Dec 28, bare Jan 11, live for 25 minutes. The heat sums on
2026-10-15: the owner's county May 18 / Oct 16 / Oct 30 (typical May 21 /
Oct 12 / Oct 26), Dallas Feb 27 / Nov 20 / Dec 4 (Mar 10 / Nov 19 / Dec 3),
Atlanta Mar 20 / Nov 5 (Mar 25 / Nov 5), Minneapolis May 9 / Oct 11 / Oct
25 (May 11 / Sep 28 / Oct 12), Denver Apr 10 / Oct 19 (May 17 / Oct 7).
The anomaly weighs the latest of its 14 days most, so a spell that has
ended fades from the forecast faster than one still running.

The page says which it used ("this year's weather as observed through
Oct 11, the forecast to Oct 21, then the typical year"). The field check
and the overcast check use the same year. The fall rule's own lead (half
the shade gone 14 days before the 10 C crossing, from forests) is
unchanged; finding 17's three signs that the lawn trees were still 50-100%
in leaf on Oct 13-14 stand against the county's 0.54 and the owner's
own point's lower figure, so the weather explains part of the gap, not
all of it.

### 21. Crown shade factors against the USDA's 149 species: the same scale, a few points light overhead (2026-10-15)

Owner: "we should leverage as much open/public info... as possible." The
closest public yardstick for single lawn trees is McPherson et al. 2018
(Urban Forestry & Urban Greening 31:204, data CC0 on Mendeley): the SHADE
FACTOR, the share of sky blocked within a crown's outline, photographed on
11,024 in-leaf street and yard trees of 149 species in 17 cities. By trunk
diameter (their Table S1): 0.61 at 1 cm, 0.74 at 10 cm, 0.85 at 30 cm,
0.87 at 50 cm, 0.88 at 80 cm, 0.90 at 100 cm; species in the Midwest add
(S2): Norway maple +0.05, red maple +0.04, basswood +0.03, linden +0.05,
white ash +0.07, hackberry +0.02, red oak +0.02, sugar maple +0.01,
honeylocust +0.01, elm 0.00, pin oak -0.01, ginkgo -0.06. So a mature
Midwest lawn tree in leaf blocks 0.85-0.93 of the sky within its outline.

Ours, the same quantity as 1 minus the mean overhead transmittance over a
crown's columns, from the NEON leaf-on windows (finding 13; tools/
shade-check-leafon.js now records each column's top), by the crown's depth
as the summer laser saw it, isolated crowns under 300 m2:

| crown depth | columns | ours | leaf-on laser |
|---|---|---|---|
| under 3 m | 9,101 | 0.47 | 0.50 |
| 3-6 m | 4,461 | 0.67 | 0.73 |
| 6-9 m | 2,805 | 0.76 | 0.80 |
| 9-13 m | 1,929 | 0.83 | 0.87 |
| over 13 m | 523 | 0.91 | 0.89 |
| crown edges 9-13 m / over 13 m | 13,951 / 8,156 | 0.78 / 0.83 | 0.77 / 0.79 |
| deep canopy, all depths | 642,213 | 0.92-0.94 | 0.93-0.95 |

A crown 9-13 m deep is a mature tree's; ours 0.83 against the laser's 0.87
and the USDA's 0.85-0.93: the right scale, 0.04 light against the laser
for isolated crowns at every depth, 0.01-0.02 light in deep canopy. Not
tuned on it: the overhead figure is the leaf density knob (LAD 1.0, LAI
cap 5.5, seasonal.js 3), and the slanted beams through small crowns run
the other way (finding 13: ours too DARK, 0.40 against 0.46), so a denser
crown would fix the overhead and worsen the beam. The two together say the
crown's light is in the wrong place, not the wrong amount: too much at the
edges (the lawn-tree fill took the widening out already), too little in
the middle. A sample matched by species and trunk size would be needed to
go further; the USDA data has no positions.

THE WEATHER CALENDAR ON THE READINGS (20): 2026-10-13 scored with this
year's weather, 3,147 of 3,913 against 3,153 with the typical year: the
same within noise, as the leaf share scan (17) said it would be for the
day as a whole.

### 22. Wood seen from the side hurts lawns: finding 15's correction, scored on the owner's readings (2026-10-15)

Finding 15's correction (rays.js woodScale: bare wood meets a low sun
broadside, so the extinction grows with the sun's zenith angle) fitted 9
of 11 NEON forest floors in winter. On the owner's 2026-10-13 readings
(workflow 35, the fill JSON's woodV; the calendar's 21-30% leaves, so
mostly wood), against 3,147 of 3,913 as shipped:

| share of the bare wood upright | agree | through trees, too dark / too bright |
|---|---|---|
| none (shipped) | 3,147 | 412 / 157 |
| half (woodV 0.5) | 3,113 | 481 / 119 |
| all (woodV 1) | 3,003 | 632 / 71 |

Worse both ways, and the more wood is made to stop the sun the darker the
lawn trees get. Forest floors in winter are too bright in the model (15)
and lawn trees are not, so the correction is a forest one, like the
"leaves where the branches were" spread (19) and the no-widening fill (14,
16) were lawn ones: the leaf-off laser sees an open-grown lawn tree's wood
better than a closed forest's. NOT shipped; not for lawns.

### 23. Oct 15's photos: lawn trees at about half to two-thirds of their leaves while the calendar says a third; the hopper camera can read crowns straight up (2026-10-15)

The owner's three recordings of Oct 15 (two hours over three west-Michigan
lots; streets stay off the record) with 14 phone photos of the trees and,
on one lot, the phone's own camera firing every 5 s face-up on the hopper
(536 frames at Low quality, 16 MB). The calendar on this year's weather
(20) gave 29-32% of the leaves at the three lots that day (the typical
year alone: 14-18%).

PLACING THE PHOTOS. The phone's EXIF keeps the time and the lens (13 mm
for the 0.6x shots, 24 mm for one) but no position, so each photo got its
spot from the recording at its second (fixes within 5 m) and its direction
from the Orientation quaternion. The quaternion's world frame has z DOWN:
the back camera looks along R*(0,0,-1) for the tilt but the bearing needs
180 degrees added (checked against the model: photo 1's two big spruces
by the house came out as two evergreen crowns 26-28 m off at bearing 38,
with the house beside them; before the fix they pointed at open lawn).
Pitches of the looking-up photos (44, 41, 55 degrees) agree.

WHAT THE PHOTOS SHOW (read by eye, share of the summer leaves):
  - 8 of 14 crowns at 80-90%: maples green or turning, a Norway maple
    full, an orange maple full.
  - 3 at 40-65%: a yellowing ash-like crown, a mixed woods edge, a
    cottonwood at about 20%.
  - 3 nearly bare (under 10%): a maple by a deck, a honeylocust by a
    mobile home, one tree beside spruces.
  Oblique photos flatter a crown (a slanting look through it crosses more
  leaves), so these run high.

THE HOPPER CAMERA. 424 of the 536 frames were taken while mowing (4-10 mph,
the phone flat: pitch over -40, roll within 30; in the cab the phone
stands at -79). The overcast sky in them is mid-grey (V about 0.5,
S under 0.05), so sky = S < 0.12 and V > 0.35 after a 160 px thumbnail.
The model's sky view over a 40-degree cone round the zenith at each
frame's fix (1 m up), at leaf shares 0 to 1, against the frame's sky share:
  - 31 frames stand under crowns the model has (full-leaf cone under 0.9);
    their sky share is 0.85 at the median, the model's cone 0.85 bare,
    0.67 at 30%, 0.55 in full leaf.
  - The signed error (model minus photo) is zero at 15% and -0.065 at
    30%; the per-frame best share has median 0.3, mean 0.4; 12 of 31
    frames are brighter than the BARE model and 8 darker than the FULL
    one, so the fit is noisy (fixes 4 m off under a crown's edge, the
    camera's true field of view unknown).
  - CORRECTED the same evening: the 31 include frames whose fix sits
    under a modelled crown while the photo shows open sky (fixes 4 m off
    at a crown's edge). Picking the frames by the LIGHT instead (lux under
    half the open sky's: 7 of the 13 crown-filling frames), the photo's
    sky share is 0.39 at the median and the model's FULL-LEAF cone 0.38
    (bare 0.80, at 30% 0.57): under the crowns the hopper really passed
    under, the photo matches the model in full leaf, and by eye those
    crowns (maples, orange and green) hold 60-90% of their leaves. The
    model's full crown is NOT too full; the calendar's 30% is too low.
    Thinning the leaves (ladScale 0.85, 0.7, 0.5, the clumping knob of
    16) moves the full-leaf cone from 0.24 to 0.34 over the 13 and
    changes nothing: clumping is not the missing piece here either.

WHAT IT SAYS. Three independent reads of the same day -- the owner's eye
(75% on Oct 14), the oblique photos (80-90% for most crowns, a few bare),
the hopper frames straight up (60-90%, and the full-leaf model where the
light says a crown was overhead) -- all sit far above the calendar's 30%.
With this year's 10 C crossing on Oct 24 here, a 75% share on Oct 14 on
the 28-day ramp puts half the leaves gone about Oct 21: a lead of 3 days,
not 14. SHIPPED 2026-10-15 (LEAF_FALL_LEAD_DAYS 14 -> 3, the owner's
"try anything that might help"): half gone Oct 21 and bare Nov 4 at these
lots this year, 71% on Oct 15. The forest lead stays in the record (2);
lawn maples and oaks drop later than a forest's ash, walnut and basswood.
Same region, same week as 17; still one fall: the first spring and fall
elsewhere should check it.

THE METHOD IS CHEAP AND WORKS. A face-up camera on the hopper at 5 s gives
a few dozen crown frames an hour at Low quality for 30 KB each, placed by
the fix and read for sky share in a thumbnail; with the model's cone at the
same spot it is a per-crown leaf reading that needs no cataloguing. Its
weak point is the model's crown extent, not the camera: the comparison
should be made on frames whose crown fills the cone (sky share under 0.5
in full leaf) and read as a ratio of the frame's cover to the model's
full-leaf cover.

CLUMPING, ALL FOUR YARDSTICKS (the owner, 2026-10-15: "try anything if
there's a chance it might help"; the leaf density scaled 0.85, 0.7, 0.5):
  - the overhead frames: the full-leaf cone 0.24 -> 0.26 / 0.28 / 0.34
    over the 13 crown-filling frames, the fitted share unchanged (above);
  - NEON leaf-on (64 cached windows, 13): open 94 / 94 / 94 / 94%, edges
    85 / 84 / 84 / 83%, small crowns 72 / 71 / 70 / 66% -- a little worse
    each step;
  - the owner's Oct 13 readings (workflow 35 runs 38 and 39, the calendar
    at its old 39%): 3,147 as shipped, 3,147 at 0.85, 3,150 at 0.7, of
    3,913 -- noise; and that day's leaf scan still runs the way 17 found
    (bare best only through the new-build stop whose trees are gone).
  Not shipped. Four yardsticks now say the leaf density per block is right
  (16: two).

Scripts: scratchpad photo-spots.py, photo-crowns.mjs, frames-sky.py,
frames-cone.mjs, frames-clump.mjs (not in the repo: they carry the lots).

### 24. The roof rule against building footprints for the first time: 83% of structure cells found, 85% of its calls right (water session, 2026-10-17)

MEASURED BY THE WATER SESSION (session_01BRMHw2UgvcLy5957Rsxivs), for its
low-spot map, and sent here 2026-10-17 03:36 UTC; recorded in
water/FINDINGS.md as H13 and repeated here with that session as the source.
Nothing in the shade map was changed for it.

Until this run the building mask (seasonal.js seasonalCanopy, kind 1) had
never been scored against footprints: the core's H38 scored the flat-roof
rule against lawn labels (0.2% of visible lawn touched), and the
pitched-roof catch (canopy.js solidAtGrass), the tree-versus-roof patch test
and the eaves ring were set by eye from the photo of one lot (the owner's,
Kent 2016), which cannot score them.

THE TEST. Answer key: the Chesapeake Bay Program's 1 m land use, class
Structures, read onto the same 1 m grid (gridOver, cloud frame; the land
use requested over the box moved by nad83Correction, so both in one
frame). Cells under "canopy over impervious" (roads or structures, not
separable) and no-data left out. 23 residential squares of 160 m, drawn at
random (seed 2026) in Fairfax, Montgomery MD, Howard MD, Chesterfield,
Lancaster, York and Dauphin counties, kept when turf >= 15% and structures
>= 5% (96 drawn); 6 flights. The shade modules copied unchanged from
public/shade/ into water/lib/shade/; seasonalCanopy(cols, buildCanopy(cols,
grid), { classify: true }), no shift. Script water/tools/impervious.mjs.

Pooled cells. "Found" is recall over structure cells, "precise" the share
of predicted cells that are structures; exact | within 1 m (a cell within
1 m of the other kind counts). IoU exact.

| stage | found | precise | IoU |
|---|---|---|---|
| flat-roof rule alone (H38; the water session's port, approximate) | 46% / 84% | 89% / 92% | 0.44 |
| + solid at the grass, + eaves (classify: false) | 87% / 96% | 73% / 82% | 0.66 |
| + tree-versus-roof patch test (AS SHIPPED) | 83% / 91% | 85% / 94% | 0.72 |
| the water map's own finder, for comparison | 85% / 96% | 80% / 87% | 0.71 |
| either says roof (what the water map now uses) | 91% / 98% | 77% / 86% | 0.72 |

By flight, IoU water map / ours: VA Sandy 2014 (LAS 2015) 0.58 / 0.70
(ours keeps evergreens out where the water map's calls them roofs); PA
Dauphin 2016 (LAS 2017) 0.72 / 0.60; VA Upper Middle Neck QL2 B2 2018
0.86 / 0.86; PA Northcentral B1 2019 0.75 / 0.78; VA Northern VA 1 B22
0.75 / 0.59; PA South Central B1 2017 (LAS 2019) 0.59 / 0.62.

WHAT IT SAYS.
- The pitched-roof catch is what finds roofs: 46% to 87% of structure
  cells, where the flat rule alone leaves half of every pitched roof out.
- The patch test does what it was written for: precision 73% to 85% for
  four points of recall, IoU 0.66 to 0.72.
- Within 1 m, 91% found and 94% right: most of what is wrong is edges, the
  size of the datum and the land use's own error (about a cell).
- Two flights lose to the water map's cruder finder (Dauphin 2016, Northern
  VA 2022), not yet looked at. The suspects are the ones named in the
  warnings sent with the modules: a house with trees against it joining a
  patch that flips to evergreen on its split share, and 4-60 m2 patches
  with rough tops (sheds, porches) called trees.
- Caveats: the land use carries its own errors of about a cell; residential
  squares only; the flat-rule row is a port from a description, not the
  shipped code; the shade map's light was not scored, only the mask.

Not changed: nothing. The two losing flights are a bookmarked test, below.

### 25. On foot, facing the sun: the phone reads 90,000 lux face-on and agrees with the model 65% at 1 m steps; where it disagrees the model is too dark, and the leaves the calendar added are the reason (owner's lot, 2026-10-17)

The owner's first recording ON FOOT (2026-10-17, 3:52-4:10 PM EDT, clear
sky, sun 26-28 degrees up at azimuth 224): the phone held about 1.07 m up,
flat for the first four minutes, then TILTED TOWARD THE SUN ("realized I
could just tilt it towards the sun"); Sensor Logger's front camera firing
every 10 s, so 102 frames of whatever stood between the phone and the
sun. Lidar leaf-off to 2018-04; the calendar put the leaves at 75% on
(this year's weather). Scored with tools/shade-field-check.js and the new
on-foot settings (phone 1.07 m, tilt allowed, fixes to 15 m, no truck).

THE PHONE'S POSE IS READ RIGHT. Tilted toward the sun (minutes 4-16, tilt
45-73 degrees) the computed angle between the face and the sun was 13-30
degrees and the brightest readings 87,000-96,000 lux: a 27-degree sun
face-on. Mirroring the horizontal (the +180 the camera frame needed in
finding 23) put the face 105-130 degrees from the sun: wrong. truth.js's
screen normal stands; finding 23's frame note is the camera's, not the
screen's.

| the tilted part of the walk (fixes to 15 m) | n | agree |
|---|---|---|
| all scored | 373 | 241 (65%) |
| model sure of open sun | 68 | 53 (78%): 15 read shade |
| behind a building | 3 | 3 |
| deep tree shade | 93 | 79 (85%): 14 read sun |
| edges (model unsure) | 209 | 106 (51%): 71 too dark, 32 too bright |

- THE DISAGREEMENT IS THE MODEL TOO DARK: 85 too dark against 47 too
  bright. On those 85 rays the light was stopped a median 7 m up and 12 m
  away, and of what stopped it a median 69% was LEAVES THE CALENDAR ADDED
  among the branches, 26% the laser's own returns. With the trees bare, 54
  of the 85 turn to sun. The leaf scan, where the leaves decide (99
  readings): bare 57, 15% leaves 64, 30% 59, 50% 47, 70% 43, the
  calendar's 75% about 42, full 42. The phone says 15% on, not 75%.
- THE FRAMES SAY WHY: the front camera, facing the sun, shows the trees
  the sun passed behind. At minute 11 (phone 82,000 lux, model shade) the
  sun clears a tall crown that is nearly bare, with bare ash-like trees
  beside it; at minute 9 (phone 900 lux, model shade, agreed) the sun sits
  in a crown still in leaf. Species, as the owner said on 2026-10-15: the
  early droppers on this lot are already bare two days after finding 23
  found 60-90% on other lots' maples. One calendar for a town cannot hold
  both; the leaves are per tree.
- THE FLAT START (minutes 0-3) DOES NOT SCORE. Flat, the face was 55-63
  degrees from the sun (gain 0.13-0.24): the phone read 1,000-4,500 lux
  median, at most 20,000, where the model says open sun for most points
  (T 1.0 in minutes 0-1). A flat sensor under a 27-degree sun should read
  about 20,000 lux in the open; 3,000 is shade. The holder's own body is
  the likely shade (the phone in front at chest height, a 27-degree sun
  casts a 4 m shadow); the hopper never had this. Tilting toward the sun
  fixed it, and the method is the better one: 90,000 against 1,500 is a
  split nothing can blur.
- WALKING GPS: fixes 10-13 m (median 9.9 m over the walk; 5-7 m flat at
  the start and end), 20-28 m of scatter within a minute at 0.3 m/s. The
  hopper's 8 m rule keeps 97 of 1,450 fixes. At 15 m it keeps the walk,
  and smoothing the fixes over 5 or 10 s changed nothing (65% -> 65-66%);
  the best 4 m move gains 19 readings. The ceiling a perfect model would
  reach through this GPS: open 98%, tree 99%, edge 74%.
- The southwest-corner tree the owner thinks lost branches cannot be told
  from the leaves with this walk: the 14 deep-shade readings the phone read
  as sun lie in the southern part of the lot, spread over 38 m, and bare
  trees would turn most of them anyway.

NOT CHANGED in the model. The calendar's share is the question, and it is
a per-tree question (speculation, below). The field check gained on-foot
settings (workflow 35 input `foot`: phone 1.07 m, tilt allowed, fixes to
15 m, no truck). Scratch: rec1017/{run,frames,diag,tilted,smooth,dark}.mjs
(not in the repo: they carry the lot).

### 26. The water map's smooth ground under the light: the same 3,133 of 3,913 readings agree; adopted, one ground for both maps (2026-10-17)

The water session measured the two maps' grounds (water/FINDINGS.md): the
shade map's lowest-class-2-return per 1 m column sits 1-3 cm low and is
1.5-2.6 cm rough cell to cell; the water map's Gaussian-weighted mean of
the class-2 returns within 2 m (sigma 0.8 m) is 0.4-0.9 cm rough with an
error bar per cell, and the water map cannot do its work on the rough one.
The owner (2026-10-17): one ground for both maps, "if the shade map has to
change to accommodate you, tell it that".

Measured before switching: workflow 35, the 2026-10-13 hopper day (the
check of finding 9), runs 40 and 41, the shipped ground against the smooth
one (public/shade/ground.js, the water map's code on the shade map's grid),
everything else the same.

| 2026-10-13, 3,913 readings | lowest return (as shipped) | smooth mean |
|---|---|---|
| agree | 3,133 (80%) | 3,133 (80%) |
| open sun | 1,797 / 1,895 | 1,799 / 1,897 |
| behind a building | 72 / 79 | 72 / 80 |
| deep tree shade | 90 / 173 | 90 / 174 |
| edges | 1,174 / 1,766 | 1,172 / 1,762 |
| leaf scan, where the leaves decide, bare / full | 136 / 98 of 234 | 136 / 96 of 232 |

Nothing moved past two readings a class. ADOPTED: buildCanopy's default is
the smooth ground, and the page's own ground (the photo and light drapes,
the blocks' feet, the points' heights) is the same surface, where it was a
third one before (grid.js rasterise, the lowest return with gaps filled 30
cells deep). The water map copies ground.js back unchanged. The old rule
stays as `ground: 'lowest'` and workflow 35's input for comparisons.

### 27. NASA's soil cannot say how much the sun warms it: soil minus air against sunlight is no relation at all in three of five places (2026-10-26)

For the soil temperature view (owner, 2026-10-26) the shade's cooling of
the soil needs a rate: degrees per unit of sunlight lost. Tried first from
data already in hand: NASA POWER daily, 2015-2025, unfrozen days (air over
3 C), the top soil layer (TSOIL1) minus the air (T2M) against the day's
sunlight (ALLSKY_SFC_SW_DWN, MJ/m2), daily and as 5-day means.

| place | 5-day slope, C per MJ | r |
|---|---|---|
| Michigan lakeshore | 0.130 | 0.75 |
| Arizona desert | 0.069 | 0.46 |
| Texas hill country | 0.021 | 0.16 |
| Delaware | -0.010 | -0.10 |
| Georgia piedmont | -0.021 | -0.19 |

MERRA-2's soil is the mean of a ~50 km cell, forest and town included, so
it is the area's soil, not an open lawn's, and its response to sun is not
a lawn's. NOT USED for the rate. Scratch: soil/fit.py.

### 28. The open ground's soil: Iowa State's IEMRE beats NASA against 16 NOAA reference stations, and NASA runs 3 C cold in winter (2026-10-26)

Which free model to read the open lawn's soil from. The water session had
scored IEMRE's hourly 4-inch soil against the two Michigan reference
stations for one week (water/FINDINGS.md H41: daily means within 1-4 C).
Run here for a whole year at 16 U.S. Climate Reference Network stations
(open grass, by design; NCEI daily01 files, 2025): each station's measured
daily soil at 5 and 10 cm against NASA POWER's top layer (TSOIL1) and
IEMRE's (the mean of its daily 4-inch high and low) at the station.

| | NASA, 5 cm | IEMRE, 5 cm | NASA, 10 cm | IEMRE, 10 cm |
|---|---|---|---|---|
| mean error, 16 stations | -1.6 C | +0.1 C | -1.6 C | +0.2 C |
| mean absolute error | 2.7 C | 2.1 C | 2.9 C | 2.2 C |
| winter (Dec-Feb) mean error | -3.2 C | -0.6 C | | |
| summer (Jun-Aug) mean error | -1.0 C | +0.4 C | | |

NASA's worst: Tucson -5.1 C and Darrington (WA Cascades) -6.0 C all year.
IEMRE's worst: Darrington -3.4 C, Goodridge (MN) and Oakley (KS) about
+2.5 C. Both miss most in a Minnesota winter (snow). IN USE: the soil view
reads IEMRE (its conus and europe domains; scored on U.S. stations only)
and NASA elsewhere. The growing season's dormancy day moved to IEMRE
too, the same day, once the owner said yes: finding 29.
Scratch: soil/crn.py, crn-rows.json.

Open-Meteo (allowed: the owner says the tool is non-commercial, 2026-10-26)
was tried the same way and could not be scored: its free tier refused 11
of the 16 stations for its daily request limit, which it counts per IP
address, and this sandbox shares one. The four it answered (archive,
ERA5-Land 0-7 cm, 2025): -1.6 C mean, 1.9 C mean absolute, IEMRE as close
or closer at each. NOT USED: on top of the score, a Cloudflare Worker also
shares its outgoing addresses, so the live site could hit the same limit.
Scratch: soil/om.py.

### 29. The dormancy day on IEMRE's soil: within a median 4 days of 111 U.S. stations' measured soil, NASA's 8 days early; closer in Germany too; switched (2026-10-26)

The owner (2026-10-26): "switch to the Iowa model as long as it holds true
to other locations". The test was the date that matters: the growing
season's end, the first day after summer's peak whose 5-day mean soil falls
under the dormancy point (climate.js soilDormancyDay; 7 C cool-season, 13 C
warm-season). Every U.S. Climate Reference Network station with a year of
soil in 2025 (111 inside IEMRE's map; measured soil the mean of 5 and 10 cm),
IEMRE's daily soil and NASA POWER's TSOIL1 at each, the same rule on all
three:

| 2025, dormancy day minus the measured | IEMRE | NASA |
|---|---|---|
| cool-season, 72 stations: mean | 3.6 days early | 11.2 days early |
| median miss | 4 days | 8 days |
| within a week | 43 of 72 | 30 of 72 |
| warm-season, 98 stations: mean | 3.7 days early | 9.7 days early |
| median miss | 4 days | 7 days |
| within a week | 63 of 98 | 52 of 98 |
| daily soil, mean / mean absolute | +0.3 / 2.2 C | -1.3 / 2.5 C |

IEMRE's worst daily soil: Redding CA (6.1 C off), La Junta CO, Stovepipe
Wells CA, Merced CA, Moose WY, Goodwell OK (4.2-4.6 C): the dry West and
the Rockies.

OTHER PLACES: IEMRE's Europe domain against 13 German weather service
(DWD) stations' measured 5 and 10 cm soil, 2025: IEMRE -0.7 C mean, 1.3 C
mean absolute, winter +0.2 C; NASA -1.6 C, 1.8 C, winter -1.0 C. IEMRE
closer at 12 of 13. Outside its two maps IEMRE does not answer, and NASA
stays.

SWITCHED: the climate route's tSoil (the dormancy soil the shade map's
season, the grass finder and the water map all read) is IEMRE's ten-year
typical year where it answers (tSoilSource 'iemre'), NASA's elsewhere. At
the test park cool-season dormancy moved from Nov 9 to Nov 17. Scratch:
soil/dorm.py, dorm-rows.json, dwd/score.py.

### 30. Shade and the soil's daily mean: a sunnier fortnight warms open turf's soil 0.12 C per MJ/m2/day at 10 cm with the air free, 0.03 with the air held; 0.13 taken (2026-10-26)

The owner (2026-10-26): "look further into the shade effect on soil temps".
The literature found has no measured shaded-against-open lawn soil at 5-10
cm as a daily mean:
- Edmondson et al. 2016 (Sci. Rep. 6:33708): 1.5 cm, summer daily mean,
  3.1 C cooler under trees and shrubs than under grass;
- Lin & Lin 2010 (HortScience 45:83): Taipei park, midday surface soil
  3.3-8.1 C cooler under ten tree species, air 0.6-2.5 C;
- an Inga-shaded coffee plot in Peru (Bois et Forets des Tropiques):
  soil 1.7 C cooler and air 0.4 C over three years, depth not seen;
- a Chicago greens study (Settle 2008): air only.

So it was measured from the ground up. NOAA's reference stations are open
grass with soil sensors and a pyranometer. At each of 114 stations with ten
years (2015-2025), days were set against the station's own usual for the
date (+-15 days over the years), averaged over 7, 15 or 30 days, frozen
spells dropped, and the soil's departure fitted on the sun's departure
(MJ/m2/day) with the rain held. Medians over stations, 15-day spans:

| soil per MJ/m2/day of sun | 5 cm | 10 cm | summer, 10 cm |
|---|---|---|---|
| air free | 0.13 | 0.11 | 0.15 |
| air held | 0.01 | 0.01 | 0.02 |

At 30 days: 0.14 / 0.12 / 0.15 with the air free, about 0.03 held. The air
itself warms 0.17 C per MJ in those spans.

READ: almost all of the sun's hold on the soil's daily mean comes WITH the
air it warms. A tree's shade cools the air under it too, by less than a
dull fortnight cools a region but of the same order (Peru's 0.4 C a day for
a big cut in sun), so the truth is nearer the upper bound. TAKEN:
0.13 C per MJ/m2/day of sunlight lost (soil.js). Full summer shade, about
20 MJ a day lost, is then about 2.6 C (4.7 F) cooler at 4 inches. That fits
Edmondson's 3.1 C at 1.5 cm, nearer the surface. Spread between stations
is wide (IQR 0.02-0.22). Left out: the trees' slightly warmer winter soil
(Edmondson), and any change of soil moisture under trees. Scratch:
soil/clim.py, clim.json.

### 31. A survey can have a hole: Southern Idaho 2018 has none of its 20 points a square meter over part of Ketchum, and the page built an empty model there (2026-10-29)

A user reported the shade map "unable to identify any trees" at an address
in Ketchum, Idaho. The page built from ID_SouthernID_13_2018, the only cloud
on AWS there: 1,190 points over the whole 2.6 ha box, about 0.05 a square
meter over the lot, then "The trees are built" and 41 pieces. Its
hierarchy, mapped in 76 m cells round the lot, shows a hole some kilometers
across with the lot inside it, about 100-150 m from where the survey's 20 a
square meter resume. USGS's index matches the cloud by its box only
(unconfirmed); the work unit that flew the point is ID_SouthernGaps_2_D23
(QL1, 2023-24), made to fill such gaps, and not in the public EPT store
(its LAZ tiles are on rockyweb, about 92 MB each).

FIXED: a cloud must have at least 0.5 points a square meter over the lot
(USGS's lowest grade, QL3) to be used; otherwise the next is tried, and
with none the page says the survey has a hole here and names any newer
survey not yet in the store, instead of building an empty model.
CLOSED the same day: the core session's tile reader (the model server crops
USGS's LAZ tiles to the box; /api/lidar/tiles; public/shade/ept.js
pointsFromServer; docs/CORE-TO-FEATURES.md 2026-10-29) lists
ID_SouthernGaps_2_D23 ahead of the 2018 octree there. Rechecked live at
03:45 UTC: 696,981 points in the box (classes 1, 2, 7, 18), flown to
2024-08-23, 29,923 pieces drawn, the tallest 18 m, the house and the trees
round the lot standing where the photo has them. The first visitor in an
area waits while the server fetches the tiles (about five minutes for two
at rockyweb's pace); the page names the newer survey as still being
fetched if it gives up first. Scratch: ketchum/density.py.

### 32. Ketchum's gap survey is two summer passes over the lot, and a survey's leaf state is now read point by point (2026-10-29)

The owner asked whether Ketchum's lidar was flown in leaf, whether a newer
pass is leaf-off, and whether a partly in-leaf flight is handled. The crop
over the lot from finding 31, read point by point (each record's GPS time;
scratch ketchum/dates.py): 697,678 points, 577,922 fired on 2023-09-16 and
119,756 on 2024-08-24. Both in leaf; no leaf-off pass over this lot. The
work unit's span (2023-09 to 2024-08) alone reads 'mixed'.

What the page did before: one median time per piece (a tile crop is ONE
piece), so a crop half spring and half summer was judged by its median;
'mixed' was treated as leaf-off, so a canopy the laser saw in leaf could
take summer leaves on top. Leaf-on flights were never given leaves (light
worker: seasons only for 'off' and 'mixed').

FIXED: every point is dated by its own GPS day (las.js leafOfMs, the same
1 Nov - 10 May rule as leafSeason). Over the lot (passes.js onePass): one
state, that state; both, with the larger pass alone holding a point in 95%
or more of the lot's 2 m squares, the other pass's points are left out;
otherwise 'mixed', and seasonal.js judges each column by its crown returns:
a column mostly fired in leaf takes no leaves, is not grown into, and is
not sorted evergreen or deciduous. Roofs and the solid-tree rule (1b) now
run on every flight, so buildings are found (and drawn black, owner's
choice) on leaf-on flights too. Checked locally: the Ketchum lot reads
'on', 1,977 building columns black, the trees green as flown; a Kent County
leaf-off lot unchanged in kind (2,198 deciduous, 181 evergreen, 6,215
building columns).

NOT DONE: a deciduous tree on a leaf-on flight keeps its summer leaves all
year (too dark before leaf-out and after leaf-fall). Taking them off needs
a leaf-off density the flight never measured.

### 33. Short structures read as trees: a single-echo rule finds the owner's sheds, stone bins and trucks and takes 1.5% of 17,521 labelled tree columns (2026-11-03)

The owner, 2026-11-03, with a screenshot of the owner's lot (a landscape
yard; Kent 2016 lidar, leaf-off, about 2 points a square meter over the
yard): "everything ... that shows up as a green cube is actually a solid
man made structure (I'm sure a few were trucks and equipment, but most are
small buildings or wide stone walls)."

WHY. Two causes, read off the columns (scratch lot/feat.py; areas picked
from the photo):
- under 2 m nothing was classified (CROWN_ABOVE_M), and the drawing showed
  an unclassified column as a deciduous tree: the stone-bin row (median top
  1.7 m) and the cars (1.3 m) were never looked at;
- at 2 points a square meter a 2-5 m shed has about 2 returns a column, too
  few for the flat-roof rule (3+) and, the 3 x 3 pooling lending it ground
  pulses, not "nothing got through": the white-roofed shed (2.8 m) read as
  a crown the laser got through, and so got summer leaves.

WHAT TELLS THEM APART. The share of a column's returns over 0.5 m that came
back as single echoes: stone bins, shed, cars, quonset 1.00 (median); bare
deciduous crowns 0.00; the spruce rows 0.50-0.60. The owner's lot's split
share over 2 m is 0.81, so the flight keeps second returns.

THE RULE (structures.js 6, kind STRUCTURE): a patch (8-way) of 4+ columns
1-6 m tall whose every return over 1 m is a single echo, none fired in
leaf, not already a building, and no tree more than 2 m taller within 2 m
(the spruce's skirt). Not used on a flight that kept almost no second
returns: a North Carolina 2016 flight (B32) has none split over 2 m, and
there every short tree passed. seasonal.js gives the kind no leaves and
fills it solid from the grass to its top.

ON THE OWNER'S LOT: the white-roofed shed 34 of 37 columns, the stone-bin
row 74 of 88, the south bins 21 of 98 (most of those cells are under 1 m,
loose stone), parked cars 22 of 47; none of 1,907 bare-tree columns, 654
spruce-row columns or the yard's trees; 20 of 1,122 along the road, two
small patches by small dark shrubs (likely evergreen shrubs).

AGAINST THE CORE'S LABELLED LAWN TREES (data/labelled-crowns.csv, H73's
crowns; 267 found on 54 maps; a circle of the crown's area round its
point; scratch crowns/fp3.mjs): of 17,521 columns over 2 m, 263 (1.5%)
became structures, on 28 of 267 trees. Evergreens 86 of 1,685 (5.1%, 11 of
57 trees, small ones), bare 81 of 7,359 (1.1%), in leaf 96 of 8,477
(1.1%). The circle takes in what stands beside a tree too: B07's 63 are
2-3 m columns beside its crown, not in it. Not checked against photos.
What a wrong call costs: an evergreen called a structure is solid from
the grass up and gets no leaves -- a small evergreen nearly is already; a
deciduous one loses its summer leaves and is solid in winter.

Buildings (kind BUILDING) are untouched by it, so finding 24's scores
stand. The water map's and the AR tool's roof masks read BUILDING only.

THE RING ROUND CANOPIES (owner, 2026-11-03, through the core session:
"trees get a ring of brown squares on the edges of canopies"; the AR view
drew walls under them). Two causes. (1) The drawing: a column with nothing
of its own over 2 m was drawn as a tree before this change and as "low"
brown after it, and every crown's edge has such columns (a twig the pulses
clipped, or cubes canopy.js lends a thin column from its neighbours): on the
owner's lot 13,681 brown pieces. Now a kind-0 column within 2 m of a tree is
drawn as that tree; brown 5,043, all in the yard away from trees. (2) The
rule: where a crown slopes gently, an edge column clipped once reads as
hard and no neighbour is 2 m taller. Now a patch that touches a tree column
is part of the tree. On the owner's lot the shed, the stone-bin row and the
cars keep their counts (34, 74, 22); the 100 structure columns that touched
a tree go (882 structure columns left). The labelled lawn trees again
(257 found this run): 61 of 16,893 columns over 2 m (0.36%, 6 trees);
evergreens 1.7% (4 of 57 trees), bare 0, in leaf 0.4% (2 trees).

THE TOUCHING-A-TREE TEST DROPPED, THE SUMMER PHOTO ADOPTED (2026-11-04).
The owner: "sometimes trees do legitimately touch structures ... I just
don't want us to be seeing structures where there aren't any ... I don't
want to be losing legitimate trees based on assumptions", and lidar
brightness "calibrated per property". Checked against the newest NAIP photo
of each labelled lot (Planetary Computer; scratch crowns/vis*.mjs, the
patches drawn over the photo and read by eye):
- without either test the low-structure step called SMALL TREES structures
  on many lots (ornamental and evergreen trees on lawns and in beds; C71,
  B13), at 2 points a square meter as solid-looking as a shed;
- the touching-a-tree test removed 1,715 of 3,630 structure columns over
  49 lots: tree edges and small trees, but also decks, porches and building
  edges; on the owner's lot what it removed (11 patches, 100 columns) was
  building edges and nursery rows, no ring round a tree;
- lidar brightness (each column's single echoes over the flight's own
  ground's median): the owner's structures 0.75-1.23, tree-edge columns
  0.54 median, but per column they overlap, and a cut at 0.6 dropped dark
  cars (21 -> 16) while small trees elsewhere passed; a peaked-top test
  (max minus median top) took a deck with the trees. Neither used; the
  brightness stays in columnStats.
- the summer photo's vegetation index (USGS NAIP service, near infrared;
  naip.js) separated them by eye on every lot looked at: small trees and
  crown edges green, decks, patios, sheds, bins and cars not.
ADOPTED: a patch whose median vegetation index is at or over the
property's own line (halfway between its roofs' and its trees' medians in
the same photo) is not a structure; no photo, or under 20 tree columns to
calibrate on, and no low structures are called at all. The touching test
is off. On the owner's lot: shed 34/37, stone-bin row 73/88, cars 21/46,
south yard 58/114 (as with no test), the two roadside shrub patches 0, no
tree column taken; 821 structure columns. On the labelled lawn trees (250
found; 48 of 49 lots had a photo, 46 calibrated): 2 of 16,524 columns over
2 m (0.01%, one bare tree), against 1.5% with no test and 0.36% with the
touching test. NOT MEASURED: patches by phone or by hand-drawn outlines;
the photo is newer than the lidar on most lots (a tree since cut is
"green" nowhere, a shed since built is in no lidar).

THE FALLBACK IS UNKNOWN, IN THE LIGHT AS MEASURED (owner, 2026-11-04,
twice). First: "every thing that the lidar hits should be recognized ...
never, under any circumstances, remove a lidar return ... the fallback is
tree, not exclusion"; then, the same day: "If we don't know what something
is, we can go back to marking it brown and then calling it unknown, then
just judge how much light is passing through based on laser passing
through." So: passes.js keeps every point of both passes over a lot (it
dropped the smaller pass's until 2026-11-04); structures.js step 7 gives a
column with a return over the grass that no rule named the kind UNKNOWN
(5, why 9); seasonal.js keeps it as the laser measured it -- no leaves, no
trunk emptied, no solid fill forced -- and the drawing shows it brown as
"unknown". A borrowed-cube halo (a thin column drawn from its neighbours'
pulses) takes its neighbour's colour. For light this is the more faithful
choice than "tree": a tree's label empties its trunk space to the branch
floor and adds summer leaves; a hedge or a wall has neither.

WHAT STAYS OUT, ON THE OWNER'S WORD (2026-11-04: "ignore 80m and noise"):
returns the survey itself flagged as noise (LAS classes 7 and 18) and
returns more than 80 m over the ground. Neither is a thing on a lawn.

LOW CUBES UNDER TREES AT A LOW SUN (owner, 2026-11-04: "what's up with
the phantom columns under canopies? ... messing with light in ways that
don't reflect reality (especially when sun is at low angles)"). On the
owner's lot (Kent 2016, bare canopy, 16,962 lawn cells within 12 m of a
tree; scratch lot/lowsun.mjs), every cube under 2.5 m in a tree column
emptied -- 1,500 cubes, 3.8% of the canopy's light-stopping mass -- moves
the mean direct beam reaching those cells from 0.527 to 0.540 with the sun
10 degrees up in the southwest, 0.595 to 0.604 at 15 degrees, 0.688 to
0.693 at 25, 0.777 to 0.780 at 40, 0.868 to 0.869 at 60; cells moved by
more than 5%: 870, 603, 361, 232, 119 of 16,962. So the low cubes are
worth about a point of the lawn's light at the lowest sun and nothing at
noon. Whether they are real (trunks, low branches, shrubs: on this lot 18%
of last returns stopped in shrubs, finding 9) or phantoms is NOT known
from the lidar alone: the phone's depth missing them (SCAN-H3) says what a
phone sees from 8 m, not what stops light. The field readings never put a
miss on them (finding 11: the model-shade rays the phone read lit were
stopped a median 5.8 m up by the laser's own branches).

STRAYS THE SURVEY DID NOT FLAG (owner, 2026-11-04: on a neighbour's lot
"a column of tree that's like 150 feet tall that doesn't relate to
anything in real life, and there's random green cubes high up in the
air"). Read from that lot's cloud (Kent 2016, 105,814 points): the column
is one return 46.5 m (152 ft) over the ground, class 1 (unclassified, not
the survey's noise class 18), first of three echoes, with its second echo
40.9 m up two cells away and nothing else within 40 m below either -- a
bird, or a glitch. The "random cubes high up" are something else: a real
tree 25-26 m tall (eight columns with 2-18 returns each at 25-26 m), whose
crown the 2 points-a-square-metre flight caught only at the top, so its
cubes float with little drawn beneath. FIXED (structures.js flagStrays,
run by the page and by structuresFor/seasonalCanopyFor before anything
reads the columns): a return more than 10 m above every return within 3 m
that is itself anchored to the ground -- taken in height order, so one
pulse's two or three echoes cannot vouch for each other -- is given the
survey's own high-noise class 18, which every reader already ignores (the
owner's "ignore 80m and noise"). On that lot the 46.5 and 40.9 m echoes are
flagged; no return of the 25 m tree is; on the owner's lot nothing over
25 m exists and nothing changes. The risk: a very sparse flight over a
tall pine whose next return within 3 m sits more than 10 m below its top
would lose that top; not seen on either lot.

SECOND ROUND, THE SAME DAY (owner: "There's 6 cubes. Significantly higher
than any other nearby object. Every other cube on the property or next
door neighbors property looks good"): the six cubes were one return
13.3 m up, first of two echoes, in a cell with no other return, plus the
two neighbouring columns the drawing pools from it. The first rule let it
through twice over: a cell's own lowest return counted as its anchor
(here the stray itself), and a 5 m shrub three cells away was support
enough under a flat 10 m allowance. Now a return is anchored when it is
within 10 m of the LOWEST return within 3 m (the local ground), or within
an allowance of an anchored return within 3 m that is the support's own
height over that ground, clamped to 5-10 m: a 24 m tree's top 8 m above
its next return still stands, a return 8 m over a 5 m shrub does not.
Measured: on that lot 11 of 131,103 returns flagged and the six cubes
gone (what stays over 8 m is a 10-11.5 m flat roof and a 10 m tree); the
owner's lot 5 of 184,078; over the 250 labelled crowns on 49 corpus lots
(data/labelled-crowns.csv) 8 of 341,468 crown returns flagged, no crown
top lowered by a metre, 780 of 5.1 million lot returns in all (0.015%).

WALLS UNDER THE EAVES (structures.js wallsOf; owner: "walls are offset by
the standard amount, 2 feet probably"): a roof mask at 0.25 m, the walls
0.61 m in from its edge, the band outside them eave. Unmeasured.

### 34. A leaf-on (summer) flight cannot tell an evergreen from a deciduous tree: nothing measured beats "all deciduous" (NEON, 2026-11-04)

The owner, 2026-11-04: the evergreen split (seasonal.js 2, winter
density) runs only on leaf-off flights, so on a flight in leaf deciduous
trees keep their summer density all year; could the summer crown's shape
or returns make the split there? Tested on NEON's own LEAF-ON clouds
(DP1.30003.001, the latest June-September month per site; TALL and DELA
only 2015) against NEON's mapped stems with species (DP1.10098.001; the
labels of finding 7). 13 sites, 31 tiles, 206 plots, 4,327 stems; crowns
segmented as the map does (crownsOf), each taking its tallest stem's
label; scored on 1,229 one-label crowns with 20+ returns: 257 evergreen
(202 southern pines, 43 northern hemlock/spruce/fir), 972 deciduous.
Scratch: leafon-ever/ (results.jsonl, SUMMARY.md, scripts; no coordinates).

Features per crown from the summer cloud: vertical profile (shares in the
top fifth, middle, bottom third; p10/median/p90 height), shape (height
over radius, the dome drop, pointedness, top roughness), density
(overhead transmittance in leaf, single-echo share, first-return share,
returns per m2, pulses reaching the ground), intensity over the flight's
own ground. Scored by AUC pooled, per site and within-site (each site
shifted to its own median), and by ridge-logistic fits with every site
held out in turn, cut on finding 7's light cost (9 per broadleaf left
bare, 2 per evergreen given leaves).

| | pooled AUC | within-site AUC | leave-one-site-out, light cost (all-deciduous 514) |
|---|---|---|---|
| summer transmittance | 0.82 | 0.56 | 527 (one-feature rule) |
| first-return share | 0.81 | 0.58 | 679 |
| dome drop / pointedness | 0.64 / 0.62 | 0.57 / 0.48 | calls none evergreen |
| intensity | 0.48 | 0.44 | 514 (none) |
| shape + profile + density | 0.80 | - | 447: 36 of 257 evergreens, 34 of them at one longleaf savanna; 0 of 43 in the north |

The pooled 0.82 is the SITES, not the trees: pine savannas against
closed hardwood forest (evergreen median T 0.40-0.78 at TALL, JERC, OSBS;
0.01-0.12 at BART, DELA, HARV, STEI, TREE, where hemlock and fir are as
dark from above as the maples in August). Intensity reverses between the
two biggest pine sites (TALL pines darker than hardwoods, AUC 0.10; OSBS
brighter, 0.95). The one real signal, northern conifers pointier (drop
1.3-2.3 m against 0.7-0.8), is the dome test the map already has and runs
one way: it rules a dome out, never an evergreen in (north-only shape fit
AUC 0.71, 17% of evergreens at 5% of broadleaves wrong; at the cost cut
0 of 42). Single-stem crowns, nearest a lawn tree's case: no better
(within-site 0.37-0.63).

NOT SHIPPED; the split stays off on leaf-on flights. Forest plots, not
lawns, and understory conifers are hidden from above; the core's 186
labelled lawn crowns have no leaf-on flight to test on. What might still
move it: colour (needle foliage is darker and less green-peaked than
broadleaf in summer photos; NAIP is in leaf; untested), and the two-flight
case where a county has a leaf-off survey too.


### 35. The AR's blue walls under canopies: 59% came from the shade map's pooled cubes, the rest from how the AR tests and draws them (owner's lot, 2026-11-04)

The owner, 2026-11-04: "on the shade map, I'm seeing green cubes that are
pretty faithful to the actual canopies, with empty space under them... But
in AR, I'm seeing blue walls under those same canopies. Look into whether
or not something on your side is causing that."

What the AR does with the model file (scan/lib/lidar-load.js, the core's):
a column is SOLID for its match when any cube it overlaps between 0.4 and
2.4 m over the ground has mu > 0, and the blue overlay draws each solid
cell from the grass to the column's TOP (its highest return, up to 15 m),
not over the band that made it solid.

Measured on the owner's lot (Kent 2016-18, leaf-off; the file the local
page wrote, 283 x 301 columns, read the way the AR reads it). Tree and
solid-tree columns with a top over 4 m that the AR calls solid: 3,750. Of
them:
  - 2,214 (59%) are solid only through POOLING: canopy.js pools a column
    with the 3 x 3 metres round it when it caught under 4 pulses of its
    own (right for light on a sparse flight), so one trunk or shrub return
    gives eight neighbours a low cube too. Rebuilding the canopy with no
    pooling, these columns have nothing in the band.
  - 305 (8%) have returns of their own in the band's cubes only between
    2.4 and 3.5 m: the AR's band is snapped to whole 1 m cubes, so it
    reaches the underside of a crown.
  - 15 from the solid fill under a dense layer.
  - 1,216 (32%) have a return of their own truly between 0.4 and 2.4 m
    (a trunk, a low branch, a shrub under the tree).
And 2,080 of the 3,750 are, as the shade map draws them, one low cube with
a median 2 m (90th percentile 6 m) of open air above it before the crown;
the AR's overlay turns each into one blue box from the grass to the
treetop. The shade map does draw those low cubes (median mu 0.13 a metre,
its "medium" band), but as cubes, not walls.

DONE ON THE SHADE MAP'S SIDE: the model file now also carries each
column's OWN evidence (public/shade/model-out.js ownReturns): `returns`
(Uint8 per cube, the column's own returns as mu counts them, not pooled,
not weighted, erasures applied) and `low` (Float32 per column, the lowest
own return over the grass, m, exact). The light is unchanged. On the
owner's lot the file grows from 21.3 to 23.1 MB (the server takes 24);
over the cap the summer-leaf copy goes first, then `returns`. With `low`
between 0.4 and 2.4 m as the test, 1,209 of the 3,750 stay solid. The
AR's test and its drawing are the core session's to change (asked).


### 36. A roof under a big tree read as a solid tree; where the last echoes land tells them apart (2026-11-12)

The core session, 2026-11-12, from the owner's AR walk on an admin save at
the owner's work: a house just north of a garage had no mark in the AR,
because structures.js called it a tree. Rebuilt in the sandbox, the house's
columns hold two layers: a flat roof about 7.4 m up (a lower one at 4.4-4.9
m) and a large crown over it at 15-19.6 m. Step 2 made them buildings (no
pulse reached the grass); step 3 then demoted the whole patch to solid
tree, because 68% of its returns over 2 m came from split pulses (limit
25%, SOLID_TREE_SPLIT) -- the branches over the roof, not the roof. A
second house on the same lot, under trees too, was read the same way.

FIX (structures.js roofUnderCrown, why 10): inside a patch the split test
would demote, a column whose LAST echoes stop on one flat surface stays a
building: 2+ last echoes over 2 m, three quarters within 1.5 m of the
lowest (a branch tip can end a pulse above the roof), and at most half of
its split pulses' earlier echoes on that floor itself (under a roof they
come from the branches above; in a dense conifer top from the needles at
the same height). Such columns joined (sides or corners) into 40 m2 or more,
with a floor that steps 1 m or less between neighbours and is planar
(each column within 0.2 m of its neighbours' mean, median), stay a
building. Light: those columns are buildings now, so the crown over the
roof is drawn as flown and gets no summer leaves (the roof already stops
the sun below it).

MEASURED. The owner's work lot: both houses become buildings (205 solid-tree
and 86 tree-edge columns), nothing else changes. The labelled crowns
(data/labelled-crowns.csv, 250 crowns on 49 lots; 9 lots did not load):
crown columns read as building 612 before, 741 after, in 3 crowns:
  - B27 (270 columns, 67 flipped): a dark roof under the trees in the
    aerial photo, inside the labelled crown's circle -- right.
  - C80 (7 columns, 5 flipped): part of a large flat-roofed building and
    a roof in deep pine shade (single echoes, flat at 3.3-3.5 m) -- right
    as far as the photo shows. A third group there, a dense conifer top flat
    at 16 m, flipped before the earlier-echo test and no longer does.
  - C21 (221 columns, 57 flipped; 1,175 on the lot, and 1,061 on its
    neighbour C22): long flat strips 3.1-3.3 m up between red-clay lanes,
    as planar as the owner's roofs (0.05 m), every return class 1, the
    vegetation index under them (a November photo) below the lot's leafier
    quarter. Most likely poultry houses, which would make the flip right; the
    photo is too blurred to say, so this is NOT established.

THE SAME DAY, AFTER (the core session's question: the model's `top` there
is the crown's): the column was a building to its top, so the trees view
drew the crown over the house as black building (a tall black block at 0.5
m), the summer canopy gave that crown no leaves, and the eave step made the
crown's own edge a building (its top, the crown's, matched the "roof"'s).
Now (SHADE_BUILD 3): structures.js keeps the roof's own height (roofTop,
the highest last echo on the floor); seasonal.js gives the crown above it
summer leaves as a crown, from its lowest branch over the roof up; the
trees view draws the column as building up to the roof and tree above, in
both views; the eave step ignores a roof under a crown; and the model file
carries `roof` (a building's roof height; `top` there stays the crown's).
The owner's work lot: 205 columns building (the 86 crown-edge "eaves"
gone); roof heights median 5.6 m against the crown's 9.0 m.

### 37. A roof edge under a crown read as a tree; a single echo at the roof's height and brightness keeps it (2026-11-16)

The owner's house: a crown touching the roof cut a notch about 3.7 x 1.7 m
out of a garage corner, so the AR sighted the wrong corner. The core
session printed the model's columns there (workflow "S. Yard AR tool", task
marks, job 133094499842). Along the eave, 1 m columns straddle the edge and
hold the crown's echoes at 7-9 m, a pulse or two that reached the ground
beside the roof, and a SINGLE echo off the roof at 4.2-5.3 m. That is too few
returns for the flat rule, and "nothing got through" fails, so step 1 called
them trees (why 4). The eave step compares tops, which are the crown's.
Brightness separates the echoes: the roof echoes in the eave row are
6,360-9,381; the building's 596 singles have a median of 8,427, and the lot's
ground has a median of 38,137. The row beyond holds echoes at roof height too,
but they are dark (2,544, 2,067): a branch, not the roof.

FIX (structures.js edgeUnderCrown, why 11, after the eave step). A tree
column beside a building is made a building when it holds a single echo
that meets all three tests:
  - it is from 0.8 m under to 0.4 m over the roof beside it;
  - it is within the middle 60% of the property's own building singles'
    brightness, widened 10%;
  - the roof beside it was found by the main rule (flat roof, eave, or roof
    under a crown).
The step goes one column out. The column keeps the echo's height as its
roof (roofTop), so the crown above it stays a tree, as in finding 36.

MEASURED on the labelled crowns (49 lots; columns newly building on the
whole lot / inside a labelled crown's circle):

| Settings | Lot | Crown |
|---|---|---|
| first draft: 1.5 m under, 0.5 m over, middle 80% widened 25%, two columns out, from any building | 2,820 | 157 |
| only from the main rule's roofs | 2,814 | 155 |
| and 0.8 m under, 0.4 m over | 2,563 | 118 |
| and the middle 60%, not widened | 1,724 | 90 |
| and one column out | 1,459 | 65 |
| the same, widened 10% (CHOSEN) | 1,676 | 74 |
| the middle 80%, not widened | 1,835 | 79 |

Every setting touches 48 of the 49 lots, because almost every roof has an
edge column that step 1 got wrong. The aerial photo with the turned columns
drawn over it was looked at for the two lots with the most. B32, a school,
turns 301 columns in one variant: they lie along the roof outlines, most of
them in the open, not under trees. B16, houses, turns 65: they too lie along
house outlines, plus a few cells that widen a conifer row and a small tree
which the model ALREADY called a building. So the step mostly fixes roof
edges, under a crown or not. Where step 1 had already made a tree a building,
it widens that mistake by a column. The 10% widening was chosen over none so
that the notch's brightest roof echo (9,381, above the building median by
11%) is not left out; without the widening it would sit at the top edge of
the band.

NOT YET MEASURED: the owner's house itself. The print's numbers say row 5
of the window (three columns) turns and row 6 (dark echoes) stays a tree. So
the step should close the notch to about 1 m wide rather than all of it.
SHADE_BUILD 4, so the AR rebuilds the model; the core session's marks run on
the walk is the check.

BUILD 4 ON THE OWNER'S HOUSE, the same day (the core session's marks prints:
model build 4, made 05:28 UTC): row 5 did NOT turn. The step ran and its
height test passed; the brightness band shut them out. The band came from
every building's singles on the grid: 5,517, median 16,218, band 11,162 to
29,790. The owner's house is a dark roof, its own 612 singles a median of
8,427 (about the grid's p10), so its eave echoes (8,427, 6,360, 9,381) all
fell below the band. Splitting the grid's singles by why changed nothing
(p20 12,084 to 12,561), so the cause was which building, not which why.
Across the 49 labelled lots, the median of why-1 roofs fell inside the whole
grid's band on every lot, which is why the corpus never showed this.

FIX (SHADE_BUILD 5): each building, meaning its columns joined by sides or
corners, gets its own band from its own singles. The grid's band is used only
when a building has fewer than 20. A tree column is judged by the building of
the roof beside it. On the labelled lots this changes almost nothing: 1,671
columns turned (1,676 with the grid's band), 75 of them inside labelled crowns
(74). A test now holds a dark garage beside a bright building that outnumbers
it: with its own band the eave turns, with the grid's it did not. Run on the
print's own numbers (the garage's band about 7,000-9,500), row 5's three
columns turn.

MEASURED ON THE OWNER'S HOUSE, build 5: the core session's marks print, run
43824412439, model made at 07:23 UTC. Window row 5, cols 7-9 are now 1/11,
roofs at 4.2, 4.9 and 5.3 m, and row 6 stays 2/4. That is the prediction from
the print, column for column. The core's outline of the house now has its
south-west corner (367.4 m2; the notch is gone) and offers 3 roof corners
where it offered 1.

THE GARAGE'S EAST EDGE, the same day, build 5 (core prints, runs 43890881660
and 43899642085). The owner's photo shows the east wall straight; the model's
south half of it stood 1 m in. There the column beyond the garage's eave (the
eave 3.7 m up, why 3) holds single echoes at 3.2-3.3 m, class 1, at
14,946-22,578. That is about twice the garage's own band (7,012-10,319; its
621 singles have a median of 8,427). Each of those columns also holds a pulse
through to the ground, and nothing stands above them (top 3.3 m). The
height test passed; the brightness test kept them out. Most likely it is a
gutter, fascia or flashing: bright, at the eave's height. NOT established.

CHANGE (SHADE_BUILD 6; the owner said yes, 2026-11-16): where nothing in
the column stands over the roof's height plus 0.4 m, there is no leaf to tell
the roof from, so brightness is not tested (EDGE_BARE). Under a crown the
band still applies. On the 49 labelled lots: 2,269 columns turned (1,671
before), 84 of them in labelled crowns (75). The aerial photos of B15 and B12, with the turned columns drawn on them,
put the new ones on roof edges and corners; a few widen a
conifer row the model already called a building.

A HOLE IN A ROOF (same build; the owner said yes). The core session found two
on the owner's house: a 1 m column with no return at all, with roof on both
sides of it, which the outline drew as a slit. On the 49 labelled lots, 220
columns with no return have roof on all four sides, among 50,189 building
columns. They are mostly on the sparse flights (B15 57, B16 45, B08 22, B09 21).
In the light, canopy.js already lent most of them their neighbours' pulses:
on those three lots the median hole let no light through straight down from
8 m to 1 m, but some let through up to 43%. Such a column is now a building
(roofHoles, why 12) at its neighbours' mean roof height, and seasonal.js makes
it solid from the grass to that height. Three-sided ones stay empty (a notch
or courtyard can be real). Both changes together, on the 49 lots: 2,490
columns made building (1,671 at build 5), 90 in labelled crowns (75).

MEASURED ON THE OWNER'S HOUSE, build 6 (core print, run 43920278743, model
made at 16:53 UTC). Along the garage's east edge, rows 4-5 turned to 1/11 at
3.3 m, as predicted. Row 7 stays a solid tree (3/6). Row 6 did NOT turn,
because its west neighbour is itself an empty column, so no roof touches it.
That empty column in turn was not filled, because it has the tree on its east.
Each blocks the other: one metre, left as it is. The core session's outline
against the owner's aerial photo: the garage's east wall now runs whole at
7.4 m from the house's middle (photo 7.6; at build 5 its south half stood
1 m in). The north-east part is at 4.7 (4.6), the middle wing at 5.8 (5.9)
and the garage's south end at -14.0 (about -14.4). Within 0.4 m everywhere
except one stretch of the west wall, which the core session is looking at.


2026-12-23, A TRY OF TWO SETTINGS ASKED ABOUT BY THE CORE SESSION (docs/TWIN-TUNING.md 6.13: on the second lot, inside
a house's true walls from the owner's video model, the rule called 64% building under trees; SOLID_TREE_SPLIT 0.25 ->
0.35 found 1,012 sq ft more of it and ROOF_FLOOR_MIN 2 -> 1 found 646, with too little known no-building there to see
the cost). The cost on the labelled crowns (data/labelled-crowns.csv; 52 lots loaded, 8 did not: 3 with no lidar, 5
whose tiles come only through the live site's /api/lidar/tiles); columns called BUILDING, no NAIP (low structures off,
the same for every setting); a scratch copy of structures.js with the one number changed, nothing committed:
  - as shipped: 145,309 building columns on the lots, 3,335 of them inside a labelled crown (of 107,207 crown columns);
  - SOLID_TREE_SPLIT 0.35: +797 on 12 lots (-13), 34 of them inside crowns: 30 on C22 (the long flat strips beside C21,
    finding 37: most likely poultry houses, NOT established) and 4 on C80 (the large flat-roofed building and the roof
    in pine shade, finding 36). No other crown gains a column;
  - ROOF_FLOOR_MIN 1: +4, -63 (all 63 on C22); it finds next to nothing on these lots and loses a little;
  - both: +797, -76.
So on these lots the split change costs almost nothing in labelled crowns (34 of 107,207 columns, on two lots already
doubtful), and the floor change does nothing useful. NOT MEASURED: whether the 763 new building columns outside the
labelled crowns are buildings (only a sample of each lot's trees is labelled, so they may still be unlabelled crowns);
the footprint check of finding 24 would say. Nothing changed in the rule.

THE SAME DAY, THE FOOTPRINT CHECK (Overture's building outlines over each lot, read with water/lib/overture.js, the
latest release; a column is "in" when its middle is inside an outline, "near" when one of its 8 neighbours is). On the
12 lots where SOLID_TREE_SPLIT 0.35 adds building (801 columns this run; the lidar tiles come back a little different
each time, 797 before):
  - the columns the rule calls building now, as shipped: 73% in an outline, 86% in or near one (34,478 columns);
  - the columns 0.35 adds: 23% in an outline, 44% in or near one (184 and 172 of 801). C35 adds 60 and none is in or
    near an outline; B17 (42 of 74 in) and C80 (22 of 51) do best;
  - of the outline columns the shipped rule misses (2,903 on these lots), 0.35 finds 177 (6%).
So the new columns are buildings far less often than the ones the rule already calls building, and about 445 of them
lie a metre or more from any outline. Overture's outlines miss some real buildings (sheds, new houses; C21/C22's
strips may have none), so "not in an outline" is not proof of a tree; but the gap (23% against 73%) is too wide to
be that alone. Applied everywhere, 0.35 adds more doubtful building than real. The second lot's case (a nine-year-old
leaf-off flight with trees over the roof) may be one that a split change gated on an outline would serve; NOT TRIED,
and it would make Overture a source of the shared rule, which is the owner's call. Nothing changed in the rule.

THE FOOTPRINT CHECK ABOVE DOES NOT SETTLE IT (the owner, 2026-12-23): "Overture is a very poor yard stick to compare
with... they were close sometimes, but could be wildly off other times... And have a tendency to miss outbuildings."
Outbuildings and roof edges under trees are just what the split change picks up, so its conclusion ("adds more doubtful
building than real") is withdrawn; the counts stand only as counts against Overture. Instead the owner judges the
patches by eye: the 33 largest patches that 0.35 adds (669 of 791 columns, 11 lots), each on the county's and Mapbox's
photos with a side view of the laser's points. What the page shows: building, a building's edge, tree or plant,
something else, can't tell. Nothing changed in the rule.

THE OWNER'S ANSWERS (2026-12-23, all 33; "Very mixed results"; columns are 1 m2):

| Answer | Patches | Columns | Touching what is already building | Standing alone |
|---|---|---|---|---|
| building or shed | 3 | 138 | 138 | 0 |
| edge of a building | 10 | 119 | 102 | 17 |
| tree or plant | 10 | 184 | 49 | 135 |
| something else (boats, by the photos) | 2 | 67 | 11 | 56 |
| can't tell | 8 | 161 | 130 | 31 |

So of the 508 columns the owner could name, 0.35 is right on 257 (51%). 79 of those are one pergola (C74, called
building): open slats, which the light should not take for a solid roof; without it 178 of 429 (41%).
WHAT TELLS THEM APART: touching a building. Of the named columns that touch one, 240 of 300 are building; of those
standing alone, 17 of 208.
TRIED ON THE SAME ANSWERS, in a scratch copy (so it is FITTED to them, not tested by them): 0.25 as shipped, but a solid
patch split 0.25-0.35 (and not a speck or a small rough one) is kept a building when a column of it is next to a
building that passed step 3. It adds 230 columns instead of 791: 150 of the owner's 257 building columns, 0 of the 184
tree ones, 11 boat, 40 can't-tell, 29 not shown. Within two columns instead of one: 278, the same building, 29 tree.
It needs lots it was not made on before it goes in the shared rule.

THE GATE ON THE SECOND LOT (measured by the core session against the video twin's walls, the same evening; docs/
TWIN-TUNING.md, S12 lidar l5). A lot the gate was not made on, so a fair test, on ONE house under trees. Of 1,109 sq ft
inside two buildings' walls that the shipped rule misses:

| Setting | Missed roof found | Lost | More called building where the twin knows nothing |
|---|---|---|---|
| plain 0.35 | 915 | 11 | 4,176 |
| the gate, 1 column (2 and 3 the same) | 893 | 11 | 1,410 |
| the gate, 5 columns | 893 | 11 | 2,056 |

None is called building in the 75 sq ft known to hold none (too little to say much). The gate must count the roofs found
under crowns (why 10, kept from the same patch in step 3) as neighbours: a first run of it that did not found nothing.
ON THE OWNER'S ANSWERS the building columns stay 150 at every reach and the tree ones go 0 (1 column), 29 (2), 29 (3),
57 (5; of 184); without why 10, 89 of the 150. So one column it is, if it ships. It would also call the C74 pergola a
solid building (79 columns; today 0 of them). PARKED BY THE OWNER (2026-12-23): "let
the core session keep working and then we'll revisit it when core is done". Nothing changed in the rule.

THE RULE AS SHIPPED IS WRONG IN PLACES TOO (the owner, the same evening: "some of the blue outlines also had issues",
blue being what is called building today). One kind found: on the 11 lots, 9 building patches of 8 columns or more have
a middle height over 12 m (40 ft); one (B31, 60 columns) is a roof found under a crown (why 10, its floor 3.3 m up).
The other 8 (297 columns, 6 on C22) are most likely all crowns, 12-32 m up. Each starts as 4-28 columns of a dense
crown's top that pass the flat-roof test (why 1), and the eave and roof-edge steps (why 3, 11) then grow it two to six
times. Not yet looked at by the owner patch by patch, and other kinds of wrong blue were not searched for.

### 38. The lidar refined by a yard walk: a fused file, the walk saying where, the lidar how dense (2026-11-23)

The owner: "I do actually want the AR to override/correct/refine the lidar. The lidar is coarse, messes up the edges
of canopy, and can even be off on position... AR won't be very good at conveying how much light gets through a
canopy in that same way that lidar brightness can. So my thought is that we use AR to improve the existing lidar
shapes (in position and dimensions), drawing over them... while maintaining the light that passes through the
canopies... make some use of the finer resolution of ar... don't directly modify the actual lidar files... a
separate file that fuses the rasterized lidar shapes AND the AR shapes."

BUILT (public/shade/fuse.js; tools/shade.test.js). fuseModel(lidar file, the scan tool's `plants`, the map's point)
makes a new model file on a HALF-METRE grid (the lidar's layers), kept beside the lidar's as file=fused (the core
session's route, 2026-11-23); the lidar's file is never written. From the walk: where (square-foot boxes, trusted up
to 4 m, about 13 ft) and where it saw open air (plants.seen, up to 8 ft, a 0 no claim). From the lidar: how much
light a metre of canopy stops. The rules:
  - inside each lidar cube, its density moves onto the half-metre cells where the walk saw plant; the cube's mean,
    the light it stops, stays the lidar's (tested to 1e-5);
  - plant the lidar missed takes the nearest lidar crown's density at that height (within 2 m), else a dense
    shrub's (stops 90% a metre), scaled by how much of the cell it fills;
  - a lidar tree the walk saw well in the 1.5-4 m band is moved whole, every height, up to 2 m, when the moved
    overlap beats the unmoved by 30% (the phone's heights past 13 ft are its weakest, so nothing higher decides it);
  - where the walk saw open air through a whole cube, the cube is emptied; through part of it, the density moves
    to the rest, its mean kept; nothing above what was seen open is touched;
  - roofs and low structures stay the lidar's (a plant over a roof is not folded into it).
The light worker reads the fused file as it reads the lidar's ('model'), sampling a half-metre grid at the same
spacing as the 1 m one (as many points, as fast). The shade page fuses on the phone when the map's record holds a
walk's plants, saves it, draws it in the trees view (light green where the walk saw plant) and uses it for the light,
each with a switch back to the lidar alone.

MEASURED, synthetic only: a tree the lidar caught 1.5 m west of the walk's trunk moves back whole; a hedge the lidar
never saw is added; the roof stays; an empty walk gives exactly the lidar's light (13.04 h mean sun both ways on the
test lot). In the browser on a real lot with a made-up walk: the fused file saved beside the lidar's, the trees view
and the light drawn from it, no errors. NOT YET MEASURED: any real walk, and whether the light it gives agrees
with the shade readings better than the lidar's. The densities given to plant the lidar missed are guesses.

THE SAME DAY, LATER (FUSE_VERSION 2). The owner: no cap on what the walk saw by height or distance "unless you
demonstrate that they're just plain wrong" (the core session's range study: far points are coarser, 3-6% of the
distance, not wrong); and "seeing sky points through a tree canopy when the leaves are off should not be a signal
that there's no tree there". So the walk's plants now count at every height (PLANT_TRUST_M and the moving band's
top removed), and after a walk made in leaf-off months (las.js leafOfMs: 1 November to 10 May) a deciduous crown's
cubes (summer copy denser than mu) keep the lidar's density evenly: the walk saw branches, not where the leaves
will be. It may still move the tree and add plant the lidar did not have. A walk in leaf, or an evergreen, refines
at every height. Tested on the synthetic lot: November keeps a crown cube 1.0 / 1.0, July moves it to 2.0 / 0.

2026-11-24 (FUSE_VERSION 4; asked by the core session with the owner's go, "Yes i think we should build what we
know now"). The owner's three reasons for a walk to take lidar crown AWAY: branches cut since the flight, whole
trees gone, lidar shapes drifted off the real canopy. The core session's plants.clearHigh (docs/SCAN-PLAN.md 62:
above 8 ft, half-metre blocks the walk's lines crossed for 8 m or more with nothing seen; a bare crown stops 0.58
to 1.34 lines a metre, so that is air in any season; held against itself it cleared 1.2% of crown blocks wrongly;
it reaches 8-30 ft only) is read by the same band reader as seenHigh and trims a lidar cube as seenHigh does, but
with no season or deciduous test (where both bands speak, their union). Counted apart as meta.fused.trimmedBare.
And a lidar tree clump (8-neighbour, so touching canopies are one clump and a woodline is never taken this way)
with 90% or more of its crown cells from 8 to 30 ft (8 or more of them) in that air, and no plant the walk saw in
its footprint, is taken away whole, every layer and both copies (meta.fused.removed; walk array 3 where it stood);
counted the way scan/lib/clear-measure.js counts it, and the test checks the two agree. Tested on the synthetic
lot only: a leaf-off walk's clear band 3-5 m up empties a deciduous crown's cubes that seenHigh left at 1.0; a
whole crown seen clear is removed; one plant box under it, or a second tree touching it that was not seen through,
keeps it. At the owner's lot the core session's count (fuse-check, run 554) says it takes no whole tree (none of
153 clumps has more than half its 8-30 ft crown in that air) and puts 170 half-metre cells of crown in cleared
air (25 of them deciduous). NOT MEASURED: whether the light improves against the shade readings.
LIVE THE SAME DAY (main site and scan site deployed by the core session, 221dbd2). The core session's fuse-check on
the owner's lot with version 4 and the walk's newest plants (the phone's labels; scan-deploy run 556): made in 2.0 s
on a 502 x 344 half-metre grid; 916 cubes refined, 2,957 added, 475 trimmed, of which 132 by air seen empty in any
season; 6 trees moved; no tree taken away, agreeing with clear-measure.js (no clump over half its 8-30 ft crown in
that air).

2026-11-27 (FUSE_VERSION 5; the owner: "add structures to the colors (and fused maps). There's 2 types of structures
really. Solid structures, and structures like decks, that water can pass through"; the walk's side is the core
session's plants.structures, docs/MAPS.md). Where the lidar has no roof or low structure, a SOLID square the walks saw
stands from the ground to its top, its density SOLID_MU over the share of the half-metre cell it covers (the plants'
area rule: a 1 ft wall in a 0.5 m cell stops its share of the light, the light worker's grass test still drops a
cell the wall fills); an OPEN square (a deck) is a slab in the layer under its walking surface stopping DECK_STOP 95%
straight down, the ground under it left as it is. Kinds: 4 STRUCTURE, or 6 OPEN_STRUCTURE (the fused file's only;
rain passes), where no crown stands over it; under a crown the crown keeps the kind and arrays.walk (4, 5) says what
the walk built. Only added: a lidar roof or structure is never changed or removed by one walk's labels. A square
with no top is left out. Tested on the synthetic lot only. NOT MEASURED: any real walk's squares; the 95% is a
guess at boards with their gaps.
LIVE 2026-11-26 evening Eastern (main and scan sites deployed by the core session). Its fuse-check on the owner's
lot with the first plants.structures (6 walks pooled): 954 half-metre cells of structure added, 61 of deck. The
owner found the walk's solid squares too many (a wood line, trees, most of the back deck, a bulge round walls, patches
in the lawn and drive); the core session tightened how they are found (b2db5d0, scan/tools/surfaces.py), the format
and this fusing unchanged. These first counts are not a measure of the rule here.

2026-11-27 (FUSE_VERSION 6). The owner turned the walk's structures from point-by-point mapping into checks on the
lidar's shapes ("'lidar says there's a building here. Yup there is, but the shape is a bit off' or 'it's a deck, not
a building'... lidar doesn't actually know how far in the walls sit, and it can get confused when trees touch the
building"); the core session judges each lidar shape from the pooled walks and writes kind 6 ("not built here") and
kind 5 (a deck) over lidar built cells. Where they cover half or more of a half-metre lidar roof or structure cell:
6 makes the cell unbuilt, its opaque cubes (>= 0.99 SOLID_MU: the built thing) taking the nearest non-opaque lidar
canopy's density at that height within 2 m, else PLANT_MU, and the refine then trims or moves it by what the walk
saw; 5 clears the opaque cubes and lays the deck's slab. Kind 4 over a lidar roof changes nothing (eaves are roof).
meta.fused notBuilt / toDeck; arrays.walk 6 where a lidar built thing was taken away. Tested on the synthetic lot
only (a roof's east metre to a shrub's density, its west metre to a deck, a sliver of a verdict ignored).
NOT MEASURED: any real verdicts; whether borrowing (rather than emptying) is right for an edge past the walls.
LIVE 2026-11-27, 1:57 am Eastern (core session's deploy). Its fuse-check on the owner's lot (the walks' new structures:
7 lidar shapes, 3 confirmed with walls a median 0.7 ft inside the lidar's edge, 4 not seen enough to judge; 39 sq ft
a deck inside a shape, 9 sq ft not built): 242 half-metre cells of structure added, 32 of deck; 1 lidar built cell
taken away, 20 made a deck. Counts, not a measure of the light.

2026-12-08 (FUSE_VERSION 7). The walks' ground. The owner, 2026-12-08: "Can you explain why the ground height isn't
being used for the other maps? That is, after-all, the whole point of this... To use the data from AR to improve the
data given to the other maps." The core session made it believable a square at a time (plants.cover `groundTrust`:
two separate passes or more agreeing within 2 in; docs/SCAN-PLAN.md 186) and put the one way to fuse it in
public/lib/walk-ground.js fuseGround. fuse.js walkGroundFromCover reads the cover's ground, trust and fix (null unless
groundFix v 2 says believed) and fuseModel, FIRST, fuses it on the cover's own squares: the walks' ground where
believed, eased out over 8 squares, the lidar's elsewhere; each half-metre cell takes the mean correction over the
cover squares whose middles fall in it, and a cell no correction reaches keeps the lidar's ground exactly. Everything
that stands on the ground (the walk's plants, its walls and decks, the light's phone height) stands on the fused one;
the lidar's cubes keep their absolute heights; the tree-gone count and the tree move still read the lidar's own ground.
meta.fused.ground { believedSquares, walkedSquares, easedSquares, walkedCells, easedCells, shift50M/80M/95M }.
Tested on the synthetic lot only (a 30 cm bank: the walks' to 2 cm on believed cells, a strip walked but not believed
only eased, the lidar's 100 m far off and in the lidar file untouched). NOT MEASURED: anything on a real lot, and
whether the light or the water moves the way the owner expects on a bank the lidar smoothed.
LIVE 2026-12-08, 7:46 am Eastern (core session's deploys, c293777). Its fuse-check on the kept plants (scan-deploy runs
48116350057, 48116422839): first lot 449 believed squares, 278 half-metre cells on the walks' ground, 2,118 eased,
the walks' ground from the lidar's 1.2 / 2.6 / 4.1 in (middle / 80% / 95% of walked cells); second lot 1,329
squares, 702 cells, 2,835 eased, 1.5 / 2.9 / 5.8 in. Fewer cells than squares is the grid: a 1 ft square is 0.093
sq m, a half-metre cell 0.25, so about 2.7 middles fall in a cell; 1.6 and 1.9 squares a walked cell say the believed
squares lie scattered and in strips. A cell takes the MEAN correction of the squares in it, so at a patch's edge it
carries only part of the walks' height. Counts, not a measure of the light or the water. (The lidar's own ground is
good to about 4 in and averages each 1 m square: these differences are a loose check, not a grade, CLAUDE.md.)

### 39. The October light readings cannot say how dense plant only the walks have is in leaf: 29 of 525 readings pass any (first lot, 2026-12-24)

Asked by the core session of fuse.js PLANT_LEAF_MU (0.5 per metre, from the
literature; 0 gives the old 2.3). Workflow 35, input `fused`
(tools/shade-fused-readings.js), run 51538243570: the first lot's lidar model
and the plants kept by the workflow fused once per density (fusing 10, the
one number changed in a copy), and the walk of finding 25 (2026-10-17, on
foot, the only recording inside a walked map's model) judged on each. 525
readings judged. 1,711 cubes over 954 half-metre cells take that density.

| leaves on | readings it matters to | verdict changes | of those, right at 2.3 | 1 | 0.5 | 0.25 | 0.15 |
|---|---|---|---|---|---|---|---|
| 15% | 25 (10 places) | 0 | - | - | - | - | - |
| 50% | 29 (12) | 8 (3 places) | 3 | 5 | 5 | 5 | 5 |
| 75% (the calendar's) | 29 (12) | 11 (5) | 5 | 7 | 7 | 8 | 6 |
| 100% | 28 (12) | 12 (6) | 5 | 5 | 6 | 6 | 7 |

A place is a 16 ft square. TOO FEW TO TELL: at most 12 readings from 6 places
change, the best and worst densities are 1 to 3 readings apart, and the
walk's fixes were good to about 10 m. At the 15% of leaves that finding 25's
readings fitted best, no reading changes at all. So 0.5 is neither supported
nor contradicted; it still rests on the literature. What would tell: a walk
with the light sensor in full leaf, in the shade of plant the walks added.
Not in this: two maps with walks' plants are not among the signed-in maps,
and the second lot has no light readings.

### 40. The evergreen rule keeps 7 of 42 labelled lawn evergreens, not 17 of 34, and always has (2026-12-24)

The core session could not get back the "17 of the 34 evergreens" told in
seasonal.js (2) and asked why. Run again on every labelled lot with an
evergreen (data/labelled-crowns.csv, 22 lots, all leaf-off, 80 m each way),
crowns with 6 or more columns of plant in the label's circle, a crown right
when more of its columns are called evergreen than deciduous:

| code as of | evergreens called evergreen | bare | in leaf |
|---|---|---|---|
| 2026-10-13 | 7 of 42 | 1 of 31 | 1 of 29 |
| 10-15 (branch floor) | 7 of 42 | 1 of 31 | 1 of 29 |
| 10-17 (smooth ground) to 11-04, four versions | 6 of 42 (6 of 40 on 10-29) | 1 of 31 | 1 of 29 (27) |
| today | 7 of 42 | 1 of 31 | 1 of 28 |

- NOTHING BROKE. The branch floor, the smooth ground, the flight picked and
  structures.js each move it by one crown at most, and the 2026-10-12 version
  has the same evergreen rule as the 10-13 one (compared by eye, not scored).
- THE 17 WAS NOT THE MAP'S ANSWER. Most likely it counted labelled circles
  whose own median light is under 0.2: 19 of 40 today. (The script that made
  it is gone, so this is inferred.) The map then finds its own crowns, takes
  roofs out and rules out domes, and that was never counted end to end.
- WHERE THE 40 GO (those with 6 or more columns holding a return over 2 m):
  20 pass 0.2 or more of the light themselves; 8 circles are over half roof
  (a label by a house, or a spruce read as a building: not checked against
  photos); 7 are dense but lie in a found crown that is not; 1 is a dome;
  4 are called evergreen.
- WHAT IT COSTS: a missed evergreen gets summer leaves on its needles, a
  little too dark from leaf-out to leaf-fall; winter light is untouched.

Few crowns, noisy labels, many of them shrubs of 10-30 m2. Nothing changed
in the rule: finding 7 found no better one, and it errs the cheap way.

### 41. A summer photo under solid cloud was read as if it were a photo; the next nearest is read now (2026-12-25)

Found by the core session on a public test square in Philadelphia. naip.js
took the NAIP frame nearest the flight whatever was in it. Under solid cloud
the green index is the same everywhere and low, so the low-structure check
(33) had nothing to go by: 0 low structures there, 293 with the next frame
(the core session's count, not repeated here).

SEEN HERE: 225 squares of 160 m round that site, flight dated 2025-04; the
2022-07-04 frame reads flat (5th to 95th percentile spread 0.03-0.05) on 5,
and looked at, one of them is solid cloud. The next frame spreads 0.52-0.79.

THE RULE: a spread under 0.1 is a photo with nothing in it. The next nearest
is asked, never one of the same day (same cloud), three more at most; one
that does not answer costs nothing; when all are alike the nearest stands.

DOES IT PASS OVER GOOD PHOTOS? On every NAIP frame of 1 m or finer over the
60 labelled lawns (591 frames, 2010-2025) the flattest reads 0.124, 1 in 100 under 0.185,
half under 0.643: none passed over, so none read as solid cloud either. It is
rare. Of 196 squares over Philadelphia one other changed: open river.

NOT CAUGHT: cloud over part of a lot (a square at the edge of the same cloud
read 0.113), or cloud shadow. Maps already saved keep the photo they were
built with until they are next rebuilt; SHADE_BUILD is not raised for it.

### 42. The summer photo stood 1.2 m off the lidar it is read for; it is asked for where the lidar stands now (2026-12-26)

THE CORE SESSION'S FIND (docs/TWIN-TUNING.md 6.77): Microsoft's Planetary
Computer draws NAIP, kept in NAD83, on the web map with no change of datum.
The shade map moves its lidar off that datum (datum.js), so the green it read
for a column was that of a spot 1.0-1.3 m away.

HARD, asked here without its pictures: over the labelled lawns, 52 with lidar
and a photo, the lidar's own ROOFS (the rule's kind 1, which reads no photo)
were laid on the green at every quarter meter within 4 m. In 4 the best lay at
the search's edge; over the other 48 it is 0.50 m east and 0.75 m south (95%:
0.25 W to 1.25 E, 0.5 to 1.25 S). The datum predicts 0.77 east, 0.91 south.
Each frame's own error is a meter or two, so one lawn says little: moved, the
photo fits the roofs better on 32 of 52 lawns, and its median distance from
the best goes from 1.74 to 1.43 m (moved the wrong way, 2.55).

WHAT IT CHANGES: only the low structures, the one thing the photo decides.
Columns of 52 squares of 160 m: 3,574 low structures become 3,303 (334 turn
tree, 163 unknown, 40 evergreen; 286 the other way); 27 lawns do not change
at all, the most is 161 columns. Within labelled tree crowns (51 lawns, 55,249
columns) the ones wrongly called a structure go from 39 to 13, on four lawns.
NOT KNOWN: how many of the rest that went were real sheds or walls; these
lawns have no list of them.

WHO ASKS FOR IT. greenOver's `onMap`: true where the columns were moved onto
the map (shade.js, rebuild.js; seasonalCanopyFor and structuresFor when given a
shift, or when told), false by default, for points left in the cloud's own
frame, where Microsoft's photo already stands under them. THE WATER MAP NEEDS
IT TOO: it moves its points before gridding (water/lib/lowspots.js analyse), so
its roofs' green is off in the same way; the water session will pass it and
measure its roofs before and after. (Corrected the same morning by the water
session: this first said the water map worked in the cloud's frame, from a line
in water/lib/roofs.js that is about the shift argument only.)

SHADE_BUILD was left alone: saved maps keep their photo until rebuilt.

## Speculation

- FENCES (2026-10-27, IN USE, unmeasured; fences.js): drawn by the visitor
  in step 1, as the lidar seldom sees a fence (its returns under 0.5 m are
  ignored and a fence's few above it are not enough). The light through
  spaced boards and a shadowbox is worked out from typical board sizes,
  not measured. The wind porosity (0.5 spaced from the slat-fence rule
  that open area seen face-on is close to the share of wind through,
  Zhou et al. 2004; 0.2 shadowbox, an estimate) and the faces' solar
  reflectance (white vinyl 0.70 to dark stain 0.15) are typical figures
  kept for the water map. The reflected light of a pale face (a matte face,
  rho x view factor x sun on the face) is the textbook model, not checked
  against a light meter in front of a fence; the owner's phone could.
  A fence the lidar did see is counted twice (its returns and the drawn
  plane); thought small, not measured.
- SOIL UNDER SHADE (2026-10-26): superseded by finding 30 the same day
  (0.2 from one study replaced by 0.13 from 114 stations). Still not
  measured: a lawn in a tree's shade against one in the open, at 5-10 cm.
  The owner's own logger pair, one under a tree and one in the open, would
  settle it.
- Mixed-season flights (7) may be better treated as leaf-on for the
  evergreen call (no evergreens called): it would have cut the light cost
  at HARV, BART and TREE, but the page treats mixed as leaf-off for the
  leaves too, and that wants its own test.
- Winter (4) may differ by how much wood the lidar sees per site (Wasser
  2013: leaf-off lidar under-reads bare crowns); no correction is warranted
  by these numbers.

- THE LEAVES ARE PER TREE, NOT PER TOWN (25, 23): on the owner's lot on
  Oct 17 the phone fits 15% leaves where the calendar says 75%, two days
  after other lots' maples read 60-90%; the sun-facing frames show bare
  ash-like crowns beside leafy ones. A species or a per-crown drop date
  (from the leaf-on/leaf-off laser pair where one exists, from the
  crown's own winter density, or from the frames) would do what one
  calendar cannot. Not measured beyond these two days.
- THE SUN-FACING FRAMES AS AN INSTRUMENT (25): the front camera every 10 s
  with the phone tilted at the sun records what blocks the sun, frame by
  frame; read by eye on three frames so far. Automated, each frame gives
  the sun's state (clear, crown, roof) and the crown's leaf share at the
  sun's spot, keyed to the lidar crown on that ray. Not built.
- Deep tree shade read as sun (9) -- not the new build's (its readings
  were edges): trees cut or thinned since the 2018 flight, crowns called evergreen that are not, or GPS at a crown's edge.
  Per-tree, not tested.

- The fill's lean dark near trees (13, ~5 points of beam) may be a small
  part of the owner's "too dark near trees" (9, 11), not most of it.

- Per-stop GPS wander (12) may be behind part of the edge misses (1,867
  readings at 66%); an independent fix (the truck's resting spot against
  the photo, a surveyed point) would test it without circularity.

- The low-leaf mechanism (11) may matter on lots with tall, high-crowned
  trees joined to understory and a low sun across open lawn; not seen on
  2026-10-13's stops.

- Wood seen from the side (15) by flight month: on for mid-winter flights,
  off for April ones -- would want more April and May flights to test. On
  LAWNS it is measured (22): it hurts, at any share.
- Pine savannas too dark in leaf (15): open-grown pines' crowns filled
  with deciduous leaves, or their needles too dense from the laser's view?

- Leaf-off darkness near trees (6) as ground, not shadow: testable by
  comparing ground on the sunward side of a trunk (no shadow possible) with
  open lawn; not done.

- THE FALL CALENDAR IS EARLY FOR LAWN TREES (17, 23)? Measured here: the
  owner's eyes, the overcast sky view and the sunny readings all put the
  lawn trees at 50-100% of their shade on Oct 13-14, where the calendar
  (fitted to NEON forest floors, finding 2) has 14-21%. Published phenology
  says city trees in cold regions drop later than forest (Li et al. 2021,
  Global Ecology and Biogeography; USA-NPN). The old rule (half the shade
  gone on the 10 C day, no two-week lead) would give about 68% here on Oct
  14. Oct 15's photos (23) say the same. SHIPPED as a 3-day lead on
  2026-10-15 on the owner's word; one region, one fall, one week, so the
  first fall elsewhere (or the hopper camera next October) should check
  it.

- The heat-sum reading of this year (20) is physically motivated but not
  yet measured against a year's PhenoCam: 2026's green-up dates at the
  119 PhenoCam sites against the calendar on 2026's weather would say how
  far the heat sums can be trusted (Denver came out Apr 10 against a
  typical May 17 on 2026's spring).

## Bookmarked tests (asked for, not yet run)

- THE WATER MAP'S ROOF NUMBERS, INTO THE SHADE MAP? (owner, 2026-10-17:
  "if it takes a lot of work, let's bookmark that and make sure we come
  back to it"): finding 24 says the roof mask finds 83% of structure cells
  (91% within a meter); the water map's union of both finders 91% (98%).
  Worth trying the union, or the water session's finder as a second vote,
  on the shade map's roofs, and scoring the LIGHT behind buildings
  (finding 9's readings) before and after. After the 2026-10-17 list of
  fixes. Not started.

- ROOFS LOST ON TWO FLIGHTS (finding 24, 2026-10-17): on PA Dauphin 2016
  and VA Northern VA 2022 the roof mask's IoU trails the water map's
  cruder finder by 0.12-0.16. Draw the two masks and the land use on those
  squares and name the loss: patches flipped to evergreen by a tree against
  the house, or sheds and porches under 60 m2 with rough tops. If it is the
  flip, test the patch rule per connected roof plane instead of per patch.
  Not started; the water session's script (water/tools/impervious.mjs) is
  the harness.

- NTEP SHADE TRIALS FOR CULTIVARS (owner, 2026-10-16: "bookmark that idea
  for later"): the National Turfgrass Evaluation Program has run shade
  trials for several species with quality ratings by cultivar; the owner's
  seed selector (the NTEP explorer repository) holds NTEP data. Step 4
  could rank cultivars within a species for shade from those ratings,
  instead of species only (grass.js SPECIES). Not started.

- TURF TOOLS' HYPERLOCAL WEATHER (owner, 2026-10-16): replace NASA POWER's
  50 km temperatures in the climate route with Turf Tools' station-tuned
  weather once its author publishes it as a standalone module (the ask:
  the "Turf Tools Weather Module" page). Then re-run the calendar dates
  and the season checks against POWER's. Not started.

- TWICE-FLOWN STREETS: RUN 2026-10-15, finding 18. No broadleaf-town pairs
  exist in the catalogue; Florida only.

MORE ARRAYS FOR THE AR, 2026-11-06 (the core session, at the owner's
request "ask the shade map for the updates that you recommend"): the AR
places a walk with no marked references from the skyline in its pictures
and, next, from pavement edges in lidar brightness. The model file now
also carries:
  - lowDx, lowDy (Int16 per column): where in its metre a column's own
    returns between 0.4 and 2.4 m fall, cm from its centre (2026-11-05;
    the AR's thin trunk posts). The owner's lot: 4,295 columns.
  - intensity (Uint16) and gIntens (Uint8) per column: the median
    intensity of the column's own ground returns (class 2) and how many it
    came from; header own.intensityMedian for calibrating per property.
    The owner's lot: 74,088 of 85,183 columns have ground returns, median
    16,377 (p10 7,155, p90 26,553, raw units). Drawn as a picture, the
    roads and drives are dark lines on bright grass.
  - surroundGround, surroundTop (Float32, own grid in meta.surround): the
    block 100 m beyond the lot each way at 2 m cells, read thinned to about
    one point a square metre (surround.js; ept.js pointsIn now takes
    spacingM, ported from water/lib/ept.js). The owner's lot: 241 x 251
    cells, read while the trees build; the whole file goes up at 1.81 MB.
THE POINTS THEMSELVES, 2026-11-06 (the owner, via the core session: "if
the shade map can just pass along all of that at the highest resolution
possible, great"): the model file now carries every return the shade map
kept over its grid, cleaned (noise classes and flagged strays out; in an
erased column or cube only the ground returns stay), each with its x, y
(cm from the grid's corner, the shift applied), z, intensity, class,
return number and its 1 m column's kind (ptX ... ptKind; model-out.js
keptPoints). The owner's lot: 339,372 points (3.98 a square metre:
192,263 ground, 147,109 unclassified), not thinned; the whole file goes
up at 4.08 MB gzipped (29.6 MB raw). The 0.25 m fine-ground fallback the
core session offered was not needed: at 2.3 ground returns a square
metre most 0.25 m cells would hold none, so the points are the honest
form.
THE MODEL KEPT CURRENT, 2026-11-09 (the owner: the AR "checks to see if
the most recent version of the shade map has been loaded and saved for
that map. If [not], it calls the shade maps tools and updates it. It needs
to retain any edits"): every model now carries meta.build (build.js
SHADE_BUILD, 1) and the person's fences (meta.fences), and rebuild.js
rebuilds a map's model with no page open, from the lidar and line-up kept
with the map, its erasures and fences applied. Checked on the owner's lot
with a fence, two erased columns and three erased blocks: the page's save
and the rebuild's are the same file -- every array identical, the header
identical but for its time, the points the same set -- save canopy values
within 1.2e-7 (summing order). The first run found one column that
differed: canopy.js pools a column with fewer than 4 pulses of its own,
counted in thirds and halves, so a column of exactly 4 summed to just
under or just over by the order the octree's pieces arrived in, and two
loads of one lot could draw it differently. A 1e-4 tolerance fixed it.
MEASURED BY THE CORE SESSION, 2026-11-06, not by this one: where a roof
makes the skyline in the AR's pictures, the pictures agree with the model
to about 1 degree; where a crown within 15 m does, 30-40 degrees (leaf-off
model, pictures through bare branches). The owner had lidar trunks left
out of the AR's match the same day.
