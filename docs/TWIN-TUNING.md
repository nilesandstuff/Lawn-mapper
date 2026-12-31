# Tuning the AR by the twin (core session, from 2026-12-23)

The owner, 2026-12-23: "Compare it to the AR walk to see what needs to be tuned... Record every conclusion and decision
from this tuning in a new file, so it can be audited by me and yourself." This is that file. The whole brief, word for
word, is in CLAUDE.md ("THE TWIN USED FOR WHAT IT WAS MADE FOR").

How to read it: every entry is one of
  - HARD: measured here, with the run it came from;
  - DECISION: what was done about it, what it rests on, and how to turn it back;
  - SPECULATION: not measured. Never to be repeated as if it were.
Numbers are inches and feet unless they say otherwise; "50 / 80 / 95%" is the middle, four in five, nineteen in twenty.
Nothing here names a place.

## 0. In a few lines (kept current)

(2026-12-24, midday) THE BARE TREES OF BOTH LIVE MAPS ARE AS DENSE AS THE WALKS' OWN PHOTOS SHOW THEM (6.45 to 6.55; `SOLVE_ON`). What is left of the shade where the photos show sky is half roof edges, not trees (6.54); being measured.
(2026-12-23, night) BOTH LOTS' LIVE MAPS ARE MADE FROM WALKS LAID TOGETHER BY THEIR PHOTOS (6.31), with three faults mended on the way (walls as tall as the tallest thing near and the phone's size lost, 6.28; untied parts of a walk feet out in height, 6.30),
and shaved by the open sky (6.29, the owner's idea). Every new walk's update does both by itself. Nothing else of the maps' making has changed. What the twin has said:
  - WHAT WAS WRONG MOST WAS OUR PLACING, not the phone. The phone's own path is good, 4 to 11 in over a whole walk (6.7), and its depth
    is under 1% of itself off once the page's old lag is taken out, which it can be (6.4, 6.14). But each walk was matched by stretches
    to a reference itself bent by about 8 in, and stood 7 to 21 in off (6.10).
  - THE CURE: the walks tied to one another by their own photos (nothing of the twin or the lidar in it) and solved all at once: 3 to 8 in off on the
    second lot; on the first lot, which has no twin, places seen on two walks go from 17 in apart to under 7 (6.19). It is built into the
    map's update (6.23) and live on both lots (6.31).
  - THE GROUND: with the walks so laid, what they are believed on beats the lidar's for the first time: as good at 2 in, ten times fewer
    places over 6 in off (6.20). Beside believed ground the walks' word is worth half of itself for 4 ft, then nothing (6.22).
  - WALLS "bulge" because walks that disagree are laid over one another, not because of the depth (6.16); laid together they agree better.
  - PLANTS: a third to a half of what the walks add to the lidar's stands in air the twin saw empty (6.18, 6.19); leaving out what was seen
    from far mends that and spoils the light on the lawn, so it is not done (6.22). Where the photos see straight through to the sky is right 99 times in 100 (6.29, the owner's
    idea) and takes out what is wrong high up; farther tree points bring in as much wrong as right, even where two walks agree (6.29).
  - A PINNED THING (sprinkler head, gutter) landed 30 in off in the middle; with the reference made of laid walks 10 in, and the update then puts it where the walk
    really was (6.27).
  - THE LIDAR (6.13): its ground is good to an inch in the open and 5 to 12 in off beside steps; it was flown nine years before the walks.
  - THE TWIN'S OWN LIMITS: ground and walls to about an inch; crowns poorly seen, and it can say "empty" of a sixth of the cells (6.5, 6.18).

## 1. What is compared with what

THE TWIN: `locked2` of walk 1797627607573, the second lot (the new, wooded property). Its best source is not the page's
file but the two fusings it came from, less what the owner rubbed out, because those say how well each point was seen:
`dense-tsdf7` (the locked walk: 3.9 million points, `seen`, `open`) and `dense-fill` (the second capture), and, best of
all, THE DEPTH PICTURES THEMSELVES of both captures (4,658 and 5,783 frames of 504 x 280 with their cameras), which say
not only where something stands but WHERE THE AIR WAS SEEN TO BE EMPTY.

THE AR: five walks of the same lot, 2-9 December (before the snow), as the app made them, and everything the pipeline
makes of them (the pack `study/1796674435810`, and what surfaces.py and ground-fix.mjs write from it); and one replay of
half of one of them made after the fix of SCAN-PLAN 193. Neither capture has any AR points of its own.

## 2. What the twin may judge, and what it may not

| thing | may judge | may not |
|---|---|---|
| walls | where a wall's face stands, how flat, how thick the AR draws it, which side its errors fall | a wall no camera saw; a deck's slats (closed up in the fusing) |
| ground | height and slope where the locked sheet is one layer | absolute height finer than an inch (snow under an inch on most of it, one pile 3-4 in); gaps; the second capture's own flatness (drawn as one sheet by rule) |
| trees | whether a point stands inside or outside the crown; trunks low down; air seen empty | a branch's exact place; tops; "no tree here" from the twin having no points |
| roofs | eaves, gutters and gables where seen | slopes and ridges: those are borrowed from the lidar and marked so |
| size | to about one per cent (five tapes: +0.06%, give or take 1.2% on 95%) | the AR's overall size finer than that; only differences BETWEEN walks may be claimed finer |
| place | the AR walks against each other and against the video's cameras | anything drawn from cameras carried by the app's own motion (locked2's layer 5): never a judge of place |
| the made-up pole top | nothing | everything |

Standing rules, from the owner and from what went wrong before:
  1. The reference checks the AR, never the other way round. No shape in the twin moves to fit the AR.
  2. NO DIRTY COMPARISONS. An AR walk is put on the twin by its PHOTOS, not by its shapes: a shape fit would hide the
     very error being measured. Pose error, depth error, lag and map placing are told apart, never lumped.
  3. A gap in the twin is "not seen", never "not there". Only air the video looked through is "not there".
  4. The world changed between the walks and the captures (snow, leaves, a car, bins). (FIRST FORM, WITHDRAWN the same
     day before any use: "where two AR walks agree with each other and not with the twin, set aside". An error all walks
     share, which is the very thing looked for, makes them agree too; on made-up walls it threw out 97% of a real 4%
     error and 41% where there was none.) What is set aside is whole named things (a car, bins, a leaf pile, the snow
     pile), told from the PHOTOS of both days and not from any error, and every headline number is given with and
     without them.
  5. The twin has faults of its own. Each kind of truth gets an error floor FIRST; an AR error under the floor is not
     an error.
  6. One lot. A rule tuned here is checked (a) on walks or places held out of the tuning, and (b) on the FIRST lot,
     where no twin exists, by the walks' agreement with each other: it must not get worse there.
  7. The live pipeline changes only by a switch that can be turned back, one change at a time, with its measure here.
  8. No strict rules of angle; the lidar is a loose check, never a rule (the owner). Both stand here too.

## 3. What reading the code and the lab book turned up (before any measuring)

HARD (read in the code):
  - EVERY PICTURE OF ALL FIVE AR WALKS carries the lag of SCAN-PLAN 193: its depth and label grids came from a camera
    frame about a third of a second later than the picture (4.8 degrees and 9 in apart in the middle, 10.6 degrees on
    80%). Every per-picture number in SCAN-PLAN 125-192 was measured on such grids: the wall thickness, the 10% ground
    tilts, the trust table, the 13 ft tree rule. The live points (cloud-*.bin), the near looks, the feet and the track
    are placed by the depth's own frame and are clean of it.
  - The trust table (scan/tools/trust-table.json) calls a cell right when another walk's NEAR (under 6 m) raw depth has a
    cell beside it. High walls, gables and roofs can never have such a witness, so the table drops them by the way it
    was made, not because they were found wrong.
  - scan/tools/lidar-built.mjs gives a building's height from the column's `top`; under a tree that is the TREE's top.
    The model's own `roof` array is right there and the live page uses it (lidar-load.js). A likely fault, ours.
  - twin-onref.mjs scales a walk's places by its fitted size but, for a walk placed by its corners a stretch at a time,
    writes no castScale, so its picture depth is cast unscaled.
  - ground-fix.mjs holds a walk's slow wander once for the WHOLE walk, not a stretch at a time: on made-up data a walk
    whose second visit read 4 in high had none of 1,664 squares believed; the same two visits given as two walks, all.
  - A deck walked twice is believed as ground at deck height and pulls the lawn beside it down (made-up data).
SPECULATION, each a question for the twin:
  - That much of the walls' bulge is the lag. It is a ROTATION about the phone, which the one repair ever tried (a
    shift, SCAN-PLAN 138) could not undo; at 16 ft on a wall 30 degrees off square 4.8 degrees is about 9.5 in, to
    either side.
  - That the lag of the old walks CAN be repaired, though 193 says not: the grid's distances were measured from the
    phone's place at the moment the picture was kept, and the track holds that pose five times a second.
  - That the pool of five walks is a few per cent small against the lidar (it was made at the phone's own size).

THE DESIGN WAS ATTACKED BY FOUR REVIEWERS BEFORE ANYTHING WAS BUILT ON IT (2026-12-23; geometry and timing, statistics,
use to the maps, the twin's own limits). What they found that is HARD (code or the lab book), and what it changed:
  - "The second capture is a second opinion": NOT AS FUSED. In the filling only cells the locked twin had not seen well
    could draw a surface, and each frame's depth was held to the twin first. Its own depth pictures, held only to its
    own solve, are a second opinion; dense-fill is not.
  - The locator as first written matched photos to every frame the solver placed, those of the second capture's 6:00 to
    14:30 among them, where the solver wandered by feet (SCAN-PLAN 212). Those are left out.
  - The fused twin's sheets are thin whether right or not, and on made-up passes 2.5 in apart the sheet stands 2 in
    BEHIND the true wall in the middle (the farther layer wins): each inch would be charged to the AR as bulge. So a
    wall's or the ground's place is taken from the depth pictures PASS BY PASS (a median over passes), and the fused
    cloud is only where to look.
  - 9.9% of the locked points seen WELL were "seen through" by three frames or more of the second capture (SCAN-PLAN 212).
    Counting frames cannot tell empty air; separate passes, with what was left unsaid counted, may.
  - THE MAPS DO NOT READ WHAT THE TREE RULES AND THE TRUST TABLE CHANGE. Those act on the 3D view (mapcloud.bin). The
    shade map reads plants.py's boxes, which have NO rule by distance, and on the second lot the walks' largest effect
    on it is plant ADDED where the lidar has none: 9,573 half-metre cells, against 1,036 refined and 792 trimmed
    (fuse-check, scan-deploy 48116422839). No measure in the first plan touched that.
  - TWO PLAIN FAULTS on that path, whatever the twin says: plants-pool.mjs joins every run of plant in a square foot into
    one box, lowest to highest (a shrub and a limb over it become a solid column; the five walks hold 15,511 boxes on
    12,133 squares); and plants.py takes the ground under a point from the live record's column, which for points past 20
    ft and for the wide look is the crosshair's running average (locate.js:192), on a lot with some 20 ft of fall.
  - The fused model may move a whole wood by up to 6.5 ft to cover plant seen on its near side only (fuse.js step 1).
  - Every one of the live points is, to a millimetre, on the ray of a KNOWN cell of its depth picture's grid. So each
    batch of live points can be solved for its own camera, and the lag of the old walks undone EXACTLY where a batch
    came from the same snapshot as a picture's grid (about three grids in four on a made-up walk).

## 4. The plan (second form, 2026-12-23, after the review)

INSTRUMENTS, each proved on made-up data with the fault put in on purpose (found when there, not found when absent):
  I1. LAG (tune_lag.py). The depth frame's own camera for each old grid, from the live points of the same snapshot. Its
      proof needs no twin: the share of a batch's points that land on the grid to 3 mm has two separate humps.
  I2. PHOTOS (tune_locate_modal.py). Vetted frames only; distinct photo points counted; the error from drawing the FRAMES
      again and again, not the matches; answers from separate passes compared.
  I3. THE WALK ON THE TWIN (tune_place.py). A smooth turn and shift through the solved photos, the app's own motion between
      them, never carried through a jump of the tracking; one size and one tilt a walk; its own error said at every
      moment. Depth is judged only within 3 s of a solved photo.
  I4. WITNESS AND AIR (tune_witness.py). Both captures' depth pictures, each held to its own solve's points, pass by pass:
      for wall, ground and trunk cells the place by each pass; for the air, passes through, passes stopped, unsaid.
      Calibrated both ways before use: known surfaces called empty under 0.5%; points put 1 ft before known walls called
      empty 90%.
  I5. THE CLEAN TWIN (tune_clean.py), an element file: wall faces (chained, broken only where two passes show the break,
      never snapped to an angle, relief kept where it is real), ground LEVELS with step cells, trunks with free lean,
      eave lines, crowns as an interval (surely inside, surely outside, cannot say). Every element says where it came
      from (seen by one capture, by both, borrowed from the lidar, made up, erased) and WHAT IT MAY JUDGE, and the reader
      refuses the rest. Roofs of the lidar's slopes are built for the owner's eye and to judge the AR's raw depth on
      roofs, never the lidar or a map's roof.
  I6. THE TWIN ON THE MAP. The ground gives height and tilt only; walls in opposite pairs and trunks give turn and shift;
      half the buildings place it, the other half are judged, and the other way about.

FLOORS come before any AR number: for each kind of truth, what averages down and what does not (capture against capture;
the tapes as the upper bound).

MEASURES, in order:
  M0. THE SCORECARD, on the finished thing: the fused model the shade map reads, against the twin's evidence, source by
      source (plants, open air, solid, deck, ground), right / false / not seen; and the light on the lawn it makes. Run
      first and after every change. Coverage always beside correctness.
  M1. Size, walk by walk (the pool stands at the phone's own size; one walk's corners said the map is 4.7% longer).
  M2. The lag: undone on the old walks; then whether today's app has any (the raw depth picture's own age), on the replays.
  M3. Depth along its own line of sight, by TRUE distance, slant, label, confidence, raw or filled, the phone's motion;
      asked in the ranges its readers use.
  M4. Ground: luck-corrected share of squares with the right height among those offered; choice; calibration of the trust.
  M5. Solid outside the true footprint, and why (a scatter with no bias at all makes a band 2-3 ft wide by the squares'
      own rule, on made-up walls).
  M6. Plants by distance; clump moves; open-air trims; trunks.
  M7. The lidar: overhang and wall inset by opposite faces; gutter heights; the outbuilding; banks and steps; low returns
      under crowns. NOT its sideways offset (the placing took it) nor its slopes.
  M8. One walk alone against five: what a new user gets.
  M9. The live fix and placed things, moment by moment.

## 5. Rules fixed before any number (2026-12-23)

ZONES. Tiles of 8 m in the twin's frame. A whole thing (a wall face, a trunk and its crown, a deck) belongs to the tile
of its middle; anything else to the tile it lies in. fold = crc32("tt1:" + ix + ":" + iz) mod 4, ix = floor(x / 8), iz =
floor(z / 8). FOLD 3 IS THE LOCK BOX: nothing of it is printed until the rules are frozen, and it is opened once.
UNIT of evidence: (walk, 10 s stretch, zone), never a cell or a picture; the spread is taken over walks and zones both.
A replay counts as the walk it replays.
TWO LEDGERS, never mixed. DEPTH: a photo's own placing, only to explain a cell. PRODUCT: one turn, shift and height for a
walk or for the lot, as shipped. A live rule is accepted on PRODUCT only.
A CHANGE GOES LIVE when all hold: (G0) its measure, population, margin and switch are written here before the run; (G1) better
by the margin with 95% sureness on held-out walk-and-zone; (G2) coverage lost under its margin; (G3) gross errors not up;
(G4) not worse with any one walk left out; (G5) the same sign with the set-aside things in and out; (G6) the first lot's
walks agree with each other no worse and cover no less (that check can refuse, never approve). And it is worth shipping
only if it moves the lawn's light toward the twin's by 3% of open sky on 5% of lawn cells, or the water map's slopes or
hollows, or a placed thing by 6 in. A PLAIN FAULT (the code does not do what it says) is mended on a test, and its effect
measured, without the margins.

| change | first measure, margin | coverage guard |
|---|---|---|
| lag undone on old walks | error across a slanted surface against turn falls 70% | same cells |
| depth's size by distance or confidence | middle of abs ln(AR / true) 20% lower | same cells |
| plants: a trust by distance | false share of judged plant cells; a bin under 60% right goes, over 80% stays | true plant cells lost 3 points at most |
| ground: choice and trust | sq ft believed at 10% or fewer over 2 in and 1% over 6 in: 15% more | the measure itself |
| solid squares | solid outside the footprint halved | footprint found, 5% lost at most |
| clump moves | edge nearer the twin on two sides, or no move | - |

Everything else printed is EXPLORATORY and says so.

## 5b. The instruments as built (2026-12-23, commit 58b596e), and what was decided in building them

Each was written by one agent and then attacked by another with faults planted on purpose; the second mended what it
found. HARD only on MADE-UP yards and walks until section 6 says otherwise. Every one has a self-test (`--selftest`).

  - tune_lag.py: on a made-up 20 minute walk 5,484 of 5,530 batches' cameras told, none wrong; two thirds of the old
    grids given back, one wrong in 1,700. The share on a real walk hangs on the real depth picture's size, not known here.
    SPECULATION from the page's code: today's page still writes some later-snapshot raw and smoothed grids the old way.
  - tune_place.py: within 3 s of a photo the walk stands 1.4 / 2.1 / 3.1 in off. Steps after a page stall are no jumps.
    A whole spell of photos agreeing on a wrong place is found and thrown out. JUDGE DEPTH ONLY where near_s < 3 and not
    doubt. Size not finer than 0.5%.
  - tune_witness.py: DECISION, beyond section 4's rule (BY_NEAR = 16 ft, HIT_FAR = 12 m; to turn it back 0 and 20): where
    looks from within 16 ft settle a box of air, they alone are counted, and a stop past 12 m is "could not say". Reason:
    depth 2% out is 2 in at 8 ft and 10 in at 40; without it no place a foot before a wall read empty.
  - tune_clean.py: each thing's error is drawn toward its kind's, as if 8 more passes had been seen (six lucky passes were
    being called sure). SURE ground is rare by design. DECISION: the captures' disagreement as a whole is said, never
    taken out. A deck under a foot high counts as ground.
  - tune_onmap.py: DECISION, past the plan's "ground gives height and tilt only": the ground's own turn has one weak vote (0.5
    degree at best). To turn it back: GROUND_TURN = radians(3.3).
  - tune-score.mjs + tune_evidence.py (M0): a FAULTLESS record reads 6-13% false by cell count and 1-4% by how much it
    stops, from rounding alone: the 60 / 80% marks for plants are read with that floor in mind.

FOUR PLAIN FAULTS MENDED (rule: the code did not do what it says; commit 431c987), each turned back by a word in TUNE_OLD
(S4's input `old`):
  - `pool`: a shrub and a limb over it in one square foot stay two boxes, in the pool of the walks and in the coarser copy
    for the map's record.
  - `plantground`: a plant past 20 ft is measured from the walk's own ground there, or the lidar's at the height the walk
    stands, not from the ground at the crosshair. A deck is told from the phone's drift.
  - `rooftop`: a tree over a roof does not raise the roof's height.
  - `castscale`: a walk placed by its corners has its picture depth cast at its own size.
Their effect on the second lot is not measured yet: the maps are not made again until M0 has read them both ways.
LEFT ALONE and written down: surfaces.py's check on ARCore's tracked points multiplies by castScale points already in map
metres (a printed check only); skyline-prep's "with trees" surface no longer holds a crown over a roof; scan-deploy's task
`trunks` replaces the pooled plants by one walk's on the old ground (not to be run between tuning runs).

## 6. Results

### 6.1 The lens has a bend, and nothing has ever allowed for it (S12 51302490839, 2026-12-23)
HARD, the video solves' own lens (COLMAP, SIMPLE_RADIAL), printed for the first time: the locked walk 887.4 px of 1280
across with a bend of +0.0551; the second capture 890.2 and +0.0479; the 640-wide stream every AR walk is made on
(walk 1796674435810's own solve) 449.7 px and +0.0473, where the phone says 441 to 446 px and no bend. As sums: a straight
lens puts a ray 0.13 degrees out half way up a portrait picture, 0.72 at its top and bottom edge and 0.97 in a corner
(at 10 ft: 0.3, 1.5 and 2.0 in), always outward.
  - THE TWIN was drawn as if the lens were straight (poses.json drops the bend), so what it drew from the top and bottom
    of the frames is out by up to that much, at different places for frames that looked up and frames that looked down.
  - THE AR takes the lens as straight too (Snapshots.kt, scan/lib/track.js, keyframe.js: one length and a middle).
NOT KNOWN: whether ARCore's depth picture is itself already straightened (then the AR's rays are right and only the
photos bend). SPECULATION: that the bend is part of the ground's layers in the second capture, where the phone was
held higher and the ground lay at the foot of the frame. Both are asked next: the witness table straightens the rays
and the passes' agreement is taken with and without.

### 6.2 The photo locator's first trial (S12 51302490839, 30 photos a walk)
HARD: 5 of 180 photos placed. THE SECOND CAPTURE'S CAMERAS, each solved from the locked walk's frames alone: 24 of 95 asked
could be told; 1.9 / 3.9 / 25.6 in and 0.21 / 0.43 / 2.25 degrees from where its own placing has them (50/80/95%); 20
kept, 4 off. So where the second capture can be checked by the first it stands within a few inches, but for one stretch
near 4:00-6:00. The features of 5,003 frames are kept (12 min, once).
DECISION: frames for a photo are chosen by where the walks' shared map says it stood, once a few sure photos have said
where that map lies in the twin (to choose what to compare with, and to throw out an answer 8 ft off; never to place).

### 6.3 The locator made to work (S12 51306847406, 51309003416; 40 photos a walk; 2026-12-23)
HARD: 15 of 240 photos placed when every match was pooled; 55 of 240 when each photo-and-frame pair had first to hold
together by itself (in a wood any frame gives dozens of chance matches). By walk 11, 10, 15, 5, 10 and 4 (the replay) of 40.
  - ALL 53 sure photos of all six sets agree on ONE place of the walks' shared map in the twin, 0.9 ft off it in the
    middle, 1.9 on four in five. That is the photos' and the walks' own map placing together, and the first tie between
    the twin and the map (no shape in it).
  - THE SAME PHOTO SOLVED FROM TWO SEPARATE PASSES: mostly 2 to 5 in and 0.3 to 0.6 degrees apart, with some far out (10 to
    22 in): single answers are not to be believed alone; the smoother has to throw such out.
  - THE LENS: on every one of the six walks 0.98 of the video solve's length fits best, which is the phone's own length,
    with the bend as the solves have it. SO THE PHONE'S LENGTH IS RIGHT AND ITS LENS IS NOT STRAIGHT. (Not borne out on more
    photos: see the correction in 6.11.)
  - The second capture's frames against the locked walk's alone: 49 told, 1.9 / 4.2 / 12.2 in.
DECISION: the phone's length, the captures' bend; the full run is S12 51310880532 (run "full1").
MODAL: three trials about $0.75. The running total is kept in docs/SCAN-PLAN.md 195.

### 6.4 The lag of the old walks CAN be undone, and how good the phone's depth is once it is (S12 51324504344, 51325129792)
HARD, on all six sets of the second lot, no twin used:
  - The proof is as clean on real walks as on made-up ones: the best batch's share of points on a grid has two separate
    humps, and 99-100% of the batches of live points have their own depth frame's camera told, to 0.005 degree and a
    fifth of a millimetre by their own points. The phone's own word (the near looks carry their frame's place) agrees
    within 3 mm for 79-83% of them, for 0% of cameras put 30 mm off.
  - A picture's depth came from a frame 3.5 to 4.6 degrees and 5 to 12 in away in the middle, 17 to 21 degrees and 19 to 30 in
    on one in twenty.
  - PUT BACK for 58-68% of the raw grids of the five old walks (the rest came from a snapshot no batch was made of).
  - WHAT IT WAS WORTH, the grids against the clean live points of OTHER moments of the same walk, how unlike in depth
    (50 / 80 / 95%): as written 3.8-5.1 / 8.2-10.7 / 17.5-23.2%; put right 0.6-0.8 / 1.0-1.5 / 1.8-2.9%. So ARCore's raw depth
    agrees with itself over a walk to under 1% in the middle: MOST OF WHAT WAS TAKEN FOR ITS NOISE IN SCAN-PLAN 125-192
    WAS THE LAG. (With itself: whether it is right is the twin's to say, 6.6 on.)
  - TODAY'S PAGE, by the replay: 29 of 1,602 grids of pictures marked mended are still written the old way, and 202 of 555
    smoothed grids cannot be told. Use only rows with `ok`.
SCAN-PLAN 193's "the old grids cannot be repaired" is WITHDRAWN for about three in five of them.
SPECULATION: the rest could be placed by sliding their camera along the track until the grid fits the walk's own clean
points (choosing among known cameras by likeness was right 96-98% of the time). Not built: new walks do not need it.

### 6.5 The clean twin, and how far it can be trusted (S13 51324537026, 51325915412, run c1)
HARD, inches, each capture's depth pictures held only to its OWN solve's points:
  - GROUND: one pass is good to 0.7 (locked walk) and 1.0 (second capture); capture against capture 1.0 / 2.3 / 4.9 apart,
    of which 1.1 is shared and does not average out. 28,154 sq ft of ground, 8,634 squares may judge a height, 697 are
    SURE. Steady difference -0.2 (snow and placing together).
  - WALLS: 25 faces, 2,800 sq ft trusted, their place known to 0.8 / 1.0 / 1.2; the captures 0.8 / 1.4 / 2.8 apart on 31
    faces. 5 phantoms told and left out, 10 double sheets that judge nothing.
  - AIR: 0.00-0.03% of known flat things called empty; it finds 71-95% of the empty places it was tried on, so what it does
    not call empty says nothing.
  - TRUNKS ARE POOR: 10 of 46 seen by two passes, two may judge a place. CROWNS: 5% of their parts have a sure outside.
    The clean twin cannot judge a crown's outline by itself; the air, cell by cell (M0), has to.
  - TAPES on it: +5.9, +3.6, +1.3, -6.7, +5.0 in.
  - THE LIDAR ALONE COULD PLACE IT ONE WAY ONLY (one pair of opposite walls seen whole): 38 in unsure the other way.
DECISION: the twin is laid on the map by the walks' photos instead (tune_tie.py), the lidar's answer beside it as a check.

### 6.6 The first three walks laid in the twin by their photos (S12 51335424319 and the runs after it, locate "part1", place "p1"; 2026-12-23)
The full photo run keeps its answers after each walk; the first three were read while it went on. HARD:
  - Photos with a camera kept: 259 of 796, 157 of 713, 252 of 698. A held-out photo 0-3 s from a kept one stands 1.9 / 0.8 / 1.2 in
    from the path in the middle, 7.4 / 3.0 / 5.9 on one in twenty: the instrument is good to about an inch near a photo.
  - A photo's pose is right in time: 0 to 1 ms from its own moment, give or take 2. (The lag was the depth's alone.)
  - THE PHONE'S OWN PATH IS GOOD: one turn, one shift, one size and one tilt for a whole 13-15 minute walk leave 8.4, 4.3 and
    4.8 in of it from the twin's in the middle, 21.6 / 12.9 / 8.6 on one in twenty; its HEIGHT 2.1, 0.8, 0.9 in (4.7 / 3.3 / 2.8).
  - Two of the three hold two jumps of the tracking each, 30-41 in.
  - Size: the twin is +0.92, -0.03 and +0.10% of the phone's (give or take 0.2 each): walks differ from each other by a percent.
  - The twin leans 0.14 degree against the walks' gravity, which agree with each other to 0.07.
  - Laid on the map by these, the LIDAR'S GROUND stands 1.1 / 3.1 / 5.3 in from the twin's by 15 ft tiles, after one height; the
    lidar's own way of placing the twin comes out 14 in and 0.36 degree from it, inside its own doubt.

### 6.7 OUR PLACING BENDS THE WALKS (S12 "tie" t1, three walks; the other two not yet looked at)
HARD: AS SHIPPED ON THE MAP the three walks stand 16.6, 8.9 and 6.8 in from where they were (middle; one in twenty 32.7, 20.5,
14.5), one common turn and shift taken out: WORSE than the phone's own path as it came (6.6). twin-onref.mjs gives every
15 m stretch the turn and shift its own shapes ask for, by itself, and the stretches jitter. The placing also draws the
walks 1.2% small (give or take 0.75).
The same stretches held together, one turn and shift fitted over R of walking either way, never across a jump (all three
walks, middle / one in twenty, in):
  as shipped 10.8 / 22.6; 49 ft 10.2 / 19.6; 98 ft 9.3 / 18.6; 197 ft 8.4 / 18.1; 394 ft 7.4 / 17.4; 787 ft 7.5 / 17.3; the whole walk 7.9 / 17.2
  chosen on the other two walks each time (394 ft every time), judged on the third: 3.5, 3.8, 2.8 in better.
G0, WRITTEN BEFORE THE OTHER TWO WALKS (1796674435810, 1796846156385) ARE PLACED:
  change: a walk's stretches held over 120 m (394 ft) of walking, never across a jump. Switch: TUNE_OLD=hold.
  measure: the middle distance of a walk's path as placed from the twin's (PRODUCT: one common turn and shift for all).
  passes when: better on BOTH walks, by 15% or more taken together, and one in twenty not worse on either.
  coverage: no stretch loses its place (a moment further than 30 m from any matched stretch has none today; the same then).
  first lot: the walks' squares in common (plants-pool's "in step") and the ground's passes agreeing: not fewer.

### 6.8 The bench: the second lot's maps made again with one thing changed (S12 51330014358, 51333273609, 51337004566)
Everything the maps are given is made again from the packed walks (scan/tools/tune-make.sh) and kept as maps-<name>.tar; the
maps are not touched. HARD:
  - THE BENCH IS FAITHFUL: with every mend turned back it gives 9,003 plant boxes, 2,233 believed squares and 7,555 sq ft solid
    where the live maps have 9,011, 2,238 and 7,556.
  - THE GROUND UNDER FAR PLANTS (the mend `plantground`), checked on points past 20 ft over ground the same walk saw from near:
    the crosshair's number was off by 14-23 / 33-42 / 66-81 in (five walks); the ground now used 2-3 / 7-12 / 13-29. Plant squares
    2,048 -> 1,610, 5,115 -> 4,703, 388 -> 384, 931 -> 820, 3,642 -> 2,887.
  - THE WALKS AGAINST THEMSELVES ON THE GROUND (no twin, no lidar in it). One pass against the others, 50 / 80 / 95%, in; squares
    believed; two halves of the passes apart; and the pictures' grounds of walks 2-5 set on the first, 80%:
        as the maps are        1.9 / 4.4 / 8.9   2,233   1.0 / 1.9 / 3.5   21.3 13.4 18.4 17.9
        held together only     1.9 / 4.3 / 8.4   2,325   0.9 / 1.9 / 3.2   20.5 12.6 19.1 17.4
        lag mended (rest kept) 1.6 / 3.6 / 7.4   2,468   0.8 / 1.7 / 3.1   20.7 12.0 17.4 16.3
        lag mended or dropped  1.5 / 3.3 / 6.7   2,473   0.8 / 1.6 / 2.7   13.8  8.4  9.8  9.8
        the last, and held     1.4 / 3.1 / 6.4   2,553   0.8 / 1.6 / 2.5   14.3  8.0 10.0  9.9
    So the lag was most of what made the walks' grounds disagree, and undoing it on the old walks is worth having whatever
    the twin says. Dropping what cannot be mended costs a quarter of the squares the pictures stood on (29,430 -> 22,771) and 7%
    of those the near looks did (6,695 -> 6,277), and still believes more.
NOT DECIDED: whether the maps read "mended" or "mended or dropped" (walls and plants are to say, 6.10 on).

### 6.9 The scorecard's first reading, and why it cannot be believed on plants yet (S12 51337167396, run s1, placing t1)
HARD, fold 3 left out:
  - The clean ground lies 1.3 in from the lidar's in the middle, 2.8 on 80%; of 1,553 cells inside the lidar's roofs the twin
    calls none empty: the placing is sound.
  - WHAT STANDS AND IS IN THE MODEL: of 6,597 cells where the twin saw something, the lidar alone has 34%, the fused model 71%.
  - Walls and decks the walks added: 1,116 cells right, 12 false (14 zones).
  - The walks' believed ground: 179 cells nearer the twin's, 265 farther; 1.9 in off it where the lidar's is 1.3. The walks' ground
    as it is now is NOT better than the lidar's where the twin can judge.
  - The light on the lawn: the fused model's cell is off by about 2 points of open sky after what the twin can correct, the
    lidar's alone by 6 to 7.5.
WHY PLANTS CANNOT BE JUDGED BY IT YET: under 30 ft the twin says EMPTY for 0-1% of cells and "could not say" for 75-88% (among bare
branches the depth model was unsure and those cells were blanked), but PLANT or BUILT for 4-10%. So a wrong plant there can
hardly be seen as wrong, and a right emptying hardly as right: "emptied: 21 false, 0 right" may be only that. Nothing about
plants is changed on these numbers. By them the two plant mends lose about as many cells the twin has standing as cells it
has empty (right 1,084 -> 864, false 158 -> 136), which would be a reason to doubt them if it could be believed.
BEING BUILT: the video solves' own sight lines (every matched point says the air between it and the camera was open), and shares
corrected for how often the twin can say either thing.

### 6.10 The held stretches on the two walks they were not chosen on: NOT PASSED; and what the bend is made of (S12 place p2, tie t2)
All five walks and the replay laid in the twin (after the locator's second pass). Photos kept: 169 of 900, 194 of 797, 252 of 698,
157 of 713, 259 of 796; replay 122 of 557.
HARD, G0 of 6.7 answered: 1796674435810 17.9 -> 16.9 in the middle (one in twenty 42.7 -> 36.5), 1796846156385 21.3 -> 17.0 (34.4 ->
32.8): better on both, one in twenty not worse, 13.5% taken together where 15% was written down. IT DOES NOT PASS, and stays off
(twin-onref.mjs HOLD = false). (One placing for the whole walk between jumps would have been 27% better on the two; it was not
what was written down, so it is not taken either.)
HARD, all five: as shipped 14.6 in in the middle, 28.8 on one in twenty; held over 394 ft 11.4 / 24.3; one for the whole walk 10.6 /
23.2; the phone's own path by itself (its own turn, shift, size, tilt) 8.2, 10.6, 4.8, 4.3, 8.4.
HARD, WHOSE BEND IT IS (each walk's own turn and shift out, 13 ft tiles two walks or more passed, rms):
      as shipped                 14.9 in, of which 9.2 (7.3 to 11.0) the same for different walks at one place, 11.7 each walk's own
      held over 394 ft           11.9, 7.0 (5.3 to 8.6), 9.7
      one for the whole walk     11.4, 4.8 (2.2 to 6.4), 10.3
  A phone's own drift is not shared by walks on different days, so the 4.8 in of whole walks is the twin's own bend and what else
  is common; the rest of the 9.2, about 8 in rms, is THE MAP'S REFERENCE SHAPE BEING BENT, and every walk laid on it takes the bend.
  (So the twin's own bend is under 5 in rms over the lot, which is also the limit of this measure.)
DECISION: neither holding nor one placing a walk is pursued further; both leave each walk's own drift in. Being built instead:
all the walks of a map laid on one another at once (scan/tools/walk_graph.py): the phone's own steps, as stiff as they were
measured, and a shape match wherever two stretches saw the same thing. No twin and no lidar in it. Its pass mark, written now:
  measure: the middle distance as in 6.7, all five walks, against as shipped (14.6) AND against one placing a walk (10.6).
  passes when: under 10.6 x 0.75 = 8.0 in in the middle, one in twenty under 23.2, better than as shipped on every walk; the
  walks' own ground passes agree better than 1.5 / 3.3 / 6.7 (6.8), and no fewer squares are believed; on the FIRST lot (no
  twin) its walks' ground passes and plants in step no worse than as shipped.

### 6.11 The full photo run (S12 51310880532, "full1"; place p3, tie t3; 2026-12-23)
HARD: 1,219 of 4,461 photos have a camera: 274 of 796, 167 of 713, 267 of 698, 182 of 900, 202 of 797, replay 127 of 557. 1,152 of
the 1,153 sure ones of all six sets agree on one place of the walks' map in the twin, 1.2 ft off it in the middle. The same photo
from one pass of each capture: 1.4 to 2.9 in and 0.3 to 0.5 degree apart in the middle, 5.5 to 14 in on one in twenty. What gets no
camera is mostly what the captures never stood near, or looked at the other way. The third pass added 5% and no more is asked.
6.6, 6.7 and 6.10 were measured again on it: the same within half an inch everywhere. The files to use from here: walk-<id>-p3,
t3-twin-map.
CORRECTION TO 6.3's LENS (60 photos a walk this time, not 10 to 15): on all six walks a straight lens at the phone's own length is
the worst of those tried (1.60-1.68 px across the lines), the phone's length with the captures' bend 1.51-1.62, and a STRAIGHT
lens 2% longer than the phone's 1.48-1.56, as good or better on five of six. So "the phone's length is right and its lens is
bent" is NOT shown. What is: a straight lens at the length the phone gives puts rays out by up to 0.7 degree at the top and foot
of the picture, one way or the other. Which of the two it is hardly matters at the edges and is 0.1-0.2 degree in between.
MODAL: 2 h 50 min; the machine was taken back at 1 h 32 min and the run began again from nothing (the frames' features and the
vetting were kept, the photos' work was not). About $4.40, where I had said $2.

### 6.12 The bench had left out the live study words; run again with them (S12 51361222908; made o2, n2, m2, d2; 2026-12-23)
FOUND by the shapes' checker: tune-make.sh passed an EMPTY SURF_STUDY, which surfaces.py reads as "none of the day's studies", while
the live update sets nothing and gets the default words. Mended (study=default unless said). HARD, all four made again: 6.8 stands.
Believed squares 2,233 / 2,233 / 2,468 / 2,473 and one pass 1.9/4.4/8.9, 1.9/4.4/8.9, 1.6/3.6/7.4, 1.5/3.3/6.7 in, the same to the last
figure; solid 7,557 / 7,558 / 7,550 / 7,528 sq ft; boards 331 / 331 / 332 / 167. NEW IN IT: leaving out the pictures that cannot be
mended (d2) loses HALF THE DECK (332 -> 167 sq ft) and 1.7 million of 3.2 million built cells. A point against "dropped" for solids,
beside the one for it on the ground. These four take the place of maps-old/new/mend/drop in what follows.

### 6.13 The aerial lidar against the clean twin, first reading (S12 51361738033, run l1; clean c1, placing t3; 2026-12-23)
scan/tools/tune_lidar.py + tune-lidar.mjs, the shade map's rule run again column by column (99.7% the same kinds as the model that
ships). The lidar of this lot was FLOWN 9 YEARS BEFORE the video, leaves off, 1.8 ground returns a square metre. HARD, on what the
twin may judge (its ground's own error 0.9 in in the middle; the lidar's height and tilt as a whole taken out as the placing's):
  - THE LIDAR'S GROUND IS GOOD HERE, 50/80/95% off in inches: flat and open 0.7/1.2/2.3 (302 sq ft); sloping 5-15% 0.8/1.3/2.0 (1,881);
    15-35% 0.8/2.1/3.3 (66); under a crown 1.0/1.9/3.1 (1,088) and no higher or lower there than the open ground beside it (-0.2 in,
    -0.5 to +0.4); within 4 ft of a wall 0.9/1.8/2.5 (264). WHERE IT FAILS: on or within 4 ft of a step or steep bank 2.0/5.3/11.9 (1,588
    sq ft), and where no ground return lies within 7 ft 6.6/12.1/14.2 (60 sq ft, thin).
    So the walks' ground earns its keep AT STEPS, BANKS AND GAPS, and must beat about 1 in / 2 in elsewhere to be worth believing.
  - THE HOUSE UNDER TREES IS HALF MISSED BY THE RULE: inside the bigger building's own walls (2,842 sq ft) the model calls 64% built;
    30% of its high returns are of split pulses (branches over the roof). The other building 94%. Of the misses, by the first test
    failed: a quarter of the patch's pulses split (structures.js why 5, SOLID_TREE_SPLIT) 678 sq ft, returns spread 1.5 m or more 129, no
    return 118, under 3 returns 108. SOLID_TREE_SPLIT 0.25 -> 0.35 would find 1,012 sq ft more here and call nothing falsely
    HERE; ROOF_FLOOR_MIN 2 -> 1 646. ONE BUILDING, one lot: a finding for the features session to try on its 49 lots, not a setting.
  - Decks a foot or more up: the lidar's ground is not pulled up to the boards (100%, 85 to 100, of 211 sq ft).
  - THE GROUND KERNEL (0.8 m today): 0.5 m reads 0.13 in better everywhere (0.00 to 0.28), 0.29 near steps (-0.03 to 0.59): not worth
    a change by itself.
  - Plant 8-60 ft up that the twin saw: the lidar has something at 95% (84 to 100) of 636 sq ft, though nine years older. Low
    things 1.5-7 ft: at 49% (24 to 77) of 210 sq ft.
CANNOT SAY: the twin's word on empty air (c1) reaches 0% of the lidar's 72,160 plant returns, so what of the lidar's crowns is gone or
drifted waits for the matched lines (5b, c2); how far roofs reach past walls (one pair of opposite sides); steps' rounding (2 steps).

THE FEATURES SESSION'S ANSWER on the two settings of public/shade/structures.js named above (their count on the labelled crowns, 2026-12-23, their
SHADE-FINDINGS 37; not measured here): 52 lots, 145,309 columns called building as it ships. SOLID_TREE_SPLIT 0.35: +797 and -13, of which 34 inside a labelled
crown (30 of them on what are most likely poultry houses). ROOF_FLOOR_MIN 1: +4 and -63. So the split would cost next to nothing in crowns; whether
the 763 new columns outside them are buildings is not known. Nothing changed in the rule: a check against building footprints comes first.

### 6.14 The phone's depth against the twin (M1-M3; S12 51365361349, run dp1; clean c1, placing p3, six walks; 2026-12-23)
scan/tools/tune_depth.py: each depth frame's own camera put in the twin by the photos, each cell's sight line met with the twin's walls, ground
and decks. 1.18 million cells on surfaces, right or wrong asked of 680,000, nearly all GROUND WITHIN 6-10 FT; walls, trunks and trees
too few to rule on (21 of 110 faces may judge). DEPTH ledger: it explains, it changes nothing by itself. HARD:
  - THE LAG FIX IS RIGHT, BY A WITNESS THAT HAD NO PART IN MAKING IT. The old walks' grids stand 3.6 in off the surface as written (2.9 to
    4.7), 1.9 put right (1.5 to 2.8), 8.6 turned the other way by as much; grossly wrong 24% -> 12%. What the lag's turn carries them off
    falls by 93% (61 to 119). Where the phone had hardly turned the two are alike (2.0, 1.5).
  - THE DEPTH PICTURE IS NO OLDER THAN THE POSE IT IS GIVEN: -7 ms (-15 to 0); a made-up turning, which must read nothing, -4. No live fix.
  - NO CORRECTION OF THE DISTANCE IS WORTH MAKING: one size and slope for all takes 2% off the held-out miss (-8 to 7), one each walk
    none. It reads 3% shorter for every 10 ft past 10 (1.9 to 4.5), too little against its scatter.
  - CAST_CONF 0.3 STAYS: raw from 0.05 up does no better (-0.5 points, -4.7 to 4.4). At one and the same cell the raw and the smoothed are
    equally often right at every confidence.
  - NO REACH BY CONFIDENCE BEATS TODAY'S by the 3 points asked, where the twin can judge (ground within 6 ft: today 77.5% right, 3.4% grossly
    wrong, 98% of the surface kept).
  - Ground 6-13 ft off: 58% right (to the tool's own mark), 13-30 ft 31%, reading 5% short; walls 41% and 26%. NEARNESS IS WORTH MORE THAN
    ANYTHING THE PHONE SAYS OF ITSELF; cells met at over 60 degrees are wrong 12 points oftener than at 30 less (3 to 22).
LIKELY, NOT YET A RULE:
  - THE LENS AGAIN (6.1, 6.11), now from the depth itself: its rays as the app draws them are 0.4 degrees too wide at the picture's top and foot
    (0.01 to 0.71); a 2% longer lens or a bend, which of the two is not told. At 10 ft, under an inch, at the edges only.
  - CELLS FILLED FROM THE SMOOTHED PICTURE PAST 10 FT are grossly wrong 37-75% of the time where the raw ones there are 8-26%, under every
    label alike. But the twin could judge only 1-11% of them (the mark is 30%), and at one cell raw and smoothed are equal, so it
    is the CELLS that are hard (raw under 0.3) and not the smoothing. To be tried as a rule on the PRODUCT: no fill past 10 or 13 ft.
  - TREE POINTS ARE NOT DRAWN TOO FAR out to 66 ft: the live ones stand -2 to +0.3 ft past the first thing the twin has on their line. PAST 66
    FT they stand 33-52 ft past it. The smoothed fill 26-66 ft is 9 ft past (4 to 17).
CANNOT SAY: any share of tree points right (put 15 ft wrong on purpose they are called wrong 0-3% of the time: c1's air is silent there); the
depth's size to 1%.
WHAT IT MEANS FOR THE PLAN: the phone's depth is not where the errors are, once the lag is out. The placing is (6.7, 6.10).

### 6.15 The walks' ground against the twin's (M4, M8; S12 51366634143, run gd; bench map d2, clean c1, placing t3; 2026-12-23)
scan/tools/tune_ground.py. 5,557 sq ft stood on outside the lock box, 2,139 of them the twin may judge (its own error 0.8 in in the middle);
only 372 are SURE, so BY THE PLAN'S OWN RULE THESE NUMBERS RANK, THEY SET NO MARK. HARD, within that:
  - THE RIGHT HEIGHT IS NEARLY ALWAYS AMONG WHAT THE WALKS SAW (the owner's question: which ground is the right one). One of a square's
    passes lies within 2 in of the twin on 76% of squares, 91-93% where four to ten passed. Were every pass's height known, today's
    rule would believe 1,221 sq ft and 5% of it would be over 2 in off.
  - WHAT SPOILS IT IS THE HEIGHT WE SET EACH WALK AT. Today one height a walk (against the lidar, 21 ft squares): what is believed is over 2
    in off on 34% (14 to 52), over 6 in on 3.0%. THE LIDAR on the ground stood on: 23% and 6.5%. So where both speak the walks'
    believed ground is today WORSE than the lidar's, but for slopes over 20%, where the lidar is over 2 in off on 88% and the walks on
    65% (41 sq ft). BELIEVED stays off (ground-fix.mjs), rightly.
  - The phone's own height wanders 1.7 to 7.0 in (80%) about one number over a walk, 1.0 to 2.6 about its mean over a minute, 0.3 to 0.6 over
    ten seconds. A walk at one number cannot be right to 2 in.
  - EACH HOLD TRIED, a pass off on 80%, in: today 4.0; one number 4.0; along the walk's own time 180 s 3.9, 90 s 3.7, 60 s 3.4, 30 s 3.2, 10 s
    3.0; THE STRETCHES TIED TO ONE ANOTHER WHERE THEY CROSS 3.0, holding all of them; the twin itself 2.0. Those by time lean
    on the lidar more the shorter they are; THE TIES DO NOT.
  - WITH TODAY'S RULE AND ONLY THE HOLD CHANGED, held by ties: 1,224 sq ft believed (976), 20% over 2 in (34), 0.7% over 6 (3.0); rightly believed
    +338 sq ft (+87 to +631), wrongly -90 (-337 to +162). The best of 25 single changes, so EXPLORATORY until seen elsewhere.
  - A LEARNT SCORE DOES NOT PASS (the plan's mark): 38 sq ft believed. Dropped. Not found at fault: plants or chairs taken for ground (2.2% of
    squares), a square's own height against its look's plane, heights stretched by the size.
  - Two passes under 20 s apart agree and are both wrong 45% of the time, no better than two walks (47%): agreement within a shared wrong
    height says little. Again the hold.
CANNOT SAY: decks (5 sq ft); the old pictures' lag in the ground (not found in what is near the feet: 2.3 and 2.3 in).
DECIDED: the ground's cure is sought in the walks laid on one another (scan/tools/walk_graph.py, whose heights are exactly such ties),
not in a cleverer rule of belief. It is judged by this same tool, today's rule kept, the hold its own.

### 6.16 The walks' walls against the twin's (M5, solids only; S12 51369609143, run sh1; bench map m2, evidence s2, clean c1, placing t3; 2026-12-23)
scan/tools/tune_shapes.py. 214 ft of 20 trusted wall faces in 9 zones, 3 ft tall or more. The measure: square feet of solid past the wall,
joined to it, in air the twin saw empty, for each foot of wall (how many feet it bulges), and the share of the wall found. HARD:
  - WALLS DO BULGE, AND IN THE MIDDLE, as the owner said of ARCore: the cells that looked at a wall stand 5.7 in farther out at its middle
    than at its ends (1.8 to 10.9; 29 walls, 69% of them that way); as drawn 20 in (0.5 to 39; 5 walls of 8 ft or longer, thin).
  - THE MAP AS MADE: 0.73 ft of false solid a foot of wall (0.56 to 0.96), wall found 94%. The walks' own walls 0.42 (0.22 to 0.65) and
    67%, and they are 9% of the map's solid but 52% of its bulge.
  - IT IS SCATTER, NOT A LEAN: with every lean taken out the same scatter alone draws 0.35 of the 0.42; the lean gives -0.06 (-0.25 to 0.17).
    The cells scatter 11-17 in (one standard deviation) about their walls.
  - MUCH OF THE SCATTER IS THE WALKS DISAGREEING WITH ONE ANOTHER: one walk alone draws 0.09 ft of bulge (and finds 8% of the walls: the drawing
    asks for many sights), the five together 0.42. The map has the walks 17.6, 21.4, 7.3, 9.5 and 15.5 in from their photos' places.
  - NO NUMBER OF THE DRAWING HELPS without losing the walls with it (27 settings of HALO_SHARE, BUILT_MAX_M, STAND_M, STAND_TOP_M, MIN_PTS,
    WALL_SHARE, CAST_CONF, smoothed fill or not): HALO_SHARE 0.4 halves the bulge and drops the wall found from 67% to 42%.
  - The lag, undone, changes the walls' drawing by nothing (0.35 -> 0.34 ft on the same 2,336 pictures).
  - ARCore's own flat walls stand 1.0 in out in the middle but one by one -9.6 to +11.4, 6.9 in either way: no better than the cells.
WHAT FOLLOWS: (1) the placing first (the walks laid on one another), then this again. (2) A wall to be drawn at the MIDDLE of its
sights ACROSS it (thinned along its own facing) and not wherever enough sights fall: HALO_SHARE compares a square with the most crowded one
near it in ANY direction, so a well-seen stretch of wall puts out a less-seen stretch beside it. To be built and tried after (1).

### 6.17 A wall thinned across its own run: a first try (S12 51371103225, run sh2; as 6.16)
surfaces.py THIN_ACROSS, off for the maps (TUNE_NEW=thinwall=0.55 asks for it): on something drawn out a square is measured only against the
squares ACROSS the way it runs. On made-up walls the false solid falls from 1.16 to 0.16 sq ft a foot and more of the wall is found.
On the real five walks, judged where it was not fitted: 0.42 -> 0.37 ft (change -0.12 to -0.00), the wall found 67% -> 68%, 0.55 of the
crest chosen in every fold, better whichever walk is left out; one walk alone 0.11 -> 0.09, 17% -> 16%. The first change to
the drawing that lessens the bulge and loses no wall, but SMALL: the scatter it can thin is a wall's own, not five walks standing
apart. To be asked again once the walks lie together.

### 6.18 Two tools changed before the next reading of the plants (built, then attacked; not yet run on the real twin)
  - THE TWIN'S WORD ON EMPTY AIR (tune_witness.py, tune_evidence.py). My brief for it ("a cell with N matched lines through it and none
    stopped is empty") was UNSAFE: a line that was stopped is not in the solve, so it can be true in the middle of a crown (24% of such
    cells called open on made-up groves). Built instead: a point seen, missed while in view, and seen again within 3 s is a miss; the
    misses along a cell's lines give the MOST it could stop, at 95%. Used only if on this very capture cells holding the other capture's sure
    limbs are called open under 0.4 times as often as air looked at as well.
  - THE SCORECARD (tune-score.mjs). It divided nothing by how often the twin can say a thing: plant is seen where it stands far more
    often than empty air is seen empty, so "false" read far too low. Now each kind is divided by its own rate, by height, distance and how
    well the zone was seen; it says CANNOT SAY where a rate is under 2%; two records are compared on the cells they differ in. The light
    figures of 6.9 (5.9 and 7.5 against 2.1 and 1.9) are the kind the checker found to flatter the walks 1.5 to 2.8 times: NOT TO BE QUOTED.

### 6.19 THE WALKS TIED BY THEIR OWN PHOTOS (2026-12-23; S12 51372426163, 51373058274, 51373410187, 51374621174, 51378993712, 51381845036, 51382960291)
What 6.10, 6.15 and 6.16 all came to: the walks must be laid on one another, and on nothing bent. Two tools, neither with any of the
twin, the lidar or a paid machine in it, both able to run in a map's nightly update:
  - scan/tools/walk_graph.py: every walk a chain of moments 4 s apart, stiff as the phone's path was measured to be, tied where two sights
    share a flat piece of wall, trunk or ground; and by --ties, the photos';
  - scan/tools/photo_ties.py: a photo against the photos of the other walks (and of its own at another time) that stood near looking the same
    way; SIFT marks; the turn, shift and height between the two walks' frames there, from the walks' own depth and sense of down.
HARD:
  - BY SHAPES ALONE IT FAILS HERE and says so itself (runs g1-g4): 1,400-2,700 upright patches a walk, in the wood mostly branches; the lot
    solved in two halves stands 13-16 in apart. Reading the kept pictures' own depth as well as the live points gave a third more
    patches, not ten times. Against the twin 11.3-12.3 in in the middle (the maps 14.6), 28-35 on one in twenty.
  - THE PHOTOS' TIES ARE RIGHT (run p1): 415 of 30,063 pairs compared. 188 have both moments near a photo the twin's locator placed: the two
    sights of one point stand 1.2 / 2.1 / 4.3 in apart across the ground (50/80/95%), 0.6 / 1.3 / 2.2 in height, 0.2 degree; 1% over a
    foot, none over two. The map has the same places 15.3 / 29.6 / 38.9 in apart. (It is also a check on the twin's locator: two
    ways that share nothing agree to an inch.) 8 minutes on a free runner.
  - WHERE THE PHOTOS TIE THEM THE WALKS AGREE, BETWEEN THE TIES THE PATH BENDS TOO EASILY: with the ties the walks stood 11.1 in from the twin
    in the middle but 8.1 when each part of the answer was laid whole. The phone's steps wander 0.65 in a root second, but the phone
    knows places again and comes back: over 13-20 minutes a path lies 4.5-10.6 in off one whole placing, not feet. A rule was added
    (--bend: how far a moment may stand from its part laid whole). Chosen by ties the solve never saw and by the two halves, never by
    the twin: held-out ties 14.3 / 26.3 / 35.6 in on today's maps, 11.5 / 23.9 / 42.2 with parts laid whole; solved 7.2 / 12.7 / 24.9 with no
    such rule, 6.2-6.9 with 3-8 in; the halves 12.9 in apart with none, 8.4, 7.7, 6.7 with 8, 5, 3 in. Upright shapes left out and the
    path held stiffer: 5.5 / 10.7 / 32.7.
  - The ground, one pass against the others: 2.4 / 5.5 / 12.1 in as the maps are, 1.3 / 3.3 / 9.0 laid together, in every setting.
  - MORE TIES (run p2): a guess now needs a depth in either photo and not in both. 39,912 pairs, 1,416 ties, as right as before (349 between
    walks judged: 1.2 / 2.7 / 5.4 in; 1% over a foot). 29, 30, 91, 82 and 47% of the five walks' ten-second spells hold one.
  - THE SETTING CHOSEN BEFORE THE TWIN WAS ASKED (run g7, six tried; the ties held out by place, then the halves): photo ties and ground, NO
    upright shapes, bend 3 in, the path at 0.4 in and 0.1 degree a root second ("g7c"): ties held out 4.2 / 10.2 / 35.7 in (the maps
    14.3 / 25.1 / 34.8), the halves 6.1 in apart.
  - THE TWIN'S ANSWER (S12 51389656172), each walk's middle, as the maps have it -> laid together: 1796674435810 17.6 -> 7.4 in, 1796846156385 21.4 ->
    12.2, 1796506957481 7.3 -> 2.7, 1796332044737 9.5 -> 3.0, 1796247961444 15.5 -> 5.3. With the replay (not in the graph, 12.7) all moments
    7.2 / 22.6. THE MARK OF 6.10 (under 8.0 in the middle, 23.2 on one in twenty, better on every walk): MET. For the record the same
    with upright shapes in (g7b): 5.7, 8.3, 4.1, 3.4, 7.5; 6.9 / 21.2: better where the photos are few, worse where they are many.
  - HOW MUCH SAY THE SHAPES GET BESIDE THE PHOTOS (run g8, chosen by the ties held out by place and the halves): a wall's many patches count as ONE
    word a pair of spells (--votes 1; 12 before): ties held out 4.4 / 9.5 / 20.1 in, the halves 4.7 in apart: better than no shapes and
    than much of them on every line. THE SETTING TAKEN ("g8c": photo_ties --each 6 --own 3; walk_graph --bend 3 --wander 0.4 --turn 0.1
    --votes 1). THE TWIN (S12 51392004090): 4.7, 8.4, 2.9, 2.7 and 5.9 in in the middle (the maps: 17.6, 21.4, 7.3, 9.5, 15.5); one in twenty
    25, 22, 8, 7, 17. What is left the same for different walks at one place 3.1 in (-1.0 to 4.5): no bend the walks share is told any
    more. The five walks lay the twin on the map to 1.5 in (2.9 before).
  - THE MAPS MADE WITH IT (bench hc, hcd; S12 51392347672). Ground, one pass against the others: mended 1.6/3.6/7.4 -> 1.3/3.0/6.5 in, mended or
    dropped 1.5/3.3/6.7 -> 1.2/2.7/5.9; squares believed 2,468 -> 2,921, 2,473 -> 2,868. THE SECOND HALF OF 6.10's MARK: MET. The walks' walls on one
    another 0.6 -> 0.3-0.4 ft. Walls stand 4.7 -> 2.0 in off the twin's, ARCore's own planes 6.9 -> 3.5; the walks' own false solid
    0.42 -> 0.31 ft a foot of wall. By the square foot the finished map: 90% -> 89% of the inside of the twin's houses solid, 136 -> 130
    sq ft of solid in air the twin sees open (the walks' own walls 40 -> 21). It draws 880 sq ft more solid in all: a neighbour's house that now
    falls inside its frame, not a fault.
  - THE FIRST LOT, no twin (ten walks, run l1; two could not be used: no place on the map, no live points). 2,226 ties of 59,283 pairs. The
    map has the tied places 16.6 / 45.4 / 63.4 in apart: far worse than was known. With the setting above it refuses itself: those walks
    bend by FEET, and 3 in is too stiff. With the path left free (--bend 0 --wander 0.65 --turn 0.14): 6.5 / 13.2 / 26.9 in held out, the halves 6.7 in
    apart, the ground's passes 4.0/8.9/20.4 -> 1.6/4.1/15.9 in, and it says BELIEVE IT. SO THE STIFFNESS IS THE MAP'S TO CHOOSE, each by its
    own held-out ties (to be built in).

### 6.20 With the walks laid together the ground needs the lidar for one number only (S12 run gh2; bench hc)
HARD, the real rule (walk-ground.js poolPasses) run on the same passes, of what it believes and the twin can judge:
    each walk held on the lidar in 21 ft squares (today)   2,159 sq ft believed, 34% over 2 in off, 0.4% over 6 in
    each walk by one number                                 3,172, 17%, 0.3%   (the lidar on the same squares 20% and 4.0%)
    all the walks by one number                             3,205, 17%, 0.3%   (the lidar 20% and 3.9%)
THE WALKS' GROUND IS NOW THE BETTER WITNESS WHERE IT IS BELIEVED, for the first time: a little better at 2 in, ten times better at 6 in. The
squares had been bending right heights back to the lidar. poolPasses `held` ('squares' the default, 'walk', 'all'); on the bench by
TUNE_NEW=oneheight | allheight. NOT YET RIGHT: what is EASED into the lidar's ground beside believed squares (fuseGround carries the
difference 8 ft out) stands 3.0 in off on 80% where the lidar alone stands 2.5: a shorter easing is to be tried.

### 6.21 One move of the whole lot onto the lidar's roofs: built, and it stands down here (scan/tools/lot_on_lidar.py; S12 51403107754)
SUSPECTED, because the walks' walls stand from 1.5 ft outside to 2.5 ft inside the lidar's edges: that the whole stands to one side. The tool asks the
walls (each looks out along its facing for the roof's edge) for ONE turn and ONE shift. On made-up lots right to 1-3 in. On the second lot it
says no, rightly: two buildings near walls, one of them the house under trees whose lidar shape is ragged (6.13), the halves 10 in
apart, nothing gained. The placing is left as the walks' corners have it on the whole.

### 6.22 How far a walked square's correction carries; and plant seen from far (S12 ground gh3, gh4, gh5; make b3, score s5; 2026-12-23)
THE EASING. HARD: fuseGround gave a square no walk decided the lidar's ground plus the correction of the nearest believed one, whole for 2 ft and let
go over 6 ft more. Against the twin on the second lot (graph g8c, all the walks by one number; off on 80%, in, with none / half / all of the correction):
    in a gap among believed squares   2.2 / 2.0 / 2.4        next to one           3.7 / 2.8 / 3.5       1.5-2.5 ft off   3.9 / 3.1 / 3.6
    2.5-4 ft off                      3.3 / 3.1 / 4.3        4-6 ft off            2.4 / 2.9 / 3.9       6-9 ft off       2.1 / 3.0 / 4.7
So it is worth about half of itself for 4 ft and does harm past that, the same whichever way the walks are held. DECIDED: let go over 4 ft
from the first square, the gaps of up to 4 ft inside walked ground still filled whole (no pock in a lawn). walk-ground.js EASE { gap 2, hold 0, feather 4 },
the one home, so the shade and water maps take it at their next deploy; the old way is { gap: 0, hold: 2, feather: 6 }. The squares it still touches stand 2.9 in
off where the lidar alone stands 3.0 (the old way 3.0 where the lidar stands 2.5). A small thing: it stops the walks harming the ground beside them.
PLANT SEEN FROM FAR. 6.19's reading had the walks' plant past 49 ft right on 23% only. Tried (TUNE_NEW=plantfar=49, =33): no plant from a point
seen from farther than that. HARD: what the walks add to the lidar's is then false on 18% of what the twin saw (as is: 29%; corrected for what it can
see 26% against 46%); of the 3,189 cells dropped 29% (13 to 52) were truly there, but at 15-30 ft up 57% were. And THE LIGHT ON THE LAWN GETS WORSE:
nearer the twin's on 1.4% of the lawn in June and 9% in April, farther on 8% and 14% (the mark set beforehand was 5% nearer, on the whole). NOT TAKEN: off for the maps.
Why both can be true: a false branch and a true one a few feet beside it shade the lawn alike; taken away, both are gone. SPECULATION: what is wrong with
far plant is its distance, not its being there, so the cure is a better distance (the other walks' sights of the same crown), not a cut.

### 6.23 The laying-together attacked, mended, and built into the map's update (2026-12-23; S12 photos p4, l2; graph g9; tie tg9a-d; lay ly2, ly3)
THE ATTACK. Two checkers planted faults of their own making in made-up yards and walks: 1,300 pairs of like pickets and boards, moved bins, window
reflections, photos with a late pose, 31 sorts of trouble for the solve. What broke and was mended:
  - photo_ties: marks all far off said themselves sure to 3.5 in and stood 4 to 50 off; a thing MOVED between two walks, two like things side by
    side and reflections made ties that no single pair of photos can tell are wrong. Now a jury: ties of the same two walks near in time
    speak for or against each other; the two photos' own depths are asked; a part of a walk tied by one narrow thing alone is not tied by it.
  - walk_graph: the bend knob held a badly put walk back; shapes outvoted right photo ties where walks crowd; the held-out trials
    leaked a little of what they held out; "three ties and it is in its place" counted a walk's ties to itself. NOW EACH PART OF A WALK IS MOVED ONLY WHEN
    HELD-OUT TIES SHOW IT BETTER PLACED THAN TODAY; any other keeps today's placing and the log says why.
WHAT IS STILL NOT KNOWN TO IT: a lot where everything that can be matched was moved the same way; a bend every walk shares; the size of them all.
THE REAL LOTS AGAIN. Second lot: 1,049 ties kept of 1,182, against the twin 1.1 / 2.5 / 4.9 in apart (50 / 80 / 95%) and none over a foot (before the
mending 1,416 ties, 1.2 / 2.7 / 5.4 and 1%). The solve (g9a, the setting of 6.19): held-out ties 14.7 in apart today, 4.0 laid together; 89% of
the walking moved. The five walks against the twin 4.9, 8.4, 2.6, 2.6, 5.1 in, THE BEST YET (today's maps 17.6, 21.4, 7.3, 9.5, 15.5).
HOW STIFF THE PHONE'S PATH IS HELD is each map's to choose (6.19). lay-pick.mjs solves both ways and takes the one that would leave the WHOLE map's walks
nearest one another: held-out ties for the share of the walking it moves, today's distance for the rest. (By the ties alone the loose way won by
0.3 in while moving 34% of the walking for 89%.) On four settings of the second lot its order is the twin's: stiff 6.1 in, the others 6.6, 7.0, 11.2.
THE FIRST LOT REFUSED ITSELF (lay ly3), RIGHTLY ASKED AND WRONGLY ANSWERED. Asked part by part, only 23% of its walking could be shown better placed, though its
held-out ties went from 15.3 to 5.5 in: its walks are older, jump more, and several run far from any tie, where nothing but the phone's own path says where they
went, and that wanders. There today's map, 10 to 20 in out, is the better witness. So a moment far from any tie is held, LOOSELY (15 in an axis, one error to 15 m
walked, outvoted when far off), to where the map has it (walk_graph.py --today; on a made-up lot tied near the walks' beginning only: 22.9 in off past the
ties without it, 12.4 with it, today's own 24.6). THE FIRST LOT with it (graph l1j): 48% of the walking moved, held-out ties 15.0 -> 7.3 in, the halves 6.3 in apart, the
ground's passes 3.9 / 8.7 -> 1.6 / 3.8 in. THE SECOND, by the twin (tie tg10a-c): the stiff way 6.2 in (6.1 without), the loose 7.7 (11.2 without). In both ways of solving now.
HOW IT RUNS (scan/tools/lay-walks.sh, called by S4 between placing and moving; twin-onref.mjs --plan and --move): each walk's depth frames found
once and kept with the walk (lag.npz, mend-grids.tar); the photo ties; both solves; the pick. Then each walk moves by its onref.json with its mended
grids laid over the old, and the walks so laid share ONE height on the lidar (ground-fix.mjs --laid). Each night starts from the last believed placing, so
a map already good stays where it is and only what is new moves. ANYTHING THAT FAILS leaves every walk where the map had it.
THE WAY BACK has two halves: S4's input `lay: no` (or LAY in scan-after-walk.yml) for the maps, AND the scan-deploy task reference with
"<a walk of the map>:restore:nolaid" for the phone's reference, which puts back the one from before the first laying (refs/backup/before-laid-<map>.bin).
The ground's alone by `old: groundsquares`. `lay: fresh` lays the walks anew without starting from where an earlier update laid them.

THE BUILT STEP REVIEWED NIGHT AFTER NIGHT (2026-12-23 evening; three readers, each checked by a second who ran the faults on made-up walks and a store in a
folder). The solve itself stood; what broke was the keeping. ALL OF THIS WAS MENDED BEFORE THE STEP WAS LET NEAR THE HOURLY UPDATE:
  - surfaces.py (and three more) knew only walks placed "by the reference": a laid walk whose corners agree no better than 12 in LOST ALL ITS WALLS, 4,840 cells to none,
    at every update. The bench could not see it (its mover always wrote "the reference"). The first live run on the second lot (S4 51425115928) was made with that fault.
  - where a walk was laid was kept under a name every update writes over: one unread file, or one run with `lay: no`, and it was lost. Its own name now (onref-laid.json).
  - two groups laid on different nights could stand over two heights, feet apart, and be pooled as one ground. Each file now says which zero it is over (walk_graph.py
    `zero`), only walks over one are named together, and walk-ground.js holds a walk 8 in or more from the others' middle by itself.
  - the phone's reference: written over with no backup when the store would not answer; what only the old one saw walked off a few inches a night; a walk the owner
    asked to keep out went in; it was sent hours before the maps. All mended (reference-laid.mjs make / send), and a copy from before the first laying is kept for good.
  - a store that would not answer read as "there is none", for the reference, for the owner's erasures and for the marks of what was done. Now the update stops, red.
  - on the phone: a walk that ended where there was no signal could put itself alone in place of the reference every walk built (older than this work); a reference
    replaced while the page was open was not read again. Mended in app.js; twin.js refuses a late one from a walk already laid.
  - NOT MENDED, SAID: what the owner erased on a map by hand does not move with the walks (the update says so once, the first time). Heads and gutters do (6.27).
    A stretch near its corners loses the phone's size (refkeep.js placeOnShape; on made-up walks 6.7% short: 43 in off, 0.2 with it): it changes where every first-lot walk
    starts, so it waits for a bench run of that lot.

### 6.24 The phone's own reference made from the laid walks (S12 refs rfn, rfo; tie trfn, trfo; 2026-12-23)
What a phone fixes itself to while walking was built a walk at a time, each matched to the shape so far, and is bent by about 8 in (6.10). HARD, each walk of
the second lot left out in turn and matched by stretches, as the map's update does, to a reference of the other four, then held against the twin:
    the other four where the map has them    20.0, 20.1, 7.5, 9.6, 23.3 in; the bend all walks share there 12.7 in
    the other four laid on one another       11.9, 14.3, 6.5, 6.7, 16.1 in; 7.1 in
A third nearer, on every walk. So the reference is to be made again whenever the walks are laid (reference-laid.mjs make and send; LAY_REF in S4), and the maps a
phone is shown and the fix it gets are then in one frame. Squares only the old reference saw keep its points; the one replaced is a backup.

### 6.25 What becomes of a lidar cube the walk saw partly open, and four more numbers of the fusing (score s7k0, s7k5, s7kb, s9m, s9h, s9s, s9a; 2026-12-23): NOT YET TAKEN
Asked because 6.19's scorecard said the fusing makes cubes DENSER wrongly: of those the twin saw, 68 to 83% false. A lidar cube seen open in part keeps its whole
density, pressed into the rest of it. Five numbers in fuse.js can now be set on trial (`set=` in the score's words; as shipped, all at the old value). HARD, on the walks
laid together (map la; fold 3 left out; "right / false" are cubes the twin can judge; the light: a square of lawn off by, and the share of lawn 3 points or more off):

| the trial | right | false | June | April |
|---|---|---|---|---|
| as shipped | 4,672 | 1,181 | 1.6, 16.1% | 2.4, 26.6% |
| OPEN_KEEPS=0: the open part's density is gone, not pressed into the rest | 4,672 | 1,087 | 1.5, 15.4% | 2.3, 25.4% |
| OPEN_TAKES=0.5: a cube over half open is emptied | 4,647 | 1,102 | 1.6, 16.1% | 2.3, 26.3% |
| both | 4,647 | 1,064 | 1.5, 16.1% | 2.3, 25.5% |
| PLANT_MOVES=0: plant the walk saw does not pull a cube's density to it | 4,703 | 1,168 | 1.5, 15.8% | 2.4, 26.5% |
| OPEN_HIGH_TRIMS=0: only air empty in any season trims over 8 ft | 4,688 | 1,181 | 1.5, 16.0% | 2.4, 26.8% |
| SHIFT_MAX_M=0: whole trees are not slid | 4,689 | 1,183 | 1.6, 16.0% | 2.4, 26.6% |
| all five | 4,716 | 1,060 | 1.5, 15.1% | 2.2, 25.3% |

WHAT IT SAYS: every one of these rules moves the lidar's density about on the word of a part of a cube, and none earns its keep here; without all five the model
is right in more cubes and false in a tenth fewer. WHY IT IS NOT TAKEN YET: no margin was written before these runs, so by section 5 they are EXPLORATORY; the light
moves by one point of the lawn, under what section 5 calls worth shipping; and it is one lot in winter. WRITTEN NOW, BEFORE THE LOCK BOX IS OPENED: "all five"
is taken if on fold 3 it has 5% fewer false cubes or better, loses under 1% of the right ones, and neither June's nor April's light is farther off. fuse.js is the features
session's; it is told before any default changes.

### 6.26 The lens 2% longer, and no smoothed depth past 10 ft: neither is taken (make b5; score s8; graph g9a; 2026-12-23)
Two of 6.14's "likely, not yet a rule", tried on the product with the walks laid together (TUNE_NEW=lens=1.02, fill=3; scan/tools/tune_new.py):
  - THE LENS: 0.2% of the lawn's light moves; the ground 3,187 sq ft believed for 3,198, as far off the twin; walls the same. Nothing gained, nothing lost. The phone's
    own length stays: the photos' matching uses 1.02 (photo_ties.py `longer`), where it was measured.
  - THE FILL cut at 10 ft: 259 sq ft less solid, false cells 1,227 for 1,181, the light nearer on 1.1% of the lawn in June and farther on 2.1%. What the smoothed
    depth fills is often wrong, and what it leaves empty is wrong oftener. The fill stays to 12 ft.
  - AND A WALL THINNED ACROSS ITS RUN (6.17), tried again on laid walks (map lt of score s6): the wall in air the twin saw 45 sq ft for 47. Not worth a rule. Off.

### 6.27 Where a pinned thing lands (M9): 30 in off while walking; put right by the map's update (S12 pins pn1, refs rpn; 2026-12-23)
A sprinkler head or a gutter's end goes on the map at the walk's end by the phone's own fix (the whole walk matched to the earlier walks' reference by one turn
and one shift, else its corners). The walks keep what that fix was, so it can be held against where the photos lay the same walk (graph g9a, 3 to 8 in off the
twin), for a thing at the phone's feet every 2 m walked. HARD, five walks of the second lot, inches on 50 / 80 / 95% of the walking:

| placed by | off |
|---|---|
| the phone, as it was those days | 30 / 45 / 64 (by walk 31, 12, 36, 43 and, by corners alone, 23); the two things really pinned 48 |
| the phone's fix of that very moment, not the walk's last | 27 / 45 / 65 |
| THE SAME WAY OF FIXING, with a reference of the OTHER four walks laid on one another | 10.5 / 27 / 49 (by walk 30, 13, 6, 7, 7) |
| ... a stretch at a time (as the map's update does) | 12 / 25 / 40 |

So most of it was the reference's: bent (6.10), and standing elsewhere on the map from one week to the next. Nothing in the page's fixing needs to change; the straighter reference
(6.24) is worth 20 in to it. What is left is the walk's own bend (the first two walks), which one turn and one shift cannot follow.
AND THE UPDATE CAN PUT A PIN RIGHT AFTERWARDS: the walk kept where each pin was in its own session, so once it is laid the pin goes where the walk really was
(scan/tools/things-laid.mjs, last in S4 on the walks laid.txt names; lib/things.js resight). The phone's own place stays beside each sighting ("own"), a laid
sighting outranks every other, and two of a kind within 20 in that no one walk pinned both of are one thing kept twice, and joined. The way back:
`things-laid.mjs back <walk>`, run by the reference task's ":restore:nolaid". The water map is told in the words it knows (laid -> "three corners").
NOT MEASURED: how well a hand aims the crosshair (the page's own check pins say 1 to 4 in on a corner), which this cannot better.

### 6.28 Two faults mended: walls as tall as the tallest thing near them, and a walk's stretches looked for without the phone's size (2026-12-23)
WALLS TOO TALL. SEEN in 6.25's light table: the walks' walls and decks moved the April light on 9.8% of the lawn by 3 points or more, 1.2% nearer the twin's and 4.1% farther,
though 87% of their cells were right. WHY (score s11, which now says it): of the 260 cells of wall in air the twin saw empty, 108 stood over everything it saw in that square and
44 more by nothing at all, the walks' top there 25 ft in the middle where the twin's highest sight was 16. surfaces.py fills a building's never-seen inside, and gave each
filled square the height of the TALLEST solid square within 8 ft: a gable, or a crown the lidar took for roof. Now the middle of the nine nearest (fill_top). HARD, on
the same walks (make b8, score s12), cubes right / false, too tall, April's light against the map as it was: the tallest near 4,672 / 1,181, 108; the nearest one 4,565 / 1,031, 7;
THE MIDDLE OF NINE 4,586 / 1,045, 13, and 3.8% of the lawn nearer the twin's light in April, 1.0% farther; June 0.6% and 0.1%. The walls now help the light instead of
spoiling it. The way back: `old: filltop`. What it costs: 86 right cubes, walls that are truly tall beside something low.
STRETCHES WITHOUT THEIR SIZE (refkeep.js placeOnShape; found by the review, 6.23). The shift from a walk's corners was worked out with the phone's size, and the size
then dropped, so a phone 6.7% short was looked for 1 m off at 50 ft. Mended (`sized`, true). HARD, places seen on two walks by the photos (tie_plans.py), 80% apart within and the
share over 2 ft apart, before -> after: the first lot's eight walks (plans pl2) 36 -> 29 in and 52 -> 30%; 21 -> 23, 13 -> 16; 30 -> 24, 24 -> 19; 32 -> 30, 33 -> 32; 18 -> 19, 10 -> 9;
22 -> 19, 19 -> 12; 63 -> 52, 80 -> 79; 33 -> 23, 28 -> 18. The second lot, whose phone's size is near the map's (pl3): the same within half an inch on 80%, 1 to 3 in worse in the middle
on three walks and 1 better on one. Taken: it is what the code says it does, and what goes wrong without it is what the laying cannot mend.

### 6.29 OPEN SKY SEEN PAST THE TREES SHAVES WHAT STANDS IN EMPTY AIR (the owner's idea; scan/tools/sky_open.py; S12 sky sk1, sk2; score s13, s14; 2026-12-23)
THE OWNER, 2026-12-23: "draw rays (with some arbitrary cross-sectional area... like 3-6 inch diameter per ray or something like that) that find space that's definitely open. And
use that to determine where trees definitely aren't... That way we can use the unreliable distant depth points of trees to make rough shapes, then shave them down with the
rays which should theoretically work on great distances (especially if blue sky is visible in the background, which works to infinity)... working purely on sightlines rather than
relying on the imprecise and low resolution labels." And of bare trees (2026-11-24): "it's going to need to think about seeing large enough sections of sky."
WHY IT FAILED IN NOVEMBER (docs/SCAN-PLAN.md 64, 70): first the cameras were read inside out; then the sky was a label grid a foot wide at 60 ft, on walks feet out of line.
HOW IT IS DONE NOW: a label says only which COLOUR is sky in a photo; the photo's own pixels say where the sky ends. A spot of the lot is open when a clean hole of sky at least so wide stands
round it in a photo, less what the camera may be out by. On made-up bare trees with twigs a quarter inch thick: a 6 in hole calls 0.1% of the limbs open and finds 90% of the empty air;
with the cameras a degree out 2%, with broken cloud 1.4%.
HARD, the second lot's five walks (sk1), against the twin where it is sure, a hole of 6 in seen from ONE place: 36% of the cells where something stands were called open. WHY: a few photos had taken something
else for sky (one place wrong, two places 5%, three 0.5%). So each photo is asked of the walks' own near points (seen from under 16 ft, so where they say they are): 22 of 657 photos had over
2% of them standing in their "clean sky" and are left out, and sky under the horizon is no sky. THEN (sk2), something stands / empty air found:

| hole (radius) and places | all | 15-30 ft up | 30-60 ft up |
|---|---|---|---|
| 6 in, one | 6.2% / 55% | 14% / 45% | 8% / 77% |
| 12 in, one | 3.6% / 50% | 8% / 34% | 6% / 72% |
| 6 in, two | 1.0% / 44% | 1.4% / 27% | 4.8% / 66% |
| 24 in, two | 0.2% / 32% | 0.0% / 9% | 1.9% / 52% |
| 6 in, three | 0.5% / 38% | 0.6% / 19% | 3.0% / 59% |

(The twin's own "something stands" at 30-60 ft is thin, 794 cells, and may itself be off.) Under 15 ft up it says next to nothing: something always stands behind.
ON THE MAP (score s13; the walks laid together, walls of 6.28), shaved by a 6 in hole from two places: 9,272 cubes emptied and 8,668 thinned, the lidar's crowns and the walks' plants alike; of the emptied ones the
twin can judge, 121 rightly and 10 wrongly. The whole model: right 4,586 -> 4,574, FALSE 1,045 -> 866. The best single thing yet.
THE RULE WILL BE CHOSEN, of the four in score s14 (6 in from two places; 12 in from one; 4 in from three; 12 in from two), BY THIS, written before that run is read: the most false cubes gone with
under 1% of the right ones lost, and the lawn's light nearer the twin's on more of it than farther, in June and in April.
READ (s14): NONE OF THE FOUR PASSES, by June. False cubes 1,045 -> 866 / 796 / 923 / 902, right ones 4,586 -> 4,574 / 4,486 / 4,584 / 4,579 (the second loses 2%: one place is not enough). The light on the lawn moves by 3
points or more on half of it (June 34% of open sky -> 39 to 41%, April 10 47% -> 49 to 50%): this is no small thing, and most of it lies where the twin cannot judge. April 10: nearer the twin's on 6.0 / 10.7 / 3.4 / 4.0%
of the lawn, farther on 3.4 / 9.4 / 2.1 / 2.3. June: nearer on 3.0 / 3.1 / 2.7 / 2.1, FARTHER on 6.6 / 10.3 / 4.5 / 4.5. WHY JUNE IS THE WORSE, two reasons looked for: a gap that shows clean sky between bare twigs in
December is full of leaves in June, so the crown in leaf wants a wider hole; and cells only partly open were thinned, of which 19 to 72% wrongly. SO (written before s15 is read) four more, whole cells only, the crown in leaf by
a wider hole, and each photo allowed what the solve says its walk may be off by: 6 in bare and 12 in leaf from two places; 4 and 12 from three; 12 and 18 from two; 18 and 24 from one. The same rule chooses.
READ (s15): one of the four passes, narrowly: 4 in bare and 12 in leaf from three places, whole cells: right 4,586 -> 4,585, false 1,045 -> 1,002; the lawn's light nearer the twin's on 1.1% and farther on 1.0% in June, 1.6 and 1.3 on
April 10. The bolder ones still move June the wrong way on more of the lawn than the right one.
THE PHOTOS CLEANED ONCE MORE (sk5): a connected PIECE of a photo's sky that 6 or more of the walks' near points stand in goes by itself (91 pieces of the 635 photos left), so a bright wall beside a true sky no
longer spoils it. Something stands / empty air found, against the twin: 6 in from one place 2.3% / 48% (sk2: 6.2% / 55%), 12 in from one 1.0% / 43%, 6 in from two 0.3% / 39% (1.0% / 44%), 6 in from three 0.2% / 33%; at 15-30 ft up 6 in
from two places 0.1% / 19%, at 30-60 ft 2.9% / 60%. TO BE SCORED BY THE SAME RULE, written before s16 is read: 6 and 12 in from two places; 12 and 18 from one; 4 and 12 from three; 4 and 8 from two; whole cells all.
READ (s16), right / false cubes against 4,586 / 1,045 not shaved; where the twin can judge the emptied; the lawn's light nearer / farther in June, on April 10:
  6 and 12 in from two places   4,585 / 960    84 right 1 wrong    1.4 / 1.7%   2.4 / 1.9%
  12 and 18 from one            4,566 / 950    94 / 20             1.5 / 1.7    3.1 / 2.1
  4 and 12 from three           4,585 / 1,016  28 / 1              1.0 / 0.8    1.5 / 0.8
  4 and 8 from two              4,585 / 953    91 / 1              1.3 / 2.0    2.4 / 2.0
BY THE RULE: 4 IN BARE AND 12 IN IN LEAF, FROM THREE PLACES, the only one that passes, and it has passed both times it was asked. The first and the last empty two and a half times as much and are wrong as seldom; June holds
them back by 0.3 to 0.7% of the lawn. WHY JUNE STILL: the map lacks a third of the cells the twin saw something in, and its false crowns were making up some of that shade; taken away alone, the lawn comes out too light. To be asked
again when the twin's own frames have told it of the high air (scan/tools/tune_sky_modal.py), for now it can judge 1% of what is emptied.
THE SECOND HALF OF THE OWNER'S IDEA, more of the rough far points and then the shaving: TRIED, AND NOT TAKEN AS IT STANDS (make b11; score s17). The photos' own tree depth used to 39 and 82 ft (13 ft as it stands): right / false
4,756 / 1,176 and 5,091 / 1,605; shaved (6 in from two) 4,755 / 1,091 and 5,084 / 1,470, beside 4,585 / 960 with the near points alone. So of what the far points add half is wrong, and the sky takes away only a quarter of the
wrong half: what stands wrongly in FRONT OF ANOTHER TREE is never seen against the sky. The light is farther off with them (April 10: off by 2.6 and 3.2 points of light a cell, 2.3 without). (Far points two walks agree on: next.)
THROUGH THE UPDATE'S OWN STEPS (make b14, maps k1; score s19): the walks' plants cut by plants-pool.mjs, the lidar's crowns by the record's own squares (2 ft by 3.3 ft, 11 KB in the map's record). It does what the scorecard's
shortcut did, a little less of it: right 4,586 as before, false 1,045 -> 1,035; 2,011 cubes emptied, nine in ten of them over 30 ft up; the lawn's light nearer the twin's on 0.4% and farther on 0.1% in June, 1.3 and 0.5 on April 10.
FAR POINTS TWO WALKS AGREE ON (make b13, b14; maps f12, f25, f12s; plants-pool.mjs --far, bench only): the walks' plants read once more with the photos' depth to 39 or 82 ft, a run kept only where two walks have plant there or a foot
beside it. HARD: to 39 ft 102 cubes more are right and 66 more wrong (56 with the shaving), so 39% of what it adds is wrong against 48% without the agreeing; to 82 ft 315 and 217. The light: to 39 ft nearer on 1.1% and farther on
1.8% on April 10, 1.3 and 0.5 in June; to 82 ft 1.6 and 9.5. DECISION: not taken. Two walks agree on wrong places too often: both look along the same open lanes, and a far point lies along its line of sight wherever it is wrong.
FROM THE FEATURES SESSION (2026-12-23), of the building footprints suggested to it: it held a looser tree-building split (SOLID_TREE_SPLIT 0.35) against Overture's outlines and first reported that most of what it adds is doubtful, then WITHDREW that the same
evening: the owner, as that session quotes them, of the outlines: "were close sometimes, but could be wildly off other times... And have a tendency to miss outbuildings". The owner is to judge the 33 largest patches by eye on a page of that session's. Until then nothing is concluded and structures.js is as it was.

THE TWIN'S OWN FRAMES ASKED THE SAME QUESTION, so that the high air can be judged (scan/tools/tune_sky_modal.py, built, then attacked by a second reader with a yard and a ray caster of its own; S12 skyframes sf1, skycells sh1; under $0.25 of Modal).
Nothing of the AR's is in it. A frame's sky is believed only where the video's own matched points do not stand: 776 frames of 2,203 looked at; in what is kept 41 points stand where 111,000 would were it like the rest of the pictures. HARD, THE PROOF THAT COUNTS,
one capture's sky against the OTHER capture's sure points (another day, no frame shared): of 9,700 points 8 ft up and more, 2 called open (0.00 to 0.16% by height), where 10% of any air at 30-60 ft is called open and 31% over 60 ft. It gives a word of
330,000 cubes that had none: 2,000 at 15-30 ft, 29,000 at 30-60 ft, 298,000 over 60 ft; nothing under 15 ft. It can say EMPTY and never "something stands".
(A fault met on the way: numpy 2.2.6's own matrix sums come out wrong, silently, when several of Python's threads ask for large ones at once: 8 of 200 at one depth picture's size. The tool sets OPENBLAS_NUM_THREADS=1 and tests itself. The earlier
twin tools were read for it: what they do in threads is their own compiled loops, no such sums; the map's update has none.)
THE RULE FOR CHOOSING WITH IT, written before score s20 is read: of the same four, the one that takes most false cubes away, provided that of the emptied cubes the twin can judge under 2% are wrong and that under 1% of the right ones are lost. THE LIGHT DOES NOT
CHOOSE THIS TIME: this judge's word is one-sided, so a "twin's light" made with it is too bright by whatever the map lacks up there; it is told beside, from the evidence without it (s16).
READ (s20, the judge with the twin's own frames in it), the whole model right 4,586, false 1,121 not shaved; of what each empties, what the twin can judge:
  4 and 12 in from three places   false 1,065 (-56)    54 rightly, 2 wrongly      3,294 cubes emptied
  6 and 12 in from two            992 (-129)           127 and 2 (1.6%)           7,055
  4 and 8 in from two             985 (-136)           134 and 2 (1.5%)           7,754
  12 and 18 in from one           974 (-147)           145 and 21 (13%)           14,380
Over 30 ft up false falls from 41% of what is seen there to 35%; right ones lost, 1 (20 for the last). THE LIGHT, beside: June nearer on 0.9 / 1.3 / 1.3 / 1.4% of the lawn and farther on 0.7 / 1.6 / 1.9 / 1.6; April 10 1.7 / 2.6 / 2.6 / 3.3 and 0.7 / 1.8 / 1.8 / 2.0.
Even this judge has a word of 2% of what is emptied: most of it stands far off, where the video never walked near.
DECISION: 6 IN BARE AND 12 IN IN LEAF, FROM TWO PLACES. The last is out by the rule. The rule's own winner is 4 and 8 in, by 7 cubes in 136, which is no difference; between the two the wider hole in leaf is taken, for a reason the score cannot
see: every picture there is, the walks' and the video's, was taken in December, and a leaf reaches 6 to 8 in from its twig. June's light is not made better by it as far as the twin can tell ("cannot say which is nearer"); what is emptied is empty all the same, and what
hides it there is that the map lacks a third of the plants the twin saw. sky_open.py KNOBS; way back `old: sky`, or S4's input `sky: no`.

### 6.30 A laid walk's parts that nothing ties to the others: their ground's height by themselves (S12 make b15, first lot; 2026-12-23)

LOOKED FOR because one number of the first lot's laid ground had got worse while all the others got better: a single pass against the middle of the others, on 95%, 10.6 in as the maps are, 23.2 in laid.
HARD, THE CAUSE: walk 1795898565063's second part (9 minutes) crosses almost nothing the other walks saw. The graph leaves such a part where it was, and gives it the height of the part beside it carried over the jump of the phone's tracking; the
phone's own height is about 6 ft out there (69 in on four in five of its passes). Until the laying each walk was held on the lidar in squares, which hid it; laid walks share ONE height, so it showed. A second walk had 148 such passes.
MENDED: the graph marks what it could not tie (sd: null), the mover writes the mark beside the pictures and the near looks (twin-onref.mjs nearestOf `loose`), surfaces.py beside each pass, and ground-fix.mjs holds those passes by themselves, as an unlaid
walk is held (splitLoose). A part laid on an earlier night keeps the sureness it had then (walk_graph.py as_today). Way back: `old: groundparts`.
| the first lot | as the maps were | laid, before this | laid, with it |
|---|---|---|---|
| squares believed | 732 | 968 | 1,038 |
| one pass against the others, 50 / 80 / 95% in | 2.2 / 5.4 / 10.6 | 2.0 / 5.3 / 23.2 | 1.9 / 4.5 / 10.4 |
| the walks against themselves | 1.2 / 1.9 / 3.5 | 1.0 / 2.2 / 4.8 | 1.0 / 2.2 / 4.0 |
The log now tells every walk against the others, so that such a part is seen at once ("EACH WALK AGAINST THE OTHER WALKS"). The second lot has almost none of it (nearly all its walking is tied).
THE 3D VIEW of every walk together drew the same step, and draws it no more (surfaces.py loose_apart; make b17): that walk's ground against the others' 39 in on four in five of its squares, now 12; the next worst 32, now 14. The untied part itself wanders
4 ft against the others within its nine minutes, so it speaks only for ground nobody else stood on. The same way back.

### 6.31 Live: the second lot's maps made from the laid walks; and an update in half an hour (S4 51425115928, 51458997716; S12 packs pk2, pk3; 2026-12-23)

THE SECOND LOT IS LIVE WITH ITS WALKS LAID TOGETHER since 6:35 pm Eastern (S4 51458997716; the afternoon's run was made with the faults of 6.23 and is written over). HARD: all five walks laid, 89% of the walking moved; places two walks share, seen by no solve,
15.3 / 26.7 / 35.5 in apart before, 3.9 / 8.9 / 20.2 after; the ground believed on 3,183 squares, a pass off by 1.2 / 2.9 / 6.7 in, the walks against themselves 0.8 / 1.5 / 2.7; the walls of walk 1796247961444 back in; one pinned thing moved 48 in to where the
walk really was; the phone's reference made from the laid walks (the one before kept for good). The owner has erased nothing on that map.
THE FIRST LOT IS LIVE SO TOO since 7:33 pm Eastern (S4 51468084513). HARD: 5 of its 8 walks that lie on the reference laid (two of the ten do not, one has no points), 48% of the walking moved; places two walks share, seen by no solve, 14.7 in apart before and 6.8 after; the ground
believed on 1,050 squares (732 before), a pass off by 1.9 / 4.5 / 10.6 in; the phone's reference made again from the laid ones. What the owner erased there by hand (1,584 plant squares, 2,019 ground) stays where it was drawn while the walks under it moved by a foot or so: to be told to them once.
DECISION: BOTH ARE ON FOR GOOD from here (scan-after-walk.yml LAY, LAY_REF, SKY_ON default yes): every new walk's update lays the map's walks together and shaves by the open sky. The way back: the inputs `lay: no`, `sky: no`, or those three defaults.
HOW LONG AN UPDATE TAKES: 2 h 37 -> 34 min. 2 h 20 of it was asking the store for 17,000 small parts one at a time. Each walk's parts are now kept in the bucket as one file too (twin-r2.mjs `pack`; checked against the list of parts, and made again when it
differs), read through the store's own fast door (S3), else as before. Both lots' walks are packed.

### 6.32 Never clear from anywhere: the sightlines used to say where something DOES stand (S12 hull hu1; 2026-12-23)

6.29 takes away what stands in open air. The model still lacks a third of the plant cells the twin saw. Can the same photos say where a branch IS: a spot many of them look at, and none sees clear sky at?
HARD (tune_hull.py; the sky run sk5, the evidence of s20 with the twin's own frames in it, fold 3 left out). Half-metre cells in pictures from 24 places or more, every piece of the cell without a clean hole of 2 in from any place: of the cells something stands in / of the empty ones:
    8-15 ft up 86 / 71% (1.2 times likelier)    15-30 ft 63 / 24% (2.7)    30-60 ft 76 / 9% (8.9)    over 60 ft 49 / 2% (22; 35 cells only)
So over 30 ft a cell's being never clear is worth nine times, at 15-30 ft under three, and lower nothing: there something always stands behind. Not enough to draw a crown from by itself (few cells of all that air hold anything, so most of what is never clear is still empty).
BUT ENOUGH TO SIFT THE ROUGH FAR POINTS, which are half wrong (6.29): of the wrong ones at 30-60 ft nine in ten should go, of the right ones a quarter. TRIED NEXT (make b20): the photos' tree depth taken to 39 and 82 ft, one walk's word enough, and only what of it stands
in cubes never clear (sky_open.py layer `never`: 12 places or more, no hole of 2 in); beside the same where two walks agree. WRITTEN BEFORE THE SCORE IS READ: taken if of the cubes it adds at least three are right for each wrong one, and the lawn's light, by the evidence without
the sky's word, is nearer on more of the lawn than it is farther on, in June and on April 10 both.
READ (make b20; scores s21 without the sky's word, s22 with it; against maps k2, today's rule): cubes added right / wrong by the evidence without the sky's word, and of the wrong how many stand under 15 ft:
    to 39 ft, one walk's word 63 / 65 (54 under 15 ft)     to 82 ft, one walk's 283 / 225 (160)     to 82 ft, two walks agreeing 164 / 95 (78)
None passes. BUT the table above had said where the sky's word is worth nothing, and that is where the wrong ones are: 8-15 ft up 69 of 110 are wrong with two walks agreeing, 15-30 ft 11 of 99, over 30 ft 6 of 37 (one walk's word: 144 of 200, 48 of 214, 17 of 76).
SO ONCE MORE, WITH NOTHING UNDER 15 FT (sky_open.py `neverlow`; make b22), the same rule as written above choosing. By this reading it would be 119 right for 17 wrong with two walks agreeing, 225 for 65 on one's word; the floor was chosen after seeing it, for a reason
given before it, so the fold kept aside is to be asked too before it goes live.
READ (make b22, score s24, against k2; nothing under 15 ft): cubes added right / wrong by the evidence without the sky's word; the lawn's light nearer / farther in June, on April 10:
    to 82 ft, one walk's word      214 / 61     1.3 / 1.7%    2.1 / 11.3%      out by the light
    to 82 ft, two walks agreeing   109 / 15     0.2 / 0.0     0.5 / 0.3        PASSES: seven right for each wrong
    to 39 ft, two walks agreeing    22 / 5      0.0 / 0.0     0.1 / 0.0        passes, and does next to nothing
The whole model right 4,745, false 994 (k2: right 4,587, false about 980; 1,016 with the sky's word in the evidence, s26). It waits for 6.35's trial, which sifts what the maps already draw from far as well, and then for the fold kept aside.

### 6.33 The walls asked again, now the walks lie together (S12 shapes sh4, sh5, sh6; make b21; score s23; clean c2, tie tg9a, evidence s19; 2026-12-23)

The question 6.16 left: is the bulge the walks disagreeing? HARD, the same 214 ft of 20 faces, by the same evidence (stricter on empty air than 6.16's, so its numbers are not to be set beside these):
  - THE WALKS' OWN WALLS bulge 0.26 ft for each foot of wall with the walks laid together, 0.34 before, and more of the wall is found (65%, 62%). Of what is left most is the cells' own scatter (0.20 of the 0.26).
  - THE MAP AS MADE hardly moves: 0.87 ft (0.55 to 1.25) for 0.82 (0.54 to 1.17); wall found 94%; inside the twin's walls 89% is solid (the lidar alone 74%). Half of its bulge lies past the lidar's roof, and the drawing ends a foot too far out in the middle: that is the
    lidar's shapes and what is filled between, not the walks' cells.
  - A WALL THINNED ACROSS ITS OWN RUN (6.17, thinwall=0.55): on the finished map 0.87 -> 0.82 ft, wall found the same, 214 cubes of the fused model changed, 16 of the 17 the twin can judge for the better, the light not at all. On the walks' own walls alone it loses some (65% found, chosen in one fold of three).
DECISION: thinning stays off. It gains nothing the maps would notice where the lidar has the building, and where only the walks have it (what CLAUDE.md asks the walks to add) it would lose wall. TRIED TOO: the lidar's shapes drawn half a foot and a foot inside the line their walls make (TUNE_NEW=wallin; make b27; shapes sh8, sh9): false solid 0.87 -> 0.81 -> 0.67 ft a foot of wall, but solid inside the twin's own walls 89 -> 85 -> 83% and the wall found 94 -> 93 -> 85%, and the drawing still ends a foot out in the middle. It takes from the right places as
from the wrong ones: off. The bulge is some walls by themselves (sh4: "NEITHER, but some walls by themselves"), not a line drawn too far out everywhere.

### 6.34 The features session's gate on the tree-building split, against the twin's walls (S12 lidar l3, l4, l5; 2026-12-23)
Their rule, fitted to the owner's 33 answers on 11 other lots: keep SOLID_TREE_SPLIT 0.25, but a solid patch split 0.25-0.35 stays a building when a column of it touches a building as step 3 leaves them, a roof found under a crown (why 10) counting, the patch's own too. This lot had no part in making it. Of 4,166 sq ft inside
two buildings' walls the shipped rule misses 1,109. HARD: THE GATE AS THEY WROTE IT FINDS 893 of them, loses 11, and calls 1,410 sq ft more building where the twin knows nothing; plain 0.35 finds 915 and calls 4,176 unknown ones. At 2 and 3 columns the same, at 5 the same found and 2,056 unknown.
(First run from my reading of it, without the why-10 columns, it changed nothing here at under 5 columns; l3 and l4 are that. The mistake was mine and is said to them.) One house under trees, but a fair test: the first setting that serves both their lots and this one. It is their rule and the owner's to ship.

### 6.35 The walks' plant by how far away the phone was, now the walks lie together; and the far part of it sifted by the sky (S12 shapes sh7; clean c2, tie tg9a, evidence s19, maps k2; 2026-12-23)

HARD (scan/tools/tune_shapes.py, each walk by itself, the lock box out; "right" is of what the twin can judge, made up for how often it can say either thing):
    seen from   0-6.5 ft 93%   6.5-13 ft 90%   13-20 ft 84%   20-26 ft 88%   26-33 ft 79%   33-49 ft 53%   over 49 ft 28%      (the last is 55% of all the plant the walks draw, the one before it 23%)
    and over 30 ft up in the air   61% (seen from 26-33 ft)   33% (33-49 ft)   13% (over 49 ft); at 15-30 ft up 86% / 62% / 58%
    by how many walks saw it: one 30%, two 67%, three 65%, four or more 76%
THE DEPTH OR THE PLACING? The same points right where the map has them / where their own photos put them: within 13 ft 96 / 99%, 13-26 ft 85 / 95%, farther 67 / 71%. So past 26 ft it is the phone's depth, not where the walk stands.
A plain cut at 33 ft would take away 83% of what is false and HALF of what is right, and 6.22 found the light worse for such a cut. The sky can sift instead (6.32).
TRUNKS (trunks.py, landmarks only, no map reads them): the twin knows 8 by two passes; one walk finds 10% of them, any of the five 4 of the 8; 18 more found where it has none (7 of them at a wall or deck). Not good enough to place trees by.
TRIED NEXT (make b23): the walks' plant seen from within 33 ft as ever, and what was seen from farther only where no photo ever sees clear sky, 15 ft up and higher; the same with 49 ft; and with the photos' own depth to 82 ft in the far part, on one walk's word and on two's.
WRITTEN BEFORE THE SCORE IS READ: taken if false cubes fall by 10% or more against maps k2 with under 1% of the right ones lost, and the lawn's light (the evidence without the sky's word) is nearer on more of the lawn than it is farther on, in June and on April 10 both. If several pass, the one with the fewest false.
READ (make b23; score s25 without the sky's word, s26 with it: the false of both), against k2, right 4,587, false about 980 / 1,016:
| the walks' plant | right | false | found | light nearer / farther, June | April 10 |
|---|---|---|---|---|---|
| to 33 ft, and past it one walk's word where never clear (s33) | 4,464 (-2.7%) | 861 / 889 | 64% | 1.2 / 1.1% | 4.0 / 3.3% |
| to 49 ft, the same (s49) | 4,521 (-1.4%) | 899 / 927 | 65% | 0.5 / 0.8 | 2.6 / 2.4 |
| s33 with the photos' own depth to 82 ft in the far part (s33f) | 4,747 (+3.5%) | 923 / 951 | 68% | 1.4 / 1.6 | 1.9 / 7.2 |
| s33f where two walks agree (s33a) | 4,532 (-1.2%) | 780 / 808 | 65% | 1.7 / 6.7 | 7.8 / 11.2 |
NONE PASSES the rule written above. The last takes a fifth of what is false away and loses a hair over the hundredth allowed; the third is better in both counts, more right and fewer false, and its light is farther off on April 10. WHAT STANDS IN THE WAY is the light, and the light is judged here through the 1% of cells
the twin can speak of. So before any of these is taken the light is to be judged directly, by how much sky comes through the bare trees in the video's frames along the same sightlines as the model's (scan/tools/tune_gap.py, being built): h25a (6.32), s33f and s33a wait for it.

### 6.36 One walk alone against five (M8), and a wood slid by one walk's few branches (S12 make b24; scores s27, s28; clean c2, tie tg9a; 2026-12-23)

WHAT A NEW USER GETS: the second lot's maps made from each of its five walks alone, each where the photos have it (graph g9a), by the update's own steps of today. HARD, against the twin (of 6,991 half-metre cells it saw something in; the lock box out):
| the walk | found | right | false | ground believed, squares | lawn's light nearer / farther than the lidar alone, June | April 10 |
|---|---|---|---|---|---|---|
| the lidar alone | 35% | 2,461 | 726 (23%) | - | - | - |
| 1796674435810 | 55% | 3,836 | 956 (20%) | 941 | 1.3 / 0.5% | 7.7 / 1.4% |
| 1796846156385 | 61% | 4,264 | 994 (19%) | 436 | 7.0 / 1.6 | 24.3 / 2.4 |
| 1796506957481 | 51% | 3,536 | 799 (18%) | 1,365 | 1.7 / 0.0 | 4.9 / 0.3 |
| 1796332044737 | 49% | 3,440 | 841 (20%) | 988 | 9.8 / 1.0 | 16.9 / 1.7 |
| 1796247961444 | 57% | 4,012 | 974 (20%) | 194 | 6.9 / 3.8 | 17.1 / 1.6 |
| all five (k2) | 66% | 4,587 | 980 (18%) | 3,107 | 15.9 / 1.9 | 35.5 / 4.6 |
So one walk is worth most of the way: half to two thirds of what stands is found where the lidar alone has a third, no more of it false. What more walks buy is the ground (two passes on a square) and the light. (Each stands here where five walks' photos put it; a first walk by itself has its corners only.)
A FAULT FOUND ON THE WAY. As first scored, walk 1796506957481 alone changed 119,000 cubes where the others change 5,000, and moved the light the wrong way on 5.9% of the lawn. CAUSE: the fusing slides a whole lidar "tree" by up to 6.6 ft to where a walk saw plant, on the word of 12 half-metre cubes; and a "tree" there is
every crown that touches another, so in a wood it is the wood. MENDED: the walk must have seen plant in a tenth of the tree's cubes where it is put (public/shade/fuse.js SHIFT_SHARE; fusing 8; way back: 0). That map: right 3,227 -> 3,536, June farther 5.9% -> 0.0%. The other four and the five together: the same to the last cube.
WHAT IS STILL MOVED: two to five lidar columns at a time, nearly the whole of the way allowed. Of six such the twin could judge three: two AGAINST, one nearer on its one side seen. Like 6.25's trial, this says the slide does not earn its keep; it stays until the lock box is opened on the five together.

### 6.37 Plant by the yard labeller's word too (on trial; S12 make b28)
The maps draw plant only from what the PHONE calls "tree" (cast_plants.py, and the walk's own points), and lack a third of the plant cells the twin saw. The yard labeller's answer lies beside every picture and knows shrub and evergreen. TRIED: the photos' own depth within 13 ft also where it says tree, evergreen or shrub (castyard=1), and low plants too (2).
WRITTEN BEFORE THE SCORE IS READ: taken (the first that passes, 1 before 2) if of the cubes it adds three are right for each wrong one or better, and the lawn's light is not farther on more of the lawn than it is nearer, in June and on April 10 both.
READ (score s29, against k2): with trees, evergreens and shrubs 19 cubes added rightly and 21 wrongly, with low plants too 19 and 22; the light the same to a quarter of a point. NOT TAKEN: off. HARD, and worth more than the setting: the labeller's word adds only 5 to 17% to the phone's own raw tree cells within 13 ft (low plants more, but those land where plant was already drawn),
and the share of the twin's plant found does not move (66%). So the missing third is not a matter of names: it is plant the walks did not come near, or saw no depth on.

### 6.38 The light judged directly: how much sky comes through the bare trees, in the video's frames and in the made maps (scan/tools/tune_gap.py; 2026-12-24)

WHY. The scorecard judges light by single cells and the twin can speak for about one in a hundred of them; 6.32's and 6.35's far plant hung on that. A picture that looks up through bare trees measures the light itself: the share of sky along a line of sight. So the share of sky in the twin's own frames, block by block of about a degree, is set beside what the made map
passes along the same lines. Built by one agent, attacked by a second with a made-up wood and camera of its own; four faults in its statistics found and mended before it saw anything real (a power "by balance" that misplaced crowns could fake; error a patch that rewards thinning; bounds holding the truth 79 to 89 times in 100 and not 95; a wall in open air going unsaid). Nothing of the AR walks is
in the judge. What it cannot say is at the head of the file: leaves, anything under 25 degrees up, snow on limbs, the phone's own light curve.
WRITTEN BEFORE ANY REAL NUMBER IS READ (maps k2 = today's live rule, h25a, s33f, s33a, and the lidar alone; the lock box out):
  0. THE JUDGE IS BELIEVED AT ALL only if today's map goes with the pictures (squared correlation a patch 0.1 or more, its own warning) and if k2 comes out NEARER than the lidar alone or not told apart. If the lidar alone is said to be nearer than five walks fused, find out why before anything is decided by it.
  1. h25a (passed its own rule in 6.32) goes live unless it is FARTHER or DIVIDED here with half or more of the light it moves going the wrong way.
  2. s33f or s33a is taken over it only if it is NEARER here than k2, two thirds or more of the light it moves going the pictures' way (a share near 60 is what thinning misplaced crowns gives), and not farther than h25a on the same lines. s33a also needs the false it takes away; s33f is the first choice of the two if both pass (it has more right).
  3. NO density is changed by this run. A power is only told; it would have to be asked of the walks' own photos and hold in both captures.
READ (S12 skyframes sf2, gap g1; 633 frames with a sky, 1,677 patches of 7.5 degrees; the pictures show 70.4% sky; both captures say the same of everything below to a point or two):
| the map | its light less the pictures', points | error a patch, middle / four in five | follows the pictures |
|---|---|---|---|
| k2, today's rule | -10.6 (-15.8 to -5.4): too dark | 10.6 / 29.2 | 21% |
| h25a | -11.2 | 10.7 / 29.5 | 20% |
| s33f | -11.5 | 9.7 / 26.8 | 31% |
| s33a | -5.3 (-10.4 to +0.7) | 9.0 / 23.1 | 46% |
| the lidar alone | -3.5 (-8.7 to +2.4) | 8.5 / 23.3 | 48% |
Beside k2, of the light each moves: h25a 36% the pictures' way (11 to 69), s33f 62% (49 to 82), s33a 75% (63 to 86, NEARER), the lidar alone 67% (53 to 81; not told apart were the pictures read a quarter off).
SO RULE 0 STOPS IT: the lidar alone lies nearer the pictures than five walks fused. Nothing of far plant is decided until that is understood. WHERE IT IS: patches of mostly the walks' own plant show 68% sky and the map passes 38%; of the lidar's plant 69 and 58; where the pictures show clear sky (over 95%) the map passes 87.
THE CAUSE, by the fusing's own text: plant only the walks have is given the density of a lidar crown within 6.6 ft, else PLANT_MU = 2.3, "a dense shrub", 90% of the light stopped a metre, AND THE SAME IN BOTH COPIES, bare and in leaf. A crown in full leaf is 0.5 a metre by the shade map's own calibration (seasonal.js). So a bare branch seen in December is
drawn four times as dense as a summer crown. The powers the pictures ask of the walks' own cells say so too: 0.12 to 0.20 in both captures (0.12 is the least that was tried); the lidar's own plant about 0.7 (0.4 to 1.05), not told to be off.
AND THE SCORECARD COULD NOT SEE IT: it gives the plant the twin saw and the map lacks the same 2.3 (tune-score.mjs putRight), so its "light nearer on 35% of the lawn on April 10" (6.36) was the walks' plant set against a truth as dense as itself. Its counts of right and false cells stand; its light for April is not to be quoted until it is asked again.

### 6.39 How much light a bare branch stops, asked of the pictures, and the walks' own plant given that (S12 gap d1, g3, g4 dense=yes; 2026-12-24)

THE QUESTION: 12,020 half-metre cells of the second lot's map hold plant only the walks have (9,522 on the first lot). What must such a cell, wholly filled, stop of the light a metre for the pictures to show the sky they show? One number for all of them, times how much of the cell the walks filled, the lidar's plant left as it is. HARD:
| asked of | by the plant about / in the patch / least error | what they were given |
|---|---|---|
| the two captures' frames, second lot (nothing of the AR walks) | 0.03 / 0.04 / 0.06 (none over 0.21); each capture by itself the same | a lidar crown's near them (62%, 0.13 in the middle), else 2.3 (38%) |
| the photos of five walks, second lot | 0.09 / 0.12 / 0.14 (none over 0.27) | |
| the photos of eight walks, first lot (no twin) | 0.14 / 0.12 / 0.17 (0.02 to 0.37) | 67% a crown's, 33% 2.3 |
| the lidar's own plant, bare, as it was measured by the laser | 0.04 / 0.09 / 0.23 (20 / 50 / 80% of its cells), the same on both lots | |
| the cells that got 2.3, by themselves | 0.12-0.13 (frames), 0.16-0.17 (photos), 0.15-0.16 (first lot) | 2.3 |
| the cells that got a lidar crown's | 0.00-0.03, 0.11, 0.10-0.17 | 0.13 in the middle |
So the borrowed ones are about right and the constant is FIFTEEN TIMES TOO DENSE. And the evidence is borne out by a witness it never heard: cells the twin says hold plant ask for 0.17 to 0.24, cells it says are empty air ask for 0.00 in every fit, those it has no word on 0.09 to 0.12.
THE CHANGE (public/shade/fuse.js unlent): plant only the walks have, 6.6 ft up and more, with no lidar crown near to lend it a density, stops 0.15 a metre in the bare copy (PLANT_BARE_MU). Lower down no picture looks through it against the sky and a hedge may be dense: left at 2.3. What a crown lends is left.
IN LEAF no picture says anything (SPECULATION, reasoned and not measured): since it stands bare as the lidar's own plant does, it is to be given in leaf what the lidar's crowns are given there, 0.5 a metre (seasonal.js, from the literature on city trees), not 2.3 (PLANT_LEAF_MU). A map that is too dark in June is no safer than one too light.
WRITTEN BEFORE IT IS JUDGED: the bare number is taken if the map with it is NEARER the two captures' frames than k2, two thirds or more of the light it moves going their way, and nearer by the walks' photos on the first lot too. The leaf number goes with it, or not at all. Then 6.38's question of the far plant is asked again beside the mended map, by 6.38's own rules.
READ (S12 gap g5, second lot; g6, first lot), the same map with the bare number and nothing else changed:
| | light less the pictures', points | error a patch | follows | of the light it moves, the pictures' way |
|---|---|---|---|---|
| second lot, the two captures' frames: before | -10.7 | 16.4 | 22% | |
| after | -4.8 (-9.7 to +0.3) | 12.7 | 53% | 82% (69 to 92): NEARER, as read and with the pictures' crowns a quarter thinner or denser |
| 0.15 for the borrowed ones too | -6.5 | 13.1 | 50% | 79%: no better than leaving what a crown lends |
| first lot, the walks' photos: before | -3.8 | 17.9 | 25% | |
| after | +2.1 (-3.6 to +9.4) | 15.8 | 39% | 68% (57 to 78): nearer as read; NOT TOLD APART were the crowns there a quarter denser than read |
TAKEN: PLANT_BARE_MU 0.15 and, with it as said above, PLANT_LEAF_MU 0.5 (fusing 9; way back: 0 and 0). To be plain about it: the judge says NEARER without a doubt; the first lot says so as read and not under the strictest doubt, and its own answer for these very cells is 0.15 to 0.16. The map with the walks in it is now as near the pictures as the lidar alone is
(42% of the light between them goes the lidar's way) and follows them better, 53% for 48; before it was plainly worse.
THE SAME IN SMALLER: phantom shade 4.8 -> 3.7% of the patches; shade missing 0.00 -> 0.06%.

### 6.40 The far plant asked again beside the mended map (S12 gap g7; 2026-12-24)
All with the bare number of 6.39; k2d is k2 with it. Judge: the two captures' frames; the last column the walks' photos (part of what the rules were made from, so no judge of them).
| | light | error a patch | follows | the pictures' way, beside k2d | right / false cells (6.32, 6.35) | photos' error |
|---|---|---|---|---|---|---|
| k2d | -4.8 | 12.7 | 53% | | 4,587 / 980 | 12.1 |
| h25a: photo depth to 82 ft, two walks agree, never clear, 15 ft up | -5.0 | 12.8 | 53% | 48% (28 to 72): not told apart | +109 / +15 | 11.9 |
| s33f: plant past 33 ft only where never clear, with that depth | -5.2 | 12.0 | 56% | 69% (51 to 82): nearer as read, not told apart in doubt | +160 / -57 | 11.5 |
| s33a: the same where two walks agree | -3.0 | 12.7 | 53% | 52% (27 to 77): not told apart | -55 / -200 | 12.2 |
BY 6.38'S RULES: h25a is taken (it moves next to nothing here and does no harm); s33f is NOT, for it is not told NEARER in every doubt, though it is the best of them in every column; s33a is not. What had stood in s33f's way in 6.35 was April's light, and that was judged against a truth fifteen times too dense (6.38).
SO, WRITTEN NOW, for the one opening of the lock box (fold 3, in no number above): s33f is taken in h25a's place if there, against h25a, it has more right cells, no more false ones, and half or more of the light between them goes the pictures' way. Else h25a stands.

THE SCORECARD WITH THE MENDED DENSITY (fusing 9, score s30; its own truth given the same, by the same rule): the lawn's light off by 1.0 point a cell in June and 1.1 on April 10 with the walks, 2.8 and 2.5 with the lidar alone; nearer for sure on 7.9 and 11.7% of the lawn, farther on 2.4 and 2.2%. (6.36's 35% nearer in April was the walks' plant against a truth as dense as itself.)
| fusing 9 | right | false |
|---|---|---|
| k2 | 4,587 | 764 |
| h25a | 4,745 | 761 |
| s33f | 4,747 | 708 |
h25a moves the light nowhere on the lawn by 3 points. MIND, WHEN COUNTS ARE SET BESIDE EARLIER ONES: a cell that stops little is called false only where the twin saw the air that much clearer, so thinner plant can be called false less often (k2's 980 are 764 with not a cell moved). False counts from fusing 9 on are to be set beside each other alone.

### 6.41 What becomes of a lidar cube seen partly open, asked of the pictures (6.25's five numbers; S12 gap g8, g9, ga; fusing 9; 2026-12-24)
Each beside the same map without it; the lock box out. "The pictures' way" is of the light the change moves; the second column by the walks' photos on the first lot, no judge as independent:
| the change | second lot, the captures' frames | first lot, the walks' photos |
|---|---|---|
| OPEN_KEEPS=0: the open part's density is gone, not pressed into the rest | 87% (71 to 95), NEARER in every doubt | |
| OPEN_TAKES=0.5: a cube over half open is emptied | 86% (67 to 96), NEARER in every doubt | |
| PLANT_MOVES=0 | 58% (25 to 73), 15 patches: nothing to tell by | |
| OPEN_HIGH_TRIMS=0 | 35% (14 to 59) | |
| those four | 74% (56 to 85) | 69% (48 to 85) |
| SHIFT_MAX_M=0: whole trees not slid | 11% (0 to 69) | 22% (2 to 92) |
| all five | 60 to 62% | 60% (38 to 80) |
SO 6.25'S "ALL FIVE" IS WITHDRAWN before the lock box was asked of it: two of the five are plainly right, two do nothing that can be told, and the slides, which 6.25 and 6.36 doubted by cells and corners, look right by the light (few patches, wide bounds): they stay.
FROZEN, AND WRITTEN BEFORE THE LOCK BOX IS OPENED (fold 3 alone, the words lockbox=only of gap and score; once):
  A. s33f against h25a: 6.40's rule (more right cells, no more false, half or more of the light between them the pictures' way; else h25a).
  B. OPEN_KEEPS=0 with OPEN_TAKES=0.5, on the map A leaves standing: taken if under 1% of its right cells are lost, no more are false, and half or more of the light it moves goes the pictures' way.
  C. The bare number of 6.39 is only looked at there: if its light goes the wrong way in fold 3 (under a half) that is said and it is asked again; it is live by its own rule.
Fold 3 is a third of the others' size: a tie is a tie, and what A and B say then is the rule as written, not a second look.

### 6.42 THE LOCK BOX, OPENED ONCE (fold 3 alone; S12 gap lb1, lb2; scores lb3, lb4, lb5; 2026-12-24)
547 patches of sky whose plant stands in 23 tiles, 16 zones for the cells: none of it in any number above.
| in fold 3 | right cells | false | light of what it moves, the pictures' way |
|---|---|---|---|
| h25a | 2,117 | 301 | |
| A. s33f against it | 2,111 | 292 | 69% (30 to 92) |
| B. h25a with OPEN_KEEPS=0, OPEN_TAKES=0.5 | 2,116 | 286 | 94% (74 to 100): NEARER in every doubt |
| (s33f with the same) | 2,110 | 275 | 93% beside s33f |
| C. h25a at the old density, 2.3 | | | 22% (0 to 44): it goes the wrong way, 3.2 points farther off as a whole |
A. S33F IS NOT TAKEN: the rule asked for more right cells and it has six fewer. (Fewer false, and its light leans the right way: a near thing, but the rule was written to be kept. It may be asked again on another lot.) h25a goes into the map's update.
B. TAKEN: one right cell in 2,117 lost, 15 fewer false, 94% of the light. Fusing 10; way back: OPEN_KEEPS 1, OPEN_TAKES 1.
C. The bare number of 6.39 holds where nothing was fitted: h25a with it is 4.9 points too dark there (0.2 to 11.5) and off by 9.7 a patch, with the old one 8.1 and 11.4.
Fold 3 is spent for these questions: whatever is tuned on this lot from here on has no unseen part left to be asked, and is to be asked of another lot.
ORDER OF GOING LIVE: the fusing first (main and scan deployed), then FAR_ON 25.1.0 in scan-after-walk.yml and both lots made again: far branches fused by an older fusing would be drawn as thick as a hedge.
CORRECTION, the same night: a push that changes public/shade/fuse.js deploys the YARD AR SITE BY ITSELF (scan-deploy.yml `on: push`), so fusing 9 went live there at 06:42 UTC and fusing 10 at about 07:34, with no deploy asked for. The MAIN SITE (the shade map) is still on fusing 8 until workflow 2 is run. Until then the kept fused file is made again, each by its own
fusing, by whichever of the two pages opens the lot last (each checks the version it was made by); nothing is lost by it. What waits is the main deploy, and only after it FAR_ON and the two lots.

### 6.43 The leaf number asked of the phone's light readings: too few to tell (the features session, by its word; its shade findings 39, on its branch; 2026-12-24)
PLANT_LEAF_MU 0.5 (6.39) rests on the literature alone, so the features session was asked whether its readings on the first lot from October bear it out. It fused that lot at 2.3, 1, 0.5, 0.25 and 0.15 and judged the one light walk inside a walked map (2026-10-17, 525 readings). At most 29 readings, from 12 places, have a sun ray through enough of such plant to matter. Where the verdict of sun
or shade changes at all, 0.5 is right more often than 2.3 by one or two readings (5 for 3 of 8 with half the leaves on; 7 for 5 of 11 at three quarters, that day's share by the calendar; 6 for 5 of 12 in full leaf), with fixes good to about 33 ft; with 15% of the leaves on, where that walk's readings fit best, none changes.
SO: NEITHER BORNE OUT NOR CONTRADICTED. The number stays SPECULATION from the literature. What would tell: a light-sensor walk in full leaf, in the shade of plant that only the walks added. Neither lot has one.

### 6.44 Live (2026-12-24)
The owner, 2026-12-24: "publish what you think is trustworthy". The main site deployed at 08:35 UTC with fusing 10 (6.39, 6.42), the Yard AR site has had it since 07:34; then FAR_ON 25.1.0 in the map's update (6.40's h25a) and both lots made again. Way back: far: no in S4 for one run, FAR_ON 'no' for good; the fusing's four constants (6.39, 6.42).
BOTH LOTS MADE AGAIN, 2026-12-24: the second 08:36 to 09:03 UTC (S4 51546962181; 4,414 far runs of plant added, 10,488 sq ft of plant in all, 3,107 squares of ground believed), the first 09:03 to 09:28 (S4 51551395493; 9,395 sq ft of plant, 1,036 squares). A map takes its new plants when its lot is next opened on the Yard AR start page, and the shade map fuses them after that.

### 6.45 Two other ways to say where the branches stand, and the rules for them, WRITTEN BEFORE ANY REAL NUMBER (2026-12-24)
The owner, 2026-12-24: the shade map "reads too dark", and it "doesn't seem like that should be because of an issue with the way that light is estimated to pass through branches... but rather the way that the branches are being laid out." 6.38 to 6.42 found the same from the other side: where the pictures show over 95% sky the lidar alone passes 89, where they show under a third it passes 27.
A. THE LIDAR'S RETURNS LAID FINER (scan/tools/tune-lay.mjs). The shade map spreads what a column's returns stop over a square metre, and over nine of them where fewer than 4 pulses came down. Of six other ways tried on two readers' made-up woods one puts the light where it belongs, by a little: each return a ball of 1 m. Merely thinning wins the middle error too, so it is always set beside.
B. THE WALKS' PHOTOS AS A SCANNER (scan/tools/tune_thin.py). Every photo that looks up through a bare tree says how much light comes along each line; each 2 m block of plant is thinned or thickened until all the lines fit best, held to what it was and to its neighbours, and plant may be put where many dark lines cross and nothing stands. It hears the walks' photos only, never the captures' frames.
On the second reader's six made-up lots it took a spot of ground from 6.3 to 4.4 points off, where cells that are right gave 3.1.
Both were read again by a second reader with a truth of his own; what he found wrong is mended and told in the heads of the two files.

THE RULES:
  A. The ball (radius 1) is taken if on the second lot, by the captures' frames, the lidar alone laid so is NEARER in every doubt beside the lidar as it is, AND over half with its bounds beside the lidar made as light by a plain factor (.94); AND on the first lot, by its walks' photos, over half beside both. Radii of .75 and 1.5 are run to read them (if 1.5 is the best, the lidar's wood stands out of its place), not to choose by.
     It would be a change to public/shade/canopy.js or to how fuse.js reads it, so to every lot anyone opens: nothing of it goes live on these two lots' word without the features session's readings asked too.
  B. The solved map (--add 1 --block 2) is taken for the next step if on the second lot, by the captures' frames, it is NEARER in every doubt beside h25a, AND two thirds or more of the light between it and the one number a lot alone (--rounds 0) goes the pictures' way (else it is only a thinning), AND on the first lot, each walk left out in turn, it is NEARER in every doubt.
     The same without the number a lot (--common 0) is run beside it, and is the one taken if both pass and under a third of the plant is seen from places enough.
     Taken means: worth building into the map's update behind a switch. Fold 3 is spent (6.42) and is not asked again; the captures' frames have been heard by no part of B, so all of their other folds are its judge.
  WHAT NEITHER CAN SEE: the captures are laid on the map by the walks' photos (tg9a). Were all the walks a foot off the lidar the same way, the frames would be so too, B would pull the crowns after them, and this judge would call it NEARER. That is to be measured by itself: whether the lidar alone fits the pictures best where it is, or slid.

### 6.46 The walks' photos as a scanner, on the second lot (S12 gap th1; 2026-12-24)
Solved from the five bench walks' 609 photos on the live map h25a, judged by the two captures' 633 frames, which the solve never hears (1,678 patches, fold 3 left out). Only 13 to 15% of the lidar's plant is seen from places enough (the grid runs far past the walks); 63 to 68% of the walks' own.
| the map | light less the pictures' | error a patch, mean (middle) | follows | phantom shade | of the light it moves, the pictures' way (were they a quarter thinner / denser) | verdict beside h25a |
|---|---|---|---|---|---|---|
| h25a, live | -4.3 (-9.9 to +1.9) | 12.2 (8.0) | 56% | 3.2% | | |
| the lidar alone | -3.5 | 13.4 (8.5) | 48% | 4.2% | | not told apart |
| the one number a lot alone (the lidar's 0.51, the walks' own 2.7) | +1.4 | 13.2 (9.8) | 53% | 1.6% | 45 (31 to 60) | not told apart |
| solved, 1 m blocks, nothing added | +0.7 | 10.5 (7.3) | 68% | 1.3% | 62 (50 to 72) / 71 / 52 | as read only |
| solved, --add 1 --block 2 | -1.7 | 9.1 (6.4) | 75% | 1.2% | 67 (57 to 76) / 69 / 63 (46 to 75) | as read only |
| the same, --common 0: what no photo saw stays as the lidar has it | -2.2 (-5.1 to +0.9) | 8.4 (5.4) | 78% | 1.0% | 74 (65 to 82) / 74 (60 to 84) / 71 (57 to 80) | NEARER IN EVERY DOUBT |
Beside the one number a lot alone, as a control for being merely thinner: --common 0 75% (64 to 82), --add 1 --block 2 74% (62 to 82), both NEARER in every doubt.
By the walks' own photos, each walk left out in turn: 14.8 a patch before; the solve with the number a lot is NEARER in every doubt (72%, 59 to 84), and every one of the five walks is followed better by what the other four solved.
BY 6.45'S RULE, READ AS IT STANDS: the map it was written for (--add 1 --block 2) is NOT taken, for it is not told NEARER were the crowns a quarter denser than read (46% at the low end). The same without the number a lot passes every test that one was given, on the very condition the rule names for preferring it (15% of the plant seen, under a third), but the rule said "if both pass", and one did not. So this is
said openly and not called a pass: --common 0 goes to the first lot as the one candidate, and is taken for the next step only if it stands there.
WRITTEN BEFORE THE FIRST LOT IS ASKED (S12 gap, map l1, its 902 photos, each walk left out in turn): `cross --add 1 --block 2 --common 0` must be NEARER in every doubt beside l1. The other settings are not asked there. And before anything goes live: whether all of it is slid (6.45, what neither can see).
THE FIRST LOT SAYS YES (S12 gap th2; 902 photos of eight walks, 3,249 patches, each walk left out in turn and asked of what the others solved): 15.5 -> 12.0 a patch, NEARER in every doubt: 70% (55 to 81) of the light it moves goes the pictures' way, 65 (52 to 76) and 72 (56 to 84) were the crowns a quarter thinner or denser; all eight walks are followed better. Here the map as it was is not too dark as a whole
(+3.0, -2.5 to +9.3) and the solve does not make it lighter or darker; it only puts the plant where it is. SO --add 1 --block 2 --common 0 IS TAKEN for the map's update, behind a switch, on one condition not yet asked: whether all of it is slid (6.45). What it changes is the bare copy, and in leaf only what is not there at all; and only where the walks' photos look: 15% of the lidar's plant on the second lot, near the walks.

### 6.47 The lidar's returns laid finer: NOT TAKEN (S12 gap la1, th2; 2026-12-24)
The lidar alone, laid so, beside the lidar as it is, and beside it made as light by a plain factor (.94); of the light it moves, the pictures' way:
| | second lot, the captures' frames, beside as it is | beside the plain factor | first lot, the walks' photos, beside as it is | beside the plain factor |
|---|---|---|---|---|
| a ball of 1 m round each return | 56% (45 to 68), not told apart | 54% (43 to 65) | 53% (38 to 66) | 54% (42 to 66) |
| a ball of .75 m | 58% (46 to 71) | 56% (45 to 69) | | |
| a ball of 1.5 m | 39% (24 to 54) | 37% (20 to 53) | | |
It leans the right way everywhere and is told apart nowhere: by 6.45's rule A it is not taken. (1.5 m the worst: nothing here says that the lidar's wood stands far out of its place.) The points gave the shade map's own number back in 99 and 100% of the cubes, so the trial was a fair one.

### 6.48 A THIRD OF THE LIDAR'S SHADE IS IN CUBES CALLED SOLID, AND WHY (found in la1; 2026-12-24) -- THE CAUSE GIVEN HERE IS MOSTLY WRONG, SEE 6.49
MEASURED: of all that the lidar's plant stops, 33% on the second lot (3.3 pulses a square metre) and 19% on the first (2.4) is in cubes at the most the shade map allows, 99% a metre. The patches of sky whose plant is the same bare as in leaf (evergreen by the rule, or not told) show 81% sky by the pictures and 61% by the lidar alone: 20 points too dark (7 to 31), against 3 for broadleaf.
READ IN THE CODE, not yet measured: public/shade/canopy.js takes what a cube stops as (returned here) / (entered here), whatever the count. In a column where nothing reached the grass, the lowest cube with any return has the two alike by construction, so it is solid though a third of one pulse came so far. And a column's fill ("under what no pulse got through") asks for 2 pulses only: of 4 pulses into a crown that passes a third of them, none
reaches the ground one time in five. The forestry literature has the small-count error and its cure (Pimont, Allard, Soma, Dupuy 2018, Remote Sensing of Environment 215:343, for scanners on the ground; "promising" for airborne, by their word). If it holds it is a cause of "too dark" on every lot anyone opens, walked or not, bare and in leaf. It is being built into the bench (tune-lay --est, --fillfrom) and attacked before any real number; and
canopy.js, whose evergreen rule and light checks stand on today's number, is the features session's to change.

### 6.49 6.48'S CAUSE IS MOSTLY WRONG: A CUBE CALLED SOLID IS TOO DENSE, BUT ITS SHADE IS ABOUT RIGHT (2026-12-24)
Two readers went at 6.48 apart from each other (one built the fair count into scan/tools/tune-lay.mjs, one read and tried the live shade map's code on public flights), and a third attacked both. What they found takes back 6.48's last paragraph ("a cause of too dark on every lot anyone opens").
HARD, by arithmetic: light passes a cube as 1 less what was stopped, and k of N pulses is already an even-handed number for that, however small N is. Only the DENSITY read off it is too high. So a solid cube's shade is right on the average for a line through a whole cube, and a little dark (1 to 3 points) for slanting lines that cut its corners.
HARD, on real public flights: 12 to 13 leaf-off lots with dense clouds, their pulses dealt into a thin cloud of 3.3 a square metre and the rest, both laid by our own code: the thin one is 1.4 points darker (3.0 if the dense one is laid by the fair count). On 55 lots, taking EVERY solid cube of plant out moves the light at the ground from 72.6 to 73.5%. They stand low, under what has already taken the light. On made-up woods: 0 to 1.1 points.
HARD: "the same in leaf is 20 too dark, broadleaf 3" is NOT evidence of a bias in the count. Those patches are picked BY the count's bad luck: the same rule on a second made-up flight over the same wood is not too dark in them, or much less so (24 points become 2 where every patch is alike). On the real clouds dealt in two, they are 2 to 7 points too dark, so a part of the 17 is not luck and is not explained.
HARD, on 10 lots of 2.5 to 4 pulses: that class is mostly not evergreen. Of its shade 16% is evergreen, 55% broadleaf columns whose bare wood came out denser than summer leaves, 26% cubes lent by the 3 x 3 pooling to columns with nothing of their own, 3% unknown.
THE FAIR COUNT IS NOT TAKEN: right for density, 1 to 3 points too light whatever was wrong, and it lets a dense spruce be seen through. More pulses before a fill earns nothing.
WHAT MOVES THE LIGHT is what the laser can see: -8 to +16 points on one made-up wood by the laser's setting alone, against one point for the count.
MIND, FOR ANYONE WHO WOULD LIGHTEN THE LIVE MAP: two witnesses lean opposite ways. The findings' forest towers say the bare model is too BRIGHT on winter forest floors (9 of 11 sites; they cannot be run from here now, the service asks for a token). The phone's readings of October say too dark through trees (412 too dark, 157 too bright, of 3,913, in leaf).
  THE SHADE MAP SESSION'S READING OF THAT (its message, 2026-12-24; SPECULATION, as it says itself): they saw different states. The towers' floors are bare winter; October's readings had the calendar's leaves on. In its walk of 2026-10-17 (shade findings 25), of the light the model wrongly stopped a median 69% was leaves the calendar had added and 26% the laser's own returns. So "bare a little too bright, leaves too heavy or too long on" fits both. That is its part to settle, with readings in leaf.
  And of the evergreens: 6 or 7 of 42 labelled ones are called evergreen by every version of its code since October; the "17 of 34" on record counted something else (shade findings 40). A missed evergreen gets summer leaves on its needles; winter is untouched.
ONE THING LEFT TO ASK of the pictures: neighbours lent to each other gently (`lay=lend:file,est=light,lend=3`), 6% less error on made-up woods. THE RULE, WRITTEN BEFORE THE RUNS:
- One candidate, `lend`. `fair`, `ball` and `same` are run only to be read.
- It goes to the features session as a case only if, on the second lot, it is NEARER in every doubt beside the lidar as laid today AND over half with its bounds beside whichever of today's, times .9 and times .95 is nearest it in light; and on the first lot over half with its bounds beside both.
- The gap between "the same in leaf" and broadleaf decides nothing: any new throw of the dice closes it.
- Otherwise the question of few pulses is closed for both lots and canopy.js is left alone.

### 6.50 The solved plant in the map's update, SWITCHED OFF, and what it must show before it is on (2026-12-24)
BUILT AND ATTACKED: a record beside the plants (`plants.solved`, docs/MAPS.md), fuse.js 11 reading it, S4 making it (input `solve`, SOLVE_ON 'no'), and a bench word that carries a solve through the map's own road and sets it beside the solve itself (`carry=<new>:<the thin's name>`). A record without the words comes out as by fusing 10 to the last bit (70 made-up lots by two readers).
THE SECOND READER MENDED TWO FAULTS NO JUDGE HERE COULD HAVE SEEN, made-up woods both: (1) the rule for "gone in leaf too" took true crowns for gone beside cubes called solid (53 and 77% of the cells it emptied truly held plant; 7 and 3% of the summer's crowns in reach). Now a block must also have under .03 a metre left and three in ten of its lines must see clear sky: none wrongly emptied on the same lots, nine tenths of the phantoms still go. (2) The solve moved the walks' own low plant, which the fusing never does, so the map was not the solve (17 points at the worst line). `--still 1` leaves that plant standing while solving.
SO WHAT S4 WOULD RUN IS NOT WORD FOR WORD WHAT 6.46 JUDGED (`--leaf 1 --still 1` more), and the bench is asked once more.
THE RULE, WRITTEN BEFORE THE RUNS. It is turned on when all of these hold:
- Second lot: `st` (add 1, block 2, common 0, leaf 1, still 1) is NEARER in every doubt beside h25a, and its share of the light moved the pictures' way beside `sn` (6.46's own) is not under half with its bounds.
- First lot: the same beside l1, each walk left out in turn and asked of what the others solved (`cross=`), for that lot has no capture to judge a solve its own walks made.
- `live` (the solve carried by the record) is THE SAME WITHIN A POINT as `st` on both lots, by the tool's own word.
- What goes in leaf is under 3% of the summer's crowns in reach on both lots; more is looked into before anything.
- THE SLIDE (6.46's one condition): the check whether all of the lidar's plant stands slid from the pictures says it does not, or by under half a metre. If it is slid by more, the plant is to be moved first and the solve made after.

### 6.51 Few pulses: CLOSED, nothing changed (S12 gap lb1, lb2; 2026-12-24)
By 6.49's rule. `lend` (neighbours lent gently) beside the lidar as laid today: 61% of the light it moves goes the pictures' way on the second lot and 56% on the first, NOT TOLD APART on either; beside a plain thinning of the same light 55 to 58% and 57 to 59%, not told apart. `fair` 51 and 46%, `ball` 56 and 53%. So the question of few pulses is closed for both lots, and canopy.js is left alone. The patches "the same in leaf" on the second lot are 20 points too dark with today's laying and 19 with a tenth taken off everything: no laying of the same returns mends them.
WHY SOLID, on the real second lot: 34% of what the lidar's plant stops is in solid cubes, 66% of that over 10 ft up and 65% in columns the map calls a tree; 29% of the pulses that came down on plant ended in it. (Made woods with the laser seeing well: 1 to 8%; with its dim returns lost: 25 to 29%. So that flight looks like one that loses its dim last returns: SPECULATION, from one number.)

### 6.52 The solve carried by the map's record, on both real lots (S12 gap so1, so2, jn1, jn2; 2026-12-24)
By 6.50's rule, line by line:
- SECOND LOT: `st` beside h25a is NEARER IN EVERY DOUBT: 74% (65 to 82) of the light it moves goes the pictures' way, 74 (60 to 84) and 71 (56 to 80) were the crowns a quarter thinner or denser; error a patch 12.2 -> 8.4, follows 56 -> 77%; too dark by 4.2 -> 2.1. Beside `sn`, 6.46's own, not told apart (they differ on 5 patches). PASSED.
- FIRST LOT, each walk left out in turn: 70% (59 to 83), 65 (53 to 77), 72 (60 to 86), all eight walks followed better. PASSED.
- `live`, the solve carried by the record: THE SAME WITHIN A POINT on both, 0.05 of a point in the middle, 0.26 and 0.23 on 95 lines in 100, 2.9 and 3.9 at the worst. PASSED.
- WHAT GOES IN LEAF: 2.1% of what the cells in reach stop on the second lot, 6.2% on the first (1.0 and 1.6% of the cells). NOT PASSED on the first, so looked into: a crown's last twigs let nearly all of the light through bare, read as clear sky, and carry leaves in June. A rule that keeps the leaves within a metre of anything that still stands is in the tool (`--leaf 1`), and on made-up wood it empties phantoms only; but nothing here was photographed in leaf, so nothing here can judge it.
  DECIDED: THE UPDATE DOES NOT EMPTY ANYTHING IN LEAF (no `--leaf 1`). June keeps the lidar's crowns as they are; what changes there is only plant put where none stood, and cells found denser bare than the summer copy had them. The summer side of phantom crowns waits for photos or light readings in leaf, or for a tree told to be gone whole.
- THE SLIDE: not asked yet (tune_phantom.py is being built). SOLVE_ON stays 'no' until it is.
ON THE LAWN, bare trees, the sun 27 / 45 / 65 degrees up: second lot 32 / 58 / 70% of the light as it was, 35 / 61 / 73 solved, moved by 5 points and more on 39 / 55 / 41% of the spots; first lot 66 / 79 / 84 -> 63 / 77 / 82, on 25 / 24 / 19%. So it is not a lightening of the map: it puts the shade where the pictures have it, lighter on the one lot and darker on the other.

### 6.53 Is it all slid, and what is the phantom shade: how it will be read, WRITTEN BEFORE THE RUNS (2026-12-24)
scan/tools/tune_phantom.py, wired into S12 gap (`slide=<map>`, `who=<map>`). On made-up woods: no slide told in 21 of 21 woods without one, 3.3 ft found as 2.9 to 3.5, 1.6 ft as 1.7 to 2.2. It is read in this order: `slide`, then `who` (a wood slid 6.6 ft is called "gone" in part).
SLIDE, the condition on turning the solve on (6.50):
- Second lot, map h25a: by the captures and by the walks' photos. First lot, map l1: by the walks' photos. "Told from none" is the tool's own word, with its 95% bound and 4 in for the cameras.
- Not told from none on both lots, or the level slide is under 1.6 ft (half a metre, a cell): THE SOLVE GOES ON.
- Told, 1.6 ft or more, and the captures and the walks agree on it (or on the first lot the walks among themselves): the plant is moved first, the solve made after, and nothing goes on until the moved map has been judged NEARER in every doubt by itself.
- Told on one side and not agreed: it is looked into, and that lot waits; the other lot need not.
WHO, for what comes after (nothing is turned on by it):
- GONE, OR NEVER THERE holds a third or more of the phantom light: the next step is a rule for whole trees gone, which could then speak for June as well (what 6.52 left open), and the owner is asked of the biggest ones, by where they stand and in plain words, whether a tree went.
- Most of it at EDGES or in SOLID cubes: the solve is the cure for the bare trees and nothing more is built on it.
- Most of it over the height the open sky is asked to: sky_open.py is mended (below) and the maps made again.
READ IN THE CODE WHILE BUILDING IT, not yet measured: lidar-built.mjs keeps a crown's height as decimetres in one byte (25.4 m at most), and sky_open.py asks no higher than a metre over that. So nothing over about 87 ft is ever shaved by the open sky, however clear the photos see through it, and the second lot has trees that tall.
MENDED the same day in sky_open.py (`crown_tops`: a height that fills the byte is that tall or taller, and is asked about to the top of the layer, 138 ft). It takes effect the next time a lot's map is updated; what it was worth, `who` is to say.
THE SECOND READER'S MENDS AND THREE LINES ADDED TO THE RULE, still before any real file was read. Its own made-up lots (trees 5 to 12% taller than at the flight, two felled, one leaned, wrong sky names) showed the first version telling FALSE SLIDES of 1.7 to 4 ft where trees had only grown and were seen from one side, the captures agreeing on it; and a few solid cubes in a crown's thin edge called GONE. Both mended (the height is left free, growth goes into the bounds, each thing is fitted again as a whole). After: 30 lots with no slide, one told (1.2 ft); 8 lots slid 2.8 ft, all told; self-test ok 79 s. So:
- A slide told while the looks are more than 50% from one side does not count as told; "up and down" told alone is growth, not a slide.
- GONE is counted LESS its part within 7 ft of something built (a roof's rim left as plant), and what of the rest is solid cubes is said beside it.
- The owner is asked only of a thing 15 ft or more across, clear from most places, dark from none, left 10% or less.

### 6.54 No slide on either lot, so the solve goes on; and half of the phantom shade is no tree's (S12 gap sl1, sl2; 2026-12-24)
SLIDE (HARD, by 6.53's rule). Nothing is told from none, by any witness:
| | the lidar alone, level | the live map, level | each capture or walk by itself |
|---|---|---|---|
| second lot, the two captures | 0.8 ft (0.0 to 3.3) | 0.6 (0.0 to 2.6) | 1.3 and 0.8, neither told |
| second lot, 609 photos | 1.3 (0.0 to 4.3) | 0.8 (0.0 to 3.2) | five walks, none told |
| first lot, 902 photos | 2.7 (0.0 to 7.0) | 3.4 (0.0 to 7.0) | seven walks, none told |
THE SOLVE GOES ON, on both. MIND: on the first lot the bound is wide (a slide of 5 ft could hide there); its own capture, when it is walked, asks it again. Crown by crown, 2 of 9 (captures), 0 of 15 (photos) and 4 of 14 (first lot) stand 3.5 to 5 ft from their place each its own way: trees that leaned or grew, not a fault of the placing.
WHO (by 6.53's rule and its three lines):
| of the phantom light of the live map | second lot | first lot |
|---|---|---|
| whole things gone, less what is by something built | 5% | 6% |
| next to nothing left, within 5 ft of what stands | 44% | 36% |
| there, but too dense | 14% | 6% |
| as dense as the pictures ask | 12% | 19% |
| in cubes called solid | 0% | 0% |
| over 87 ft | 0% | 0% |
So GONE holds far under a third: no rule for whole trees gone, and nobody is asked about a tree. Most is at edges: the solve is the cure for bare trees. The 87 ft limit cost nothing here (mended all the same). After the solve (the same photos it was fitted on for the first lot, the captures for the second) the phantom light is 2.8 of 4.2 points and 2.0 of 3.7, and nothing is GONE.
WHAT WAS NOT LOOKED FOR. The plant that carries most of the phantom light is not the trees':
| "the lidar's, by its rule no tree" (its summer copy is its bare one) | second lot | first lot |
|---|---|---|
| of the phantom light | 44% (18 to 80) | 79% (56 to 92) |
| of all the light the plant stops in the pictures | 16% | 43% |
| of the map's phantom light, over a roof or a low structure, where the open sky never shaves | 22% | 41% |
| the biggest things of it | 15 to 17 ft across, 13 to 30 ft up, by something built, 0 to 5% left by the pictures | the same, and one 28 ft across |
They are cubes that hold a little of a roof: half a roof's edge, the slope's top cube. SPECULATION, to be measured next: the shade map's cubes are 1 m tall (canopy.js dz 1) and a cube with a roof anywhere in it is solid or part solid over its whole height, so a roof stands half a cube (1.6 ft) too tall on average, on every lot, in every season, walked or not. And as these cells take no leaves by the map's own word, what the solve empties bare should be emptied in June as well (it is not today).

THE FEATURES SESSION'S WORD ON ROOFS (2026-12-24, asked by us; its reading, not measured there): by canopy.js a flat roof's top stands 0 to 1 m too high, half a metre on average, upward only, on every lot; sideways less, except where a column under 4 pulses borrows from its 3 x 3. Its two checks on photos from the air (shade findings 5, 6) fit the sun's hour or direction on the buildings' own shadows and so CANNOT show it. The one check with a known hour (finding 9, a phone behind a building, 84 readings): 89% agree and EVERY miss is "model too dark"; some 9 readings, GPS good to a few metres: suggestive, no more. Thinning the top cube by how full it is would not work (at half of solid it still stops 90% in a metre): the light must stop AT the roof's height. If a cure comes, it writes the part in rays.js.

### 6.55 THE PHOTOS AS A SCANNER ARE LIVE ON BOTH LOTS (DECISION; S4 51608608023, 51614662762; 2026-12-24)
SOLVE_ON is 'yes' in scan-after-walk.yml: every update solves the bare plant from its own walks' photos. The way back: SOLVE_ON 'no' and one update a lot, or fuse.js SOLVED_READ 0 (all maps at once).
| | second lot | first lot |
|---|---|---|
| photos read (bench: 609, 902) | 536 of 5 walks | 806 of 8 walks |
| blocks of 7 ft thinner / denser | 4,359 / 957 | 609 / 1,107 |
| half-metre cells of plant put where nothing stood | 19,866 | 22,185 |
| the light through the bare trees less the photos', before and after (fitted on these) | -8.5, -1.4 points | +3.2, +1.4 |
| follows the photos, before and after | 58%, 85% | 45%, 75% |
| the lawn's direct light bare, sun 27 / 45 / 65 degrees, before | 32 / 57 / 70% | 66 / 79 / 85% |
| after | 34 / 61 / 72% | 64 / 77 / 83% |
| its words in the map's record | 24 KB | 17 KB |
SO THE FIRST LOT GETS A LITTLE DARKER, not lighter: there the map let more light through its bare trees than the photos show. "Too dark overall" is not the bare trees on that lot.
The photos read are a tenth fewer than the bench's (the update leaves out pictures whose sky its own near points stand in, and walks it could not place); not looked into further.
JUNE IS AS IT WAS on both.

### 6.56 Roofs in metre cubes, on made-up houses through the real code: 1.5 ft too tall, and NOT why the map reads too dark (2026-12-24)
HOW FAR TO TRUST IT. HARD for made-up houses only; its maker's report, whose second reader had not finished when the container was restarted at some hour before 3:20 pm ET; the tool itself (scan/tools/roof-cubes.mjs) was lost with it, uncommitted, and is being made again. 60 lots a pulse density that chose nothing; gable, hip, flat, 1 to 12 in 12; buildCanopy, seasonalCanopyFor and rays.js as rebuild.js calls them; lawns at 42 N on 21 Dec, 20 Apr, 21 Jun. Left out: chimneys, dormers, porches, decks, trees against walls, a flight laid a foot off, a roof changed since.
| | 2 pulses a sq m | 4 | 8 |
|---|---|---|---|
| the solid stands too tall, pitch 3 to 5 in 12 | 1.5 ft (give or take 0.8) | 1.6 (0.7) | 1.7 (0.7) |
| walls 5 ft up stand IN by | 2.7 ft | 1.3 | 0.35 |
| house columns with no solid cube at all | 15% | 6% | 0.4% |
| of an April lawn's sun within 20 ft, wrongly taken / given | 4.2 / 2.6% | 3.2 / 1.6 | 2.5 / 1.2 |
| of a 0.3 acre lot's sun, the same | 2.0 / 1.2% | 1.5 / 0.7 | 1.2 / 0.6 |
SO: roofs too tall and open walls under them pay each other back; net some half a percent of a lawn's sun too dark. "Too dark overall" is not the roofs. Within 20 ft of a house they matter, both ways.
WHERE IT COMES FROM: the rim (columns part on the roof) a third to a half of what is taken and over half of what is given; the solid top cube 5 to 23% of what is taken; the rest part-filled cubes on a slope, and at 2 pulses what a thin column borrows from its neighbours.
CURES, all that is wrong left as a share of today's, at 2 / 4 / 8 pulses:
| | left |
|---|---|
| cubes half a metre tall (dz 0.5) | 96 / 92 / 87% (and it moves the light under trees: not taken) |
| the roof's height, one a metre column | 51 / 61 / 68 |
| THE ROOF'S HEIGHT ON HALF-METRE SQUARES, the overhang left open under it | 36 / 34 / 37 |
| half-metre columns, metre cubes (fuse.js alone, walked lots alone) | 45 / 48 / 54 |
| the top cube as dense as it is full | 79 / 87 / 90 |
| the part-filled cubes emptied and nothing put | 93 / 79 / 82 |
No tree's cube changes by the roof heights with trees alone (0 of 37,000 to 57,000), but a dense evergreen that structures.js calls a building would be given a roof.
TWO THINGS IT SAYS OF 6.54 AND 6.55, by reasoning, not measured on the lots:
- tune_gap sets apart every line that meets something built, so what is left beside a roof is nearly all clear sky; "0 to 5% left" is what a roof's part-filled cubes would read even where they are right on average. It shows what they ARE, not that they should go.
- THE SOLVE (live since today) thins such cubes. By itself that swaps too dark for too light by a house: in April within 20 ft at 2 pulses from 4.2 taken and 2.6 given to 0.7 and 6.6. All in all no worse (93 / 79 / 82% left), so it stays on; but the roofs want their own height, and the solve is then to leave these cubes alone.

### 6.57 A roof by its height: the module made again, the photos' tool, and how the photos' answer will be read, WRITTEN BEFORE THE RUNS (2026-12-24)
MADE AGAIN after the restart: scan/tools/roofs.mjs (the roof's top on half-metre squares from the lidar's own returns on planes; the overhang open; nothing live reads it), scan/tools/roof-cubes.mjs (the made-up houses), scan/tools/tune_roof.py (asks the pictures how tall and how wide the roofs stand), scan/tools/tune-roofs.mjs (lays a real lot's roofs by height beside a map's light). Bench word: `roof=<map>[+<map>..]`.
HARD FOR MADE-UP HOUSES ONLY (the makers' own reports; second readers at work as this is written), what is left of today's wrong light within 20 ft of a wall, at 2 / 4 / 8 pulses:
| | left |
|---|---|
| roofs.mjs | 42 / 46 / 54% (6.56's lost one said 36 / 34 / 37, on other houses) |
| the TRUE roof in the same form: the best the form can do | 19 / 22 / 26% |
| true walls under roofs.mjs's own roof | 28 / 29 / 36%: what is left is mostly WHERE THE WALLS STAND, not the heights |
| the one height a metre column the shade file already holds (arrays.roof) | 117 / 190 / 261% as it is, 85 / 101 / 130% with the walls 2 ft in: NOT a cure |
| bare trees and no house | 100%: not a cube changed in 120 flights |
| dense evergreens that structures.js calls a building | 77 to 100%; the worst lot 0.2 points of its sun worse than today |
Net over a whole lot it goes from 0.4 to 0.5% too dark to 0.2 to 0.6% too LIGHT: again, roofs are not why the map reads dark.
THE PHOTOS' TOOL on made-up lots: cubes as canopy.js lays them read 2.1 to 2.8 ft too tall; roofs by height read right. It tells no error under some 0.8 ft; right cubes read about 0.6 too tall by themselves (their corners stand against the sky), right roofs by height 0.2.
THE RUNS: the second lot (h25a, and st = h25a with the live solve; the twin's frames, then the walks' photos) and the first (l1, and st; the walks' photos).
HOW IT WILL BE READ:
  1. IS THE FAULT REAL? The cubes of h25a and l1 (without the solve) are to be told TOO TALL (or too tall and too wide, not told apart) on both lots, by 1 ft or more. Some 0.6 or "not told" on either: the made-up houses' fault is not shown there, and no roof change is made on that lot's word.
  2. DOES THE CURE CURE IT? Roofs by height, on the same lines, over the patches past roofs: two thirds or more of the light they move goes the pictures' way, its lower bound over half, and they are not told too tall, too low, too wide or too narrow by more than a foot.
  3. BOTH on both lots: roofs by height are proposed to the features session, whose rays.js and light-worker.js it would change. On one lot only: said so, and not made live. If the cure is told worse on either lot: not made.
  4. st beside h25a and l1: whether the solve made roofs better or worse is only reported; whether it leaves the roofs' cubes alone is decided with 3, since they go together.
  5. A word that hangs on the blocks the picture readers refused (snow, pale metal) counts as not told.
  6. If near and far cameras, or captures and walks, give words that contradict each other, it is not told, whatever the whole says.
THE SECOND READERS (before any real number was read):
- roofs.mjs: its main result held on fresh seeds (43 / 45 / 55% left on plain houses). Mended: a wide box of dense lidar took it 9 to 92 seconds (now 1 to 2); beside WATER or wet blacktop the roof was laid out over the empty side; a classed BRIDGE keeps its cubes. Left worse than today: a flat roof with a parapet at 8 pulses (at most 2.4 minutes a spot a day). The NET near a house does not shrink, it changes sign (April, within 20 ft: -0.6 to +0.6 points at 2 pulses, -0.9 to +1.0 at 4), for the walls stand 2 ft in from the roof's edge always, as the owner's rule has it, and the made-up overhangs are 1 to 2 ft. The lidar's own returns off the walls tell "no overhang" from "some", but not how deep: not built.
- tune_roof.py: its numbers held (the truth outside its bounds 2 times of 416); its WORD called right cubes too tall in 21 of 40 hard lots, being tested against nought: now against what right roofs read (cubes 0.6 ft, by height 0.2), 0 of 40. So rule 1's "by 1 ft or more" is read as told by the tool's word, AND 1 ft or more as printed. A walk whose cameras all stand 6 in low makes right roofs read 0.4 to 0.6 ft too tall.
IF IT IS EVER BUILT IN, what the first wiring list left out: (1) light-worker.js finish asks solidAtGrass(mu) for what is a house: with the cubes emptied nearly every house would count as LAWN at nought hours, so it must ask the roof squares; (2) a lot without walks is built from the points, not the file, and must make the roofs there; (3) an erasure must clear the roof squares; (4) fuse.js: fuse twice, plain and emptied, and keep the difference, never write the lidar's list over finished cells; what the walks took away or call a deck loses its roof; (5) the solved record must be told of the roofs and made anew; (6) SHADE_BUILD and FUSE_VERSION; (7) the bench and tools/shade-* build their own models. And check it on the phone light readings by the building.

### 6.58 The real photos on the roofs: they lean the made-up houses' way, and do NOT pass 6.57's rule, so nothing is made live (S12 gap rf2, rf1; 2026-12-24)
HARD, read line by line by 6.57:
| | second lot, captures | second lot, walks' photos | first lot, walks' photos |
|---|---|---|---|
| the lidar's cubes (before the solve: h25a, l1), too tall by | +3.0 ft (+1.3 to +4.7) | +3.3 (-0.7 to +7.2) | +4.1 (+1.7 to +6.5), the end of what was tried |
| the tool's word | NOT TOLD: hangs on refused blocks | NOT TOLD | NOT TOLD: hangs on refused blocks |
| roofs by height, too tall by | +0.4 (-0.8 to +1.6) | +2.6 (+0.0 to +5.2) | -0.2 (-3.5 to +3.2) |
| past roofs, off by, cubes -> by height | 24.6 -> 11.1 points | 28.9 -> 18.6 | 32.7 -> 22.5 |
| of the light it moves, the pictures' way | 87% (50 to 99) | 74% (9 to 100) | 69% (44 to 90) |
| the same with the live solve under it | 74% (40 to 94) | 50% (6 to 82) | 64% (37 to 86) |
1. The fault: every printed number says too tall by 3 ft or more, and the WORD says not told (rule 5) on both lots. NOT SHOWN.
2. The cure: roofs by height stand right within a foot in two of three; the share is over two thirds in all three, but its lower bound is not over half in any. NOT PASSED. With the lidar alone and the captures it did (84%, 57 to 95).
3. So roofs.mjs stays on the bench and nobody is asked to change rays.js. Nothing was told WORSE anywhere: it is parked, not thrown away. What would settle it: a video capture that walks round a house at some distance on a day of clear sky and no snow on roofs.
WHAT IT WOULD BE WORTH, the lawn's direct light over the live solve, sun 27 / 45 / 65 degrees: second lot 35 / 61 / 73 -> 35 / 62 / 73%, first 64 / 77 / 83 -> 65 / 78 / 84%; moved by 5 points and more on 4 to 10% of the lawn, on 40% and 24% of the spots within 20 ft of a roof at 45 degrees. So a point at most over a lawn: again, not why the map reads dark.
4. The solve made roofs' cubes better, not worse: too tall by 1.6 for 3.0 ft by the captures, and what they stop wrongly halved.
THE PHONE READINGS BEHIND A BUILDING ARE NO WITNESS HERE (reasoning): "behind a building" is the map's own word, so a miss there can only be the map too dark, whatever is wrong; and a roof 2 ft too tall moves a shadow's edge a foot or two where the phone's place is known to several feet.
WHAT TURNED UP: WALLS AND DECKS THE WALKS PUT. tune_gap leaves out every line that meets something built, so no judge had ever asked. Of the phantom light left under the live solve they make 26% on the first lot, 22% (captures) and 52% (photos) on the second; of what they stop, 16%, 27% and 21% is clear sky in the pictures (the lidar's solid cubes under a roof: 1%). fuse.js step 5 fills each half-metre column from the grass to the TALLEST foot square in it, as dense as the square covers it: at a third covered a metre of it still stops three quarters of the light. Next: which of them, and why (tune_walls.py).

### 6.59 The walls and decks the walks put: the tool, and how its answer will be read, WRITTEN BEFORE THE RUNS (2026-12-24)
THE TOOL: scan/tools/tune_walls.py (with tune-walls.mjs, which reads from the map's own record what fuse.js step 5 saw on each column). Bench word `walls=<map>[+<map>..]`. It changes no map. On made-up lots, eight of each kind, it named the fault put in first in 6 to 8 of 8 (all 6 in out: 5; a porch filled from the grass: 7), and named none on right walls or where only the cameras were out; the table is in its head. A second reader is at work on it as this is written; what it finds is added below BEFORE a real number is read.
WHAT IT CANNOT TELL, so nothing may be concluded from it: a pale wall, snow or a window read as sky from a wall that has gaps ("the thing stands"); a wall 2 to 4 ft out of place from one that is not there or too tall, when seen from one side; what is seen from fewer than three places.
THE RUNS: the second lot (h25a, and st = h25a with the live solve; the captures, then the walks' photos) and the first (l1, and st; the walks' photos).
HOW IT WILL BE READ:
  1. NO READING if fewer walls' cells are found in the record than the tool asks for ("MIND") or the pictures and the lot have next to nothing to do with each other.
  2. WHOSE FAULT. If the three worst pieces make over half of the phantom light, the fault is in what the walks say stands there. If it is spread over the pieces and the ledger names the top cell, the rim or the boards, it is fuse.js's way of laying them. Both may be so; each is then judged by itself.
  3. A CHANGE IN fuse.js (the top by the thing's own height, or by the middle foot square; a thinner rim; thin boards) is made only if, on BOTH lots, on the same lines: its cause is named; the light it moves goes the pictures' way by two thirds or more with the lower bound over half; the wrong light left is 80% of today's or less (right walls also move a little light, so a share alone proves nothing); and the true wall lost is 10% or less. On the second lot the captures decide and the walks' photos may not say the opposite.
  4. If two ways pass, the one with less true wall lost, unless the other leaves a fifth less wrong light.
  5. A WAY OF LAYING THAT rays.js CANNOT HOLD (a height finer than its metre cubes) is judged again in the form it would really be stored in before anything is made live. A number for the tool's exact columns is not a number for the map.
  6. PIECES (not there, somewhere else, plant): told from one half of the pictures and judged by the other. They lead to the question why the walks put them there. No piece is taken out by hand, and no rule is made from fewer than five such pieces over the two lots.
  7. What holds up only within 5 ft of the camera, or falls within what the cameras may be out by, is not counted as a fault of the walls.
  8. A fault that is mostly "the thing stands" is parked: only pictures looked at, or a day without snow, would tell.
  9. Whatever is changed is a switch with a way back, the shade map's own checks and the light at 27, 45 and 65 degrees before and after, and the features session told before it is live.
WHAT IT CAN BE WORTH: not known. Phantom light is counted along lines at which the pictures look, not over the lawn; the lawn's own sun, before and after, is printed for that.
THE SECOND READER (made-up lots; before any real number was read). Mended:
- the pictures' fault was charged to the laying: right walls a fifth misread as sky were called "the top cell" in 3 of 3 lots (now 2 of 8, so not gone);
- half of the pieces of right walls were called "the top cell", only because the tool's columns are darker than metre cells (now none of 56);
- a pale wall was called PLANT in 6 of 6 (now 1 of 6 on right walls, but still 1 to 4 of 6 on walls laid by fuse.js's rule);
- the lock box's pictures leaked into two of the cures' numbers; the height of "2 ft and more inside" was a false word.
Held: 30 other right, near, tilted and refused-block trials name nothing; fuse.js's own fusing is repeated to 5e-7 over 7,778 cells; the bounds held the truth in 61 of 64.
SO THE RULE IS MADE STRICTER, still before the runs:
  3b. A CURE MUST BEAT PLAIN THINNING. Letting the same light through all walls alike already goes the pictures' way 74 to 79%. So a cure passes only if its true wall lost and its wrong light left, together, are better than those of the same walls thinned alike, printed beside it. (The half rule alone was no better than thinning in 14 of 16 made-up lots.)
  6b. PLANT at "67% a metre" is not believed: a pale wall and one drawn too wide read so too. If part 3 says TOO WIDE for all of them, PLANT is not believed at all, and the width is the question.

### 6.60 The walks' walls and decks: no way of laying them passes, a few false pieces by the houses make most of it, and it is NOT why the map reads too dark (S12 gap wl2, wl1; 2026-12-24)
HARD, read by 6.59's rule. "st" is the map with the live solve.
| st | second lot, captures | second lot, walks' photos | first lot, walks' photos |
|---|---|---|---|
| of what they stop, clear sky in the pictures | 27% | 21% | 18% |
| of it, no more than one camera's error could make | 30% | 41% | 32% |
| the worst 1 / 3 / 10 pieces hold | 36 / 83 / 99% | 32 / 70 / 98% | 22 / 50 / 88% |
| of it, within 3 ft of the lidar's roof | 68% | 88% | 92% |
| named | somewhere else; too tall | too tall; somewhere else | too tall; the rim |
| laid to their own height: the pictures' way; wrong left (thinned alike) | 87% (34 to 100); 92% (92) | 80% (61 to 94); 82% (81) | 73% (45 to 93); 90% (91) |
| the half rule alone | 82% (40 to 100); 33% (38), true wall lost 39% | 86% (46 to 96); 71% (71) | 66% (45 to 85); 86% (81) |
| the two together | 75% (29 to 100); 33% (38), lost 38% | 82% (55 to 91); 70% (69) | 61% (42 to 77); 89% (84) |
1. WHOSE FAULT (rule 2): the three worst of 101 and of 70 pieces make 50 to 83% of it: what the walks say stands there, not fuse.js's way of laying it.
2. A CHANGE IN fuse.js (rules 3, 3b): NONE PASSES. Own height leaves over 80% of the wrong light on every witness; and no way of laying does better than plain thinning beyond a few points. So step 5 stays as it is. 6.58's reading of the code (a third covered still stops three quarters) is true, and is not where the phantom light comes from.
3. THE DECK BOARDS (first lot): 64% of what they stop is clear sky, but one piece makes nearly all of it: 15 sq ft of "deck" 13 ft up beside a roof, clear from 7 of the 9 places that see past it, by 4 walks of 8. No deck: something by the eaves.
4. THE PIECES (rule 6): of those told, 6 on the second lot by the photos and 7 on the first are called too tall or not there on the map as it was before the solve, all of them beside the lidar's roof. The twin, no part of that judging, has the three small ones EMPTY: 6 of 8, 6 of 6, 21 of 31 cells. So the walks do put small tall solids by a house's edge that are not there. WHY is not known. Read in the code, not measured: surfaces.py gives a solid square the height of the highest built cell over it, whatever is between, so points of an eave, a gutter or a branch over a low thing would make a tall one (SPECULATION).
WHAT IT IS WORTH, the lawn's direct light at 27 / 45 / 65 degrees with NO walls and decks of the walks at all: second lot 35 / 62 / 73 -> 36 / 62 / 74%, first 64 / 78 / 83 -> 65 / 79 / 84%. A point at most. By a house more: 5 points and more on 5 to 24% of the spots within 20 ft of one.
DECISION: nothing is changed; the false pieces by the eaves are written down as a fault of the walks' shapes, for the walls' own work.
WHERE THIS LEAVES "TOO DARK" (HARD for these two lots, BARE trees, sun 27 to 65 degrees): the trees' solve gave the second lot 2 to 4 points of light and took 1 to 2 from the first; roofs are a point at most; the walks' walls a point at most. So in the bare season nothing large is left that these pictures can show. What they cannot show is a crown IN LEAF: that is the next question.
MIND, OF 6.60's POINT 4 (found by the second reader of 6.61's tool, 2026-12-24): of the six solid pieces the walks' photos call false on the second lot, the twin has the three SMALL ones empty and the three BIG ones (99 of the 113 sq ft) with more cells built than empty (51 to 1, 43 to 18, 34 to 15). So what is surely false there is some 14 sq ft; the big ones are probably true wall that stands too tall or stands off its place, or was seen badly. And "the highest built cell over it" was not exact: surfaces.py takes the 90th percentile of the built cells up to 13.1 ft; a top over that comes from the lidar's height, an ARCore plane, or from its neighbours by the filling.

### 6.61 Why the walks put tall solids beside a roof's edge: the tool, and how it will be read, WRITTEN BEFORE THE RUNS (2026-12-24)
THE TOOL: scan/tools/tune_tops.py. surfaces.py, behind the study word `tops` (off by default; 14 made-up cases byte for byte the same without it and with it), hands over how each square was made and what stands in it; bench words `study=default+tops` (make) and `tops=yes beside=<run>` (gap, beside walls=). For every piece: the way its squares were made, where the top came from, how much of its height has cells in it, by how many walks.
LIKELY CAUSES, all GUESSES until read: a filling of an inside corner, or between the house and something low beside it, given the height of the solid squares nearest; points of an eave over a low thing; an ARCore plane reaching past its cells; one walk out of place.
THE RUNS: make h25t (second lot, h25a's words) and l1t (first, l1's words), each with study=default+tops; then gap tp1, tp2.
HOW IT WILL BE READ:
  1. PIECES BEFORE AREA. A way of making them is called THE CAUSE only if: it makes half or more of the false pieces on both lots, and five or more over the two; half or more of the false area among the squares that set a column's height; a larger share of the false area than of the area that stands near by; on the second lot its cells are empty in the twin at least twice as often as built; and the captures do not name something else.
  2. The two kinds of FILLED (nobody saw it; the walks have cells in it) are added for this, then said apart. The eave guess counts "high over low", "hangs" and "a roof seen from below" together, each also said apart.
  3. A piece that the twin has built is not counted false, whatever the photos say.
  4. A NUMBER (cells' share of the height, longest gap, lines that go through..) is only a candidate for a rule: it must be TOLD with both lots together, not be one that helps call a piece false, and point the same way on each lot. Its cut is then chosen on one half and judged on the other.
  5. Else: "not told by these pieces", and nothing is changed. Decks are told one by one.
  6. FEW PIECES: some 3 on the second lot and 7 on the first. A cause that is there may well not be told.
  7. A CURE, if a cause is told, is tried as a word of the bench first and judged by the twin (score), the photos (gap walls=) and the walls that must not be lost (shapes), on both lots where both can speak.

### 6.62 The answer to 6.61: no one way of making them is the cause, and 6.60's guess was wrong. Nothing changed (2026-12-25)
THE RUNS: make h25t 51709641819, l1t 51709844176; gap tp1 51711935905 (first lot), tp2 51712586665 (second, and both together). A first pair (gap tp1 51708728567) stopped itself: 23% of the wall columns were not what the handed-over squares make, because the tool handed over only the squares near the edge of the lidar's outline and left out those well inside. Mended (every built square is handed over); the check passes on both lots now.
| solid pieces called false by the photos | first lot (8, 127 sq ft) | second lot (6, 119 sq ft) |
|---|---|---|
| made most by, of the area | the walks' own cells, a wall from low down: 48% | filled, seen by nobody: 88% |
| what set the column's height, most | the lidar's own square: 53% | filled, seen by nobody: 88% |
| high over low, or hanging (6.60's guess) | 0% | 0% |
| a roof's underside, of what set the height | 21% | 0% |
HARD, for these two lots:
1. 6.60's GUESS IS WRONG. No false piece is points of an eave over a low thing: where the walks have cells in the first lot's false solids, the cells run through 84 to 100% of the height, from 1 to 3 ft up.
2. NO CAUSE IS TOLD (rule 1). The two lots name different ways, and each way makes at least as much that stands: filled, seen by nobody 105 sq ft false to 232 standing; own cells from low down 66 to 104; the lidar's own square 27 to 44. The one that does not is a roof's underside, 25 to 20, all on the first lot and in few pieces.
3. NO NUMBER IS TOLD with both lots together (rule 4). "In a shape of the lidar's moved out" is told on the first lot (82 of 100) and points the other way on the second (41). The lines that go through part the twin's empty squares from its built ones well (95 of 100), but not the photos' false pieces from the standing ones (64, inside chance).
4. THE FILLING IS NOT TO BE BLAMED: of the metre cells it fills where nobody saw, the twin has 545 built, 9 plant, 0 empty.
5. THE DECKS, one by one (first lot): of the two called false, one is 149 sq ft of a low shape of the lidar's called a deck, whose squares are 4 ft up on the average and one of them 12; the other, 20 sq ft, is the thing by the eaves of 6.60's point 3. Five decks made the same way stand. Not a rule.
MIND: the second lot has 10 called false here where 6.60 named 6. 6.60 read the list of the worst; this tool takes every piece that was given a word. The four more are tall insides of buildings (11 to 56 sq ft, 37 ft and up) that hold little of the wrong light; the twin has one of them built and is blank on three. So those three, 104 of the 119 sq ft, rest on the pictures alone, and the second lot's column in the table is mostly them. The three small ones the twin has empty are made in three different ways.
SPECULATION: on the first lot five of the eight false solids are 3 to 8 ft too tall (the other three are called not there), and in four of those five the column's height comes mostly from a square of the lidar's roof beside a lower wall. That would be the half-metre column taking its tallest square. But giving each its own height was tried in 6.60 and left 92 / 82 / 90% of the wrong light, so it is not worth a change.
DECISION: nothing is changed, on the bench or live. The question is closed: the walls are worth a point of light at most (6.60). It is opened again only with a new witness: the capture walk of the old property, which would give the first lot a twin.

### 6.63 Public 3D models to check the lidar reading on: what there is (2026-12-25)
THE OWNER ASKED (2026-12-25): "Are there any public 3d models of yards in known locations where we can run the shade map on that yard, and then compare it with the 3d model? That wouldn't help with the AR, but it could help with the lidar". And of the work: "Don't chase the shade specifically too much. I really just want you to tune the AR, and lidar in leaf off".
ANSWER: no free, bare-season model of an ordinary American house lot, front and back, was found. Three come near enough, each opened and laid on aerial lidar by the checker:
| set | what it is | good for | not for | licence |
|---|---|---|---|---|
| USGS drone lidar, the Clearview site's edge, Philadelphia, 26-27 March 2025 (ScienceBase 69839c8ab66b01367d7ecd96, 862 MB) | 88-122 points a square metre over some eight blocks of row houses, bare trees | roofs, yard ground, whole bare crowns, fences, sheds | walls facing east, low plants under crowns; it is finer lidar, not another kind of witness | public domain |
| Boreas street lidar, Toronto suburb, spring 2021 (registry.opendata.aws/boreas), with Ontario's aerial lidar of April 2023 | detached houses with lawns, seen from a car | front walls, eaves, porches, shrubs, trunks, front yards | ridges, back yards; high things near the road | CC BY 4.0 |
| Argoverse 2 (TbV), Washington DC and Pittsburgh, winter, with DC's January 2022 lidar / 3DEP of November 2019 | bare street trees from below | crowns' edge, underside and height | roofs, back yards | non-commercial: private checking only; ask before it sets a number |
THE PHILADELPHIA SITE IS FIRST: the city flew it again on 18 April 2025 at 21-23 points a square metre, three weeks after the drone, so a difference is a fault of reading or of thin sampling, not of years. Thinned to 2-6 points it stands in for ordinary 3DEP; 3DEP itself is of April 2015 there (roofs and ground only). Measured by the checker: drone against the city's 2022 flight, roofs within 1-2 cm and ground within 1-5 cm in the middle.
MIND: street scans are in GPS coordinates, the aerial lidar in North American ones: about 0.5 m east and 1 m south between them. Not seen is not empty: score only where both looked.
TO BE CHECKED (seen in ONE file, 3DEP of Washington DC 2014): points of class 17 and 18 there are ordinary structure and ground of overlapping flight lines, class 18 twice as many as class 2. A reader that drops class 18 as noise loses most of the ground there.

### 6.64 The lidar gates mended behind switches, and the first check on Philadelphia (2026-12-25)
THE GATES: 24 changes are written, each OFF; docs/LIDAR-GATES.md has the table of words. The owner narrowed the rule the same day: "i was banning rules that throw out strong AR observations based on lidar. We can still use lidar for things that don't invalidate good ar data." NOTHING IS LIVE AND NOTHING IS JUDGED ON A REAL LOT: every number is from made-up yards. Three attackers found and mended 20-odd faults in the first writing (the worst: a walk out of place could take a standing shed away; a tall tree the laser called a building lost its whole top).
PHILADELPHIA (HARD, one city, row houses, 3 points a square metre of the city's own flight read by the shade map's code and held against the drone; north / south window):
- RIGHT ALREADY: ground 0 cm median, over 10 cm out on 3 / 1% of open squares; big roofs 94 / 94% called building, 0-3 cm in height, edges within half a metre.
- SMALL ROOFS (65-320 sq ft, sheds and porches) are called tree on 38 / 59% of their squares. Read from the drone's own points thinned alike, 36 / 39%: so part of it is the flight and not the reading.
- BARE CROWNS come out darker than the drone has them: 0.65 / 0.80 and 0.63 / 0.72 of light through in two windows, 0.75 / 0.76 in the third. NOT A FAULT OF THE READING: the drone's own points thinned and read by the same code give the drone's light back (0.80, 0.73, 0.78). The two lasers differ in how readily they report a twig. So how dark a bare crown reads depends on the survey's laser, and one fixed number cannot mend every survey; the walks' own solve is the right way to set it.
- Thin flights (2, 3 or 5 points) give the same light: thinness is not why crowns read dark.
- PROPOSALS, not made: `flatlow` (a low flat top is a structure whatever the photo says; a quarter to a third of what it adds has nothing hard under it) NOT YET; `lastecho` REFUSED (better on one window, worse on the kept one); `cloudphoto` (a summer photo that is solid cloud is passed over for the next) sound, to be offered to the features session.
CLASS 18: the owner, 2026-12-25: "The class 18 noise i think was a good rule, because that overwhelmingly included floating points in the air." SO IT STAYS. Measured, for the record: in surveys flown about 2009-2016 with overlapping lines, class 18 is often ordinary ground of the overlap (155 of 267 places looked at; the newest survey at about 2 in 100 random covered places); in modern ones it is high noise, as the owner says. By the survey list neither of the owner's lots is touched. If it is ever taken up again: the trial `overlap18` tells the two apart by where the points stand, and still drops the floating ones.
THE UNIVERSITY SET (the owner: "may have some areas that are useful"): the University of Michigan's North Campus set, a small robot with a laser driven at walking pace over lawns and among bare trees, 27 days from January 2012 to April 2013, 14 of them bare and without snow; Open Database License; the site's lidar is of April 2017. No houses, so it is for bare trees seen from below and close, lawns and slopes, which Philadelphia's drone sees worst. Second in line, after Philadelphia. MIND: five years between it and the lidar, so only trees that stand in both count.
TOOLS: scan/tools/lidar_public.py, lidar-public.mjs (bench only).

### 6.65 WRITTEN BEFORE THE RUNS: what each mended gate must show on the real lots (2026-12-25)
THE RULE FOR ALL OF THEM. The two lots are not old enough against their lidar to hold many such cases, so "it helps here" is not asked. Asked is:
1. IT DOES NO HARM: of the cells it puts or takes away that the twin can speak of (second lot), at least three in four are right; by the walks' own photos (both lots) it is not told FARTHER.
2. If it changes next to nothing on both lots, its made-up case is what carries it, and it may go live as a guard.
3. A standing house, by the twin or by two walks' own walls, never loses a square to it. One that does ends it.
4. What it moves where the twin and the photos say nothing is reported as NOT KNOWN, never as right or wrong.
THE PLACING (`plans`, both lots; ties p4 and l2). (a) byshape with every corner moved 10 ft: every walk is placed, and its photo ties stand no farther than today's by more than 2 in at 80 in 100; one refused is not a fault (it is as now) but is counted. (b) byshape on the OTHER lot's reference: every walk refused; ONE placed ends it. (c) byshape+halfwalk on the walks as they are: no walk farther by 2 in or more at 80 in 100.
MIND, for (a): the reference is made of these same walks, so a walk meets its own points in it, which a new walk does not. So (a) alone does not prove it for a new walk; (b) is not eased by that.
THE ORDER: the placing; then the study words, a map for each beside a plain one (solid-seen, solid-seen+tree-by-look, small-by-look, roof-by-look, deck-by-look, tops-by-look); then fuse.js's switches by the score (the record beside itself, roofs=1); then what passed, together.
WHAT FUSE.JS'S SWITCHES DID (S12 score sw0 to sw7, second lot, the record beside itself; gap bo2, bo1, bp2, bp1, both lots; maps h25a, l1). HARD:
| switch | what it moved | the twin | the pictures | decision |
|---|---|---|---|---|
| UNBUILT_BY_LOOK, DECK_KEEPS_ROOF | nothing on this lot | - | - | off until a map has such a case (the maps with solid-seen will be asked) |
| AIR_UNDER_ROOF | 54 cells | what it empties or thins: 17 of 17 seen are WRONG | not asked | stays off |
| PLANT_BY_ROOF | 417 cells | what it empties: 14 right, 68 wrong | not asked | stays off: beside a roof the walks' "open air" is mostly the wall |
| SHIFT_LEAVES_OLD | 116 cells | put: 15 right, 5 wrong | second lot FARTHER, first not told | stays off |
| BUILT_OVER_LIDAR | 4,604 cells | put: 579 right, 54 wrong; made denser: 698 right, 110 wrong | second lot FARTHER (3% of the light it moves goes their way), first not told apart | NOT AS IT IS |
BUILT_OVER_LIDAR IS THE ONE THAT MATTERS: walls the walks saw over a low lidar roof were thrown away, and the twin has nine in ten of them. The pictures' complaint is of the TOP: on the first lot the wall's core makes 14% of its wrong light and its top cell 68%; on the second the pieces are told up to 4 ft too tall. So a wall is to stand over the lidar's roof only as high as a walk SAW it (the study word tops-by-look), and that pair is asked next. (The roofs the lidar has are sound: of 221 solid cells the twin can speak of, 4 stand in empty air.)
THE PLACING, FIRST LOOK (plans qa2, second lot, every corner moved 10 ft): the bar of 80% (70 with two corners near) refused four of five right walks. On real walks the RIGHT place is spoken for by 62 to 76% of the squares, and the next best place by 42 to 56: the made-up yards were too clean. The bar is to be set again from the real walks, once the other lot's reference has said what a WRONG place gets.

### 6.66 The trial rules one by one, and where a walk is placed by its shape (2026-12-25)
THE RUNS: make gm2 (second lot, v0 to v6), gm1 (first, u0 to u6); score sv1, sv2; gap gv2, gv1. Each map beside the plain one. "Right" and "wrong" are of the cells the twin can speak of.
| word | what it did | the twin (second lot) | the pictures, second / first lot | decision |
|---|---|---|---|---|
| solid-seen (as first written) | no shape gone on either lot; 11 and 9 sq ft at the edges of standing houses | changed cells: 21 right, 14 wrong | the same light / not told | split: whole shapes only; the squares by themselves are a word of their own, off |
| tree-by-look | nothing beyond solid-seen | - | - | a guard: no such case on these lots |
| small-by-look | 103 and 65 sq ft of small walls kept | put or made denser: 68 right, 5 wrong; emptied or thinned: 2 right, 29 WRONG | not told / not told | mended, asked again |
| roof-by-look | 1,829 and 1,342 sq ft of roof over open air more | put: 14 right, 78 WRONG | not told, "something built in open air" / not told | stays off: posts and boards under a depth plane do not make a roof |
| deck-by-look | 113 and 102 sq ft of the lidar's shapes called deck | put or denser: 26 right, 3 wrong; emptied or thinned: 9 right, 22 WRONG | not told / not told | stays off |
| tops-by-look | 63 and 199 sq ft of wall lower | 2 cells, both right | the same light / not told | see seen-tops |
| tops-by-look with BUILT_OVER_LIDAR 1 | | put: 577 right, 54 wrong | FARTHER / not told | the tops are still too high |
WHY small-by-look LOST HEIGHT (HARD on a made-up yard, inferred for the real one): the small low pieces were among the nine nearest squares by which the never-seen inside of a tall house is given its height, so it sank to theirs. Mended: they set no height and take no filling away.
BUILT_OVER_LIDAR = 2 (new, off) with the new study word seen-tops: over a lidar roof a wall stands only as high as the walks' own cells or an ARCore plane go, never by the lidar's height or a neighbour's. Two agents, one to build, one to break: 7 faults found and mended (docs/LIDAR-GATES.md).

A WALK PLACED BY ITS SHAPE (twin-onref BY_SHAPE, off). S12 plans: qa (corners moved 10 ft), qb (asked of the OTHER lot), qc (corners as they are), qd (corners moved, and the walk's own points left out of the reference: the fair one). How much of what both looked at is spoken for:
| | whole walk | lead over the next place | its corners within 13 ft |
|---|---|---|---|
| right place, the walk in the reference (13 walks) | 49 to 76% | 11 to 37 | 2 or 3 |
| right place, the walk LEFT OUT, second lot (5) | 45 to 64% | 7 to 16 | 2 or 3 |
| the same, first lot (8; not looked at when the bar was set) | 49 to 63% | 7 to 18 | 3 |
| the other lot (13) | 22 to 32% (a piece: 36) | 0 to 7 | 0 (a piece: 1) |
The bar from made-up yards (80%, or 70 with two corners) refused every right walk of the fair test. SET NOW: 42% and 6 points of lead with two of its corners near; without them 80 and 10 as before. With its corners as they are, nothing changed on either lot (0 of 358 spells moved). HARD for these two lots. MIND: the corners were moved 10 ft and "near" is 13, so all of them still counted as near; a walk with most of its corners far off will mostly be refused, and stays as today.
Two walks of the first lot have 0 and 106 standing points: they cannot be placed by shape by anybody.

### 6.67 The University of Michigan's walking-pace scans against our reading of the flight (NCLT; scan/tools/lidar_nclt.py; 2026-12-25)
Two bare, snow-free days of November and December 2012 (Open Database License), three windows of 330 ft: a grove (flight 5.6 returns a square metre), a sloping road bank (2.8), trees between buildings (2.9). The flight is USGS 3DEP, late April 2017. One agent built it, another tried to refute every line; what is below is what was left. The bench only; nothing on any site changed.
HARD:
1. THE PLACING holds: shifted either way, the light itself finds its best place within 0.4 m of ours in all three.
2. THE GROUND is right on lawns (90% of squares within -7 to +7 cm) and on slopes of 5 to 15% (0.5 to 10% of squares over 10 cm out). Only over short distances: the slow part was taken from the flight. Under bare trees the middle is right and 4 to 24% of squares are over 10 cm out, ours the lower; a GUESS, better borne out than not, that the ground laser took low plants for ground there.
3. A BARE CROWN'S LIGHT HAS NO LEAN IN OUR READING. The clean test is one laser as reading and as truth (the Philadelphia drone thinned to 3 returns, against its own full cloud): 0.765 / 0.840 / 0.927 for 0.760 / 0.839 / 0.921. On NCLT along slanted lines from below: 0.707 for 0.707, 0.765 for 0.779, 0.852 for 0.797 (the last not explained; not the density).
4. COUNTING THE ECHOES IN EQUAL SHARES is the best way, each other way given its own best strength.
5. TRUNKS: in a flight of 3 returns a square metre something of ours stands at a trunk no oftener than by luck (20 against 16 in 100); at 5.6, four in ten are found. Low branches, hedges and posts likewise hardly or not. THE WALKS HAVE TO SUPPLY THEM.
6. Under a crown we fill 1 to 4% of the cubes the beams went through; the underside is right to one cube (1 m).
REFUTED, not to be tried again: a square whose own pulses all reached the ground borrowing nothing (`ownground`): it looked good on NCLT's kept window and is 1 to 4 points too light where the truth is known; pooling such squares apart (right in sum, worse square by square); first or last echoes alone.
NOT SETTLED: a bare square touching a roof reads too dark in a thin flight (0.78 to 0.92 where the truth is 1.0), for it borrows the roof's pulses. Its own test first.
FOR ANY LATER RULE ON CROWNS: thin a dense flight, read it, hold it against its own full cloud, with a control beside it that lightens every crown evenly. That takes minutes, and has no other laser, year or placing in it.
SO: public/shade/canopy.js stays as it is. What is left of "too dark" in bare trees is the survey's laser (6.64), and the walks' own solve (6.47 on) is its cure.

### 6.68 LIVE: what a walk saw well stands where the lidar has a low roof, and a building seen through goes (2026-12-25)
THE RUNS: make gn2, gn1 (v7 to v10, u7 to u10); score sw2, sw3, sx1; gap gw2, gw1. Judged by 6.65's rule, written before.
| what | sq ft, second / first lot | the twin (second lot) | the pictures, second / first lot | decision |
|---|---|---|---|---|
| small-by-look, mended | 103 / 65 kept | 16 right, 2 wrong; nothing emptied any more | the same light / not told (7%, 0 to 58, on 7 patches) | LIVE |
| solid-seen + tree-by-look, whole shapes | 0 / 0 | nothing changed | the same light on both | LIVE, a guard: its made-up yards carry it |
| tops-by-look | 63 / 199 lower | 2 cells | the same light / not told (73%, 37 to 91) | LIVE |
| seen-tops with BUILT_OVER_LIDAR 2 | 524 cells put, 221 denser, second lot | put 340 right, 18 wrong; denser 167 right, 19 wrong | not told (14%, 0 to 100, one patch) / not told (70%, 32 to 87) | LIVE |
| all, with UNBUILT_BY_LOOK 1 too | | as the line above | not told (14%) / not told (68%, 26 to 87) | LIVE |
HARD: the counts. No standing house lost a square: solid ground went from 8,179 to 8,235 sq ft and from 6,337 to 6,383. NOT KNOWN: 166 of the 524 cells the twin did not see; and by the corrected count the range is still wide (48 to 100% there).
WHAT IT COST AGAINST BUILT_OVER_LIDAR 1: that one put 633 judged cells, this 358. The missing ones are walls over 13 ft, which cells alone do not reach, and tops nobody saw.
THE WAY BACK: the words solidseen, treebylook, smallbylook, topsbylook, seentops in TUNE_OLD (the map update's `old`); UNBUILT_BY_LOOK and BUILT_OVER_LIDAR 0 in fuse.js. FUSE_VERSION is now 10, and 1 for the solve, and 2 for these: 13 live, 11 without them, 12 without the solve, so every way back makes the kept files again.
STILL OFF, judged: roof-by-look, deck-by-look, solid-seen-squares; BUILT_OVER_LIDAR 1, AIR_UNDER_ROOF, PLANT_BY_ROOF, SHIFT_LEAVES_OLD.

### 6.69 A walk placed by its shape alone: what the photo ties say, still OFF (2026-12-25, runs qe to qk, lf, lh; more to come)
HOW JUDGED: spots seen in the photos of two walks, how far apart each way of placing puts them (526 on the second lot, 908 on the first). Each
walk is laid on a reference of the OTHERS alone, except qj, which has today's reference.
| run | what | second lot, over 2 ft, today / new | first lot, today / new |
|---|---|---|---|
| qe, again as qi and qk | corners moved 10 ft, `byshape` | 28% / 11% | 27% / 32%, and at 95 in 100: 46.3 in / 133.7 in |
| qf | corners as they are, `byshape+halfwalk` | nothing changes | nothing changes |
| qg | asked of the other lot's reference | all refused | all refused |
| qh | corners as they are, `byshape+shapefirst` | 28% / 18% | 27% / 26% |
| qj | the same on today's reference | 30% / 17% | 15% / 19% |
HARD: `shapefirst` STAYS OFF. After the walks are laid by their photos (lf without it, lh with it) held-out ties stand 10.7 / 10.9 in apart on the
second lot, with 89% / 81% of the walking moved, and 19.8 / 18.2 in on the first, with 48% / 48%. What it gains before the photos is mostly had without it.
HARD: `byshape` FAILS rule (a) of 6.65 on the first lot (at 80 in 100, 42.6 in against 29.6), so it stays off as a rescue too.
REFUTED: that lone wrong stretches made the first lot's long tail. With stretches no neighbour bears out left away (qi1) every number is as before (qe1).
HARD: where the tail is (qk1, the new placing against today's every 25 ft walked): walk 1795898565063 goes from 4 ft off to 44 ft off over about 475 ft of
walking, and 1795807198787, 1795720228639 and 1795556910374 come to 7 to 11 ft off in places. The rest of the walking lies within a foot or two.
HARD: `hold` (stretches held together over 394 ft; ql), corners moved 10 ft: over 2 ft 28% / 7% on the second lot (without it 11%), and 27% / 37% on the first
(without it 32%). It steadies what is mostly right and spreads what is far wrong: walk 1795898565063 goes from 39% to 78% over 2 ft. By itself it is no cure.
REFUTED: that such a run creeps by stretches matched from the one BESIDE them (`nochain`, taken out again; qm1, qm2, qn1). Not one stretch on either lot was
matched so: every number is that of the run without the word. All of them are held within 5 ft and 2 degrees of the whole walk's one place.
SPECULATION: so it is the other way about. The phone's own path bends or turns there, the stretches held to one place cannot follow it, and the bar a held stretch
must pass (12% of its points landing) is low enough to say yes in the wrong place. Asked next (word `asked`, qo): each stretch by itself, how much of what both
looked at is the same thing where the whole's place has it, where today's placing has it, and in the best place anywhere.
HARD (qo1, qo2): asked one by one, the share falls in two heaps on the second lot: of 169 stretches as today's placing has them, each on a reference of the
others and with 150 squares or more, 32 are under 30% and 23 of those under 20%. On the first lot 6 of 126 are under 30%, none under 20. The best place more than 15 ft off gets 15 to
40%, mostly under 30. Walk 1795898565063 from about 980 ft walked on, past its jump at 780: no place gets over 35% but at its very end, on about 100 squares: it
walks where the others hardly looked, and its shape cannot say where that is.
SO, WRITTEN BEFORE THE RUNS (word `eachsaid`, off): a stretch under 30% of 150 squares or more places nothing and goes by the nearest that does, loose; with its
corners not used, fewer squares are no word for it either, and past 197 ft of walking nothing is carried. It PASSES when: (1) corners as they are (qr), the ties
placed both ways stand no farther than today's by over 2 in at 50 and 80 in 100 on either lot, and nearer by an inch or more at one of them on a lot; and no tie loses its place;
(2) with corners moved 10 ft (qp), rule (a) of 6.65 on the ties it places, and it says how many it does not. 30% was read off these same walks, without the ties.
RESULT (1), corners as they are (qr): PASSES. Second lot 16.6 / 26.8 / 38.3 in today, 15.3 / 25.1 / 31.4 with it (50 / 80 / 95 in 100; over 2 ft 28% / 23%); first
lot 14.6 / 29.6 / 46.3 and 14.7 / 28.4 / 46.0. No tie loses its place. By spells nearer 21%, farther 5% on the second lot; 3% and 1% on the first.
HARD, and it was not chosen by them: THE SHARE KNOWS A STRETCH OUT OF PLACE. Ties whose worse stretch has under 20% of its squares stand 25.6 in apart today (110 ties,
second lot), 17.2 with the rule; 50% and up, 7.9. First lot: 20 to 30%, 38.3 in today and 32.3 with it; 50% and up, 13.5. (30 to 40% on the second lot is bad too, 24.1.)
RESULT (2), corners moved 10 ft (qp): second lot 11.8 / 18.6 / 27.7 in; FIRST LOT FAILS, 27.8 in against 23.0 at 80 in 100, with 814 of the 908 ties placed. `byshape`
STAYS OFF; nothing more is tried for it without a new idea.
WRITTEN BEFORE THE RUNS (lay from qr, against lf): `eachsaid` goes live when the photos' laying from it leaves held-out ties no more than half an inch farther on
either lot, nearer by half an inch or more on one, and moves no less of the walking on either by over 5 in 100. A tie of the two is no reason to change.
RESULT (lr against lf, after the photos' laying): FAILS BY ITS OWN RULE. Second lot 13.2 in against 10.7, with 73% of the walking moved against 89%; first lot 17.9
against 19.8, 48% and 48%. `eachsaid` STAYS OFF. HARD: the solve itself is as good from either start on the second lot (4.2 / 9.3 / 19.8 in against 4.2 / 9.1 / 20.0 by
ties it never saw): what differs is which parts of the walks the laying dares to MOVE. A better start makes a part's gain smaller, so it is not "shown better" and is left.

### 6.70 What the laying leaves behind (2026-12-25; runs mf, mr; then lb, lc)
THE QUESTION: the solve is right to 4 to 6 in wherever it is asked, and on the first lot the laying moved 48% of the walking. lay-pick.mjs RECKONS the rest as standing
where it stood; what it costs the walks beside it was never measured. (plans graph=<lay run> from=<plans run>, tie_plans.py: the ties by whether both ends were moved.)
| | all ties, at the start | laid | both ends moved | one moved, one left: start / laid | neither |
|---|---|---|---|---|---|
| second lot (lf2) | 16.6 / 26.8 / 38.3 | 1.8 / 3.4 / 7.0 | 487 | 39 ties: 7.1 / 13.4 / 25.1, laid 3.4 / 5.8 / 15.9 | 0 |
| first lot (lf1) | 14.6 / 29.6 / 46.3 | 5.8 / 28.8 / 48.3 | 412 | 400 ties: 17.1 / 35.3 / 44.8, laid 11.1 / 33.0 / 49.9 | 96 ties, 28.7 / 48.2 / 64.3 |
HARD: leaving a part does not make it stand worse against the parts that move, but on the first lot 496 of 908 ties have an end left behind, and those are the whole
of its error: at 80 in 100 the lot is as far out as it began. (Where both moved the laying saw the ties, so that column proves nothing.) From `eachsaid` starts (lr):
second lot 3.9 / 8.1 / 11.6, for 1.8 / 3.4 / 7.0; first lot the same as without. That settles 6.69: off.
WHY PARTS ARE LEFT, first lot, from the log: 17 bunches of ties at 6.1 in for 17.6 today, nearer on 88%, but in 3 places and not 4, so the walls were asked ALONE
and stood at 0.67 of today's for a bar of 0.6. Two more bars go by today's error, so a start that is less wrong makes them stricter.
THE TRIAL (word `bothsay`, off): where the photos' ties AND the upright things both say nearer, each may be fewer or weaker (walk_graph.py BOTH).
JUDGED BY TIES THE LAYING NEVER KNEW OF: a quarter of the lot's 18 ft tiles gives up its ties before anything is solved (ties_back.py). lb: as it is. lc: bothsay.
WRITTEN BEFORE THE RUNS: it goes live when, by the kept-back ties, the first lot is nearer by 2 in or more at 80 in 100, and neither lot farther by over half an inch
at 50 or 80 in 100, or by over 2 in at 95.
FIRST RUNS VOID (lb1, lc1, ld1, le1, 2026-12-25), my own faults: the tiles were dealt by a hash, and one share held 778 of the first lot's 897 ties; then every tile
west or south of the middle was missed (8 tiles counted where there are many more). Now all count and the fullest tiles are dealt first, each to the share with the least (ties_back.py `shares`), word keepback=<share 0 to 3>. The same rule as
written above stands, read on shares 0 and 1 of each lot put together (lu/lv: as it is / bothsay; where a laying stands down its map is the start).
THE RULE CHANGED BEFORE ANY `bothsay` RESULT WAS SEEN: on the first lot ONE tile of 18 ft holds 495 of the 897 ties (28 hold any), so share 0 takes over half of them away and the laying as it is stands
down (lu10: nothing believed). That says how much hangs on that one spot; it does not judge the word. The first lot is read on shares 1 and 2 (some 134 ties each), the second on 0 and 1.

THE RUNS (lu, lv; nu, nv), the kept-back ties at the start / as it is / bothsay, 50 / 80 / 95 in 100, in:
| | ties | start | as it is | bothsay |
|---|---|---|---|---|
| first lot, share 1 | 189 | 11.3 / 19.2 / 35.5 | stands down: the start | 8.0 / 17.3 / 30.3 |
| first lot, share 2 | 107 | 24.1 / 38.2 / 56.7 | stands down: the start | 14.0 / 32.1 / 39.8 |
| second lot, share 0 | 165 | 20.4 / 27.5 / 45.3 | 3.9 / 5.8 / 6.9 | 3.9 / 5.8 / 6.9 |
| second lot, share 1 | 121 | 12.1 / 25.1 / 36.2 | 1.9 / 3.2 / 6.8 | 2.0 / 3.2 / 6.8 |
THE RULE IS MET: the first lot put together 14.3 / 30.0 / 47.5 -> 10.3 / 23.9 / 37.2 (put together from the two rows by drawing lines between their percentiles, so good to an inch or so); the second not moved by 0.1 in.
HARD besides: on the second lot the laying is right to 3 to 6 in at 80 in 100 BY TIES IT NEVER SAW, in tiles it had none in. That is the first proof of the laying that owes nothing to its own ties.
AGAINST IT: on the first lot, where one end moved and the other was left, the ties are 2 to 5 in worse in the middle (12.0 -> 14.4, 25.9 -> 31.0). Parts left behind are still the first lot's whole trouble.
MIND: with a quarter of its ties taken the laying as it is stands down on the first lot; with all of them, as the live update has them, it does not. So the same laying with all ties is looked at (lw1) before anything is live.

WITH ALL ITS TIES (lw1, nw1; most of these ties the laying knew, so no proof by itself): the first lot's 908 stand 14.6 / 29.6 / 46.3 at the start, 5.8 / 28.8 / 48.3 as it was (lf1), 4.0 / 10.9 / 31.5 with bothsay;
54% of the walking moved for 48, 6 of 8 walks for 5; and where one end was left, 10.2 / 19.2 / 33.4 for 11.1 / 33.0 / 49.9.
LIVE from 2026-12-25 (walk_graph.py BOTH_SAY = True; TUNE_OLD=bothsay turns it back). MIND: the live update starts from where the map has the walks, laid already by earlier nights (6.0 / 18.5 / 39.5 in by its own ties
that evening), so its gain is smaller than this table's.

LIVE, AND IT MOVED NOTHING (S4 51841245527, first lot, the evening of 2026-12-25; HARD): the walks stand as they did, 6.0 / 18.5 / 39.5 in. The numbers above were from walks not laid before; the live update starts from where
an earlier night laid them. Of its parts five are laid already and 2 to 4 in apart, so no solve that has not seen their ties can bring them nearer; each then keeps its place FOR ITSELF, and those still 11 to 17 in out
(1795720228639, 1795557888788, 1795556910374: 5.5, 8.3 and 4.1 by the solve) fall one by one to the halves or to "too far from any tie". So a map half laid stays half laid, whatever the rule.
LAID AFRESH (S4's own `lay=fresh`: from the map's reference and not from an earlier night's laying): THE RULE, WRITTEN BEFORE THE NUMBERS. Taken for a lot when, against where the LIVE map has the walks (plans live=yes):
1. by the ties the fresh laying was kept back and the live one saw (lv11 and lv12 on the first lot: a test leaning to the live one), it is no more than 1 in worse at 50 and nearer at 80, both shares put together;
2. by all the ties (lw1), nearer at 50, 80 and 95; 3. by spells, nearer in more than it is farther. Fails: the live map stays.

THE RULE FAILS, so the first lot's live map stays (ov1, ov11, ov12; HARD), the live map / laid afresh, in at 50 / 80 / 95:
| ties | live | afresh |
|---|---|---|
| kept back from the fresh one, share 1 (189) | 5.6 / 15.9 / 38.9 | 8.0 / 17.3 / 30.3 |
| kept back, share 2 (107) | 11.4 / 18.1 / 42.1 | 14.0 / 32.1 / 39.8 |
| all of them (908; both saw most) | 6.1 / 18.5 / 39.5 | 4.0 / 10.9 / 31.5 |
Rule 2 holds and rule 1 does not. The live one had seen the ties of rule 1, as was said before; the rule stands all the same.
So bothsay is live and on the first lot does nothing yet: it acts on a walk not laid before. THE CURE LOOKED FOR (word join): what is laid stays as anchors, and what is not is laid on it.

THE WORD join (2026-12-25; walk_graph.py `together`, off; TUNE_NEW=join). In order:
1. Of what an earlier night laid, a part is asked by TONIGHT'S ties to the others laid, where the map has it: the middle bunch 6 in apart at most in plan and 2 in height, a pair of walks by itself twice that, over the one height most
   have. The worst is let go first and the rest asked again. (6 in is RIGHT_IN, the bar the file had for "as right as it was"; 2 in was set on made-up lots, the ties being good to 0.7 in height. Neither measured on a real lot.)
2. All is solved with every part free, as without the word. A laid part this shows nearer, by the proof asked of any part, is let go and laid again: so what could be put right without the word still can.
3. The rest STANDS, at today's place, height and zero, written out as it was, and what was never laid is laid on it, each part by the bars there were. One let go that then fails stands after all.
4. SHARE counts what stands with what is laid. Where nothing is believed with it standing and the free solve is, or the free solve would leave the map's walks over 1 in nearer at 80 in 100 (ties held out), the free solve is the answer. An answer whose held-out ties stand worse in
   height than today's (the middle one, by a quarter and 1 in) is not taken.
5. A walk over another night's zero of which one part is laid and another left: the left part's heights go with the laid one's, for the file says one zero.
6. THE PHONE'S REFERENCE takes nothing from a stretch the laying left where it was (reference-laid.mjs; with the word alone, for it changes what the half laid walks of the live maps give it too).
Nothing here reads the lidar. With the word a part that fails is left out one at a time, the one its ties speak most against first (without it, all that fail at once, as before).
ON MADE-UP LOTS ONLY (HARD for those, and no more than that; middle miss of each walk against the truth, in). The fault is there: four laid walks 2.3 to 3.1 in right, two never laid 13.8 and 13.9, and nothing moves. 25 lots half laid
so: without the word 10 move nothing at all; with it, on each of the 10 one of the two comes in to 2 to 4 in, and on 4 of them both (the first one: 3.0 and 2.2; all its walks 3.6 / 13.6 / 27.9 -> 2.5 / 4.1 / 13.9), and the middle
miss of what was laid changes by less than half an inch. On the other 15 it is as good as without to an inch, or better, but for one (g23), where a walk the free solve laid, 3.0 in, keeps today's 14.3: too few ties of its own.
A walk tied to a look-alike row 4 ft off is not laid and the one beside it is; a laid walk put 8 in wrong is laid again right; five updates more with nothing new change no file (walk_graph.py --selftest, 10).
FOUND BY LOOKING FOR WHAT BREAKS IT, AND MENDED (made-up lots, the same night; HARD for those):
- A laid walk 5.5 in too HIGH stood (one bar of 6 in did for plan and height), and four walks that were right came out 3.0 to 3.5 in too high on it, believed; the next night all of it stood. With the 2 in: the four at 0.1 to 0.2 in, and on
  two other lots of three the high one itself is laid again, to 0.1 in and better. With no height wrong the same parts stand as before. On the third lot the high one keeps its place AND its height (it fails its own proof), as without the word.
- Of a walk laid in one part of two the whole went into the phone's reference, 48,235 points of its 155,573 standing 23 in out.
- A laid walk 25 in up over another zero came down by its laid part alone: -0.2 in, and 22.1 in the other. Now -0.2 and -2.8 (the 2.7 the two parts stood apart before).
KNOWN TO FOOL IT: what stands is held with its own fault (2 to 4 in, and up to 2 in height), and the new is laid on that. Two groups each right in itself and under 12 in apart both stand. It takes twice as long, near enough. A walk whose
ties are all 14 in wrong alike is laid 7 to 11 in out with confidence, with the word or without. And the ties kept back lean to the laying by about an inch: a tile is 18 ft, so about three in four of them (made-up lots) are of a spell of
10 s of which the laying had other ties. The judge prints those apart from the rest.

THE RULE, WRITTEN BEFORE ANY RUN ON A REAL LOT, and written again before any, the first one having thrown out what was right (below). Each walk starts where the live map has it (`lay start=live`), a share of the ties kept back; judged by
`plans graph=<a>+<b> live=yes`, both shares put together tie by tie. THE FAIR TIES are those kept back with an end the live map NEVER LAID: it used none of them at the end. THE ONES ASKED are the fair ones with every end laid, by live or by this
run; a tie to a part NEITHER laid says nothing of the laying, for what is put right stands farther from a neighbour that was out the same way. Where a run stands down, laid is live. A run in which a solve did not finish is VOID and is run again.
1. FIRST LOT, shares 1 and 2 (share 0 holds the one spot with half the ties, and empties it), the ones asked: at 50 in 100 nearer than live by three tenths or more, at 80 nearer by 2 in or more; those over 2 ft apart no more than 3 in 100
   more than live's; and of the spells of 10 s more nearer by an inch than farther by one.
2. BOTH LOTS, the ties with both ends laid by live, where there are 20 or more: not farther by over 1 in at 50 or 80, those over 2 ft no more than 3 in 100 more. (Live saw those and this did not: a guard that leans to live, no proof.)
3. SECOND LOT, shares 0 and 1, all the kept-back ties, and the ones asked where there are 40 or more: not farther than live by over half an inch at 50 or 80, those over 2 ft no more than 3 in 100 more.
4. AGAINST THE SAME RUNS WITHOUT THE WORD (the controls), read only where both marks `plans` prints (what a run began from, what it was judged by) are the same for the two: by the fair ties of the first lot, not farther at 80 than theirs by
   over 1 in.
5. Fewer than 40 asked on the first lot, both shares together: NOT TOLD, and it stays off.
All of 1 to 4, or it stays off; no number of it is changed after these runs but on a new rule. Then one map update with it (S4 `new: join`, which hands that one word to the laying), read for "STANDS" and "LAID ON THEM", before it is called live.
That update KEEPS what it lays: `old: join` afterwards turns the way of laying back, not what was laid.
THE RULE ITSELF TRIED FIRST, on 18 made-up lots half laid with the truth known (each two shares, the judge's own code). The first rule (95 in 100 over all the fair ties, no slack against the controls) failed 5 of 18 where no walk was harmed
and both or one of the new came in to 2 to 3 in. This one passes all 13 lots it can tell (40 ties asked or more) and says NOT TOLD on 5. AND WHAT IS WRONG, put in the run's place on those 13: the new walks moved 10 in off where they were
laid, refused on 11 (the other two still far nearer than live); 18 in, on 13; two laid walks moved 6 in, on 12; one moved 8 in, on 12.
(The three tenths of 1 and the floor of 40 were chosen on these same lots, so the count is kind to it. The real lots chose nothing.)
BENCH (tune-measure.sh): `lay start=live new=join keepback=1` and `=2` on the first lot, `=0` and `=1` on the second; the same four without new=join (the controls); then for each `plans ties=<photos run> graph=<a>+<b> live=yes`.
RUN (2026-12-26; ja1, ja2, jb0, jb1 with the word, jc1, jc2, jd0, jd1 without; pja, pjb, pjc, pjd). BY 5, NOT TOLD: 35 were asked, all of share 1, for a floor of 40. It stays off. What the runs said (HARD, for those ties):
- Without the word nothing is laid, on either lot, in any share. With it the second lot has nothing to add (all it laid stands; not a tie moved: 2 and 3 are met by standing still), and the first lays three parts in each share on the five walks that stand.
- First lot, share 1: the 35 asked 15.9 / 17.6 / 19.9 -> 4.2 / 6.8 / 8.9 in; none over 2 ft; spells nearer by an inch 69%, farther 31% (13 spells); none of the 35 of a spell the laying had other ties of. What live laid: not moved.
- Share 2: 40 fair ties, all to a part NEITHER laid: nothing asked.
- Two of the parts laid are the same in both shares, one in each is not: what is laid still hangs on which quarter of the ties is away.
THE RULE FOR THE SHARE NOT YET USED, WRITTEN BEFORE ITS RUN: share 3 of the first lot (tiles none of the runs above was judged by), with the word and without (ja3, jc3). 1 to 5 as they stand, read over shares 1, 2 and 3 put together; AND share 3 by
itself, if it holds 5 asked or more, not farther than live at 50 or 80. If that is still under 40 asked, NOT TOLD for good on these walks: it then waits for a new walk, and no other cut of the same ties is tried.
SHARE 3, RUN (2026-12-26; ja3, jc3, pja3, pjc3): with the word three parts pass their own proof (the same walks as in share 2) but the two halves of the lot stand over 8 in apart (one part's halves 13.9), so it stands down; without it, nothing. None
asked. OVER THE THREE SHARES: 35 asked, all of share 1. NOT TOLD FOR GOOD ON THESE WALKS: `join` STAYS OFF and waits for a new walk on the first lot. The live map was not touched.
What is known all the same (HARD, for these ties): in three shares nothing laid before was moved, and no kept-back tie of a laid walk came out worse; the 35 came in from 16 to 4 in. What is not: whether the next 35 would, one share of the yard having given them all.
MIND, for a new walk: a share that empties one spot takes a laying down with it (halves over 8 in apart, in one of three here and in the stiff or loose half of the other two). That is a sign of few ties between the later stretches, not of the word.

### 6.71 The points of all the walks have no clear shape (2026-12-25; words `asked`, `asked-apply` of surfaces.py, off; scan/tools/asked.py)
THE OWNER, of the 3D view: "very busy, blobby, and imprecise... Ground and objects just don't have a clear shape that's discernable from the points."
HOW THICK A WALL IS DRAWN (surfaces.py wall_study, in every map update's log; across the wall, 10th to 90th percentile; second lot 51816049322 / first lot 51614662762):
one picture alone 14.5 / 14.0 in; one walk alone 32.6 / 32.4 (seen from under 10 ft 14.8 / 15.1, over 20 ft 36.5 / 32.9); all the walks 37.5 / 41.1; only the raw depth from
under 10 ft, walks shifted onto one another, 8.6 / 13.3. (51 and 34 squares, chosen because they lie in a line; so a loose measure.)
READ AS: most of it is the depth, picture by picture, far off or filled in; the walks' placing is second, more on the first lot. And the drawing makes the most of it: one existing dot
is kept a 3 in cube and nothing is averaged, so a thousand looks that agree leave one dot and each stray leaves one too. On a made-up floor with 15% strays the kept dots were 38% strays at 200
looks a sq ft and 76% at 4,000: more walks, a worse picture. (Two readers found this apart from one another; made-up, not measured on the walks.)
THE FIRST DESIGN, NOT BUILT (workflow wf_d1040b94-556: flat pieces voting, dots laid on the pieces): it left every stray where it was; twigs passed for flat pieces; and "the
walk's true height" would have brought back the layers 6.30 took out (one walk 39 in from the rest, now 12).
WHAT WAS BUILT: every dot is put into every other depth picture that looked at its place (under 26 ft; its own 10 s of walking left out; 10 s have one vote). The picture agrees, sees
past it, or stops short of it from the same side. SHARE is how much of the votes agree. The looks that agree also say how far off along their own surface's facing they have it, and the
dot moves by what they say together. Of a cube's dots the one best borne out is kept. No lidar and no twin in it; nothing is dropped; a dot nobody else looked at says so and stays.
Made-up yard (depth out by 3% a picture, 12% strays): strays a foot clear of everything get under a half 98%, true points over a half 99%, those on a 4 in post 94%;
the floor off its place at 80 in 100 2.2 -> 0.5 in, the wall 6.8 -> 1.8, the post's face 2.4 -> 1.9, a 5 in step 5.1.
THE JUDGE needs no twin: each walk left out in turn, its looks from under 13 ft asked whether a dot of the others is there, by the share the REST gave it; and how far the dot lies from the
left-out walk's own surface, before and after the move. (The walks were laid on one another beforehand, all of them, so the distances hold that too, the same for both.)
WRITTEN BEFORE THE RUNS. It may be shown to the owner when, on BOTH lots:
  1. dots with half or more are there for the left-out walk at least 15 points in 100 oftener than dots with under a quarter, for ground, built things and trees each;
  2. the move brings ground and built dots 15% nearer the left-out surface at 80 in 100, and none of ground, built, trees farther at 50, 80 or 95 by over 0.2 in;
  3. on the second lot, against the twin where it can judge, the dots with half or more lie nearer than all of today's dots, ground and walls each.
The page draws the dots with a low share faint, with a tick to draw them whole.
SECOND LOT, RUN (mk11b, map v11; the dots against the twin dt1). A dot found there by a walk left out, by the share of the others: under 10 / 10-25 / 25-50 / 50-75 / over 75 in 100:
ground 47 / 44 / 63 / 79 / 87; built 23 / 31 / 53 / 75 / 86; trees 15 / 25 / 42 / 63 / 79; low plants 24 / 23 / 43 / 67 / 85. RULE 1 MET.
The move, from the left-out walk's own surface at 50 / 80 / 95: ground 3.2 / 6.0 / 8.9 -> 2.3 / 5.0 / 8.4 in; built 3.4 / 6.2 / 9.2 -> 2.4 / 5.0 / 8.5. (Trees too few flat faces to say.) RULE 2 MET (17 and 19% at 80).
Off the twin, one middle taken out a 12 ft tile and a wall (tune_dots.py), 50 / 80 / 95: ground, every dot 4.2 / 8.3 / 13.9 today, half or more agree 3.2 / 6.3 / 10.7, under a quarter 7.8 / 11.8 / 16.8;
walls, every dot 10.6 / 21.0 / 31.9 today, half or more 6.6 / 14.3 / 23.8, under a quarter 14.7 / 24.5 / 33.9. RULE 3 MET.
WHAT IT DOES NOT DO: 43 of 100 ground and built dots, 90 of 100 tree dots, had no second look to ask (over 26 ft off, or the same 10 s of walking); those are no better and no worse than the average
(walls 12.1 / 23.1 / 34.3) and are drawn half way. And over ALL its dots a file is as thick as before: the gain is in telling good from bad and drawing them so. A wall of the best dots is still 14 in out at
80 in 100: walks out of step with one another, which no asking mends.
FIRST LOT, RUN (mk11a, map u11). By the share of the others, as above: ground 53 / 53 / 65 / 72 / 70; built 24 / 31 / 53 / 77 / 82; trees 29 / 39 / 58 / 51 / 68; low plants 36 / 43 / 58 / 68 / 76.
RULE 1 MET (half or more against under a quarter: ground 71 to 53, built 80 to 27, trees 62 to 32).
The move: ground 4.0 / 7.7 / 10.5 -> 3.7 / 7.4 / 10.9; built 4.1 / 7.5 / 10.3 -> 3.4 / 6.8 / 10.3. RULE 2 NOT MET: 4% and 9% nearer at 80 for a bar of 15, and the ground 0.4 in farther at 95.
SO THE MOVE STAYS OFF (`asked-apply`). On the first lot the walks themselves are out of step (6.70), so what the others agree on is not where the left-out one has it: a GUESS at the cause, the numbers are not.
THE SHARE ALONE (`asked-share`: a byte a dot, nothing moved, the best borne out kept of a cube) has met rule 1 on both lots; that judge was asked of the dots where they stood, so it holds unchanged.
Its rule 3 was measured with the move in it, so it is measured again without (map v12). WRITTEN BEFORE THAT RUN: live when half or more lie nearer the twin than all of today's dots at 50, 80 and 95,
ground and walls each.
SHARE ALONE, SECOND LOT, RUN (mk12b, map v12; dt2), off the twin at 50 / 80 / 95, today's dots against half or more agree: ground 4.2 / 8.3 / 13.9 to 3.4 / 6.5 / 10.6; walls 10.6 / 21.0 / 31.9 to 6.6 / 14.2 / 23.7.
RULE 3 MET, so LIVE from 2026-12-25: `asked-share` in STUDY_DEFAULT. It changes the 3D view's file alone, not the map. To turn it off: take the word out. Cost: some 2 to 4 minutes a map update.

### 6.72 Lots with old lidar or none, and roofs from what the walks see: what is so today, and the order of the work (2026-12-25; workflow wf_ef7926e8-4c6)
THE OWNER: "we do need a pipeline for such lots to use the AR"; "Basically, ar is good where lidar is weakest, roof edges, and lidar is good where ar is weakest (not near edges)".
READ IN THE CODE, AND RUN ON MADE-UP YARDS (nothing here is from a real lot):
- A FAULT, MENDED THE SAME DAY: a lidar file the store would not hand over was taken for "no lidar", and the map was made without it and kept over the good one, the run green. lidar-built.mjs now
  ends with 3 and the update stops, as it does for the reference. It also says the month of the flight: until now it said the day the shade map built the file.
- WITH NO LIDAR FILE the walls stay but nothing is filled between them (a 13 ft garage: 44 of 196 sample points solid; 144 with an empty one-square lidar; 144 with its own).
- A HOUSE THE LIDAR DOES NOT KNOW is filled inside only as far as an 8 ft closing reaches: 20 x 24 ft 23%, 28 x 40 ft 9%. A new house stands in the shade map as a ring of walls.
- THE GROUND, no lidar: nothing is believed, though two laid walks agree without it. OLD LIDAR, ground regraded: a walk that was not laid is bent back onto the old ground and believed (made-up pad of 4 ft).
- With no roof corners to mark, a walk is not placed, not laid, and lost to the map.
ROOFS: on the two lots a perfect roof is worth about a point of lawn light at most (6.58). The gain is the house the lidar has not, and roof edges as lines to place walks by.
THE ORDER, after two agents tried to refute both designs: (a) the inside of a house by its walls, whatever its width; (b) no corners at all: each walk started from the phone's own Street View trail, then
tied by photos; (c) a COUNT only of how much roof edge stands against the sky in the walks' photos. NOT to be tried: placing by shape alone (6.69), roof-by-look (6.66: 14 right, 78 wrong), a second roof beside the
lidar's (6.58).

(a) THE INSIDE OF A HOUSE BY ITS WALLS (study word inside-by-walls; inside_walls.py; built and attacked 2026-12-25; off). The walks' own walls (7.5 ft and up somewhere near) are joined, and round each never-seen place the
cheapest line that shuts it off from outside is found: going along a wall is cheap, crossing a gap costs its length, crossing a place somebody saw into is not allowed. No rule of angle or width. It fills when at most 35% of the
outline is on no wall. What it fills is marked builtNotSeen in structures.json: built, not seen; no other map reads it yet. `--lidar -` makes a map with no lidar at all; the bench's lidar=none, nohouses and judged pretend it.
The lidar here only JUDGES (inside-judge.mjs), on lots where it is known to be good.
THE RULE, WRITTEN BEFORE ANY RUN. The houses that count are fixed by the run with the word off: the lidar's of 400 sq ft or more whose walls the walks saw along 65% of the outline. None on a lot: NOT TOLD.
Taken for lots with no lidar only if 1 to 3 hold on every lot that can be told, and one can:
1. IT FILLS HOUSES (lidar=none): half of those that count, and one at least, are 80% solid, and over them all the share is 25 points over the word off.
2. NOT YARDS: filled more than 2 ft outside the lidar's houses 150 sq ft at most and 10% of what it filled within; between two houses 40 sq ft at most; past their eaves 20% at most.
3. OLD LIDAR (nohouses): within 5 points of lidar=none, and 2 holds.
4. GOOD LIDAR (judged): more than 2 ft outside grows by 100 sq ft at most and between two 40 at most; if this alone fails it may still serve lots with no lidar, not by default.
If 1 fails while 2 holds the 35% is not let out and run again on the same lots as if that were a new test.
KNOWN TO FOOL IT: a garden inside walls of 7.5 ft that nobody ever looked into is filled. A two-storey house gets a lid of 11 to 13 ft.
RUNS: ins2 (ib0, ib1), ins2b (ia0, ia1, ic0, ic1), ins1 (ja, jb, jc).

(b) WALKS WITH NO CORNER (bench word new=bytrail; trail_start.py; built and attacked 2026-12-25). Each walk starts from the phone's own Street View trail (4 to 16 ft out), photo ties are looked for over 30 ft and 8 deg,
each walk is placed whole by their vote or refused, then the usual laying runs from there. THE CONTROL (was=) is the same laying from the corners with the same words and the same spots kept back.
THE RULE, WRITTEN BEFORE ANY RUN ON A REAL LOT; two runs a lot, one a share; 1 to 4 must hold in both, 5 is read once over both shares:
- VOID: the control kept no graph; a NOT BLIND or A CORNER CAN STILL BE READ line; or the trail stands under 24 in off at 50 (a corner leaked). FAILS AT ONCE: any walk laid over 3 ft wrong in the middle (refused is not wrong).
- SECOND LOT (5 walks): (1) 4 walks and 80% of the walking placed; (2) the laying believes itself and lays 4; (3) laid against the control within 6 in at 50, 12 at 80; (4) one size taken out, 2% at most; (5) by ties neither
  knew of, no more than 2 in worse than the control at 50, 4 at 80.
- FIRST LOT (10 walks; the control places 8, lays 5): 6 placed and 60%; lays 5; within 12 in at 50, 24 at 80; 2%; no more than 3 in worse at 50, 6 at 80.
- (5) says NOT TOLD: not proved, neither passed nor failed. No number in trail_start.py is changed after these runs but on a new rule judged on the other lot.
MIND: the control is not the truth, and on the first lot it moved half the walking. The first lot's bars come from made-up walks that bend as those do.

(c) THE COUNT OF ROOF EDGE AGAINST THE SKY (bench task eaves; eaves.py; built and attacked 2026-12-25). Along each wall the walks hold themselves: where in the photos does building stop and sky begin, and do walks from
different places agree how high and how far out that is? A foot of edge counts once, and only on what the walks' OWN labels call a building; what the lidar has there is printed and counts nothing out.
THE RULE, WRITTEN BEFORE ANY RUN; each lot by itself:
- THE COUNT, less the mean of the same walls moved 4.5 and 6 ft: PASSES at 40 ft or more, that mean a third of what was found at most, and 1 ft in 10 of the building wall asked. CLOSED under 15 ft or the mean over half. THIN between:
  no pass, and no rule is let out for it. Both lots CLOSED: no roof edge is made of the sky.
- THE LINE, a walk left out: FAILS with sky 3 ft or more below it in more than 1 of 5 columns. NOT TOLD under 200 judged columns, 3 walls, 3 walks, half its columns judged, or 100 with a lidar roof. PASSES at 6 / 12 in (50 / 80)
  on the second lot, 10 / 15 on the first, and at 80 a quarter nearer than the lidar's roof on the same columns.
- THE TWIN'S GUTTERS (second lot; 3 gutters and 40 ft, else NOT TOLD): height 6 / 10 in, place 8 / 12 in; in the twin's empty air 1 ft in 10 at most.
- Height, how far out and ridge are judged apart. A pass changes no map: it says a step that sets a roof's edge by the sky is worth designing.
RUNS: bt2p, bt1p (starts), bt2k0, bt2k1, bt1k1, bt1k2 (laid); e1 (second lot), e2 (first).

RESULT OF (c), BOTH LOTS CLOSED (e1, e2, 2026-12-25). HARD:
| | wall asked | called a building | edge found on buildings | on walls moved |
|---|---|---|---|---|
| second lot | 209 ft, 27 walls | 164 ft | 0 ft | 0 |
| first lot | 196 ft, 25 walls | 162 ft | 1 ft | 1 |
So by the rule no roof edge is made of the sky. The line and the gutters: NOT TOLD (no line to judge).
WHY, by what the looks at those walls say: the photo's sky could not be read in 56% / 36% of them, no sky over the wall in 14% / 32%, something standing above the wall in 22% / 26%; sky at the edge in 7% / 6%. And that sky
mostly from looks all as steep, which say how high and not how far out (26 / 43 ft), and are no better than the same walls moved 4.5 and 6 ft (18 / 38 ft).
AND BEFORE ALL OF IT: the walks hold only about 200 ft of wall of 6.5 ft and up on each lot. What is short is wall, and looks up at it.
SPECULATION: photos taken along the walls with the phone tipped up would do it (made-up walks of that kind passed 27 of 30). That is a thing to ask of a walk, not a rule to let out.
STARTS OF (b), bt2p and bt1p, by the trail alone: the second lot 4 of 5 walks (one kept no trail), 83% of the walking, 98.8 / 299.3 / 396.5 in off where the corners have them; the first lot 10 of 10, 94.3 / 193.7 / 400.2 in,
two of them (1795728070119, 1795720228639) about 30 ft out, which is the end of the photo ties' reach. No corner leaked in.
RESULT OF (b), SECOND LOT (bt2k0, bt2k1; HARD): FAILS rules 1 and 2. 3 of 5 walks placed (one kept no trail, one refused: 2 bunches of ties), 57% of the walking; the usual laying then stood down.
But what was placed was placed WELL: from 96 / 180 in off by the trail to 6.3 / 9.4 / 13.5 in and 4.5 / 7.9 / 11.7 in (50 / 80 / 95) from where corners and laying have it, its size right to 0.2%, no walk wrong.
By ties neither knew of (80, too few: NOT TOLD): 8.5 / 21.0 / 34.3 against the control's 2.5 / 4.6 / 6.7.
RESULT OF (b), FIRST LOT (bt1k1, bt1k2; HARD): FAILS rules 1, 2 and 4. 8 and 6 of 10 walks placed but 51 and 46% of the walking (two put 24 and 33 ft from their trail were refused); the usual laying stood down; the size
taken out 3.5 and 4.3%. Placed 7.0 / 16.3 / 83.1 and 10.7 / 25.0 / 77.4 in from the control, from 83 / 171 by the trail; no walk 3 ft wrong. Ties neither knew of (164 of 296: NOT TOLD): 22.1 / 30.2 / 41.8 against 12.6 / 30.5 / 34.1.
SO, BOTH LOTS: the photos' vote finds a walk's place without a corner, to a foot or so, and never put one wrong; what fails is after it: the usual laying does not take it up (it stands down each time), and the size of a lot with no
corner is 0 to 4% out. NEXT, on a new rule: why the laying stands down from there (the same bars that go by "today", 6.70), then a second look for ties once the first walks stand.
(b) A NEW RULE, 2026-12-26: THE SECOND LOOK, AND THE VOTE'S PLACING TAKEN UP (bench word new=bytrail+secondlook; second_look.py, walk_graph.py by_vote; built, no run yet, off).
WRITTEN BEFORE ANY RUN OF IT, BUT AFTER BOTH LOTS HAD BEEN LOOKED AT: the word was designed on what bt2k0 to bt1k2 showed of these two lots. So a pass says the tool reaches what is there; it says little of a new lot. Its numbers
come from made-up yards, not from these logs. If it passes it stays off until a lot nobody has looked at has passed too.
WHAT IT DOES. (i) The first look's ties are no longer thrown out for lying 33 ft or 15 degrees off the trail; the vote's own bars decide. (ii) What no photo placed (no trail, a trail 30 ft wrong, a stretch after a loss of tracking)
is looked for among all the photos of the walks that stand: the likeliest by their marks alone, then the best place AND the next best asked of fresh photos; placed by two places 30 ft apart (45 where no trail bears it out), no rival half as strong; then the next on
it, three rounds. A check with no corner, on every lot: walks that stand are asked as if they did not, the best tied, the LEAST tied, then the rest till two have come back; one that comes back over 3 ft or 7 degrees off, OR NONE AT ALL, and nothing of
the second look is taken. A stretch that hangs on one walk alone is taken only where that very walk was found again. (iii) Where EVERY walk starts by the
vote the laying is asked against that vote laid whole again without the held-out ties, not whether it betters by a third a placing made of those very ties; a part not sure is put down and NOT CALLED LAID (sd null).
RUNS, two a lot, one a share, against the same controls as before; the second run of a lot takes the ties of the first (wide=):
  second lot: lay new=bytrail+secondlook keepback=0 was=lv20 (bu2k0);   the same with keepback=1 was=lv21 wide=bu2k0 (bu2k1)
  first lot:  lay new=bytrail+secondlook keepback=1 was=lv11 (bu1k1);   the same with keepback=2 was=lv12 wide=bu1k1 (bu1k2)
THE RULE; every line must hold in both runs of a lot, a lot is judged by itself, and a pass is a pass of both lots:
- FAILS AT ONCE, whatever else holds: any walk, or any stretch of one between two losses of tracking, over 3 ft wrong in its middle where the control moved it, or over 8 ft from where the control left it as the corners had it (50 ft walked at least), at the FIRST
  placing, PLACED or LAID. (The log's own line says so, of each of the three. Refused is not wrong. 8 ft: two stretches both by corners stood 5.3 ft apart at worst, 6.70, and what the vote placed there 4.3 in the middle: the bar is a plain one, half as much again.)
- NOT TOLD: a stretch the control left as the corners had it and one it has no place for are named by the log ("NO PASS IS TOLD FOR"). A pass is a pass of the others.
- VOID, to be mended and run again, neither passed nor failed: the control kept no graph; a NOT BLIND or A CORNER CAN STILL BE READ line; the second look did not finish.
- THE CHECK BY WALKS THAT STAND must be made and pass. A walk that comes back elsewhere speaks against the whole step on that lot: FAILS. None that comes back at all ("SAYS NOTHING", "NOT CHECKED"): NOT TOLD, which is not a pass. It is made once a lot, in the first run;
  the second, which takes its ties, prints that log again.
- The bars of the rule of 2026-12-25 are not let out:
- (1) PLACED, read of `first` (before the control's spots are taken out) in the log's line OF WHAT was HAS A PLACE FOR: of the walks the control places and of their walking that it places, no others above the line or below it: second lot 4 of its 5 walks and 80%;
  first lot 7 of its 8 (bt1k1 had 7) and 80% (bt1k1 about 66, reckoned from the photos' times. The older rule asked 60% of ALL ten walks, two of which nothing can judge: 85 of these, so this is a little under it, and said to be).
- (2) TAKEN UP: the laying believes itself, and 4 walks are laid on the second lot, 5 on the first (a walk with no part called laid is not one of them).
- (3) LAID, against the control, where the control moved it: within 6 in at 50 and 12 at 80 on the second lot, 12 and 24 on the first; and no farther than PLACED was at 50, 80 or 95 (half an inch let go: the solve scatters).
- (4) BY TIES NEITHER KNEW OF, both shares together: no more than 2 in worse than the control at 50 and 4 at 80 (first lot 3 and 6). NOT TOLD (under 60, or under two thirds of what the control places) is not a pass.
- (5) THE WIDER DOOR HARMS NOBODY: each walk placed in bt2k0 to bt1k2 that the log can tell is placed again, no more than 2 in farther at 50 and 4 at 80 than there.
- (6) ONE SIZE TAKEN OUT: 2% at most. The second lot's was 0.2%. THE FIRST LOT'S WAS 3.5 AND 4.3% AND NOTHING HERE MENDS IT: that lot is expected to fail here (SPECULATION), and the bar is not let out for it.
- On either lot a walk the control never placed has nothing to be judged by: it is NOT TOLD and counts neither as right nor towards (1); the log says how far it lies from its own trail.
- No number in second_look.py or by_vote is changed after these runs but on another new rule, and that judged on another lot.
WHAT THE MADE-UP YARDS SAY (nothing here is from a real lot):
  - (This line and the next are of the bars as first written, before the mending below.) The second look, marks made up and matched by the real matcher, 8 yards, each with paths that wander as usual and as the first lot's do. A walk with no trail: 14 of 16 placed, 0.5 to 2.9 ft from the truth. Taken on another lot
    with one thing here like one there, 20 to 49 ft through, 40 ft along: 32 of 32 refused. On another lot altogether: 8 of 8 refused. A thing 26 to 52 ft through moved 6 or 10 ft before the walk: 31 of 32 refused, ONE PLACED 3.2 FT WRONG.
  - Which bars did it: at 30 ft and not 45 between the two places, 20 of the like things would have been taken, 37 to 92 ft wrong. The bar on how the ties are turned (3 degrees) was added after the first 4 yards showed a walk 4.1 ft
    wrong; on the 4 yards not yet seen it stopped one more, 4.6 ft wrong. The least counts of bunches (6, and 3 of photos asked there) never decided a case there: they are cautious guesses, not measured.
  - The laying, stiff solve, most upright things taken away: 7.6 / 12.5 / 19.3 in off by the vote; it stood down without the word and came to 5.4 / 7.9 / 15.1 with it. With half of what one walk saw 4 ft along it stands down.
  - AGAINST IT: on 3 of 3 such yards whose paths bend as the first lot's do the word made the loose solve stand down, where without it that was believed and came nearer the truth (17.4 / 31.7 / 46.2 to 9.1 / 23.2 / 41.9 at best). Its bars
    are plain inches, and a lot that bends so does not meet them. So the first lot may well stand down again; its bars are not let out for it.
TWO WHO TRIED TO BREAK IT DID (2026-12-26, before any run); what was found on made-up yards and what was mended:
  - The check passed when both walks asked were refused, and so said nothing. Now that is NOT CHECKED and nothing is taken. (Coming back by the vote alone, with fresh ties, will do for this one question, for the harder bars refuse one right walk in several; coming back ELSEWHERE counts by all the bars, and a walk that something hangs on alone must come back by all of them.)
  - A walk the first look had 5.0 and 5.4 ft wrong was not asked again, and what hung on it alone came out 5.2 and 5.3 ft wrong, 13 and 21 bunches for it. Now the least tied is asked too, and in both yards came back 4.9 and 5.5 ft from where it stood: nothing taken. And the new ties are asked
    of what stands: a walk that half as many bunches put elsewhere as have it where it is bears nothing out any more, and one that more put elsewhere is refused.
  - Two places 3 to 4.6 ft apart were counted as one mind. Now two bunchings of ties 2.5 ft apart or more, one half as full as the other, are refused. MADE-UP TIES (no photos), 24 walks of 8 yards at each of two wanders, tied to three that stand right, things 39 to 59 ft through moved 2.5 to 6 ft and some of the other ties taken away: of placings over 3 ft wrong it stops 20 of 63 with paths that wander as usual, 47 of 63
    with paths that bend as the first lot's; what it does not stop are nearly all ties of the moved thing and nothing else. THE COST: of the right ones it refuses 3 of 45, and 12 of 20 WHERE PATHS BEND SO. Whether the places slide from one to the other along the way tells the two apart
    not at all (tried: not one saved), so a lot whose paths bend loses walks by it, and the first lot is likelier still to miss (1).
  - A trail was outvoted however far off (274 ft, a walk of another lot). Now past 66 ft or 40 degrees, twice what the least sure reading used claims of itself, neither is taken.
  - A stretch after a loss of tracking leapt 22 and 39 ft in 0.2 s. Now past 15 ft more than a walker does it is refused, past 10 the strict bars are asked (144 right cuts: 5.8 ft at worst, 8.2 on paths that bend).
  - Half a stretch's ties stood 6 ft higher than the other half and nothing said so. Now as many as half over 2 ft off is refused. And the bar on turn is asked of every stretch, 4 degrees where its trail bears it out.
  - The judge passed over a stretch 20 ft wrong where the control had left it as the corners had it, and a walk wrong at the first placing and refused at the second. Both are read now (above).
  - A FAULT OF THE MENDING ITSELF, found by its own sweep: three new walks that had seen one thing 4 ft along spoke a right standing walk down (14 bunches to 16), and with its word gone came out 4.4 ft wrong and not 2.8. Now, where only new ones speak against a walk that stands, they are refused with it.
THE WHOLE STEP SWEPT AGAIN, marks and matcher, the walks that stand put down by the first look as they came (so 0.2 to 2.6 ft wrong themselves). ONLY YARDS WHERE THE FIRST LOOK LAID ALL THREE, 16 of the 60 tried; some of them had been looked at while the bars were chosen, so this is no blind test. The decision as first written | as mended, on the same ties:
  - nothing moved, 11 yards, 18 walks with any tie: 13 placed | the same 13, 1.3 ft off at worst.
  - one thing 26 ft through moved 4 ft, 7 yards, 16 walks: 10 placed | 9, 2.0 ft off at worst.
  - 49 ft through moved 4 ft, 7 yards, 19 walks: 9 placed | 4, TWO OF THEM 3.5 AND 3.6 FT WRONG (both ways). 39 ft through moved 5 ft, 17 walks: 3 placed | 2, ONE 4.7 FT WRONG (both ways). There nearly all a walk's ties are of the one thing, and nothing it saw contradicts it. The mending does not cure that.
  - THINNER YARDS, where the first look would not have laid all three and they were put where they truly stood (2 with usual paths, 1 that bends): nothing moved, 6 right walks WERE ALL REFUSED, each hanging on one walk the check had not found again by all its bars; on the one that bends no walk
    was found again and the lot is NOT CHECKED. One thing 49 ft through moved 4 ft: two of six were placed 3.7 and 3.8 ft wrong. SO THE COST FALLS WHERE TIES ARE THIN, and "nothing taken" or "it hangs on one walk alone" may well be the answer on a real lot.
KNOWN TO FOOL IT: a wide thing moved 4 or 5 ft that is nearly all a walk shares with the others (just above); one like thing over some 50 ft through (33 of 60 made-up ones 59 ft through passed; 39 ft, none), 35 ft where the walk's own trail leaves it possible; or a row alike in two places so far apart. NOT KNOWN: whether the picking by likeness finds anything on real photos: the first
lines of the second look's log say it of each lot, and where it is no better than the lot the lot picks.
BEFORE ANY OF IT IS LIVE: live-fix.mjs, things-laid.mjs, eaves.py, tie_plans.py and tune-make.sh go by a walk's `by` and not by a part's sd null; each is to be read again for a walk half called laid.
RESULT, SECOND LOT (bu2k0 51918688091, bu2k1 51924056742; HARD): PASSES EVERY LINE, BOTH RUNS. The check: 2 walks asked as if they did not stand came back 0.1 and 0.6 ft from where they stand. (1) 5 of 5 walks placed, 93% of the walking; the one with no trail at all by 101 bunches of ties. (2) The laying believed
itself, 4 walks laid. (3) 1.7 / 3.4 / 7.0 and 1.4 / 3.1 / 6.0 in from the control (the vote alone 5.8 / 10.0 / 13.8 and 4.4 / 7.7 / 12.0); nothing that can be judged over 3 ft wrong. (4) Ties neither knew of, 266 of 286: 3.0 / 5.6 / 7.6 in against the control's 2.6 / 5.2 / 6.9. (5) 1.3 and 1.8 in farther at the most.
(6) 0.5%. NOT TOLD: 1796674435810 part 2 and 1796332044737 part 2 (under a minute or left by the control); 1796846156385 was refused both times once the control's spots were out (3 bunches; all within 45 ft), after standing 11 in off with them in.
The picking by likeness, on ties known before: the right photo among the 24 likeliest for 85% (second lot) and 80% (first), 3 to 4% by lot. So it does find things on real photos.
RESULT, FIRST LOT (bu1k1 51918782955, bu1k2 51929878317; HARD): FAILS (1), (2), (4) and (6), as was thought. 10 of 10 walks placed where 8 and 6 were, and none that can be judged 3 ft wrong, so (5) and the check hold; but 74% of the walking the control places, where 80 was asked; the laying stood down in both (its parts
stand 4 to 8 in off by ties held out where the vote had them 9 to 19, but the halves of the lot do not agree); ties neither knew of 18.2 / 29.6 / 39.4 in against 10.6 / 28.9 / 35.6; size 3.5 to 4.2% (see 6.74: 1.2% of that is the corners' own).
SO: a pass on one lot of two. By the rule it stays a bench word. What it has shown is that A WALK CAN BE FOUND AMONG WALKS THAT STAND BY ITS PHOTOS ALONE, on both lots and never wrong where it can be told; that part is taken further, for a later walk on a lot that has a map, in 6.75.
A FAULT OF THE BENCH, MENDED 2026-12-25: two tools run through the bench's linked folder ended well having done nothing (they asked whether the path they were called by was the path they are at): inside-judge.mjs, new, and
lidar-built.mjs, for as long as the bench has stood. So every map of the bench was made on the lidar file IN ITS PACK, never one read afresh. The same file on both sides of every comparison, so none of them changes; the log says so now.
(a) SO FAR, second lot (ins2, ins2b): 0 sq ft filled, with no lidar and with a good one: of 373 sq ft of wall as high as a house's too much of every outline lies on no wall.
(a) SECOND LOT, JUDGED (ins2c; HARD): FAILS rule 1. One house counts (1,239 sq ft, walls seen along 75% of its outline): 14% solid with the word off and with it on, nothing filled; the other seven had walls seen along 0 to 32%
(with no lidar at all: 6% of the lidar's houses solid, and 479 sq ft solid over 2 ft outside them, all of it seen). Rule 2 holds, there being nothing filled. Asked and left open: "too much of the outline is on no wall".
NOT YET KNOWN, why a house walled along 75% is told to have too little wall: the judge counts any solid square the walks saw within 3 ft, the rule only wall seen 7.5 ft up within 6 ft along it (373 sq ft; 212 more were seen to
END lower). To be measured before anything is changed, and not by letting out the 35%.
(a) FIRST LOT, JUDGED (ins1; HARD): FAILS rule 1. The one house that counts (2,789 sq ft, walls seen along 81%) is 14% solid with the word off and on; nothing filled anywhere. With no lidar there was next to nothing to ASK (15 sq ft):
its inside is taken for looked into. So (a) is NOT TAKEN on either lot. Rules 2 and 4 hold, there being nothing filled. THE CAUSE is measured next (inside_why.py: at the lidar's big houses, what stands along the outline and how high it
was seen, and which look says the inside was seen into; ina2, ina1). Any cure is a new rule, and these two lots have then been looked at: it is to be shown on made-up yards first and said to be tuned on them.

### 6.73 A wall's own foot counted as ground seen (2026-12-25; study word `ground-by-name`; FAILS its rule, stays OFF)
THE CAUSE OF 6.72 (a) (ina, inb, inc; HARD). At the houses walled along 65% or more of their outline: first lot, a wall as high as a house's on 81% of it, but GROUND SEEN on 62% of what lies over 3 ft inside, half of that 8 ft in or more,
up to 15; second lot, a wall that high on 39%, ground seen on 36% of the inside and "a roof seen from under" on 49%. No camera ever stood in either house. The ground cells there, first lot: 18,286 from 8 of the 10 walks, 98% of them the
pictures' own depth, from 17 to 35 ft; by the phone's own label 58% BUILDING, 27% tree, 6% a vehicle, 4% terrain. Second lot: 1,954, 89% building. (The core session's first guess, the points the phone keeps as it goes, was WRONG: 2% and 0%.)
So surfaces.py counts EVERY cell at the ground's height as "the ground was seen here", whatever it is called. A wall seen from far off leaks along the line of sight, and its foot then speaks for open ground against the wall itself.
WHERE IT IS READ IN THE LIVE MAP: a square is built only where built cells are half the ground cells or more; a deck's boards the same; a gap between walls is not filled where ground was seen; a lidar deck gives way to ground seen.
THE SWITCH: a cell at the ground's height that the yard labeller calls a wall or a roof (or, where it says nothing, the phone calls a building) is a look at the place, and no word for ground. A floor's name is left alone: it may be a patio.
No depth, no lidar and no distance in it. THE RULE, WRITTEN BEFORE THE RUNS (gn73: gb0/gb1 second lot, hb0/hb1 first; score made=gb1 against=gb0). It goes live when:
1. SECOND LOT, by the twin: of what it PUTS in the fused model and the twin can judge, 3 right to 1 false or better, with 10 judged or more (else NOT TOLD, and it stays off); of what it EMPTIES, no more false than right;
2. BOTH LOTS: solid it adds is no more than 10% of the solid there was, and no more than 1 ft in 5 of it stands where no walk has a wall of its own within 2 ft (made up out of nothing);
3. no house loses solid: under the lidar's houses the solid is no less than before, on both.
And (a) of 6.72 is asked again with it, on the same rule as before, saying that these two lots have been looked at.
Rules 2 and 3 are read by solids_beside.py (each map of a `make` run beside its first; made with the study word `tops`, which says by which way a square was made).
THE RESULT (2026-12-26 UTC; makes gn73b 51866961576, gn73h 51870828885; score sgn2). IT FAILS RULE 2 ON BOTH LOTS AND STAYS OFF. HARD:
| | second lot (gb1 beside gb0) | first lot (hb1 beside hb0) |
|---|---|---|
| ground-high cells named a building's | 259,776 of 12,727,685 | 106,175 of 5,928,080 |
| ground seen, sq ft | 29,900 -> 28,595 | 35,136 -> 34,092 |
| solid, sq ft | 8,337 -> 8,448 (111 new, 1.3%; 0 gone) | 6,469 -> 6,489 (20 new, 0.3%; 0 gone) |
| of the new, no walk's own wall within 2 ft | **61%** (68 sq ft; bar 20%) | **30%** (6 sq ft; bar 20%) |
| solid lost under the lidar's houses | 0 | 0 |
Rule 1, second lot: PASSES, on little. What it PUTS: 17 right, 0 false (7 of the right ones another kind of thing than it says); what it EMPTIES: 1 right, 1 false. It makes 303 cells denser (180 right, 8 false) and 16 thinner (0 right, 9 false).
The lawn's light: no difference to speak of. Rule 3 passes on both.
Most of what is new is the FILLING between walls (96 of 111 sq ft, and 17 of 20), let in because less ground counts as seen; only 7 and 3 sq ft are walls from the walks' own cells. So on the live maps, which have the lidar's houses, the false
ground costs a few feet of wall and no more. Leaving the filling out of the word would leave 10 sq ft or so over both lots: not worth a switch.
A SLIP, so that it is not made again: the first score (sgn1, 51875567695) had `set=itself=1`, which sets a map beside ITSELF, and said "changes nothing". Never with against=<another map>. No earlier score had it so.
(a) OF 6.72 ASKED AGAIN WITH IT (gc1, hc1; lidar=none): FAILS AGAIN. The walled house: first lot 14% -> 15% solid, second lot 14% -> 14%, nothing filled by its walls on either. The false ground did go: of what lies over 3 ft inside, ground seen
fell from 62% to 26% (first lot) and from 36% to 11% (second). What still holds them open: first lot, ground seen by the cells the phone calls tree, vehicle or object, a roof "seen from under" on 24%, and an outline with no wall along it once the seen
part is taken off; second lot, a roof seen from under 49% and walls seen as high as a house's on 39% only. So on these two lots the inside of a house cannot be told from walls alone, as they were walked. CLOSED until there is a walk along
a house with the phone tipped up; a third rule tried on the same two houses would be fitted to them.

### 6.74 Lots with old lidar or none: where the whole lot stands on the map (2026-12-26; workflow wf_589c5e42-c7d: three readers, a design, one who tried to refute it)
THE OWNER: "I guess placing the references manually on aerial imagery is one path... I definitely don't know what to do if the aerial rgb imagery is also out of date".
TWO QUESTIONS KEPT APART: how the walks stand on EACH OTHER (their photos say; no lidar, no corner; 6.72 b), and where the finished whole stands ON THE MAP: one turn, one shift, one size, given after the walks by the same spots in two pictures, the
walks' own from above and the aerial photo. An old photo is mended later by one move, the walks untouched.
HARD, read in the code or run through its own modules (no real walk):
- The way by photo spots exists end to end, behind "Backup mode: mark by tapping". In the normal mode a map with no lidar lines nothing up: the card "Choose the roof corners first" always comes, and photo spots are never asked for.
- THE SECOND DAY IS LOST: once a map has a reference, a walk with no agreeing corners gets no place in the update (twin-onref.mjs placeIt), though the phone placed it live. So a lot with no lidar takes its first walks and none after. 6.72 (b) must cure that too:
  a walk voted by its photos onto walks HELD STILL. By shape alone is closed (6.69).
- A TRAP: trail_start.py writes no worst error, and surfaces.py reads none as 0, so a walk placed by the trail alone (4 to 16 ft) would pass as in place and its walls be drawn. To be mended before any of it goes near a live map. MENDED 2026-12-26: it says 5 m by the trail
  and 1.75 m by the photos' vote (69 in, the 95th on the first lot), so neither passes for in place until the walks are laid together. Nothing live reads it yet.
- reference-laid.mjs refuses one walk alone. The start card must STAY on the two good lots: the update still needs corners there.
- S4 hands "-" for no lidar only under the word neverasked, and never to surfaces.py. MENDED 2026-12-26: a map that was asked for its lidar and truly has none is made as the bench's lidar=none makes it
  (sky, plants, walls, ground), with no word needed; a lidar file that could not be READ still stops the update. No map with walks is without lidar today, so NOT YET RUN on a real one; both lots, which have it, go as before.
- Naip is not asked for when the kept photo is missing.
MADE-UP YARDS, spots 0.32 m out a side (that number is from spots AIMED AT on a walk, not tapped on a picture): 4 spots put a place 50 ft off 1.0 / 1.6 / 2.2 ft out at 50 / 80 / 95 in 100, 6 spots 0.9 / 1.3 / 1.8.
THE DESIGNER'S PASS RULE WAS POOR BOTH WAYS (run by the refuter): it judged spots by themselves; few and bad spots passed 87 in 100, many and truer ones 66. Not used.
THE ORDER TAKEN: first, can the walks' picture from above be laid on the aerial photo at all? Asked WITHOUT a hand (the two pictures matched by a tool), which tells whether they show the same edges and, if it holds, asks nothing of anybody. Then by tapped spots.
Then the second day; then the one move into the update, numbered, carried by walks, fits, reference, erasures and things alike. Page changes are the owner's choice and come last.
THE RULE FOR THE MATCH WITHOUT A HAND, WRITTEN BEFORE IT IS BUILT; each lot by itself, the corners' laying the judge (not the truth), ONE common shift of the lot taken out and said (photo and lidar stand 1 to 2 ft apart on most lots measured):
from 40 planted starts (shift up to 16 ft, turn up to 10 deg, size up to 4%, none told to it) it answers at least 32, and of those it answers 80 in 100 put a place 50 ft from the lot's middle within 2.5 ft, and none it calls sure is over 5 ft out.
Where several photos are to be had the tool chooses by its own measure, never by the judge. A lot it stands down on is NOT TOLD. FAILS where it is sure and wrong.
THE MATCH WITHOUT A HAND, BUILT (scan/tools/on_photo.py, on-photo-get.mjs, S12 task onphoto; bench only; workflow wf_c95563af-11c: one built it, two attacked it, one mended it). ON MADE-UP YARDS ONLY SO FAR. The walks' own ground dots on 1 ft squares (kinds and
colours; no walls, no decks, nothing placed on the lidar) against the photo by three cues: kinds against the photo's colours, the walks' colours against the photo's, and which way the lines run. Every shift to 19 ft, turn to 12 deg and size to 5%, coarse to fine. Sure only
if the peak, the lead (also as a share of the peak), the same picture turned over, 6 of 8 halves, 2 of 3 cues and the edge of the search all allow it; else it stands down.
CHOICES IN READING THE RULE, MADE BEFORE ANY REAL RUN: an answer is one it is sure of; a start's place 50 ft out is the worst of 16 round the ring; under 32 answers with none sure and wrong is NOT TOLD; 32 or more with under 80 in 100 near enough is FAILS; the
photo is chosen by its own margin over the 40 starts.
SAID BESIDE A PASS, NEVER IN PLACE OF IT: the common shift (over 3 ft: not believed until another photo agrees; the rule itself cannot see one wrong place found from every start), how far apart the photos put the lot, the word with the photo chosen start by start, and how
often it is sure on the same photo 75 ft away, where nothing is right.
MADE-UP RESULTS, yards not used to set the bars, one start a yard, sure of all, then ft out at 50 / 80 / worst for a place 50 ft out, none over 5 ft out: plain 20 of 20, 0.4 / 0.8 / 1.0; leaf-on 0.6 m near infrared 18 of 20, 0.6 / 0.7 / 1.2; half the garden made over
16 of 20, 0.4 / 0.6 / 1.6; wooded with poor names 11 of 20, 0.7 / 1.1 / 2.1; all at once 13 of 20, 2.3 / 2.8 / 3.9 (2 ft of it the photo's own slide). Wooded with the photo in leaf 2 of 12.
KNOWN TO FOOL IT: ANOTHER LOT'S PHOTO, ABOUT 1 IN 100 (3 of 220 here, 1 of 119 by another hand), with every measure good, and no bar stops it without losing right answers; but not steadily: four such lots asked from 40 starts answered 4, 9, 14 and 19, where plain lots
answered 34 to 40. A row of like houses with one's own garden made over since the photo: 7 of 80 wrong before the lead had to be a share of the peak, 0 of 450 after. IT STANDS DOWN on a photo from before the house, beds that repeat, much plain lawn, one's own drive newer
than the photo, and often on wooded lots.
RUNS: op2 (second lot, made=gb0) and op1 (first lot, made=hb0). Standing down is the likeliest answer, above all on the second lot (SPECULATION).
THE FIRST REAL RUNS (2026-12-26; op2 51922114209, op1 51923468667; five photos a lot: the one the map was traced on, NAIP of 2024, 2022, 2020, 2018). HARD:
- SECOND LOT (wooded; 27,688 sq ft of ground in the walks' picture, 17% under trees): NOT TOLD. 0 of 40 answers on each of the five photos; the best place stood 4.8 to 5.5 spreads over the rest where 9 to 10 is usual for a right one, and its lead was next to nothing. Not a bar set a little too high.
- FIRST LOT (open; 34,978 sq ft, 9% under trees): PASS BY THE RULE, AND NOT BELIEVED YET, for the reasons it says itself. The photo traced on: 37 of 40, a place 50 ft out 1.1 / 1.3 / 1.6 ft off (50 / 80 / worst), but the common shift taken out is 4.8 ft. NAIP: 30, 32, 22 and 40 answers, common
  shifts 3.3, 2.0, 4.8 and 2.7 ft; no answer sure and over 5 ft out on any photo by itself. With the photo chosen start by start, one of 40 is 5.8 ft out: FAILS so. The photos put the lot 2.5 to 4.9 ft from where the traced one does. SIZE: 1.4 to 3.3% off in the middle on every photo.
- SCAN-PLAN 22 had NAIP against the lidar on that lot with no walk in it: 2022 0.8 m (2.7 ft), 2020 2.9 m (9.5 ft), 2018 0.7 m (2.3 ft, not sure). So long and different common shifts are what the photos themselves are like; whether they are THESE shifts is not told by lengths.
THE QUESTION ASKED WITH NO WALK IN IT (scan/tools/on-photo-check.mjs, run after the match, which never sees it): how far each photo stands from the lidar by the lidar's own ground brightness, patch by patch (register.js) or the whole frame at once with its quarters for an error (align.js), and
how far the photos stand from one another. WRITTEN BEFORE ITS RUN (op3, first lot): for a photo where that check is sure, the match is the TRUE place if the two differ by 2 ft or less, WRONG if by more than 4 ft, between them NOT TOLD; where the check is not sure it says nothing. The lot's word is the
traced photo's own if the check is sure of it, else that of most of the photos it is sure of. The size is signed now: the same sign on every photo would be the corners' laying's size, not the match's.
RESULT OF THAT CHECK (op3, 51925580270, HARD): NOT TOLD. It was sure of one photo against the lidar (NAIP 2018), and there the match differs from it by 2.3 ft, between the two bars; on the traced photo it was not sure. Photo on photo, with neither walk nor lidar, where it was sure: the
traced and 2022 differ from the match by 1.9 ft, 2022 and 2018 by 0.8, 2024 and 2022 by 2.0, 2022 and 2020 by 11.7 (2020 fits nothing, there or in SCAN-PLAN 22). So four photos tell one story to 2 ft. THE SIZE HAS ONE SIGN: on every photo the lot is SMALLER than the corners laid it, by 2.0, 1.6, 2.7, 3.3
and 1.3%. The phone by itself has it 3.5 to 4.3% smaller than the corners do (6.72 b).
THE LIDAR'S OWN GROUND BRIGHTNESS ASKED AS IF IT WERE ONE MORE PHOTO (never taken, never beside a PASS). The corners laid the walks on this very lidar, and the walks' picture holds nothing of it; so what the match answers there is how far off and how much too large the LAYING BY CORNERS is, and what
is left between a photo and that is the photo's own. WRITTEN BEFORE ITS RUN (op4, first lot; op5, second): told where 32 of the 40 starts put the middle within 2 ft of one another, sure or not. Then: a size 1% or more off with 60 in 100 of those starts on one side of 0.5% says the corners laid the lot too
large (or small) by that; within 0.5% says they did not and the size on the photos is the photos' or the match's. A shift over 2 ft says the same of the place. A photo's match is TRUE where the lidar's own answer, less what the photo stands off the lidar with no walk in it, is within 2 ft. Nothing is
changed in the live laying on this one test: it would ask for a cause (SPECULATION: marks set a little inside what the lidar calls the roof's edge stretch the walk).
RESULT (op4, 51929425278, first lot; HARD): THE MATCH IS TRUE THERE, AND THE LAYING BY CORNERS IS A LITTLE TOO LARGE.
- The lidar's own brightness: all 40 starts put the middle within 2 ft of one another (24 of them sure), 2.0 ft from the corners' laying, turned 0.5 degree, the lot 1.2% smaller on it than the corners have it (1.0 to 1.4). By the rule: told; TOO LARGE BY 1.2%; the place is at the bar, not over it.
- Less that, the walks' match and the photo-on-lidar check with no walk in it (sure now that it is given the ground round the lot as well) differ by 0.9, 0.9, 1.2 and 1.5 ft on the four NAIP photos: TRUE on all four. Between NAIP photos, with neither: 0.2 to 3.5 ft.
- The traced photo: NOT TOLD by itself. The check with no walk is worth nothing on it (it is "sure" of places 12 to 59 ft off that contradict each other: register.js's own word is not to be believed there); through NAIP 2022 it differs from the match by 2.2 ft.
- THE SAME 1% WAS IN SCAN-PLAN'S PAIRS OF CORNERS (run 483): 23.0 and 88.7 ft by the lidar's corners were 22 to 22.5 and 87.5 to 88 on the photo. So the lidar's corners stand some 6 in outside the roof's at either end (the likely cause; SPECULATION until the corner step is measured by itself), and the walk is stretched to reach
  them. The phone's own size is then some 2.3 to 3.1% small on that lot, not 3.5 to 4.3.
- The chosen-start-by-start line still FAILS (one of 40 is 5.8 ft out), and the lot's word stays: a pass on an open lot, bench only.
AND A THING THAT IS NOT THE WALKS': by the walks' match the photos stand 3.3 to 6.7 ft from the lidar, the three newest-and-best NAIP within 2 ft of one another. The shade map moves the lidar out of its survey frame (NAD83) into the web map's, 4.0 ft here (public/shade/datum.js; borne out on 14 lots, H107). NAIP is kept in NAD83
too, and nothing in this repository moves it. If that is it (SPECULATION, WRITTEN BEFORE op6), NAIP moved as the lidar was comes to within 2 ft of the lidar on at least three of the four photos, and moved the other way goes farther off. NAIP is read by the shade map (public/shade/naip.js: is a tree green) and by this pipeline
(naip-squares.mjs), square by square.
RESULT (op5, 51932436021, second lot; HARD): NOT TOLD, 0 of 40 on every photo and on the lidar's own brightness, whose best places scatter (13 of 40 together, 14.5 ft off). So on the wooded lot the corners' size and place cannot be checked this way; it says nothing for or against them.

### 6.75 A walk the map's update leaves with no place, looked for by its photos among the walks that stand (2026-12-26; word `photoplace`, OFF; scan/tools/photo_place.py; S12 task `later`; one built it, two tried to break it, one mended it)
WHAT IT IS FOR: "the second day" of 6.74. Once a map has a reference, a walk with no agreeing corner gets no place in the update. Such a walk is now looked for, whole, among the photos of the walks that stand, and those are HELD STILL.
WHAT IS BUILT. In the update (S4, `new: join,photoplace`) between where the reference puts each walk and the laying (lay-walks.sh). A walk that has a place today, by the reference or by its own corners, is not asked and not touched.
- The look is second_look.py's: its picking by likeness, its matcher (photo_ties.py), its bars, its check by walks that stand asked as if they did not. No second matcher, and no bar made easier.
- The standing walks' photos and paths go on the map through their own windows, moment by moment. None of their files is written.
- THE PLACE IS THERE FOR THE LAYING AND FOR NOTHING ELSE. Found: an onref.json of its own, `by` "its photos, on the walks that stand", and into the usual laying. If the laying does not take the walk that night, lay-walks.sh takes the place away again (onref-photos.json, on that machine alone) and says
  which: the laying took nothing, or was believed and does not bear the place out. So nothing downstream ever reads a place the photos alone gave: no wall, ground, plant, open sky, light solve, page, reference. Of a walk laid in part only that part has a place; the rest says none
  (walk_graph.py as_today). A walk found and not laid is not marked "none": it is tried again when its map is next made.
- Refused: no file, and one line of the log with the reason.
- Who stands: walks by the reference or laid together, so also one that itself came by its photos ONCE IT IS LAID (the owner: "each walk builds upon the others that came before it"); never one that only this look has placed.
- Under three walks that stand nothing is done, for nothing can be checked. SO A LOT WITH NO LIDAR AND ONE OR TWO WALKS IS NOT CURED BY THIS.
CHOICES, MADE BEFORE ANY REAL RUN (the numbers are chosen, not measured on real walks):
- A stretch is placed only within 30 m (98 ft) walked of a photo tie that says so, and only where it says 3 ft or less of itself at 95 in 100; the rest has no place. Under 20% of the walk placed: refused.
- NO ONE WALK MAY CARRY IT: each walk that stands, holds a third of its ties and was not found again in the check is asked by name; if it does not come back, the place must stand without it, within 1.5 ft of where it was.
- ITS SIZE is that of the walks that stand (the corners made one lot 3 to 4% larger than the phone has it, 6.72 b; a 4% size error is 2 ft at 50 ft). One of its own only where its ties tell it: over 45 ft, sure to 0.75% whichever fifth of the time is left out, 3% or more from theirs and three
  times its own doubt, and all bars passed again at that size. Over 6%: refused. Where its ties cannot tell, its size is said to be sure to 1.5% and not 0.5.
HARD, MADE-UP YARDS ONLY (2026-12-26; 50 / 80 / 95% in from where the walk truly was, nothing taken out; the map 4% larger than the phone's metres):
- The self-test, the real matcher: a lost walk whose corners are marked 10 ft wrong 8.6 / 13.4 / 22.4 in, the same place said with its corners taken away, with the phone's own size 17.2 / 21.5 / 26.1; one with no trail and 4% long in itself: its size found to 0.8%, 9.8 / 15.3 / 20.8; every file of
  the walks that stand unchanged to the byte; photos of its first half alone: placed for 24% of its walking; a walk of another lot with one thing 39 ft through like one here, and one of another lot altogether: refused; tied to one walk alone 7.9 / 10.8 / 12.9, that one 5 ft wrong: refused; four left out in turn: 4 of 4, 5.9 / 11.8 / 18.0.
- PATHS THAT BEND 1.7 TIMES AS MUCH, the real matcher, 12 askings: 8 placed, three of them for under half of the walk; the longest piece over 3 ft off 40 ft walked in a row; one of the 8 says too little of itself (1.2 times). Before the 3 ft and the doubled wander four of nine placed on such yards had pieces of 40 to 100 ft over 3 ft.
  A quick stand-in for the matcher, 36 askings each: 27, 23 and 11 placed at 1, 1.7 and 2.5 times the bend, for 100, 62 and 61% of the walk in the middle; one piece of 50 ft over 3 ft in all. SO WHAT A HARD BEND COSTS IS REACH.
- ONE OF FOUR THAT STAND 4 TO 5 ft WRONG, the stand-in, 128 askings: without the asking by name 24 placed, one of them 3.8 ft wrong all along, 14 of its 19 bunches with the wrong walk, which the check never asked; with it 21, none wrong in its middle, one with 90 ft in a row over 3 ft. (Measured with the 3 ft and the doubled wander off, to see this step alone; with them on 8 of 128 were placed and none wrong: a map with one walk that far out mostly gets NOTHING from this.)
- INTO THE USUAL LAYING, five walks laid within an inch and the sixth put by its photos: 0.3 to 1.5 ft out it is laid, 1 to 2 in from the truth. The others then move 1 to 3.3 in in the middle by today's laying, and 0.0 WITH `join`, which is why the two words go together. Put within an inch the laying finds nothing to better
  and takes nothing, and the walk has no place that night. 5.5 ft out or more it is left out (it kept its wrong place before this).
- THE WORD OFF, turned back, or on with no walk lost: lay-walks.sh asks its tools exactly what it asked before (scan/test/lay-pick.test.js).
THE BENCH, LEAVE ONE OUT (S12 `later`): each walk as if it were lost, every corner hidden, among the others where a control laying has them; once with its own trail heard, once with it hidden (a walk with no trail has one go and is counted in both). Judged every 10 ft walked against the control's place for it, IN THE MAP'S OWN FRAME: no turn, shift
or size taken out. And walks of the OTHER lot asked of this one, no trail. It prints every bar below with its number and pass / NO / NOT TOLD, so nobody reads the rule off the lines afterwards, and takes the inches by the lot. A missing pack or a walk with no pictures is VOID: with the other lot's pack missing, every walk of it was once "refused, rightly".
THE PASS RULE, SECOND FORM, WRITTEN BEFORE ANY REAL RUN (by one who had seen bu2k0 and bu1k1, 6.72 b). The first form was fooled on paper: it passed one walk of five 34 in out all along; two fifths of a walk 40 ft out; five walks each placed for a fifth; the four walks the first lot's control left alone, 7.5 ft out.
JUDGED is a walk the control MOVED ITSELF over 100 ft or more. What it left as the corners had it is no yardstick: it is in bar a alone, and never counted as placed.
FAILS AT ONCE, on either lot and in any arm:
  a. any walk, or stretch between two losses of its place, over 3 ft wrong in its middle; or any piece over 3 ft wrong for 50 ft walked in a row, or over 8 ft for 20 ft. (Where the control left it: over 8 ft in the middle, or for 50 ft in a row);
  b. any walk of the other lot placed. Told only with three or more refused after a look in earnest: 40 photos with marks, and the check by standing walks passed in that same look. It counts for those walks alone that their own lot's run could place: read the two runs side by side.
PASSES when none of that, and in EACH arm:
  1. all judged walks but one have half or more of what the control moved placed, and 60% of all of it is;
  2. over 100 spots or more of three walks or more: second lot within 8 in at 50 and 15 at 80, each walk's own middle within 15; first lot 12, 24 and 24; and each walk's own 95 in 100 within 3 ft;
  3. the sizes within 1% of the control's in the middle, none over 2%;
  4. what a walk says of itself (none may say over 3 ft) holds the true 95 in 100 on all but one walk a lot.
Bar 1 alone missed: it stays off for want of REACH and not of right places. Any other bar missed: FAILS. A bar with too little to go by, or a run cut into pieces (ask=, minutes=): NOT TOLD, which is not a pass.
Then, before the live map, 5: the word off is byte for byte the same (above); and on each lot `lay start=live new=join`, then the same with `lose=<walk> was=<that run> new=join+photoplace` (that walk's place, laid file and corners taken away on that machine): the walk is laid, no other one's middle moves over half an inch,
and `make` on the two graphs loses no wall. (Without join the half inch cannot be met even by a perfect place: 1 to 3.3 in, above.)
WHAT STILL FOOLS THE RULE. A piece under 50 ft and under 8 ft out. A walk wrong only where the control has it as the corners had it: it is said, and nothing more. If under three of the first lot's walks are judged that lot is NOT TOLD. The control itself: a laying and not a tape, laid with the walk among the others, so
they are bent a little towards it (easier); a fault of the corners that all share is in both. The check asks standing walks by paths already bent straight (easier than a lost one's). Every walk here is of the same weeks: nothing is told of another season, or of a yard made over. Both lots were looked at while the look by photos was made.
WHAT STILL FOOLS THE LOOK (made-up, the stand-in matcher): another lot with a thing 60 ft through, or a fence of 60 to 90 ft, mark for mark like one here: a walk with no trail was put 20 to 70 ft wrong, 4 of 8 and 1 of 8 times. No bar was made for it: the laying is then what leaves the walk out.
EXPECTED (SPECULATION): the second lot near its bars. The first lot likelier NOT TOLD, or off for want of reach, than a pass: its control left 4 of 8 walks as the corners had them, and its walks bend more.
IF IT PASSES: first by hand on one update (`new: join,photoplace`; `join` is itself off and waits for a new walk, 6.70, and this would be its trial too), and by default only once a real lost walk has been laid so and looked at. The way back: TUNE_OLD=photoplace, or leaving the word out; what a night has LAID stays laid.
RUNS: second lot `later graph=lv20 other=<the first lot's pack>:<its ten walks>`; first lot `later graph=lv11 other=<the second lot's pack>:<its five>`, with its ten walks named; pack: the lot's own. ask=<walk>+<walk> asks for some among the same others, for a look; its rule is NOT TOLD.
RESULT, SECOND LOT (pp2, 51958898119, 2026-12-26; HARD): STAYS OFF, FOR WANT OF REACH AND NOT OF RIGHT PLACES. 4 of 5 walks placed in both arms, 3.5 / 8.2 / 14.8 in from the control's place (369 spots, nothing taken out), none over 3 ft, sizes within 0.2%, 10 of 10 walks of the other lot refused after a look in earnest. But 46% of the
walking the control moved, where 60 was asked, and 2 of 5 walks for half or more: 100, 89, 49 and 21% of the four, and 1796846156385 refused at 19% with 31 and 11 bunches of ties. WHAT STOPS IT IS ITS OWN WORD: what lies over 3 ft of doubt gets no place, and what it says of itself is 1.7 to 3 times what is true (true over said 0.3 to 0.6).
The word was made wide on made-up yards whose paths bend 1.7 times.
SO THE WORD IS MEASURED (photo_place.py reach, reached: every spot of a placed stretch that was given no place, with the place it would have had, against the control's; nothing is placed by it). WRITTEN BEFORE THAT RUN: the word is multiplied by one number, 0.80, 0.65, 0.50, 0.40 or 0.30, CHOSEN ON THE SECOND LOT ALONE: the largest with which 60% of the
walking the control moved is placed (98 ft walked from a tie as now, or 197 if that is not enough), and with which still every walk's true 95 in 100 is within what it says, none of it is over 3 ft for 50 ft in a row, and all of it together is within 8 and 15 in at 50 and 80. None does: the word stays and photoplace is off for want of reach.
The second lot is then no proof of it, for it was chosen there. THE FIRST LOT IS THE PROOF, by the rule above, unchanged, not looked at before (its run at the wide word was called off as it began). If that says NOT TOLD, it waits for a new walk.
THE WORD MEASURED (pq2, 51976883131, second lot; HARD): of 644 spots of placed stretches, none is farther off than it was said to be. Said 0 to 2 ft: 0.2 / 0.4 / 1.0 ft off (50 / 80 / 95); 2 to 3: 0.7 / 1.1 / 1.3; 3 to 4: 0.4 / 0.8 / 1.1; 4 to 6: 0.8 / 1.1 / 1.4; 6 to 9: 0.8 / 1.0 / 1.4; over 9: 0.8 / 0.9 / 1.7. So on this lot the error hardly
grows with the metres walked from a tie, where the terms have it grow without end; the largest of them is the wander of the phone's turning.
BY THE RULE: 0.40 of the word and 197 ft from a tie: 60% of that walking, 4.8 / 10.1 / 15.6 in off, none over 3 ft in a row, true over said 0.4 to 0.6 (at 98 ft no number gives 60%: 53% at best). TAKEN (WORD, REACH in photo_place.py). MIND: on the made-up yards 0.40 is too little: a walk there says 1.6 ft and is 2.1. If the first lot's walks bend as those do, bar 4 will
say so. (It did, below: both numbers are put back.)
RESULT, FIRST LOT, THE PROOF (pq1, 51986799811, 2026-12-26; HARD): FAILS, by bars a, 2 and 4, in both arms. 9 of 10 walks placed, 75% of the walking the control moved (reach: pass), sizes within 0.6% (pass), 5 of 5 walks of the other lot refused after a look in earnest (pass), 8.2 / 15.3 in at 50 / 80. But walk 1795807198787 has 27% of itself over 3 ft off,
210 ft of it in a row, 7.7 ft at 95 in 100 where it says 2.6; and three walks say too little of themselves where one may.
WHY (HARD): the number chosen on the second lot does not hold here. Of 206 spots of stretches it could place, the 23 it called over 2 ft (over 5 at the whole word) were 4.9 to 7.5 ft off in the middle, nearly all of the bad piece; the 183 it called under 2 ft were 0.6 / 1.1 / 2.0 ft off (50 / 80 / 95). So it knows WHICH spots are poor, and the
whole word was the true one for this walk. Counted over the same spots: at the whole word and 98 ft, nothing over 3 ft, 5.2 / 8.9 / 9.5 in, and 5% of the walking placed; at 0.64 of it 49%, 7.1 / 12.8 / 19.0 in, nothing over 3 ft; at 0.40 and 98 ft still 70 ft in a row over.
So one number for every walk cannot serve: one lot's walks hold their line far from a tie and the other's do not. NO NUMBER GIVES BOTH LOTS THEIR REACH AND THEIR PLACES (0.64 misses the 60% on both), and one picked now, with both lots looked at, would have no proof.
PUT BACK: WORD 1, REACH 30 m (98 ft). photoplace STAYS OFF; bar 5 is not run. WHAT WOULD CHANGE IT (SPECULATION): a walk's wander measured from its OWN ties (how far those of one minute stand from those of another once it is laid whole), and more of its photos asked where it has none. To be proved on a walk nobody has looked at: a new one.
THE CAUSE ASKED FURTHER (photo_place.py along, lines WHY; measures only). A photo tie counts for a place only within 4 ft of it, so where a walk bends farther its own true ties are thrown out as wrong ones, and a stretch 5 to 8 ft out may be one whose ties SAID so, or one with no tie at all. WRITTEN BEFORE ITS RUN (py1, first lot, its ten walks):
of the spots over 3 ft off, all walks together, KNOWN if half or more have, within 15 s, no agreeing tie but two or more bunches of one mind for another place, and moved as they say half of those come within 2 ft: then the cure is to let the walk bend by its ties. UNKNOWN if half or more have no tie of any kind near: then only a truer word of doubt, or
more photos asked there, can help. Else BOTH, and said by how much. The spots within 3 ft are counted alike beside them: a sign that is as common there tells nothing.
RESULT (py1, 52008726810, 2026-12-26; HARD, but of ONE walk: all 25 spots over 3 ft are 1795807198787's): BOTH, nearer KNOWN. 14 of the 25 have no agreeing tie within 15 s and two or more bunches of one mind for another place (over half, as asked); moved as those say, 6.3 / 7.3 ft off becomes 3.0 / 3.9: closer, not within the 2 ft asked.
2 of 25 have no tie at all, so NOT UNKNOWN; 3 have an agreeing one. The photos were there: 27 with marks within 15 s in the middle.
THE SIGN (HARD): only ties that say another place: 20 of the 25 bad spots, 1 of the 228 good ones (four walks). So the look threw out the very ties that knew the spot was wrong, and said nothing of it. What it said of itself there came mostly from its turning (4.7 ft of it in the middle, 0.2 to 1.1 elsewhere): the walk's heading bends.
WHAT FOLLOWS, TWO STEPS, WRITTEN BEFORE EITHER IS BUILT. (i) A spot whose near ties all say another place gets no place. (ii) A stretch is not laid as one stiff piece: it bends as much as a phone is known to wander, held by its ties, those near the bent place let in again round by round; and what is left unsure after that is its word of doubt, in place of the
terms added up by hand. ITS NUMBERS ARE SET ON MADE-UP YARDS AND ON HOW PHONES WANDER, NEVER ON WHICH OF THEM PASSES HERE; one set for both lots. Judged by the pass rule above, unchanged, on both lots with the walks of the other lot asked. Both lots have been looked at, so a pass makes it a candidate only: it goes live after a walk not yet made
is lost on purpose and found. If it fails on either lot by bar a, b, 2, 3 or 4 it is not tried again with other numbers.
BUILT (2026-12-27; scan/tools/path_bend.py, asked by photo_place.py; the word bends with photoplace, OFF; off, every file is byte for byte what it was). A chain of moments 5 s apart, each a shift and a turn of its own, ONE size; the phone's wander (twice photo_ties.py jury's, as before) alone lets neighbours differ; ties let in round by round from where
they agree with the stiff piece. The doubt is the solve's own, and more: how far the path would move without any one walk, without any one thing up to 45 ft wide, or were what was thrown out right.
HARD, MADE-UP YARDS ONLY, seeds the makers had not seen (a checker's own ten yards; a stand-in for the matcher; the same ties both ways; in off at 50 / 80 / 95): a bend of 1: stiff 7.5 / 13.5 / 20.7, bent 2.0 / 3.2 / 5.0; 1.7: stiff 9 / 19 / 27, bent 2.9 / 4.9 / 7.5; 2.5 (five yards): stiff 9.6 / 18.1 / 27.1, bent 4.1 / 7.2 / 11.4. Reach a little more
than stiff's at every bend. No clean walk placed over 3 ft wrong or saying too little.
WHAT DRAGS IT (HARD, the same yards): one standing walk 2.5 to 4 ft wrong: 0 of 128 (stiff 2 of 119). 40 s of false ties 3 to 5 ft off: 10 of 324 (stiff 9 of 256). A walk of another lot: never where stiff refuses. TIES THAT GO WRONG LITTLE BY LITTLE, which no one had thought to try before the checker: 10 of 58, stiff 3 of 50; and the bench cannot show it
where the control has the same drift. WHERE THE STANDING WALKS' FILES GIVE NO SURENESS it places a third of what stiff does: count them before reading a run.
A FAULT OF PHOTOPLACE ITSELF, found on the way: a walk its photos place well is thrown out by the laying, which asks to better it (0 of 7 bent starts laid). With the word bends such a start is asked whether it is BORNE OUT where it stands (walk_graph.py came, borne_out). For the stiff way it is left as it was.
RUNS: `later new=bends`, one go for both ways: qy1 the first lot, qy2 the second, each with the other's walks asked. If both pass, bar 5 (`lay lose=`), which `later` cannot tell.
EXPECTED (SPECULATION, written while qy1 (52055326704) runs, nothing of it seen): the first lot's control (lv11) moved 48% of the walking and left the rest where the corners had it, so about half of what stands there gives no sureness: bent likely misses bar 1 (reach) there, and should pass a, 2, 3 and 4. The second lot (qy2, 52055356463), whose control moved most, is where it can pass.
A miss of bar 1 alone on the first lot is want of reach; the cure is then a sureness MEASURED for what the laying leaves where it was, not a smaller one written in.
RESULT, FIRST LOT (qy1, 52055326704, 2026-12-27; HARD; the control moved 5 of the 10 walks itself over 100 ft). STIFF at the whole word: STAYS OFF for want of reach (4% of that walking, 2 walks). BENT, as the run printed it: FAILS, by bar 4 (2 walks say too little of themselves where one may) and bar 1.
BENT, what it measured where the control moved the walk itself: 145 spots, 3.2 / 5.7 / 7.5 in off (50 / 80 / 95), none over 3 ft, the worst walk's middle 4.3 in; sizes within 0.3%; 5 of 5 walks of the other lot refused (each for want of any tie). Walk 1795807198787, whose stiff place was 7 ft out over 210 ft: 2.5 / 4.0 / 5.6 in. Reach: 44% of that walking and
3 of 5 walks with its trail, 17% and 1 of 5 with it hidden, where 60% and 4 are asked: NO in both arms.
THE RUN'S BAR 4 WAS NOT THE RULE'S (read 2026-12-27 AFTER the first lot's figures were seen and BEFORE the second lot's, so weigh it as such). The rule: what the control left as the corners had it "is no yardstick: it is in bar a alone". The code counted it in bar 4 too, both written in one commit. Both walks that failed did so on such spots only:
1795557888788 (none of its 24 spots moved by the control; 20.4 / 33.2 / 37.7 in from the corners' place) and 1795728472189 (13 of its 59; 95% 69.8 in with them, 7.9 or less without). Read by the rule's words bar 4 holds (0 walks) and the first lot is STAYS OFF, FOR WANT OF REACH. The code now follows the words and prints the other count beside it.
No earlier verdict changes: pq1 failed by a and 2 as well, and pp2, pq2 and py1 had none short by either count. Which of the two is out at those spots, the corners or the bent place, is NOT KNOWN: stiff and bent say much the same there (20.4 / 29.3 / 35.8 in), but by the same ties.
THE WANT OF REACH IS NOT SURENESS ALONE (HARD): 76 of the 206 spots it had a place for and gave none said 1 to 2 ft of themselves and were 0.2 / 0.5 / 0.7 ft off. What kept them out is the guard "no trail of its own bears it out, and as one stiff piece it would have a place for so little". With the guard away and the word as it is, 48% would be placed: still short of 60.
RESULT, SECOND LOT (qy2, 52055356463, 2026-12-27; HARD; the control moved all 5 walks itself). BOTH WAYS STAY OFF, FOR WANT OF REACH AND NOT OF RIGHT PLACES; bars a, b, 2, 3 and 4 pass in both arms, bar 4 with none short by either count. The same ties, stiff and bent (in off at 50 / 80 / 95 where the control moved them; share of that walking placed):
stiff 3.1 / 6.9 / 14.1, 39% (314 spots); bent 2.0 / 4.1 / 8.1, 38% (302 spots). The worst walk's own middle 6.2 and 2.6. 10 of 10 walks of the other lot refused (each for want of any tie). So here too the bend mends the places (by about 40%) and adds no reach. The guess written beforehand, that this lot is where it could pass, was wrong.
BY THE RULE: a candidate on neither lot, bar 5 is not run, both words stay OFF. Failed by none of a, b, 2, 3, 4 on either lot, so the way is not closed.
WHERE THE REACH IS LOST (HARD, second lot): of the spots it had a place for, 178 of 235 (1796674435810), 80 of 104 (1796846156385) and 137 of 221 (1796247961444) have NO photo tie of any kind within 15 s, though the photos with marks are there (27 in the middle); on the two walks placed well 19 of 112 and 22 of 125. No spot had only ties saying
another place. Whether no standing walk ever looked at what those photos show, or one did and the photos were not matched or not asked, IS NOT KNOWN: the first cannot be cured by any matcher, the second can. That is the next thing to measure, before anything is built.
WHY A SPOT HAS NO TIE, THE MEASURE, WRITTEN BEFORE IT IS BUILT OR RUN (2026-12-27; photo_place.py's bench, lines NO TIE; it places nothing and changes no verdict). What is known from the code: a stretch that has a place is never asked again, and at its place it is asked at most 4,000 pairs (second_look.py AT_PLACE), spread evenly, whether it is
1 minute long or 20 (1796674435810: 19.8 min, 4,000 asked). Against that: every photo was also held against the 24 likeliest and 6 by lot with no place known. Judged are all spots 10 ft apart the control moved itself with no agreeing tie within 15 s, the lost walk's photos lying WHERE THE CONTROL HAS THEM (for this measure alone). Each spot is one of:
  ALONE: no photo of it within 15 s has a partner, a photo of a walk that stands which by the usual laying's own bars (what lies 10 ft before them within 15 ft, ways within 55 degrees) should be compared with it. Said beside it: how many still have none at twice the distance and 75 degrees;
  NOT ASKED: it has partners, and fewer than half of its pairs (six a photo and walk, as the usual laying) were ever asked;
  ASKED, NO MATCH: half or more were asked, and none made a tie; THROWN OUT: a tie was made and a later sieve (its own doubt, the depths, the jury, the place) took it.
Then all those pairs are asked, no cap, and it is counted how many of the spots would have a tie within 4 ft of the control's place, and what share of the walking then lies within 98 ft walked of one.
WHAT IS DONE WITH IT, by lot, of the untied spots all together: half or more would be tied if asked: THE ASKING is the cause, and the cure is to ask a placed stretch again along its own place, all its pairs, judged by the pass rule above, unchanged. Half or more ALONE: no photo of these walks can help; the reach is then the phone's own wander or a new walk's,
and both words stay off, bar 1 not softened for it. Half or more ASKED, NO MATCH: the matcher's. None of these: MIXED, said by how much, and the asking is mended only if it would bring that lot to bar 1's 60%.
ADDED BEFORE THE RUN, WHEN IT WAS BUILT (2026-12-27; word `new=notie`, photo_place.py no_tie, no_ties): the rule above has a hole, found by two reviewers on made-up yards. "Would be tied if asked" also counts spots that ALREADY had a tie by the control's place (there the look's own place is off, not the asking: one yard said THE ASKING with no pair left
to ask), and spots in stretches with NO place, which the cure it names never asks. The rule's word stands as written; beside it the log splits the would-be spots three ways, and THE CURE IS BUILT FOR A LOT ONLY IF THE THIRD, those that are neither, is half or more of the untied, or if asking the placed stretches alone brings the walking within 98 ft of a tie
to 60%. Many already tied by the control's place: the place is what to mend. Many in stretches with no place: how a stretch comes by its first place is. NOT ASKED is not the 4,000 alone either: the look picks from the lost photo's side only, the rule from both, so a stretch asked in full still leaves 14 to 37% of spots under half (with 30 to 46% of their pairs; made-up
yards); well under that share is the 4,000 or a stretch never asked. The self-test passes; without the word every line and kept file is the same as before it.
RESULT, SECOND LOT (52090815902, nty2; HARD): MIXED, AND IT IS NOT THE ASKING. 433 of 797 spots untied: ALONE 10% (all on one walk, 30 of its 42 with no photo of its own), NOT ASKED 50%, ASKED, NO MATCH 38%, THROWN OUT 2%. With every pair asked only 19 of them (4%) would be tied. The walk this measure was built for, 1796674435810, had 9,123 more pairs compared, and
not one of its 178 untied spots got a tie: my guess that its 4,000 pairs were what held it back was WRONG. So for nearly nine in ten a standing walk's photo from about there, looking about that way, was there, was compared, and the matcher made nothing of it that agrees with the control. By the letter the asking may still be mended (within 98 ft of a tie: 65% of
the walking before, 70% then, over the 60 asked), but the lot was over 60 before it, so that clause tells nothing; what it would give is 49 to 61% on one walk and 51 to 63% on another, for some minutes of a runner. NOT KNOWN: whether the two photos show the same things at all (the pairs are picked by where the phone stood and looked, not by what is seen
past a tree), and whether the control's own place is right there (it is judged within 4 ft).
RESULT, FIRST LOT (52090896434, nty1; HARD): MIXED AS WELL, AND A DIFFERENT TROUBLE. 89 of 331 spots untied (27%, against 54% on the second lot): ALONE 0%, NOT ASKED 20%, ASKED, NO MATCH 38%, THROWN OUT 42%. With every pair asked 30 would be tied, 21 of them had such a tie already (one walk, 1795807198787, whose stiff place was off, which the bend mends), so 9,
10% of the untied, are the asking's. And 98% of the walking lies within 98 ft walked of a tie as it is: HERE THE PHOTOS REACH, and what keeps the walks out is the bars and the doubt. By qy1's bent figures, of 206 spots given no place 160 said 1 to 3 ft of themselves and were 1.4 ft off or less at 95 in 100; most of those walks were refused for want of a trail that bears them out.
READ TOGETHER: the asking is not the cause on either lot. It is not built alone (what it gives: 49 to 61% and 51 to 63% of the walking near a tie on two walks of the second lot); if a new matcher goes in it is asked of all the pairs too. Second lot: the matcher or the view (6.78). First lot: a surer word for a stretch with many ties and no trail to bear it out.
That guard is there because another lot with one like thing fooled the look on made-up yards; an easier word was tried once (pq1) and failed. SPECULATION: more and better spread ties (6.78) could stand in for the trail there.
NOT DONE: a walk found and not laid is looked for afresh at every update of its map, up to an hour. A walk marked `none` before this is not taken up again until PLACE_RULE is counted up or the map is asked to pool anew. What bends all the standing walks alike can still pass as the lost walk's own size, now only from 3% on.

### 6.78 Photos of two walks matched by a learned matcher (written 2026-12-27 before it is built or run)
WHY: 6.75's measure on the second lot: photos of the standing walks lie near nine in ten of a lost walk's untied spots, all their pairs were compared, and SIFT made nothing of them. SIFT is the only matcher ever tried between two walks here. The owner, 2026-12-25: the shape matching between walks "is weaker than it could be... Especially for the eventual live-placing AR."
WHAT IS CHANGED, AND NOTHING ELSE: which marks a photo has and which of them match (photo_ties.py marks and alike). The depth at a mark, the turn and shift (between), the bars on a tie, the doubt, the depths' word, the jury: as they are.
THE MATCHERS: only such as could go live. Code and weights both under a licence that allows it, read at their source and written here: LightGlue with ALIKED's marks, LightGlue with DISK's, XFeat (small enough for a phone, if it holds). Not SuperPoint's weights (not for commercial use). No model that brings its own code to run; weights fetched by a fixed address, held to
a fixed sha256, opened as numbers only. A free GitHub runner, no paid machine.
THE TRIAL (S12 task `match`, both lots; it places nothing): (U) the pairs of every spot 6.75's measure calls untied, the lost walk lying where the control has it, up to 12 pairs a spot, the nearest first; (T) pairs SIFT does tie, 300 a lot by lot; (X) pairs that cannot be of one place: photos of this lot against the other lot's, 1,500, and photos of this lot 100 ft or more apart, 1,500.
SIFT itself is an arm on the very same pairs.
RULE, for each matcher, both lots:
  1. NOT FOOLED: of X no more than 3 ties in the 3,000 of a lot, or no more than SIFT's own count there if that is more.
  2. TRUE: of its ties in U, 9 in 10 or more within 4 ft of the control's place, asked: 30 ties or more. Those that are not are said apart: how many of them agree with one another (the control may be what is off there); that is told and does not save the bar.
  3. NOT WORSE WHERE SIFT WORKS: of T, 8 in 10 or more tied, the middle one's place no more than 2 in from SIFT's.
  4. WORTH IT: of the untied spots that are not ALONE, a quarter or more get a tie within 4 ft on EACH lot, and the walking within 98 ft walked of a tie comes to 75% or more on each.
  5. IT CAN BE PAID FOR: a photo's marks and a pair's match timed on the runner; a lot's own pairs (6.75's count) in two hours or less, or in that when asked only where SIFT gave nothing.
All five on both lots: the matcher goes into `later` as a word (beside SIFT, asked where SIFT gave nothing), judged by 6.75's pass rule unchanged. 1 or 2 not passed: that matcher is closed. 4 not passed by any: the photos do not show the same things or not in a way that can be matched, and the reach has to come from elsewhere (the shapes, the wander, a new walk).
WHAT IT CANNOT TELL: whether a better reach helps a walk that is not lost; whether summer's leaf or snow is bridged (no such pair of walks on one lot is in it unless the days say so; the days between the two walks are said with each count).
AS BUILT (match_trial.py, S12 task `match`; written 2026-12-27 BEFORE ANY RUN ON A REAL WALK; the rule above is unchanged, this says how its words are read):
  - THE MATCHERS AND THEIR LICENCES, read at the source: LightGlue's code and weights Apache-2.0; ALIKED's repository, weights in it, BSD-3-Clause (its notice must go with an app); DISK's and XFeat's repositories, weights in them, Apache-2.0; kornia 0.9.2, which runs all of them, Apache-2.0. NOT READ: the licences of the pictures they were taught on; to be read before one goes in.
  - 1,024 marks a photo. A match counts from a score of 0.3 (ALIKED) or 0.5 (DISK, XFeat), set on public and made-up pictures: at the makers' own 0.1, DISK tied 4 of 12 pairs of two windows of ONE brick wall that share nothing, XFeat 6 to 8; at these none. SO BAR 1 CANNOT SEE A MATCHER FOOLED BY WHAT REPEATS (siding, fence panels, twin windows): only bar 2's wrong ties would hint at it.
  - NEAREST: by the usual laying's measure, how far apart the two stood and how far apart they looked. WITHIN 4 FT: and within 7 degrees, as 6.75 had it.
  - Bar 1 counts only pairs that were compared; more than 1 in 10 of a kind without marks, or more failed than the bar has room for: NOT TOLD. Anything not asked for want of time: NOT TOLD, never a pass.
  - Bar 4 AND SIFT: SIFT asked the same pairs gains some spots by the asking alone. The bar stands as written, and beside it is said how many of the matcher's spots SIFT does not gain. If a matcher passes and those are few, it is the asking that did it, and it is the asking that is tried in `later`, not the matcher.
  - Bar 5: 6.75's count takes each pair from both its ends; that count decides. "Only where SIFT gave nothing" is read as the pairs of the untied spots. Each pair asked once is said beside.
  - Bar 5 is a bar for DEVELOPMENT only (added 2026-12-27 while the first run was going, no result read; the bar itself is not changed). The owner the same day: the live app is to be light, about 10 cents a walk, no waiting of 2 hours or more, as much as can be on the phone (CLAUDE.md, WHAT THE LIVE APP MAY COST). So beside bar 5 is said what ONE NEW WALK would ask: its photos' marks once each (the phone could make those), and its pairs with the walks already standing. A matcher that passes here is not by that fit for the live app.
  - ALREADY KNOWN TO BE WEAK: on the first lot 98% of the walking is near a tie before anything is done, so only the quarter of its 89 spots can fail bar 4 there; and its ties may be too few for bar 2, which is then NOT TOLD.
MADE-UP YARD (HARD, of the code only): SIFT through the new door is SIFT to the bit; no tie in 2,929 pairs that cannot be of one place, for any of them; every tie of the untied spots within 4 ft. photo_ties.py asks another matcher only where match_trial.py put one: the laying, `later` and `photos` gave the same lines and files before and after.

RESULT, SECOND LOT (mt2, 52135351144, 2026-12-27, 130 min on a free runner; HARD; the first lot, mt1, was not yet run when this was written; it is below):
| of 1,174 pairs of the 395 untied spots that are not ALONE | SIFT | XFeat | ALIKED | DISK |
|---|---|---|---|---|
| 1. ties in 3,000 pairs that cannot be of one place | 0 | 0 | 0 | 0 |
| 2. ties of untied spots within 4 ft of the control | 2 of 2 | 188 of 191 | 257 of 260 | 196 of 196 |
| 3. of 300 pairs SIFT ties | 300 | 293, 0.3 in from SIFT's | 297, 0.3 in | 289, 0.3 in |
| 4. untied spots tied; walking within 98 ft of a tie (65% before) | 5 (1%); 65% | 300 (76%); 94% | 335 (85%); 96% | 255 (65%); 94% |
| ... of them not gained by SIFT on the same pairs | | 295 | 330 | 250 |
| 5. the lot's pairs from both ends; those of the untied spots alone | 0.2 h; 0.1 | 1.4 h; 0.6 | 5.0 h; 2.1 | 6.8 h; 3.1 |
| ms a photo; ms a pair (four processes) | 79; 8 | 18; 73 | 160; 247 | 648; 316 |
| the rule on this lot | the yardstick | PASSES | DOES NOT GO IN (bar 5) | DOES NOT GO IN (bar 5) |
SO THE VIEW WAS THERE AND SIFT WAS WHAT FAILED: 6.75's "asked, no match" is the matcher's, on this lot. A tie is worked out from the two photos and their depth with no word of where the control has the walk (photo_ties.py between), so 188 of 191 landing within 4 ft is not by its making. The days between the walks (0 to 6) make no difference to be seen.
MIND: the untied spots are by their choosing where SIFT failed, so its 1% says nothing of SIFT elsewhere; "the control" is the laying by SIFT's ties and the corners, not a tape; all walks are of one week, leaf off, no snow. Bar 1 cannot see a matcher fooled by what repeats, and bar 2 found 3 wrong ties in 191.
WHAT ONE NEW WALK WOULD ASK (worked out from the same times, not run): XFeat, a walk against four that stand, some 14,000 pairs: about 17 min of a four-core machine, and the marks of its photos some 10 s, which the phone could make. It grows with the walks that stand unless fewer pairs are asked. ALIKED the same way: about an hour.

RESULT, FIRST LOT (mt1, 52135448479, 2026-12-27, 146 min on a free runner; HARD; five walks have a place by the control and are judged):
| of 455 pairs of the 89 untied spots, none ALONE | SIFT | XFeat | ALIKED | DISK |
|---|---|---|---|---|
| 1. ties in 3,000 pairs that cannot be of one place | 0 | 0 | 0 | 0 |
| 2. ties of untied spots within 4 ft of the control | 14 of 15 | 88 of 92 (96%) | 101 of 107 (94%) | 83 of 85 (98%) |
| 3. of 300 pairs SIFT ties | 300 | 290, 0.6 in from SIFT's | 291, 0.4 in | 289, 0.4 in |
| 4. untied spots tied; walking within 98 ft of a tie (98% before) | 20 (22%); 98% | 67 (75%); 100% | 71 (80%); 100% | 62 (70%); 100% |
| ... of them not gained by SIFT on the same pairs | | 47 | 51 | 42 |
| 5. the lot's pairs from both ends; those of the untied spots alone | 0.2 h; 0.1 | 1.6 h; 0.4 | 5.9 h; 1.4 | 7.0 h; 1.9 |
| ms a photo; ms a pair (four processes) | 85; 8 | 22; 82 | 152; 306 | 719; 339 |
| the rule on this lot | the yardstick | PASSES | PASSES (bar 5 by the untied spots alone) | PASSES (the same) |
THE RULE ON BOTH LOTS: XFEAT PASSES ALL FIVE BARS ON BOTH AND GOES INTO `later` AS A WORD (6.79). ALIKED and DISK pass here and missed bar 5 on the second lot, so by the rule they do not go in; what they missed is time, not truth. DISK is the slowest and gains the least, so it has no case; ALIKED gains 335 spots to XFeat's 300 and 71 to 67, for three to four times the time.
MIND, OF THIS LOT: bar 2, which I had feared would be NOT TOLD here, was told (92 ties). SIFT gains 20 of the 89 by the asking alone, 19 of them in one walk (1795807198787), so XFeat's own share is 47, just over half, not three quarters. Before anything is done 98% of the walking is near a tie, so what is gained here is more ties, not reach. XFeat's 4 wrong ties agree with none of the others, and all 4 are with a walk the control left where the corners had it: whether the tie or the control is off there is NOT KNOWN. Of pairs 3 days apart 3 of 5 ties were right, too few to say anything of days.
WHAT ONE NEW WALK WOULD ASK HERE (worked out, not run): some 13,600 pairs a walk, about 19 min of a four-core machine by XFeat.

### 6.79 The light matcher (XFeat) beside SIFT in the look for a lost walk (written 2026-12-27, after the second lot's trial and BEFORE the first lot's was read; before it is built or run)
IT IS RUN ONLY IF XFeat passes 6.78 on the first lot too. If bar 2 is NOT TOLD there for want of 30 ties and nothing else is missed, that is not a pass, and the owner is told so before anything more is done.
WHAT IS BUILT (word `xfeat` of S12 `later`, with photoplace, OFF; off, every line and file is what it was):
  - WHERE IT IS ASKED: only where a place has been named (second_look.py near: the best place, and the next best alike, and the same in the check by walks that stand). Never in the look with no place known (blind): that is SIFT's as before.
  - WHICH PAIRS: those `near` would ask, with no limit of 4,000; SIFT first, XFeat only of a pair SIFT made no standing tie of. A pair has one tie at most.
  - NOTHING ELSE IS CHANGED: the depth, between(), the doubt, the jury, every bar, the bend, the word of doubt, the 98 ft. A tie says which matcher made it, and nothing reads that but the log.
  - The marks and matches are match_trial.py's own code and weights (1,024 marks, a score of 0.5), not a second copy.
HOW IT IS JUDGED: 6.75's pass rule, unchanged, both lots, both ways (stiff and bent), the other lot's walks asked with it as well. Beside it, on the same run: what SIFT alone gave (qy1, qy2 are that), the reach and places walk by walk, and the minutes one lost walk took.
  - Bar b (a walk of the other lot placed) and bar a (a place 3 ft wrong) are the ones to watch: more ties make every bar that counts bunches easier to pass, for wrong places as for right ones.
  - Both lots have been looked at, so a pass makes a candidate and no more: then bar 5 of 6.75, then a walk not yet made, lost on purpose and found.
  - If it fails by a, b, 2, 3 or 4 on either lot it is not tried again with other numbers. If reach alone is missed, the lines say by whom.

AS BUILT (2026-12-27, one built it, two tried to break it, one mended it; written BEFORE ANY RUN ON A REAL LOT; the rule above is unchanged):
  - photo_place.py's bench alone, word `xfeat`; second_look.py named(), match_trial.py Beside. The word off: every line but the minutes and every file the same as before (162 lines, 53 files; and 42, 28). The map's update and `lay` do not know the word: `lay` refuses it, the update says so and asks SIFT alone.
  - THE PURSE (6.75's cap on what a look may ask in all): it is charged at most 4,000 a place as before, though all pairs of the place are asked. Charged in full it would have ended the check by standing walks early and refused walks for want of it. What was asked beyond is counted in the log.
  - OUT OF TIME (290 min): the walk being asked and those after it are NOT TOLD, never judged on a part. A walk of the other lot not reached leaves bar b NOT TOLD and the other bars as measured: such a lot cannot pass.
  - ALSO NOT TOLD: more than 1 asking in 100 failed; more than 1 pair in 10 with a photo without marks; or more than 1 in 10 (and over three) of one walk's photos.
WHAT THE JUDGING CANNOT TELL, found before the runs:
  - BAR b SAYS NOTHING OF THE MATCHER FOR A WALK SIFT NAMES NO PLACE FOR, since the matcher is asked only where a place is named. In qy1 and qy2 every walk of the other lot was refused for want of any tie, so "put to none of them" is to be expected again, and the log says it under the bar. What there is of the matter: no tie by XFeat in 1,500 pairs with the other lot on
    either lot (6.78 bar 1), and the made-up yards below.
  - ONE LIKE THING ON TWO LOTS, made-up yards, a stand-in for the matcher: where SIFT itself names the place, a thing 49 ft through or more, or 60 ft or more of like fence, gets a strange walk placed about three times as often as without the word (17 -> 52 of 256 askings stiff, 13 -> 46 bent); at 26 to 45 ft never, of 256. 6.75 knew this weakness; dense ties widen it.
  - A THING MOVED about 3 ft while half of all else changed: placed wrong 2 -> 17 of 291 stiff, 0 -> 4 bent. So reach gained may hold places SIFT was right to refuse; a stiff FAIL by bar a at 3 to 3.5 ft may be that.
  - WHERE NOTHING WAS CHANGED: 280 askings with as many as 1 tie in 5 wrong: none placed wrong, with or without; 20 -> 36 of 84 placed.
THE PICTURES THEY WERE TAUGHT ON (read at the source 2026-12-27; a reading of the texts, not legal advice):
  - XFeat: code and weights in one Apache-2.0 repository, which allows an app. Taught on MegaDepth (Flickr photos that "come with their own licenses") and 20,000 COCO photos (Flickr; of COCO's train2017 69% are under a NonCommercial licence, by its own file; the 20,000 not opened). Its small LightGlue: what it was taught on is stated nowhere found; likely web photos and MegaDepth (INFERRED).
  - ALIKED is weaker there: its paper names the Aachen pictures, licensed non-commercial as a whole. DISK: MegaDepth.
  - WHETHER A PICTURE'S LICENCE REACHES THE WEIGHTS is settled by none of these texts, and the same question stands unanswered with XFeat's authors. So: free to use on the bench; BEFORE A PUBLIC APP it wants an answer, or the matcher taught again on pictures cleared for it (XFeat's training code is public, its LightGlue's settings are not). SIFT has no such question.
RUNS: `later new=bends+xfeat`, second lot graph=lv20, first lot graph=lv11, each with the other's walks.

RESULT, SECOND LOT (xf2 52183278319, 198 min, 2026-12-28 UTC; HARD): STAYS OFF, BOTH WAYS, FOR WANT OF REACH ALONE. No bar about right places is missed:
| | SIFT alone (qy2b) | with XFeat, stiff | bent |
|---|---|---|---|
| over 3 ft wrong (a) | 0 | 0 | 0 |
| judged walks half placed, asked 4 of 5 (1) | 2 | 2 | 2 |
| of their walking placed, asked 60% | 40% stiff, 38% bent | 32% | 26% |
| off the control, in at 50 / 80% (8 / 15) | 3.1 / 6.9; 2.0 / 4.1 | 4.0 / 7.0 | 2.3 / 4.7 |
| size, says too little | pass | pass | pass |
| the other lot's walks placed (b) | 0 | 0 of 10 (put to none of them) | the same |
WALK BY WALK, share of its walking placed stiff, SIFT alone -> with XFeat: 1796506957481 100 -> 100; 1796846156385 refused (19% near a tie) -> 84; 1796332044737 97 -> 55 (three stretches of three -> two); 1796247961444 49 -> REFUSED, "202 bunches put it somewhere else and 202 here" and "159 and 155" (its stretches stood by 54 and 56 bunches alone);
1796674435810 refused (19% near a tie) -> REFUSED, "281 somewhere else and 276 here" (alone the vote had put it down, by 59). So the matcher found one walk SIFT could not, and two were stopped at a step where they had passed with a quarter of the ties. NOT KNOWN: why 1796332044737 lost a stretch the vote had put down by 181 or 62 bunches; the log gives no reason, which is a fault of the log.
THE CAUSE IS IN THE VOTE, NOT IN THE MATCHER (trail_start.py vote; HARD, on made-up ties): every tie is a whole placing of the stretch by its own turn, which is a degree to three out; over a long stretch that swings the stretch's middle past the 6 ft at which a placing is called "another place", while the count for it forgives just that swing. So a RIGHT tie far from the middle is counted as a rival
with nearly every bunch of the winner's own. Made-up lots of 148 ft, 9 ties of 10 right, a tie's turn 2 degrees out: refused in 5 of 12 with 60 ties, 10 with 200, 12 with 700 (232 bunches "elsewhere", 234 here), each of them placed to half an inch; lots of 49 ft: none. The more right ties, the surer the refusal. It has stood in 6.72 b, 6.75 and every run since.

RESULT, FIRST LOT (xf1 52183363942, 226 min, 2026-12-28 UTC; HARD): STAYS OFF, BOTH WAYS, FOR WANT OF REACH ALONE, as on the second lot. No bar about right places is missed. 218 of its 290 minutes used, no asking failed:
| its trail may speak | SIFT alone (qy1), stiff | with XFeat, stiff | SIFT alone, bent | with XFeat, bent |
|---|---|---|---|---|
| over 3 ft wrong (a) | 0 | 0 | 0 | 0 |
| judged walks half placed, asked 4 of 5 (1) | 0 | 1 | 3 | 3 |
| of their walking placed, asked 60% | 4% | 18% | 44% | 54% |
| off the control, in at 50 / 80% (12 / 24) | 8.1 / 8.9 (14 spots) | 7.2 / 10.2 (61) | 3.2 / 5.7 (145) | 3.6 / 8.0 (178) |
| walks that say too little of themselves, asked 1 at most (4) | not told | not told | 2: MISSED | 0 |
| walks placed, of the 10 | 2 | 5 | 6 | 8 |
| the other lot's walks placed (b) | 0 | 0 of 5 (put to none of them) | 0 | the same |
With the trail hidden, bent: 17% -> 30%, 1 -> 2 judged walks, 2 -> 5 of the 10 placed. So SIFT alone, bent, FAILED here by bar 4 and with XFeat it does not; what is left is reach.
WALK BY WALK, bent, its trail may speak, SIFT alone -> with XFeat: 1795807963134 100 -> 100%; 1795807198787 56 -> 92; 1795728070119 refused -> 81; 1795742769217 97 -> 100 and 1796420902873 refused -> 39 (the control has no place for these two: not judged); 1795720228639 58 -> 71; 1795557888788 37 -> 76; 1795556910374 refused -> 60;
1795728472189 75 -> REFUSED, "91 bunches put it somewhere else and 176 here"; 1795898565063 refused (79 and 76) -> REFUSED, only 17% near enough to a tie, its first stretch by the vote, "231 somewhere else and 236 here". The two judged walks without half are 1795728472189 and one more, by elimination 1795898565063 (INFERRED: the log does not name the judged ones).
SO THE VOTE IS WHAT STOPS IT HERE TOO: one stretch at least of 4 of the 10 walks was refused as "somewhere else" (58 and 94; 231 and 236; 91 and 176, 46 and 78; 65 and 65), and 1795728472189 is a walk SIFT alone had put down with a third of the bunches, by the same vote. Whether those stretches would stand right if they were let through is what 6.81 asks; NOT KNOWN here.
WHAT ONE LOST WALK COSTS: 42 to 54 min on the free runner's 4 processes, 72 for the longest; about 30 of them XFeat's. Only for a walk the update could not place.
BY THE RULE: missed by reach alone on both lots, and the lines say by whom. So XFeat is NOT closed, and 6.81 is asked with it.

CORRECTED (2026-12-28), of the second lot: "NOT KNOWN why 1796332044737 lost a stretch". WHERE it was lost is now known: the look put down three stretches, by 197, 62 and 181 bunches, and the end has two of them, by 259 = 197 + 62. So the third went before its spots were weighed one by one, at the check that asks a stretch again without one of its walks (second_look.py borne()), which is the next thing the log
shows. WHICH of that check's tests is still not known; its own vote refused by the same fault is likely (INFERRED).

### 6.81 Another place is one that is still another when it has been made good (word `trueother`; written 2026-12-28 BEFORE IT IS BUILT; the first lot's xf1 still running, unread)
WHAT CHANGES: in vote() alone, what is counted as "somewhere else". A placing is a rival only if, made better by its own ties by the same steps as the winner and counted by the same strict measure, it still stands 6 ft or 12 degrees from the winner. No number is changed: not the 6 ft, the 12 degrees, the half, nor any bar after it. Off without the word; off, every line and file as before.
WHY IT IS NOT A SECOND TRY WITH OTHER NUMBERS: 6.79 closes the way for a FAIL by a, b, 2, 3 or 4, and leaves it open where reach alone is missed and the lines say by whom. They do. Should xf1 fail by one of those, XFeat is closed all the same, and this is asked with SIFT alone.
WHAT IT MAY LET IN: a true double (the same fence or shed twice, two like fronts) must be refused as before. On made-up ties and on the yards that fooled 6.75 and 6.79 it is held against the vote as it was: of the places that are WRONG it may let through no more than the old one did, within chance; what it frees must be right.
JUDGED by 6.75's rule unchanged on both lots, both ways, with xfeat (and SIFT alone beside it, told). The second lot has been read, so a pass makes a CANDIDATE; then bar 5 of 6.75; then N (6.80 D), of which nothing has been asked yet, is the proof.

AS BUILT (2026-12-28, made-up data only; HARD of the code, nothing of a lot): THE RULE ABOVE WAS NOT ENOUGH, AND TWO QUESTIONS STAND BESIDE IT NOW. Made good alone, a rival slid into the winner wherever the two halves of a path said two places, or a like thing on a part of the lot did: both ended in one blend, 3 to 6 ft from the truth. Two who tried to break it had 0 -> 22 of 448 askings placed wrong stiff on paths that jump, and 0 -> 37 of 240 past every bar for a double turned 8 degrees. So a place refused as "somewhere else" is freed only where (1) no tie with half as much to say is 6 ft or 12 degrees off WHERE THE TIE ITSELF LIES, where its own turn swings nothing; (2) the ties that agree are not of two minds (minds, 6.72 b's, which the first look never asked); (3) the rule above. No number is new: the 6 ft, the 12 degrees, the half, 20 in and 2.5 ft were there. On made-up ties (1) and (2) refuse all that (3) does; (3) is kept because it is the rule. AND WHAT ONLY THE WORD LETS THROUGH IS PUT DOWN BENT, NEVER STIFF: laid whole, a path that jumped 4 to 6 ft has its lesser part that far out and says 2.9 (16 -> 26 wrong of 904 askings stiff, past chance; bent 1 -> 3). So the stiff way is judged by 6.75 as it was, and the word can show itself in the bent way alone. WRONG PLACES, without the word -> with it: the vote alone 53 -> 58 of 5,040, the right ones 749 -> 1,364; past every bar 19 -> 24; the first look 3 -> 3 of 200. Right ties alone over 148 ft: refused 62 of 108 -> 0. WHAT IT DOES NOT CURE: paths that bend 2.5 times (150 ft, 700 ties: 5 -> 6 of 48 placed), and a thing 30 ft through and 5.5 ft off with more ties than the right place (4 of 240 past every bar, none before). Off, every line and file is as before. WHAT TOOK xf2's STRETCH (181 bunches) WAS THE CHECK OF A PLACE THAT HANGS ON ONE WALK (photo_place.py borne), not the word of doubt: "2 of 3 stretches, by 259" is the other two, 197 + 62. Which of its tests is not in the log; its new vote refused by the fault above is likely and not proved. The line PUT DOWN AND NOT KEPT says it from now on. Asked as `later new=bends+xfeat+trueother`. The map's update does not pass the word on.
HOW IT IS RUN AND READ (written before either run). `later new=bends+xfeat+trueother` on both lots, each with the other's walks to be refused, beside xf2 and xf1 (the same words without it) and the same controls (graphs lv20, lv11); then `new=bends+trueother`, SIFT alone. Each way is held to 6.75's rule as it stands. The stiff way takes nothing the word freed, so what can turn a miss into a pass is the bent way. More stretches standing means more
rounds of photo pairs: xf2 took 198 min of its 290 and xf1 218, so a run may end OUT OF TIME; the walks it did not come to are then asked in a second run by the same words, and are counted neither way until they have been. If the bent way is missed for reach alone once more, the look is not given a further word on these two lots: it stays a bench tool, and N is asked once (6.80 D) for the record.

### 6.80 A new walk on the second lot, with the roof edges looked at (walked 2026-12-27; this written BEFORE ANYTHING OF IT WAS READ: its update was still running)
THE OWNER: "i did a new walk on the new property, with a lot of focus on roof edges, as you requested"; "the walk took place a bit late in the day... I wouldn't describe it as low-light by any means, but it certainly wasn't the brightest walk we've had." Below it is N. It is the first walk made since the look by photos, the roof edge count and the house's inside were built, so it proves each ONCE; after that it
is a walk like the others. NOTHING IS TUNED ON IT BEFORE ITS TEST IS READ.
WHAT IT IS ASKED, each by a rule written before it was walked:
  A. THE USUAL UPDATE: is it laid, how many corners it had, what it adds. Told, not judged.
  B. THE ROOF EDGE AGAINST THE SKY (6.72 c, eaves.py's own rule, no number changed): the count over the lot's walks with N among them, on a map made with N. On 2026-12-25 this lot found 0 ft on 164 ft of building wall: CLOSED. Beside it, told and not judged: N's own photos alone, and the same walks without N on the same map, so that it is known whose edge it is. If it PASSES, a step that sets a roof's edge by
     the sky is worth designing, and no more. If it is CLOSED or THIN again, on a walk made for it, the sky's edge is not tried a third time on ordinary phones' walks of this kind.
  C. THE INSIDE OF A HOUSE BY ITS WALLS (6.72 a, `inside-by-walls`, closed "until there is a walk along a house with the phone tipped up"): 6.72 a's rule unchanged, lidar=none, nohouses and judged, with N.
  D. N LOST ON PURPOSE (6.75, 6.79): asked only when xf2 and xf1 are both read, so that it is still untouched if they send the word back. With SIFT alone and with the word, stiff and bent. FOR ONE WALK the bars that speak of a lot are read so: the control must have moved 100 ft or more of it, else NOT TOLD; half or more of that is placed; its own middle within 15 in; its 95 in 100 within 3 ft; bar a whole;
     its size within 2% of the control's; what it says of itself holds its true 95 in 100. All of these: FOUND. Placed and any but the half missed: WRONG, and the way that did it does not go live. N ALONE LIFTS NO BAR THAT WAS MISSED ON THE TWO LOTS.
WHAT MAY SPOIL IT, said before: on 2026-12-25 the first reason for no edge was that the photo's sky could not be read (56% of the looks), and a duller evening sky may read worse still; so the share of N's photos with a sky read stands beside the count. Fewer marks in darker photos would cost D the same way: marks a photo beside it. A walk that looks up sees less ground and less that the others saw: what it ties to
is told. If the light is what spoiled B, that is said, and B is then NOT PROVED EITHER WAY rather than closed.
THE OWNER, THE SAME EVENING, OF B (written in before anything of N was read): "sky isn't always the actual backdrop that is visible beyond a roof edge... Sometimes it's another roof/gable, entirely seperate building, trees (very common on the new property, decently common on the old property), or in rare cases (neither of my properties) it could actually be ground. But yes, dull sky or clouds is also a
possibility." So: B MEASURES ONE BACKDROP OF SEVERAL. A CLOSED there closes the SKY as the way to the edge and says nothing against finding the edge ITSELF, whatever stands behind it: the edge is one line in space seen from many places, and what is behind it moves against it as the walker moves. That is another signal, with a rule of its own, written before it is run (6.81 if it is built). Beside B it is
told what stands over the wall in N's photos by the labels: sky, plant or tree, building, ground, no name.
A, THE UPDATE (S4 52184831626, 36 min, 2026-12-27; HARD; beside the same map's last update of five placed walks, 51827113359): N is 1798409126535, 448 pictures. 3 of its 5 corners agree within 15 in; all 23 of its stretches matched the phone's reference. The photos' laying was not believed for any walk ("no part is shown to be better placed than today"), so N stands where the reference put it, NOT laid: on photo
ties kept back it stands 3.0 in (its first part) and 5.4 in (its second) from the others.
| | five walks | with N |
|---|---|---|
| photos whose sky could be used | 536 | 784, N's own 245, the most of any walk |
| edge squares of wall, the most by one walk before (190), N's | | 273 |
| covered by a ceiling ARCore saw (the underside of eaves and porches) | 2,160 sq ft | 2,516 |
| a roof over open air | 587 sq ft | 612 |
| solid | 8,268 sq ft | 8,380 |
SO THE EVENING LIGHT DID NOT SPOIL THE SKY: over half of N's pictures had one that could be used. Whether it is readable at the roof's edge is B's to say. That what was added is RIGHT is not told by this table.
HOW B ASKS N (written 2026-12-28, before anything was counted). eaves.py asks photos of LAID stretches alone, and N is not laid: as it was, B would have counted the five walks of 2026-12-25 again and said nothing of N. N is not laid because it stands BETTER where the reference put it (kept-back photo ties 3.0 and 5.4 in off, its two parts; 5.4 and 11.5 laid stiff, 6.7 and 6.8 bent), so it is not
laid by force either. It is asked where it stands, by name (`stands=<walk>`, eaves.py --stands; off without the word). The bar for that, which goes for any walk: photo ties no placing of it saw, of 4 bunches, 3 spells and 2 places at least (walk_graph.py VOTED), a middle of 8 in at most (as far out as eaves.py's made-up walks were tried), each part by itself; only its stretches that matched the reference
THEMSELVES, none carried on from a neighbour. N: 15 bunches, 9 places, each part. No other number of the rule is touched. The map is made of the six walks as the live map has them (S12 `live`, graph ln1), by v12's words; the twin is tied to them afresh. THREE COUNTS ON THE ONE MAP: all six (the rule is read on this one), N alone, the five without N.
AND WHAT STANDS OVER THE EDGE is told by the same tool now, of every look it asks at a building's wall: the first name the labels have over the building in that column (made-up yards: sky 93%, plant 2%, no name 3%, building to the picture's end 2%).
C's six makes: v12's words without its asked-share, as 6.72's ins2 had them, each with and without inside-by-walls: lidar=judged, none, nohouses.
B, RESULT (map nv1, graph ln1; en6 52198024812, enn 52198756989, en5 52199016457; 2026-12-28; HARD): CLOSED, AND BY THE WORD ABOVE THE SKY IS NOT TRIED A THIRD TIME AS THE WAY TO A ROOF'S EDGE.
| | all six (the rule) | N alone | the five without N |
|---|---|---|---|
| building wall asked, ft | 251 | 240 | 246 |
| edge found on it, ft | 0 | 0 | 0 |
| looks at walls | 6,916 | 2,498 | 4,448 |
| the photo's sky not read | 41% | 18% | 54% |
| no sky over it | 23% | 8% | 19% |
| something above the edge | 29% | 60% | 21% |
| sky at the edge | 8% | 14% | 6% |
NOT THE LIGHT: N's sky was read in all but 18% of its looks, three times better than the five's; "spoiled by the light" is not to be said of it. What stopped it is what stands there. BY THE LABELS, the first thing over the building in the column (4,925 looks that begin on a wall named building): a plant or a tree 45%, sky 33%, building to the picture's end 22%, the ground and a fence under 1%.
N alone: 39, 47, 13. So the owner's note is right for this lot, and by its numbers: sky stands over the edge in a third of the looks, in under half of those of a walk made for it. ("Building to the picture's end" is either the wall running out of the picture or another roof or building behind; these grids do not tell the two apart.) Where sky was at the edge from two looks (62 ft), all were as
steep, so how far out it is could not be said; the same walls moved 4.5 and 6 ft gave 45 ft of that, so it says little.
C, RESULT, by its rule 1 (inn1 52198025211, lidar=none; HARD): FAILS, AND STAYS CLOSED. One house counts (1,239 sq ft, the walks have wall along 86% of its outline): 20% solid with the word off, 20% with it, where 80% was asked; nothing was filled by its walls. Over 3 ft inside it 72% is said to have been looked into (ground seen 51%, under a roof 52%), which the filling may not cross.
The walk did bring what was asked of it: a wall as high as a house's stands on 70% of that outline, where 6.73 had 39%. What holds the house open is the rest: the false ground and the "roof seen from under" that 6.73 measured (a wall's foot leaking along the line of sight).
SO ONCE MORE WITH `ground-by-name`, which 6.73 left closed in the same words, "until there is a walk along a house with the phone tipped up" (written before the run, inn3): the same makes, lidar=none, ground-by-name alone and with inside-by-walls, by 6.72 a's rule 1 and 2 as they stand. It is the one try that is owed; a FAIL here closes (a) for these two lots with no "until". A PASS is one house on one lot:
the first lot has no such walk, so it would be held to the rule there before anything goes live, and ground-by-name's own FAIL on the live maps (6.73, rule 2) stands either way.
C, THE TRY OWED (inn3 52205178533, lidar=none; HARD): FAILS, AND (a) IS CLOSED FOR THESE TWO LOTS, WITH NO "UNTIL". The same house, 1,239 sq ft: 21% solid with ground-by-name alone, 21% with inside-by-walls beside it, where 80% was asked; 0 sq ft filled by its walls. The false ground did go (seen over 3 ft inside: 51% -> 15%), but the inside still counts as looked into on 60% of it, for 52% is said to be
under a roof seen from below, which ground-by-name does not touch (52% before it too). So the two false sights do not stand or fall together, and mending one does nothing for the filling. The other houses are not told: the walks have wall along 10% or less of them.
BESIDE IT (inn2 52201338508): on maps made as the live one is, with the lidar judged, every house is 100% solid inside with the word and without, so the word changes nothing there; with the lidar's houses kept out (nohouses) the one house is 20% either way. So a house's inside comes from the lidar where there is lidar; on a lot without it the map must say "not seen inside", or take the outline from elsewhere (drawn by hand, a public outline): a choice for the owner, not a measure.
ONE FAULT OF THE BENCH FOUND WHILE WRITING THIS: `later` took a lot's bars by the FIRST walk named, so N named first would have been judged by the first lot's looser ones (12, 24, 24 in and not 8, 15, 15). Mended: any walk of the lot's tells it. No run so far had it wrong.

### 6.76 Do the lidar's roof corners stand outside the roof's? (2026-12-26)
WHY: 6.74 found the first lot 1.2% too large by its corners, and SCAN-PLAN run 483 had two pairs of corners 0.5 to 1.2 ft longer by the lidar than on the photo, short pair and long alike: a fixed 5 to 7 in at each end would do it.
MADE-UP ROOFS (HARD, of the code only; 14 x 9 m, 3 and 8 returns a square metre, 30 of each): lidar-marks.js puts a side 0 to 0.5 in out for a laser as thin as a thread. Given a beam 1 ft wide whose edge hits count as the roof's: 3.4 to 3.7 in out; 2 ft wide: 6.7 to 7.5. Where an edge hit answers from the roof AND the ground: 2 to 12 in IN. So the
step itself is true and the beam's width is not allowed for; which way a real flight goes depends on its beam and its set, and cannot be reasoned out.
THE MEASURE (scan/lib/edge-pulses.js, in task marks of the scan workflow): a pulse that gave the roof and then something under it straddled the edge, so the middle of such pulses is the edge, or near it.
RULE, WRITTEN BEFORE THE RUN: over the building sides of 13 ft or more on both lots' maps with 4 or more such pulses. SHOWN: 10 sides or more told, and the middle side's pulses 3 in or more INSIDE the side as drawn. NOT IT: within 3 in, or outside. NOT TOLD: under 10 sides (a flight that cannot part two answers under some 8 ft of height gives
none at a low eave). A wall seen under the eave, a gutter, a shrub at the wall give two answers too, INSIDE and OUTSIDE the edge alike: the sides' own spread says how far to believe it.
RESULT (51934993935 first lot, 51935012724 second; HARD): BY THE LETTER SHOWN, AND NOT TO BE BELIEVED. 14 sides told on both lots, the middle one's clipped pulses more than 3 in inside the side. But the first lot, the one in question, has 3 such sides (2, 4 and 17 in inside), under what the rule asked of the two together; and the second lot's 11 run
from 33 in inside to 29 in OUTSIDE, far past any beam's half width: those are walls, steps and boughs, not edges. Most sides (53 of 67, and 13 of 16) have no more than three such pulses, so these flights seldom part two answers at an eave. The rule was too easily met; it should have asked for the first lot by itself and for the sides to agree.
What can be read: the middle side is drawn between single roof answers ending 3 to 5 in inside it and single ground answers beginning 6 to 9 in outside. The true edge is somewhere in those 9 to 14 in; these files cannot say where.
LEFT AS IT IS. The corners are not moved. What it costs: about 6 in at 40 ft from the lot's middle on the first lot, less than the walks' own spread there. NOT KNOWN on any lot: whether it is the corners or the marks. A tape between two eave corners of the first lot, once the snow is gone, would settle it.

### 6.77 Microsoft's copy of NAIP stands 3 to 4 ft off (2026-12-26)
THE QUESTION AS WRITTEN IN 6.74, op6 (51932615039, first lot): were NAIP moved as the lidar is, the four photos would stand 1.6, 0.4, 3.9 and 2.2 ft from the lidar where they stand 5.2, 4.0, 6.4 and 4.1 by the walks' match; moved the other way 7.8 to 9.9. BY ITS RULE NOT SHOWN (two of four within 2 ft, three were asked), though all four come nearer.
SO IT WAS ASKED WITHOUT WALK, LIDAR OR LOT (HARD): the same frame from the two services laid on itself over state capitols (300 m, the pictures 0.94 to 0.98 alike). Microsoft's Planetary Computer has to be moved 0.42 W 0.93 N m (Lansing), 0.52 W 0.90 N (Madison), 0.18 W 0.92 N (Harrisburg), 0.87 W 0.71 N (Denver), 1.13 W 0.56 N (Sacramento) to
lie on the USGS service's. That is the published move from NAD83 to the web map's frame, place by place (public/shade/datum.js for 2010: 0.63/0.93, 0.75/0.88, 0.41/0.96, 1.07/0.63, 1.32/0.40). So Microsoft's copy is drawn with no change of frame, and USGS's with one.
WITH datum.js's MOVE (its nadBox): 0.4 to 0.5 m apart on nine places, where it was 1.0 to 1.3; what is left is that datum.js allows for the ground's drift since and USGS's service does not. datum.js is what the lidar is moved by, so it is what the photo is moved by.
WHO READS MICROSOFT'S COPY: public/shade/naip.js greenOver (the shade map's and, by copy, this site's and the water map's roofs: is a column green in summer), the features session's file, asked of them; scan/public/app.js naipPhoto (the placement map's NAIP picture) and scan/tools/on-photo-get.mjs, mended here, the page's with the next scan deploy;
scan/tools/naip-check.mjs, naip_frames.py, tools/shade-check-naip.js, studies, left. NOT touched: whatever reads the USGS service (the detector's NAIP, water/lib/naip.js, naip-squares.mjs's mosaic). NOT KNOWN: what it changes in the shade map (its columns are 1 m; a crown's edge or a shed by a tree may turn).
CORRECTION, FROM THE FEATURES SESSION (the same day, SHADE-FINDINGS 42): the water map does NOT want the move. It leaves its lidar in NAD83 as the files have it, where Microsoft's photo already stands under it; and its naip.js is a link to the shade map's, not a copy. So the move is asked for by name (greenOver `onMap`), where the columns were moved. Their measure without
mine: over 48 lawns the lidar's own roofs fit Microsoft's photo best 0.50 E 0.75 S m from where it was read, 0.77 and 0.91 foretold. What it changes in the shade map: low structures only, 3,574 columns to 3,303 over 52 squares, none on 27 lawns; the false ones inside labelled crowns 39 to 13. SHADE_BUILD stays 6 (raising it rebuilds every
map and sets the lots' plants.solved aside); it owes this and the cloud cure.
AND THAT CORRECTION WAS ITSELF WRONG (read in the code the same hour, after the water session said so in water/TODO.md 34): the water map moves the cloud onto the web map before it is gridded (water/lib/lowspots.js, `datum`), and reads greenOver on that grid (water/lib/site.js); the line in water/lib/roofs.js that says no shift is passed means only that the points
were moved already. So the water map does want the move, asks for it by the same name (`onMap: true`), and is the water session's to do.

RESULT, SECOND LOT, WITH THE OTHER MATCHER (tr2 52254663967, 123 min of pairs, 2026-12-28; beside xf2, the same words without `trueother`; HARD):
| the bent way | xf2 | tr2 | asked |
|---|---|---|---|
| walks placed for half or more | 2 of 5 | 4 of 5 | all but one: MET NOW |
| of that walking placed | 26% | 54% | 60%: MISSED |
| spots; off, 50 / 80%, in | 205; 2.3 / 4.7 | 431; 2.6 / 5.7 | 100; 8 / 15: met |
| anything over 3 ft wrong | 0 | 0 | 0: met |
| the other lot's walks placed | 0 of 10 | 0 of 10 | 0: met |
So the word does what it was written for, twice the walking and nothing wrong, and is still OFF by the rule, for reach alone. The stiff way went from 2 judged walks' worth to 3 of 5 and 42% (1796332044737 whole, 55 -> 98%); no more by the word itself (what only it lets through is never stiff).
WHERE THE REST IS LOST, bent: walk 1796674435810 is refused as before (233 bunches put it somewhere else, 277 here); and on the others most of what has no place has none because the tool's OWN WORD OF DOUBT is over 3 ft. That word is far too large on this lot: spots it calls 3 to 4 ft out are 0.2 / 0.5 / 0.6 ft out (50 / 80 / 95%), 4 to 6 ft: 0.4 / 1.1 / 1.3; true over said 0.2 to 0.4 on three of four walks.
A word nearer the truth is a new rule of its own: it may not be set on these walks and then judged on them. Not done here. (Beside it, printed by the run for no bar: were the word three quarters of what it is, 49%, for 44 at it as it is, by that table's own count.)

RESULT, FIRST LOT, WITH THE OTHER MATCHER (tr1 52254727937, 275 min of the clock, 124 of them XFeat's, 2026-12-28; beside xf1, the same words without `trueother`; HARD):
| the bent way, its trail may speak | xf1 | tr1 | asked |
|---|---|---|---|
| walks placed for half or more | 3 of 5 | 4 of 5 | all but one: MET NOW |
| of that walking placed | 54% | 71% | 60%: MET NOW |
| spots; off, 50 / 80%, in | 178; 3.6 / 8.0 | 234; 3.8 / 8.0 | 100; 12 / 24: met |
| the worst walk's own middle, its 95%, in | 5.3, 15.4 | 5.3, 15.5 | 24, 36: met |
| anything over 3 ft wrong | 0 | 0 | 0: met |
| walks that say too little of themselves | 0 | 0 | one at most: met |
| the other lot's walks placed | 0 of 5 | 0 of 5 (put to none of them, so it says nothing of XFeat) | 0: met |
SO WITH ITS TRAIL THIS LOT MEETS EVERY BAR, the first time any look by photos has. WITH THE TRAIL HIDDEN nothing changed: 2 of 5 judged walks, 30%, and that arm MISSES for reach. The rule asks both, so the lot reads STAYS OFF, for reach alone. Stiff: 1 of 5 and 18%, as before to the point (the word is never taken stiff).
WHAT THE WORD FREED: walk 1795728472189, refused in xf1 (91 and 176 bunches), is whole: 100%, by 239 bunches with 7 walks. Its 56 spots the control moved are 0.4 / 0.6 ft out (50 / 80%). Of the rest, where the control left it as the corners had it and is no yardstick, it stands up to 5 ft from there and says 2.3 of itself: which is right is NOT KNOWN. Walk 1795556910374 60 -> 66%. The other eight as they were.
WHY THE HIDDEN ARM CANNOT MOVE: four of the walks the bent way places with a trail are refused without one by a guard, "no trail of its own bears it out" (1795807198787, 1795728472189, 1795720228639, 1795556910374), not by their ties. That guard is there on purpose (6.75) and is not touched.
BY THE RULE OF 6.81: missed for reach once more on both lots (second: 54 of 60%; first: the hidden arm). NO FURTHER WORD ON THESE TWO LOTS; `trueother` and XFeat stay on the bench. What is left: SIFT alone with the word on both lots (told), and N asked once (6.80 D).
WHAT IT COSTS A LOST WALK on the free runner: about 62 min asked by itself for another lot's walk, XFeat 83 ms a pair here (55 in xf1: a slower machine). Only a walk the update could not place would need it.

THE LAST OF IT: SIFT ALONE WITH THE WORD, BOTH LOTS, AND N ONCE (ts2 52275997951, ts1 52347468234, nd1 52322987242, nd2 52344658623; 2026-12-28; HARD). The bent way; "trail" is the walk's own GPS trail:
| | second lot, trail / hidden | first lot, trail / hidden | asked |
|---|---|---|---|
| walks placed for half or more, SIFT alone | 2 of 5 / 2 of 5 | 3 of 5 / 1 of 5 | all but one: MISSED |
| of that walking placed, SIFT alone | 38% / 38% | 44% / 17% | 60%: MISSED |
| the same with XFeat beside it (tr2, tr1) | 54% | 71% / 30% | |
| off, 50 / 80%, in, SIFT alone, trail | 2.0 / 4.1 (302 spots) | 3.2 / 5.7 (145 spots) | 8 / 15 and 12 / 24: met |
| over 3 ft wrong; the other lot's walks placed | 0; 0 of 10 | 0; 0 of 5 | 0: met |
So SIFT alone stays OFF on both lots for reach alone, and XFeat is what gives reach on these ten walks.
N, LOST ON PURPOSE (1798409126535, 23 of its stretches; control ln1), BY THE RULE: NOT TOLD, both runs, for the control never moved N itself and so is no yardstick of it. Told beside, against where its corners and the reference have it (which its own photo ties bear out to 3.0 and 5.4 in):
| N, bent | placed | off, 50 / 80 / 95%, in | over 3 ft |
|---|---|---|---|
| XFeat and SIFT, trail hidden / heard | 58% / 34% | 5.6 / 9.9 / 12.6; 7.1 / 10.4 / 12.7 | none |
| SIFT alone, trail hidden / heard | 68% / 43% | 5.7 / 10.3 / 14.9; 6.3 / 11.2 / 15.9 | none |
THE TRAIL MADE IT WORSE THERE: for one stretch (309 ft, 40 bunches) N's own trail lies 26 ft and 41 degrees from where its photos put it, and the guard that asks a trail to bear a place out refuses the stretch whole. On the first lot the trail helps (44 against 17%), here it hurts. Which guard would be right when the trail itself is the thing out of place is a rule of its own, not written, and not to be made from this one walk. SIFT alone did no worse than XFeat on N: one walk, no finding about the two.
WHERE IT IS LEFT: `trueother`, XFeat and the look for a lost walk stay on the bench, as 6.81 said they would. Nothing here was ever over 3 ft wrong, on either lot, on N, or by a stranger's walk let in: what is wanting is reach. COST for one walk asked by itself on the free runner: some 25 min SIFT alone (N, 17:26 to 17:51), 36 to 43 with XFeat.

### 6.82 A roof's edge found by itself, whatever stands behind it (written 2026-12-28, BEFORE IT IS BUILT OR RUN on a real photo; bench task `edges`, scan/tools/edges.py; no live step reads it)

WHY. The sky as the way to the edge is closed (6.80 B: 0 ft on 251 ft of building wall). The owner, 2026-12-27: "sky isn't always the actual backdrop that is visible beyond a roof edge... Sometimes it's another roof/gable, entirely seperate building, trees... or in rare cases... ground."
THE ANSWER: BUILD IT, on the bench, in two steps, and let step A stop it. One wall the walk holds says where to look and trues the cameras; the edge is then one line in space that many photos agree on, with something else than that wall past it.
HOW IT CAME ABOUT: two designs, one who tried to break both, then this. Everything below is from MADE-UP yards but where a run of ours is named. Nothing of the new walk 1798409126535 (N) shaped it; its counts in 6.80 were read, and used once: to see that the bars below can be reached at all.
WHAT THE WRITING OF THIS FOUND, tried on fresh made-up yards (seeds 31 to 33, 41 to 44, few of each: rough numbers; scratchpad edge/spec/trial.py, halfz.py, could.py):
  - A FAULT IN THE DESIGN: the search ended 4 ft out of the wall, and an edge farther out was squeezed on to its end. Walls moved 4.5 and 6 ft back were told an edge in 20 of 48 runs. Mended by looking out to 10.5 ft and telling only what lies within 3.6 ft (eaves.py's reach): 6 ft back 0 of 24. 4.5 ft back still holds the wall's own eave, so it is no null.
  - THE CABLE WORD WORKS (step 7): with cables by the eave, right / wrong 40 / 10 -> 44 / 2. True edges called a cable by mistake: 1 in 30 to 1 in 7. So it is said and not counted, never dropped.
  - A SHORT WALL HAS NO NEAR RUN TO BEAR IT OUT. Two spells of photos do as well (step 8).
  - WHICH RUNS CAN BE TOLD AT ALL IS KNOWN BEFORE LOOKING, from the cameras alone (step 9): of 120 runs, 75 could: 56 of them told right; 45 could not: 6 told right. One-storey eaves are mostly of the second kind: 3 of 42 could.
  - "HALF OF THE PHOTOS TRUED" WOULD HAVE FAILED A GOOD TOOL: on 8 ft of wall 38% true, and that is enough. Step A's bar is by wall, not by photo.

#### (1) WHAT IT DOES. A walk by itself, a stretch between two losses of tracking by itself (photo_ties.read_walk `bounds`), one wall at a time: an ASKING.
Where a number comes from: [M] measured here on real walks, [2] design 2, set on made-up seed 1 and held on seeds 11 to 14, [S] set in writing this, on seeds 31 and 32.
1. WALLS. eaves.py planes_of, rims_of, walls_of, words_of, unchanged: 6.5 ft tall, 3 ft long, each wall once, named by the walks' own labels. All are asked; only a BUILDING's counts. Runs of 4 ft, a new one every 4 ft of the wall's own feet [2]. A wall of 3 to 4 ft is one run.
2. PHOTOS. photo_ties.read_walk with grids "-" and longer=1: the phone's own path (C, R), not the map's: inside a walk it is good to 1 to 2 in over 3 s [M]. Only photos eaves.laid_at lets in (N by `stands=`), so that the count can be set beside 6.80's; the rest are told as not asked.
   The wall is carried to the walk: by each photo that sees it, the place it has on the map undone (turn, size, place; the height raised by looks_of's `up` taken off first), and the middle of those answers. Their spread is printed.
   Photos shrunk by area to 288 x 640, the camera's own pixels [M]. All within 60 ft that hold the run from 1 ft under its known top to 3.5 ft over it; at most 60 an asking, spread evenly in time [S, for the time it takes]. Blur is measured and printed; none is dropped for it.
3. THE LENS. The phone's length and a bend of +0.050, the middle of our three solves (6.1) [M]. Step A tries it beside a straight lens 2% longer (6.11) and keeps the one with less left over; within a tenth of one another, the bend.
4. TRUE EACH PHOTO ON THE WALL (ends_g.py true_up, copied) [2]. The wall's face from 1 ft up to its known top, 10 squares a foot; the slow shades taken out; each photo slid up to 7 in to fit the mean of the others, 4 rounds, and its camera turned by that much. Never a photo's place.
   Refused, and the photo left as it was: fewer than 4 sq ft shared; a fit under 0.3; a second place 3 in or more off within 0.06 of the best (rows of siding).
   A photo's line then counts as good to 1.2 in and 0.12 degree; an untrued one 2.2 in and 0.3 degree.
   Then the wall is grown up 2 ft at a time while photos 2 ft or more apart agree on its plane (0.35, middle of 6 pairs or more), trued again each time (grown(), SHORT=2).
5. LINES. OpenCV's LSD at blur 0.8, pieces of 14 px or more that cover 45% of the run, slope up to 1.3 in 1: no level or straight rule. Weighed by contrast. Each piece is a curve of (how far out, how high, slope); vote() finds what most photos agree on, from 16 ft behind the wall to 10.5 ft out [S], from 1 ft under the known top to 13 ft over the top as grown.
   Kept: 4 photos or more and 30% of those that hold it; the ten strongest. Of these only a line from 3 in behind to 3.6 ft out of the wall can be told; a farther one is another thing's edge, and is printed as that. Two lines 5 in apart (gutter's top and foot) stay two.
6. WHAT IS PAST THE LINE (side(), words(), label_side(), tell.py ev and pick, copied) [2]. A strip 1 to 14 in above it carried to photos 2 ft or more away and 0.5 to 8 s apart, five ways: the wall goes on; it stands on the line; a roof hangs on it; 3 to 80 ft behind; endlessly far.
   "Something else": best fit 0.35 or more and 0.08 clear of the wall's. "Wall": the other way round. Else NOT TOLD, never "edge". Second vote, the labels: building below, not above, by over a quarter. Either is enough (the sum over 0.12); "wall" by motion counts against. This is the part that needs no name for the backdrop.
7. A CABLE [S]: in half or more of its photos the picture 3 to 6 in over and 3 to 6 in under the line is alike (they differ by less than half of what the line stands out from both). "Possible cable": printed, not counted.
8. PLACED, HEIGHT ONLY, ALONE.
   PLACED: how far out sure to 9 in (sd) [2], and BORNE OUT by one of: the next run or the one after (10 in high, 18 in out) [2]; 3 photos or more in each of two spells over 10 s apart [S]; another walk's line for that run, as near.
   HEIGHT ONLY: past the line is something else, but how far out is not sure. Printed as a height at a stated distance. ALONE: sure, but not borne out. Neither counts as edge found.
   THE WORD OF DOUBT, height and out apart, is TWICE the fit's own: on fresh yards the miss was 1.5 to 2 times what an honest one would be. Each photo is left out in turn and the ratio printed; where that asks more than twice, more is said. The 9 in is of the fit's own sd, as tried.
   Beside it, words in no rule: "hangs" (5 in or more out and twice the doubt), the best rival's share.
9. COULD IT BE TOLD, before any line is looked for [S]: the same least squares for a level edge 1.2 ft out and 1 ft over the known top, from the photos that hold the run, each as sure as its truing left it. Under 9 in and 4 photos: it could. Printed with how much the wall's distance changed (walked along only: hardly).
10. ON THE MAP. Finished lines alone, by the walk's placing at that wall, its own doubt added. Each foot once (eaves.once). Another walk's line for the same foot: both kept and compared; the middle, weighed by doubt, is what is shown. out: edges-<run>.json, PRIVATE.
11. WHAT STOOD BEHIND, by foot placed: what most photos on the line name just over it (eaves.py OVER, 8 to 12 px): sky, plant or tree, building, ground, no name; the same for the runs asked and not placed.
REUSED UNCHANGED: read_walk; eaves laid_at, planes_of, rims_of, walls_of, grounds, words_of, names_in, once, gutters, by_twin, false_ones, beside, roof_at. Nothing in them is edited. NOT USED: the lidar (but to set heights on one zero, as eaves.py), the twin, any taught model. OpenCV and numpy alone.

#### (2) MADE-UP TESTS IT MUST PASS FIRST (edges.py --selftest; the yards are design 2's yard.py with the refuter's switches, brought in as its own file). In runs of 4 ft; "had" is what the trial scripts gave with all of (1) but the third way of bearing out.
| | yard | had: placed, right / wrong distance / wrong | must |
|---|---|---|---|
| T1 | plain, 30 ft walls, 120 runs | 64: 62 / 2 / 0 | 50 right; 1 in 12 not right at most |
| T2 | the same, lowest 8 ft held, wall grown, 60 | 37: 34 / 0 / 3 | 25 right; 1 in 8 |
| T3 | cables 2.5 ft out and over the eave, 60 | 45: 44 / 0 / 1 | 30 right; 1 in 10 |
| T4 | 8 ft long walls, 36; and with cables, shadow, dull 0.6, 0.25 degree, 36 | 13: 10 / 3 / 0; 8: 8 / 0 / 0 | 6 right each; wrong 1 at most |
| T5 | nulls of T1 to T4: 4.5 ft out / 6 ft out / 6 ft back / the wall's own face under its top | 7 of 312 / 3 of 312 / 2 of 208 / 0 of 312 | 1 in 25 each at most |
| T6 | walked only along level eaves | 0 of 84 | 1 in 20; "could be told" 1 in 20 |
| T7 | by what stands behind: sky, trees, an upper storey set back, a second roof, a neighbour's house, rising ground | rows of the last three from design 2 alone: 53, 54, 60 right of 80 | 1 in 3 right behind each, on walls that could be told |
| T8 | NOT TRIED YET: a rolling shutter of 20 ms at 14 and 25 degrees a second | - | right two thirds of T1's, wrong 1 in 10 |
| T9 | NOT TRIED YET: two walks of one house, each its own wall 3.5 in and 1 degree off, set on the map 5 in off | - | (3) rule 2's bars |
| T10 | the carrying: a walk turned, moved, 4% smaller and raised 1.5 ft on the map gives the same lines to 0.2 in; swapping the left-out photo changes nothing else; two runs give the same file | - | exactly so |
If T8 or T9 fails, that is told with its numbers before any real edge is asked for; no bar below is moved for it.
WHAT NO YARD HERE HAS: real light, reflections, walls that are not flat, curved or sagging gutters, icicles, the labels' true error at an edge. The real lots will be worse.

#### (3) THE RUNS AND THE PASS RULE. Written now. No number of (1) or (3) moves after step A but the lens, which A picks.
STEP A, DOES TRUING WORK ON REAL WALLS? (`edges true-only`): the OLD walks alone, five on the second lot, ten on the first, building walls. It looks at the wall's face and prints NO edge, so nothing of the edges is seen by it. Each lot by itself.
  Each asking with 8 photos or more that show 4 sq ft of the wall: trued on the LOWER part (up to 4 ft under its known top, or half way), judged on the part above it, which the truing never saw: how far each photo lies off the others there, before and after. (Lower against upper judged nearly every trued photo; side by side only a third.)
  Made-up, 24 walls: 2.2 / 3.5 in (50 / 80%) -> 0.4 / 0.8, and at the roof's edge itself 1.0 / 2.1 -> 0.5 / 1.1. So the judge flatters: half off it would be some three tenths off the edge (a sum). Hence the bar is a half and not a third.
  GOES ON: 10 askings or more on 5 walls; 6 photos trued in half of the askings or more; the middle miss of the unused part halved; made worse in 1 asking of 5 at most; and the same turns dealt to the wrong photos do NOT better it (made-up: 2.4 -> 3.8 and 2.7 -> 4.4 in).
  STOPS that lot: any of these missed. The entry then says which, and what the photos were like. NOT TOLD: under 10 askings or 5 walls; that lot waits for walks. A lot that stops is not asked untrued: made-up, that finds a third to almost half less, with two to three times the wrong distances.
STEP B, once, with everything frozen and committed: second lot, the six walks with N standing where the reference put it (map nv1, graph ln1, `stands=`); told also N ALONE and THE FIVE WITHOUT IT, on the same map; first lot, its ten. THE RULE IS READ ON THE SIX AND ON THE TEN, each lot by itself. If A stopped the second lot, N is kept unused.
1. THE COUNT: ft PLACED on walls named a building, not a possible cable, each foot once (F); N0: the mean of the same walls asked, with the cameras AS TRUED ON THE TRUE WALL, 4.5 and 6 ft farther out and 6 and 7.5 ft farther back (7.5 not tried yet; T5 tries it), borne out by the same rule; C: building ft that COULD be told, by any walk.
   And MARKS: the same asked of the wall's own face, from 2 ft up to 1 ft under its known top, where siding, windows and pipes are and no roof's edge can be.
     PASSES: F less N0 is 40 ft or more; N0 a third of F at most; F a quarter of C or more; marks told in 1 run of 20 at most, of 50 runs or more.
     FAILS: C is 80 ft or more and F less N0 under 15 ft; or F is 15 ft or more and N0 over half of it; or marks in more than 1 run of 10.
     NOT TOLD: C under 80 ft and no pass (the walks went along the walls, or too near one-storey eaves; the cure is a walk, not a number). Anything between: THIN, no pass.
   NEITHER TOO LOW NOR TOO HIGH: moved walls gave 1 run in 70 made-up, 1 in 24 in the worst yard: 4 to 10 ft of 251, so chance does not reach 40. The worst yard of short walls placed 8 of 36 runs right, 22%: 55 ft of 251 from one walk. If N0 is far over that, it is the real yard's clutter and the rule sees it.
2. THE PLACE, BY A WALK LEFT OUT. Walks are asked apart, so where two walks each place a line at the same run, neither knew of the other. (For this rule a line borne out ONLY by the other walk is left aside.) All such pairs, agreeing or not:
     PASSES: 2 in 3 within 8 in high and 18 in out (two lines at random in the space searched: 1 in 10); and off each other at 50 / 80%: second lot 6 / 12 in high, 8 / 14 in out; first lot, whose walks lie looser, 10 / 15 and 12 / 20.
     FAILS: under half agree, or the middle height is over 12 in off. Between: height and out are told apart, and only what passes may be built on. NOT TOLD: under 8 runs, 3 walls or 3 walks.
     Beside it, no rule: lines made of one spell against photos of the other spell of the same walk; and how the pairs agree when dealt to other walls (eaves alike all over would flatter it).
3. THE TWIN'S GUTTERS (second lot; judge only). It has 4 good ones, some 38 ft over walls held in 2026-12-25's count, so eaves.py's 40 ft could not be met. TOLD with 3 gutters and 20 ft: PASSES at 6 / 10 in high and 8 / 12 in out; FAILS if either middle is over 12 in; else NOT TOLD. Lines where the twin saw empty air: 1 ft in 10 at most to pass, over 1 in 4 fails.
4. THE LIDAR'S ROOF EDGE, A LOOSE CHECK: how far off, in and high, at 50 / 80%, and how many ft have none there. It has no bar, lifts none, and nothing is dropped, named or moved by it. If the lidar were ten years old and wrong here, this rule would throw away: nothing. (docs/LIDAR-GATES.md gets that line.)
5. WHAT STOOD BEHIND, a table: sky, plant or tree, building, ground, no name: ft asked, that could be told, placed, and on the moved walls. A backdrop is SHOWN with 12 ft or more placed and its moved walls at a third at most; the others are "not shown here", whatever the total says. Beside it 6.80's sky count on the same runs: a second witness, never wrong so far, seldom there.
THE LOT: PASSES when 1 and 2 pass and 3 does not fail. 1 passes and 2 is NOT TOLD: "the edge is seen, its place not proved", which is no pass. FAILS when 1, 2 or 3 fails. The six pass only by N, or only without it: that is said in the same line.
ALSO PRINTED, in no rule: by walk, by how high the wall is, by how much the distance changed; photos trued; HEIGHT ONLY and ALONE ft; walls called a plant, a fence or nothing; possible cables; the doubt against the left-out photos.
THE SPOILERS, said before: a bay or porch before the wall; a hedge held as a wall; a window's top right under a soffit; wires at the eave; bare trees over the edge in 45% of looks here (6.80), where the strips have least to hold on to. ONE LOOK: after B is read N is a walk like the others. A FAIL is not tried again with other numbers on these two lots.

#### (4) WHAT A PASS LETS US DO, AND WHAT IT DOES NOT
A PASS on one lot lets one step be DESIGNED: the walks' roof edges as lines of their own in that map's record, beside the lidar's and never over it, each with its doubt, how many walks saw it and what stood behind it; off by a switch, with its own rule. LIVE only when both lots pass or a lot nobody has looked at does.
  - A HOUSE THE LIDAR LACKS OR HAS OLD: yes, the best use, for walls walked near by someone who came toward them. Several inches is enough there.
  - THE OVERHANG: roughly, "about 1 ft or about 2", where photos trued (made-up 3 / 6 in). Not to inches; and one-storey eaves mostly not at all.
  - PLACING ONE WALK ON ANOTHER, OR A LOST ONE: NOT by this pass. Rule 2 says how near two walks' lines lie; a line says nothing along itself. A step of its own, with two directions or a corner, if rule 2 passes.
  - NOT: ridges, roofs seen from afar with no wall held, sheds under 6.5 ft, any change to a live map, any word against a lidar roof. The search for loose lines over the whole yard (design 1) stays unbuilt until a lot without held walls asks for it.
A FAIL of A: the kept photos are not good enough to true on a wall; closed for photos of this kind. A FAIL of B: closed on these lots. A NOT TOLD: one thing to ask the owner for, no more: at each wall come in slantwise from about 30 ft to 10 ft, as well as along it.

#### (5) WHAT IT COSTS A WALK
Made-up, one core: 12 s for a wall of 28 ft and 37 photos (lines 0.3, truing 4, vote 0.3, strips 7). A walk with 27 walls: 5 to 10 minutes of one core; about a cent, by a GUESS of 5 cents a core hour. That is under the owner's 10 cents (a ballpark, not a limit). No graphics card, no model, no Modal.
The bench asks each wall six times (the nulls), so 30 to 60 minutes of one core a walk: the six walks some 1 to 2 hours on the free runner's four cores; `timeout` 170 minutes, walls dealt to the cores. OUT OF TIME: the lot is NOT TOLD, never judged on a part.
THE PHONE could find the lines and true its photos while walking (arithmetic of the kind it does already; about 0.01 s a photo here for the lines) and send some hundred numbers a photo; NOT TIMED on a phone. The strips need photos side by side and can wait for the walk's end.
BUILD: scan/tools/edges.py; a task `edges` in tune-measure.sh beside `eaves` (its words, and true-only=yes) and in the three places of scan-tune.yml that name the tasks; --selftest quick in the tests. Off everywhere else. The scripts to copy from: scratchpad edge/refute/s/ends_g.py and yard.py, edge/surfaces/tell.py, edge/spec/trial.py (the wide search, the moved walls, cable()), halfz.py (step A), could.py (step 9).

#### (6) AS BUILT (2026-12-28; scan/tools/edges.py, edges_yard.py; nothing real asked yet). One built it, two tried to break it, one mended it; no number of (1) or (3) moved. MADE-UP TESTS: T1, T2, T3, T5, T6, T7, T8 and T10 met. T4 MISSED by one line (2 wrong, 1 allowed: a cable two feet over a low eave, which the cable word saw in 0.3 and 0.4 of its photos where half is asked). T9 MISSED in height (6.4 in, 6 allowed; 3.2 of it the setting that was drawn): BETWEEN. On fresh yards, each with a seed of its own (240 runs): plain 138 right of 144 placed; with everything at once 115 of 130; and no lot without a findable edge passed. WHERE THE TEXT COULD BE READ TWO WAYS THE HARDER WAS TAKEN: marks are shared both by runs asked and by runs of wall, each once, and the worse counts; a moved wall that too few photos hold counts by the feet of it that were asked, which may take a pass away and makes no fail; step A's ten askings are ones in which a photo could be judged, on walls each counted once; a twin nobody gave is NOT ASKED and no pass; a walk whose photos are not there is no pass.
SAID BEFORE STEP B: (a) a wall held 1 ft or more over its eave puts the true edge among the marks, and with 1 wall in 5 so held a good lot passes only about half the time: the log says on how many feet the map's solid stands so far over ARCore's plane, and how many marks have sky or a plant over them; the word stays as the rule gives it, and is read with that. (b) Walls moved back find real roofs behind (4 in 100 at 6 ft): how many is told, and not taken off. (c) A good lot of nine walls passes rule 2 some 7 times in 10; BETWEEN is a likely word. (d) Rule 1 does not see a line in a wrong place (4 to 15 in 100 made-up); only 2 and 3 can. (e) The word of doubt is too small in how far out (the miss 1.3 to 2.2 times it at 80%). (f) One-storey eaves with a higher roof behind were told as this wall's own in 1 to 7 of some 20 lines: nothing is built on them. (g) Fifty runs of marks, each once, want nearly all of the second lot's 251 ft.
STEP A cannot tell a straight lens 2% longer from the bend on made-up walls (0.54 against 0.56 in left), and so keeps the bend; asked with the wrong one, T1's yards still gave 74 right of 75 placed.
DECIDED BEFORE ANY REAL PHOTO WAS ASKED (2026-12-28): (h) the 50 runs of marks are counted as they are asked, each walk by itself, since each once they are nearly the whole of the second lot; the SHARE of them told is still the worse of the two ways of sharing. (i) T4 and T9 stay MISSED and no number is moved for them. Neither touches step A, which looks for no line. Whether step B is run with them missed is decided when A is read, and is written here first; what they say goes with any word of B: a cable
may be told as an eave about once in twenty lines, and two walks' heights may differ by 6 in where nothing is wrong.
STEP A's RUNS: the maps the sky's count of 2026-12-25 was read on, so the same walls and no picture of N: second lot, the five, made=v12 graph=g9a; first lot, the ten, made=u11 graph=ly5.

STEP A, RESULT (ea2 52255138383, ea1 52255204225; 2 to 3 minutes each; HARD): BOTH LOTS STOP, AND STEP B IS NOT ASKED ON EITHER. N IS KEPT UNUSED by this rule.
| | second lot, 5 walks | first lot, 10 walks (5 of them laid) | asked |
|---|---|---|---|
| askings, on walls | 34 on 13 | 36 on 16 | 10 on 5 |
| photos trued | 132 of 417 | 91 of 512 | |
| askings with 6 trued or more | 12 of 34 | 7 of 36 | half |
| the unused part, 50 / 80%, in | 2.0 / 4.3 -> 0.7 / 1.5 | 1.4 / 3.2 -> 0.6 / 2.1 | the middle halved: met on both |
| the middle asking's middle | 0.36 of what it was | 0.88 | half |
| made worse | 4 of 19 | 4 of 14 | 1 in 5 |
| turns dealt to the wrong photos | 1.5 -> 2.6 | 1.1 -> 2.1 | must not help: met on both |
Where a photo could be trued it was trued well; two in three (second lot) and five in six (first) could not be. AND BEFORE ANY TRUING the photos of one wall lie only 2.0 and 1.4 in off one another in the middle, so the phone's own path is good: what is missing is not the path but something on the walls to hold on to, or the way it is held.
WHICH OF THE TWO IS ASKED ONCE (step A prints it now; it changes nothing and lifts nothing; written before it is run). For each photo that shows 4 sq ft of the wall: its fit on the others' mean, on the one photo nearest in time from 2 ft away, and on that photo set 3 ft along (chance); the same with the wall 1 and 2 ft nearer and farther; how far, how slanted, how many px a foot, how much stands out, how much of it is named a building.
  THE PHOTOS: untrued ones fit the photo beside them no better than about 0.3, and the trued share climbs with the px a foot or with what stands out. The cure would be larger kept pictures from the app, which is a change of the app and costs room; how much larger is read from that climb.
  THE TOOL: untrued ones fit the photo beside them at 0.5 or better in the middle, yet not the mean; or fit better by 0.1 with the wall elsewhere. Then the way of truing is at fault, and another way is a new rule of its own, proved on walks nobody has looked at.
  WHAT STANDS BEFORE THE WALL: most untrued ones have less than half of the wall's face named a building.
Made-up walls by the same lines: 95% trued; fit on the photo beside 0.76, chance 0.09; dull ones 90%, 0.56 and 0.08.
WHICH OF THE TWO, RESULT (ew2, ew1 52256761586, 2026-12-28; the step's own numbers as before; HARD, but for what is said to be a guess): THE PHOTOS, NOT THE TOOL; AND LARGER ONES WOULD NOT BE ENOUGH BY THEMSELVES.
| | second lot | first lot | made-up |
|---|---|---|---|
| photos that show 4 sq ft, trued | 132 of 394 | 91 of 487 | 95% |
| why not: fits the others under 0.3 / a second place as good / too little shared | 215 / 42 / 0 | 299 / 95 / 0 | |
| fit on the photo beside, trued / not | 0.70 / 0.18 | 0.56 / 0.27 | 0.76 |
| the same photo 3 ft along (chance) | 0.13 | 0.17 | 0.09 |
| px a foot of wall, trued / not | 11 / 7 | 13 / 8 | 17 |
| degrees from square on, trued / not | 33 / 60 | 42 / 54 | 25 |
| trued at under 10, 10 to 15, over 15 px a foot | 25, 53, some 41% | 11, 26, some 31% | |
| untrued with under half of the face named a building | about 125 of 262 | about 135 of 396 | |
  - NOT THE TOOL: an untrued photo fits the very photo beside it hardly better than chance, and no better were the wall 1 or 2 ft elsewhere (0.32 and 0.32 where it is, 0.24 to 0.33 elsewhere).
  - THE PHOTOS: six in ten show the wall at under 10 px a foot, from far off or along it. The trued share climbs with the px a foot, to 15 and no further: past that still two in three, or three in five, are not trued. Pictures twice as wide would bring most photos over 15; by that climb some 4 in 10 on the second lot and 3 in 10 on the first would then be trued (a guess from the table, not a measure), where the step had 3 and 2. That does not carry half of the askings.
  - AND WHAT STANDS BEFORE THE WALL: a third to a half of the untrued ones show something else than the building on over half of the face (plants, by the labels).
  So nothing here asks for larger pictures from the app for this. What a wall needs is a walker near it, square on, with nothing before it: over a whole house that is a walk made for it, and N was walked for the edges and not for that.
~~CLOSED for photos of this kind on both lots, as (3) says.~~ TAKEN BACK THE SAME DAY, SEE NEXT.
THE OWNER, 2026-12-28, of "roof edges still come from the lidar": "I think this hasn't been explored fully/correctly. There were plenty of good looks at roof edges. Why can't the AR just find roof edges? That is, after all, part of the point of the app. Because, as I've said, roof edges are the weakest part of aerial lidar and a strong part of the AR."
THE OWNER IS RIGHT, AND THE FAULT IS IN THIS SECTION'S OWN GATE. Step A asked whether photos can be lined up on the texture of a WALL. No real photo was ever searched for a roof's EDGE by this tool, so nothing measured here says the edges cannot be found; and the closing said more than was measured. Worse, step A's own numbers spoke against its stop: before any truing the photos of one wall lie 2.0 and 1.4 in off one another in the middle (HARD), so the phone's own path is good enough to place a line from many
photos without it. The finder keeps an untrued photo all the same, as good to 2.2 in and 0.3 degree (step 4). Only the rule "a lot that stops is not asked untrued" stood in the way, and it rested on made-up yards (a third to almost half less found, two to three times the wrong distances): less, not nothing.
SO STEP B IS RUN AFTER ALL (written before it is run). By 6.82 as it is built, lens=bend, no number moved, rules 1, 2 and 3 as they stand, the walls moved and the marks as the check on it; T4's and T9's misses go with its word. Second lot the six with N, which was walked for this (map nv1, graph ln1, stands=N, clean c2, tie tln, evidence s19); first lot its ten (u11, ly5). What it may tell: a PASS is a pass. A FAIL OR THIN IS NOT "THE AR CANNOT FIND ROOF EDGES": this tool looks only over walls the walks hold 6.5 ft tall, by lines in photos shrunk to 288 x 640, one wall at a time;
the way over the whole yard without a wall (design 1), the edge of the underside ARCore's depth gives, and the depth's own step at the edge have not been tried, and are next.
AND THE OWNER, THE SAME MORNING, of the eaves' undersides the phone sees: "you said something about not seeing a roof but instead seeing eaves under the roof... I mean... That's exactly what we need." So that comes first: where an eave's underside, gutter or fascia ends, by the phone's own depth, is the roof's edge. The map has turned ARCore's undersides into "square feet under a ceiling" and never asked for their edge. To be 6.84.
STEP B, RESULT (eb2 52264625776, eb1 52264694411, 2026-12-28; about a minute and a half each; HARD): BOTH LOTS FAIL BY THE RULE, AND FOR TOO LITTLE FOUND MORE THAN FOR WRONG THINGS FOUND.
| | second lot, six walks | N alone | the five without N | first lot, 5 walks laid of 10 |
|---|---|---|---|---|
| building wall held / asked / could be told, ft | 251 / 172 / 166 | 251 / 153 / 143 | 251 / 156 / 152 | 162 / 108 / 101 |
| edge placed, ft | 30 | 3 | 30 | 12 |
| the same walls moved, mean, ft | 5.8 | 2.8 | 3.0 | 0.0 |
| marks on the wall's own face, by runs of wall | 7 of 46 | 3 of 41 | 5 of 41 | 1 of 29 |
| sure, not borne out / height only, ft | 49 / 15 | 38 / 4 | 26 / 18 | 25 / 19 |
| lines told as "another thing's edge" (counted in lines, not feet) | 128 | 60 | 68 | 143 |
| two walks on one run | 1 pair: 3.3 in high, 12 in out | - | - | 1 pair: 2.0 in, 5.0 in |
| off the lidar's roof edge, a loose check, 50 / 80%, in | 3.7 / 5.9 high, 7.2 / 19.4 out | - | - | 4.9 / 5.9, 7.7 / 10.7 |
Failed by: second lot, marks (more than 1 run in 10); N alone and the first lot, under 15 ft where 80 ft could be told. Rules 2 and 3 NOT TOLD (one pair; one gutter).
WHAT IT SAYS: what little is placed lies in height within 6 in of the lidar's edge at 80%, and on the first lot nothing at all was told on moved walls. So a line it places there is mostly real; it places one in six to one in eight of what the cameras' standing would allow. N, walked for roof edges, gave 3 ft.
WHAT IT DOES NOT SAY: where the rest are lost. The log has no count of it: no line in the photos, a line in too few of them, "past it" not told, not sure how far out, not borne out, or put aside as another thing's edge. And nobody has seen one of these lines on a real photo. Both are done next, before any other number is tried: the losses counted step by step, and the lines DRAWN ON THE WALKS' OWN PHOTOS on a private page.
No number of this tool is changed on these lots for a better score; the counting changes nothing it tells.
THE LOOK, AS BUILT (2026-12-28, BEFORE IT IS RUN on a real photo; word `look=yes`, scan/tools/edges_look.py). Nothing judged changes (made-up walks: same file, same log). Told besides: why held wall is not asked; at which step each foot that could be told is lost, by its best asking and by askings (the fairer for where); and of the lines put aside, how many feet have no edge placed yet, the only ones to gain.
DRAWN on at most 40 photos a walk, private: /edges.html?walk=<walk>, admin only; the owner may draw a missed edge there (owner-edges.json; no step reads it yet). A line the photo itself does not show is thinner. Made-up, a found eave lies within 1 to 2 px at 80%, of 288 x 640.
WHAT IT CANNOT SHOW: a good look at a roof over a wall the walks do not hold 6.5 ft tall.
WHERE THE EDGES ARE LOST, SECOND LOT (el2 52275759099, 2026-12-28; the judged numbers are eb2's to the figure; HARD). Of 251 ft of building wall held 74 are pieces under 3 ft or odd ends, never asked; 166 could be told:
| each foot once, by its best asking, ft | all six | N alone |
|---|---|---|
| no piece of line in any photo | 0 | 0 |
| pieces, but no line enough photos agree on | 22 | 38 |
| a line agreed on, but over 3.6 ft out or behind | 21 | 26 |
| a line there; the wall goes on past it / what is past it not told | 4 / 20 | 8 / 25 |
| how far out not sure / a possible cable | 4 / 16 | 4 / 0 |
| sure, but not borne out | 49 | 39 |
| PLACED | 30 | 3 |
THE LINES ARE IN THE PHOTOS: not one foot has none, and on 144 of the 166 ft (105 of N's 143) enough photos agree on a line. They are lost afterwards, one judgement at a time. That is the owner's point: the looks were good. (That a line is there does not say it is the roof's edge: a window's top and siding are lines too.)
  - By the looks: 1,088 of 1,447 are of photos that could not be trued, and 980 show the wall at under 10 px a foot: of these 25% lie on a line within reach, of those at 10 px a foot or more 49%.
  - By askings, one walk at one run by itself, most is lost earlier: 236 of 569 ft at "too few photos agree".
  - Put aside as another thing's: 128 lines, 27 borne out by step 8's own test; those that could give an edge where none is placed: over 43 ft of wall, 27 of it by another walk. By the lidar, a loose check, 9 of the 120 not already told lie by a roof edge of its own, where 4 of 128 would by chance.
THE SAME ON THE FIRST LOT (el1 52275810933; the judged numbers are eb1's; HARD): of 101 ft that could be told, no piece 0; too few photos agree 12; over 3.6 ft out or behind 7; past it not told 23; how far out not sure 15; a possible cable 11; sure, not borne out 21; PLACED 12. So a line is agreed on along 89 of 101 ft.
  Put aside: 143 lines, 49 borne out, over 34 ft of wall where no edge is placed. By the lidar, the loose check, 15 of the 136 not already told lie by a roof edge of its own, where 6 of 143 would by chance.
  FIVE OF THE TEN WALKS ARE NOT IN IT AT ALL, none of their photos being laid on that map (1,573 of 3,176 photos): what they saw of the roofs is not asked.
WHAT FOLLOWS (a guess, to be a rule of its own and never tuned on this score): each photo-line judged by itself throws away what the lines say together. One edge runs the length of a wall, and is seen by six walks and by the depth of its underside (6.84); the judging should be of the whole edge, with all its witnesses. The owner's own marks on the photos, if any are made, are the truth to judge it by.

### 6.83 Tree trunks from the walks: does the phone's depth hold a trunk at all? (written 2026-12-28 BEFORE IT IS BUILT OR RUN; bench task `trunks`, scan/tools/trunk_probe.py; no live step reads it)

WHAT IT IS FOR. The owner, 2026-11-22: later walks "automatically place fences, trees (atleast the trunks, but ideally the branches as well...)"; and trunks as marks by which a later walk finds its place. trunks.py finds 1 in 10 (6.35).
WHY A PROBE FIRST: 6.82's finder was built whole on made-up yards and stopped on real photos in minutes. So nothing is searched for: we ask where a trunk is KNOWN to stand. If the depth does not show those, no finder is written.

READ ALREADY, no new run (HARD, log of sh7, 51481154471): of the 40 pairs of a walk and a twin upright, 25 were passed within 13 ft and 33 within 20 ft; trunks.py found 17% / 11% / 12% under 6.5 / 13 / 20 ft. So the walks came near (whether the phone looked that way is not told). Only 2 of the 8 uprights may judge a place.

#### (1) THE PROBE
KNOWN PLACES, two sets:
  - The twin's uprights known by two passes, lock box left out: 8 in sh7, trunks or posts. The tape pole and stems in clumps are told apart and not counted. Asked of the five old walks (graph g9a, clean c2, tie tg9a). The twin only judges.
  - The owner's 11 taps, on walk 1795293018927 of the first lot: the only trunks a person has named, in the walk's own frame, so no laying enters. The owner called about 4 "very sparsely visible". The task puts its old grids right first (tune_lag.py).
PHOTOS: those whose raw depth grid says it is in the picture's frame. On the second lot 58 to 68% could be put back (6.4), on the first lot's nought to 60% (l1lag). The rest are NOT ASKED, never "not seen".
A PHOTO COUNTS for a place when it stands within 20 ft, has the place inside the picture, and most of the depth there is not 2 ft or more nearer (something in the way).
THE QUESTION, a walk's counting photos together, 1.5 to 6 ft over its own ground:
  - STEM: on the middle of the stem, the sure cells (0.3 or more) lie at its distance, 8 in either way;
  - SIDES: from 4 to 14 in past EACH edge, they lie 1 ft or more farther. A cell with no depth is no side.
  - SHOWN: stem and both sides each hold for half or more (the mean of the photos' shares), each from 4 photos or more.
  - The place may slide up to 12 in, in steps of 3 in, one slide for all the photos of a walk; the stem may be 5, 10, 16 or 24 in thick. WHY: a tap is on the bark, and twin and walks lie some inches apart. Made-up: a place 8 in off was shown 94% with the slide, 44% without.
CONTROL: the same place moved 5 ft, eight ways, slide and thicknesses alike; none within 2 ft of another known upright.
MADE-UP WOODS (HARD, made-up, 18 to 20 trunks a line; 14 trunks, 20 shrubs, a third of the cells missing in blobs, places 8 in off):
| | shown | moved |
|---|---|---|
| as it is; 6 cells in 10 missing | 94%; 94% | 4%; 4% |
| depth smeared a little; with three times the shrubs | 89%; 70% | 4%; 15% |
| smeared a lot (told 4 in too thin each side) | 44% | 4% |
| no trunk in the depth | 11% | 2% |

#### (2) THE RULE. No number here moves after the run.
Counted: things with 8 photos or more in a walk, not all from within 3 ft. One vote a thing: the mean over the walks that could ask it. Both lots together.
| | |
|---|---|
| GO | 50% or more shown, moved places at a third of that at most, 6 things or more |
| STOP | under 25% shown, or moved places at two thirds of it or more; 8 things or more |
| NOT TOLD | too few things for the word it would have had |
| BETWEEN | anything else |
GO asks fewer things: it only buys one more script, and a STOP closes the matter.
BETWEEN or NOT TOLD: no finder. The owner is asked for one thing, to tap every trunk they are sure of in the 3D view of one second-lot walk (the button is there). The probe is run once more on those, by the same numbers.

PRINTED BESIDE, in no rule:
  - first the depth itself: the share of cells told, how many in a row are missing;
  - for each thing not shown, why: no cells on the stem / the depth goes through it / stem there but a side runs on / hidden;
  - one side only; by distance (6.5, 13, 20 ft); each lot; the 2 uprights that may judge a place; those the twin saw by one pass only;
  - slide and thickness against the twin's;
  - for the 3 nearest photos of each thing, one row of depth across it in feet from its own distance, such as `+9 +9 . 0 0 0 . +7`. That shows the real grain and tells no place.
Counts and inches only. No lidar is read. Walk 1798409126535 is refused by its number.
A STOP MEANS: "no cells", the phone gives no depth on bark; "goes through", its depth smears trunks away; "a side runs on", brush: the stem is there and cannot be told from what stands beside it. All three CLOSED for this depth. Photo edges alone place a trunk 9 to 30 in off (made-up): another design, not a way round.

#### (3) THE FIRST DESIGN'S FAULTS (one attacked it; its numbers)
MENDED: 1 its file list read no depth at all (the mended grids' keys lie in mend-<walk>.tar); no grids now says VOID, not STOP. 2 a wall between two windows passed as a trunk: a side must be SEEN farther. 3 photos asked singly died of holes: pooled. 6 one vote a thing, the distance said. 8 a grid holds range along the ray, not depth along the axis; and no lattice, which broke with the phone tipped. 11 photo edges and crops left out.
MENDED IN (4): 4, 5, 7, 10.
NOT MENDED: 9 putting a grid into its picture leaves empty strips beside near things. Today's app does the same; they cost sides and never make one.
OTHERWISE THAN THE ATTACKER'S PROBE: the slide; 6 things for a GO.

#### (4) IF IT GOES ON
STEP 2, THE BLIND LOOK, one more bench script, its rule fixed now. In each old second-lot walk by itself: photos of about 3 s laid together, the same stem-and-two-sides looked for everywhere. A FIND: 4 photos and a third of those that could see it, within 13 ft or from 13 to 20 ft, either will do. Tried first on made-up woods and a windowed wall. Finds within 2 ft of a building, deck or fence label are told apart, never dropped; the bars are read on the others.
Each find is then asked of every OTHER walk by the question of (1) and its count of photos, not whether that walk also "found" it. One vote a place.
| | GO | STOP |
|---|---|---|
| finds a walk, the middle walk | 8 | under 4 |
| shown by the other walks | 45% and 4 times the moved places | under 25%, or under twice |
| looked through by them (most photos see past it) | a third of the moved places' share at most | two thirds or more |
All three GO: the finder. Any STOP: closed. Between: told, and the owner's taps asked for. Beside it, in no rule: the twin's uprights found, within 12 in and 3 ft (what the twin lacks is NOT KNOWN, never false); the same between passes of one walk 40 s apart; trunks.py on the same terms, with and without its "standing free". If trunks.py does as well there, it is kept and nothing is built.

THE FINDER, only then: all laid walks together; place and thickness each with its doubt; thickness from the photos' edges, searched only where the depth names a stem; foot on walk-ground.js's ground; lean kept. Its own bars are written after step 2's numbers and before its first run, each walk left out in turn. The aim is the goal's: half of the places within 6 in. The 11 taps are no fresh judge: trunks.py and this probe have used them.
  - On the map, behind a switch: only what two walks, or one from two sides, show, and most photos name a plant or tree. The rest is "upright, not named". A post is never called a tree.
  - Nothing is dropped, moved or named by the lidar or the twin. If the lidar were ten years old and wrong here, this would throw away: nothing.
  - Walk 1798409126535 is the one proof, once, with all frozen.

LANDMARKS: a later step with its own rule. First only a second witness to a place the photo ties propose: three stems agreeing at the place as given held in 63 to 82% of right places and 0 of 150 wrong ones (made-up). It says yes or nothing; missing stems are no "no". Any upright serves, posts too. First to be counted: how many lost stretches pass six stems and are left unsettled by the photos. If next to none, landmarks add nothing.

COST FOR A NEW WALK: some 10 s of one core for 900 grids (made-up), light enough for the phone itself (a guess); photo edges a minute or two (a guess). No graphics card, no model; far under 10 cents.

GUESSES THIS STANDS ON: the bars; that bare twigs beside a stem let the depth behind be seen (made-up shrubs were solid); that walk 1795293018927 kept its raw depth and enough of it can be put back.

AS BUILT (2026-12-28; scan/tools/trunk_probe.py; made-up data only, nothing real asked yet). One built it, one tried to break it, one mended it; no number of (1) or (2) moved. Made-up woods, the phone also held 35 degrees up and down (shown / moved): as it is 92 / 8%, smeared a little 83 / 4%, three times the shrubs 70 / 15%, smeared a lot 50 / 3% (GO, exactly at its bar), no trunk 4 / 7% and bark with no depth 4 / 6% (both STOP). No yard without trunks gave a GO. SAID BEFORE THE RUN: (a) a walk laid 2 ft or more beside the twin reads as "the depth goes through it". So each place not shown is asked again 2 ft off, in no rule: laid 2 ft out 10 of 10 are then shown, with no trunk 0 of 19, among shrubs 5 of 15. If the known places' share is far over the moved places', a STOP is the laying's fault and closes nothing. (b) On slopes near 30% the ground told is up to 3 ft out; its error at the uprights is printed. (c) If one lot is not asked, the word says it is one lot's. (d) "No cells" is said only where under a quarter of the photos have cells. (e) NOT TOLD is likely: made-up walks of 150 photos asked 4 to 7 of 12 things.

RESULT (tk1 52270475022, 2026-12-28; HARD, on few things): GO, BY SEVEN THINGS. 71% shown, moved places 0%, and none of 20 moved places shown even when asked again 2 ft off.
| | shown | moved | things asked |
|---|---|---|---|
| the twin's uprights | 1 of 2 | 0% | 2 of the 7 counted |
| the owner's taps | 4 of 5 | 0% | 5 of the 11 |
| walk within 6.5 ft / 6.5 to 13 ft / 13 to 20 ft | 2 of 2 / 3 of 5 / none could be asked | 0% | |
The depth itself: 11 to 28% of a photo's cells told, 18% at the known places. Both things not shown had the stem there and one side running on (brush, or a neighbour as near).
WHAT IT DOES NOT PROVE, said before anything is built on it:
  - IT RESTS ON THE TAPS (5 of 7), AND A TAP IS NOT A FREE WITNESS: the owner tapped POINTS, and the points are the phone's own depth. So at a tap the depth is known to hold something. What the taps do add is that it stands apart from what is behind it, and that a place 5 ft away does not. On the twin's lot alone it is 1 of 2: nothing.
  - Where shown the place had to slide 11 to 12 in, which is as far as it may. A tap is on the bark, so half a trunk of that is right; the rest says a place by this is good to a foot, not to 6 in.
  - 25 of 46 askings had too few photos and 12 no ground of the walk's own by the trunk: trunks stand in beds and brush where few photos look.
  - 35% of the tapped walk's raw grids could be put back in their pictures' frame (58 to 68% on the second lot).
A FAULT OF ONE PRINTED LINE: "the walks' own ground less the twin's foot" says -685 ft: two zeros of height set against one another. The asking uses the walk's own ground alone and is not touched by it; the line's spread, 0.4 ft, is what it can be read for.
SO STEP 2 OF (4), THE BLIND LOOK, IS NEXT, by the bars written there and none moved: it is the real question (found without being told where, and shown again by the OTHER walks), and it needs neither the taps nor the twin.

STEP 2 AS BUILT (2026-12-28, scan/tools/trunk_blind.py; made-up woods only; no number of (4) moved). DECIDED BEFORE THE RUN:
  - A GO STARTS NO FINDER until the owner has looked at the drawn finds (edges.html). Shrubs with no trunk among them can say GO; over 4 ft tall they pass the second word (stems that go on up) too, in 3 of 5 woods.
  - TRUNKS.PY "DOES AS WELL" when its own word by the same three bars is GO and, where the blind look says GO, its middle walk has as many finds.
  - A STOP BY THE COUNT ALONE, under 8 places asked, builds nothing and is no word on the depth.
  - A STOP is the laying's, and closes nothing, if finds asked again 2 ft off are shown far oftener than moved places: made-up walks 2 ft apart say STOP with 10 of 20 against 13 of 80; a foot apart they still say GO.
  - Squares where a walk has no ground of its own are not searched; the share is printed.

STEP 2's RESULT (2026-12-28, run tb1 52289828091, the second lot's five walks): STOP BY THE COUNT ALONE. Finds standing free 0 / 0 / 0 / 1 / 1 a walk (GO 8 in the middle walk, STOP under 4) from 2,159 photos and 11,743 sq ft that could have held one; 0 places could be asked of another walk (8 wanted), so both shares are NOT TOLD. trunks.py on the same terms: 10 / 6 / 3 / 0 / 10 finds, 1 place asked, NOT TOLD; without its "standing free" 19 / 14 / 7 / 1 / 25, 7 places asked, shown 0%, looked through 14%: not as well. Neither found any of the twin's 12 uprights. So nothing is built.
  - HARD: this finder finds next to nothing on a lot full of trees. It is NO word on whether the depth holds a trunk: step 1 showed 71% of the known things where it was told where to look, and the blind look, told nothing, finds none of the twin's.
  - Of the squares four photos passed within 20 ft of, 7 to 26% were not searched, for the walk has no ground there. 11 to 28% of a photo's cells hold raw depth at all.
  - NOT KNOWN, and asked next, no number of the rule moved: at which step the known ones are lost.

WHERE THE KNOWN ONES ARE LOST (written 2026-12-28 BEFORE the run; trunk_why.py, word why=yes beside blind=yes; a reading, not a rule: it builds nothing and moves no number). The finder's own steps are counted as it takes them, for the twin's counted uprights, the owner's tapped ones in their own walk, and all squares. HOW IT WILL BE READ:
  - It is read only if the look is the same as tb1's (5 of 5 walks) and the probe shows what it showed in tk1.
  - Ended with most photos holding NO DEPTH at the place: not measured. Then depth alone finds no trunk here, and the next question is the names and the photos' own upright lines, as for the roofs (6.84 (9)). Ended with depth there but one side as near, or its edge untold: smeared, or too thin for the cells. Ended at the count of photos: too few looks. Known places that come back with 24 in of leeway, and moved ones that do not: the laying.
  - A step that is only too strict shows as known ones found again with that step left out WITHOUT the places in all growing alike. Were one loosened, it would be a new finder with a new rule, judged on walks not used here.
  - Seven things are few: a cause is said only where most of them end alike.

RESULT (2026-12-28, run tw1 52296600163; the look the same in 5 of 5 walks, the probe as in tk1, the word STOP as before). Two groups, two causes:
| | the twin's uprights, five walks (14 askings of 7 things) | the owner's tapped trunks, their own walk (7 askings of 7) |
|---|---|---|
| ended at | too few of their pictures hold it 5, no ground there 3, no depth on it 2, four later steps 1 each | one side stands as near as the trunk 3, each side told by 4 photos 2, 14 in off 1; found 1 |
| the photos that could see it: no depth on it / there, with a side as near / there, both sides farther | 57 / 10 / 2% | 5 / 45 / 17% |
| cells on its line with no depth | 87% | 67% |
| "something stands at that distance", still in: known / the same places moved 5 ft | 14 / 1% | 100 / 4% |
  - HARD: on the wooded lot the trunks are mostly NOT MEASURED: where a photo could see one, it had no depth on it in 57%, and half the time the walk had under 4 pictures of it at all. The probe's 71% came from taps, and a tap is a point of the phone's own depth.
  - HARD: where there is depth, something standing at the known distance tells a trunk from the same place moved 5 ft (100 against 4%); what fails is the open air beside it (one side is as near in 45%: brush, ground, or the trunk smeared: not known which).
  - No single step left out cures it: 0 or 1 more of 14 found, and at most 3 of 7 of the taps. The laying is not to blame (24 in of leeway brings back no more of the twin's).
  - A trunk is 2 to 13 cells wide in these photos: wide enough to be SEEN. So, as for the roofs (6.84 (9)), the next question is the picture's own: upright stripes, their bearings from many places, the depth only as one witness more.
CLOSED by it: trunks from raw depth alone, on such a lot. Not closed: trunks.

### 6.84 A roof's edge from the phone's own depth, seen from below (written 2026-12-28 BEFORE IT IS RUN on a real photo; bench task `undersides`, scan/tools/eave_edges.py; no live step reads it)

WHAT IS ASKED. The owner, 2026-12-28: "Why can't the AR just find roof edges?", and of eaves seen from underneath: "That's exactly what we need." Going up a picture past an eave, the distance comes TOWARD the phone (wall, underside, gutter), then jumps away, or stops where the names say sky or tree. The last near cell is the roof's edge, in 3D.
NO GATE: 6.82 stopped before one real edge was asked for. The first run here looks for edges, says how many feet, and why where there are none. The self-test only shows the program is not broken.

#### (1) THE STEPS ([M] measured here on real walks; the rest set on made-up houses)
1. DEPTH: each kept photo's raw grid, sure 0.3 or more [M], in its picture's own frame, within 26 ft [M]. A walk with no such grid is VOID. A grid whose every cell is "as sure as can be" is the smoothed depth handed over, which bends the step into a ramp (made-up: the edge 13 in too far in): searched apart, told apart, in no count.
2. NAMES: the yard labeller's beside the photo, else the phone's, mended. A cell named sky has no distance: near depth bleeds into the sky about it. The share that bled is printed.
3. Each photo TURNED UPRIGHT: columns of one bearing, so a tipped phone changes nothing.
4. AN EDGE POINT: a sure cell 6.5 ft or more over the walk's own ground; what is told in the 4 cells under it is no more than 6 in nearer; in the next 8 nothing is as near; within 4 cells the distance is 1.5 ft or more farther, OR within 5 the names turn to another thing. It is put halfway to where that begins. Where the walk saw no ground there, the ground at the camera stands in; counted. With none there either the point, and its column, is left out of everything; counted apart.
   HANGS: what is told from 6 in to 5 ft under it, named building or nothing, lies in its MIDDLE 5 in or more farther back; two cells at least, else the point has no voice; the line's points settle it. FLUSH: not: a wall's top, or an eave whose underside gave no depth.
5. LINES, a walk by itself, at any slope: the line most photos agree on, then the next; points named building first, then the rest. A photo speaks for a foot by an edge within 6 in of the line, there or in the next foot. A FOOT STANDS with 4 photos, not all from within 3 ft, that are half or more of those that could tell. Against it: photos that look through the place, see it go on upward, or have their edge elsewhere within 3 ft. Three feet in a row.
6. EACH LINE: place, doubt (spread between spells 10 s apart, 3 in at least), photos, spells, its name, and what is past it. Porches, bays, decks' undersides, awnings and limbs are told apart by name, never dropped.
7. ROOF EDGE = named building, hangs, and no wall stands on over it. "Stands on": building or unnamed cells 2 to 7 ft above the line, within 1 ft in or out of it, in 3 photos and over 30% of those that could tell. Such feet (deep window glass, or a roof before a higher wall) are told apart, not dropped.
8. Each foot once over the walks. Walks not laid on the others, or whose heights could not be set on theirs, are searched and told apart: they count against a STOP, never for a GO.
NOT FOUND BY ITS NATURE: an edge seen from right UNDER it, looking out (a porch overhead): there the distance jumps nearer going up.

#### (2) MADE-UP HOUSES (HARD, of the code only; a walk of 260 photos, 218 ft of true edge, 153 with two storeys, 172 at 12 in 12; the mean of three)
| | roof edge, ft | wrong | off, in, 50 / 80%: out; high |
|---|---|---|---|
| a third of the cells missing | 146 | 0 | 0.5 / 1.0; 0.8 / 1.6 |
| the same, 2% more noise | 142 | 0 | 0.7 / 1.3; 1.1 / 1.8 |
| 8 in 10 missing | 89 | 0 | 0.5 / 1.0; 0.8 / 1.3 |
| WORST: 6 in 10 missing, smeared, 6 in 10 of the trim with no depth, a fifth misnamed, photos 3 in out | 73; 8 flush | 0 | 1.4 / 3.1; 2.7 / 4.1 |
| WORST, 8 in 10 missing | 24; 3 flush | 0 | 2.2 / 3.7; 2.6 / 4.6 |
| WORST, two storeys | 17; 2 flush | 0 | 2.5 / 3.5; 3.2 / 4.3 |
| two storeys, window glass 5 ft too deep | 73; 4 flush | 0 (36 more told apart) | 0.8 / 1.3; 0.7 / 1.1 |
| roof of 12 in 12, nothing behind it | 119; 4 flush | 0 | 0.4 / 1.1; 0.9 / 3.0 |
| near depth bleeding 3 cells into the sky | 143 | 0 | 0.7 / 1.2; 0.9 / 1.6 |
| trim that never has depth; with 2% more noise | 0; 29 flush. 0; 28 flush | 0 | |
| walls with a flat top, nothing hangs, 2% more noise | 0; 116 flush | 0 | |
| the smoothed depth handed over, if it were counted | 77 | 3 | 12.6 / 14.8; 2.4 / 5.0 |
| no house, hedges and trees, WORST | 0 | 0 | |
Rakes are 23 to 48 ft of these where the depth is fair. A second walk 5 in off found 86 to 97% again of what it could tell; WORST 44, 65 and 65%; moved lines 0 to 4 ft. So WORST may fail the half.
NOT KNOWN: whether real depth holds a plain white soffit or gutter at all. If not, this gives flush feet and few that hang, and "no depth at the edge". A wall the phone bulges outward low down, or an eave under 5 in deep, reads flush too.

#### (3) THE NULLS, through the same steps
- MOVED: each photo by itself up to 6 ft either way, the mean of three draws, for one draw swings (made-up, one walk: 27 ft of 145, single draws 0 to 56; WORST 0; 900 photos, a real walk's size: 9, 16 and 22%).
- LOW: the same search 2 to 5.5 ft up (made-up 0). No pure null: a deck's rim named building overhangs low down in truth, so it may withhold a GO and never says STOP.
EACH WALK IS HELD AGAINST ITS OWN: its null ft beside its own roof edge ft, then both added up over the walks. Five walks find one eave, once; their chance lines fall in five places and add up. Five walks of one house (260 photos each): moved 11 and 14%.
A search ends after 150 lines tried in vain or 80 found, the true one and the nulls alike; where a null was cut short that is printed.
- For "found again": the other walk's lines moved 4.5 and 6 ft in and out.
They say "not by chance". They do NOT say "no false edge", and nothing here sees an error all photos share: near depth bleeding 3 cells past every edge puts lines 3.8 in out and 4.8 high, depth 3% short for each 10 ft past 10 (6.14) puts them 4.9 in out (both made-up), and two walks would agree on it. 6.14's own reading of the depth against the twin is harder than these yards: walls right 41% at 6 to 13 ft, 26% at 13 to 30. Only the twin's gutters could show it, and near looks held against far ones on one line, which is printed.

#### (4) PRINTED
Photos asked, cells told; feet by name, hangs or flush, what is past, height, walk, spells; points by the depth's step, the name's turn, or both; near against far; the nulls. Of the building wall the walks hold, ft with an edge. Off the other walks, the twin's gutters and the lidar's roof edge (a loose check, in no rule).
WHY NOT, of the columns whose building ends in the picture by name: no depth on the building | too far | low | no depth at the edge | a plant before it | the depth goes on past the name's end | the gap wider than 4 cells | too little told under it | something nearer over it | no ground known there; beside it, building running out of the picture.
THE FUNNEL, of the edge points: in a line that stands | under 4 photos | all from one place | most look through, see it go on, or have their edge elsewhere.
PRIVATE, undersides-<run>.json (kept before the judges are asked, and again with the word): the lines, and by photo the edge cells and the lines' ends in 0-1 coordinates, name, hang, and the bare tops with their reason, to be drawn on the owner's photos.

#### (5) THE RULE, each lot by itself, the new walk by itself. No number moves after the run.
| | GO | STOP |
|---|---|---|
| roof edge | 40 ft | under 15, with all flush, unlaid and wall-over ones counted in |
| moved, of the walks' own feet added up (3) | a third at most | two thirds, with 15 ft of roof edge or more |
| low, the same way | a third at most | never |
| found again (18 in out, 8 high; first lot 12), of the feet another laid walk could tell (4 of its photos, not from one place, told a building's edge point within 3 ft) | half, 3 times the moved lines', and 20 ft that could | never |
| off its nearest line within 3 ft (of up to nine walks, which flatters the first lot), in: out; high | 8 / 14; 6 / 12 (first lot 12 / 20; 10 / 15) | never |
| the twin's gutters, with 3 and 20 ft | neither middle over 12 | never |
The 40 and 15 are 6.72 c's, the inches 6.82's; the 300 and 2,000 below are guesses of enough.
NOT TOLD: under 300 photos asked (100 for one walk alone), or under 2,000 columns that COULD have told: the building's distance told within 26 ft, high enough, its top in the picture. GO: every line. Else BETWEEN; where only the last three lines fail, "the edge is seen, its place not proved".
GO: worth putting into the map behind a switch, beside the lidar's edge, never over it. A GO with the gutters NOT TOLD says "place not proved against an error all photos share". A STOP closes only what WHY NOT names. BETWEEN: the owner sees the pictures first.

#### (6) THE RUNS
Three, one commit, one day, nothing tuned between: the second lot's five old walks; the first lot's ten; walk 1798409126535, made for roof edges, on its own feet, the five only bearing it out (`stands=`). NO STOP is written for this depth until all three are read.
COST FOR A NEW WALK: some 5 to 30 s on two cores (made-up; the nulls, asked four times more, are the bench's), no card, no model; far under 10 cents, and light enough for the phone (a guess).

#### (7) THE FIRST DESIGN'S FAULTS (one attacked it on made-up yards)
MENDED: 1 it did not count an edge with "building past it", which over a low eave is mostly the eave's own roof: 0 of 157 ft counted at 12 in 12; now step 7. 2 it refused the walk made for this until the old ones were read. 3 its STOP called unknown false. 4 "could tell" let in any photo with depth near: a good tool failed the half on one yard in four (the old share is printed beside). 6 bleeding into the sky lost edges silently: 76 ft fell to 34. 7 WHY NOT was one catch-all; the funnel is new.
SAID, NOT MENDED: 5 the error all photos share, (3).
LEFT OUT: ARCore's planes. Their outlines run up to 12 ft past the house (docs/SCAN-PLAN.md 112, 113) and would decide nothing.
A CHECKER'S, ALL MENDED BEFORE ANY REAL WALK WAS READ (so (1), (3) and (5) are not as first written; no bar of (5) moved, but what is held against what did, and LOW lost its STOP): 8 the moved null added up over the walks while the edge did not: a tool with no fault in it was told to STOP on five made-up walks (70%) and on ten (86%); now (3). 9 HANGS was the farthest single cell of up to 60: a flat wall with 2% more noise gave 67 to 73 ft of roof edge; now the middle, and 0. 10 the null was cut short after 20 vain lines, unsaid: 9 ft where 42 were. 11 a walk with no ground read as STOP; now VOID. 12 LOW could STOP a lot for its deck.

#### (8) AS BUILT (2026-12-28, made-up data only; one built it, one checked it, one mended it; no real walk or photo read yet)
eave_edges.py, 771 lines with its self-test (asked for: 300 to 450). The self-test, about 3 minutes, holds: a plain house, WORST, trim with no depth, flat walls with 2% more noise, hedges, a walk with no ground, five walks of one house (GO, moved 9%), and the whole run on files with two walks of different turn, shift, size and height, the edges right on the map, against a twin's gutters and in the photos' 0-1 coordinates. No mended grids, no ground, or the smoothed depth alone: VOID, never STOP. A judge that fails, or time running out after the search, leaves what was found in the private file and says NOT TOLD; a fetch of mended depth that fails stops the run, and is not taken for "none kept".
STILL TRUE: one walk alone may stand near the third by chance (26% on one yard). WORST may miss "found again on half" with two walks (five: 132 ft of 144, 157 ft of roof edge). An error all photos share is seen by nothing but the twin's gutters.

#### (9) RESULT (2026-12-28; runs unn 52286633846, un2 52286692726, un1 52287845134; one commit, nothing tuned between)
| | walk 1798409126535 alone | second lot, five old walks | first lot, ten walks (2 VOID, no mended depth) |
|---|---|---|---|
| THE RULE | GO, place not proved | BETWEEN: the edge is seen, its place not proved; found again on under half | GO, place not proved |
| roof edge, each foot once | 62 ft | 51 ft (and 9 unlaid) | 49 ft (and 30 unlaid) |
| the walks' own added up / moved / low | 62 / 0 / 0 | 73 / 1 / 0 | 119 / 1 / 0 |
| found again, of what another walk could tell | 23 of 28 (moved lines 0) | 13 of 37 (0.2) | 35 of 44 (9) |
| off that walk's line, out; high, in (50 / 80%) | 2.7 / 11.1; 5.0 / 5.9 | 1.4 / 1.8; 1.2 / 3.2 | 1.0 / 5.0; 1.8 / 2.8 |
| past it: sky / plant or tree / building, ft | 39 / 14 / 9 | 37 / 14 / 0 | 49 / 0 / 0 |
| a rake (over 1 in 6), ft | 44 | 36 | 20 |
| the twin's gutters: one line over 3 to 4 ft, out; high, in | 3.6; 1.2 | 2.3; 0.6 | no twin |
| the lidar's edge, a loose check, out; high, in | 16 / 55; 9 / 137 | 16 / 57; 11 / 53 | 8 / 12; 4 / 10 |
HARD (three runs, two lots): real depth does hold eaves and rakes from below, and what it finds is not chance: 254 ft over the walks, 2 ft in the moved photos, 0 low down. The lidar sees 1 m squares; on the open first lot the two agree to 8 in out and 4 high in the middle; under the second lot's trees they do not, and which is wrong there is NOT KNOWN.
WHAT IT DOES NOT HOLD: most of a roof. 12 to 28 ft of the 162 to 251 ft of building wall the walks hold have an edge over them. WHY NOT, of the columns whose building ends in the picture: no depth on the building 31 to 39%, no depth at the edge 15 to 31%, too far 9 to 11%; and on the old walks as many columns again where the building runs out of the picture. Of the edge points, 31 to 47% stand in lines of under four photos.
THE EDGE POINTS STAND BY THE NAME'S TURN (83 to 93%), not by the depth's jump: the labeller says where the building ends, the depth says how far off that is. So the names are worth asking where the depth is silent, once a line's place is known.
STANDS TILL: a doubt of 3 in is the tool's own floor; the place against an error all photos share is told by one gutter of 3 to 4 ft on the second lot and by nothing on the first. No STOP is written for this depth. The owner sees the pictures next (edges.html, tool=undersides).

### 6.85 Whole roof edges: a line the depth holds, carried on by where the building's name ends in photos that have no depth there (written 2026-12-28 BEFORE IT IS BUILT OR RUN on a real photo; one designed it, one attacked it, this is the mended text; bench task `undersides carry=yes`, scan/tools/eave_carry.py; no live step reads it)

WHAT IS ASKED. The owner, 2026-12-28: "There were plenty of good looks at roof edges. Why can't the AR just find roof edges?" 6.84's lines are true-looking and short: 62, 51 and 49 ft, over 12 to 28 of the 162 to 251 ft of building wall held. What is missing there is depth, not sight (6.84 (9)). So two questions, each with a word of its own:
  A. CARRIED: once the depth has said where a line stands in 3D, how much farther do the photos show the same edge running?
  B. BY NAMES ALONE: over a wall the walks hold, do two walks, each by itself, show one line where the building ends, with no depth at the edge at all?
Neither asks what stands behind. Neither reads the lidar or the twin.

#### (1) WHAT THE PROTOTYPES SHOWED (HARD, of made-up yards only; scratchpad whole/ and attack/)
6.84's own house with a higher storey behind, some 218 ft of true edge; each walk's depth told on a third of each side only; photos of 288 x 640 with siding, windows and shingles, line pieces by edges.py's own finder; names on the kept grid (72 x 128: a cell is 1.6 in at 15 ft), edges wandering 2 cells, 15% of cells named wrong; photos 3 in and 0.3 degree out. Four walks of 200 photos, laid 0, 4, 8 and 12 in off. A JOG yard: the house's eave goes on as a wing's eave at the same height, set back 2.5 or 5 ft. Settled on seeds 5 to 7 and the 2.5 ft jogs; 11 to 13 were fresh; no jog yard was kept fresh.
A, ft a yard:
| | seeds 5-7 | fresh 11-13 | jog 2.5 ft: first design / now | jog 5 ft: first / now | one walk alone |
|---|---|---|---|---|---|
| true edge covered by depth lines, then carried | 86 -> 146 | 81 -> 155 | 76 -> 120 / 120 | 60 -> 96 / 88 | 22 -> 47 |
| feet put down (one edge may be carried by two walks): right / 1.5 ft off or more, or past the end | 159 / 11 | 176 / 6 | 82 / 28; 82 / 14 | 78 / 2; 62 / 7 | 25 / 0 |
| lines moved 3 ft; each photo moved up to 6 ft | 3; 44 | 7; 42 | 24; 14 / 7; 26 | 22; 8 / 13; 27 | 1; 9 |
| KINKED: the known part true, all past it 3 ft beside | 4 | 7 | 8 / 7 | 16 / 9 | 2 |
| hidden third, the photos that gave its depth silent there: back; the moved lines' | 56 of 61; 2 | 44 of 51; 3 | 40 of 46; 3 (now) | 26 of 38; 3 (now) | 4 of 13; 0 |
| off another walk's depth line, in, out; high (50 / 80%) | 4.2 / 6.9; 4.9 / 8.4 | 4.3 / 9.9; 4.0 / 9.2 | 17.9 / 29.2; 5.3 / 8.8, now 6.4 / 24.2; 5.9 / 10.4 | 1.6 / 4.7; 5.9 / 9.1, now 1.4 / 5.2; 6.8 / 9.1 | none to ask |
WALKS OUT OF PLACE (0, 12, 24 and 36 in off; before step 6 was added): all photos in one heap 132 ft, less than the line's own walk alone gives (134); the own walk first, the others each as one voice (step 5), 148. With all walks in place: heap 144, own 134, step 5 149.
B, ft a yard, over the four walls GIVEN whole and 3.5 in out of place (153 ft of true edge):
| | put down | right | wrong | walls moved 6 ft |
|---|---|---|---|---|
| all photos in one heap, lines of 8 ft (the first design) | 53 | 51 | 2 | 2 |
| the same, walks 0, 12, 24, 36 in off | 44 | 25 | 19 | 1 |
| the same, one walk 48 in off | 56 | 42 | 14 | 3 |
| the same, one walk by itself | 24 | 19 | 6 | 14 |
| the same, a raised deck on two walls | 49 | 5 | 44 (40 of it the deck's own foot) | 3 |
| NOW: two walks agree, each by itself, lines of 5 ft | 30 | 29 | 1 | 8 |
| now, fresh | 39 | 35 | 4 | 5 |
| now, walks 0, 12, 24, 36 in off | 12 | 12 | 0 | 5 |
| now, the deck; the jog | 10; 32 | 8; 29 | 2; 3 | 0; 2 |
B's lines were never seen to add more than some 3 to 4 ft to what depth and A had (the first design's; now not measured). It is asked because the real depth lines cover so little wall.
WHAT DID NOT PAY, AND IS LEFT OUT:
- Line pieces by themselves: they carry about as far, but moved lines go 25 of 72 ft too: siding, trim and shingles run beside every eave. They count only in a photo whose NAME ends on the known part (step 4).
- Asking of the other walks only those photos that agree on the known part: moved lines rise from 9 to 43 ft. Circular.
- Setting the line anew on the names: WORSE (2.1 -> 5.8 in off), for from low down the name ends on the roof behind the eave. The place stays the depth's.
- Lines begun from one photo's depth: 8 right to 6 wrong on one set. Not trusted.
- The depth's own word against a carried foot: it spoke against none of the 27 ft that were wrong on one set.
- The lens's bend (6.1): put wrongly on every photo it cost 4 ft of 146. The straight lens stays, as 6.84 has it.

#### (2) A: A KNOWN LINE CARRIED ON
1. LINES: 6.84's search again in the same run, no number of it moved; only lines with counted roof edge feet are carried. Those of walks not laid are carried by their own photos only, told apart and in no count. Which side is outward: as 6.84 has it.
2. PHOTOS: every laid photo of every walk with a height on the common zero, with depth or without; also those of walks that are VOID in 6.84 for want of depth, for only their names are asked. Within 60 ft, holding the foot, 0.6 ft or more outside the edge.
3. A PHOTO'S WORD ON A FOOT. In the picture, straight across the line at that foot, 30 px either way (of 288 x 640), the names of the kept grid (the yard labeller's, else the phone's):
   ENDS HERE: building on 4 of the 5 steps of 2 px inside, another name on 4 of the 5 outside, no more than 11 px (2 1/2 cells) from the line. FOR.
   ENDS ELSEWHERE within 24 px; or NOTHING OF A BUILDING under the line. AGAINST.
   GOES ON over the line: AGAINST, but only from a photo whose names do end within 24 px of this line on 3 of its known feet. Any other sees the edge's own roof behind it, or a higher one, and is silent. (A photo is about 10 ft wide at 15 ft: far from the known part this word is seldom heard. Step 6 stands in for it.)
   A plant under the line, or no clear answer: silent.
4. LINE PIECES: in a photo whose names end on 3 known feet (or half of those it holds), a piece of line that lies on the known part (4 degrees in the picture, 11 px, a quarter of it), and the pieces on that same picture line within 2 px: every foot they cover is FOR, whatever the names say there.
5. WHO IS HEARD. Each walk has one voice on a foot: FOR with 4 photos for it, not all from within 3 ft, that are at least as many as those against; AGAINST with 4 or more against and more than for. The photos of the walks with neither are put together and heard as one walk more. A FOOT STANDS when the line's own walk is not against it, some walk is for it, and either the own walk is for it or as many walks are for as against. So a walk laid 2 ft off cannot shout a true line down, and the foot is asked where the line's own walk stands.
   A LINE IS CARRIED only if half its own known feet stand by this; else it is told as NOT BORNE. From each end foot by foot; two feet nobody can tell are bridged and marked "between"; at the third the line stops.
6. ANOTHER EAVE IN THE SAME PICTURE LINE. A wing's eave as high as the house's and 2 to 3 ft farther back lies within 11 px of it from 18 ft away. So each carried foot is asked again with all past the known part standing 1.5, 2, 3 and 4 ft farther out and farther in: where any of the eight has over 1.25 times the photos for it, and one more (the sum over three feet), the foot does not stand and counts as spoken against.
7. HOW IT STOPPED: "it ends here" (2 of those 3 feet are spoken against: by the own walk, or by more walks than are for them; or by step 6, told apart as "it steps aside") or "nobody can tell". The first is a candidate end, not a measured one: in the first design it stood 0.9 ft short of the true end in the middle, a quarter 4 to 5 ft short or more, 13 of 134 over by more than a foot.
8. CORNERS, told and in no rule: two lines that are not each other's going-on (in the prototype: 20 degrees apart or more) and pass within a foot of one another, within 2 ft of both their ends. Made-up: 15 told in three yards, 0.2 to 1.2 ft off, 7 of the 36 there.
CLASS: "carried by names", with its known length, its photos and walks, and what bridged feet it has. It is never written as measured by depth.

#### (3) B: OVER A HELD WALL, BY NAMES ALONE
1. WALLS named building, 6.5 ft tall, 3 ft long, each once, as 6.82 step 1 has them (planes_of, rims_of, walls_of, words_of). A foot more is asked at each end.
2. EACH WALK BY ITSELF. Looks that climb 1 in 2 or more from the camera to the place (eaves.py's own word). From lower the name ends on the roof behind the eave.
3. LINES from the wall's face to 3.6 ft out, 6.5 to 22 ft over the ground, sloping up to 12 in 12, coarse then fine. Each photo's word by foot as (2) 3, with 8 px; pieces are not asked. "Goes on" is against only from looks that climb 0.6 in 1. A foot stands with 4 photos for it, not all from within 3 ft, at least as many as against; three in a row. The line with the most behind it, then the next on the feet left, three a wall at most; lines of 5 ft and more are kept.
4. A FOOT COUNTS WHERE TWO WALKS' LINES AGREE, 18 in out and 8 high (first lot 12), as 6.84 has "found again". The middle of them is its place. What one walk alone has is told beside it and counted nowhere.
5. WHAT IS PAST IT, by the photos for it: where most name a deck or a pergola, the building does not end there, that thing stands before it. Told apart as "a deck's foot, or the like", in no count.
CLASS: "seen by names, no depth", weaker than A. Told beside A, never added into its feet. For the new walk (`stands=`) it must be one of the two that agree.

#### (4) THE NULLS, by the same steps
- A, KINKED: the known part stays as it is, all past it stands 3 ft out, in, up and down; the mean of four. This one alone tries the CARRYING. A tool that runs every borne line on 10 ft both ways and asks no photo (made-up: 247 ft put down, 71 not right) gets: moved lines 14%, hidden third 60 of 61, off other walks' lines 4.3 / 6.8 out and 4.9 / 10.1 high, past a held corner 5%. It met every row of the first design's rule but the moved photos, at 38% where 33 was asked, and no STOP. Kinked: 100%.
- A, MOVED: each known line whole, 3 ft out, in, up and down, the mean of four; and each photo by itself up to 6 ft either way, the mean of three draws. They try whether a line is BORNE.
- B: the walls moved 6 ft out and 6 ft in, the mean of both. (A higher storey set back has a true eave there: harsh.) It does NOT see walks out of place or a deck: (1).
None sees an error all names share: a labeller that always ends the building a cell too far out, or rounds every corner off.

#### (5) TRUTH THAT NEEDS NO LIDAR
- A HIDDEN THIRD: each line of 6 ft and more has its outer third hidden, one end then the other; the line is set anew on the depth points left, and carried. THE PHOTOS THAT GAVE DEPTH POINTS ON THE HIDDEN FEET, or a foot beside them, ARE SILENT THERE: 6.84's points stand by the name's turn in 83 to 93%, so those photos would only say again what made the line. How much comes back, how far off the depth's own line; and of the lines moved 3 ft. (The place it gives is that of a straight line drawn a few feet on, not of the names.)
- ANOTHER WALK: carried feet against depth lines of walks other than the line's own, within 3 ft. (Its names took part; its depth did not.) THE ONLY ROW THAT SEES A LINE CARRIED ONTO THE NEXT EAVE. For B: against all of 6.84's depth lines, none of which took part.
- PAST A HELD CORNER, printed, in no rule: where two held building walls meet and none goes on in line, carried feet more than 3.6 ft past. Too blunt to judge by: it passed the tool that asks nothing, and saw no foot of the jogs.
- THE TWIN'S GUTTERS, as 6.84 has them (second lot).
- THE LIDAR'S ROOF EDGE: a loose check, printed, in no rule. If it were ten years old and wrong here, this would throw away: nothing (that line goes into docs/LIDAR-GATES.md).

#### (6) PRINTED
Known lines, borne or not and why not; ft carried, each foot once and not already 6.84's; of them bridged; how each end stopped, "steps aside" apart; by names, by pieces, by both; by the own walk's voice alone, by others' alone; feet where walks speak against one another; a table by known length and by how far carried. Rakes and level ones apart. What stands past them, by name. Corners told.
B: walls two walks could ask (4 climbing looks each, not from one place); ft two walks agree on, one walk alone, a deck's foot; walls with no edge of A over them; and the WHOLE: ft of held building wall with an edge over it by 6.84, with A, with B.
The nulls and (5). PRIVATE, eave-carry-<run>.json, and drawn on the owner's photos beside 6.84's (edges.html): depth, carried, bridged and by-names in four strokes, stops marked. The public log: counts, feet and inches; no place, photo name or map id.

#### (7) THE RULE, each lot and the new walk by itself; A and B each a word of its own. No number moves after the first real run.
| A, CARRIED | GO | STOP |
|---|---|---|
| ft carried, each once, not 6.84's | 25 | under 10, with 20 ft or more of known line asked |
| known feet in lines that are borne | half | under a third |
| KINKED, of what was carried | a third at most | two thirds, with 10 ft or more carried |
| lines moved 3 ft; photos moved, each of what was carried | a third at most | two thirds, with 10 ft or more carried |
| hidden third back, its own photos silent | half, and 3 times the moved lines' | under a quarter |
| there, off the depth's line, out and high each, in, 50 / 80% | 4 / 8 | never |
| off another walk's depth line, in, out; high | 8 / 14; 6 / 12 (first lot 12 / 20; 10 / 15), on 15 ft | never |
"Of what was carried" is each time all feet put down, the null's and the true ones counted alike. NOT TOLD: under 20 ft of known line asked, or under 15 ft hidden. All rows met but the last with under 15 ft to ask: BETWEEN, "the edge is carried, its place not proved: it may stand on the next eave". The twin's gutters may take a GO away as in 6.84 (3 gutters, 20 ft, a middle over 12 in).
| B, BY NAMES ALONE | GO | STOP |
|---|---|---|
| ft two walks agree on, each once, decks' feet out | 20 | under 5 |
| walls moved 6 ft | a third at most | two thirds, with 10 ft or more |
| off 6.84's depth lines, in, out; high | as A's row for another walk, on 15 ft and 3 walls | never |
NOT TOLD: under 80 ft of building wall that two walks could ask. With too few depth lines to judge by: "seen, its place not proved", which is no GO.
Anything else is BETWEEN.
WHERE THE BARS COME FROM: 15 and 80 ft, a third and two thirds, and the inches are 6.82's and 6.84's; 25 ft is half of what the poorest run had; the rest are guesses of enough, set under what the made-up yards gave.
CAN A GOOD TOOL REACH IT, CAN A BAD ONE FAIL IT: the four-walk yards meet every row of A (60 and 74 ft; kinked 2 and 4%; photos moved 26 and 23%). The tool that asks nothing is STOPPED by the kink, and so is one that is deaf to what speaks against (73%). The jog yards come out BETWEEN: 24.2 in at 80%, as they should. A good tool may miss: one small walk by itself carried 25 ft and got 4 of 13 hidden feet back; trees set right before the eaves gave 20 ft (the first design). B met 20 ft with walks well laid (28 and 35) and not with walks 12 to 36 in off (12): there it is BETWEEN, and that is the laying's word, not the names'.
GO for A: its feet may go beside 6.84's into a step DESIGNED for the map, behind a switch, each with its class, beside the lidar's edge and never over it. GO for B: the same, as the weaker class. BETWEEN: the owner sees the pictures first. STOP closes that question for names on this grid, not the AR.
A may GO where B stops, and the other way round.

#### (8) THE RUNS
6.84's three, one commit, one day, nothing tuned between: the second lot's five old walks; the first lot's ten; walk 1798409126535, its own lines and the walls it saw, the photos of all six speaking (`stands=`). No STOP is acted on before all three are read. These lots have been looked at in 6.82 and 6.84; nothing of (2), (3) or (7) was set on them but what 6.84 (9) says.
A SELF-TEST FIRST, on yards of these kinds. Four walks: A 40 ft or more carried right, wrong 1 in 8 at most, moved and kinked 1 in 4 at most, hidden third back 2 in 3; B 15 ft right, wrong 1 in 6 at most. A jog of 2.5 ft: wrong 1 in 5 at most, and the word is no GO. Walks 0, 12, 24 and 36 in off: A no less than its own walks alone. A raised deck: B counts none of its foot. Hedges 0. THE TOOL THAT ASKS NOTHING, put through the rule, is told STOP. And the whole run on files, as 6.84 has it.

#### (9) WHAT IT COSTS A NEW WALK
Beside 6.84's 5 to 30 s: line pieces 0.01 s a photo; A 37 s of one core for 14 lines and 800 photos (step 6 asks each foot nine times; plain code); B some 2 to 3 s of one core a wall for 800 photos, a minute or so for 27 walls. (Made-up; reading the photos not counted; more photos, more in the same measure.) Some two to three minutes of one core: well under a cent by 6.82's guess of 5 cents a core hour, beside the owner's 10 cents. No card, no model, no Modal, and nothing new kept by the app. The nulls and hidden thirds, some twenty times as much for A, are the bench's alone: give the run an hour or two, and out of time is NOT TOLD. Light enough for the phone (a guess, not timed).
BUILD: eave_carry.py, some 350 lines, importing eave_edges.py (read, searched, footing, once, again) unchanged but for one word that lets `read` give photos without depth; segs from edges.py; the walls from eaves.py. Copy from scratchpad: whole/carry.py (view, runs_on), attack/c2.py (tally with its kink, stands 'ownfirst', go), attack/a7.py (carried 'mended', the hidden third, the tool that asks nothing), whole/walls.py (wall), attack/a6.py (agree), attack/yards.py and whole/world.py for the yards.

#### (10) THE FIRST DESIGN'S FAULTS, BY WEIGHT (one attacked it on made-up yards)
MENDED: 1 no row of A's rule tried the carrying itself: a tool that asks no photo came within 5 parts in 100 of GO and met no STOP; now KINKED. 2 a line ran on along the next eave in the same picture line, 28 of 110 ft wrong on a jog of 2.5 ft, a third of all it carried past its own end; now step 6, 14 of 95; and no GO without the row that sees it. 3 B took all walks' photos in one heap: two walks 2 and 3 ft off made 19 of 44 ft wrong while its null stood at 1; now two walks, each by itself. 4 B called the foot of a raised deck a roof's edge: 40 of 49 ft; now told apart. 5 A's heap of photos let walks out of place shout true lines down; now step 5. 6 the hidden third was asked of the very photos that had made it; now they are silent (made-up it cost little, 168 -> 163 of 184; on real walks not known). 7 the row "past a corner of held walls" could judge nothing; now only printed. 8 one draw of moved photos swings; now three.
WHAT THE MENDS COST: at a jog of 5 ft step 6 covers 8 ft less and has 7 ft wrong where 2 were; the moved photos' share is twice what it was (12 -> 26%), nearer its bar.

#### (11) SPECULATION, AND WHAT IS NOT KNOWN
- Whether the real labeller's edge wanders as these do. If it rounds corners off, A stops short; if it takes a gutter for sky, all photos agree on a line some inches low and no null sees it. Only the gutters and another walk's depth can.
- Whether real photos agree across walks as well: 6.84's old walks found again under half of one another's edges.
- A jog of under 2 ft: not seen by step 6, and the line is then that far out of place on the wing.
- A carried foot has the depth line's own error, and more the farther it goes: made-up (the first design) 6 / 10 and 8 / 11 in (50 / 80%) off the true edge. That may do for a shade map; it is no tape measure.
- Made-up roofs are straight and meet at sharp corners. A hip or a porch roof in line with the eave was not tried. The pictures will show it.

#### (12) AS BUILT (2026-12-28, made-up data only; no real walk or photo read yet; no number of (2), (3) or (7) moved)
eave_carry.py (583 lines) and its yards and self-test eave_carry_yard.py (some 230): more than the 350 asked. eave_edges.py is imported; its `read` has the one word more (`every`), and without it does what it did. Drawn by eave_look.py as edgelook-carry.json, on edges.html as "Carried on" (?tool=carry): measured, carried on, bridged, not measured (by names alone), stops, a deck's foot.
IT IS THE PROTOTYPE'S TOOL (HARD, made-up): on seeds 5 to 7 it gives the table of (1) again: 86 -> 146 ft, 171 put down, 159 right, B 30 agreed and 29 right; on one yard every number but the photos moved (three draws now) was the prototype's own, foot for foot.
YARD BY YARD, which (1) does not show, A's put down / wrong and its word: seed 5: 199 / 35, BETWEEN; 6: 152 / 0, GO; 7: 162 / 0, GO; 11 (fresh): 115 / 0, BETWEEN; jogs of 2.5 ft: 86 / 7 and 104 / 20, BETWEEN both. B: GO, BETWEEN, BETWEEN, BETWEEN. The tool that asks nothing: STOP on all six. So a good lot may well be told BETWEEN, by another walk's line in height; and 32 of the 35 wrong ft on seed 5 hang on three lines of the walks laid 8 and 12 in off.
TWO CLAUSES OF THE SELF-TEST ARE NOT MET AS THEY STAND IN (8), and no number was moved for them:
- "wrong 1 in 8 at most": seed 5 has 1 in 6. The self-test is run on seed 6, which meets it; so it proves that the tool works, not how often.
- "Walks 0, 12, 24 and 36 in off: A no less than its own walks alone": met WITHOUT step 6 in all of eight tries (seeds 5 to 7, two or three draws each); WITH it missed in five of the eight (seed 6: 102 ft against 123), though the mean of the eight is 122 ft right against 98. WHY: step 6 counts the photos of all walks in one heap, so a walk laid 1.5 to 4 ft off has "more photos for a line beside" and takes true feet away. Step 5 was mended against that; step 6 was not. It costs feet and puts down none that are wrong. The self-test holds step 5 to the clause and prints both. What it means on real walks: "steps aside" is printed apart, and many of them on a lot whose walks lie badly is this and not a second eave. A mend (step 6 by voices, as step 5) is a change of the rule, to be written before a run and not after one.
WHERE THE TEXT COULD BE READ TWO WAYS, OR THE BUILD DIFFERS:
- A kept undersides-<run>.json does not save the search: it holds the lines and not the places of their edge points, which the hidden third needs. The search is run again (its nulls are not).
- "Within 24 px" is in truth 19 px for A and 21 for B: the five steps on each side must lie within the 30 px asked. As in the prototype.
- "Another name" is anything that is not building, a cell with no name too. A photo with no names at all is not asked.
- "25 ft carried" is each foot once and not 6.84's (two walks' lines of one eave are one); the shares "of what was carried" are of all ft put down, as (7) says.
- NOT TOLD is asked before STOP, and STOP before the rest. The last row with under 15 ft to ask is BETWEEN also where another row fails.
- A deck's foot is asked of B's nulls too. A deck's line takes its feet of the wall, so an eave over a deck may be missed. On the made-up deck two walks never agreed on its foot; the test shows the telling apart with all photos given twice over: 51 ft of foot found, all told apart.
- "Walls two walks could ask" is by foot, at the wall's known top. (3)'s 80 ft is held against that.
- A walk with no mended depth has no line, and its photos' names speak. An old walk whose names were not made by the yard labeller has none that lie on the picture, and is silent.
SELF-TEST, 9 minutes (550 s on 4 cores): 4 walks 152 ft right, 0 wrong, kinked 1%, lines moved 1%, photos 7%, hidden third 57 of 64; B 26 right, 0 wrong; jog 79 right, 7 wrong, BETWEEN; the deck 0 of its foot counted; hedges 0; the whole run on files; a walk without depth; no names at all: VOID, and no STOP.
NOT KNOWN TILL A REAL RUN: how the labeller's edge wanders; what it costs on ten walks (see TIME below); whether B can ask enough (in 6.84's file test no look at the wall climbs 1 in 2, and B is NOT TOLD there).
CHECKED AND MENDED BEFORE ANY REAL RUN (2026-12-28, by another hand; made-up data only; no number of (2), (3) or (7) moved):
- A HIDDEN THIRD WAS HELPED BY THE PHOTOS IT CALLS SILENT: step 6 still counted them, for the line and for the places beside it. Now they are silent there too: 60 -> 57 of 64 back on seed 6, 54 of 56 as before on seed 5. The prototype had the same fault, so the shares back in (1) are a little too good.
- "Borne or not, AND WHY NOT", which (6) asks, was not printed. Now, of the known feet of lines not borne: how many stand, how many are spoken against, at how many nobody could tell. The bar stays; but a STOP for "under a third are borne" where nobody could tell is too few looks, not a word against the edge, and is to be read so.
- 6.84 says when a cap on lines was reached; this search did not. Now it does.
- A run all VOID ended green. Now it ends red and says that it is no STOP, for `undersides` with and without carry=yes.
- The page said of B's edges that the phone had no distance there. B never asks the distance, and some of its feet lie by measured ones: now "no distance was used for it".
FIVE WALKS ON FILES, each of another turn, shift, size and height; one put by the reference, one half laid, one without names, one without depth; a photo in three without depth: every edge kept lies by a true one, 0.1 to 0.5 ft off in the middle, 2.4 at the worst (0.2 and 1.0 for the measured), none past an end; only the laid part speaks; the unlaid lines are told apart; the walk without depth has photos with edges drawn. B found 9 ft by two walks there, 0.15 ft off, and in another such yard 3 ft, 1.4 off. No line of the log was longer than 474 of its 885 letters.
TIME, 4,000 photos of 6 walks, 4 cores: A with its nulls and hidden thirds some 2 s a line, B with its null some 8 s for a piece of wall of 10 ft: a real run is some 5 to 15 minutes after the self-test, most of it reading.
STEP 6 BY VOICES, AS STEP 5, TRIED AND NOT TAKEN. The bar for taking it was set before the jogs of seeds 6 and 7 were tried (5 was known): the clause of (8) met in every try, and wrong feet on jogs of 2.5 ft no more than 3 in 100 above the text's own way. Put down / wrong on the jogs of seeds 5, 6 and 7 together: as the text has it 309 / 31 (10%); each walk one voice 293 / 43 (15%); the own walk first 355 / 57 (16%). Both ways meet the clause in all of ten tries, and both let more lines run on along the next eave, which is what step 6 is for. So it stays as written, and "steps aside" is read as said above.

#### (13) RESULT (ecn 52329441392, ec2 52329561587, ec1 52331689363; 2026-12-28, one commit 70510758, nothing tuned between; about 11 min each, some 9 of them the self-test; HARD)
| | walk 1798409126535 | second lot's five | first lot's ten (1 VOID) |
|---|---|---|---|
| A, CARRIED, THE WORD | **GO** | **BETWEEN** | **GO** |
| 6.84's own edge, then carried beyond it, ft, each once | 62, +100 | 51, +64 | 49, +82 |
| known feet in lines borne | 62 of 62 | 69 of 73 | 119 of 119 |
| of what was put down: kinked, moved 3 ft, photos moved | 10, 20, 15% | 21, 34 (a third at most), 30% | 2, 1, 1% |
| hidden third back; the moved lines' | 17 of 24 ft; 3 | 29 of 30; 4 | 44 of 54; 0 |
| there, off the depth's line, 50 / 80%, in: out; high | 0.5 / 2.0; 1.0 / 1.4 | 0.9 / 1.8; 1.0 / 2.2 | 1.2 / 2.4; 0.7 / 1.8 |
| off another walk's depth line, in: out; high (ft asked) | 5.6 / 10.0; 1.7 / 6.6 (16) | 1.7 / 3.7; 7.8 / 15.6 (27): high MISSED | 6.7 / 10.3; 5.2 / 7.8 (31) |
| B, BY NAMES ALONE, THE WORD | **BETWEEN** (its place not proved: 10 ft of depth line beside it) | **NOT TOLD** (31 ft two walks could ask) | **GO** |
| ft two walks agree on; walls moved | 27; 5.5 | 17; 2 | 64; 16 |
| off 6.84's depth lines, in: out; high (ft) | 1.8 / 4.5; 4.2 / 7.2 (10) | 4.0 / 5.3; 4.3 / 7.7 (5) | 5.0 / 11.0; 9.0 / 14.8 (17) |
| THE WHOLE: held building wall, ft; with an edge by depth, with A, with B | 251: 28, 73, 82 | 164: 28, 45, 50 | 162: 12, 34, 69 |
| the lidar's edge beside A, a loose check, in: out; high | 8 / 16; 10 / 17 | 12 / 20; 9 / 54 | **59 / 59; 37 / 114** |
| beside B | 12 / 16; 4 / 15 | 12 / 20; 5 / 15 | 8 / 14; 10 / 16 |
SO THE OWNER WAS RIGHT: the AR finds roof edges, and by the photos it finds two to three times what the distance alone gave. "Nobody can tell" stopped not one end on any lot: the lines ended because the photos said so.
WHAT IT IS NOT YET: a third of the held wall (82 of 251, 50 of 164) or two fifths (69 of 162) has an edge over it. Where the rest is lost is NOT KNOWN: walls nobody looked up at, walls with no roof edge over them, or edges missed.
WHAT MUST BE EXPLAINED BEFORE ANYTHING GOES TO A MAP: on the first lot half or more of A's carried feet lie about 59 in out from the lidar's edge, where the lines they were carried from lay 8 (6.84 (9)) and B's lie 8. 59 is next to the 5 ft at which that check stops looking, and the 50 and the 80% are one number, so it is most likely ONE long stretch (INFERRED). It may be a line carried on along the wrong thing, a rake, or a roof the lidar has
otherwise; no lidar number may decide it. Its own nulls and the other walks' lines (6.7 in) say nothing against it, but the nulls do not see an edge that all photos share, and only 31 of 196 ft had another walk's line to be asked of.
THE SECOND LOT'S MISS IN HEIGHT (7.8 / 15.6 in off another walk's line, where 6 / 12 is asked) is between walks: the hidden thirds are 1.0 / 2.2 high there. The photos' share of moved lines (34%) stands with it: under trees, plants stand past 62 of its 64 ft.
BY THE RULE: A GO on two of three: its feet may go, with 6.84's, into a step DESIGNED for the map, behind a switch, each with its class, beside the lidar's edge and never over it. B GO on the first lot alone.
COST: a new walk's own part was 77 s of the free runner's clock (A 17 s with its nulls, B 59 with its), so under a cent. No Modal.

#### (14) TWO QUESTIONS OF (13), AND A SMALL THIRD (written 2026-12-28, BEFORE ANY RUN of it)
A bench diagnostic: scan/tools/eave_why.py, `undersides carry=yes why=<run>` with that run's own words. It judges nothing. No edge, no rule and no number of (2) to (7) is changed by it, whatever comes out.
**FIRST, WHAT THE 59 in CAN BE (HARD, read from the code of the measure; which feet of the lot it is true of is NOT KNOWN till the run).** The check beside the lidar (edges.py beside_roof) looks straight across a line from 5 ft in to 5 ft out, takes the OUTERMOST square where the lidar has a roof, whatever that roof's height, and gives the distance without its side. Where the lidar has a roof 5 ft past the line, the same one or another, the outermost square is the last one looked at, and the number is 59 in whatever the truth. So 59 says "the lidar has a roof 5 ft past this line", not "the line is 59 in out". (At how many feet that roof is the same without a break is printed.) (13)'s words "lie about 59 in out from the lidar's edge" were too much: if anything the line stands IN from where that roof ends. The heights beside it (37 / 114 in) fit another roof at another height, INFERRED. The same end is near in 6.84's 80% numbers of the second lot. A line 5 ft or more OUT from the lidar's roof gives no number there and is counted "none".
**QUESTION 1: what are the carried feet that stand there?** Every carried line is told by number, each way by itself: how many feet, slope, height, class, whose voices, the held wall under it, another walk's line by it, what is named past it, a corner passed, and every 3 ft how far it lies from the edge the lidar has nearest it in place AND height, 20 ft in and out. An edge of the lidar's is where its roof ends, or drops by 3 ft from one half-metre square to the next.
| what it says of a carried part | when (the numbers) | what it would mean |
|---|---|---|
| it runs with the lidar's edge | the middle within 24 in out and 36 in high | the 59 was the measure's. Nothing to mend in the edge; the check must take the edge by height |
| it runs over or under it | within 24 in out, more than 36 in high | an upper and a lower edge, or a height out of place: Question 3 beside it |
| beside it from its start (another edge) | the known part is over 24 in off already, and the carried part within 24 in of that; or the carried part is over 24 in off, and within 20 in (one of the lidar's own squares) of the known part | the line was on that edge by DEPTH before anything was carried. The names carried it true; what it is an edge of is the question (a porch, a lower roof, a roof the lidar has otherwise) |
| it leaves it little by little | otherwise, the largest change over 2 ft of the line at most half of the largest change there is | the carrying runs on straight where the roof does not, or its slope is off: a fault of the carrying, for step 5 or the way a line is held |
| it leaves it at a step | that largest change over 2 ft is more than half | a jog in the house, or it ran on along another edge: what step 6 is for |
| the lidar has an edge beside it, and none by its known part | as said | not told by the lidar |
| the lidar has no edge along it | an edge within 10 ft out and 6 ft high on half of its feet or fewer | the lidar cannot speak of it. It is NOT a word against it: roof edges are where the owner has the lidar weakest (2026-12-25: "ar is good where lidar is weakest, roof edges, and lidar is good where ar is weakest (not near edges)") |
A part's word is by its MIDDLE: a part that runs with the edge for 20 ft and leaves it over the last 8 is still called "runs with it". So beside every word stands at how many of its feet it is over 24 in off or has no edge by it, and FOOT BY FOOT counts every carried foot once by the same numbers: on the lidar's edge, over or under it, beside it, no edge by it. Where the two disagree the count by foot is the answer.
"SO THE 59 IS MADE BY THE MEASURE" is said when the looking ran out at half of the feet or more. "ONE LONG STRETCH" when over half of those feet lie on one edge (lines with 3 ft and more within 2.5 ft of each other are one edge). "Along" or "across" is only a word for under or over 45 degrees to the lidar's nearest edge; it decides nothing.
None of these takes a foot out. A lidar ten years old and wrong would make this table say "another edge" or "no edge", and nothing would be lost by it. A step off or a bend is a reason to LOOK at that line on the photos, not to drop it.
**QUESTION 2: where is the edge of the rest of the held wall lost?** (The owner, 2026-12-28: "There were plenty of good looks at roof edges. Why can't the AR just find roof edges?") For every foot of held building wall with no edge of any class over it: the FIRST step after which fewer than four photos, or only photos from within 3 ft of one another, are left (B's own four photos and 3 ft; `stands=` asks the new walk's photos first). The order is the order a look passes the tool, so that each foot is told by the earliest thing that would have to change:
| | the step | if this is the most of it |
|---|---|---|
| 1 | under four laid photos from outside within 60 ft | nobody was there, or the wall's open side is told wrong (how many feet had photos on the other side is said). A walk, not a rule |
| 2 | photos from there, and the wall in the picture of under four | they faced elsewhere |
| 3 | in the picture, but nothing over 6.5 ft of it | nobody looked up. A line for the app to say while walking |
| 4 | the picture ends while building still goes on | the photo cuts off under the top: the same, or stand farther back |
| 5 | another thing is named there | what is named is said. Plants: hidden, or the names' fault. "No name" or "other": the names' |
| 6 | building goes on to 22 ft | a higher wall, a roof seen behind the edge, another building before it, or an edge the names cannot see for the roof has the same name. NOT KNOWN which |
| 7 | no clear end of the name | the names' own raggedness |
| 8 | the name ends, all looks too low (under 1 in 2) | step (3)'s bar on B; asks for a nearer stand |
| 9 | enough photos by all walks together, not by any one | the walks' photos together could be asked, which B does not do |
| 10 | one walk alone has four such looks | B's rule of two walks costs this much |
| 11 | a piece of held wall under 3 ft | never asked |
| 12, 13 | two walks looked, no line; or the best is 4 ft of the 5 asked | the edges are MISSED by the search itself. This is the one that is the tool's fault |
| 14 | one walk alone has a line | as 10, later |
| 15 | two walks have lines that disagree | by how much is said: walks out of place, or two edges |
| 16 | two agree, told elsewhere or as a deck's foot | a matter of counting |
A step is called the most of it at half of the lost feet or more; under that it is said that no one step takes half, and the list is the answer. BY KIND: steps 1 to 4 are how it was looked at, 5 to 7 what the names say there, 8 looks too low, 9 to 16 what the rule and the search do with it. The sum of 9 to 16 is what bears on the owner's words above: feet with four good looks (as this rule counts them) and no edge. If it is half of the lost feet or more, the looks were there and the tool misses them; if 1 to 4 and 8 are, the looks were not there from where this rule can use them; if 5 to 7 are, the names are what stands between.
THE ORDER CAN HIDE A CAUSE: where forty photos are cut off and a hedge takes the third of the last six, the foot goes to the hedge. So beside the order stands, WITHOUT THE ORDER, what most of the photos with the wall in their picture have at each foot. Where a step leads the one count and not the other, neither is told as THE cause.
A NAME THAT ENDS UNDER THE WALL'S OWN HELD TOP (by over a foot) is no roof's edge: a bough or a thing before it, or a false name. Its share is said at steps 8 to 16, for such looks pass as "the name ends there". "Too low" and "climbs" are asked of the place where the name ends; (13)'s "two walks could ask" (123, 31 and 84 ft) asks them of the wall's held top, so more feet may pass here.
Beside it: the same by how high the wall is held (to 8, 10, 13 ft, over), and by how many photos' pictures hold the place over it (0, to 3, 15, 50, over); and how much of it lies in line with a known edge that stopped before it.
WALLS WITH NO ROOF EDGE OF THEIR OWN are told beside and not taken out first, for nobody knows them surely: HELD TWICE (another piece within 2.5 ft facing the other way, or 2.5 to 5 ft off facing the same way) and INSIDE ANOTHER OUTLINE (the made map's solid stands 3 and 5 ft out before it). Such a wall may have an edge of its own all the same (how many of them do is said, and an old lidar's solid is no proof), so what is left is not "all there is to find". A gable's wall or a wall under a higher roof cannot be told from this: NOT KNOWN.
**QUESTION 3: the second lot's miss in height.** First (13)'s own number again, over the carried feet; and how many of those feet lie by a line that runs ACROSS them (over 45 degrees: a rake by the end of an eave), where the height off is the corner's and not a walk's: these are told and left out of the rest. If the number falls to 6 / 12 in without them, the miss was corners. Then every pair of walks with a line by each other's measured line within 3 ft, each foot once: the signed middle and the spread. Then each walk's own height by least squares over the pairs of lines, and each pair judged by the heights that pairs ON OTHER EDGES give (lines by one another, or in one line, are one edge: on one eave alone a gutter that one walk sees and a soffit that the other sees look just like a walk out of place). Left at the middle half or less of what it was: WALKS OUT OF PLACE IN HEIGHT, and the mend is in the laying (6.84's zero, eaves.py), not in the edges. More than three quarters left: SCATTER, not a walk's height. Between: SOME OF EACH. Under 15 ft that a pair on another edge can judge: NOT TOLD, and the table of pairs is all there is. The carried feet have the same word by themselves where they are 15 ft; the miss of (13) is of THEM, so where the two words differ theirs is the answer.
HOW IT IS BUILT. The kept file of a run holds neither the walls, the voices nor the photos, so the search is run once more with the same words (eave_carry.run has an ear, `tell`, that is handed what it holds when it is done) and says whether what comes out is what that run kept, piece by piece (within an inch, for another machine's last figures). If it is not, it says so in capitals, and what follows is of the new search. It writes eave-why-<run>.json (private: it holds places) and nothing else: no drawing, and not the kept run's own file. The log holds no place.
MADE-UP YARDS, each told right (what was changed after the first ones, before any real run, is said under CHECKED AND MENDED):
- One true eave carried on 34 ft, beside seven lidars: its edge there; 5 ft in all along ("beside it from its start"); bending away ("little by little"); jogging 6 ft ("at a step"); jogging near its end ("runs with it", and its last feet counted by foot as beside it); the same edge with a lower roof going on before it (the old measure gives 59 at every foot, "MADE BY THE MEASURE, ONE LONG STRETCH, the line stands OVER it", and by place and height "it runs with the lidar's edge"); ending ("no edge along it").
- One wall of 20 ft: nobody before it; nobody turned to it; nobody looked up; the photo cut off; behind a hedge; building on up to 22 ft; from too far; three photos; one walk; two walks 2.5 ft apart in height; found; held twice; inside another outline; most photos cut off and the last ones behind a hedge; a bough across it.
- Two walks 8 in apart in height: +8.1 in, spread 1.6, "WALKS OUT OF PLACE"; two that only scatter by 8 in: "SCATTER"; 8 in apart on one eave alone: NOT TOLD; a rake by an eave's end: a corner.
- The whole run on files: the same search, place for place; another kept file told as not the same; a run with nothing to ask is VOID and ends red.
Without the word nothing changes: eave_carry.py before and after gives the same log and the same file, byte for byte, on made-up files; and `undersides`, with and without carry=yes and draw=, makes the same calls as before.
WHAT IT CANNOT TELL: whether an edge the lidar lacks is true (another walk's line and the photos can); how long the names' own mistakes are; a wall no roof edge belongs to, surely. Question 2's "first step" is a count of photos and not a proof that the edge would be found if that step were mended: the next step may stop it too. A building or a shed that stands before the wall has the wall's own name, so its end may be taken for the wall's. And it follows B's way, by names; why the depth gave no line there is 6.84's own table.
CHECKED AND MENDED BEFORE ANY RUN (2026-12-28, by another hand; made-up data only; no number of (2) to (7) touched):
- A line 2 ft beside the lidar's edge all along was called "leaves it at a step" in 23 of 60 lays of the house, for the lidar's half-metre squares: now a change of one square is none, and a step is asked over 2 ft of line. A jog over the last 8 of 22 ft was called "runs with it" and nothing said so: now it is counted by foot.
- The order of Question 2 could hide a cause, and a bough across a wall passed as the end of the name: now both are said beside it. "At the most some N ft have an edge to find" took walls out by the made map's solid, which is the lidar's too: now nothing is taken out.
- Question 3 counted known feet and pairs of lines twice (12 pairs where 6 are), let two pairs on one eave prove each other, and took a corner's height for a walk's. On the made-up files 8 of 138 ft were corners, 4.2 / 8.2 in high where the rest were 1.0.
- "Not the same as that run kept" was said for a last figure's difference: now an inch is let pass.
- The old measure was tried against this one's copy of it on 40 roofs lying every way with holes in them: the same numbers. The whole of tune-measure.sh was run with the real tools on made-up files in the bucket's place: carry=yes, then why= of it, gives "the same search", the same 74 ft and 1.0 / 1.2 in, 36 ft and 34, and 12 / 12 in; a run cut off, a run not kept, why= without carry=yes, and a VOID one end red. lot=first said wrongly of a run is NOT caught, if the same edges come out: the words are the sender's to get right.
COST: some 2 to 3 minutes of the free runner for its self-test and 3 for the search and the telling, after the reading. No Modal.
THE WORDS (task undersides; walks and pack as each run of (13) had them): ecn `carry=yes why=ecn made=nv1 graph=ln1 clean=c2 tie=tln stands=1798409126535`; ec2 `carry=yes why=ec2 made=v12 graph=g9a clean=c2 tie=tg9a`; ec1 `carry=yes why=ec1 made=u11 graph=ly5 lot=first`.

#### (15) THE ANSWERS (ywn 52343936093, yw2 52344053994, yw1 52345175229; 2026-12-28; each found its run's own edges again, place for place; HARD)
QUESTION 1. THE 59 in WAS MADE BY THE MEASURE. At 45 of the first lot's 82 ft the looking ran out on a lower roof that goes on past the line, the line more than a foot over it at every one of them. By place and height together:
| carried ft, what they are beside the lidar's own edge (a loose check) | new walk, 100 | second lot, 64 | first lot, 82 |
|---|---|---|---|
| the part runs with it | 96 | 41 | 82 |
| over or under it | 0 | 16 | 0 |
| another edge from its start; no edge there | 3; 1 | 0 | 0 |
| leaves it at a step | 0 | 7 | 0 |
| foot by foot: on it; over or under; over 24 in beside; none by it | 81; 7; 10; 2 | 39; 16; 7; 2 | 62; 4; 3; 13 |
So nothing speaks against the carrying on two of three. (13)'s words of the first lot are withdrawn.
THE SECOND LOT'S TWO FAULTY PARTS, 13 and 10 ft: 54 in under the lidar's edge, and another walk's carried line of the same edge 46 and 21 in off in height. The first hangs on others' voices alone, with a walk against it at every foot, and ends 2.4 ft over the ground, which no eave does. Height between walks grows with how far a line is carried: 1.0 / 2.9 in at its known feet, 6.3 / 14.0 within 5 ft, 8.5 / 17.3 past 10 ft. So a SHORT LINE'S SLOPE IS CARRIED TOO FAR (INFERRED), and it shows on the walks alone, without the lidar. A carried foot wants its own word of doubt, grown from the known part's.
THE PART THAT "LEAVES AT A STEP", 9 ft: its known part lay 53 in out by depth before anything was carried, the rest 21 to 33 in; another walk's line lies by 6 ft of it, 8 in out and 7 high. Nobody here can look at its photos; it stands as "carried" and is named here, as 6.87 (1) has it.
QUESTION 2. OF THE HELD WALL WITH NO EDGE, first step it is lost at, ft:
| | new walk, 169 | second lot, 114 | first lot, 93 |
|---|---|---|---|
| how it was looked at (1 to 4) | 12 | 10 | 3 |
| what the names say (5 to 7) | 22 | 21 | 7 |
| the name ends, all looks too low (8) | 36 | 31 | 14 |
| FOUR GOOD LOOKS AND NO EDGE (9 to 16) | **99** | **52** | **69** |
| - of them: no one walk has four | 0 | 17 | 17 |
| - one walk alone has them, or has a line | 62 | 28 or more | 25 |
| - two walks looked: no line, or 4 ft of 5, or they disagree | 36 | 7 or more | 24 |
SO THE LOOKS WERE THERE AND THE TOOL MISSES THEM: more than half of it on the new walk and the first lot. The rule of two walks costs the most, then the search, then the bar of 1 in 2 on how steep a look must be. Only 2 to 18 ft stand inside another outline and 2 to 8 are held twice, so nearly all of it is wall that may have an edge to find.
A caution beside it: on the first lot most photos of 59 of the 93 ft are cut off at the top, and on the second at 63 of 114 most never looked up; the few that did are what is counted above.
QUESTION 3. SCATTER, not a walk's height, on all three. Nothing for the laying to mend.

### 6.86 Tree trunks by the photos' own upright stripes (written 2026-12-28 BEFORE IT IS BUILT OR RUN on a real photo; bench task `trunks`, word stripes=yes, scan/tools/trunk_stripes.py; no live step reads it)

WHAT IS ASKED. 6.83 closed trunks from raw depth alone on the wooded lot: where a photo could see a known one, 57% had no depth on it. But a trunk is 2 to 13 depth cells wide there, so many pixels. A trunk is an upright stripe; the phone's turn is known, so a stripe is a bearing and an angle of width. Bearings of one trunk from many places meet at one spot, and its thickness comes out the same at every distance.
THE FEAR was false crossings. One wrote a finder and tried it on made-up woods; one attacked it there, and mended it. The finder is built whole, once. Asking first at the known uprights gates nothing (6.82's gate stopped a tool before its real question) and is told beside.

#### (1) WHAT THE MADE-UP WOODS SAY (HARD, of made-up woods only; scratchpad stripes/ and stripes_attack/)
Woods drawn as photos of the app's size and lens: bark, trunks 3 to 24 in, leaning, some forked, limbs, far trees behind, bushes, posts, a house, a fence, shadows, sloping ground, blur, jpeg. A walk is 230 to 300 photos, one a second. Photos laid wrong by a slow error of about 5 in and half a degree, and by 0.4 in and 0.1 degree each.
THE FIRST DESIGN'S FAULTS, by weight, and what mends each:
| | fault | shown by | mend |
|---|---|---|---|
| 1 | THE RULE STOPPED A GOOD FINDER | on three woods with 11 of 12, 12 of 15 and 12 of 14 finds on a stem it said STOP: shown 22, 23, 21% against 4, 7, 3% of moved places. One walk of 270 photos is a weak witness, and "under 25%" counts that against the finder | SHOWN is 6, not 8; STOP only by the ratio to the moved places |
| 2 | A STRAIGHT WALK LOOKING AHEAD MAKES GHOSTS, and the walk left out, on the same line, bears them out | 14 finds, 2 on a stem; shown 54, moved 20%: BETWEEN, a hair from GO; the nulls gave 1 and 0 | a find's own bearings must cross (poorest direction good to 5 in); a walk is asked only where its own do. Then: no finds |
| 3 | EACH SPELL GIVES A LITTLE BY CHANCE (some +0.5: its best within 9 in is taken), so ghosts grow with every walk added | turned null at 25 or more: 0, 5, 6, 8, 10 finds with 2 to 6 walks | what a spell gives by chance is taken off |
| 4 | far photos counted as if they saw as well as near ones | a trunk's own stripe is there in 70% of photos under 10 ft, 63, 46, 19% at 10 to 20, 20 to 30, 30 to 45 ft | the chance falls with distance |
| 5 | ON A STEEP LOT the band looks at the hillside | ground 3 in 10: 7 trunks of 52; 1 in 10: 16 of 57 | the band follows the ground: 14 of 52, 20 of 21 finds on a stem |
| 6 | the nulls were averaged; "dealt" is far easier than "turned" | six walks: turned 24% of the finds, dealt 5%, truly wrong 18% | the larger of the two sets the bar, and the bars go on to 100 |
| 7 | A YARD OF SHRUBS AND NO TREE is shown again as well as a wood | shown 86%, moved 7%; only 9 places kept it from GO | NOT MENDED by any geometry: GO says UPRIGHTS; the word TRUNKS needs the names |
3 and 4 together, three walks: the 40 best finds hold 31 stems where the first design's 41 held 28.
TRIED AND NO FAULT: one trunk told twice (once in some 40 finds: the stripes are claimed). A pale fence round a yard with no tree: 5 finds, 4 of them at bushes, NOT TOLD. More walks do not drown a trunk seen by few. Each photo off by 1.2 in and 0.4 degree more: 20 right finds where 23 were; by 2 in and 0.7 degree: 16. A straight walk looking sideways all the way: no finds at all, so nothing false, and nothing true.

FRESH WOODS, all of (2) to (4) fixed before they were drawn, but for the names; four walks, some 1,050 photos; the ground's slope told 2 degrees wrong:
| | bar | finds / on a stem | trunks found | places asked | shown / moved | passed over / moved | word |
|---|---|---|---|---|---|---|---|
| 12 ft between trunks, ground 1 in 5 | 30 | 21 / 20 | 16 of 48 | 14 | 78 / 14% | 0 / 15% | GO |
| 12 ft | 35 | 11 / 11 | 9 of 48 | 13 | 77 / 12% | 0 / 11% | GO |
| 8 ft | 25 | 30 / 26 | 20 of 98 | 22 | 70 / 11% | 0 / 10% | GO |
| 15 ft, 110 clumps of shrubs over eye level | 30 | 11 / 6 | 5 of 30 | 10 | 73 / 7% | 10 / 16% | GO |
| shrubs and no tree | 30 | 12 / 2 (posts) | none there | 9 | 86 / 7% | 0 / 20% | BETWEEN |
  - The four with trees: 63 of 73 finds on a stem (within 15 in; a place at random is, 2% of the time), and 9 in 10 of the places SHOWN. Off by 4 in in the middle, 7 at 80%; thickness by 4 and 21%.
  - IT FINDS ABOUT 1 IN 4 of the trunks 4 photos show. What is not found is NOT KNOWN, never "no tree". One walk alone finds next to none.
  - Wrong ones stand mostly at bushes or 15 in to 3 ft beside a stem.
  - Five walks of an older wood: 30 finds, 26 on a stem, 28 places, 67 against 9%.
LEFT OUT, because it did as well without: likeness of the bark. NOT TRIED: colour, where the stem meets the ground, raw depth as a witness, the names, the photo trued on the stems found.
WHAT NO MADE-UP WOOD HERE HAS: bent and ivied trunks, real twigs, reflections, a rolling shutter, the lens' bend, an error of laying all walks share. The real lots will be worse.

#### (2) THE STEPS. No number moves after the run.
1. PHOTOS: every kept photo of the lot's walks that is laid (eaves.laid_at), with depth or without. Shrunk by area to 640 tall (edges.small); the lens with 6.82's bend. SPELLS of 12 photos running, none over a loss of tracking or a gap of 5 s: inside a spell the phone's own path, the spell set on the map by its middle photo (as trunk_blind.runs does). A spell of one photo is not used.
2. UPRIGHT: a band of each photo 0.34 high (rise by run), turned so that a column is one bearing (0.1 degree) and a row one slope (0.0035).
   THE BAND FOLLOWS THE GROUND: from 0.21 under to 0.13 over its middle line, which is 0.8 of the ground's slope the way the photo looks, 0.3 at most. The slope is a plane through the walks' own ground 5 to 30 ft ahead; where they have none, the level through the lens, and how many photos is printed. Leans turn about the middle line. A photo that does not hold it is not asked.
3. EDGES: at each bearing and each of 17 leans (to 0.24 in 1), the slope of the log brightness across, averaged along pieces of 8 rows, whatever its sign from piece to piece. An edge stands out 2.6 times the photo's own middle over the band and over twice in half of the pieces; the 24 strongest of a photo.
4. STRIPES: two edges 0.35 to 16 degrees apart, leans within 0.06 of one another, no edge 1.15 times stronger between them.
5. THE VOTE. Places every 0.3 ft within 45 ft of a photo; twelve or so thicknesses, 2.6 to 26 in, each 1.22 times the last.
   - A photo that holds the place says how much likelier a trunk is than chance: its stripe there, that wide, against how often ITS OWN stripes would give one at any bearing; none there counts against. A true trunk is taken to show in 0.7 of photos up to 12 ft, 0.018 less for each foot more, never under 0.2. Where so thick a stem would be under 0.35 or over 16 degrees wide, the photo has no say.
   - A bearing may be off 0.3 degree and 2 in. A spell gives its best within 9 in of the place and one thickness either way, and never less than -2.5, for a bush may hide a whole spell.
   - LESS WHAT IT GIVES BY CHANCE: the mean of the same best at 100 places thrown within 32 ft of its photos, by how many of its photos hold the place, drawn to the lot's own mean as by 20 places more. The spells are added up.
   - STRONGEST FIRST; the stripes it stands on, and what overlaps them in those photos, are spoken for. Then the next. All out to 45 ft take part (far trees must claim their own); only those within 20 ft of a photo are told. If 400 are reached, it is said.
   - THE BEARINGS MUST CROSS: from the photos that show it, each good to 0.3 degree and 2 in, the place is sure to 5 in in its poorest direction. Else it is told apart as "along the walk".
   - A FIND: all this, 4 photos with its stripe, and a score at THE BAR: the lowest of 15, 20, 25, 30, 35, 40, 50, 60, 80, 100 with 4 finds or more where the LARGER of the two nulls gives a tenth of them at most. No such bar: no finds.
6. NAMES: the yard labeller's at the stripe's middle, most photos. Building, wall, window, fence, deck, stairs, pergola: TOLD APART, never dropped. The rest, unnamed ones with them, are what the rule counts.
7. FOR THE PICTURES: lean by the photos' leans, foot on the walks' own ground, thickness, doubt (the spread of its spells, 4 in at least), photos, spells, walks.
THE NULLS, through the same steps: TURNED, each photo by itself 6 to 14 degrees off; DEALT, each photo given the stripes of another of its spell. They set the bar and prove nothing: they break what stands still in the photos too (ghosts on a line, a fence).

#### (3) TRUTH WITHOUT LIDAR OR TWIN: THE WALK LEFT OUT
Each walk is left out in turn. The others find, with their own nulls and their own bar. Each find is asked of the walk left out: its spells' score there as in 5, the same leeway.
  - ASKED where 8 or more of its photos hold the place AND their bearings there cross: were each to show it, it would be sure to 5 in in its poorest direction. (A walk along the finders' own line sees their ghosts too.)
  - SHOWN: 6 or more. (Chosen on six woods, then held on the five fresh ones.) PASSED OVER: -4 or less.
  - MOVED PLACES: 5 ft off, eight ways, 2 ft or more from any find, asked alike, by the same two conditions.
  - One vote a place (finds within 2 ft over the turns are one), the mean.

#### (4) THE RULE, each lot by itself, on the finds not told apart
| | GO | STOP |
|---|---|---|
| places asked of a walk left out | 10 | 8 |
| shown | 45%, and 3 times the moved places | under twice the moved places |
| passed over | no more than the moved places | never |
GO: every line. NOT TOLD: under 8 places asked. Else BETWEEN. (Shown in few places, but in far more than the moved ones, is a weak witness and no STOP. By chance alone a GO comes about 2 times in 1,000 at 10 places; a finder shown in half of its places gets one 6 times in 10.)
FEW FINDS: under 4 with all walks together. It is a STOP only if 6 known uprights or more (5) had 8 photos that hold them; else NOT TOLD: the lot had nothing to find, or nobody looked.
A STOP on shown is the LAYING'S, and closes nothing, if the finds asked again with 24 in of leeway are shown at 45% and at 3 times the moved places asked so.
A GO IS OF UPRIGHTS. It reads "GO, TRUNKS" only if 6 of the places shown, and half of them, are named tree or evergreen by most photos. Else "GO, UPRIGHTS": shrubs and posts pass every line above. How often the moved places' stripes are named so is printed beside: in a wood the name may say no more than what stands behind.
GO: the finds are drawn on the photos (edges.html, tool=trunks) and THE OWNER LOOKS FIRST, whichever GO it is. Only then a layer may be DESIGNED, off by a switch: places that a walk left out SHOWS, named tree by most photos; the rest "upright, not named". What is not found is never told as "no tree"; a post is never a tree.
BETWEEN: no layer. The owner sees the drawings; one cure may be written, for the cause (5) names, with a rule of its own, judged on a walk not used here.
STOP closes: stripes by these edges in photos kept one a second. Not closed: the video's frames, stems outlined by a taught model, more walks.

#### (5) PRINTED BESIDE, in no rule
  - THE CHEAP QUESTION, AT THE KNOWN UPRIGHTS: the twin's counted ones, and the owner's tapped ones in their own walk and frame; each walk asked as in (3), any thickness, 12 in more leeway, against 5 ft beside. Made-up (places told 6 in off, no more leeway), shown / beside: 8 photos or more 65 / 22%; by photos that hold it (4 to 8, 8 to 16, more) 22 / 7, 59 / 18, 81 / 32%. If the known are shown no more than the places beside them, real edges are at fault, and no other number of this section is worth reading.
  - The twin's uprights found, within 12 in and 3 ft, and where the others are lost: too few photos hold it / no stripe there / its stripes claimed by another place, and which / the bearings do not cross / under the bar. What the twin lacks is NOT KNOWN, never false.
  - Finds put aside as "along the walk". How many photos the band could not be held in, and how many had no ground ahead.
  - Edges and stripes a photo (made-up 24 and 27), stripes there in the photos that hold a find, photos a find, the bar, both nulls, thickness, what a spell gives by chance.
  - A third null, no part of the bar: each SPELL turned as one piece about its own middle. It keeps what one spell sees and breaks what spells agree on (made-up, three walks: 10 finds of 27 at 20, 2 of 19 at 25). If it gives nearly as many finds as the truth, the finds stand on single spells.
  - Raw depth at the finds: "something at that distance" against moved places (6.83: 100 against 4% where there was depth, 14 against 1% on the wooded lot). The names. trunks.py's own finds asked by (3).
  - By walk, by distance (6.5, 13, 20 ft), and finds told apart by name.
PRIVATE, trunkstripes-<run>.json and the drawings beside the photos: places, bearings. The log: counts, shares, inches; no coordinates, no photo's name.
NOTHING OF THE LIDAR OR THE TWIN finds, drops, moves or names anything. If the lidar were ten years old and wrong here, this would throw away: nothing (a line for docs/LIDAR-GATES.md).

#### (6) THE RUNS AND THE COST
Two runs, one commit, one day, nothing tuned between: the second lot's five old walks as in tb1 (graph g9a, clean c2, tie tg9a), and the first lot's ten (u11, ly5; only five of them are laid). Walk 1798409126535 is refused by its number: it stays the one proof, once, with all frozen.
FIRST the self-test, on the prototypes' woods brought in as their own file (trunk_woods.py), each of these holding or nothing is asked:
  - the fresh 12 ft wood: GO, 12 trunks of 48 and 8 finds in 10 on a stem; the 8 ft wood: GO, 15 of 98 and 8 in 10;
  - ground 3 in 10 with the band following: 10 trunks of 52;
  - three walks along one straight line, looking ahead: no GO, and 3 finds at most that are on no stem;
  - shrubs and no tree: never "GO, TRUNKS" with the shrubs named shrub; a pale fence and no tree: no GO;
  - the larger null a tenth at the bar;
  - a walk turned, moved, 4% smaller and raised gives the same places to 1 in; a loss of tracking inside a spell splits it;
  - no labels, no twin, no depth, no ground: it still runs and says what it could not tell.
The leeway of 24 in, the names, the bent lens and the slope from a walk's own ground are not in the prototypes and are tried there first.
COST: 16 ms a photo for its stripes, and 90 s for one vote of 3,500 photos (five walks of 700, over 220 by 145 ft with the reach; one core of a shared machine, 300 MB). The bench votes 18 times for five walks: 27 minutes of one core, some 8 on four (a guess), and a minute for the stripes. A new walk of 900 photos is one vote with the older walks' stripes kept: under two minutes of one core, well under a cent. The phone could find its own stripes while walking (a guess, not timed): 25 short lines a photo to send. No card, no model.

#### (7) AS BUILT (2026-12-28, the same day; made-up woods only, no real photo read; no number of (2) to (4) was moved)
FILES: scan/tools/trunk_vote.py (the finder, steps 2 to 5), trunk_stripes.py (the walks, the names, (3), (4), (5), the drawings, the self-test), trunk_woods.py (the woods); the page's words for upright things fit this tool and trunk_blind.py alike (scan/public/edges-tools.js).
ONE CONDITION OF (6) DID NOT HOLD HERE, with a newer picture library than the bench's: the self-test ended red, and the bench would then read nothing. With the bench's own library it holds, by one draw's luck: (8) has it, and what is the core session's to settle. As run here, the bent lens, the names and the slope from the walks' own ground all in:
| wood | bar | finds / on a stem | trunks | places | shown / moved | word | asked in (6) |
|---|---|---|---|---|---|---|---|
| 12 ft, fresh | 30 | 18 / 16 | 14 of 48 | 18 | 75 / 12% | GO, TRUNKS | holds |
| 8 ft | 25 | 28 / 27 | 22 of 97 | 24 | 65 / 14% | GO, TRUNKS | holds |
| GROUND 3 IN 10 | 30 | 9 / 8 | 6 OF 52 | 10 | 70 / 6% | GO, UPRIGHTS | 10 TRUNKS: DOES NOT HOLD |
| one straight line, ahead | none | 0 | 0 of 12 | 2 | 50 / 50% | NOT TOLD (8 along the walk) | holds |
| shrubs and no tree | 30 | 10 / 4 (posts) | none there | 11 | 64 / 11% | GO, UPRIGHTS | holds |
| a pale fence, no tree | none | 0 | none there | 0 | none asked | NOT TOLD | holds |
THE CAUSE IS THE BAR, NOT THE BAND (measured): by the score alone that wood gives 14 trunks at 20, 10 at 25, 6 at 30, as the prototype's 14 at 20. The bar is a count of ones and twos: at 25 there are 15 finds, so two finds of a null refuse it and one does not. The nulls drawn five times over gave the bars 30, 25, 25, 30, 20, so 6, 10, 10, 6, 14 trunks: the condition holds in three draws of five. Every lot's bar hangs on one such draw, the real ones' too. TWO WAYS, neither taken here: the nulls drawn several times and their mean set against the tenth (each draw is two votes more for each set of walks), or this condition written for what the draw allows. Another seed is not a way.
WHAT ELSE THE WOODS SAID (HARD, of made-up woods):
  - THREE SHORT WALKS ARE TOO FEW: 403 photos in all, once round. In one build the bar fell to 15 and 11 of 23 finds stood on a stem, where the nulls gave 2 and 1: with few photos the nulls do not say how many finds are false. As it stands now: bar 20, 8 of 12 on a stem, 7 places, NOT TOLD.
  - THE MAP'S LATTICE COUNTS: the same three walks on a map turned and 4% smaller gave 10 finds for 23 (the bar went from 15 to 20); the strongest nine came again 0.5 to 23 in off, 6 in the middle. The doubt told (4 in at least) is about right in the middle, and too small at the end.
  - THE LEEWAY OF 24 IN is no kinder where the laying is good: shown 32 to 64% where 9 in gave 50 to 78% (four woods), for what is given by chance grows with it.
  - THE NAMES say little in a wood, as feared: 89% of the askings named tree, and 94% of their moved places (8 ft wood).
DOUBTS, and how each was read:
  1. The band's middle line is taken to the nearest row (0.0035). Without it the last figure of a ground height turned stripes on and off in 114 of 403 photos, and the same walks in other frames gave 21 of 23 places to 1 in; with it all 12. Before this the steep wood had 11 trunks and after it 6; by the score alone the two are alike (11 and 10 at 25, 15 and 14 at 20), so that too was the draw.
  2. "A walk turned, moved, 4% smaller and raised" is read as the walk in ITS OWN frame, laid on the same map. (The map itself turned: above.)
  3. The nulls and what a spell gives by chance are drawn once a walk, from fixed seeds, and serve every set of walks. A spell of two or three photos is dealt by one or two places, for by more it would be the truth.
  4. The slope is asked of 15 squares (2 ft) or more that reach over some 4 ft each way of their middle, within half as far aside as ahead; each walk's heights about their own mean, one trim.
  5. Evergreen counts as tree before the most photos are asked; house and shed count as building. A place shown is one that half its askings or more show.
  6. STOP says "under twice": nothing shown, and nothing of the moved places shown, is BETWEEN.
  7. FEW FINDS counts the finds not told apart, and is asked before the places are. The known uprights are the twin's counted ones and the tapped ones together.
  8. The cheap question's leeway is 9 + 12 = 21 in, its chance told at that leeway.
  9. A walk the graph has no place for is VOID and named, and the run goes on (the first lot has five such). A lot of fewer than two laid walks is VOID.
  10. A box is drawn where the photos taken with that one put the thing, up to 9 in from where all of them do, from the walks' ground to 7 ft over it; green: a walk that had no part in it shows it. It takes the place of a drawing trunk_blind.py left on the same walk.
NOT TRIED: a real photo, a real label grid, four processes on the bench's own machine (its picture library is an older one: an edge near its threshold may fall the other way), the time of a real lot. Timed here, one core of a busy machine: 1,029 photos of four walks, all the votes, 3 to 4 minutes; the self-test some 30.

#### (8) CHECKED AND MENDED BY ANOTHER HAND (2026-12-28, later; made-up woods only, no real photo read; no number of (2) to (4) was moved)
MENDED:
  - A FIND OF THE OTHER WALKS WAS TOLD IF IT STOOD WITHIN 20 FT OF A PHOTO OF ANY WALK, the one left out with them. Now of the walks that found it, as the prototype had it. (The steep wood is what it was.)
  - Each vote handed every photo and its names back to the first process, some 40 MB a time at a real size: only the finds and their claims now. Maps are held 3 GB at once at the most, so a wide lot is slower and not dead.
  - A walk whose photos are there but cannot be read was not counted VOID, and with one walk left the rule was asked all the same: now VOID.
  - One printed line could be longer than the 890 letters a log line keeps, and lost its end: it is two lines. The bench prints every wood of the self-test, pass or fail, and not the last line alone. The kept file's moved places were in feet among metres.
TRIED ON FILES OF MY OWN, AND SOUND: two walks unlike in turn, shift, size (3% less, 4% more) and height, one with every picture kept lying on its side, three pictures torn, a third walk without a laying. Places of the photos and their turns came back to the last figure; 521 of 542 stripes the same from the lying pictures; names alike; the third walk VOID and named; no photo's name, no place and no nan in what is printed. Its 9 finds stand on those of the same walks kept upright, 8 within 1 in and the ninth 6 in off; but upright they were 22, for the bar fell at 20 there and at 25 here: 2 by chance of 22 pass the tenth, 2 of 19 do not. Two processes, and one map at a time, give what one process gives.
THE CONDITION "10 TRUNKS OF 52" (HARD, of made-up woods):
  - WITH THE BENCH'S OWN PICTURE LIBRARY (opencv 4.10; here 5.1) THE WHOLE SELF-TEST ENDS GREEN, 29 minutes of one core: 12 ft 15 of 48 trunks, 17 of 19 finds on a stem; 8 ft 19 of 97, 23 of 23; ground 3 in 10 TEN of 52, 13 of 14, bar 25; the line no finds; shrubs GO, UPRIGHTS; the fence NOT TOLD. So the bench would read the real photos as this stands.
  - IT IS GREEN BY A DRAW'S LUCK. Each null drawn ten times over on four steep woods (three of them never looked at before) and one 12 ft wood:
    | wood | finds / on a stem / trunks at 20 | at 25 | at 30 | the bar, by one draw at a time | by the mean of five, twice |
    |---|---|---|---|---|---|
    | steep, the test's | 23 / 19 / 14 of 52 | 15 / 13 / 10 | 9 / 8 / 6 | 25 seven times, 30 three | 25, 25 |
    | steep, fresh | 21 / 20 / 14 of 45 | 13 / 13 / 9 | 8 / 8 / 4 | 25 six, 30 three, 40 one | 30, 30 |
    | steep, fresh | 18 / 14 / 11 of 51 | 14 / 12 / 9 | 11 / 10 / 8 | 25 seven, 30 three | 25, 25 |
    | steep, fresh | 20 / 18 / 14 of 46 | 13 / 13 / 9 | 9 / 9 / 6 | 25 one, 30 five, 35 four | 30, 30 |
    | 12 ft, the test's | 24 / 20 / 16 of 48 | 19 / 17 / 15 | 18 / 16 / 14 | 25 one, 30 seven, 35 two | 30, 30 |
  - With the bench's library the test's own wood gave, one draw at a time, 25, 25, 30, 30, 35, 25, 25, 35, 30, 20 (it holds in five of ten), and by the mean of five 30 and 25; the first fresh one 25 to 40, and 30, 30.
  - So one draw moves the bar by a step or two, and the finds with it by a third or a half. The mean of five is steadier (the same bar both times in six of seven), and does not settle the condition: at 25 the test's wood has 14 finds, so 1.4 are allowed, and chance gives 1.2. And on a lot as steep as this the finder finds 1 trunk in 5 at 25 and 1 in 10 to 1 in 6 at 30, whatever the draw: "10 of 52" is about the most to hope for there, and no mark of a sound build. (That the band follows the ground is borne out by the score alone: 14 trunks at 20 here, 14 in the prototype.)
  - THE WHOLE SELF-TEST WITH FIVE DRAWS, the bench's library: 12 ft the same finds; 8 ft bar 25, 28 of 29 on a stem, 23 trunks; the line no finds; shrubs GO, UPRIGHTS; the fence NOT TOLD; ground 3 in 10 bar 30, SIX TRUNKS: RED.
  - THE CORE SESSION'S TO SETTLE, and neither is done here. (a) Whether green by luck is enough: as it stands the bench goes on to the real photos. (b) DRAWS in trunk_vote.py: 1, as the text of (2) has it, or 5, each null's count then the mean of its draws against the same tenth. It is built and tried and moves no bar; without it a real lot's finds hang on one draw. But with 5 the condition is red, and would have to say what it is to show: that the band follows the ground, which the score alone says (10 trunks at 20: 14 and 16 here by the two libraries, 14, 11 and 14 on the fresh woods).
COST, timed on 3,500 photos of five walks (one core of a shared machine): a vote 77 s, the maps of five walks 71 s, 0.6 GB. One draw: 19 votes, some 30 minutes of one core; five draws: 67 votes, some 100, so 30 to 40 on the bench's four (a guess), inside the 150 it is given.
LEFT: a real photo and a real label grid; the page in a browser. Two walks alone seldom come to 8 places, for each is then asked of what one walk finds by itself: NOT TOLD is to be looked for there.

#### (9) SETTLED BY THE CORE SESSION (2026-12-28, BEFORE any real photo was read)
DRAWS = 5: each null's count is the mean of five draws against the same tenth. Why: one draw moved the bar by a step or two and the finds by a third to a half, and the real lots' word would have hung on it; the other changes nothing but the noise. It makes the bar no easier (on the test's own steep wood it is harder: 30 where one draw gave 25).
THE CONDITION "ground 3 in 10: 10 trunks of 52" becomes "10 trunks of 52 by the score alone, at 20": it was there to show that the band follows the ground, and the bar's luck had got into it. 14 and 16 by the two picture libraries; 14, 11 and 14 on woods never looked at when it was written. It is weaker as a test of the whole finder on a steep lot, and that is said: there the finder finds 1 trunk in 6 to 1 in 10, and a lot like that may well read NOT TOLD or BETWEEN. No number of (2) to (4) is moved.
THE RUNS: trunks st2 (second lot, the five by name) and st1 (first lot, the ten), from one commit, nothing tuned between, the words as (6) has them.

#### (10) RESULT: NOT TOLD ON BOTH LOTS (st2 52385484110, st1 52385612359; 2026-12-28; one commit, nothing tuned between; HARD)
| | second lot | first lot | asked |
|---|---|---|---|
| walks laid and read, photos | 5; 3,514 (1,412 do not hold the band) | 5 of 10, the others not laid; 1,710 (231) | |
| the bar; finds / nulls there | 35; 13 / 1 and 0.2 | 40; 5 / 0.2 and 0 | |
| of them counted (not named building, deck) | 6 | 1 | |
| places asked of a walk left out | 5 | 2 | 10 for GO, 8 for a STOP: NOT TOLD |
| shown / moved places | 50 / 8% | 50 / 25% | 45%, 3 times |
| passed over / moved | 0 / 17% | 50 / 20% | |
| finds had the bar been 20: true / turned / dealt | 44 / 13.4 / 7.6 | 35 / 17 / 6.6 | |
SO NO LAYER, and nothing closed: STOP was not read. What is not found is not known.
WHAT IS TOLD BESIDE, and says where to go:
  - THE STRIPES THEMSELVES ARE GOOD ON REAL PHOTOS. At the seven uprights the twin has by two passes: shown 69% where 8 photos or more hold them, 25% at 5 ft beside; the made-up woods had 65 and 22. The fear of (1), that real bark, twigs and lenses would spoil the edges, is not borne out.
  - THE SEARCH IS WHAT LOSES THEM: 6 of the 7 are lost UNDER THE BAR, none for want of photos or of a stripe. In a real wooded lot stripes that belong to nothing cross by chance so often that the bar climbs to 35 and 40, where the made-up woods had 25 to 30.
  - THE RAW DEPTH AGREES WITH THE FINDS: something stands at that distance at 91% of 22 askings against 21% five feet beside (first lot 100 of 4, 24 of 17). It is a witness this finder never asks.
  - The finds are named building or deck half of the time: corners and posts, real uprights and no trees.
  - trunks.py's own finds (by depth and names; landmarks only, no map reads them), asked the same way: shown 24 and 18%, against 5 and 7% at the moved places. SPECULATION: most of them are no trunk, or stand too far off to be shown; 6.83 had them at 0 to 1 blind.
NEXT, if it is taken up: not a lower bar by itself, but a lower bar with a second witness that is not a stripe (the depth at that distance, the name), judged by the walk left out as here, with a rule written first; the new walk 1798409126535 stays the one proof.
COST: 588 and 415 s for all the votes with their nulls, on the free runner; the self-test 23 min before them.

### 6.87 The walks' roof edges into the map (written 2026-12-28 BEFORE IT IS BUILT OR RUN; two designed it, one attacked both, this is the settled text; nothing live reads it)

WHAT IS ASKED. The owner, 2026-12-28: "Why can't the AR just find roof edges? That is, after all, part of the point of the app. Because, as I've said, roof edges are the weakest part of aerial lidar and a strong part of the AR." 6.85 (13): it does find them, two to three times what the distance alone gave. By its rule A's feet and 6.84's "may go into a step DESIGNED for the map, behind a switch, each with its class, beside the lidar's edge and never over it". This is that step.

IN SHORT
- STEP 1, TO BE BUILT NOW, OFF: the lines go with the map as lines and are drawn on the map and in 3D. No other map changes by them. It is turned on when 6.85 (14) is read, as (1) says.
- STEP 2, THE BENCH ONLY: a roof put together from the lidar's planes and the walks' edges (`roof-make`), beside both and written over neither. The rule was mended on made-up houses; its judging is fixed in (9). It goes nowhere live by this section.
- NOT BUILT: the lines laid as thin roofs into the shade map's cubes. They mend some 4% of what is wrong there, and every edge perfect would mend 18% ((2)).
- The twin and the lidar's roof make, move or drop no line. The twin only judges.

#### (1) WHAT WAITS FOR 6.85 (14), AND WHAT HOLDS WHICHEVER WAY IT FALLS
HOLDS EITHER WAY: the file, its keeping, the drawing, the order in the update, step 2's pairing by height, and all that is left out. All of that can be built today.
WAITS:
| (14) says | then |
|---|---|
| Q1: every carried part "runs with", "over or under", "beside it from its start", "none by its known part" or "no edge along it" | nothing speaks against the carrying: step 1 may be turned on. "Beside it from its start" is looked at on its photos first, for WHAT it is an edge of; it is drawn either way |
| Q1: a part "leaves it", little by little or at a step | that line is looked at on its photos (edges.html, ?tool=carry). The eave is where the line is: on. It is not: 6.85's carrying is mended in its own section and run again, and until then step 1 goes on with the MEASURED feet alone (`EDGES_CARRIED = false` in eave_carry.py). Nobody can tell: it goes on as "carried", which is what its dashes say, and is named here |
| Q2, where the rest of the wall loses its edge | nothing here changes. "Nobody looked up" or "cut off" the most: a line for the app to say. "No line", "a line of 4 ft": the search is mended in 6.85. Either way more lines come into the same file |
| Q3: walks out of place in height | the laying is mended. Until then two walks' lines of one eave are both drawn, each at its own height. Step 2 is not run on that lot |
| Q3: scatter | step 1 as it is. Step 2 may run; its (9) sees it |
THE 59 in AS FAR AS IT IS KNOWN (HARD, from the code): beside_roof looks 5 ft each way and takes the OUTERMOST lidar roof square whatever its height, so 59 is where its looking ends. A made-up eave that is right, with a lower porch roof outside it, reads 59; so does a line on trim 5 ft inside a roof. So it is no proof of a fault and no proof of none. From this section on the loose check that is printed is eave_why.py's `across` (nearest edge in place AND height, 20 ft in and out, with its sign), in place of beside_roof.

#### (2) WHAT MADE-UP HOUSES SHOWED (HARD, of made-up houses only)
Houses with porches, set-back wings, hips, an upper storey, crowns over them, a wing or a storey added or gone since the flight; 2 pulses a sq m unless said; the repository's own lidar reader and roof planes (roof-cubes.mjs, roofs.mjs); walks' edges 3 to 8 in out; 220 photos a house, a third of them blind.
THE SHADE MAP'S CUBES (16 houses, sq ft of roof wrong a house): the lidar's own columns 259; the lines laid as a thin roof from the edge in to the held wall 248; the same with every edge perfect 213. At 8 pulses 199, 198, 195. With a line 2 to 5 ft too far out: 279, worse than today at 14 of 16. So it is not built.
THE COMPOSED ROOF, on 4 in squares, and what the attack found in its first form:
- It put roof only where the lidar has none: of 709 ft of upper eave the walks told on a storey added since the flight, 4 ft stood in the made roof. A strong look thrown away because the lidar has something else there. MENDED by holding two roofs over one square.
- Where it took an upper roof back to its edge it left a hole and not the lower roof: 23 sq ft a house. MENDED the same way: 7.
- An awning or a beam that the names call building, 2 to 5 ft out: worse than the lidar at 6 of 16 plain houses. The names that carried the line were the names asked. MENDED HERE: a CARRIED foot puts out one foot of roof at most, whatever the names say, and where no roof of the lidar's has its height it puts a strip only over a wall the walks hold. The line itself stays in the file whole.
THE RULE AS IT NOW STANDS (`wc` of settle/pm.mjs; settled on houses 1 to 32, these are 57 to 80, fresh; sq ft wrong a house, more than 2 ft out in height counted as wrong too; in brackets at how many of 24 it is worse than the lidar by over 5):
| house | the lidar alone | the rule | with a wrong carried line 2 to 5 ft out that stands on a real awning | a wrong line as far out with nothing there, the sky hardly ever readable |
|---|---|---|---|---|
| plain gable | 97 | 69 (0) | 71 (1) | 82 (1) |
| set-back wing | 128 | 95 (0) | 97 (0) | 109 (1) |
| porch below | 112 | 82 (0) | 83 (0) | 96 (0) |
| hip | 100 | 79 (0) | 80 (0) | 86 (1) |
| upper storey | 192 | 132 (0) | | |
| storey added since | 656 | 600 (0) | | |
| wing added since | 490 | 406 (0) | | |
| under crowns | 991 | 791 (0) | | |
| the lidar has no house | 1152 | 935 (0) | | |
| wing gone since | 490 | 443 (0) | | |
- Of the 709 ft of the added storey's eave 457 now stand in the made roof; all 709 stand in the file.
- THE OWNER'S IDEA, 2026-12-25 ("if an angled roof is seen from the side, the AR (or video model) generally sees the sloped wall and the eave, so we can pretty accurately guess at the way the roof slopes for large sections of the roof"), as an eave and a rake that meet: without it the last rows are 444, 945 and 1106. So it is most of the gain where the lidar has no roof. But it lives on how much edge is told: with some 40% of the sides told, and less of each, 1094 -> 1045 (houses 33 to 56).
- On 1 ft squares: 95 -> 71, 121 -> 95, 104 -> 81. On half-metre squares 98 -> 81, 123 -> 104, 106 -> 89. So 1 ft.
STILL BROKEN: a wrong line told as MEASURED, on a real awning: 100 -> 101, worse at 10 of 24. No photo of the walks can tell it from an eave by this rule. And names that end every building 8 in short, or walks 2 ft out all together (first form: 101 -> 114): nothing inside the walks sees either. Hence (9)'s row 4.
CAUTION: houses, photos and rule are by one hand. The gains say what the arithmetic allows.

#### (3) STEP 1: THE FILE, roof-edges.json
```
{ v: 1, zero: "the lidar's own metres", by: "the walks", at: <ISO time>, rule: "6.85 A",
  lines: [ { id: "<walk>:<number>", walk: "<whose line it is>", laid: true|false, borne: true|false,
             a: [e, n, z], b: [e, n, z],            // the line's ends, metres of the map's point; z absolute
             over: [m, m],                          // height of each end over the walks' own ground under it
             out: [x, y], slope,                    // outward, level, length 1; rise a run along the line
             ends: ["ends"|"steps aside"|"not told"|"reach", same],   // at a, at b
             doubt_in: [out, high],                 // 6.84's own word of its line
             runs: [ { cls: "depth"|"carried"|"between", from, to,    // whole feet along the line, from a
                       photos, walks,               // for it, the middle over the run
                       past: "sky"|"plant"|"building"|"deck"|...,     // what most photos name past it
                       wall_in,                     // in from the edge in to a wall the walks hold, 3.6 ft at most; null: none held
                       beside: "<line id>"|null,    // another line at the same height, 14 in or more apart: both are kept
                       wallOver: true|absent } ],
             earlier: "<ISO time>"|absent } ],
  corners: [ [e, n, z], .. ] }                      // 6.85 step 8: told, in no rule
```
- WHOLE LINES WITH THEIR RUNS, so that a line and its ends stay one thing. Numbers in millimetres, `out` and `slope` in four places. No photo names. Some 0.3 to 0.5 KB a line (a guess).
- EVERY LINE THE SEARCH FINDS THAT IS A ROOF'S EDGE by 6.84 step 7 is in it: borne or not, laid or not, in disagreement or not. A run where building stands on over the line is `wallOver`. Lines the names call a fence, a limb or a deck stay where they are, on edges.html.
- "carried" and "between" are never written as measured. B's edges (names alone) are NOT in it: GO on one lot of three, and they cost 59 of the 77 s.
- `beside` IS ONLY FOR LINES AT ONE HEIGHT: over the same foot, 12 in high or less apart and 14 in out or more (6.85's 80% bars). Two edges farther apart in height are two roofs, a porch and the eave over it, and nothing is in dispute.
- PRIVATE like the rest of the map: it holds places. The log holds counts and feet.

#### (4) STEP 1: WHO MAKES IT
scan/tools/eave_carry.py, a new word (after 6.85 (14)'s `tell` is in):
`eave_carry.py live <out.json> <made folder> --walk <raw> <photos> <mended> [--walk ..] [--jobs 4]`
- `run`'s own steps as far as `V`, `F, L`, `K`, `others`; no number of 6.84 or 6.85 moved. Then for each line of K `Known(V, a, d, n, feet).carry(w)`, once, without judged_a's kinks, moved lines, draws and hidden thirds. No part B, no rule, no words GO or STOP.
- Lines of photos not laid: by their own photos (`loose` as run has it), written with `laid: false`.
- `--roofs`, `--twin`, `--first` and `--stands` are REFUSED with this word, so that no lidar roof and no twin can be an input. The made folder's lidar ground is read for one thing, the common zero of the heights, as in 6.84.
- `ends` from carry's own `ends` (end, aside, dark, reach). `past` from `past_by` on the measured feet and the carried ones alike (6.85 (3) step 5, which A did not say of its own line until now): a run past which most photos name a deck or a pergola says "deck".
- `wall_in`: of the held walls (ED.held's F, word building) the nearest within 3.6 ft inward of the foot, facing within 20 degrees of `out`, standing under it; 3.6 ft is 6.85 (3) step 3's.
- `over`: the walk's own `ground` at each end, else the other walks' on the same zero, else null.
- `EDGES_CARRIED = True` at its head: false writes the measured feet alone ((1)).
- LAST LINE OF ITS LOG, and the only one S4 need show: "ROOF EDGES FOR THE MAP: <n> lines, <ft> ft measured, <ft> carried on, <ft> bridged; <n> lines (<ft> ft) of walks not laid; <ft> ft in disagreement; none dropped." (Since (18): those that stand well by their ties are counted apart, and only when there are any.)

#### (5) STEP 1: WHERE IT IS KEPT
- ITS HOME: `roof-edges/<map>.json` in the twin bucket (the one before under `roof-edges/backup/`). Two copies, made of it each time: `plants.roofEdges` in both plants files, so that the map's record carries it to any tool; and `roof-edges.json` beside the map's newest walk, for the 3D page, which knows walks and no map.
- scan/tools/surfaces-keep.mjs: a pure `mergedEdges(old, now, pool)`, exported, and in `main` after the solve is read. Tonight's lines stand as they are. A line in the old file whose walk is in NO pool tonight is carried over whole with `earlier: <the time it was made>`: ten walks are the most a map is made of (afterplan.js POOL_MAX) and the first lot has ten, so its next walk puts one out, and an edge only that walk saw would be lost. A walk in tonight's pool speaks by tonight's lines alone.
- No file tonight (the step off, or failed): the switch on, the old file serves again, every line with its `earlier`; the switch off, no copy is written and nothing is drawn. The home stays, so turning it on again costs nothing.
- `withBuiltAndCover(doc, structures, cover, at, max, solved, roofEdges = null)`: a `roofEdges` already in `doc` is taken out by name first (today `...rest` would let it by), and the new one goes in LAST, only if all the rest still fits in RECORD_MAX. It never costs the map a square, its cover or its solve. Left out, the log says so.
- WHO DOES NOT KNOW IT GOES ON UNCHANGED. plants-keep.mjs makes the plants file anew each night and knows nothing of it. fuse.js takes named sides and is handed no such thing: the fused file is the same byte for byte, FUSE_VERSION stays 13. A lent map's plants go whole (unified.js plantsOfPlace), this key with them, measured from `plants.origin` as the boxes are.

#### (6) STEP 1: THE ORDER IN THE LIVE UPDATE (.github/workflows/scan-after-walk.yml)
No one moment has everything today: the edges want each walk UNMOVED (photo_ties.read_walk refuses a moved one) and its mended depth, the names come after the move, the walls last. So:
1. After lay-walks.sh and the solve's first half, BEFORE the loop that moves the walks, when EDGES_ON is yes, a walk is laid ($LAID) and there is lidar (not $NOLID):
   `for D in $DIRS; do W="${D#m$n-}"; mkdir -p "edge-$n/raw-$W"; find "$D" -maxdepth 1 -type f ! -name 'key-*.jpg' -exec cp -t "edge-$n/raw-$W" {} +; done`
   REAL copies. twin-onref.mjs writes into the walk's own files, so a hard link would be moved with them; lay-walks.sh's `raw-<walk>` are links to these same folders and will not do. The name does not begin with m$n-, so no study pack takes it.
2. Before `rm -rf "m$n-lay"`: `mv m$n-lay/mend-* edge-$n/`. The photos stay where they are; ground_labels.py writes the names (.yk) beside them later.
3. The move, plants, pool, ground_labels.py, surfaces.py, ground-fix.mjs, the solve's second half: as today, untouched.
4. THEN THE STEP, before surfaces-keep.mjs: `edge-$n/made/` with structures.json of the first walk's folder and m$n-lidar.json as lidar-built.json; yard.json as yard-kinds.json into each raw-<walk>; for each walk `--walk edge-$n/raw-$W m$n-$W <edge-$n/mend-$W, else edge-$n/raw-$W>` (a new app's own grids say so in their keys; an old walk's do not and give no line); `timeout 10m python -I scan/tools/eave_carry.py live "m$n-$FIRST/roof-edges.json" "edge-$n/made" ...`. A failure or the time running out: one line, "ROOF EDGES: not made tonight; the ones the map had stay", no file, and the update goes on.
5. surfaces-keep.mjs as in (5). After it `twin-r2.mjs put "$FIRST" roof-edges.json`; mapwalks.json gets `edgesWalk` and `edgesAt` as it has cloudWalk and cloudAt.
6. `rm -rf "edge-$n"`, beside the solve's folder and at the end of the map whatever happened.
It stands after the solve so that nothing it does can touch it. It reads the walls and never gives anything back to them: no second round.
THE SWITCH: input `edges` ("yes or no; empty for the setting in the file"), `EDGES_ON: ${{ inputs.edges || 'no' }}`. THE WAY BACK is that word.

#### (7) STEP 1: WHAT IS DRAWN
- THE MAP (scan/public/app.js drawMap, after the fences; index.html a box `data-layer="roofedge"`, "Roof edges the walks saw"): from `st.plants.roofEdges`, on `st.plants.origin` when it is there, as the plants are. Measured: a full line; carried: dashes; bridged: dots; a walk not laid: grey; `beside`: with a red mark at its middle; `earlier`: half as strong. White with a dark rim, for it lies on the pale violet eaves, which are the LIDAR's outline and stay as they are.
- IN 3D (scan/public/together-view.js, together.html a box "roof edges the walks saw"): roof-edges.json of mapwalks' edgesWalk, as thin square bars 1.5 in thick (a line of one pixel is lost on a phone), the same strokes. HEIGHT: this page stands its points on the walks' own ground (surfaces.py write_cloud), not on the lidar's metres, so an end stands at `over` plus the middle height of the ground points (used 1) within 6 ft of it, and at the nearest one's where there is none. Under the picture: how many feet of each kind, by how many walks.
- scan/src/twin.js PART takes `roof-edges` among its .json names; never kept by the browser (no-store).
- docs/MAPS.md gets `plants.roofEdges` beside `plants.solved`, with "LINES ONLY: no roof is made of them, and what lies behind an edge is not told". Its line "Roofs and low structures are the lidar's alone for now" stays true.

#### (8) STEP 1: ITS RULE, before EDGES_ON says yes
| | GO | STOP |
|---|---|---|
| (14)'s question 1 | cleared as (1) has it | a line on the wrong thing, and the file calls it measured |
| the same lines | from one lot's files `live` gives the lines `run carry=yes` kept, foot for foot, 95 in 100 within 1 in; both lots and the new walk. (`stands=` was a bench word: the new walk's own lines must come out with laid false) | under 80 |
| nothing lost | feet in the file = feet the search found, by class | one foot |
| no other map changed | the plants files with and without it differ in `roofEdges` and `at` alone; the fused file is the same bytes; `npm test` | any other byte |
| the time | 10 minutes for ten walks on the free runner | |
Then S4 once by hand on the second lot with edges=yes, its counts read beside the last update's, and then the first lot; then 'yes' in the file and the scan deploy. The owner looks at it as it stands: it needs no judge of inches, for nothing is made of it.
NOT ASKED: how near the lidar the lines lie. That is printed, by `across`, and has no bar.

#### (9) STEP 2: THE COMPOSED ROOF, ON THE BENCH (scan/tools/roof-make.mjs; bench word `undersides roofmake=<run>`)
WHAT IT IS: a third thing beside both sources. The lidar's planes keep the slope and the inside; the walks' line says where a roof ends. On 1 ft squares, with up to TWO roofs over a square (upper, lower), each with a byte for why: the lidar's | ended by a line | carried out to a line | a strip | between two seen edges | the lidar's past a line, not looked at. Kept as roof-made-<run>.json, private; nothing reads it.
INPUT: roof-edges.json's form of a run; roofs.mjs roofsOf (top and planes; tune-roofs.mjs --alone writes the planes too, as z = a east + b north + c); the laid photos through a new word of eave_carry.py, `looks <places.json> <answers.json>`, since only it reads them. compose() is pure and is handed an `ask`. Port settle/pm.mjs `compose` with rule `wc`.
THE NUMBERS, each with where it is from:
1. WHICH ROOF A FOOT BELONGS TO, BY HEIGHT AND NEVER BY DISTANCE. The lidar plane which, carried to the foot, has its height within 2 x root(4 in, the line's; slope across the line x 4 in measured or 5 in carried; 2 in, the plane's own; each squared and added). The plane counts where 10 samples or more on three cuts, 10 ft in to 5.5 ft out, 4 in apart, lie on it within 8 in. Of several the nearest in height. NONE: the foot stands by itself and is not dropped. (4 and 5 in are 6.85 (13)'s middles, rounded; the rest set on made-up houses.)
2. THE LIDAR'S OWN EDGE there: where that plane's squares end on the three cuts, the mean over 5 feet along.
3. A PHOTO'S WORD ON A PLACE 4 in under the plane, laid photos only, within 60 ft: LOOKS THROUGH when its own raw depth there (sure 0.3 or more, within 26 ft, 6.84 step 1) lies 1.5 ft or more past the place (6.84 step 4), or when the named cell and the four beside it are all sky. A THING THERE when that depth lies within 1 ft of it. All else is SILENT: something nearer, a plant, and the name building, for the names are what carried the line and are no second witness. SEEN THROUGH: 4 photos or more, not all from within 3 ft, at least as many as say a thing is there.
4. THE LIDAR'S ROOF GOES ON PAST THE LINE: taken in pieces of 1 ft from the line out, only squares within 10 in of that plane's height, only while seen through, stopping at the first piece that is not. Under what is taken the lower lidar plane comes back where one lies there. Not looked at: it STAYS, and says so.
5. THE LINE LIES OUT PAST IT: the plane carried out in pieces of 1 ft. A measured foot carries it to the line unless seen through. A carried foot carries it 1 ft at most, seen through or not. Where another roof lies under, 18 in or more lower, the new one goes OVER it as the upper of two.
6. NO ROOF OF THE LIDAR'S AT ITS HEIGHT: a strip from the line in to the held wall (`wall_in`), 3.3 ft at most, 5 in where no wall is held, at the line's height, unless seen through. For a carried foot 1 ft at most, and only over a held wall. It is "a strip, not a roof".
7. AN EAVE AND A RAKE THAT MEET, each of 3 ft or more with no roof of the lidar's at its height, both ends within 4 ft of the meeting, their heights there within 14 in: the plane they span, over the feet that were seen of both and no farther. A lone eave tells no slope, and two level eaves none.
8. PAST A LINE'S END the change fades to nothing over 8 ft, each foot asked as any other; it stops where the lidar's own side steps aside by 2 ft or ends.
9. NOTHING PULLS A LINE TOWARD THE LIDAR'S. Tried: no gain.
WHAT EACH CLASS MAY DO
| | in the file, drawn | end a lidar roof where seen through | carry a lidar roof out to it | strip | plane with another edge |
|---|---|---|---|---|---|
| measured | yes | yes | yes | yes | yes |
| carried | yes | yes | 1 ft | 1 ft, over a held wall | yes |
| bridged; not borne; past it a deck; `wallOver` | yes | no | no | no | no |
| walk not laid | yes, grey | no | no | no | no |
| names alone (B) | on edges.html | no | no | no | no |
| the owner's marked roof corner | as today | no | no | no | no |
THE OWNER'S CORNER moves nothing here, for it is kept with the LIDAR's corner as its place (app.js 922): to follow it would be to follow the lidar. It is told beside.
WHERE TWO WALKS' LINES SHOW ONE EDGE (under 14 in out and 12 in high apart) the measured foot is taken before the carried, then the one more photos bear; nothing is averaged. `beside`: neither moves a square.
WHERE WALKS AND LIDAR DISAGREE, in one place:
- the walks saw an edge, the lidar has none: the line stands; a strip or a plane by its class.
- the lidar's roof ends short of the line: carried out to it (5).
- the lidar's roof goes on past it at that height: looks decide (4). Nobody looked: both stay, marked.
- the lidar's roof goes on at ANOTHER height: another roof, and nothing is said of it.
- the lidar has a roof and no walk saw an edge: it stays.
- a wing gone since the flight: an edge ends a roof, it does not take a building away. That stays the whole-shape verdict's.
ITS JUDGING, numbers fixed now; both lots, one commit, nothing tuned between:
| | GO | STOP |
|---|---|---|
| 1. every moved piece over 3 ft wide or 50 sq ft in one place, looked at on its photos | none on another thing | one that a MEASURED line made |
| 2. a walk held out: the roof made of the other walks' lines; EVERY measured foot of the held walk, not only where something moved, off the nearest edge at its height (within 2.5 ft) in 6 ft in and out, over the same for the lidar's roof alone; the mean of each capped at 2 ft | the made roof's mean 0.95 of the lidar's or less, and no more feet over 2 ft off | 1.1 or more, or 5 feet more over 2 ft off |
| 3. the same with all lines moved 3 ft out | its share worse than the true lines' by 0.05 or more | |
| 4. FROM OUTSIDE: the twin's gutters (second lot; 3 and 20 ft) or a tape from wall to drip line at three eaves or more | signed middle within 5 in | over 8 in |
| 5. the twin's walls (second lot): roof taken away over or inside a wall it holds | 5 sq ft | over 15 |
NOT TOLD: row 2 under 30 held feet, or under 8 of them moved by an inch or more. GO on a lot: rows 1 to 4, and 5 where there is a twin. Row 4 NOT TOLD: BETWEEN, "made, its place not proved". ROW 4 IS NOT TOLD TODAY ON EITHER LOT (one gutter over 3 to 4 ft; no twin), so step 2 cannot say GO without a tape or a better reference, and that is said now and not found out later.
WHY THESE ROWS (made-up, some 60 lots of three houses, half of the sides told; houses 17 to 32 and 33 to 48, not used to set them): a right step is told on 68 and 90% of the lots, GO on 90 and 96% of those, STOP on none. A wrong measured line on an awning: GO 41, STOP 27. Lines moved 3 ft out: told on a third, GO on 30% of those; hence row 3, which was NOT tried itself. Names 8 in short (GO 85) and all walks 2 ft off together (GO 100) pass row 2; hence row 4. The first design's row, on moved feet alone, would have had 4 to 12 real feet to judge by where it asked 30.
GO CHANGES ONE THING: `roofMade` may then go with the map behind a switch of its own, for the 3D view. The shade map is another question: its cubes cannot hold inches, and it would read roofs by their height (6.57, parked) after the features session has agreed. The water session is told of roofEdges when step 1 is on: a drip line is what it may want.

#### (10) SELF-TESTS
STEP 1, `eave_carry.py --selftest`, more: on the made-up yard of seed 6 `live` gives run's own lines foot for foot; refuses --twin, --roofs, --first, --stands; a walk not laid comes out grey and whole; a deck past a line says "deck"; two edges 3 ft apart in height over one wall are not `beside`, two 2 ft apart at one height are; the files end to end, two walks each of another turn, shift, size and height.
tools/plants-solved.test.js or a test beside it: withBuiltAndCover with roofEdges, too large for the record (all else unchanged), an old one in `doc` taken out; mergedEdges: a walk out of the pool keeps its line, one in it speaks by tonight's alone, no file tonight. tools/shade.test.js: a record with and without the key gives one fused file, byte for byte. scan/test/together.test.js: an end's height from `over` and the ground points; a map without the file.
A MADE-UP RUN OF (6): a walk copied, then moved by twin-onref.mjs, must leave the copy as it was; the same with a hard link must NOT (so that the test tests something).
STEP 2, `roof-make.mjs --selftest`, yards from settle/world.mjs into scan/tools/roof-make-yard.mjs, on seeds not used here (101 and up), 24 a kind: all ten kinds of (2); each with a wrong carried line on a real awning; each with the sky hardly read; at 8 pulses; on 1 ft squares. No kind worse than the lidar by 5 sq ft at more than 1 house in 24. A storey added: every told foot in the file, and 6 in 10 in the made roof. No lidar roof taken where no photo looked. The measured awning is run and PRINTED, with no bar: it fails today.

#### (11) WHAT IT COSTS A NEW WALK
Step 1: 6.85 (13) has a new walk's own part at 77 s of the free runner, 17 of them A with its nulls and 59 B with its; B and the nulls are not run here, so 17 s or less, and the reading. How long ten walks take in the update, most of it reading photos, is NOT MEASURED: the first run by hand says, against the 10 minutes. Under a cent a walk, beside the owner's ballpark of 10. No Modal, nothing new from the phone, some KB in the record. The set-aside copy takes disk while the update runs (not measured; the photos are not copied). The search and carrying could run on a phone (a guess); the names and the laying are the heavy part and are done already.
Step 2: seconds, once the photos are open.

#### (12) WHAT THE OWNER SEES
On the map and in the 3D view of all walks, white lines along the roofs where the phone saw them end: full where it was measured, dashed where the photos carried it on, dotted over a gap, grey for a walk that was not laid. Beside them the lidar's outline as it is, so that where the two part can be seen at a glance. By 6.85's numbers without B, 73 of 251 ft of held wall, 45 of 164 and 34 of 162 have an edge over them: a fifth to a third, not whole houses.
NOT YET: a changed roof anywhere, a changed shade map, whole roofs of new houses, ridges.
WALK 1798409126535, made for roof edges, has the most of them (62 and 100 ft) and is not laid. In the live update its lines come out grey, for `stands=` was a bench word. That is the laying's work (6.80, 6.75), and they turn white by themselves the night it is laid. (AFTER IT: S4 52184831626 did not lay it because it already stands well, 3.0 and 5.4 in. That is no lack of the laying's, and (18) takes it up.)

#### (13) LEFT OUT, AND WHY
Lines as thin roofs in fuse.js, bringing the lidar's cubes in, and air under an eave: (2), and a slab in metre layers is as tall as its layer (6.56). B in the update. The scorecard and tune_gap as judges: they do not tell inches (6.58). A house's inside filled from its edges: 6.72 a is closed. A roof under a crown from a plane hinged on the line and the lidar's own last echoes: promising (842 -> 427, and 990 -> 434 on fresh ones, made-up), near to what 6.58 closed, a section of its own if ever.

#### (14) SPECULATION, AND WHAT IS NOT KNOWN
- That the 59 in are a lower roof going on past a true eave.
- That the real labeller ends a building within 5 in of the drip line. If it takes gutters for sky, every photo is short alike, and only a tape or a gutter shows it.
- That a photo's depth tells enough past an eave to look THROUGH a roof that is not there. On the second lot plants stand past 62 of 64 carried ft: many looks will be silent there, and then nothing is taken and carried feet add 1 ft at most.
- That lines carried over from an earlier update stay in place: the map's frame is held by the walks that stand, to some inches.
- That the depth's line lies at the roof's own height. A gutter's rim may stand some inches under the roof's plane; step 2's 4 in allows for that and no more.
- NOT TRIED: L-shaped and curved eaves, dormers, two true lines on one eave, real names, a real roof.

#### (15) THE LINES FOR docs/LIDAR-GATES.md
- "eave_carry.py `live`, plants.roofEdges (docs/TWIN-TUNING.md 6.87): reads the lidar's ground for one zero of the heights, and nothing else of it. Its roof edge is told beside, in no rule. Drawn beside the lidar's outline; neither is moved. Were the lidar ten years old and wrong there, this would throw away nothing."
- "roof-make.mjs (the bench only; 6.87 (9)): lays the walks' edges and the lidar's roof planes together. Pairs them by height; an edge with no roof at its height stands by itself. A lidar roof goes only where four photos look through it past an edge the walks hold; where nobody looked it stays, marked. Were the lidar ten years old and wrong there: it throws away no edge (all are in the file); it may keep a roof that is gone where nobody looked, and carry an old plane out to a new edge that has its height by chance. A carried edge the lidar has no roof for moves less of the made roof than one it has: its only witness is names, and the edge itself stays whole."

#### (16) THE ORDER OF WORK
1. (14)'s three runs, read. 2. Meanwhile `live`, the keeping, S4's order with edges 'no', the drawing, the tests. 3. (8), then on. 4. The features and the water session told that a new key is in the record and what it is; nothing is asked of them. 5. Step 2 with its yards; run on the lots only when a tape or a gutter can answer row 4, or to be told BETWEEN with that known. The prototypes to port are in scratchpad roofmap/settle/ (pm.mjs, world.mjs, jj.mjs): saved with the scratch before anything else, for the machine may go.

#### (17) AS BUILT, STEP 1 (2026-12-28; made-up data only, no real walk read; EDGES_ON 'no', nothing pushed to the live map by it. Three built it, a fourth checked it end to end)
WHAT IS THERE: (3) to (8) and (10) to (12) for step 1. `eave_carry.py live` (the head of `run` is one function now, `found`, that both call; `run`'s file and log are the same to the byte, and no number of 6.84 or 6.85 moved); surfaces-keep.mjs `mergedEdges`, `--edges <tonight's pool>` and the last argument of `withBuiltAndCover`; three places and one switch in scan-after-walk.yml; scan/public/roof-edges.js (the strokes and the heights, read by the map, by the 3D page and by the tests alike); twin.js takes the part; docs/MAPS.md, SCAN-DIVERGENCES.md 12, LIDAR-GATES.md. Step 2 is not built.

WHERE IT DIFFERS FROM THE TEXT, OR THE TEXT LEFT IT OPEN
- A WALK THAT COULD NOT BE ASKED KEEPS ITS LINES. (5) has a walk of tonight's pool speak by tonight's lines alone. But one none of whose depth could be read that night (its grids not put right, its photos not there) has said nothing, and its edges would have gone. So the file has one word more, `unread: [walks]`, only when there are any, and `mergedEdges` carries those walks' old lines over with `earlier`, like a walk out of the pool. It is not kept in the home. A walk that was asked and gave no edge still loses its old ones, as (5) says.
- `from` and `to` are whole feet from a, `to` not included. A run ends where its class, `wallOver`, `beside`, or whether a held wall stands behind it changes. A foot the search left out between two measured ones is in no run, and is drawn blank.
- `beside` has an upper bound, 3 ft (6.85 (5)'s), and is asked among laid lines only; the lines face alike within 20 degrees.
- `ends` of a line not borne: 'not told'. A line with a wall standing on over ALL its feet is no roof's edge by 6.84 step 7: not in the file, its feet counted in the log. `over` may be null. A walk whose heights could not be set on the common zero has z in its own heights: only `over` is good there.
- `live` works out no photo's sky (nothing here reads it; the file is the same without). Nothing readable at all: no file, a failing end, and the edges the map had serve again.
- The copies are not begun where they would leave under 3 GB on the disk (and as much again as the walks take, on a run that packs them for study): the pack's own step is not allowed to fail, so the edges must not take its room.
- A home the store will not hand over is not written over: tonight's lines are shown, and the next update puts it right. `corners` name no walk: tonight's alone.
- A map whose walks are not laid and have no ground still gets its old edges back in.
- THE LINE "not made tonight" says why in brackets (no lidar, no walk laid, no room, out of time, or the kind of error alone).
- IN 3D a bar is 1.5 in thick and never under 2.5 pixels, with a dark rim, drawn a little nearer the eye. On both pages the weakest is drawn first (not laid, earlier, gap, carried, measured), or a grey line hides the measured one of the same eave. A line whose height over the ground is known at neither end is not drawn in 3D, and the words under the picture say how many.
- (1)'s last line, `across` in place of beside_roof in what the BENCH prints, is not done here: `run` still prints beside_roof; eave_why.py prints `across`. `live` prints neither.

PROVED, ON MADE-UP DATA ONLY
- END TO END: two walks of 150 photos, each of another turn, shift, size and height, one laid and one not, through the workflow's own lines (cut out of the file), the real move (twin-onref.mjs), the real `live`, the real surfaces-keep.mjs on a folder for the bucket, plantsOfPlace lending the plants to a map whose point lies 33 m off, and both pages in a browser. 17 lines, 206 ft measured, 62 carried on, 119 of it not laid. The strokes as drawn, taken back from the pixels by other arithmetic, against the true eaves and rakes: the map 1.7 in out in the middle (white; grey 0.8), 14.0 at the worst (the ends of two carried parts), the same on the map's own point and on the lent one; in 3D, over ground made to slope, 1.7 in out and 1.1 in high in the middle, 14.0 and 16.5 at the worst. Those worst feet are so in the file already: nothing after `live` adds to them.
- THE SWITCH OFF against the commit before: the same commands in the same order, the same log and the same bucket (times of making aside), for one map (74 commands), two (142), no lidar, no walk laid, no ground, ten walks (202). (`node tools/roof-edges.test.js --against <old yml> <old surfaces-keep.mjs>`.)
- THE SWITCH ON: `live` failing, out of time, no room, a copy that fails, no edge found, no lidar, no walk laid, two maps in one run, an eleventh walk putting one out, a home that cannot be read: every other command and all else of the map as with it off. Too large for the record: the copy is the one without them, to the byte. An old `roofEdges` is taken out by name; with the switch off again none is left in the map, and the home stays.
- A record with the key and one without give one fused file, byte for byte; FUSE_VERSION 13.
- WHO CAN READ IT: the part and the plants file: the admin alone, no-store (asked without being one: 404, and the bucket is not opened). The map's record: the account whose map it is, no-store, as all else in it. The home's key is no part that can be asked for. The run puts nothing in a public artifact, and the log has counts, feet, walk ids and the kind of an error.
- WHAT ONE BAD WALK DOES: no place on the map, no photos, two broken pictures, no planes, no points: the others' lines are made. With NO TRACK at all the whole step stops ("not made tonight"), and the edges the map had stay. Left so: no such walk is laid by any other step either.
- MEMORY AND TIME: ten walks of 150 photos: 46 s and 0.45 GB with 2 jobs; two walks 20 s and 0.33 GB. Ten of 500 photos: 88 s. NOT KNOWN: a real pool's.

NOT DONE, OF (8): its first two rows are for real walks. (14)'s question 1, and `live` beside `run carry=yes` on one lot's own files, foot for foot (the self-test has that on made-up ones). The ten minutes on the free runner: the hand run tells.
KNOWN AND LEFT: the lines of a walk the owner has DELETED stay in the home, faint, for nothing takes them out. The home grows with each walk put out of the pool (some half a KB a line); when the record has no more room its copy goes without, the log says so, and the scan page still has them all.

THE HAND RUN, once (8)'s first two rows are read, and after the scan deploy (the pages before it draw nothing of this). Workflow "S4. After a walk", on the default branch:
- `walks`: the walks of the second lot's last update, as its log has them after "MAP n: walks", newest first, commas between and no spaces;
- `edges`: `yes`;
- everything else as it stands: `adopt`, `study`, `old`, `lay`, `sky`, `far`, `solve`, `new` empty, `big` no.
Read in its answer: "ROOF EDGES FOR THE MAP: ...", "Roof edges of the map: ...", "The walks' roof edges put with the map's plants (2 of 2 files ...)" (1 of 2: the record had no room), and all the other counts beside the last update's. Then the first lot's the same way, in a run of its own. IT CHANGES THE LIVE MAP, by the lines alone, and only until that map's next update: the file still says 'no', and an hourly update for a new walk takes them out again (the home stays). To keep them: 'yes' in EDGES_ON.

#### (18) A WALK THAT STANDS BY ITS TIES (2026-12-28; the rule and the design, WRITTEN BEFORE IT IS BUILT; no new number in it)
THE FAULT. Walk 1798409126535, walked for its roof edges, gives 11 lines and 181 ft of the second lot's 383, and all of it comes out `laid: false`: grey, as if nobody knew where the walk stands. The laying left it where the reference has it because it needed no moving: both solves say of its first part 15 bunches of ties from 9 places, the middle one 3.0 in off as it stands, of its second 15 and 9, 5.4 in (S4 52184831626). "Not moved, for it stands well" is another thing than "nobody can say where it stands", and the file had one word for both.

WHAT COUNTS. A line of photos NOT laid stands BY ITS TIES when all of this is so; else it stays as it is, grey. It is a word more on the line: no line is dropped, moved, renamed or searched for otherwise, and no other line changes.
1. The walk was put by the map's reference, and every photo that gave the line its depth is of a stretch that matched the reference ITSELF, none carried on from a neighbour (eaves.py stands_at, as `stands=` has it).
2. Each of those photos is of a part (a stretch between two losses of tracking) that meets the bar of 6.80 B, each part by itself: ties to other walks that no placing of it saw, of 4 bunches, 3 spells and 2 places at least (walk_graph.py VOTED), the middle bunch 8 in at most AS THE WALK STANDS. Only ties whose other end is a stretch an update has LAID are counted (the next point but one says why). They are the proof's `laid`.
3. That number is of the place the walk has NOW, and of the places the walks it is tied to have now. See the next paragraph.
4. What it is tied to has been laid by an update, asked stretch by stretch and not by the walk. Two that nobody laid, both put by the same reference, may agree with each other and be wrong together; and a laid walk has stretches the laying left out, which stand where that same reference had them (four of the second lot's five laid walks have some, S4 52184831626). A tie to such a stretch counts neither for nor against.
5. Its heights could be set on the common zero, as is asked of a laid walk.
Both solves of the night are asked (stiff and loose), and each that finished must say it; the worse of their two middles is what is written down. The bar is not a word, and no number here is new.

WHAT "TODAY" IS MEASURED AGAINST. The `today` of those ties is how far the two walks' ties stand apart where the map had both BEFORE tonight's solve. `after` is where the solve would have put both. So:
- Nothing was believed tonight: every walk stays, and `today` is of the map as it is. TOLD. This is the case of 1798409126535.
- Something was believed and a walk it is tied to was moved: the number is of a place that walk no longer has. `after` will not do either, for this part did not go where `after` has it. NOT TOLD, grey for this update; the next one measures it against the laid walks where they then stand.
- The part itself, or another part of its walk, was moved: the walk is the laying's then, and what it laid says so by itself. A part it left out is grey: the file the laying writes no longer says which stretches matched the reference themselves.
- After a laying a walk not laid is placed again by the new reference (lay-walks.sh, TONIGHT): it moved. NOT TOLD.
HOW THAT IS SEEN, and not guessed: walk_graph.py leaves a file for every walk it was asked of, and one it does not move is today's own, word for word, marked `refused` or `out`. The walk's onref.json as the edges step has it must BE that file but for the mark; so must that of each walk it is tied to. No mark, or one figure that differs: not told.

HOW THE PROOF GETS THERE. graph-stiff/ and graph-loose/ of lay-walks.sh (graph.json and one small file a walk) go with the mend-* folders out of m$n-lay before it is deleted, only when the edges are asked for, and `live` is given them by an argument of their own, `--graph <folder>`, as often as there are. graph.json learns two things it knew and did not say: of each part `at`, its first and last second, and in its proof `laid`: bunches, spells, places, the middle one today, and the walks, of its ties to laid stretches alone. Those are counted whether or not the solve had by then taken the other stretch out: the solve's own count loses such ties as it goes, and what the map says as it is does not hang on that. (That file lies in the work folder and is deleted with it, so with EDGES_ON 'no' no command, no log line and nothing kept is different.) A photo belongs to the part whose seconds hold it, within the half second the graph itself lets a tie lie outside.
NO FOLDER, a solve that did not finish, a graph.json of an earlier make, one that cannot be read, a walk or part it has no numbers of: NOT TOLD, grey as now, and the step goes on.

IN THE FILE. `laid` stays what it is, false. Beside it `stands: "ties"` and `tie_in: 5.4`, inches across the ground, the worst of the line's parts; both absent on every other line, so a file without such a walk is the same to the byte. A line carried over from an earlier update keeps them, as it keeps `laid`.
ITS HEIGHT IS ANOTHER MATTER. No tie speaks of it: a walk not laid has one height for the whole of it, set by the lidar's ground under what the phone saw of the ground, and its z is as sure as that is. `over`, its height over the walk's own ground, does not hang on it.
IN DISPUTE, AND CORNERS: such a line takes part in neither, as before. `beside` begins at 14 in out and 12 in high. A walk 8 in off in the middle of its ties, at a height the lidar's ground gave it, uses up most of both by where it stands alone, and a laid walk's line is not to be called in dispute on that. Both lines are drawn, each where it is. `corners` are read by nothing.
ITS CARRIED FEET are carried by its own photos alone, as before: were they let in among the laid ones' photos they would speak on the other walks' lines, and those would change.
DRAWN as a laid one is: white, on both pages. The words under the 3D picture tell its feet apart. The step's last line counts the grey ones alone as "walks not laid", and these by a count of their own.
A WALK PLACED BY ITS OWN CORNERS, or by its photos: grey, whatever its ties say. The bar asks for stretches that matched the reference.

WHAT WOULD MAKE IT WRONG
- A bend or a shift that all the walks share: no tie between them sees it. The laid ones have the same fault.
- A middle is not a worst. Some of the part lies farther from any tie than its two places, and is vouched for by the reference's own match there and by nothing else.
- The ties are looked for where the map has the walks near one another, and one that puts them over 8 ft from there is not kept (photo_ties.py `far`). A walk several yards out has lost the ties that say so. What it has left then is look-alikes, spread over those 8 ft, and a middle of 8 in is not to be expected of them; it is not impossible.
- A stretch laid on some earlier night and laid wrong vouches as any other does. It is white on the map too.
- The carried feet of such a line are asked of all its walk's photos that are not laid, those of a part or a stretch that does not stand too. The line's own place is not theirs, but how far along it the edge goes on may be.

AS BUILT (2026-12-28; EDGES_ON is untouched, and nothing of this has run on the real walks yet)
- eave_carry.py: `by_ties` is the rule, one part and one solve at a time; `live --graph <folder>` hands it the solves; `map_file` writes the two words. The bar is `STAND = 8.` there and walk_graph.py's own `VOTED`. `run` is not touched but for what it unpacks. `live` says for each walk not laid, part by part, what its ties say or why they are not told: "NOT LAID, AND WHERE IT STANDS (6.87 (18)): walk ...", and S4's log shows it.
- Its last line: "... of these <n> lines (<ft> ft) of walks not laid, and <n> (<ft> ft) of walks not laid that stand well where they are, by their photo ties to the laid ones (<in> in off in the middle at most); ...". The middle piece is there only when there is such a line.
- walk_graph.py: `at` and the proof's `laid` in graph.json, read by no judgement of its own. scan-after-walk.yml: the two folders moved at the second place and handed over at the third, only when EDGES_ON is yes.
- Pages: roof-edges.js `grey` is the one place that says which line is grey; app.js and together-view.js draw by it. eave_same.py keeps these lines apart from its word, as before.
- Bench: `undersides carry=yes graph=<run> .. live=<run>` hands over what the graph's own solve said, when its tar holds it, and says so when it does not.

A FAULT FOUND BY THE WAY, AND IT STOPPED THE FIRST HAND RUN (2026-12-28, HARD): the update runs on Python 3.11 and the bench on 3.12. edges.py, which `live` loads for the held walls, had a quote inside the same quote, which 3.11 cannot read: S4 52356918488 (the second lot, edges=yes) said "ROOF EDGES: not made tonight ... (it stopped with 1 SyntaxError)", and all else of the map came out as the update before it had it, as (8) wants of a failure. Mended, with the same in match_trial.py (loaded only for `xfeat`); tools/py311.test.js now reads every Python file the update can come to as 3.11 would (47 of them), and the whole step was run on 3.11 on the made-up files. THE BENCH'S GO OF (8) COULD NOT TELL IT: a step that goes live is run once on the update's own Python before its hand run.

TESTED, here: eave_carry.py --selftest with a new part on made-up files of a night: each of the four figures of the bar at it and one past it; the two solves saying different things; a part missing in one; a stretch carried on; no tie to a laid stretch; tied to a walk that is not laid, or not there; a middle that is no number; a walk, or one it is tied to, moved by one figure, or taken by the solve; by its own corners; no heights; no folder; a file cut in half; graph.json of an earlier make. And on the files end to end: with the folder the same lines to the figure as without, the reference's walk marked and no other. walk_graph.py --selftest, on its made-up map half laid: `laid` of every part, those of a walk laid in one part only among them, against the ties counted again another way. By hand, once: that map solved by the command itself, its two new walks put right by the reference and nothing believed: both stand, 3.2 and 2.6 in, and 3.3; one laid walk's file changed by a hair, and neither is told; believed, and neither is told. tools/roof-edges.test.js: both solves, one, none; `--against` the file before this: with the switch off the same calls, log and bucket on six made-up updates.

WHAT THE REAL WALK WILL SAY IS NOT KNOWN YET. Of 1798409126535 the log of S4 52184831626 has 15 bunches and 9 places in each part in both solves, 3.0 and 5.4 in, nothing believed, and no stretch of it carried on (23 of 23 its own). But those are its ties to all the other walks. How many go to laid stretches, from how many spells, and how far off those stand, the log does not tell. The next run says of each part whether they meet the bar, and by how much they miss it when they do not.
TO SEE IT ON THE BENCH: the graph `ln1` its runs used holds no solve's numbers (it was made by task `live`, with no laying run), and a graph kept before this lacks `at` and `laid`. So first `lay start=live` on the second lot's six walks, free, on this code; then `undersides carry=yes graph=<that run>` with `live=` as before. That tar holds one solve's graph.json (the loose one's when both stood down) and S4 asks both. Or S4 itself with `edges: yes`, whose log now says it.

#### (19) STEP 1 READ, AND LIVE (2026-12-28; HARD; both lots; EDGES_ON 'yes')
(8), ROW BY ROW:
| | what came | word |
|---|---|---|
| (14)'s question 1 | cleared for the new walk and the first lot; the second lot's far parts are named one by one, 6.85 (15) | GO |
| the same lines (word `live=`, eave_same.py) | second lot (sm2 52355458095) 189 of 189 ft within 1 in, 94 in 100 called the same class as well; first lot (sm1 52355575108) 315 of 315 and 100; the new walk's own lines (smn) come out laid false, 170 of 186 ft within 1 in, apart from the word: `live` does not let it in by name, `run stands=` did | GO |
| nothing lost | asked at every run of `live`, by class; no foot | GO |
| no other map changed | the made-up updates byte for byte (17); on the live ones the counts of all else beside the last update's are the same: second lot 11,132 squares of plant, 217 KB, cover 41 KB, built 16, solve 21; first lot 9,395, 181 KB, 37, 17, 17 | GO |
| the time | 43 s for five walks, 62 for six, 53 for ten, on the free runner, 600 allowed | GO |
WHAT IS ON THE MAPS NOW:
| | second lot (S4 52368413036, six walks) | first lot (ten walks) |
|---|---|---|
| lines | 25 | 24 |
| measured / carried on / bridged, ft | 144 / 222 / 17 | 153 / 207 / 5 |
| of walks whose place is not sure (grey), ft | 10 | 60 |
| of a walk not laid that stands by its ties (18), ft | 181, the new walk's, both its parts: 3.0 and 5.4 in | 0 |
| in disagreement at one height, ft | 2 | 42 |
| in the map's record | 18 KB, both copies | 15 KB, both copies |
(18) ON THE REAL WALKS: it tells apart. The new walk stands. Of the first lot's three walks with grey lines, the parts read 11.1, 21.8, 12.5 and 18.2 in off, or have no tie to a laid stretch: grey, rightly by the bar; one part of 1795556910374 stands (5.8 in) and has no line.
THE FIRST HAND RUN MADE NO LINE (S4 52356918488), for the update's older Python: above, before (18)'s end. The map lost nothing by it.
WHAT A NEW WALK PAYS: about a minute of the free runner for the whole pool, some 10 s of it the walk's own; nothing on the phone. The search is numba and small; it could run there.
NOT KNOWN: how it looks on the real maps (drawn on made-up data only, (17); the owner has the links); the 42 ft in disagreement on the first lot, more than the bench's 29 from the same walks laid at another time: which of the two lines is right is asked by nothing yet. NOT DONE: the edges the tool misses (6.88); step 2, the composed roof.

### 6.88 The roof edges the walks looked at and the tool missed (written 2026-12-28 BEFORE IT IS BUILT OR RUN on a real photo; two designed it, one attacked both, this is the settled text; bench task `undersides carry=yes missed=<run>`; no live step reads it)

WHAT IS ASKED. The owner, 2026-12-28: "There were plenty of good looks at roof edges. Why can't the AR just find roof edges?" 6.85 (15): of the held wall with no edge, 99 of 169 ft (new walk), 52 of 114 (second lot) and 69 of 93 (first lot) had four good looks and no edge came of them. The rule that two walks must agree costs the most of it. And what a very good look is, in the owner's words (2026-12-21, of another tool): "several weak signals, one or 2 really strong signals, or some blend of the two."

IN SHORT
- WHY IT MISSES THEM: not the grid and not broken lines. The place where the building's name ends wanders too much from photo to photo for the 8 px that B asks.
- PART 1, ONE WALK MAY SPEAK, for the bench: a line by the names of one walk, borne by its own depth points or its own measured edges beside it. A class of its own, weaker than two walks'. IT WILL NOT WIN MOST OF THEM BACK: made-up, 9 to 17 ft of each 100 at stake; on the real lots some 16 to 31 of 182 ft at that rate, and more likely fewer.
- PART 2, A CARRIED LINE STOPS AT A CORNER, for the bench: small and safe. It takes 6 of 100 wrong carried feet, four wrong for each right.
- PART 3, THE DOUBT of a carried foot, in inches, from two known numbers. Printed; it changes no class.
- NOT BUILT: looks too low (the 36, 31 and 14 ft), the mending of a carried line, another walk's line to steady it, the doubt as a gate, the photos' own distance.
- These three lots have been looked at. The most any of it can earn on them is CANDIDATE.
- Neither the lidar nor the twin makes, moves or drops an edge here.

#### (1) WHAT THE MADE-UP YARDS SHOWED (HARD, of made-up yards only; scratchpad miss/onewalk, miss/doubt, miss/attack1, miss/settle)
42 yards for part 1, four walks each: 6.85's houses with crowns behind most of the house, boughs before some of it, names wandering 2 cells, 12% of cells named wrong. 18 of them have a fault more: another house behind, dormers, a porch, a hedge, a steep roof, names that end short, a walk that drifts 2 ft, walls 6 in off and three that are no wall, 40 photos from one place. 38 yards for part 2.
WHERE B LOSES A LINE THAT IS THERE, one walk, 89 ft of true edge with four good looks (two sets of yards):
- 65 and 69 ft are lost. At 65 and 68 of them the TRUE line itself does not stand by B's word. A grid four times finer finds 3 to 4 ft more; lines broken short cost 1 ft or less.
- A foot has 6 climbing looks in the middle. The name ends within 8 px of the true place in 31% of them, 8 to 11 px off in 12%, 11 to 16 in 10%, farther in 8%. Building goes on over it in 15%, a plant or nothing clear in 15%, no building in 9%. "As many for as against" then fails on a true edge.
- With 11 px for 8, and 11 to 16 px silent, up to twice as much is found, and as much again that is wrong: 39 right, 33 wrong, 39 with the walls moved (ft a walk, ten yards, looks from 1 in 4 asked too). So the wider bar needs something behind it.

WHAT STANDS BEHIND IT, ft a walk, right / wrong / walls moved 6 ft (in brackets the feet AT STAKE alone: no edge by 6.84, A or B, and a walk with four good looks; right / wrong of so many):
| | 8 yards it was designed on | 11 more | 13, most with faults | 10 FRESH, 6 with faults, made after the rule was fixed |
|---|---|---|---|---|
| first design, 4 points | 20 / 1 / 1 (25 / 2 of 201) | 17 / 1 / 1 (49 / 2 of 391) | 15 / 4 / 3 (60 / 17 of 261) | 20 / 3 / 2 (33 / 2 of 377) |
| the attack's: without the photos' own distance, 3 points | 23 / 1 / 2 (12 / 2) | 17 / 1 / 2 (27 / 0) | 17 / 4 / 3 (72 / 17) | 20 / 3 / 2 (35 / 0) |
| **THE RULE OF (2)**: the same, 2.5 points, and depth points or a known edge by it | 26 / 1 / 2 (21 / 2) | 20 / 1 / 2 (50 / 0) | 18 / 5 / 4 (72 / 17) | **21 / 4 / 3 (35 / 0)** |
- WHY 2.5 AND NOT THE ATTACK'S 3: "3 points without the photos' own distance give what 4 gave with it" is true of all feet, most of which the walk's own depth or A had already. At the feet at stake it finds half as much on 19 yards. 2.5 finds what the first design did there, and is plainer. It was chosen on the first 32 yards and fixed in writing before the ten were made.
- WHY DEPTH POINTS OR A KNOWN EDGE ARE ASKED FOR: without either, what is left at 2.5 points was 0 to 0.2 ft right and up to 1 ft wrong a walk. Names alone, by one walk, say nothing that can be used.
- HOW MUCH COMES BACK AT STAKE: 17% on the 32 yards looked at, 9% on the ten fresh ones. The real lots are poorer: 6.84's edge stands over 11, 17 and 7% of the held wall there, over 43% on these yards.
- WHAT IS WRONG is mostly the right edge in the wrong place, 1 to 2.7 ft off. Worst of the fresh: another house behind 21 / 11 / 4, drift 24 / 7 / 3, names short 27 / 6 / 3, bad walls 14 / 5 / 5.
- THE PLACE of all feet put down on the fresh ten, off the true edge: 7 / 13 in out, 5 / 11 high (50 / 80%).
- The walls moved OUT 6 ft put down 53 ft where the true walls gave 996; moved IN 177, of them 131 on edges that are really there (an upper storey's, mostly).
- NAMES THAT END SHORT ARE NOT SEEN FROM INSIDE. The attack asked for the middle of the names' ends along 6.84's own lines, with its sign. Tried on two yards whose names end some 5 px short: it reads 1 px (own walk) and -3 (others), and on four yards without that fault 1 to 3 and -3 to 5. 6.84's points stand by the name's turn, so the line is as short as the names. The row is not used; only something from outside (a gutter of the twin, a tape) can tell.

WHERE CARRIED LINES GO WRONG, 18 yards, and 20 made for this text (17 of them after the rule was fixed; a porch under the eave, a hip roof and a wing square to the house among them): 8,240 ft right, 1,416 wrong, over half of the wrong past the end of the edge.
| | wrong ft taken | right ft taken | wrong for each right |
|---|---|---|---|
| a stop at a corner: 13 yards; the next 5; the 3 new kinds; **the 17 fresh** | 27; 38; 0; **24** | 12; 2; 1; **7** | 2.3; 19; none; **3.4** |
| all 38 yards | 89 | 22 | 4.0 |
| a stop where the doubt is over 11 in out or 9.4 high (18 yards) | 435 | 602 | 0.72 |
| a stop at 12 ft; at 3 times the known length (18 yards) | 313; 235 | 352; 217 | 0.89; 1.08 |
| a stop where the roof bends (13; 5; 17 fresh) | 54; 0; 24 | 19; 10; 16 | 1.7 |
- 27 of the 38 came from one yard. The bar for keeping it, 3 wrong for each right and 20 ft on the fresh yards, was written before those were made, and it is met with little to spare.
- ON FEET THE DEPTH HOLDS (each line of 6 ft and more, its outer third hidden, 28 yards): the corner stop took 7 of 2,434 ft. So it hardly ever stops a true edge.
- THE DOUBT AS A GATE FAILS ON THE REAL LOGS TOO: by the lidar as a loose check (24 in out, a part's height within 36 in) feet under the bar lie on its edge at 258 of 317 (81%), feet over it at 90 of 109 (83%). It would take 24 of the new walk's best run of 37 ft and 1 of the second lot's 23 faulty ones.

6.85 (15) CORRECTED IN ONE WORD: it has the second lot's 46 and 21 in as "a short line's slope carried too far (INFERRED)". The log does not bear that out. HARD: lines 5 and 6 of walk 5 are one fitted line, 2.9 in 12; line 4 of walk 4 rises 10.7 in 12, and walk 5 itself has a line of 11.6. They stand 28 degrees apart in one upright plane. INFERRED: two slopes of roof that meet, each line carried straight on past the bend. Nobody here can look at the photos.

#### (2) PART 1: ONE WALK SPEAKS
1. WALLS, looks and walks as B has them (6.85 (3) 1 and 2): held wall named building, 6.5 ft tall, 3 ft long, a foot more at each end; each walk by itself.
2. LINES: B's search as it is (from the wall's face to 3.6 ft out, 6.5 to 22 ft up, to 12 in 12, three a wall), with ONE change: the name's end is FOR within 11 px and SILENT from 11 to 16. Once with looks that climb 1 in 2 and once more with looks from 1 in 4. Lines of 5 ft and more. (11 px is A's own number, and 62 of 62, 69 of 73 and 119 of 119 real known feet were borne by it.)
3. IT MUST HAVE one of these, both the walk's OWN: edge points of 6.84 within 1 ft of the line in 2 photos or more; or a measured edge of 6.84's that lies in line with it (within 10 degrees, 1 ft at its near end), meets it at a corner (they pass within 14 in, within 4 ft of an end of it), or stands level at its height (both under 1.2 in 12, 6 in).
4. POINTS, 2.5 or more:
| witness | points |
|---|---|
| edge points by it, 4 photos or more; 2 or 3 | 2; 1 |
| such a measured edge | 1 |
| looks of differing steepness: 0.2 apart, 10 to 90% of its photos | 1 |
| 6 stands (a new one after 3 ft or 8 s) | 1 |
| two spells, 10 s apart (walked past, then looked at again) | 0.5 |
| the picture's own lines along it in 3 of 10 photos more than beside it (1.4 and 2 ft over and under), of 4 photos | 0.5 |
| 4 in 10 or more of the stands against it | -1 |
| found only with looks from 1 in 4 | -1 |
| its place at the rim of what is asked (over 3.55 ft out, or over 0.3 ft behind the wall's face) | -1 |
5. OUT: a line past which most photos name a deck or a pergola (told apart, as in B); a line whose middle stands 21.5 ft up or more (cut by the ceiling of 22).
6. One edge a foot of wall, the most points first; a line that has lost feet to a better one keeps the rest if that is 4 ft or more. The place is the line's own: nothing is fitted again (tried: 26 -> 18 ft right).
Every number is the first design's, set on made-up yards, but the 2.5 and step 3, which are this text's.
CLASS: "one walk, by names and its own depth points". Told beside 6.84, A and B, added to none of them, and never called measured or carried. Two walks that agree are B and stay so.

#### (3) PART 2: A CARRIED LINE STOPS AT A CORNER
1. Asked of A's CARRIED feet alone. Known feet are never touched.
2. The other line is borne, of any laid walk, over 20 degrees from this one, passes within 1.5 ft of it at a place past its known part, and has a foot, known or carried, within 12 ft of that place.
3. It is a corner when (a) both are rakes (over 2 in 12), facing the same way (32 degrees) and leaning against one another: a peak; or (b) one is a rake and one is level, and they face 60 degrees or more apart: where an eave ends and a gable begins, whichever of the two is carried.
4. What lies more than 1 ft past that place is told as "carried, past a corner". It is in no count and stays in the file.
IT DOES NOT SEE a jog, a hip (two level edges; tried: 20 wrong ft for 4 right in all, but 4 for 3 on hip roofs, too little to go by) or a bend.

#### (4) PART 3: THE DOUBT, AND TWO WORDS
- THE DOUBT of a foot, out and high alike, in inches: root(2 x 2 + (3.46 / known ft x ft from the middle of the known part)^2). The known part is all the known runs of one fitted line together. Six ft known and 10 ft past their end: 8 in. Three ft known: 13. (The 2 in is the prototype's floor for a line's middle, under 6.84's 3; the 3.46 is root 12, 2 in at every foot of the known part spread over its length.)
  Made-up, 4,560 carried ft that are not past the end: within one of it 62% high and 74% out, within two 89 and 95%. The scatter of the line's own points, by spells of 10 s, did no better than this plain sum.
  It says how far off a TRUE edge may lie. It says nothing of a line that has run past its end, and it decides nothing.
- "UNDER ANOTHER LINE", a word: a carried foot under another borne line of the same face, 18 in out or less, by more than 8 in and twice their joint doubt. Made-up 48 right and 46 wrong, so it takes nothing out. On the second lot it would name both faulty parts, 23 of 23 ft (worked out from the log).
- "NEAR THE GROUND", a word: a carried foot under 5 ft over the walk's ground.

#### (5) THE CLASSES, strongest first
| class | who says it | counted as |
|---|---|---|
| measured | the depth (6.84) | an edge, its place measured |
| carried by names | A | an edge, with its doubt in inches |
| seen by names, two walks | B | an edge, no distance used |
| ONE WALK, by names and its own depth points | (2) | told apart, in no other's count |
| carried, past a corner | (3) | kept, in no count |
| past a deck; under another line; near the ground | words | nothing is dropped by a word |
6.87's file and drawing hold what they hold today. Nothing of this section goes into them by these runs ((8)).

#### (6) THE NULLS
- PART 1: the walls moved 6 ft out and 6 ft in, the same steps, the mean of both, and each printed by itself. What it does NOT see: names that end short, a wall 6 in off, a walk that drifts, a real edge of another storey (it calls that false; hence the two apart).
- PART 1, WITH NOTHING TO LEAN ON: the same lines with every walk given ANOTHER walk's points and measured edges, moved 6 ft along the wall. How much of what was put down still comes: whether step 3 asks anything on a real lot. Printed; new here and not tried, so it has no bar.
- PART 2: the hidden thirds of (7).

#### (7) WHAT JUDGES IT WITHOUT THE LIDAR
- A WALK HELD OUT: each walk's lines by (2), wherever they fall, against measured lines (6.84) of the OTHER walks within 3 ft; in out and high, 50 and 80%, each foot once. The other walk's depth took no part. The only row with a bar for the place of part 1.
- THE WALK'S OWN MEASURED LINES, each taken away whole with its points: does a line by names come there, and how far off? Printed. It tries the names' place and not the rule, for with its points gone step 3 has little to ask.
- HIDDEN THIRDS, part 2: each known line of 6 ft and more, its outer third hidden, one end then the other: how many hidden feet, which the depth holds, would the corner stop take?
- ANOTHER WALK'S MEASURED LINE by the feet the corner stop takes, 18 in out and 12 high or nearer.
- THE TWIN'S GUTTERS, as 6.84 has them, with 3 of them and 20 ft. The second lot has one over 3 to 4 ft and the first none, so this row is NOT TOLD today, and nothing here can prove a place against an error that all names share. Said now and not found out later.
- THE LIDAR'S EDGE by place and height (eave_why.py's `across`): printed beside each class, in no rule. If the lidar were ten years old and wrong here, this would throw away: nothing (that line goes into docs/LIDAR-GATES.md).

#### (8) THE RULE. No number moves after the first real run
Each of the three runs has a word of its own for each part; then one for the three together. In `ecn` part 1 is the new walk's own lines; the other five walks' are printed beside.
| PART 1, ONE WALK | CANDIDATE | STOP |
|---|---|---|
| ft put down where 6.84, A and B have no edge, each once | 5 on a run; 15 on the three together, with 5 or more on two | together under 6 |
| walls moved, of all ft put down | a quarter at most | half, with 10 ft or more put down |
| off other walks' measured lines, in, out; high (50 / 80%) | 8 / 14; 6 / 12 (first lot 12 / 20; 10 / 15), on 15 ft and 3 walls | never |
NOT TOLD on a run: under 15 ft at stake (four good looks, no edge) with 2 photos' points or a known edge by the best line there, for then nothing could be asked. NOT TOLD on all three: the way is closed for want of depth at the edge, not by a STOP. Under 15 ft or 3 walls to hold it against: BETWEEN, "seen, its place not proved". Anything else BETWEEN.
WHERE THE BARS COME FROM: 15 ft is about the low end of (1)'s 9 to 17% of 182 ft. 6 is under half of it. The quarter is over what the yards gave (12% on the fresh ten, 17% on the 13) and the inches are 6.84's; the fresh yards meet them by an inch, so a good tool may well be told BETWEEN.
| PART 2, THE CORNER | CANDIDATE | STOP (it becomes a word) |
|---|---|---|
| ft it takes, the three together | 8 | |
| of them by another walk's measured line | a quarter at most | half, with 8 ft or more taken |
| hidden third taken | 1 in 20 at most | 1 in 10 |
NOT TOLD: under 8 ft taken together, or under 15 ft hidden. On one run under 3 ft taken is NOT TOLD there. Else BETWEEN.
PART 3 has no word. It is printed, and beside it at how many of the carried feet with another walk's MEASURED line the height lies within one and within two of it.
GO IS NOT TO BE HAD FROM THESE THREE. A CANDIDATE is asked once more, by the same commit's rule, of the next walk that nobody has looked at. There part 1 wants 5 ft, a quarter and the inches; part 2 wants 3 ft and its two shares. GO there: its feet may go into 6.87's file as a class of their own (part 2 as a mark on a carried run), each behind a switch of its own that is off till the owner has seen the pictures; never over a stronger class; nothing dropped. BETWEEN: the pictures first. STOP closes that way for names on this grid, not the AR.
THE DOUBT may be written into 6.87's file with the carried runs at any time: it changes no class and no place.

#### (9) PRINTED
FIRST, WHETHER THERE IS ANYTHING TO ASK: at the feet at stake, how many have edge points of 2 and of 4 photos, a known edge, 6 stands, two spells by the best line there; along 6.84's lines the share of the names' ends within 8, 11 and 16 px, own walk's and others' (whether (1) is true of real names; the middle with its sign beside it, which proves nothing).
PART 1: lines and feet by points and by witness; those found only from 1 in 4 apart; where another walk has four good looks, how many of its photos are for the line and how many against; a deck's foot; the nulls, out and in apart; (7)'s rows; THE WHOLE again: held wall with an edge by 6.84, with A, with B, with this.
PART 2: each stop: which line, a peak or an eave's end, ft taken, another walk's line by them; the hidden thirds.
PART 3: carried ft by doubt (to 6 in, to 12, over); the two words' feet.
OF THE LOOKS TOO LOW: how many of the 36, 31 and 14 ft lie under a known rake's line, under a level one, under neither.
PRIVATE: eave-missed-<run>.json, and drawn on the owner's photos beside the others (edges.html), one walk's lines in a stroke of their own, feet past a corner paler. The public log: counts, feet and inches; no place, photo name or map id.

#### (10) THE RUNS AND THE BUILD, AND HOW 6.85 STAYS WHAT IT IS
- A NEW FILE, scan/tools/eave_missed.py, and a new word, `missed=<run>` beside carry=yes, as why=<run> is. eave_carry.py and eave_edges.py are not edited: no number, name or line of theirs. It runs eave_carry.py's search with the kept run's own words through its ear (`tell`) and says, as eave_why.py does (`same_as`), that every edge of that run has come out again, place for place. If not, it says so in capitals and gives NO word. `carry=yes` without the new word makes the same log and the same file, byte for byte.
- B's word on a photo has its 8 px and its 1 in 2 inside compiled code. The new file has its own copy with these as arguments. The self-test asks it with B's own numbers and wants B's own lines, foot for foot.
- To port: miss/onewalk/feat2.py and one.py (`Seen` without its many planes, `pieces`), miss/attack1/corner.py (`cut_at`), miss/settle/tab.py and fresh.py (the rule as settled), corn2.py and hid.py. Some 300 lines.
- THE RUNS: missed=ecn, missed=ec2, missed=ec1, each with that run's own words (6.85 (13), (14)); one commit, one day, nothing tuned between. No STOP is acted on before all three are read.
- SELF-TEST FIRST: B's numbers give B's lines; two yards of new seeds, part 1 right 15 ft a walk or more, wrong 1 in 5 at most, walls moved a quarter at most; the same with no depth at all: nothing put down; a deck's foot in no count; 40 photos from one place: under 5 ft a walk; the corner: an eave stopped at its gable, a peak, an eave that runs on over a porch's roof NOT stopped, known feet never touched; the lidar and the twin changed or left out: the same lines; the whole run on files; a run with nothing to ask is NOT TOLD and no STOP.

#### (11) WHAT IT COSTS A NEW WALK
Part 1 on made-up walks: about half a second of one core for a walk and a piece of wall, so some 15 to 20 s for a new walk and 27 pieces. Parts 2 and 3 are arithmetic on lines already found. Under a cent by 6.82's guess, beside the owner's 10 cents; no card, no model, no Modal, nothing new from the phone. Light enough for the phone (a guess, not timed). It wants 6.84's points and lines and the held walls, which the bench has and the update makes. The nulls are the bench's.

#### (12) WHAT DID NOT EARN ITS PLACE
- THE PHOTOS' OWN DISTANCE (the same feet asked in upright planes 8 ft in to 11 ft out): the first design's centrepiece and its dearest step. Without it as much is found and as much is wrong.
- LINES FOUND AGAIN BY HALVES OF THE STANDS: 5 to 12 of 53 ft kept. The looks are too few to split.
- THE 11 px FOR B, two walks, with nothing behind it: 22 / 2 / 3 -> 38 / 7 / 9 ft, then 8 / 8 / 3 -> 13 / 9 / 13. B stays as 6.85 has it.
- MENDING A CARRIED LINE BY THE NAMES: 72 of 3,821 ft from wrong to right. ANOTHER WALK'S LINE TO STEADY IT: 92 right and 60 wrong added on fresh yards.
- SLOPES TO 15 IN 12 (one real rake is 13.8): tried by nobody, so not in the rule. That rake is a known line already.
- LOOKS TOO LOW. A line that "stands still" (all photos' ends meet at it, not some feet behind): on rakes it is a sound test (145 right / 81 wrong / 181 moved -> 77 / 10 / 9). But it was tried where nothing was lost: 1,292 of its 1,296 ft of wall had four good looks. On yards with feet lost as the real ones are it added 1 of 111 ft. It found nothing where names end short and 15 right to 10 wrong on two steep roofs; 67 of the 81 real ft are at a house of 10 to 14 in 12. LEVEL EAVES: 0 ft right in every yard; closed. Opened again only if (9)'s row shows 15 ft or more under known rakes on roofs of 9 in 12 and less.

#### (13) SPECULATION, AND WHAT IS NOT KNOWN
- Whether real names scatter as the made-up ones do. If they are better, 8 px costs less than (1) says and part 1 has less to win.
- Whether depth points lie by the edge where 6.84 made no line. All of part 1 hangs on it. 6.84 (9): 31 to 47% of its edge points stand in lines of under four photos, so some are there; over which walls is not known.
- If part 1 comes to little, what is left is the names' own raggedness (SPECULATION). One cell of the kept grid is some 5 px, so 8 px is a cell and a half. Finer names at the edge, or photos taken nearer and steeper, would then be worth more than another rule. Neither was tried.
- Whether the two parts of the second lot are a bend in the roof. The photos there would show it.
- How many real feet the corner stop takes. 6.85 (15)'s log counts "a corner passed" at 3 lines of 35: the first lot's line carried 34 ft, to 35.5 ft over the ground, whose last 12 or so ft have the lidar's nearest edge 16 to 18 ft off, and the second lot's lines 5 and 6. That count is by another measure, and says neither where they cross nor whether (3) would stop them.
- A walk that drifts: nothing in part 1 sees it but another walk's looks, printed.
- Of the made-up houses many share one plan, the yards are all by the hands that made the rules, and their known edges are all true. Hip and porch roofs were tried for part 2 alone, on three yards each.

#### (14) AS BUILT (2026-12-28, made-up data only; no real walk or photo read yet; no number of (2) to (8) moved)
FILES. scan/tools/eave_missed.py (the three parts, the nulls, the log, the words) and eave_missed_yard.py (its self-test). eave_look.py draws eave-missed-<run>.json as edgelook-missed.json, and edges.html shows it as "Missed ones" beside "Carried on". eave_carry.py and eave_edges.py: not a letter changed. Without the new words the bench script does the same steps with the same words as before (both versions run side by side on stand-in tools, six sets of words: the same), and the "Carried on" and "By undersides" drawings are the same byte for byte.
WORDS, task `undersides`: `carry=yes missed=<run>` with that run's own words; `carry=yes missed=yes draw=<run>` draws a kept one again; `carry=yes together=<run>+<run>+<run>` reads the three kept files and gives the one word of (8). If the kept run's edges do not come out again the run says NO WORD in capitals, ends red and is not drawn.
IT IS THE RULE THAT WAS TRIED: beside the prototype on five of its own yards every line lies in the same place and the feet put down are the same (197, 161, 164, 26 and 29; walls moved 16, 16, 19, 0 and 0). One thing differs by a hair: along a sloping line the file counts its own feet and the prototype the wall's, so one witness of 6 or 7 lines has another count. No foot changed by it.

THE SELF-TEST'S CLAUSE FOR FRESH YARDS IS NOT MET BY EVERY YARD. (10) wants "two yards of new seeds, part 1 right 15 ft a walk or more, wrong 1 in 5 at most, walls moved a quarter at most". Six yards of seeds nobody had looked at, asked in the order 61 to 67 (63 is the yard of photos from one place), no number changed between them:
| yard | right / wrong, ft a walk | walls moved, of all put down | over wall with no edge by 6.84, A or B: right / wrong ft, four walks | off other walks' measured lines, in: out; high (50 / 80%) | the clause |
|---|---|---|---|---|---|
| mid 61 | 15 / 9 | 5% | 0 / 7 | 5.8 / 18.2; 1.6 / 11.4 | NOT MET (wrong over 1 in 5) |
| two 62 | 13 / 0 | 25.5% | 0 / 0 | 3.1 / 4.0; 5.8 / 7.5 | NOT MET (under 15; moved over a quarter) |
| mid 64 | 28 / 1 | 13% | 24 / 0 | 10.9 / 12.5; 2.2 / 4.8 | met |
| two 65 | 26 / 0 | 6% | 12 / 0 | 1.4 / 12.6; 7.2 / 10.2 | met |
| jog 66 | 28 / 1 | 10% | 24 / 0 | 11.6 / 16.6; 5.0 / 9.1 | met |
| mid 67 | 22 / 4 | 20% | 7 / 0 | 9.2 / 11.7; 5.6 / 9.2 | met |
- All six: 22 right and 3 wrong a walk, walls moved 12%: what (1)'s ten fresh yards gave (21, 4, 3). So the rule is what (1) says it is, and single yards scatter by more than the clause allows.
- THE SELF-TEST KEEPS mid 64 AND two 65, WHICH MEET IT. They were taken because they pass: they guard the code from now on and are no proof of the rule. The six together are.
- Seed 61's 35 wrong ft: most are the right edge 1.6 to 3.3 ft out of place, 9 of them over the yard's false wall. And all 7 ft it gave to walls that had nothing were wrong. That is what a wrong word would look like on a real lot, and the walls moved (5%) did not warn of it. Its place against other walks did (18.2 in).

AND THE PLACE BAR OF (8) IS HARDER THAN IT SAYS. "The fresh yards meet them by an inch" was of the distance off the TRUE edge. Held against other walks' MEASURED lines, which is what (8) asks, none of the six would be CANDIDATE by place: 62 has too little to hold it against (25 ft, 2 walls), the other five are over 8 / 14 in out or 6 / 12 high. The measured lines' own error is in it. The bar stays, for it was fixed first; but BETWEEN is the likeliest word for part 1 even if it works, and a BETWEEN by that row alone does not say the tool is bad.

THE SELF-TEST, whole: 4 min 30 s on 4 cores with two parts beside each other; on slower ones up to twice that.
- B's numbers give B's lines, foot for foot. With no depth nothing is put down. The lidar changed, and lidar and twin left out: the same lines.
- 40 PHOTOS FROM ONE PLACE: 6, 0, 0 and 0 ft put down. "Under 5 ft a walk" is met as a mean (1.5) and NOT by the first walk alone.
- A DECK: 64 ft of its foot told apart, 0 counted.
- THE CORNER: an eave stopped at its gable, a rake at its peak and at its eave, known feet never touched; an eave that runs on over a porch's roof is not stopped, EXCEPT where that roof is steep and comes up to within 18 in of the eave: there (3)'s own words make it a corner (19 ft taken). Not mended, for the numbers are fixed; a stop over a porch is to be looked at in the pictures.
- Hidden thirds on the six yards: 0 of 276 ft taken.
- The whole run on files, a kept run of another search (NO WORD), a run with nothing to ask (NOT TOLD, no STOP), the drawing, the three together.

WHERE THE TEXT LEFT A CHOICE, made before any real run:
- "Ft put down where 6.84, A and B have no edge" are feet of HELD WALL asked, each once whoever says it. "Of all ft put down" and the nulls are the lines' feet, each once a walk, added up.
- In a run that puts one new walk in (`ecn`) only that walk's lines count; the others' are printed.
- Held against other walks: each foot put down is one entry, its middle distance from the measured lines within 3 ft.
- The corner's feet are A's counted feet, each once; all feet of A put down are printed beside. (Changed for the share by another walk's line: (15) 1.)
- "Together": a run counts for the place if it has 15 ft and 3 walls to be held against; every such run must meet its own lot's bar and there must be one. The first lot's looser inches are asked with `lot=first`, as in 6.85.
- NOT TOLD is asked before STOP. "Near the ground" is of the walks' own ground, never the lidar's.
- "Within 14 in" at a corner of two measured edges is 1.2 ft (14.4 in), as it was tried.

WHAT IS DRAWN: measured, carried, two walks' names, one walk's (dotted), the corner a line stopped at, what lies past it (paler), each with its points, witnesses and doubt when tapped. Seen in a browser on a made-up file only.
Were the lidar ten years old and wrong here, this would throw away nothing (docs/LIDAR-GATES.md).
NOT DONE: the three runs. NOT KNOWN: how long one takes there (a walk that speaks is searched three times, with the walls where they are, 6 ft out and 6 ft in, each at two steepnesses).

#### (15) CHECKED AND MENDED BEFORE ANY REAL RUN (2026-12-28, by another hand; made-up data only)
Every number below is of made-up yards or made-up files. No real walk or photo was read, and nothing was sent off.

WHAT HELD
- THE TEXT AND THE TOOL: points, pixels, steepnesses, distances and bars read one by one against (2) to (8). They are the text's, but for the corner's share below.
- FRAMES AND SIGNS: two yards (64, 62) turned, moved and raised: the three parts give the same numbers and the same feet. Five walks of other turn, shift, size and height, one half out of place, one without names, one without mended depth: the one line put down (39 ft) lies 9 in off the true edge, the same all along, and does not run past its end.
- THE WALLS MOVED go through the very same steps as the walls where they are.
- A TOOL THAT ASKS THE PHOTOS NOTHING: each walk's names given to other photos of the same walk, six yards: 0 ft put down. With no depth: 0 ft.
- THE BENCH SCRIPT, by stand-ins for the bucket: nine sets of words without `missed=`, the old script and the new: the same calls and the same output. With the real tools on made-up files: carry=yes, then missed= of it, the drawing again, the three together, for a second lot, a new walk alone and a first lot. A kept run asked with other words: NO WORD, red, not drawn, and the run kept is not touched. eave_carry.py and eave_edges.py: not a letter changed. Four kept files of 6.84 and 6.85 are drawn the same but for the time of making.
- THE LOG: counts, feet, inches and walk ids.

MENDED
1. THE CORNER'S SECOND BAR COULD NOT SPEAK. THIS CHANGES WHAT A BAR IS TAKEN OF, not its number, and is to be known when the word is read. (8) asks how many of the feet taken have another walk's measured line by them. As built both were counted among A's own feet, and a foot with a measured line by it is hardly ever one of those: it is 6.84's already. So a false corner whose far side another walk had MEASURED came out at 2 of 7 ft, BETWEEN, where the truth was 14 of 19. Now the share is of ALL feet put down past a corner, and that case is a STOP. The 8 ft and 3 ft are still of A's count. The first way's numbers are printed beside, in no bar.
2. "Ft taken" no longer counts a foot that another line, one that goes on, carries too.
3. "Could be asked", which decides NOT TOLD, took a deck's foot and lines cut by the ceiling for lines. It leaves them out.
4. `together=` with a run that has no word ended green. It ends red.
5. "With nothing to lean on" printed 0% where no other walk has points. It says NOT TOLD.
6. In `ecn` "four good looks whoever's" counted the new walk's alone. It says so.
7. Of more than 40 lines the rest were left out without a word. They are counted.
8. The self-test has the false corner, the names given to other photos, and the null of the next paragraph.

WHAT THE BARS DO NOT SEE. Printed now, in no bar, for the bars were fixed first:
- "WITH NOTHING TO LEAN ON" IS A WEAK NULL. 6 ft along an eave is the same eave, and "level at its height" does not move at all: 28 to 71% stays on the four yards where it was read. Beside it now: the walk's own points and edges 3 ft up and 3 ft down. On the six yards that leaves 10% (4 to 15%).
- THE PLACE BAR SAYS NOTHING OF THE NEW FEET. A foot of wall with another walk's measured line over it has an edge already and is not new. So the inches are those of feet the depth had anyway.
- NOR DOES "WALLS MOVED", which is of all feet put down. Of the new feet alone (feet of wall, the six yards of (14) together):

| yard | new ft | the same with the walls 6 ft out / 6 ft in |
|---|---|---|
| mid 61 | 7 (all wrong) | 0 / 0 |
| two 62 | 0 | 0 / 11 |
| mid 64 | 14 | 0 / 0 |
| two 65 | 12 | 0 / 11 |
| jog 66 | 24 | 0 / 19 |
| mid 67 | 7 | 0 / 11 |
| together | 64 | 0 / 52: the mean 26, 41% |

  Of all feet put down it is 12%. So the new feet are worse borne out than the row with a bar says, and A CANDIDATE CAN BE EARNED BY FEET THAT ARE NOT NEW. The line "OF THE NEW FT ALONE" is to be read before any CANDIDATE of part 1 is believed, and the pictures of those feet looked at. Not known: how much of the 52 is a real edge of another storey.

ODD, AND LEFT AS IT IS, for the rule was fixed first: "level at its height" has no limit of distance across the lot; the second measure of a line's end may leave a line with 0 photos of its own; a corner's other line is drawn on without end.
NOT CHECKED: how long a real run takes, and whether real names end as the made-up ones do.

#### (16) SETTLED BY THE CORE SESSION (2026-12-28, BEFORE any real run)
Mend 1 of (15) STANDS: the corner's share by another walk's measured line is taken of all feet put down past a corner. It moves no number and makes the bar harder to pass, not easier: as first counted, the case it is there for could not have been told.
AND BECAUSE A CANDIDATE CAN BE EARNED BY FEET THAT ARE NOT NEW ((15)): whatever the word, nothing of part 1 goes to the owner as an edge won back unless the walls moved give the NEW feet alone a quarter at most as well; else it is told as BETWEEN, "seen, and its new feet not proved". Written before the runs; it can only take a CANDIDATE away.
THE RUNS: mcn (missed=ecn), mc2 (missed=ec2), mc1 (missed=ec1), one commit, one day; then the three together.

#### (17) RESULT (mcn, mc2, mc1 52403976016, together mct 52406153898; 2026-12-28; one commit, nothing tuned between; each found its run's own edges again, place for place; HARD)
| | new walk alone | second lot, five walks | first lot | the three |
|---|---|---|---|---|
| PART 1, ONE WALK MAY SPEAK | BETWEEN | NOT TOLD | NOT TOLD | **BETWEEN** |
| ft at stake / could be asked (points or a known edge there) | 99 / 26 | 35 / 7 | 52 / 9 | 186 / 42 |
| ft put down / of them NEW (no edge by 6.84, A, B) | 60 / 7 | 48 / 0 | 119 / 3 | 227 / 10 (15 asked) |
| walls moved, of all ft put down | 6% | 44% | 20% | 21% |
| off other walks' measured lines, out; high, in (50 / 80%) | 1.9 / 5.1; 3.1 / 8.2 | 1.6 / 5.1; 9.6 / 13.0 | 4.7 / 11.5; 9.0 / 14.5 | |
| PART 2, THE CORNER, ft taken; hidden thirds | 2; 0 of 24 | 0; 0 of 30 | 0; 1 of 54 | **NOT TOLD** |
SO NOTHING OF IT GOES ON. One walk by itself finds much (227 ft), nearly all of it where another way had the edge already; of the 186 ft it was made for it gives 10.
WHAT IT SAYS OF THE CAUSE:
  - WHERE AN EDGE IS KNOWN THE NAMES ARE GOOD: a walk's own looks end within 11 px at 55, 60 and 76% (made-up 43). So "the names wander too much" (6.88's own reason, from made-up yards) is NOT what loses the real ones.
  - WHERE AN EDGE IS MISSED THERE IS MOSTLY NO LINE OF NAMES AT ALL: a line of any kind stands at 51 of 99, 12 of 35 and 13 of 52 ft, though each foot has four looks whose name ends. Those ends do not lie on one line. And no depth to lean on at three in four.
  - So the missed feet are another KIND of place than the known ones, and not the same place seen worse. SPECULATION, none of it tried: a wall with a roof of another shape over it (a gable's peak, a porch, a dormer); a bough or a thing before the wall whose end is taken for the wall's; a wall held in the wrong place, or no outer wall at all; building seen past the edge.
WHICH OF THESE IS NOT TO BE HAD FROM COUNTS. Four rules in a row (6.80, 6.82, 6.85, 6.88) were written by nobody who has seen the photos of the feet they are for. NEXT, BEFORE ANY OTHER RULE: the photos of the missed feet are LOOKED AT, with the wall and the tool's lines on them, and each stretch is named for what it is. Pictures are private, so how that is done is asked of the owner first.
COST: 45 to 95 s beyond 6.85's own search, nulls and all.

#### (18) THE MISSED FEET ARE LOOKED AT: how, and what may be called what (written 2026-12-29, BEFORE any photo was seen)
THE OWNER'S YES (2026-12-28, evening, to the question put to them): one batch of about 40 of their walk photos, shrunk and encrypted, in one file on the project's public GitHub page, downloaded here and deleted right after. It covers that one batch.
HOW: `undersides carry=yes missed=<run> show=<n>` (scan/tools/eave_show.py) runs 6.88 again, draws the photos of the feet at stake that still have no edge (the plain photo beside the same with the held wall, the names, the depth and the known lines on it), and keeps them in the private bucket; no result, word or page is changed. `locked=<run>+<run>+<run>` puts the three into one file only this session's key opens. 18 + 9 + 13 photos, shared out by the feet at stake (99 / 35 / 52). Each stretch of 3 ft and more has a look at least, the long ones two from places apart; looks another building hides are taken last; that the names end well there is not asked.
WHAT A STRETCH MAY BE CALLED, one word each, by two who look apart from one another and a third where they differ: GABLE (the wall goes up into a peak or a rake); PORCH (a lower roof, a canopy, a deck's roof over or before it); BEFORE IT (a bough, plant or thing hides the edge); WRONG WALL (nothing stands where the wall is held, or it stands 2 ft or more off); NO OUTER WALL (inside another roof's cover, or held twice); LOW THING (a shed, a rail, a wall with no roof); PLAIN EAVE (an edge anyone sees, and the tool should have had it: then where the names end, and why); OUT OF PICTURE (the edge is above or beside all the looks); NOT TOLD.
WHAT FOLLOWS, said before: feet are summed by word over both lots. Only a word with 30 ft or more of the 176 gets a rule of its own designed for it. Feet that are WRONG WALL, NO OUTER WALL, LOW THING or OUT OF PICTURE were never an edge to find: they come off "at stake", which changes what the tool is said to miss and no map. The photos are chosen and not drawn by lot, so shares are of these feet and not of roof edges at large. What is written here is what each stretch is, never a place or a picture.
AFTERWARDS: the file on GitHub deleted, look-cert.pem taken off the branch, the drawn photos taken out of the bucket and the opened ones off this machine.

#### (19) WHAT THE PHOTOS SHOWED (2026-12-28, late; sh1 18, sh2 9, sh3 13 photos, locked as one file, on GitHub under a minute, deleted and seen to be gone; HARD as far as an eye on one to three photos a stretch is)
The feet: 176 at stake with no edge; 155 of them, 30 stretches of 3 ft and more, have a photo; the other 21 ft are bits of 1 and 2 ft and were not looked at. Two looked apart from one another (alike on 22 of 30), a third settled the other 8. TWO WORDS WERE ADDED TO (18)'S LIST AFTER THE FIRST PHOTOS WERE SEEN, for none of the list fitted: RUNS ON OVER IT and LINE THERE ALREADY.
| word | ft of 155 | what it is |
|---|---|---|
| RUNS ON OVER IT | 56 | the gutter or edge board is plain, and "building" goes on over it: its own roof's slope, or a higher storey or gable behind. The name ends 2 to 10 ft too high |
| PLAIN EAVE | 37 | the edge is plain, the name ends on it, and still no line: few looks or all from alike places, or the names give the top of the edge board and the lines its foot, a foot apart |
| LINE THERE ALREADY | 30 | a line of 6.84 or 6.85 lies on the true edge over these feet, and the count did not give it to the wall |
| WRONG WALL | 19 | an open door leaf, a deck's rail, a wall held 3 ft and more before the house |
| PEAK OR STEP / OUT OF PICTURE / PORCH | 7 / 3 / 3 | |
WHAT WAS WRONG IN WHAT WE BELIEVED (HARD):
  - "Another KIND of place" ((17)) IS TRUE, AND NONE OF ITS FOUR GUESSES IS THE CHIEF ONE. No stretch is lost to a bough. The looks were good, as the owner had said ("There were plenty of good looks at roof edges"); and what loses the most is what the owner had said too (2026-12-27: what is beyond an edge is "Sometimes... another roof/gable, entirely seperate building").
  - EVERY TOOL SO FAR (6.80 to 6.88) LOOKS FOR THE EDGE WHERE THE NAME ENDS OR THE DEPTH JUMPS. Over a lower eave with roof or house behind, the name does not end there at all: no number of looks and no bar mends it. In (17) those ends did not lie on one line because they lie on a farther roof, seen from here and there.
  - 30 FT WERE NEVER MISSED, and 22 more (wrong wall, out of picture) are no edge of that wall. So of 155 ft some 100 are true edges with no line, not all 155.
  - (WRONG AS FIRST WRITTEN, counted again 2026-12-29, 6.89 (9): 1.5 to 3 ft too far out is 7 of the 30 stretches, 45 of 155 ft; 1 to 4 ft is 13, 75 ft; NOT "more than half".) THE HELD WALL STANDS OFF THE SEEN ONE in many of the stretches, more often outward, by all walks' depth: often at the overhang and not at the siding. That is what the count's window (6 in behind to 3.6 ft before) trips over. Whether the walls of the MAP are so too, or only these, is NOT KNOWN: a question of its own, for a building held 2 ft too wide is a fault of the map.
WHAT FOLLOWS BY (18)'S OWN RULE (30 ft and more): the first three words. LINE THERE ALREADY is the count's fault and wants the count mended, no finder. PLAIN EAVE and RUNS ON OVER IT want the same thing looked at: THE PLAIN PICTURE'S OWN LINES over the held wall, name or no name, and WHERE THEY STAND by looks from places apart: next, 6.89.
SPECULATION, for 6.89 to try: siding, window heads and trim are lines too, but they lie IN the wall; a gutter stands 1 to 2 ft OUT from it, and the roof or gable behind stands feet farther BACK. So how far out a line stands, by looks from apart, may tell the eave from all its rivals.
AGAINST IT, from the same photos: the wall's own place is off by as much as the overhang; there are two or three lines to an edge, half a foot to a foot apart; six of the nine stretches rest on one useful photo here; and how often it would put a false edge on a bare wall no photo of missed feet can tell.

### 6.89 How far out a thing stands, measured inside ONE photo and added up over the photos, height by height up the wall (written 2026-12-29 BEFORE IT IS BUILT OR RUN on a real walk; two designed a finder by picture lines, one looked into the held walls, one attacked, one checked, this is the settled text; bench task `undersides carry=yes missed=<run> pooled=yes`, scan/tools/eave_pooled.py; no live step reads it)

WHAT IS ASKED. 6.88 (19): over 56 of the 155 missed feet the edge is plain and the name "building" runs on over it; over 37 more the name ends on it and still there is no line. Is there anything in the walks that could tell the eave there from siding, window heads and the roof behind?

IN SHORT
- NO FINDER BY PICTURE LINES IS BUILT NOW. A band can be found in a photo; that it is an EDGE cannot be told by it. What could tell is the depth beside it, and whether these feet have any is not known. That is measured first.
- THE MEASUREMENT IS A SMALL FINDER BY ITSELF. In each photo: is what stands at this height nearer than the wall under it, and does the wall stop there? Added up over the photos, asked at every height. It reads no picture, no line piece and no end of a building's name. On made-up yards it finds low level eaves where 6.84 finds none, also where the name runs on over them.
- IT CAN STOP ON ITS FIRST ROW: at how many of the missed feet the depth can say anything.
- TWO SMALL THINGS APART: the count of "a wall with an edge" ((8)), and where the held walls stand ((9)).
- Bench only, a class of its own, beside every standing line, never over or instead of one. Neither the lidar nor the twin makes, moves or drops anything.

#### (1) WHAT WAS TRIED FOR IT (scratchpad d689; the photos are the 40 of 6.88 (18))
HARD, of real photos (single photos, by eye and by colour steps; no cameras were at hand):
- THE LOWEST STRONG STEP that runs three quarters of a wall's length lands on the eave in 9 of 13 photos kept apart from its making, and too low in 3 (two windows, one row of siding). On bare walls it puts a line on 0 of 6 plain ones and 8 of 10 with a window, a trim board or a unit in them. SIDING IS NOT THE DANGER; OPENINGS AND TRIM ARE.
- Real photos hold some 196 line pieces, 28 across an upright; the yard of edges.py 50 and 8. What was proved on that yard was proved on too few lines.
- At least 7 of the 40 have an edge board close on the wall. Whatever asks "is it out from the wall?" loses those.
- On these walks there is no larger still to be had: the app asked ARCore for its smallest picture, and the kept 480 x 1067 is that one enlarged. (Set right 2026-12-29: the start page has a box for full resolution, off by default, and a capture's replay uses it; so for a NEW walk there is one.)
HARD, of sums and made-up yards:
- HOW FAR OUT A LINE STANDS BY LOOKS FROM APART, 6.88 (19)'s speculation: trusting the cameras it is 8 to 20 in off (one sd) for a low eave from 8 and 11 ft. Against a line in the wall of the SAME photo 2 to 4 in: the camera's error moves both alike (under 0.4 in is left with a camera 5 in and half a degree out). But both lines must be there and be known for what they are, in 8 photos or more, not all from one distance. As a finder, by its author's own code, it told 8 of 20 eaves, 1 to 3 of 20 with the wall held 2 ft off, 2 of 16 with 12 photos.
- "It comes into focus at its own distance" says yes to 34 of 40 eaves and to 27 of 39 trim boards that lie in the wall: no witness.
- Depth of the band and depth of the wall, each pooled over the photos and then compared, calls a board in the wall "6 in out" in 27% (4 photos); one less the other inside each photo, 6%; with 8 photos 2%.
SO WHAT IS LEFT: one photo is its own ruler, and the depth is the better thing to lay along it.
WHY THIS IS NOT 6.80, 6.82 OR 6.84 AGAIN. 6.80 and 6.82 looked for picture lines and had to trust or true each camera. 6.84 wants the step inside ONE photo within 4 cells, or the name's end within 5, and then a line of such points. Here no photo need hold the step: it needs 5 cells somewhere in the band, 8 somewhere on the wall under it, and the places are pooled.

#### (2) MADE-UP YARDS (HARD, of made-up yards only; 6.84's houses, 28 by 40 ft, one walk of 260 photos)
Made worse than 6.84's WORST in its depth: 93% of the cells missing, 4% noise in small blobs and 4% in wide ones, 60% of the trim with no depth, the names 2 cells off, the wall held 0 to 2.5 ft out of place. The rule was settled on seeds 5 to 7, then frozen; what follows is seeds 71 to 76. Feet of the two level sides:
| | ft | could be told | TOLD | of them within 9 in high; 1.5 ft off or more | 6.84 finds | high, in (50 / 80%) |
|---|---|---|---|---|---|---|
| eaves 9 ft up | 272 | 155 | 102 | 77; 0 | 0 | 5 / 10 |
| the same, "building" running on over all of it | 272 | 87 | 52 | 32; 0 | 0 | 7 / 11 |
| 130 photos | 272 | 55 | 43 | 35; 0 | 0 | 4 / 8 |
| wide noise 8% | 136 | 76 | 27 | 27; 0 | 0 | |
| 97% of the cells missing | 136 | 27 | 13 | 13; 0 | 0 | |
| the second half of the walk 9 in off and 4 in high | 272 | 162 | 115 | 92; 0 | 0 | |
| TRIM THAT NEVER HAS DEPTH | 136 | 66 | **4** | 1; 0 | 0 | |
| eaves 18 ft up | 272 | 8 | 7 | 5; 0 | 0 | |
AND WHERE THERE IS NO EDGE:
| | ft that could be told | an edge told |
|---|---|---|
| the bare face of a tall wall (glass 5 ft too deep in some) | 455 | 0 |
| a wall with a flat top, nothing hangs | 311 | 6 |
- EACH PHOTO GIVEN THE DISTANCES OF ANOTHER of the walk (the 37th on): 0 ft beside the 102, 0 beside the 52 with the name running on, 8 beside the 7 of the eaves 18 ft up; the 101st on: 6 beside the 102.
- "Could be told" was here: 4 of the heights within 1.5 ft of the true edge. On real feet the true edge is not known, so (3) asks it otherwise.
- The height is told low, 4 to 7 in in the middle: the band's middle and not its top. Not corrected.
- WALLS MOVED 6 FT ARE NO NULL HERE: moved out 19, moved in 53 of the 102 ft are still told, and rightly: the ruler lies in the photo, not in the held wall. Printed, in no rule.
- SLOPES WERE ASKED (3 to 12 in 12, seeds 5 and 6) AND LEFT OUT: not one rake was told within 9 in of its place, in 32 askings, and false edges on flat tops came three times as often (21 against 7 of 48). Why was not looked into. So a rake is not found by this.
- SPECULATION: that real depth errs like this. A trim that gives no depth at all ends it (last row but one). The 40 photos, drawn, showed 8 cells or more on the edge's band in 25 of 34, but chosen photos and counted by colour.

#### (3) THE STEPS. No number is a word of the run; none moves after the first real run
1. WHERE. Every foot of building wall the walks hold (eave_carry.py walls_asked, W, as 6.88). Each foot has its own asking: 3 ft of wall to either side of it, level.
2. PHOTOS. Those with the phone's raw depth in its picture's own frame (6.84 step 1: sure 0.3 or more, within 26 ft; the smoothed depth is not asked), 2 to 45 ft before the wall, seen no flatter along it than some 9 degrees, turned upright. Laid walks only, on the common zero. In the new walk's run (`stands=`) only its own photos make a word; the rest are printed.
3. CELLS. Each cell is put on the held wall's plane, which gives its height for the asking. How far out it lies is taken from its own distance. A cell the yard labeller named WINDOW says nothing (the tools fold window into building; here it is read apart, and a walk whose names have no window is said to have none). A cell named anything but building, or nothing, is no wall and no band.
4. AT EVERY HEIGHT h from 5.5 to 22 ft in steps of 3 in, each photo by itself:
   - THE WALL: the middle of 8 cells or more from 4 to 1.5 ft under h. Fewer: the photo is silent. (From 1.5 ft: under a gutter a foot and a third out, the soffit fills the first foot or so.)
   - OUT: the middle of 5 cells or more from 1 ft under h to 3 in over it, less the wall's.
   - OVER, from 6 in to 3 ft above h: ENDS when over half of 8 or more named cells are sky, plant or tree. Else by depth, 5 cells or more: GOES ON when half of them lie within 9 in of the wall as this photo has it; ENDS when half lie 1 ft or more behind the band (behind the wall, where the photo has no band). (1 ft, not 2.5: a flat look over a low eave meets its own roof 1.5 to 3 ft behind the edge.) Else silent.
5. A HEIGHT SAYS "EDGE" when both have 4 photos not all from within 3 ft, the middle of OUT is 6 in to 3.6 ft, three in four of its photos have 3 in or more, and ENDS is said by at least half. Two heights in a row at least.
6. If more than one stretch of heights says so, the one with the most photos for less against; the others are told beside it.
7. THE PLACE: out, the middle of OUT; height, by the band's own cells (each photo's 80th in a hundred, then the middle), not by the held plane.
8. A FOOT IS TOLD when it and its neighbours make 3 ft in a row, each within 9 in of the next.
9. WORDS, nothing dropped by them: "a part set back" (the wall under the band lies 1.5 ft or more behind the same photos' wall at 2 to 6.5 ft up); "by names of sky and plant alone" (no depth over it).
WHERE THE NUMBERS COME FROM: 4 photos, 3 ft, 26 ft, 3 ft in a row, 3.6 ft: 6.84 and eaves.py. 6 in out: the attack's sum of a wall 14 in thick (6.71). 5 and 8 cells: a sum, 6 ft of wall from 15 to 25 ft at 7% of the cells. Three in four: seeds 5 and 6, where it took half the false edges off flat tops. The rest set here.
CLASS: "BY POOLED DEPTH". Weaker than measured, carried and two walks' names; in no other's count.
COULD BE TOLD (counted before anything is told): 4 heights in a row, between 1 ft under the wall's held top and 5 ft over it, at which step 5 has its 4 photos for both words.

#### (4) BEFORE THE RUN: THE EYE'S HEIGHTS
The 40 photos carry the held wall's rungs, 5 ft apart. For each stretch called RUNS ON OVER IT or PLAIN EAVE the plain edge is read off the rungs, to half a foot, with whether it is level or rises; the table is fixed BEFORE the run's log is opened. Numbers by stretch only, kept off the repository; the photos go when that is done, as (18) has it. The run says at what rung its own line stands in that same photo. This is the one truth at the missed feet that shares nothing with the tool but the camera.

#### (5) THE RULE. A word for each run (new walk; second lot, five walks; first lot), then one for the three
Read from the top; a STOP in the first row ends the reading.
| | GO | STOP |
|---|---|---|
| 1. feet at stake (186) that COULD BE TOLD | 40 | under 25 |
| 2. new ft told, no edge by 6.84, A or B, each once | 15, with 5 on two runs | under 6 |
| 3. BARE FACE: heights only to 3.5 ft under the lowest known edge over that foot; ft told, of those that could be | 1 in 20 at most | over 1 in 10 |
| 4. distances of another photo (the 37th on in the walk), of what is told | 1 in 10 at most | a third |
| 5. known LEVEL edges (under 2 in 12; 6.84, A and B) that could be told, told | a third | under 15% |
| 6. there, off the ones no depth of these photos made (A's carried, B's, another walk's 6.84), high, in, 50 / 80% | 9 / 15 | middle over 15 |
| 7. new ft on stretches with a height by eye, level ones: within 1 ft of it | two in three | under one in three |
On one run rows 1 and 2 ask 10 and 5 (STOP: under 5 and under 2); the others the same.
NOT TOLD: row 3 under 40 ft that could be told; row 5 under 30; row 6 under 20 ft or 3 walls; row 7 under 10 ft. Rows 3 and 7 must be told for a GO. Anything else is BETWEEN and goes nowhere.
No STOP is acted on before all three are read. One commit, one day, nothing tuned between.
WHERE THE BARS COME FROM: 40 and 25 the attack's; 15 and 6 are 6.88's; the rest under what (2) gave (row 5: 60 to 78%; row 3: 0 of 455; row 4: 0 to 6% but on the high eaves; row 6: 5 to 7 and 8 to 12 in off the TRUE edge, and names err besides).
WHAT ROW 5 AND 6 DO NOT PROVE: 6.84's own lines come from the same depth. They are printed apart and stand in no share of row 6 for their own walk.

#### (6) WHAT FOLLOWS
- ROW 1 STOPS IT: the walks do not hold the depth to say what a line over these walls is. Then no finder by picture lines is built either, for nothing could judge it; what could still be had is a height with no word on what it is. And the next walk is asked for differently: at each wall walk IN from some 25 ft to 8 with the edge kept in the picture. More looks along the wall add little.
- ROW 1 GOES, ROW 2 OR 5 STOPS: the depth is there but not on the trim ((2)'s row of 4 ft). Then the picture may give the height and step 4's OVER the word that the wall ends: a text of its own, no part of this one.
- ROW 3 OR 4 STOPS: it is closed. No bar is moved to save it.
- GO: the feet are drawn on the walk's photos in a stroke of their own (edges.html) and the owner sees them. Asked once more by the same commit's rule of the next walk nobody has looked at. Only after that may they go into 6.87's file as a class of their own behind a switch that is off. These lots have been looked at: GO here says "worth asking of a new walk", no more.

#### (7) PRINTED, THE BUILD, THE COST
PRINTED: by lot: feet asked, could be told, told; why silent (no photo with depth; under 4 photos with a wall; with a band; with something over); photos and share of cells at the edge's band, at feet at stake against known feet; told feet by out, by height, by photos; the second stretch of heights; the set-back word; rows 1 to 7; the feet at stake by stretch in eave_show.py's own numbers, to be laid beside (19)'s words here (a foot told on a WRONG WALL is told so); how much another walk by itself tells of the same feet; all six walks together in the new walk's run; the lidar's edge beside, in no rule. PRIVATE: eave-pooled-<run>.json. Public log: counts, feet, inches.
BUILD: a new file, some 250 lines, hanging on eave_missed.py's ear for the feet as eave_show.py does; eave_edges.py, eave_carry.py and eave_missed.py not changed by a letter; without the new word the same log and file. To port: d689/settle/v2.py (gather, _voices), sc.py (pick), fin3.py (three in a row, the nulls).
SELF-TEST FIRST: (2) again on seeds 71 and 72: eaves 9 ft up, 40 ft told or more and none 1.5 ft off; names running on, 25 or more; the flat top 6 at most; the tall wall's bare face 0; distances of another photo 1 in 10 at most of the two yards together; no depth, or windows alone: nothing; the lidar left out: the same.
THE RUNS: pcn, pc2, pc1: missed=ecn, ec2, ec1 with each one's own words. Each some 5 minutes for the search it stands on (244 to 324 s) and 1 to 3 for this with its nulls (made-up: 5 s for 68 ft and 260 photos on one core, plain code). Free runner, under 20 minutes, no Modal.
PER NEW WALK, if it ever goes live: under a minute of one core, no card, no model, no picture read; far under a cent beside the owner's 10. Light enough for the phone, which holds the same depth (a guess, not timed there).
Were the lidar ten years old and wrong here, this would throw away nothing (a line for docs/LIDAR-GATES.md).

#### (8) APART: THE COUNT OF "A WALL WITH AN EDGE" (no finder; may be built and run at once)
Today a foot of held wall has an edge when a line passes within 9 in along it and from 6 in behind it to 3.6 ft before it. Facing and height are not asked.
STEP 1, PRINTED: for the 30 ft of LINE THERE ALREADY, each line against the held wall: in or out, along, facing, height. If under 20 of the 30 fail by lying more than 6 in BEHIND the held line, the held wall is not why, and step 2 is not built.
STEP 2, a third answer beside "edge" and "missed": A LINE BY IT, THE WALL'S PLACE NOT KNOWN: a line that faces within 20 degrees of the wall, within 9 in along, 6 in to 4 ft behind the held line, no lower than 1 ft under the wall's held top. It is no edge and no missed foot; it comes off "at stake" and is told apart. The window of "edge" is not widened (made-up: at 4 ft behind it would give a wall 80% of the eaves of a part set back 3 ft).
And of the 201 ft that have an edge today: how many of those lines do not face the wall (20 degrees) or lie under its held top by over a foot. Told with the reason; whoever fails so was never that wall's edge.
IT PASSES IF of the 30 ft 24 or more come out "a line by it", of the 93 ft of RUNS ON OVER IT and PLAIN EAVE 10 at most, and the same lines moved 6 ft out or in give 1 in 10 at most. If not, the count stays and the 30 ft are said beside it. It gives no new edge. It is judged on the feet it was made from: no proof for the next walk.
Row 1's 186 ft are counted without it, so that 6.89 and 6.88 are held against the same feet.

#### (9) APART: WHERE THE HELD WALLS STAND
6.88 (19) CORRECTED (HARD, counted again from the same file): of the 30 stretches (155 ft) the held wall stands 1 to 4 ft before the seen one at 13 (75 ft), 1.5 to 3 ft at 7 (45 ft), NOT "more than half"; within 9 in at 9 (43 ft), 9 in or more BEHIND it at 6 (31 ft), over 4 ft before at 2 (6 ft). A spread both ways that leans outward, on feet chosen for failing, by a measure that takes in what stands over and behind.
WHAT IS KNOWN (HARD): the second lot's map was drawn about a foot too wide in the middle (6.33), mostly by the lidar's shapes and what was filled between; the walks' own cells end some half a foot out. A held line runs through the middle of the outermost solid squares. The live roof edges are NOT moved by it: a held wall gives them a note and no place.
STEP 1, NO PHOTO: the second lot's held lines against the twin's clean walls (clean=c2; the 20 faces), middle and 20 / 80%, out +; apart for lines held by ARCore's planes, by the map's squares, by both. A line is held against a face within 20 degrees and 4 ft.
| word, on 60 ft and 6 faces | |
|---|---|
| TOO FAR OUT | 9 in or more in the middle |
| NO FAULT | under 6 in |
| BETWEEN | else; NOT TOLD under 60 ft or 6 faces |
Held lines moved 1 ft out must change it by a foot within 2 in, or it is VOID.
IF TOO FAR OUT, and the planes stand under 6 in off on 20 ft or more: on the bench a plane gives the place where a plane and a longer row of squares stand side by side (today the longer is kept). Asked again on the same faces. The map is not touched: drawing walls thinner was tried and cost true wall (6.33).
STEP 2, free with 6.89's run: the middle of the wall's cells off the held line, foot by foot, by lot. Printed, no word: it cannot tell a wall held wrong from an overhang, nor a deck's rail from siding. The first lot has no twin: NOT KNOWN there.

#### (10) WHAT 6.89 CANNOT TELL, AND WHAT WOULD MAKE IT FAIL
In the order feared:
1. NO DEPTH AT THESE FEET. The photos that show them best hold depth on 0 to 42% of their cells, 7% in the middle; 5 of 40 none at all. Row 1 says it.
2. THE TRIM GIVES NO DEPTH: white boards, thin gutters. Rows 2 and 5.
3. A THING THAT STANDS OUT AND ENDS and is no eave: a porch's rim, an awning, a unit in a window under glass that reads too deep. Told as an edge, rightly out, wrongly named. Windows are silent only where the labeller named them.
4. A wall whose depth leans or bulges by 6 in within 3 ft of height, the same way in all photos: false edges on bare faces. Row 3 is there for it.
BY ITS NATURE IT DOES NOT FIND: an edge under 6 in out from its wall; a rake; an edge past 26 ft or that the photos hold no 5 cells of. SILENT IS NEVER "NO EDGE".
The place is some 5 to 12 in off high (made-up), and no better than the depth out: not a tape measure.
NOT KNOWN: how many of the 93 ft are level; how real depth errs across an eave; walks laid 2 ft off one another.
ODDS, a guess: one in three that rows 1 and 2 both pass.

#### (11) HOW THE TEXT IS READ WHERE IT LEAVES ROOM (written 2026-12-29 after the build and its check, BEFORE any real walk was read; no number moved)
THE BUILD: scan/tools/eave_pooled.py (with eave_pooled_yard.py), eave_count.py (with eave_count_yard.py), held_twin.py. (7)'s self-test met: eaves 57 ft told, none 1.5 ft off; names running on 38; flat top 0; the tall wall's bare face 0; another photo's distances 0. The check had found one fault that would have given a false STOP (a walk asked by name with no raw depth; now VOID) and one that bent row 3; both mended before any run.
THE EYE'S HEIGHTS ((4)) ARE FIXED: two read the 30 stretches apart, within 1 ft of one another at 27; a third settled three. 10 good, 12 fair, 8 poor, one of these "none". The photos are deleted. Row 7 counts every level stretch with a height, as (5) has it; without the poor ones it is told beside, in no rule.
6.89 PROPER:
  - A cell with depth and no name counts as building, as in the draft that gave (2). A photo with no names at all is not asked; how many there are is printed.
  - Row 3 is ft told AMONG the ft that could be told, as row 5 is. Ft told besides are printed.
  - Row 2 counts the feet of LINE THERE ALREADY as new, for row 1's 186 ft do; how many they are is printed in the row.
  - Row 5: a level foot told at ANY height counts; how many lie within 1.5 ft is printed. Read them together.
  - Row 6 takes of each source the edge nearest to the height told. Where a foot had a choice is printed.
(8):
  - "A line" is one the count of that run listens to: in the new walk's run not another walk's, and not one told once already. What all lines would give is printed beside, in no rule. A foot by which only an uncounted line runs is not among the gate's 20 of 30.
  - "1 in 10 at most" is asked of out and of in, each by itself, of the feet with a line by it.
(9) STEP 1:
  - "Held lines" are all that the walks hold, rails and fences too, so a rail before a wall reads as a wall held out. Said beside the word.
  - The word goes by the sign: a wall held too far IN is NO FAULT by the text, and that it is held in is said.
  - The twin's faces the tool counts are to be laid beside 6.16's 214 ft of 20 faces before the word is read.
  - Its word is of the map with all six walks (made=nv1 graph=ln1), the one nearest to what is live; the five walks' (made=v12 graph=g9a) is told beside it.

#### (12) THE RESULT (2026-12-29; S12 undersides pcn 52465761218, pc2, pc1, pc3; ccn, cc2, cc1, cc3; edges ht6, ht5; all by commit 0c8e85c7, nothing tuned between)
**THE WORD OF 6.89: BETWEEN. IT GOES NOWHERE.** Six rows of the three together GO, the seventh is BETWEEN, and (5) lets nothing between go on. No bar was moved. Each kept run came out again place for place.
| row | new walk | second lot, five | first lot | together |
|---|---|---|---|---|
| 1. at stake that could be told | 31 of 99 | 14 of 35 | 26 of 52 | 71 of 186 GO |
| 2. new ft told (with a known line close by) | 16 (3) | 5 (2) | 14 (2) | 35 (7) GO |
| 3. bare face told, of those that could be | 0 of 52 | 0 of 12 | 0 of 44 | 0 of 108 GO |
| 4. another photo's distances | 3 of 28 | 0 of 31 | 4 of 37 | 7 of 96 GO |
| 5. known level edges told | 12 of 30 | 12 of 18 | 16 of 29 | 40 of 77 GO |
| 6. off edges no depth of these photos made, high, in | 3 / 6 | 4 / 5 | 10 / 13 | 5 / 11 GO |
| 7. new ft within 1 ft of the height by eye | 0 of 11 STOP | 5 of 5 | 6 of 7 | 11 of 23 BETWEEN |
HARD:
  - THE DEPTH IS THERE AT MORE OF THESE FEET THAN WAS FEARED (71 of 186), and it does not make edges up: none on 108 ft of bare face.
  - IT IS NO CURE FOR "BUILDING" RUNNING ON OVER THE EDGE: of the 56 ft so named (19) it told 16, and only 8 of these within 1 ft of the eye's height.
  - ROW 7, WHERE IT FAILED: a1 3 ft (1.1 ft low), a2 1 ft (1.8 low), a10 4 ft (1.2 to 1.5 low), a5 3 ft: there it told an edge 24 ft up, the higher gable's and not the low roof's, 8 ft off. So one stretch is another roof's edge and three are a foot and a bit low. Without the stretches the eye called poor: 8 of 20.
  - THE FIRST LOT'S NULL gives 4 ft beside the 14 new ones: weaker there than the row for the three says.
  - What stops it at stake: too few photos with a wall under the edge (51 ft) and with a band (28), and 9 ft with no photo with depth.
NOT KNOWN: which is right at a1, a2, a10, the eye on the rungs or the depth. The rungs stand on a wall held 0 to 1.7 ft off, the band's middle is told and not its top ((2): 4 to 7 in low by itself), and known edges say 3 to 6 in on the same walk. The photos are gone; it is not looked into further.
WHAT BECOMES OF IT: the tool stays, unchanged. It MAY be asked, by the same commit's numbers, of the next walk nobody has looked at, for it costs nothing; its word then is that walk's alone, and a GO there would still be shown to the owner first.

**THE COUNT ((8)): DOES NOT PASS** (19 of the 30 ft, 24 asked; 0 of the 93 others; moved lines 0). The count stays. What STEP 1 told is the better half (HARD): ALL 30 FT of LINE THERE ALREADY fail for one reason, the held wall stands BEFORE the line; 24 of them within 4 ft. And of the 201 ft that have an edge today 18 have it from a line that does not face that wall and 7 from one over a foot under its top.

**THE HELD WALLS ((9)): TOO FAR OUT on the second lot**, six walks: +11.4 in in the middle (+2.7 / +14.6; 65 ft, 11 faces; each face once +6.6). The check moved by 11.9 in; the twin's faces are 6.16's 214 ft of 20. Five walks: +7.8 in, BETWEEN.
  - By what holds them: the map's squares +11.6 in (42 ft), both +14.1 (14 ft), ARCore's planes alone +2.3 (9 ft, 2 faces: too few to say a thing by).
  - BY THE WALKS' OWN DEPTH, no twin in it: the wall's cells lie behind the held line by 7 in in the middle on the second lot and 11 on the first; at the feet at stake 16 to 17.
  - So two measures that share nothing say the same of the second lot, and the second says it of the first, where there is no twin.
AGAINST: only 65 of 288 ft of held line have a twin's wall by them; rails and fences are in it; glass reads too deep.
WHAT FOLLOWS: 6.33 knew the drawing ends a foot out, by the lidar's shapes and what is filled between, and tried to thin ALL walls: that cost true wall. Not tried: the wall set where the walks' own depth has seen its FACE, wall by wall, and left alone where they have not. That is asked next (6.90). It would mend the map itself, and with it the ground under 30 ft of edges that are found and not counted.

### 6.90 Where a held wall comes from, and whether the walks' own depth knows its face better: A PRINT, NO MEND (written 2026-12-29 BEFORE IT IS BUILT OR RUN on a real walk; one traced the code, one listed what can see a face, two designed a mend, one attacked both, this is the settled text; a new bench tool, scan/tools/walls_why.py; no live step reads it, no map is changed)

WHAT IS ASKED. 6.89 (12): the second lot's held walls stand too far out, and the walks' own depth lies behind them. Could a wall be set where that depth has seen its FACE, wall by wall, and be left alone where it has not? And would the map's solid be the better for it?

IN SHORT
- NO MEND IS BUILT NOW. Two were drawn up, and both do well on made-up yards. But the yards do not have the real fault: in them most of the false solid is the walks' own smear, on the real lot most of it is not, and nobody has printed what it is.
- FIRST A PRINT, free, on maps we have: (A) by which way each false foot of solid came to stand there; (B) the depth's own face against the twin's, foot by foot. No tool prints either today.
- IT CAN STOP ON ITS FIRST ROW: how much of the false solid lies at feet where the depth tells a face at all.
- WHAT A FACE HAS TO BEAT is not the held line as it stands but the same line moved in by ONE NUMBER FOR ALL WALLS. That alone takes the second lot's faces from 8 in off to 5, and it was tried on the map in 6.33 and cost true wall.

#### (1) WHAT THE TRACING FOUND
HARD, read in the code (scan/tools/surfaces.py unless said; line numbers of commit d017f90c):
- A square is solid when it has ENOUGH cells, not when it is the middle of them. Smear on the house's side vanishes in the house; smear on the yard's side stays.
- The held line is drawn through the OUTERMOST solid squares whose tops were seen (eaves.py 174-212), so any scatter makes it stand out.
- TWO WAYS KEEP THE OUTER EDGE. The lidar's shape is drawn again to the line its walls make (3304); then the walks' own dense squares are put back wherever they stand (3441 on). 6.33's two trials touched one way each: `wallin` the first, `thinwall` the second. No trial of both at once is on record.
- ONE-SIDED: an edge square that two walks put over a foot OUT keeps its own place (`keep_own`, 3240 on); one they put far IN takes its face's middle. How much that adds is not known.
- "WALLS 2 FT IN where no wall was seen" draws 1 ft in, on a wall square to the grid: distances fall on half feet and the test is "or equal". NOT TO BE MENDED: the other rounding is the same as `wallin` 0.5, which 6.33 has at 4 points of true inside lost. Only the comment (1577) and the log's words (3579) are to be put right.
- THE "ADDITIONS" (82 edge squares of the second lot that two walks put past the 1 ft cap) ARE MOSTLY A FALSE TRAIL: 1.5 ft out and the cap of 1 ft draw the very same squares on such a wall, and nearly all are 1.5 to 1.7.
HARD, of the numbers in hand:
- THE HELD LINES, SAID MORE CAREFULLY. 65 ft are 11 faces, and three of them hold 30 ft. With the faces drawn again by chance the six walks' middle stays 9 in or more in 62 of 100 draws, the five walks' in 3. "They lean out, by some 5 to 7 in" is safe to say. "11 in too far out" is not.
- Each face once, the held lines are off by 8 in on the average (six walks 8.2, five 7.6). Moved in by their own middle, all alike: 4.8 and 5.1.
- THE DEPTH DOES NOT SAY "TOO FAR OUT" EVERYWHERE. By all six walks' photos it lies 9 in or more behind the held line at 63 of 214 ft, and 9 in or more BEFORE it at 52.
- 6.33 has the walks' own walls, drawn alone, at 0.26 ft of false solid a foot of wall, and the map at 0.87. What makes the rest is not known. The filling is the least likely (6.62: 545 built, 0 empty), so the lidar shape's line is the first suspect (SPECULATION).
NOT THE CAUSE, by what is on record: a lean of the depth (6.16: -0.06 ft); an eave over a low thing (6.62: 0%).

#### (2) THE TWO MENDS, AND WHY NEITHER IS BUILT (scratchpad d690)
- A, THE FACE BY POOLED DEPTH: foot by foot the middle of the raw depth's cells, over photos, spells and walks; a square that lies wholly outside it is let go. Made-up yards: false solid 0.83 -> 0.58 sq ft a foot; the face -1 / +1 / +4 in off (20 / 50 / 80%).
- B, THE MIDDLE OF ITS OWN CELLS: one of the walks' own squares wholly before that middle is smear. Made-up: held lines +11 to +13 in -> +5 to +7.
WHAT BROKE THEM (HARD, of made-up yards beside 6.33):
| | false solid, map | the walks' own walls alone | wall found by these alone |
|---|---|---|---|
| THE REAL LOT | 0.87 | 0.26 | 65% |
| A's yard, as it was judged | 0.81 | 0.67 | 100% |
| the same, a quarter of its photos | 0.82 | 0.60 | 94% |
| the same, a tenth | 0.53 | 0.21 | 49% |
- So A's 0.83 beside the real 0.87 is no support: the same number by another fault. With a quarter of the photos A gives 0.82 -> 0.67, told at 35 of 96 ft; with a tenth 0.53 -> 0.53, told at 5 of 78. The real lot looks like something between.
- WHERE ALL WALLS ARE EQUALLY WIDE one shift for all does nearly as well as A (0.66 beside 0.58). Only uneven walls can show that a wall's own word is worth having. The real ones are uneven (-5 to +18 in).
- An error all looks share passes through A whole: depth 10 in too deep, and 13 or 14 of the 19 squares it takes touch true wall. Glass reads deep and is named in no photo.
- B cuts only the walks' own squares; where the lidar's shape has the square too, it stays and still holds the line. Behind deep-reading glass it draws 19% of the feet a foot too far in.
WHAT IS KEPT: of A its way of telling a face, with "silent, and why"; its test inside ONE photo for a thing that stands before the wall; never moving a wall out. Of B the question of the ways, and that a RIGHT drawing's held line reads some 2 in out by itself (made-up; 0 to 4 by how the wall lies to the squares), to be printed beside held_twin.py's word.

#### (3) THE PRINT, STEP BY STEP. No number is a word of the run; none moves after the first real run
1. THE FEET: 6.16's own, 214 ft of 20 faces, 3 ft tall or more (tune_shapes.py Walls), fold 3 left out as there. For each the false solid past the wall in air the twin saw empty, and how far out the drawing ends, less where a right drawing on the same squares would.
2. (A) THE WAYS. Each false square foot is given to one: the walks' own cells alone; the lidar's shape alone; both; an ARCore plane; filled; anything else. "The shape alone" is told twice: with wall cells of the walks within 4 ft along it, and with none. Told in sq ft, as a share, and how much lies past the lidar's roof. For it tune_tops.py's dump (study word `tops`, bench only) hands out which of these had the square. surfaces.py makes the same map to the letter.
3. (B) THE DEPTH'S FACE at each of these feet, by A's rule as it stood:
   - raw depth only, sure 0.3 or more, no smoothed fill; cells named building or unnamed, 1 to 6.5 ft up, 1.5 ft to either side along;
   - photos within 13 ft where these give 4 photos and 3 spells, else to 16.4 ft; met at under 60 degrees;
   - a photo's word is the middle of 8 cells or more; a spell's (10 s of one walk) the middle of its photos; a walk's the middle of its spells; the face the middle of the walks' words, each counted once to three times by its spells;
   - at least 4 photos and 3 spells; doubt (1.25 x the spells' spread / root of their number) 6 in at most;
   - A THING BEFORE THE WALL: each photo's own middle taken off its cells. Over 12% of them 10 in or more nearer, in any of three heights (1 to 2.5, to 4.5, to 6.5 ft): silent;
   - told in runs of 3 ft or more with no step over 6 in between two feet; a run 9 in or more deeper than the runs on both its sides is silent (a door, glass).
4. A foot not told says why. A face over 2.5 ft behind the drawing's end, or 9 in or more before it, is counted apart and stands in no row; the rows are printed beside with them in.
5. THE LOT'S OWN SHIFT. One sideways shift of the whole map would look like walls out on one side and in on the other. It is fitted over the faces as tune_shapes.py has it (shift_or_bulge) and taken out. Rows 3 and 4 are read as the map lies AND with it out: the worse word counts.
6. THE TWIN SAYS WHERE TO ASK AND JUDGES. It gives no number of the face; the check in (4) is there for that.
WHERE THE NUMBERS COME FROM: 4 photos, 8 cells, 0.3: 6.84 and 6.89. 13 ft: 6.14 (walls right 41% at 6 to 13 ft, 26% past). Raw and near: 6.71. 10 s: asked.py. 60 degrees: 6.14. 3 ft in a row: eaves.py. 12%, 10 in, 2.5 ft, 9 in, 1.25, 6 in: the made-up yards, where 4 and 9 in of doubt gave the same.

#### (4) THE RULE
Read on the second lot's map with all six walks, the one nearest to live; the five walks' is asked the same. GO needs every row GO on the six and no row STOP on the five. A STOP on the six in any row closes it. Anything else is BETWEEN and goes nowhere.
| | GO | STOP |
|---|---|---|
| 1. THE CEILING: of all the false solid, the share at feet where a face is told | 25% | under 15% |
| 2. feet told; faces; the largest face's share of the feet | 60; 6; a third at most | under 30 ft |
| 3. the face off the twin's, feet: middle; 80% within | 4 in; 9 in | over 6; over 12 |
| 4. AGAINST ONE NUMBER FOR ALL, each face once: mean distance off the twin; faces where it is nearer | three quarters of the one number's at most; 3 in 5 | no smaller |
| 5. each walk left out in turn, both lots: the left-out walk's own word lies nearer to the others' face than to the one number's line | 3 ft in 5, of 40 ft or more on each lot | under half |
- ROW 4's ONE NUMBER: every wall's drawing end moved in by the middle of the OTHER told walls'. The same is done with the held lines where 6 faces have both, and the better of the two is the one to beat (the drawing ends on whole squares, which is a handicap).
- ROW 5 is asked on the first lot at its held lines: it has no twin. Under 40 ft on a lot: NOT TOLD, and then no GO.
- NULL: each wall given another wall's word (how far its depth lies off its own drawing), 200 deals. The own word's mean distance must be under that of 19 in 20, or row 4 is no GO.
- CHECK: the depth asked again from lines moved 1 ft out gives the same faces within 2 in in the middle, or the run is VOID. (A) must add up to the map's false solid within 1%, or VOID.
- All runs by one commit, nothing tuned between; all are read before any STOP is acted on. No bar is moved to save it.
WHERE THE BARS COME FROM. Row 1: on made-up yards A took a little over half of what a true face at the same feet would (0.25 of 0.44 ft); a quarter of 0.87 is then some 0.12 ft a foot gained, 15% some 0.07, next to `thinwall`'s 0.05, which was not worth a switch. Row 2: 6.89 (9)'s 60 ft and 6 faces; the third is the attack's. Row 3: what A gave with walks 9 in apart, and a little. Row 4: by the 11 and 8 real faces, 8 at a time, a word that is right to 3 in a face passes 90 to 98 times in 100, to 4 in 75 to 86, to 6 in 40 to 44; another wall's word 4 to 13. Row 5: mine.

#### (5) WHAT FOLLOWS
- ROW 1 OR 2 STOPS: the walks do not look at these walls well enough to mend them. (A) then says what made the false solid. If it is the lidar's shape with no wall cells near, no tuning helps, and the next walk is asked for it: pass each wall at 6 to 12 ft, twice, some minutes apart.
- ROW 3 STOPS: the depth's own middle is off. The walls stay as they are.
- ROW 4 OR 5 STOPS: a wall's own word is no better than one shift for all. 6.33 has refused that. Closed.
- GO: a mend is written up as a section of its own, on the bench, by the words of (6). A GO here is worth no more than that: these 20 faces have been asked by 6.16, 6.17, 6.33 and 6.89 before.

#### (6) IF IT GOES: THE MEND'S PASS WORDS, FIXED NOW so that they cannot be bent later
WHAT IT IS: one study word of surfaces.py, off, with a way back by TUNE_OLD. After the filling, a solid square lying WHOLLY outside a told face by more than its doubt (1 in at least) becomes "no claim", whether the walks or the lidar's shape put it there. A square the face runs through stays, and is made solid if it is not. Nothing is moved out. Feet not told: untouched. No line is fitted, no angle asked.
WHAT IT MUST HAVE, from the attack: the rule that names built points by the solid squares (built-on-map-apply) reads the squares BEFORE the cut, or the wall's points turn plant; structures.json and surfaces-map.json say the same; a square that stands out only above 6.5 ft (a bay, a chimney, an upper floor) is not cut by a face read under it; a walk that by itself saw it well there (3 spells, half of them stopping on it) keeps it; under a roof seen from below nothing goes; `roof-by-look` must not put the squares back unseen.
| on the second lot, the same feet before and after | wanted |
|---|---|
| false solid at told feet | down by 0.15 ft a foot and by a quarter |
| wall found; inside solid, over all 214 ft | each down by 1 point at most (94%, 89%) |
| changed cells the twin can judge (tune-score) | 3 right to 1 wrong, on 20 or more |
| squares let go that stand in a thing the twin has | 1 in 20 at most |
| the same with another wall's faces; with one number for all | each does worse on the first line or loses more wall |
| the word run on its own result | takes under a tenth as much |
On the first lot: each walk left out in turn, its own photos see past 3 in 4 of the squares the others let go. Then the next walk nobody has looked at, by the same commit, shown to the owner before it is live. "Wall found" is blind to a move under a foot, so "inside" is the guard.

#### (7) THE BUILD, THE RUNS, THE COST
BUILD: walls_why.py, on tune_shapes.py's walls and eave_count.py's way of reading the depth; some five more layers in tune_tops.py's dump. surfaces.py changed in two comments' words and nothing else. To port: d690/faceA/face.py (`told`), not its `mend`.
SELF-TEST FIRST: the yard of d690/faceA with walls of UNEVEN fault (half right, half a foot out): GO; all walls equally out: row 4 not GO; a tenth of the photos: row 1 or 2 not GO; depth 10 in too deep: row 3 STOP; another wall's word: not GO; a shrub and a unit before the wall: silent there.
THE RUNS, all free (GitHub): two makes of the second lot with `tops` beside their own words (nv1's, v12's), each to come out square for square as the one kept; a score run for the evidence by the six walks' own tie (tln), since s19 is by tg9a's; then the print on the second lot's six (nv1, ln1, c2, tln), its five (v12, g9a, c2, tg9a, s19) and the first lot (u11, ly5: row 5 alone). No Modal.
PRINTED: (A) by way; rows 1 to 5; why feet are silent; the face by range, by photos, by walks; what stands where the depth lies BEFORE the drawing; the lot's shift; held lines beside, as 6.89 (12) has them; the lidar's edge beside, in no rule. Public log: counts, feet, inches. The faces themselves are private.
PER NEW WALK, if a mend ever goes live: sums on cells the update has in memory; no card, no model, no picture read. Under a minute of one core (a guess, not timed), far under a cent beside the owner's 10. The phone could do it.
Were the lidar ten years old and wrong here, the print would throw away nothing: it moves and drops nothing (a line for docs/LIDAR-GATES.md). Of a mend: "a face over 2.5 ft behind the drawing is not believed" can let an old outline silence good depth; it drops nothing, and is to be written there too.

#### (8) WHAT THE OTHER MAPS WOULD NOTICE, even of a mend that passes: LITTLE
- SHADE MAP: only what stands past the lidar's roof; under a roof's cell nothing changes at or below the lid (fuse.js). Some 20 to 50 sq ft a lot (a guess from made-up yards) of over 8,000 solid. Taking ALL the walks' walls away moves the lawn's light a point at most, and 5 points or more at 5 to 24% of the spots within 20 ft of a house (6.60). And a freed cell shows again whatever plant lies in it: to be counted before any light is quoted.
- WATER MAP: its roofs are its own reading, and of the walks it takes the ground; only its shade part follows.
- ROOF EDGES: no live edge takes its place from a held wall, none moves and none is new. About half of the 30 ft of LINE THERE ALREADY could come into the count (SPECULATION).

#### (9) WHAT IT CANNOT TELL
- The FIRST LOT's walls: no twin. Row 5 says the walks agree, not that they are right; an error all looks share passes it.
- Walls the twin does not have, and whatever is over 6.5 ft up.
- WHY the lidar's line stands where it does at a foot (set by walls, carried on from a neighbour, or the default): (A) tells only whether wall cells are near.
- How much of a wall at the lidar's edge is a real overhang; glass, which no photo names; a wall bowed out in all looks alike (6.16: 5.7 in, ends against middle).
WHAT WOULD MAKE IT FAIL, in the order feared: too few feet told; the false solid lies where nobody looked; one shift for all does as well; the depth bows.
ODDS, a guess: one in four that the print goes; then one in three for a mend on both lots. So about one in twelve that the map changes. It is worth its run because it is free and closes the question either way; it goes behind roof edges, the matching of walks with few marks, and trunks, which the owner would see.

#### (10) HOW THE TEXT IS READ WHERE IT LEAVES ROOM (written 2026-12-29 after the build and its check, BEFORE any real run; no number moved)
- THE BUILD: scan/tools/walls_why.py (with walls_why_yard.py); the dump of `tops` hands out the ways; surfaces.py changed in two texts only, and makes the same four files with the word and without. The check found no number wrong, and mended the order of the runs (one after another), the asking for one commit (the three must share the same tool code, or VOID), and a foot's size.
- ITS SELF-TEST SAYS HOW STRONG IT IS: walls of uneven fault came out GO in 3 of the 6 yards looked at and BETWEEN in 3; depth 10 in too deep STOPPED row 3 in 4 of 6. A TRUE GO CAN READ BETWEEN on a lot of this size.
- "A thing before the wall" is asked only of a height with 10 cells or more; it misses some (a porch's rail pulled a face 9 in out).
- Feet with no drawn wall are silent. Photos with no names are unnamed cells; grids that do not say how sure they are are left out and counted. The camera stands 2 ft or more before the line, cells over 8 ft off it are left out.
- Row 4's one number is the drawing's end less a right drawing's: that makes the rival better. The null's deals never give a wall its own word.
- The lot's shift is fitted on the told faces, each once; the worse of the two readings counts. So a map laid a foot sideways can STOP rows 3 and 4 with its walls uneven and the depth right: that is a word on the lot's place. Read the line with the shift out before saying what stopped it.
- Row 5: one photo of 8 cells is enough for the left-out walk's word; each foot counts once; its rival is the asked line moved by the middle of the OTHER walls; its word is the worse of both lots. On the first lot held lines may be fences and decks.
- A row NOT TOLD on the five does not stop a GO; on the six or the first lot it does.
- A foot's false solid is given to the walks or the shape before a plane or the filling. "Wall cells within 4 ft" is 4 ft along and 4 ft across.

#### (11) THE RUNS: STOP, BY ROWS 1 AND 2. CLOSED (2026-12-29; makes 52483278639 and 52485016915, score 52483278503, prints 52486917780, 52487255351, 52487532040, the word 52487879208)
HARD:
| | six walks | five walks | first lot |
|---|---|---|---|
| 1. false solid at feet where a face is told (25% asked, under 15 stops) | 4% of 226 sq ft: STOP | 3% of 190: STOP | - |
| 2. feet told; faces (60 and 6; under 30 ft stops) | 9 ft, 2: STOP | 11 ft, 2: STOP | - |
| 3. the face off the twin's, in: middle; 80% (4; 9) | 2.6; 4.3: GO | 3.4; 4.1: GO | - |
| 4. against one number for all | NOT TOLD | NOT TOLD | - |
| 5. each walk left out | NOT TOLD (0 ft) | NOT TOLD (3 ft) | NOT TOLD (12 ft, 65%) |
- THE MAPS CAME OUT AS THE KEPT ONES, square for square; the ways add up to the whole; the check from lines 1 ft out holds (0.3, 0.5 and 0.8 in), on 4, 8 and 10 ft only.
- WHY SO FEW FEET. Of 214 ft (six walks): no raw look at it 59; under 4 photos or 3 spells 98; over 6 in of doubt 21; the rest 27. So at 157 ft, 73%, the walks did not look near enough or often enough.
- With what was counted apart let in: 12% and 8%. Still STOP.
- WHAT MADE THE FALSE SOLID, six walks and five, share of it:
| the walks' own cells alone | the lidar's shape alone, wall cells within 4 ft | the same, none within 4 ft | both | a plane | filled | anything else |
|---|---|---|---|---|---|---|
| 24%, 25% | 31%, 34% | 0%, 1% | 9%, 5% | 3%, 5% | 16%, 17% | 17%, 14% |
- (1)'s guess, "the filling is the least likely", was wrong as said: it is a sixth of it. Its other guess holds: the lidar's shape is the largest single way, and no way is most of it.
- The sixth walk ADDED false solid at these walls: 0.89 to 1.06 sq ft a foot, in five of the seven ways (most in "both" and "anything else").
WHAT IT SAYS: where the depth tells a face it is good (3 in, but on two faces), and it tells one almost nowhere. No mend is written. The walls stay as they are.
WHAT IT DOES NOT SAY: that a wall's own word beats one number for all. Rows 4 and 5 were never told.
BY (5): the next walk is asked for it: each wall passed at 6 to 12 ft, twice, some minutes apart. The two capture replays may tell some of it; walls_why.py stays, unchanged, to be asked again when they or a new walk are in.
NOT KNOWN: what "anything else" is; why the shape's line stands out where wall cells are near.

### 6.91 THE SHAPE BEARS IT OUT: may a walk's own shape stand where its trail is missing? (written 2026-12-29 BEFORE IT IS BUILT OR RUN on a real walk; bench only, nothing live reads it)

SAID FIRST. 6.81 closed these two lots: "If the bent way is missed for reach alone once more, the look is not given a further word on these two lots." It was missed for reach, and the look got no further word. This is not one: no photo is matched, no bar of 6.75 to 6.81 moves, and `later` is not run again on these lots with it, whatever comes out. It is a new WITNESS, asked of placings already kept. The proof is two walks nobody has read ((7); 6.92). 6.81 also said of 1798409126535 ("N") that a rule for a wrong trail was "not to be made from this one walk". N is therefore an asking here and no proof, and nothing below was set by it.

WHY. The look by photos has a guard: a walk that only the BENT way can place is refused unless its GPS trail lies within 30 ft and 20 degrees of the place ("no trail of its own bears it out", photo_place.py put). It refused four first-lot walks when their trails were hidden. A second guard (second_look.py judged) refuses a stretch whose trail says another place, over 66 ft or 40 degrees away: N lost 309 ft to its own wrong trail (26 ft and 41 degrees). The replays of 6.92 are asked with their trail hidden, so they meet the first by design. (Whether a replay has a Street View trail of its own is NOT KNOWN: 6.92 (4) 2.) What a walk always has is its shape: does what it saw stand where the OTHER walks saw it?
NOT TRIED BEFORE IN THIS FORM. 6.69 let the shape FIND the place, and it put a walk 44 ft off; that stays closed. Here the photos find the place, and the shape is asked yes or no.

#### (1) WHAT IS KEPT, AND CAN IT BE ASKED WITHOUT MATCHING AGAIN? YES
All in the bucket's study/twin-tune/. Names read from the code and the runs' logs ("Tuning files kept: 1"); the files were not opened (no network). If one is not as said here, the run says so and stops: NOT TOLD. `later` is not run again to replace it.
| run | file | what is in it that is asked | where the others stand |
|---|---|---|---|
| tr1 (first lot, SIFT + XFeat) | later-tr1.tar | later-work/plan-with-bent/(walk)/onref.json | graph-lv11.tar |
| tr2 (second lot, the same) | later-tr2.tar | the same folder; TOLD only | graph-lv20.tar |
| nd1 (N, SIFT + XFeat) | later-nd1.tar | plan-none-bent/1798409126535/onref.json, for the feet that plan-none/ (stiff) gives a place | graph-ln1.tar |
| nd2 (N, SIFT alone) | later-nd2.tar | the same; TOLD only | graph-ln1.tar |
The points are in raw-(walk).tar.* : ten walks of the first lot, five of the second, and N.
A REFUSED WALK LEAVES NO FILE. The four were refused with their trails hidden, so what is asked is the file made with the trails heard. INFERRED that it is the same placing: in tr1's log both arms have the same bunches, the same feet without a place and the same doubts. The trail only let it through. N's 309 ft is the other way round: refused with the trail heard, placed with it hidden.
WHAT A PLACING FILE HOLDS: for each window of the walk a turn, a shift and a size, or "none". NO HEIGHT.

THE FIVE ASKED, and whether we know their place is RIGHT (tr1's and nd1's logs):
| walk | placed by the photos | off the control, in, 50 / 80 / 95% | is the control a yardstick? |
|---|---|---|---|
| 1795807198787 | 92%, 1 stretch | 3.3 / 5.6 / 11.2 | yes |
| 1795728472189 | 100%, 2 stretches | 6.9 / 20.7 / 59.5 | for part 1; elsewhere the two are up to 5 ft apart and which is right is NOT KNOWN |
| 1795720228639 | 71%, 1 of 2 stretches | 8.1 / 15.1 / 33.3 | no: the control left it where its corners had it |
| 1795556910374 | 66%, 3 stretches | 13.7 / 19.7 / 30.4 | no, the same |
| N, 309 ft | 247 ft of it bent (290 stiff) | stiff: 4.9 / 8.0 / 11.0, 29 spots | weak: the control did not move it there |
So a "no" on the third or fourth can be the shape's fault or the photos', and this can not say which. Nor does a "yes" there prove the place right.
THESE ARE THE PLACINGS WITH SIFT AND XFEAT, whose licence is open. The proof (7) is asked with SIFT alone, which finds fewer ties (N: 29 bunches where the two found 99). A GO here is of the witness, not of that look; nd2 and what it gives is told beside.

#### (2) HALF OF THE ANSWER IS KNOWN ALREADY
On 2026-12-25 (6.66, 6.69; log qd1) the same four were asked of the others' shape, started by the shape's own search: 61 (next place 45), 51 (40), 49 (32) and 50% (43). The whole walks of both lots passed 42% and 6 points, 13 of 13; of the pieces they were cut into, 22 of 30 (160 squares asked of a piece). So a "yes" for the four is LIKELY, and is little news. So is most of null b: the other lot's whole walks read 22 to 32% there and a piece 36, with a lead of 0 to 7 points. New are: the PHOTOS' place as the start, N's 309 ft, nulls a and c, the other lot's 300 ft pieces and N as a stranger, and rules (3) 5 and 7. This print can fail the idea. It can not prove it.
AND IT IS EASIER THAN A LOST WALK'S, for two reasons that can not be taken out here: lv11 and lv20 laid the others TOGETHER WITH the walk now asked, so they lean a little towards it (N less so: ln1 did not lay it); and the photos' places were found against those same others. Only the replays are free of the first, and nothing is free of the second. And where lv11 moved nothing (52% of the walking) the others stand by corners marked on the lidar or the photo.

#### (3) THE RULE. Every number is an old one; where it stands is named
1. THE POINTS: the asked walk's standing and ground points (reference-build.mjs twinPoints, the start cut as laidWalk cuts it), each put on the map by the window nearest it in its walk (nearestOf): turn, shift and size to the place, size times its height. A point whose nearest window has "none" is left out and counted. N: only the windows of the 309 ft. The bend stays as the photos made it. From here the walk is in map feet and is one thing.
2. THE OTHERS: the reference of all other walks where the graph run lays them, the asked walk left out (`reference-laid.mjs refs`, as plans leftout= does). 1795720228639 vouches for nobody (HELD_OUT), nor does a walk that run did not lay: four others stand for the first two of the four, five for the last two and for N.
   ITS `phone` SIZE IS SET TO NULL, in memory. The points already have their size; with it left in shapeFix would stretch them by it a second time.
3. ASKED AT THE PHOTOS' PLACE: placeOnShape(ref, points, no corners, the walk's own jumps, T0 = no turn and no shift), then spokenOn. So T0 IS the photos' place. placeOnShape makes good each 200 ft stretch against the others within its old bounds, and takes the HEIGHT from the ground it lands on. The witness therefore says nothing of height.
4. ASKED AT EVERY OTHER PLACE, ON THE SAME FOOTING: shapeFix's rivals for the whole, the best three that are another place, each by the same two calls with T0 = that rival. "Another place" as the code has it: over 1 m (3.3 ft) or 4 degrees away after both were made good, the middle over the stretches both have. If there is none, the lead is met, and it is counted.
5. THE PLACE IT BEARS OUT MUST BE THE PHOTOS'. Making good may creep up to 7.4 ft and 7 degrees. If in the middle over the stretches it went more than 3 ft (TS.WRONG), the shape speaks for ANOTHER place: not borne out. The longest run of feet over 3 ft is printed, and judges nothing (a stretch matched to the shape is 12 / 25 / 40 in off by itself, 6.27).
6. BORNE OUT = the same thing in 80 squares or more (ENOUGH; 160 when only a piece of a walk is asked, so for N) AND 42% or more of the squares both looked at (SPOKEN_WITH) AND 6 points or more over the best other place (CLEAR_WITH) AND 5.
   NOT TOLD: yes and no together under 80 (160 for a piece), or under 600 standing points (MIN_STAND).
7. STRETCH BY STRETCH, SO THAT A GOOD ONE DOES NOT CARRY A WRONG ONE IN. A stretch between two jumps keeps its place only if it has 150 squares told or more (SAID_OF of twin-onref.mjs), 42% or more of them agree (SPOKEN_WITH, as of a whole walk; first written as 30%, TOLD_NO, and made harder before any run: (12) 13), and it did not creep over 3 ft (5, asked of it by itself). A stretch too thin to be told is NOT borne out by the rest: it gets no place. If the stretches kept hold under half of the feet the photos placed, the walk is not borne out. Feet kept, refused and too thin are printed. (The half, and asking 5 of each stretch, are chosen here and only make it harder.)

WHERE THIS IS NOT WHAT WAS FIRST SAID OF IT, on purpose:
- "80 squares told" is in the code 80 squares that AGREE, and 160 for a piece. The code's is the harder, and is kept.
- 42% and 6 points were set FOR A WALK WITH TWO CORNERS NEAR; without a second witness the code asks 80% and 10, which no real walk has reached. Here the photos are that second witness, in the corners' stead. This is the one new thought, and what is on trial. The two are not quite apart: photos and points come of one path of the phone, and both are held to the same standing walks. If those stand wrong, both say yes.
- "6 ft or more away" for the next place is not the number 42 and 6 were measured with; that was 3.3 ft or 4 degrees. With 6 ft and 12 degrees (the vote's) a walk turned by 10 would have its right place counted as "the same place", and the lead could not save it. Judged by 3.3 ft and 4; the lead by 6 ft and 12 is printed beside.

#### (4) CORNERS: FOUR ROWS, AND THE ONE FOR EXACTLY ONE
| corners marked, in the stretches asked | bar | what the corner does |
|---|---|---|
| none | 42% and 6, with the photos' place | nothing |
| EXACTLY ONE | the same 42% and 6, with the photos' place | NOTHING, either way: how far it lies is printed, "within 13 ft" or not |
| two or more, two near (13 ft, CORNERS_NEAR_M) | as above; they are the code's own second witness already | printed |
| any number, no photos | the code's own: two near 42% and 6, else 80% and 10 | as live today: `byshape` is off |
WHY ONE CORNER DOES NOTHING. It can not turn a walk. And "within 13 ft" can not see a 10 ft move at all, by its own size; it sees 20 and 30 ft. Nor may it refuse: a corner is a place on the lidar's or the photo's roof line, it can be marked on the wrong corner, and a good look is not lost for that. There is no old number for one corner and none is made up here.
MEASURED BESIDE (told): the four have three corners each, N five, of which three agree. Each is taken in turn as the only one: is it near at the right place, and how many of the nulls of (5) lie within 13 ft of it? If one corner is near at the right place always and at a wrong place seldom, that is a reason to write a rule of its own, later, for another walk.

#### (5) THE TRIAL
UNITS THAT ARE JUDGED: the four walks and N's 309 ft.
NULLS, each asked by the same rule with the same bars:
- a. THE SAME PLACED POINTS MOVED by 10, 20 and 30 ft, eight ways each (22.5 degrees and on by 45), and TURNED by 10 and 20 degrees both ways about their middle: 28 a unit, 140 in all. Its other places are those the search gave the walk in (3) 4, seen from the null; the photos' own place is among them only if the search found it by itself.
- a2. THE SAME 140 WITH THE RIGHT PLACE HIDDEN: every other place within 6 ft and 12 degrees of the photos' own is taken out of the rivals first. Null a is an easy one while the right place is among them, for a wrong place must then beat it by 6 points; a walk whose right place the search did not find has no such help. This one asks that.
- c. ONE STRETCH ALONE MOVED, by 10, 20 and 30 ft, eight ways, the others left right, on the two walks the photos placed in two stretches or more (1795728472189, 1795556910374): 24 a stretch, 120 in all. Counted: the moved stretch keeps a place by (3) 7.
  The askings of a, a2 and c are few walks moved many ways, not that many trials: none of 140 says nothing of one in 140.
- b. THE OTHER LOT'S WALKS AT THEIR BEST PLACE: the five second-lot walks and N on the first lot's shape, the eight first-lot walks that have points on the second lot's. Their own onref.json is taken out of the folder first. Asked at each of the search's best three places, the best share counts. (3) 5 and 7 can not be asked of them, for no photo put them anywhere: so this null is harder on the rule than life is. Whole (80 squares), AND in pieces of 300 ft (160 squares), since N's is a piece.
| | GO | STOP |
|---|---|---|
| the four, borne out | three or four | two or more NOT borne out |
| N's 309 ft | borne out | (no STOP by itself) |
| a. moved and turned, borne out | 0 of 140 | 1 |
| a2. the same with the right place hidden | 7 of 140 at most (1 in 20) | (more: BETWEEN) |
| c. one stretch moved, keeps a place | 6 of 120 at most, none at 20 or 30 ft | one at 20 or 30 ft (more at 10 ft: BETWEEN) |
| another lot's walk, whole or a piece, borne out | 0 | 1 |
Neither: BETWEEN. NOT TOLD: two or more of the four NOT TOLD, or a file missing. A unit NOT TOLD is neither borne out nor not; if it is N, the word can be no better than BETWEEN. STOP on a null goes before all else. Rows a2 and c are more than was first asked for, and can only take a GO away; their 1 in 20 is chosen here, before any run, and is of the askings that were told if a unit is NOT TOLD.
AFTER GO: the arm SHAPE is asked of the two replays (7), and nowhere else. AFTER BETWEEN OR STOP: not asked there; written down, and the guards stay as they are. No bar is moved and the print is not repeated with another.

TOLD BESIDE, in no word:
- moved by 3 and by 6 ft, eight ways: what it can not see;
- the share AS PUT, nothing made good but the height, which a placing by photos has not (without it the share would read 0);
- the nulls with NO other place asked, so 42% and the 3 ft alone (a2 is the one with a word);
- the walks that need no witness (tr1's other placed ones with points, tr2's four, nd2's N): how many are borne out;
- 1796420902873 and 1795742769217 have 105 and 0 standing points: NOT TOLD for ever, by anybody's shape.

#### (6) WHAT A MADE-UP YARD SAYS (2026-12-29, the live functions, a sketch of this rule; scratch files, not in the repository; the checker read the table back from their kept output and ran the 56 nulls again: the same)
Four yards 130 ft across, two walks standing, one asked; two clean, two with a third of the points phantoms and 6 in of scatter.
| | share, % | best other place, % | crept, ft | borne out |
|---|---|---|---|---|
| right place, clean / dirty | 99, 99 / 66, 76 | 35, 29 / 48, 59 | 1.0 to 1.5 | 4 of 4 |
| moved 3 ft | 99, 99 / 66, 77 | | 2.8 to 3.2 | 1 of 4 |
| moved 6 ft | 97, 97 / 61, 67 | | 5.0 to 5.8 | 0 of 4 |
| moved 10 ft (12 asked) | 28 to 71 | the right place | 4.4 to 6.1 | 0 |
| moved 20, 30 ft; turned 10, 20 (40 asked) | 5 to 56 | the right place | | 0 |
- The sketch has not asked a2 or c, nor (3) 7 as it now stands. What comes nearest to a2 is "with the 3 ft too", below: 1 of 56.
- RULE 5 IS WHAT HOLDS 6 FT, not the share: made good, a walk 6 ft off reaches 61 to 97%.
- 42% ALONE DOES NOT HOLD: of 56 nulls on two yards 15 reached it; with the 3 ft too, 1 (turned 10 degrees, 45%); with the lead, none.
- THE PHONE'S SIZE LEFT IN by mistake: 99 to 91 and 99 to 85% on clean yards. It does not shout, so it needs a test.
- Another yard's walk at its best: 55 (next 50), 32, 22 and 31%. One of them passes 42% and is held by the lead alone. (The made-up yards share a fence line.) On real walks 22 to 32%, a piece 36 (6.66).

#### (7) THE PROOF: THE TWO REPLAYS OF THE CAPTURES (1797627607573, 1797887116146). Bars written now
They have no corners, their trail is hidden, and a video knows where the camera was. The order: this print is read BEFORE either replay is put to the look; a proof opened is spent.
ONCE EACH: the look as 6.81 left it, SIFT alone, the six second-lot walks standing where ln1 has them; the arm PLAIN, and the arm SHAPE in which the first guard ("no trail of its own bears it out") lets a walk through if (3) bears it out. The others are the six (for the shape the five that ln1 laid: N was not laid, (3) 2); neither replay vouches for the other. The second guard never comes up (the trail hidden), so N's kind of refusal is NOT proved by this, and its guard stays as it is even after a GO.
| each replay, arm SHAPE, against the video's cameras where they are a yardstick, spots 10 ft apart, nothing taken out | GO | STOP |
|---|---|---|
| of its walking that could be judged, placed | half or more | |
| off, middle | 15 in or less | over 3 ft |
| within 3 ft | 95 in 100 | 50 ft in a row over 3 ft, or 20 ft over 8 ft |
| what it says of its own doubt | holds its true 95 in 100 | |
| the walk placed, then moved and turned as in (5) a; as in a2 | 0 borne out; 1 of 28 at most | 1; (more: between) |
| the same asked of the first lot's walks | refused | placed, any of it |
Between: BETWEEN. Under 300 ft judged: NOT TOLD. Refused whole: "not found", no STOP. (6.75's and 6.80 D's bars; 6.92 (4) 3 has the same table with a line for size, and without the line of moves and turns, which stands here alone; (3) 3 there has the parts of the video that are no yardstick or a weak one. Where both texts have a line and part, 6.92's is read.)
THE WITNESS HAS PROVED ITSELF only if it let something through: at least one replay refused in PLAIN, let in by SHAPE, and GO by the table. If PLAIN places both, or neither arm finds a place, the witness is NOT TOLD, and waits. If it is one replay only, it is proved by one walk, and that is said each time.
ONE STOP ON EITHER IS A STOP.
SNOW. Their ground stays out of every map, home and reference. In THIS asking it is used, in memory: as "looked at here" (without it bare squares would count as blind and the share come out too good) and for the height a stretch starts from. Under an inch of snow on most of the lot against 12 in of landing distance. Nothing of it is kept.
THE REFERENCE CHECKS THE AR, NEVER THE OTHER WAY ROUND: the video judges the place afterwards. Neither the look nor the witness reads it.

#### (8) THE BUILD
1. scan/tools/shape-witness.mjs, new. Exports `putBy(points, onref, {within})`, `feetOf(folder, at, breaks)`, `bears(ref, put, {breaks, feet, piece})` -> {yes, no, blind, share, asPut, next, next6, creptFt, overFt, stretches, word, why}, `nullsOf(put)`, `askNull` (null a, and a2 with `unseen`), `askOne` (null c), `askStranger`, `askUnit`, `strangerUnit`, `tableOf` (the table of (5), a word for each row). It imports placeOnShape, spokenOn, compose, invert, AS_IS (refkeep.js); shapeFix, sameFix, decodeRef, place, ENOUGH, MIN_STAND (walkref.js); SPOKEN_WITH, CLEAR_WITH, CORNERS_NEAR_M (refkeep.js); nearestOf, TOLD_NO, SAID_OF (twin-onref.mjs); twinPoints; the jumps from trackBreaks (hold.js). NO NUMBER OF ITS OWN but the nulls', the table's and the 3 ft, which a test holds to trail_start.py's WRONG. No line of refkeep.js or walkref.js changes. The askings go over the cores (`--cores`), the other places searched once; the answer is the same as by one core, and a test holds it.
2. tune-measure.sh, a task `bears`, words: placed=(later run) graph=(graph run) way=with-bent|none-bent [within=none] ask=(walks, by +) strangers=(walks of the other lot, by +) [told=yes] [minutes=300] [selftest=long|no]; and `together=(run)+(run)`, the one word. It fetches later-(run).tar and the raw parts, runs tune-graph-in.sh, then `reference-laid.mjs refs`, then the tool. The asked walk's placing is read from later-work and never written into its raw folder. The strangers' own onref.json is deleted before the tool sees them. S12: `bears` in the two lists of tasks.
3. THE RUNS, one commit, nothing tuned between; `walks` is the lot's own walks each time (br1, br3b: the ten; br2, br3c: the five and N; br3a: the five):
   br1: placed=tr1 graph=lv11 way=with-bent ask=1795807198787+1795728472189+1795720228639+1795556910374 strangers=1796674435810+1796846156385+1796506957481+1796332044737+1796247961444+1798409126535
   br2: placed=nd1 graph=ln1 way=none-bent within=none ask=1798409126535 strangers=1795898565063+1795807963134+1795807198787+1795728472189+1795728070119+1795720228639+1795557888788+1795556910374
   brw: together=br1+br2
   told, in no word: br3a: placed=tr2 graph=lv20 way=none-bent told=yes (1796506957481 kept no trail, so its placing stands in none-bent alone; the other three have the same shares and bunches either way by tr2's log) ; br3b: placed=tr1 graph=lv11 way=with-bent told=yes ask=1795807963134+1795728070119+1795557888788 (tr1 REFUSED 1795898565063) ; br3c: placed=nd2 graph=ln1 way=none-bent told=yes ask=1798409126535.
   The word is read from br1 and br2 together, by brw, with a state for each row of (5). Of these two alone: other placings, another graph, other strangers, or two runs made by different code are VOID.
4. THE LOG: for each unit yes, no, blind, share, as put, next (both readings), feet crept, points left out, each stretch's squares, share, creep and whether it keeps its place, feet kept, refused and too thin, seconds; for each null distance the shares, the count over 42%, the count borne out, the same with the right place hidden, and the moved stretches that keep a place. Walk ids, counts, percents, feet. Never a place.
5. SELF-TESTS FIRST (scan/test/shape-witness.test.js, on twin-onref.test.js's made-up yard, through the files as the run has them; the quick part, under a minute, in `npm test` and before every run; all of it by the word selftest=long):
   - the right place is borne out, whole, and with a third of its windows "none";
   - each null of (5) a refused, and of a2 and c told; a move of 6 ft refused BY RULE 5 and by its name;
   - another yard's walk refused, whole and in pieces;
   - a reference that says phone 1.03 gives the same answer as one that says nothing;
   - a placing with a size of 1.02 and a bend comes out as the points made without them;
   - the quick nulls (other places searched once) give the same word as each null searched anew;
   - one stretch of two laid 20 ft off: that stretch gets no place, the other stands; the same with a stretch of too few squares;
   - the asked walk is not in its own reference (its points taken twice would read near 100%);
   - too few squares: NOT TOLD, not "refused";
   - one corner, near or far, changes no word;
   - a missing file, or a graph that did not lay it: the run is red, not empty.
6. ONLY AFTER GO, before the replays, a second commit: `new=shape` in `later`: photo_place.py put, at the first guard alone, writes the would-be placing out, asks shape-witness.mjs, and lets it through if borne out. A tool that fails or says NOT TOLD refuses, as today. Off without the word; without it `later`'s made-up outputs are the same to the byte. second_look.py is not touched. The live update has none of it (scan/lib/afterplan.js goes past replays as before).

#### (9) COST
No photo matched, no card, no Modal. On a made-up walk of some 3,000 points the search took 12 to 15 s and each null 2 s, one core. Real walks have several times the points: MEASURED on a made-up lot as large as the first (1,108 ft walked, 13,000 standing cells, 24 stretches of 200 ft): the walk with its search and 8 other places 70 s on two cores, each moved walk or stretch 9 s of one core, another lot's walk about a minute of one core. INFERRED from that, on the free runner's four cores: br1 30 to 60 min (some 350 askings; a2 costs nothing more: it is read from the walks laid for a), br2 15 to 40; the seconds are printed. FOR A NEW WALK: one asking, some minutes at most on the free runner, only for a walk the photos place and no trail bears out; under a cent, beside the ballpark of 10. The phone has these functions already and could do it.

#### (10) WHAT IT CANNOT TELL
- A place wrong by 3 ft or less, and it is weak up to 6: made good, such a walk looks as right as a right one. It says "this is the place", never "to the inch". The photos' own doubt says that.
- Which is right where the photos and the shape part by 3 to 7 ft: it only refuses.
- Height; size (a walk 2% long is made good stretch by stretch).
- A walk over ground nobody else has walked: its squares are blind. NOT TOLD, and it stays refused. The first walk of a lot has no others.
- Whether the walks that stand, stand right: if they are off together, photos and shape are off with them.
- Rows of like things (two equal houses side by side): only the lead speaks there, and neither lot has such a pair.
- A lot in leaf, or changed much since. All these walks are of one month, leaf off.
- Anything of N's kind of refusal as a rule, from N alone.
Were the lidar ten years old and wrong here, nothing would be thrown away: this step reads no lidar itself (the walks that stand were first put down by corners marked on it, or on the photo). It can only let a walk IN that is refused today; it takes no point, wall or tree from anyone.
FOR docs/LIDAR-GATES.md, row 1, a line 1d: "a walk the photos place and no trail bears out may be borne out by the other walks' shape (6.91; bench, off). Reads no lidar itself; a corner neither lets in nor refuses."

#### (11) WHAT IS LIKELY (SPECULATION)
- Three or four of the four: about six in ten. The thinnest is 1795556910374 (50 against 43%, and two of its pieces read 27 and 30% where its corners had put them). 1795807198787 is the safest.
- N's 309 ft: a coin's toss. Pieces with squares enough passed often (22 of 30 of all pieces), but it needs 160 agreeing squares from 247 ft, in a wood.
- A null borne out: one in ten to twenty; a stranger's piece the likeliest.
- Rows a2 and c: nothing on real walks to guess by; the 10 ft moves are the likeliest to miss them.
- So GO one in four, BETWEEN over one in two, STOP or NOT TOLD one in five. (Written before (12) 13. With the harder stretch rule a STOP of row c is less likely, and a walk refused for want of stretches more.)
- And then the replays: the look finds half of one or both, one in four by 6.92 (10). This witness can only help where the photos already have a place.

#### (12) HOW THE TEXT IS READ WHERE IT LEAVES ROOM (written with the build, before any real walk was asked; no bar is moved)
1. A STOP IS A STOP, a stranger's too. Its share and its next place are printed and do not take the word back. Made-up yards do give false ones (of six clean ones first tried three were borne out, of twelve more one, of six dirty ones none), and that is said beforehand.
2. OTHER PLACES: all that the search finds count, also those that hardly land; the live reading, without those, is printed beside. This is harder on the walk. "The best three that are another place" is asked afresh for each null, of the places found once.
3. STRANGERS keep the reference's own phone size, as live. The size is set to null only for walks a placing has sized. Their shape is that of all the walks laid, none left out. All 14 have to be asked, or the row is NOT TOLD.
4. Parts of a laid walk that the graph left as today STAY in the others' shape (1795898565063 part 2, 1795728472189 part 2 on the first lot), as in 6.66's runs. The word `join` is off.
5. The first two of the four had a say in where the others stand: lv11 was solved with them in it. Their "yes" is a little easier than a new walk's ((2) says so). This does not touch the replays.
6. NULLS OF A WALK UNDER 600 STANDING POINTS do not exist and are not missed in the 140. A missing placing, or a walk the graph did not lay, ends the run red. An asking not reached for want of time makes the word NOT TOLD, unless a null has already said STOP.
7. A WALK HALF OF WHICH IS WRONG is settled by (3) 7: a stretch that says no, one the shape has elsewhere, and one that matches nothing (0 squares: too thin) keep NO place, and what is kept must hold half of the feet placed. What stays open: feet INSIDE a kept stretch that no matched 200 ft of it reaches go with their stretch; they are counted and printed, and judge nothing. "Half" is met at exactly half. (3) 7 is asked of every placing the rule is asked of: the walk, the nulls a and a2, the walks told beside; not of strangers ((5) b).
8. ONE CORNER IS A WEAK SIGN: on made-up yards the only one stays within 13 ft in 10 to 13 of the 23 to 27 nulls told, all eight 10 ft moves among them. It changes no word.
9. NULL a2: "the photos' own" is their place made good, and so is the other place, as (3) 4 compares any two: within 6 ft in the middle over the stretches both have, and 12 degrees. How many were taken out is printed; none taken out, and a2 is a again.
10. NULL c: a stretch is what lies between two losses of the phone's place (hold.js), of those the ones with a window of their own that the photos gave a place; 5 on the two walks by the photos' own log. (A few feet just past a loss that go by the window before it are no stretch, and make no third walk of the two.) Counted is (3) 7 of the moved stretch alone, whether or not the whole walk would then be borne out: that is the harder count. If the count of askings comes out other than 120, 1 in 20 of it is allowed and never more than 6; the same for a2 and 7.
11. "OF THE ASKINGS THAT WERE TOLD IF A UNIT IS NOT TOLD": if any of the five is NOT TOLD, 1 in 20 (rounded down) is of the a2 askings that had their squares, and of the c askings whose stretch had its 150.
12. THE WORD FROM THE ROWS: a STOP in a, c or b before all else; then the four's STOP (two not borne out, also where the other two are NOT TOLD); then the four's NOT TOLD; then anything not answered; then GO if every row is GO; else BETWEEN. N not borne out or NOT TOLD: BETWEEN.
13. THE STRETCH'S SHARE WAS 30% AS FIRST WRITTEN AND WAS RAISED TO 42% BEFORE ANY REAL RUN (2026-12-29). Both who built and who checked showed from old numbers that 30% holds little: qd1 (6.66) asked eight whole first-lot walks where corners moved 10 ft put them, made good: 29, 30, 31, 36, 38, 38, 39, 40% agreed; the pieces of the two walks of row c had at their best WRONG place 37 and 30%, and 39, 25 and 26%. None of these reaches 42. On made-up yards (HARD there), of 128 walks and stretches moved 20 or 30 ft 9 crept 3 ft or less when made good, and what refused those was the share alone (21 to 27%). There were two ways out: a softer bar for row c, or a harder rule. The bar stands as it was written; the RULE is the harder one. 42% is the code's own number for a whole walk (SPOKEN_WITH), and no new one.
    WHAT IT COSTS, known beforehand: a right stretch that reads under 42% gets no place. By qd1 22 of 30 right pieces pass. Of 1795556910374 two of three stretches read 27 and 30% where its corners have them; they hold about a third of its placed feet by tr1's log (155 and 99 ft beside the first's 484), so the half is met only if the first is kept. A real walk that is right but thinly seen is refused, as today: that is the side to be wrong on.
    One of the 80 far askings that keeps a place is still a STOP, and may come of chance.
14. WHAT THE BUILT TOOL SAYS ON MADE-UP YARDS (2026-12-29). Two yards 130 ft across, clean and dirty, walked in two stretches: the right place borne out at 98 and 80%, both stretches kept; a: 0 of 56; a2: 2 of 56, both on the dirty one, turned 10 degrees; c: 0 of 96, of which 36 had squares enough to be told. On yards of 85 ft a2 let 10 of 140 through, every one a turn of 10 degrees (INFERRED: such a turn moves the edge of so small a yard by few feet): over the bar of 7, so BETWEEN there; c: 1 of 192, at 20 ft, a STOP by the table; and one of five strangers was borne out whole (47 against 41%), a STOP too. All of this was counted with the stretch at 30%; at 42% c can only come out lower, and the quick part was run again: ok.

#### (13) THE PRINT: GO, EVERY ROW (br1 52520804007, br2 52525668646, read together by brw 52527537926; 2026-12-29; HARD as far as five placings go)
| unit | share | best other place | crept | feet kept | word |
|---|---|---|---|---|---|
| 1795807198787 | 61% of 2,102 squares | 38% | 0.8 ft | 786 of 786 | borne out |
| 1795728472189 | 52% of 2,077 | 37% | 1.4 | 563 of 841 | borne out |
| 1795720228639 | 52% of 1,059 | 29% | 0.6 | 416 of 416 | borne out |
| 1795556910374 | 51% of 1,346 | 41% | 1.0 | 746 of 746 | borne out |
| 1798409126535, its 309 ft (246 as the walk's own feet are counted) | 58% of 808 | 45% | 0.2 | 246 of 246 | borne out |
| what must not pass | |
|---|---|
| a. moved and turned | 0 of 140 |
| a2. the same, the right place hidden | 0 of 140 (7 allowed) |
| c. one stretch alone moved | 0 of 120, 117 told (6 allowed) |
| another lot's walk at its best place | 0 of 14 whole, 0 of 62 pieces |
WHAT IS TO BE SAID BESIDE IT:
  - THE HARDER STRETCH RULE COST 278 FT AND WAS NOT WHAT HELD ROW c. 1795728472189's second stretch reads 37% where its photos have it, on a walk whose three corners lie 0.8 to 2.6 ft off (which stretch they lie in is not printed): most likely a right place refused. Of the 120 stretches moved the 42% alone would have let 6 by (all of 1795556910374, 4 at 10 ft and 2 at 20); the 3 ft refused those. How many 30% would have let by was not counted.
  - 42% ALONE DOES NOT HOLD, as was known: 5 of the 40 walks moved 10 ft reach it and 4 of the 10 turned 10 degrees (3 of them at 49 to 51%). The 3 ft holds them: with no other place asked, 0 of the 140 pass. So the lead over other places was never needed here.
  - THE LEAD IS THIN ON TWO: 10 points on 1795556910374, 13 on N's piece, where 6 are asked.
  - WHAT IT CAN NOT SEE: moved 3 ft, 11 of 40 are borne out; moved 6 ft, 0 of 40. It tells a wrong place, not a placing 3 ft out.
  - The fear of row c ((12) 13) did not come true: the third stretch of 1795556910374, which read 30% where its corners have it, reads 49% where its photos do, its second 56%. The two placings are not the same place to the foot, and the bent one is the better fit to the others' shape.
  - One piece of another lot's walk reached 46%, and was refused for the rest.
TOLD BESIDE, in no word (br3a 52527795600, br3b 52529309067, br3c 52530571310, the same day): THE OTHER EIGHT PLACINGS, ALL BORNE OUT, no nulls asked: second lot 55, 49, 63 and 48% (best other place 45, 40, 51, 32), first lot 55, 54, 66% (43, 33, 48), N whole as nd2 has it 50% (42). 7,144 ft asked, 6,747 kept. Every corner in what was asked, 19 of them, lies 0.3 to 4.1 ft off. Moved 3 ft 26 of 64 pass, 6 ft 0 of 64.
  - WHAT THE STRETCH RULE THROWS AWAY WAS RIGHT, as far as anything here can tell: three stretches in the thirteen placings, 675 ft: 37%, 42% (just under) and 11%. The control has none of the last two walks' spots over 3 ft off where it moved them. So the rule costs reach and has not yet been seen to catch a wrong stretch the photos themselves made.
  - (ANSWERED THE SAME DAY, 6.93: ITS HEIGHT, NOT ITS PLACE AND NOT THE MAP. With the graph's height it agrees in 49%.) THE 11% IS NOT UNDERSTOOD: 1796846156385's second stretch, 295 ft, 380 squares, crept 0.9 ft, by its photos in the right place, and nine squares in ten where one saw a thing the other saw none. That is under what a walk 20 ft out reads. Two walks that see the same place so differently is a question for the MAP (which of the two put those points there?) and is to be looked into for its own sake.
SO, BY (5): the arm SHAPE is asked of the two replays, and nowhere else. Built next as (8) 6 has it. Nothing goes into the live update on this.
COST AS MEASURED: 13 to 62 s for the asking of one walk on the free runner's four cores; the rest of the two runs' 39 minutes went to the nulls. Under a cent a new walk.

#### (14) THE ARM SHAPE, BUILT (2026-12-29, before a replay is opened; bench only)
`new=bends+shape` in `later` (photo_place.py class Shape; tune-measure.sh). Without the word the made-up outputs are the same to the byte. The live update does not know it, and `lay` refuses it. No number of (3) moved, and no code br1 and br2 ran on changed. It is asked at the first guard alone, after the ties are found, so both arms look the same way. Readings the text left open, chosen before any real run:
1. What the shape is asked by (points, track, when the start ends, held out) is set aside BEFORE the corners are hidden. Made after that, the others' shape is not the one `bears` makes.
2. The walks the graph laid vouch: no replay, none held out, never the walk asked. A walk of another lot is asked of the whole shape. Nothing let through stands for a later walk.
3. NO ANSWER (the tool failed, no node, no time) refuses the walk and is NOT TOLD for the judge. The witness's own NOT TOLD is a refusal.
4. Only the stretches the witness keeps have a place. If they hold under the look's own 20% of the walking, the walk has none.
5. bends beside it, SIFT alone.
6. A trail 30 to 66 ft or 20 to 40 degrees off meets the first guard too, and so is asked; the log says how far off.
7. 600 s a walk; none begun once a run has spent 1,800 s. Not counted in minutes=.
8. A walk the look gives no place is not asked, for there is nothing to ask of. So "refused" of another lot's walk may be the look's word and not the witness's: the line SHAPE, IN ALL tells them apart.

`bears` now takes a replay the graph did not lay, so that the line of moves and turns in (7) can be had. It refuses one whose capture, or another replay of it, the graph laid: that walk would vouch for itself (found by the check, mended before any run).

MADE-UP YARDS. The word and `bears` gave the same squares (312 of 460, 68%). The walk 10 ft off, one stretch 20, 10 or 6 ft off, and another lot's walk: all refused. NOT TESTED: snow against bare ground, a walk of 20 minutes.

TESTED BEFORE IT WAS KEPT (2026-12-29): photo_place.py --selftest whole, on 3.12, after the check's mends; `--selftest shape` on 3.11 and 3.12; npm test. And walk_graph.py --selftest on 3.11, the live update's Python, owed since the replay reader.

STILL OPEN, FOR WHOEVER READS A RUN OF IT: a walk that got NO ANSWER reads in the judge as "it was not looked for" (the true reason is in the log of `later`); "LET THROUGH" can be followed by REFUSED where the stretches kept are under 20% of the walking (the next line says so); compare the two arms' void lists before their placings; and minutes=270 with the word can come near the job's 340 minutes: if it is lowered, it is lowered in both arms.

### 6.92 The two December captures replayed as walks: does the replay hold, and what do two more walks add to the roof edges (written 2026-12-29 BEFORE EITHER IS REPLAYED; no tool of it is built, nothing live reads it)

WHY. The missed roof edges have been asked of the same walks four times (6.80, 6.82, 6.85, 6.88) and 6.89 was the fifth. No more edge finders on the old walks. What is wanting is a walk nobody has read. Two lie ready: the full-resolution captures made for the twin, 1797627607573 (2026-12-18, 20.0 min; "capture 1") and 1797887116146 (2026-12-21, 24.1 min; "capture 2"). HARD: both recordings are in the private bucket (5,405 and 6,505 MB); both walks hold 0 photos and no points; nobody has replayed them. Played back on the phone, the app makes of each what it makes of any walk: pictures, raw depth, names, points, a path. Nobody walks. Neither had corners marked, so they are the owner's wish of 2026-12-25 too ("I've marked a lot of corners more often than I believe will be normal").
AND THEIR REAL CAMERAS ARE KNOWN from the video's own solve (SCAN-PLAN 203-206, 212). No other AR walk has that.
UNTIL A GO nothing live changes: afterplan.js goes past every replay ("w.replayOf"), and that line stays. Their ground stays out at any word (snow).

#### (1) WHAT IS INDEPENDENT OF WHAT. This decides how every line below may be read
| two things that agree | are they two witnesses? |
|---|---|
| a replay and one of the six walks (five of 2-9 December, and 1798409126535, "N", of 27 December) | YES. Another day, another path. "Two walks agree" may count them |
| replay 1 and replay 2 | YES of a thing being there and of its shape by depth (three days apart, snow on both). NOT of its PLACE when both were placed by the video's cameras: capture 2 was solved INTO capture 1, so they share one frame's error |
| a replay and the twin | NO: THE SAME FOOTAGE. It can judge the replay's DEPTH and PATH, for the video's solve made those another way. It can not say the walk covered a thing well, that a thing is there on another day, or how much snow lay. SAID EACH TIME a number of the twin's stands beside a replay's |
| replay 2 and a part of the twin made of capture 1 alone | other footage, same solver, one frame: a witness of the thing, half a witness of its place |
| two replays of one capture | NO: ONE WALK. The first is the one read. A second is made only if the first FAILS (3), and then takes its place, whatever it gives; which of two is read is never chosen after a look, an edge or a trunk was seen |
| N and the five | as before (6.84) |
SIZE IS NEVER PROVED: the video's unit came from the app's own path (P 203-205). The live path and the replay are both ARCore on one phone and one recording: that they agree is no second word either.
THE REFERENCE CHECKS THE AR, NEVER THE OTHER WAY ROUND: nothing of a replay goes into the twin, its cameras or locked2.

#### (2) WHAT THE OWNER DOES, AND WHAT MUST BE BUILT FIRST
THE OWNER, on the phone, once each: "Replay a recorded walk", pick the capture of 18 December, then that of 21 December. The box for pictures 480 wide stays UNTICKED. The second lot's own map (the one the six walks are on) must be the one open; the page opens the recording's own map if it knows one. It plays in real time, 20 and 24 min, phone on the charger, screen left on. If the phone no longer has the recording it fetches 5.4 and 6.5 GB first (Wi-Fi). Nothing is marked. (Read in the code: scan/public/app.js pickReplay, startAR.)
WHAT TO EXPECT (HARD, from the two replays there have been):
  - A capture with nothing in it gave pictures and depth on replay: 1797555016434 -> 1797555252886, about a minute, 64 pictures, 4,829 points (P 202).
  - An 11 min replay gave 557 pictures; 537 of 556 depth grids lay in their picture's own frame (P 196). At that rate about 1,000 and 1,200 pictures. The cap is 1,800 (twin.js KEY_MAX_REPLAY).
  - A replay's path is NOT the capture's to the letter: the same two jumps at the same moments, 19 cm became 17 and 45 became 35 (P 202).
TO BE BUILT, bench only (none of it is there today; found by reading):
  1. scan-tune.yml `pack` fetches pictures and depth for one replay alone ($REPLAY, 1797457489763). It must do so for these two.
  2. The yard labeller's names (.yk) are made by the map's update, which skips replays. They must be made on the bench, by the same model as the pack's. Without them 6.85 is silent on every picture of theirs.
  3. tune_common.py REPLAY_OF: each new id -> its capture.
  4. A small reader: the replay's keys -> the video's cameras by (3) 1 -> the map by the tie; and an onref.json for the bench of the kind the laying writes ("the walks together", windows with a doubt), for eaves.laid_at takes no other. Its name says what it is: `video-placed`. The laying, `lay start=live`, surfaces and the update must refuse a file of that name (a test).
  5. PICTURES ARE SHRUNK, by area, to the width the six walks' pictures have, for the marks, the names and the picture lines. The full ones are kept beside. WHY: SIFT keeps the best 2,500 marks a photo (photo_ties.py) and a picture over twice as wide spends them on finer grain; the labeller was judged on the small ones. The full ones may be asked later by a rule of their own.
THE ORDER: this text is committed; the owner may replay from then on; the tools are built on made-up files and committed BEFORE anything of a replay but its counts is read; then (3); then (4), and not before 6.91's print on the old walks has been read or given up; then (5). One commit for (3) to (5), nothing tuned between. The core session may see COUNTS of the replays (pictures, grids, minutes) before that and nothing else.

#### (3) STEP A: DOES THE REPLAY HOLD?
1. TIME. A key holds `ft`, ARCore's own time of its frame. WHETHER A REPLAY'S ft IS THE RECORDING'S CLOCK IS NOT KNOWN; the code does not say. So: one offset for the whole replay, found by laying path on path as video_ref.py does (to 0.04 s on made-up walks), on the first half and on the second half apart. They must agree to 0.1 s. If they do not, the replay's clock runs or halts: VOID until that is known. (The old replay of 1796674435810 stood 41.27 s off by a page's clock, P 199.)
2. ITS CAMERA. A picture's true camera is the video's, taken between its two nearest frames when they are 0.5 s apart at most (the solve has 4 frames a second). In a hole of the solve: no yardstick, not asked.
3. WHERE THE VIDEO IS A YARDSTICK. Capture 1: all but its 8 holes (4,658 of 4,803 frames have a camera, one piece). Capture 2: NOT from 6:00 to 15:00. HARD (P 212): half a minute at a time the app and the video part by up to 47 in at 6:30, 209 at 14:00 and 58 at 14:30 (9 to 33 between 9:30 and 12:30); from 7:30 no frame is tied to another pass; frames that agree with the locked twin fall to 0 to 26% of the told from 8 to 14 min. There the SOLVER is the likelier at fault, and its two holes (93 s from 8:15, 13 s from 14:36) were filled with the app's own motion, which would judge itself. So 9.0 of 24.1 min of capture 2 are NOT TOLD in every line below. FROM 15:00 TO 18:00 IT IS A WEAK ONE: the two part by 28 to 42 in, as much as the 3 ft it is to judge by, and which is off is not known. In (4) 3 those spots are printed apart: a GO must hold with them and without; a STOP that rests on them alone is BETWEEN. Most likely (INFERRED, for nothing there ties to another pass) that is also where the owner walked ground no other walk has: the newest looks are the ones that can least be judged.
4. PATH, two numbers. (a) 15 s at a time, a turn and a shift each: the steadiness an edge needs. The live path of capture 1 read 1.8 / 3.7 / 6.4 in (50 / 80 / 95%); the old replay 3.6 / 7.9 at 50 / 80. (b) The whole path laid once: 8.0 / 13.3 / 24.3 in live, 22.5 / 47.3 / 121.8 in the old replay. (b) is printed and judges nothing, for a walk is laid in windows. Jumps over 6 in between two frames: counted.
5. DEPTH, by tune_depth.py's way (6.14) with the video's cameras: raw cells, sure 0.3 or more. Its readings to hold it to, of the six walks: ground within 6 ft right on 77.5%, 3.4% grossly wrong; walls right on 41% at 6-13 ft, 26% at 13-30. SAME FOOTAGE: this speaks of depth, not of coverage. It is snow on both sides here, so it is fair for the depth of snow, and tells nothing of the ground under it.
| each replay by itself | HOLDS | BETWEEN | FAILS |
|---|---|---|---|
| log says FINISHED; share of the recording's time with a path | 90% | 60 to 90% | under 60% |
| pictures with raw depth in their own frame | 600 | 300 to 600 | under 300 (6.84's bar) |
| of its grids, in their picture's frame (97% before) | 90% | 70 to 90% | under 70% |
| path, 15 s at a time, in, 50 / 80% | 4 / 8 | to 8 / 16 | over either |
| ground within 6 ft, right; grossly wrong | 65%; 8% at most | between the two | under 50%, or over 15% |
| walls at 6-13 ft, right (NOT TOLD under 2,000 cells) | 30% | 20 to 30% | under 20% |
THE WORD: the worst of its lines; NOT TOLD in the wall line alone does not lower it. HOLDS or BETWEEN: it is read on. FAILS: replayed ONCE more by the owner, before the look, the edges or anything else of the first is read; that one counts instead, and that it was the second go is said beside its word. Fails again: that capture is left, said so, and the other goes on alone.
The numbers of this table are CHOSEN HERE, by the readings named; nothing was tried on a replay.

#### (4) STEP B, FIRST: WHERE IT STANDS ON THE MAP
THE PROOF THAT IS RESERVED. Each replay is a lost walk whose true place is known: the only two there are. photo_place.py's look is asked of each ONCE.
1. THE LOOK: `later graph=ln1 new=bends`, SIFT alone, asked of the replay, the six standing where ln1 has them, neither replay standing for the other. ITS STREET VIEW TRAIL IS HIDDEN (the look's own arm "its trail hidden"). No number of 6.75 to 6.81 moves. ln1 has no place for it, so the tool says "asked, and not judged"; the new reader judges.
2. TWO ARMS, both printed. PLAIN: the look as it is. SHAPE: with "the shape bears it out" as second witness for the guard that asks for a trail. With its trail hidden that guard meets it by design, as it met the four first-lot walks it refused (6.81). DOES A REPLAY HAVE A TRAIL OF ITS OWN? NOT KNOWN. The page takes no live GPS in a replay; but the look reads the Street View readings (live.json geoTrail), and the code keeps those in a replay too, if ARCore gives any from a recording. How many there are is counted, and if there are any the arm with the trail heard is told beside, in no word. The SHAPE arm is asked only if its own print on the old walks came out GO BEFORE these two were opened; and then it is the arm that counts. Else PLAIN counts, and SHAPE waits for another walk: a proof opened is a proof spent. SO THAT PRINT IS READ BEFORE THE REPLAYS ARE PUT TO THE LOOK, or given up for them.
3. JUDGED by the video's cameras, brought to the map by the twin's tie (its doubt 1.5 in, 6.19; the twin's own bend under 5 in rms, 6.10), at spots 10 ft apart, where the video is a yardstick ((3) 3). NOTHING TAKEN OUT; the same with one turn and shift taken out is printed beside.
| | GO | STOP | else |
|---|---|---|---|
| of its walking that could be judged, placed | half | | BETWEEN |
| off, middle | 15 in | over 3 ft | BETWEEN |
| within 3 ft | 95 in 100 | any 50 ft in a row over 3 ft, or 20 ft over 8 ft | BETWEEN |
| what it says of its own doubt | holds its true 95 in 100 | | BETWEEN |
| its size (against the app's own only: no proof) | within 2% | | BETWEEN |
| the same look asked of the FIRST lot's walks | refused | placed, any of it | |
   REFUSED WHOLE is no STOP: it is "not found", and reach is what is wanting, as on both lots. NOT TOLD: under 300 ft of walking judged. Half of ITS WALKING THAT COULD BE JUDGED is the bar; the share of all its walking is printed beside, for some of capture 2 can not be judged. For the look as a whole: GO wants both. One GO and the other not found: "GO, ON ONE OF TWO", which opens 4 and nothing more. ONE STOP IS A STOP. (The bars are 6.75's and 6.80 D's.)
4. A GO here says the look may be put before the update's own road, `lay start=live new=join+photoplace` (LAY_DRY=1), which must then lay the replay with no walk of the six moved over 6 in. It does not switch it on.
SPECULATION: snow against no snow is the hard part. 1,092 of 3,904 photos of the five no-snow walks (28%) found a camera among the captures' frames (6.11; its 1,219 of 4,461 has a replay of one of the five in it, the same footage twice), so the marks do carry over in part. Pair by pair by SIFT it was never tried (6.78). If SIFT finds nothing the same is asked with XFeat, printed beside, in no word: its licence is open.
5. IF IT IS NOT FOUND, OR ONLY IN PART: THE PRINT PLACED BY THE VIDEO. Windows as the laying has them, each turned, shifted and raised as one by the video's cameras through the tie. What is borrowed is that and no more: the steadiness inside a window, the pointing, the depth, the names and the size stay the app's. A window the video is no yardstick for is NOT LAID.
   ITS LINES ARE A BENCH PRINT. They never go to a map, a home, a record or the reference; they never bear out a line that goes there; the run's name begins with `vp`, and its file says so inside. The reason is the rule of 2026-12-17 read backwards: the live app will never have a video solve, so a line that needs one shows what a WELL PLACED walk could give, and not what the app gives.
6. So Step B is read by whichever stands: BY PHOTOS (the walk's lines are the app's own) or VP (a print). Never mixed in one count. If one replay is BY PHOTOS and the other VP, three runs: the first, the second, and both as VP.

#### (5) STEP B, SECOND: THE ROOF EDGES
1. FIRST the six walks alone, with ecn's own words (`undersides carry=yes made=nv1 graph=ln1 clean=c2 tie=tln stands=1798409126535`), by the commit to be used: it must give ecn's edges again, place for place (to an inch). If not, STOP AND MEND, nothing is read.
2. THEN the same with the replays in the pool. 6.84 and 6.85 as they stand: no reach, bar, height or word moved. The walls asked are the SAME held walls, made of the six (nv1): the replays make no wall here and no ground. The tool sets each walk's heights on one zero by its own ground (eaves.py), and theirs is snow: under an inch on most of the lot (this file's table of what the twin can judge), so their lines would come out that much LOW, and more if they stood by the pile. Not corrected (nothing is changed); told by 7.
3. EACH REPLAY'S OWN WORD, by 6.84's and 6.85's tables (`stands=` its id): GO, STOP, BETWEEN, NOT TOLD, letter for letter. Of the twin's gutter line: SAME FOOTAGE, and under VP the same cameras too, so it is printed and can neither lift nor sink a word. A replay whose own word is STOP gives no foot to 4; the table there is then read of the other alone, and any GO is said to be one walk's, with one thrown out before it.
4. WHAT IT ADDS, the number this section is for. The feet asked: the second lot's held wall that has no edge by 6.84, A or B today: 169 of 251 ft in N's run; of them 99 with four good looks (6.85 (15), 6.88). NEW is a foot of these where a roof edge now stands in which a replay has a share, by 6.84, A or B, each foot once. Feet that 6.88 (19) calls LINE THERE ALREADY or WRONG WALL are counted apart, never as new (WRONG WALL as the launch word wrong= names them; unnamed, the 12 ft of stretches 11, 12, 14 and 15 stand apart). SO ARE FEET THAT STAND ONLY BECAUSE TWO WALKS AGREE, WHERE THE TWO ARE THE TWO REPLAYS: placed by the video they share one frame's error ((1)), so their agreeing says the edge is there and not where. A replay's own feet of roof edge that stand over no held wall of the six are told beside, in no word.
| both replays in the pool | GO | STOP | else |
|---|---|---|---|
| new ft (6.88's and 6.89's bar) | 15 | under 6, where 40 ft or more of the 169 were asked by the replays | BETWEEN |
| with the replays' windows moved 6 ft as one, new ft (four ways, aslant of the walls so that none slides along its own; the mean) | a third of it at most | two thirds or more | BETWEEN |
| replay lines against the six walks' own lines at the same feet: out; high, in (50 / 80%), on 15 ft or more | 8 / 14; 6 / 12 | middle over 18, either | BETWEEN; NOT TOLD under 15 ft |
| ft the six had, lost with the replays in | a tenth at most | a quarter or more | BETWEEN |
| 6.84's and 6.85's own nulls (photos moved, walls moved, kinked) | as there | as there | as there |
   NOT TOLD: neither replay passed Step A, or the feet of the 169 that have four looks or more from the replays are under 40. THE WORD: STOP if any line stops; GO if all go; else BETWEEN. If one replay gives them alone, it is named. The first row counts more photos than the six walks had, and more photos give more chances to be wrong: that is what the second row is for, and a GO of the first without the second is none.
5. IS IT THESE WALKS, OR ANY WALK MORE? Each of the six is left out in turn and put back: how many ft with no edge before it came does it bring? Printed beside the new ft, for each replay in the same way. In no word: it says what the next walk is worth.
6. SPLIT BY WHAT THE PHOTOS SHOWED (6.88 (19)): new ft at PLAIN EAVE, at RUNS ON OVER IT, at feet lost for low looks (36 ft) or for how they were looked at (12 ft). If RUNS ON OVER IT feet come in number, look twice: more looks should not mend them ((19): "no number of looks and no bar mends it").
7. SNOW. The middle of (replay less the six) in height and in out is printed with its sign. A snow cap or a full gutter would raise the edge or push it out; the snow underfoot would lower it; the tie could do either. Which, this can not tell. It is not taken out of anything.
8. After this the two are no longer unread FOR ROOF EDGES. 6.89 (12) lets its own rule be asked "of the next walk nobody has looked at", and 6.90's row by row too: they may use these, by commits made BEFORE (5) 2 is run, each its own word, none tuned by another's.

#### (6) STEP C: TRUNKS, A RULE TO BE WRITTEN LATER
Nothing of trunks is read, counted or printed of the replays till then: they stay unread for it. The rule is written and committed before. What it must hold:
  - 6.86 (10)'s next idea: a lower bar with a second witness that is no stripe (the depth at that distance: something there at 91% of 22 askings against 21% beside).
  - Its judges are the six walks, by the walk left out. The twin's uprights only for PLACE and thickness: same footage, so "the twin has it too" is no proof it was found by the AR, and "the twin has none" no fault.
  - N stays the one proof of the stripes on a no-snow day; a replay is a second, on snow. White ground behind a stem is another picture than leaf litter, for better or worse: NOT KNOWN.
  - Bare trees on all eight walks: one season, fair to one another.
  - Under VP a trunk is a bench print too, as (4) 5.

#### (7) WHAT THE LIVE MAP WOULD NEED, EVEN AFTER A GO ON EVERY LINE. None of it is part of this
1. The lines must have been made BY PHOTOS. A GO by VP moves nothing live: it says "place such walks and it is worth 15 ft", and sends the work to the placing.
2. afterplan.js planOf: let in, behind a switch that is off, a replay whose capture has no points of its own; ONE for each capture; never a replay of a walk that is itself in the pool. PLACE_RULE counted up. The pool holds 10; six and two fit.
3. The placing by photos and `join` are both off today. They would have to be on, by their own words.
4. ITS GROUND STAYS OUT of walk-ground.js, the lidar check, the reference and the cover, by a mark on the walk ("snow"), set by a person. No live step tells snow from ground today, and the names have no use of it yet (CLAUDE.md, 2026-12-04). Points low down at walls and stems stand on snow too, under an inch on most of the lot and 3-4 in at a pile.
5. The feet shown to the owner before it is live.
6. COST FOR A NEW WALK: roof edges 77 s of the free runner with the nulls, under a cent (6.85). The look by photos some 25 min with SIFT alone, only for a walk the update could not place (6.81), beside the ballpark of 10 cents. A capture and its replay is a way of developing, not of the app: 5 to 6.5 GB a walk is nothing a user would send.
Were the lidar ten years old and wrong here: nothing would be thrown away. No line of this asks it; 6.84 takes from it one zero for the heights.

#### (8) WHAT IT CANNOT TELL
- Anything of the first lot (52 of the 186 ft at stake there).
- Whether a true walk with the phone held as a user holds it does as well: these two were walked for a video, the second one to look high on purpose.
- Capture 2 from 6:00 to 15:00, unless its photos place it; then its place there is unproved.
- Size; the coverage of the twin; an error of ARCore's depth that all walks share (6.84 (5)).
- What the 1080 wide pictures are worth.

#### (9) THE RUNS AND THE COST
Two replays on the phone; `pack` for two; the names on the free runner; `later` twice, and twice more against the first lot (some 25 min each, N took that); `lay` dry if found; `undersides` for the six again, then with the replays (some minutes). All GitHub, free. NO MODAL: the video's cameras are kept, nothing is solved again.
Public log: counts, feet, inches, minutes, walk ids. The cameras, the onref files and the pictures stay in the private bucket.
SELF-TESTS FIRST, made-up: a clock 0.3 s out and one that slips midway are told; a replay placed 4 ft wrong over 60 ft is a STOP; a replay that is a copy of one of the six counts as no second walk; a foot that stands by the two replays alone is counted apart; a replay with a Street View trail gives the same word as one without; a `vp` file is refused by the laying, by surfaces and by the update; the six alone come out as before to the byte.

#### (10) WHAT IS LIKELY (SPECULATION, by reasoning; the cameras' paths are private and were not looked at)
- STEP A: the replays hold, three in four each. One did with pictures and depth, at full resolution, for a minute only; 20 min has not been tried.
- THE LOOK BY PHOTOS finds one or both for half their walking: one in four. Its trail hidden, no corners, snow, and it was short of reach on walks without snow (38% of the second lot's walking with SIFT alone). Wrong by over 3 ft: unlikely; it never was yet. So (5) will most likely be read as VP.
- HOW MANY NEW LOOKS. About 2,000 to 2,200 pictures beside the six walks' about 4,350: half as many again. In use they are fewer: 9 of capture 2's 24 min fall out under VP, and what is left is some 1,750. An edge needs the wall within 26 ft and the phone looking up at it.
  Capture 1 was walked for the whole lot; its cloud holds almost nothing 20 ft and more over the camera, so its looks at eaves are mostly level or low. Capture 2: "I angled the camera much higher on average, to get better looks at trees and buildings", and "walk past, then look backwards again at it. Which I did quite a few times" (the owner, 2026-12-22 and 21). That is just what a missed foot lacks, two spells and steep looks. But some of its roof looks were "somewhat distant" and the place "woodsy" (2026-12-22): likely past 26 ft.
- SO, OF THE 99 FT: by the shares of 6.88 (19) (both lots together, so only a hint: 56 of 155 RUNS ON OVER IT, 37 PLAIN EAVE, 30 LINE THERE, 19 WRONG WALL) about 24 ft are of the kind more looks may mend, 36 are not, 31 are the count's or no wall of that place. Of the 48 ft lost for low or poor looks a high-held walk could mend some. If four or more good new looks fall on half of those and half of them give a line: 6 + 12, some 10 to 20 ft new.
- THE WORD: BETWEEN the likeliest (one in two), GO one in four, STOP or NOT TOLD one in four.
WHY IT IS WORTH IT ALL THE SAME: it costs the owner some 45 min of the phone lying on its charger, and no walking; it gives the placing the only proof it can have; and a STOP on 40 ft or more asked says that LOOKS are not what is wanting, which closes the question no finder on the old walks could close.

#### (11) HOW THE TEXT IS READ WHERE IT LEAVES ROOM (written 2026-12-29 with the build, before any replay was made; no bar moved)
THE BUILD: scan/tools/replay_read.py (cameras, step A, the placing, the vp print), replay_names.py and replay-names.sh (names, small pictures), eave_replays.py (the edges), tasks `replays` and `names`, all with made-up yards. A "video-placed" file is refused by the laying, walk_graph.py, surfaces.py, the mover and the store. Three wordings above were set right by the build: they are marked by what stands there now (a replay's feet over no held wall; WRONG WALL by the launch word; "to an inch").
Step A and the placing:
1. The clock is fitted 15 s at a time, a turn and a shift each, by the keys' ft. The video's cameras are fetched once from where the solve keeps them (a download from Modal's store: no machine is run there, nothing is solved again).
2. FINISHED is read from the walk's own summary (and the app not left), or said by finished=yes|no; else that line is NOT TOLD.
3. The path is by the pictures' ft; the same by the page's clock is printed beside.
4. Ground = cells the phone names ground, by the phone's own distance; walls = what the ray meets in the twin, by true distance; raw depth, sure 0.3 or more.
5. The BENT placing is judged, its trail hidden. Under 300 ft it is NOT TOLD even where a STOP would stand. "Its own doubt" = the doubt it gives its windows against its true 95%.
6. A pair of words for the two replays that (4) does not name reads BETWEEN; the first lot not asked is NOT TOLD.
7. A replay whose step A is FAILS, VOID or NOT TOLD is neither judged nor placed, nor two replays of one capture. eave_replays.py does not read step A's word: one that failed is not to be named to it.
8. The arm SHAPE can not be asked yet: it is a second commit, only after 6.91's GO.
The edges:
9. "Asked by the replays" = 6.85's own could-ask rule (four climbing looks).
10. One replay BY PHOTOS and one VP: NEW is read in each of the three runs, never added up.
11. A replay with a STOP of its own is thrown out whole. A carried foot stands "by the two replays alone" when both its ends rest on them alone.
12. "Lost" is of the feet in N's own run. The nulls are the worst of the thirds. Leaving a walk out changes the base it is counted against, and is printed so.
13. With 0 new ft the second row is NOT TOLD. Any new foot at RUNS ON OVER IT prints "look twice".
14. wrong= IS LEFT UNNAMED: which word the eye gave each of the four stretches is not on record by stretch, and it is not made up now. All 12 ft stand apart, never new. That can only take from a GO.
15. If the replays stand in a laying of their own and the six in ln1, whatever that laying moved the six by is in the "out" line, and is said beside it.
THE RUNS, workflow S12, free: cameras once; then for each replay `pack`, step A, `names`; the look only after 6.91's print is read; the judge; a dry laying if found, else the vp print; the edges.

### 6.93 THE HEIGHT A PLACE IS TRIED AT: a live fault of the shape matching on a lot that slopes (found and written 2026-12-29, the rule BEFORE any run of the mend on a real walk)
HOW IT WAS FOUND. 6.91 (13) left a question: 1796846156385's second stretch, 295 ft, in the right place by its photos, agreed with the others' shape in 11% of 380 squares. Read by scan/tools/stretch-why.mjs (S12 bears why=yes: every stretch
against every other walk; and why=yes placed=: the place and the height told apart). Runs wy2 52546843734, wz2 52548387961 (second lot), wy1 52547725448, wz1 52549360893 (first).
#### (1) WHAT IT IS (HARD)
  - NOT THE MAP. Where the graph has that stretch 49 to 52% of the squares agree, and 49% where its photos have it, 1.7 ft from there, WHEN IT IS GIVEN THE GRAPH'S HEIGHT (the graph left that stretch where it was, so it is no strong witness of the place; the photos are); its ground then lies 0.0 ft over the others' in the middle (-0.6 to 0.5, 323 squares).
  - THE MATCHER PUT IT 6.2 AND 6.3 FT TOO HIGH (its two windows of seven that matched). In the first stretch of the same walk two windows of 16 lie 8.1 and 2.7 ft too low; of 1796247961444's third six of 24 lie 3.3 to 6.4 too low. In all 10 of the 100 windows
    matched on the second lot (four walks) are over 2 ft from the graph in height, all in stretches whose photos put them within 2 ft of the graph on the level. On the first lot, which slopes less, some lie 1.6 to 2.6 ft off.
  - THE CAUSE, BY READING: walkref.js shapeFix looks for a place on the level, then makes it good in 3D from ONE first height, `tz0`: the middle of ALL the reference's ground less the middle of this walk's. Where the lot slopes that is wrong by as much as
    the ground here lies over or under the yard's middle. The refining looks 1.5 m (5 ft) at most, so past that it takes hold of whatever is there.
  - IT IS LIVE: the phone's fix on the earlier walks (ref-worker.js), the end of a walk, S4's placing of a new walk by the reference (twin-onref.mjs), reference-build.mjs. And the witness of 6.91.
  - WHAT IT COST THE WITNESS: 6.91 (13)'s "11%" and at least part of its refusals were of the height, not of the place. The stretch rule refused a right stretch.
FOUND BESIDE IT (HARD): on lv11 the first lot's 1795898565063, part 2, agrees with the others in 15% of 1,177 squares, its ground 5 to 6 ft over theirs, while those agree with each other in 60 to 75% there. It is the part of 6.30, 6.64: known to be out of place,
left where it was. The laid ground sets it apart. THE PHONE'S REFERENCE DOES NOT: reference-laid.mjs leaves such parts out only with the word `join`, which is off. To be looked into next.
#### (2) THE MEND (word nearheight; walkref.js NEAR_HEIGHT, off)
Each place tried gets its own first height: the reference's ground, square metre by square metre, where THAT place puts this walk's ground, less the walk's own; the middle of it. Fewer than 30 such points: as before. Nothing else changes: the same places tried, the same
refining, the same gates. No lidar in it, and no number tuned.
#### (3) THE RULE, WRITTEN BEFORE ANY RUN (scan/tools/near-height.mjs, S12 bears why=height; both lots; the graph's laying judges: ln1 on the second, lv11 on the first)
Each laid walk is taken out and matched to the others' shape as it was and with the mend: A. a stretch at a time held by its corners, as S4 does; B. the walk so far at every tenth of it, held by its last corner, as the phone does; C. the same with no corner;
D. walks of the other lot, no corner, at each quarter. RIGHT: within 3 ft on the level and 1.5 ft in height of where the graph has it; what the graph left where it was judges nothing.
IT GOES LIVE WHEN, on EACH lot: 1. in A, B and C no fewer are right and no more are wrong (in place or in height); 2. of those both have in place, no farther off on the level by over 0.5 in at 50 in 100 or 1 in at 80; 3. no more fixes given in D;
4. no more than a tenth more time. AND on the second lot 5. in A at least one in twenty more of all the stretches asked are right. Anything else: it stays off, and is said so.
MIND: the graph's own places were started from matches like these (then moved by photos), so it is no stranger to either way; its heights come of the photos' ties and the ground both saw.
HOW IT IS ASKED, MADE PLAIN BEFORE ANY RUN (the judge gone over 2026-12-29; no bar moved):
  - "All the stretches asked" in 5 is all of them, those the graph is silent on too. Silent is silent whether a fix came or not. Mind that 1796846156385's second stretch, where this began, was left where it was on ln1: it judges nothing here.
  - A walk with no corners that agree is not asked in A, for S4 leaves such a walk. In B the corner is the last one marked, good or bad, as on the phone. A walk the graph did not lay with the others is neither asked nor in the shape.
  - The time is each process's own work, and which way goes first takes turns, so that neither pays for the other's start. It is of A, B and C together. Making the reference is in neither.
  - A walk is a process, four at a time: a whole fix on a lot of 130 by 90 m took some 17 s here and a walk asks 40 of them, some two hours or more on one core of the job's 5 h 40 min.
  - Unlike the phone: its reference is filled out from the one before and lies by its own P; it uses a fix only when two in a row are alike; it asks nothing with no corner under 200 ft walked, and holds that by GPS where it has it. All the same for both
    ways; so C's first tenths and its wrong fixes are harder on both than what a walker meets.
  - S4 takes only the turn, shift and size of a stretch into the maps, not its height. The height counts there by what it does to the match, and in the reference a walk's end adds to.
  - TOLD BESIDE, IN NO WORD (E): the same stretches held by corners marked 20 ft off. The gates of a HELD stretch (12% and 5%) never told a wrong place from a right one on flat ground; on made-up slopes the wrong height had been refusing some by accident
    (19 of 53 taken as it was, 32 with the mend; on level yards 27 of 29 either way). What stands against a wrong corner is the corners agreeing (goodPart), not these gates. If E shows it on real walks, the cure is to ask a held stretch what both looked at (spokenFor), a step of its own.
  - `together=` reads the second lot's run first; the other order, two runs of different code, or a walk twice is VOID.
THE MEND ATTACKED ON MADE-UP YARDS BEFORE ANY RUN (six kinds, some 80 of them): off, the same to the byte in 72 asks; on, not one right placing lost, on the sloped ones right 21 -> 49, 19 -> 48 and 18 -> 46 of 49 (held, by a corner, none); another yard with no corner taken 9 -> 11 of 53,
one of them (stairs, all sharing one long wall) 1 -> 5 of 12; placeByShape's own bar let none through. Keeping the better of the two heights did no better. A reference changed in place after a first match would be read with its old ground: nothing does that today.
#### (4) WHAT FOLLOWS WHEN IT GOES LIVE
The witness of 6.91 uses the same function, so its word is of the old one. ITS TWO RUNS ARE MADE AGAIN WITH THE MEND, WHOLE, NULLS TOO, BY ITS OWN BARS (6.91 (5), none moved), before any replay is opened: a wrong place gets a right height as well now, and may read better for it.
If a row fails there, the arm SHAPE is asked with the height as it was (TUNE_OLD=nearheight) and this is said beside it. The laid maps do not move: a walk laid before starts where it was laid.
SPECULATION: on the second lot, steep and wooded, this may be a part of why the phone's fix on the earlier walks came late or not at all, and of the owner's "shape matching between walks... is weaker than it could be" (2026-12-25). B and C will say.
#### (5) A SECOND FAULT OF THE SAME KIND, FOUND BY THE CHECK OF THE FIRST (2026-12-29; refkeep.js updateRef; mended, by a made-up yard; no switch, a plain fault)
A walk added to the phone's reference WHOLE (its corners do not agree and its shape alone was matched, or too few of its stretches matched) went in with its heights as walked: over where its phone began. So it lay as far over or under the first walk as its phone had begun higher or
lower: the yard twice, and nothing of the first confirmed (made-up yard, the phone begun 4.3 ft higher: 1.30 m apart; now one ground, over nine points in ten confirmed). Now it is set by the ground both saw (the middle; under 30 points in common, as before). The stretch-by-stretch
way had its height already. WHERE IT COUNTED: a map's second and third walks, until S4 lays the walks together and makes the phone's reference anew. On the owner's two lots the reference comes of the laid walks, so nothing there is known to have come of it (not looked up).
#### (6) THE SECOND LOT READ: DOES NOT PASS AS WRITTEN, BY ONE FIX (nh2 52562981720, 2026-12-29; HARD)
| second lot, as it was -> by the ground there | right | in place, height wrong | over 3 ft off | no fix | silent |
|---|---|---|---|---|---|
| A. a stretch at a time, 185 | 122 -> 147 | 11 -> 0 | 10 -> 10 | 18 -> 4 | 24 |
| B. the whole so far, a corner, 50 | 37 -> 36 | 0 | 4 -> 4 | 1 -> 2 | 8 |
| C. the same, no corner, 50 | 38 -> 38 | 0 | 4 -> 4 | 0 | 8 |
Off on the level where both are in place: A 9.2 / 17.7 -> 8.8 / 16.0 in, B 8.2 / 12.2 -> 8.2 / 11.8, C 8.7 / 12.2 -> 7.8 / 11.8. D: 0 of 12 either way. Time the same. E: with every corner 20 ft off, 151 -> 175 of 185 stretches are taken: those gates never refused a wrong corner to speak of.
ROW 1 FAILS IN B: one fix of 1796846156385 is no longer given. So THE WORD AS WRITTEN IN (3) DOES NOT GO LIVE, whatever the first lot says. And (4)'s SPECULATION IS REFUTED: the phone's whole-walk fix was never wrong in height here; the fault was the stretches' alone.
#### (7) A NARROWER ONE, WRITTEN BEFORE THE FIRST LOT IS READ (nh1 52563121401 is under way and unseen)
THE MEND IN THE STRETCH MATCH ALONE (refkeep.js placeOnShape and what it calls; the phone's whole-walk fix, the search for a place and every other caller as before). By reading, that is where the fault can be: a whole walk's ground has about the yard's own middle, a stretch's has not.
It was thought of with the second lot's numbers in hand, so THE SECOND LOT PROVES NOTHING MORE FOR IT; the first lot, unseen, judges it: IT GOES LIVE WHEN on the first lot row A holds as (3) has it (1: no fewer right, no more wrong; 2: no farther off on the level by over 0.5 in / 1 in; 4: time), and with
the switch so narrowed B, C and D are the same to the byte as today. Then (4) as written: 6.91's two runs again with it, by their own bars, before any replay is opened. If the first lot's row A fails, nothing goes live.
AS BUILT (before the first lot was read): walkref.js NEAR_STRETCH, word nearstretch, off; placeOnShape alone says `stretch: true` to shapeFix. Shown on a made-up hillside: a stretch is matched the same by nearheight and nearstretch, any other match is the same as today; TUNE_OLD=nearheight turns both back.
So row A of nh1 is this mend's own row. Whoever puts a stretch on a shape gets it: the map's update (twin-onref.mjs), the phone at a walk's end (ref-worker.js), and the witness of 6.91.
#### (8) THE FIRST LOT READ: (7) PASSES, AND THE MEND OF A STRETCH IS LIVE (nh1 52563121401, 2026-12-29; NEAR_STRETCH = true; HARD)
| first lot, five walks, as it was -> by the ground there | right | in place, height wrong | over 3 ft off | no fix | silent |
|---|---|---|---|---|---|
| A. a stretch at a time, 98 | 54 -> 61 | 7 -> 0 | 5 -> 5 | 2 -> 2 | 30 |
| B. the whole so far, a corner, 50 | 30 -> 31 | 1 -> 0 | 5 -> 5 | 4 -> 4 | 10 |
| C. the same, no corner, 50 | 31 -> 32 | 0 | 5 -> 5 | 4 -> 3 | 10 |
Off on the level where both are in place, A: 7.2 / 13.6 -> 6.6 / 12.4 in. D: 0 of 12. Time one part in a hundred more. E: 55 of 98 either way. ROW A HOLDS, so (7) is met. (The mend for the whole walk would have passed here too; it fell on the second lot by one fix and STAYS OFF.)
WHAT IT CHANGES: stretches put on the earlier walks' shape at their true height, on both lots together 176 -> 208 of 283 right and 18 -> 0 wrong in height. It counts where a new walk is first placed in the nightly update, and in what the phone adds to its reference at a walk's end. It does NOT change the phone's fix while walking.
COST A WALK: none to speak of (a few ms on the phone).
OPEN: a stretch held by WRONG corners is let in more often on the sloped lot (E: 151 -> 175 of 185). Only the corners agreeing with each other stand against that. A step of its own if it is ever seen.
#### (9) THE WITNESS OF 6.91 ASKED AGAIN WITH THE MEND: STILL GO, EVERY ROW (br4 52572962555, br5 52578391813, brx 52580489252, 2026-12-29; same words, same bars; HARD)
The four: 3 borne out (4 before), GO asks three; N's 309 ft borne out; moved and turned 0 of 140, with the right place hidden 0 of 140; one stretch moved 0 of 120; another lot's walks 0 of 14 whole, 0 of 62 pieces. The shares moved by 0 to 2 points (51, 53, 52, 63, N 57%). So the arm SHAPE is asked of the replays with the height mended.
THE ONE LOST: 1795556910374, still 51%, now refused for another place at 46% (41 before; six points are asked, it had ten). THAT OTHER PLACE IS ITS OWN, within 6 ft and 12 degrees: any place farther off than both gets 36%. So the lead refused a right place for its own neighbour. And the lead has held back nothing yet: with no other place asked, 42% and the 3 ft alone
let 0 of the 140 by, in both runs. NO BAR IS MOVED FOR IT. Written here BEFORE a replay is opened: when a replay is refused so, "for a place within 6 ft and 12 degrees of its own" is said beside the refusal, and the refusal stands.

### 6.94 A STRETCH THE PHOTOS NEVER TIED AND THE OTHER WALKS SAY NO TO (2026-12-29; the rule is written before it is built)
#### (1) WHAT IS WRONG (wl1, bears why=yes graph=live, the first lot; HARD)
In the LIVE maps the first lot's 1795898565063, second stretch (nine minutes), agrees with the other walks in 16% of 1,120 squares; every other stretch told on 200 squares or more in 41 to 63%. No other walk bears it out (11 to 21%), and those agree with each other in 39 to 74% in the same squares. Its ground
is 5 to 6 ft over theirs. The laying found no photo ties for it and left it where its corners put it (6.30). Its GROUND has been held by itself since 6.30; its walls, plants, upright things and its share of THE PHONE'S REFERENCE have not: they go in as if it stood right.
#### (2) THE STEP (word `apart`, off)
After the walks are laid and before anything is moved, each part of a laid walk (from one break of the phone's tracking to the next) that THE LAYING LEFT LOOSE (no photo tied it: sd null) is asked by the shape of all the other walks where they lie. It says no: under TOLD_NO (30%) agree, of SAID_OF (150) squares or more that both
looked at. (Both numbers are twin-onref.mjs's own since 6.69, not chosen for this.) More than one says no: the worst goes first and the rest are asked again without it. A part that says no HAS NO PLACE in this update (`none`, as a stretch nothing placed has had since 6.69): no layer and no reference takes it. Nothing is deleted: the walk keeps it, its corners' place is
kept beside it, and the next update asks again, from that place, with whatever new walks there are. A part the photos tied is never asked, whatever the shape says; nor one the others hardly looked at. THE LIDAR IS NOT READ.
AGAINST THE OWNER'S RULE (2026-12-25) IT READS SO: nothing a walk saw WELL is dropped for the lidar's sake; what is left out is a part whose PLACE nothing vouches for and every other walk speaks against.
#### (3) WHEN IT GOES LIVE (both lots, the walks where the live maps have them)
1. No part tied by photos, and no part with 40% or more, is ever taken. 2. The phone's fix for the lot's other walks on the reference without it (near-height.mjs's B and C, the walk itself left out): no fewer right, no more wrong, no farther off on the level by over 0.5 in at 50 in 100 or 1 in at 80, on each lot. 3. A lot with no such part: the maps the same to the byte.
4. Told, in no word: of what goes out of each layer (walls, plants, upright things), how much another walk also saw, how much it alone had. 5. An update a night later finds the walk's own place for it again (made-up yard), and lays it when a new walk ties it.
#### (4) AS BUILT (2026-12-29; word `apart`, OFF by the APART line of lay-walks.sh; judged on no real walk yet)
THE TOOL is scan/tools/apart.mjs, run by lay-walks.sh as it ends (`--write`), after the laying's own file for the next night (onref-laid.json) is kept and before the phone's reference is made and S4 moves the walks. It runs on a night the laying takes nothing as well, for then too each walk goes where an earlier night laid it. S4 passes the word (new=apart); a failure is a line in the log and the update as today.
THE MARK: `none` and `apart` on the part's own windows, their place and height kept beside them, and one to either side of each break. The corners' own fit (fallback) is put by with it, for readers place a moment with no window by that. onref-laid.json is never marked, so the next night starts as it does today. `--lift` gives the file back to the byte.
FOUND ON THE WAY, two places where the part would have come back. (a) twin-onref.mjs nearestOf forgot `none` on a window that also has a height; no file had one, now it is minded. (b) The reference fills what it lacks from the one before it (reference-laid.mjs filledFrom), which holds the part's points: `send` now takes nothing of the old one within a foot of where a marked part stood.
READINGS CHOSEN. "All the other walks where they lie": every other LAID walk over the same height, one kept out of the reference too (a walk not laid stands over another zero), by stretch-why.mjs's own reading, the one that gave the 16%. "Left loose": every window of the part null; one tied window and it is not asked. A window within a yard of a break counts for the side it is like. A walk with nothing tied is not asked. "The lot's other walks" of row 2: all but the one a part goes from.
THE BENCH: `bears why=apart graph=<lay run | live>`, then `why=apart together=<second lot's run>+<first lot's>`: each loose part's share, which go, B and C with and without them and the word of rows 1 and 2; what goes and how much another walk has within a foot, by what the phone named it (building; plant or tree; other upright thing). A lot with no such part says so and passes row 3.
SHOWN ON MADE-UP YARDS (scan/test/apart.test.js, in npm test): a part 5 ft up and 8 ft beside is marked, one that stands right or is tied is not touched; the move leaves it no place and the rest where it was; the reference has none of it and does not fill it back; the next night the same again, and with photos that tie it, it is laid and not asked (row 5); a failure, the word off and a lot with no such part: the same files as without the step.
AND ONCE, BY HAND: walk_graph.py's own made-up lot over three nights (left loose 57 in up: marked, marked again, then laid to 2 in when its ties came); the sky, the plants, the walls and ground and the roof edges run on walks so marked. Off, the step and the move against the code before it: the same to the byte.
ATTACKED BEFORE IT WAS JUDGED (2026-12-29 and 30, made-up yards; what changed). (a) A RIGHT PART WENT FOR A WRONG ONE'S WORD: where two loose parts lie on ground nobody else walked, one right and one wrong, each says no to the other by the same share, and the first in the list went.
Now a part goes only if what something TIED of the other walks says no to it too, alone, by the same two numbers (30%, 150 squares); the first asking is as (2) has it. It can only leave more where it is, never take more: a reading added to (2). Of 40 such pairs none goes now. (b) A part of a few feet between two breaks was
read as its neighbour's (232 of 4,756 loose parts, of 4,000 made-up walks, and 141 longer ones): never a tied part taken for loose, but loose ones not asked. Now 1. (c) The walk's size, by which the pictures' depth is cast and the phone's reference sized, was the middle of all its windows, the part that has no place among them: now of
what goes onto the map. (d) eave_carry.py took a walk so marked for one that moved since its solve and carried nothing to it: it reads past the marks. WHAT HELD: 14 made-up lots, laid tonight or on an earlier night or not at all: off, and turned back, every file the same to the byte as the code before; on, the same where nothing says no.
A right part whose yard had changed (every bush elsewhere, all gone, 6 to 24 in of snow) agrees in 73% or more and stays, for the walls stand; one 2 ft beside agrees in 64%. The walls, the ground, the plants and their pool of a walk so marked are those of the same walk with that part cut out of its files.
WHAT IT DOES NOT CATCH: TWO WRONG PARTS THAT LIE ALIKE bear each other out (65 to 77%, with one or two right walks beside them) and both stay, as today. And with the word secondlook (off) a part the photos tied and are not sure of is sd null as well, and would be asked: not to be put on together before that is settled.
NOT DONE: a pin in such a part stays where the map has it (things-laid.mjs finds no place for it and leaves it be). The two labellers were not run on such a walk (they need their models).
COST A WALK: work on our side alone, nothing on the phone: under a second on the made-up lot; 109 s here for eight made-up walks of 370,000 points on a lot of 130 by 90 m, three of seven loose parts going; not yet timed on a real one (the update gives it 20 minutes at the most, and goes on without it).

#### (5) THE RUNS: IT DOES NOT PASS, BY ROW 2 ON THE FIRST LOT. IT STAYS OFF (2026-12-30; ap1 52695251011, ap2 52697363949, together apx 52697518283; graph=live, commit ab05a3c0; HARD)
| | second lot | first lot |
|---|---|---|
| laid; stretches nothing tied | 5; 5 | 5; 2 |
| say no | 0 (the lowest told on enough squares: 45%) | 1795898565063's second, 15% of 902 (14% of 875 with what is tied) |
| 1. none tied, none of 40% and more | MET | MET |
| 2. the phone's fix for the others: with a corner | - | 27 right and 27, 4 wrong and 4: MET; off on the level 8.0 / 17.1 in today, 10.4 / 15.1 without: NOT MET (0.5 in at 50 allowed) |
| 2. with none | - | 29 right and 30, 3 wrong and 3: MET; the same 8.0 / 17.1 and 10.4 / 15.1: NOT MET |
| 3. a lot with none | the same to the byte | - |
4. WHAT WOULD GO of that stretch: buildings 2,874 points, 31% with another walk's within a foot; plants and trees 2,152, 16%; other upright things 716, 18%; not named 2,904, 7%.
No bar is moved. NOT KNOWN, and asked next by `bears why=apart graph=live causes=yes` (scan/tools/apart-why.mjs, a reading, in no rule): why the middle is 2.4 in farther off and the 80 in 100 2 in nearer. It may be the size kept with the reference (the middle of its walks' sizes, that stretch's among them until now), the search's own noise (three nulls: today's reference with the search's squares elsewhere), or a thing that stretch did hold.

THE FIRST READING FOR WHY (apw, first lot, no corner, 40 asks; HARD unless said): the SIZE kept with the reference is the same with that stretch and without (1.0326 or 1.0319, by who is asked): not the cause. Ask by ask the fix stands 2.0 in otherwise in the middle, nearer in 11, farther in 14, on all four walks.
Its three "nulls" SAID NOTHING, a fault of mine: the search lays its squares from the reference's own edge, so a reference moved aside is the same question to the last digit. So the noise is still NOT KNOWN.
ASKED NEXT (apw2, the same words): the same without each OTHER stretch of the other walks, one at a time. HOW IT WILL BE READ, written before it: let d be how much farther off the middle (50 in 100) gets without a stretch. Without the bad one d is 2.4 in. If two or more of the stretches that stand right give d of 2.4 in or more, then row 2's half an inch asked for less than leaving out ANY stretch does, and says nothing of this one: a new rule may be written, for walks not yet seen. If none does, that stretch did hold something, and what is looked for.
EITHER WAY row 2 stands as it was judged, and `apart` stays off for the phone's reference.

#### (6) THE CAUSE LOOKED FOR, AND CLOSED (apw2 52701545054, first lot, no corner; 2026-12-30)
| left out of the reference | standing points | right, today and without | off in the middle / at 80 in 100, in, today and without | ask by ask, in the middle |
|---|---|---|---|---|
| 1795898565063, stretch 2 (the bad one) | 6,967 | 29, 30 of 40 | 8.0 / 17.1, 10.4 / 15.1 | 2.0 |
| 1795898565063, stretch 1 | 5,139 | 29, 27 of 40 | 9.5 / 17.1, 9.9 / 15.4 | 1.3 |
| 1795728472189, stretch 1 | 3,077 | 23, 24 of 30 | 8.0 / 17.6, 10.3 / 16.5 | 0.9 |
| 1795728472189, stretch 2 | 2,463 | 23, 23 of 30 | 8.0 / 17.6, 7.5 / 15.9 | 0.5 |
| 1795807198787 | 2,388 | 23, 24 of 30 | 7.8 / 16.0, 8.3 / 15.3 | 0.7 |
| 1795728070119 | 1,657 | 21, 21 of 30 | 10.5 / 16.0, 9.5 / 15.2 | 0.7 |
| 1795807963134 | 131 | 20, 20 of 30 | 9.5 / 17.1, 8.6 / 16.1 | 0.7 |
BY WHAT WAS WRITTEN BEFORE IT: none of the good ones gives 2.4 in or more (the most 2.3, the others 0.5 and less), so THE BAD STRETCH DID HOLD SOMETHING. A near thing: 2.3 against 2.4, and it is also the largest piece by far.
WHAT IT MAY HOLD (HARD, from wl1 and wy1, read again): it is not a stiff piece put wrong but a BENT one. Its ground lies from 2.6 ft under the others' to 6.7 over, by the place; no one lift and shift brings more than 20 to 29% of the squares to agree with any walk; and 31% of its building points stand within a foot of another walk's as it is. SPECULATION: parts of it are right, and those are what the phone's fix loses.
WHY IT IS NOT PLACED ANEW INSTEAD: that was asked on 2026-12-25 (6.69): over most of its way the others hardly looked, and no place anywhere gets over 35%. The height mend of 6.93 does not change that.
WHERE IT IS LEFT: `apart` stays, OFF, as built. That stretch stays in the first lot's map and in the phone's reference there as it has been, its ground held by itself (6.30). What would mend it is a walk of that lot that crosses where it went. The second lot has none such.

### 6.95 WHILE WALKING, THE PHONE'S PLACE BY ITS LAST STRETCH, HELD BY THE WHOLE WALK (2026-12-30; the rule is written before it is built or run)
#### (1) WHY
The live fix (app.js, ref-worker.js, walkref.js shapeFix) lays ALL the walk so far on the earlier walks' shape as ONE stiff thing, and gives the phone that placing. A walk drifts and jumps as it goes, so one placing can suit most of what was seen and not the spot where the phone is now.
HARD (nh2, nh1; 6.93): asked at each tenth of ten walks, over the last 30 m, today's way (the first of each pair of lines): with a corner 67 right, 10 in the wrong place or height, 5 no fix, 18 where the graph does not say; with none 69, 9, 4, 18. The wrong ones are those of three walks (1796674435810; 1795807198787, 1795898565063), the same three with a corner as without; the last is the one of 6.94. In place it stands 8 to 11 in off in the middle, 12 to 13 at 80 in 100.
SPECULATION, for the run to say: that the wrong ones are drift within the walk. Not known: they may be the graph's own faults, or one yard's shape fitting twice.
TRIED BEFORE, AND ANOTHER THING: only the last 197 or 98 ft matched with nothing to hold it was worse (SCAN-PLAN, November). Here the whole walk is matched first, as today, and holds it. The walk's end has done so since 2026-11-25 (refkeep.js placeOnShape, T0); the page has never.
#### (2) THE STEP (word `laststretch`, off)
After the whole walk's match is ok, the points seen in the last 60 m walked (twice WIN_M, placeOnShape's own stretch) are matched again, held to the whole walk's placing with placeOnShape's own numbers (turns a degree apart, no lead asked, its lower gates HELD_GATE and HELD_STAND_GATE, `stretch`). If that is ok it gives the phone's place; if not, today's stands. Two arms of how far it may move: a, 1.5 m and 2 degrees (placeOnShape's for T0); b, 3 m and 4 degrees. No other number is chosen.
THE WHOLE WALK'S PLACING IS KEPT BESIDE IT: at the walk's end it is what holds every stretch (app.js, T0), and there the last stretch's must not take its place. The points already carry how far was walked when they were seen. The corner, the prior, the 200 ft, two alike in a row: as today.
THE LIDAR IS NOT READ. No point of any walk is dropped or moved by this; it is where the phone is drawn and where a thing pinned at that moment goes.
#### (3) THE RUN
Each lot's walks as the graph has them (ln1; lv11), one at a time left out of the shape, at each TWENTIETH of the walk, B (held by the last corner) and C (no corner); the word at the last 30 m as in 6.93: right (within 3 ft and 18 in), wrong, no fix, not said. All with today's switches. Only the whole walk's own answer is worked out once and both arms start from it.
#### (4) WHEN IT GOES LIVE
The arm is chosen on the SECOND lot: more right of B and C together, then fewer wrong, then a. It is judged on both, and the first lot has not chosen it:
1. On each lot, B and C each: no fewer right, no more wrong.
2. A gain worth a change: over both lots, B and C together, 10 more right than today; OR on each lot, of the asks both have in place, 2 in or more nearer at 80 in 100 and no farther in the middle.
3. The turn: of the asks both have in place, the phone's facing is no farther off than today by over half a degree at 80 in 100, on each lot (a short stretch says less of the turn than a long walk, and what is drawn 30 ft away goes by it).
4. It does not shake: between two asks one after another (a twentieth apart) that are both right today, the place it gives one spot of the map moves no more, against what the graph has it move, than today by over 2 in at 80 in 100.
5. Its time is a quarter of the whole match's or less (the same machine).
Told, in no word: of the wrong ones, how far off the whole's placing was and whether a break of the tracking lies before them; how often the last stretch was refused; the same for the last 30 and 90 m; the two alike in a row, so what the page would show.
If row 1 fails on either lot it stays off, whatever the rest says.
#### (5) AS BUILT (2026-12-30; word `laststretch`, OFF by refkeep.js LAST_STRETCH; judged on no real walk yet)
ONE FUNCTION, refkeep.js `fixNow`, asked by the phone's worker (ref-worker.js) and by the bench (scan/tools/last-stretch.mjs). Its answer is the whole walk's own, untouched, and the last stretch's stands beside it as `last`. Off, it hands back the whole match's very object. The page asks and
waits as it did. When it goes live: LAST_STRETCH = true and LAST_ARM the arm chosen, and a scan deploy; the way back is false. No lidar in it.
THE RUNS: `bears why=last graph=ln1` with the second lot's walks, `bears why=last graph=lv11` with the first's, then `bears why=last together=<second's>+<first's>`.
HOW THE TEXT IS READ WHERE IT LEAVES ROOM (before any real walk was asked; no bar moved):
  - HOW FAR IT MAY MOVE: the two numbers bound where it is LOOKED for, as placeOnShape's do. The refining may then go half as far again and 5 degrees more, as at a walk's end (shapeFix's own check): 2.25 m and 7 degrees at the most for a, 4.5 m and 9 for b.
  - THE LAST 60 M: back from the farthest-walked of the points handed over, so the page sends nothing new. A walk shorter than that is matched again all the same. It is NOT cut at a break of the tracking, for (2) does not say so; at the walk's end placeOnShape does cut there.
  - TWO ALIKE IN A ROW is asked of the WHOLE walk's placing, as today: the step changes where the phone is put, never when.
  - "WHERE A THING PINNED AT THAT MOMENT GOES": a pin gets its place on the map at the walk's END, by the last fix there was. Left so, a pin dropped 600 ft back would have gone by what the last 200 ft say. So each placing the phone was given is kept with how far had been walked (locate.js,
    L.prev.near) and a pin goes by the one that stood when it was dropped; one dropped before the first goes by the whole walk's, as today.
  - THE RECORD: every field of L.prev, and the fix kept with the walk, is the whole walk's, so what reads them (the walk's end, updateRef's F, the share said on the screen) reads what it did. Beside each confirmed fix: what the phone was given, and from where on.
  - ROW 1: right and wrong are 6.93's own functions; wrong is over 3 ft off or wrong in height. ROWS 2, 3, 4: B and C of a lot taken together, by lot; "in place" is within 3 ft on the level, as in 6.93's table; "at 80 in 100" is each way's own number over the same asks.
  - ROW 3 is the turn of the placing against the graph's at the middle of the last 30 m walked. ROW 4: the spot is where the graph has the middle of what was seen in the last 30 m at the second of the two asks; how far its place in the walk's own frame moves from one ask to the next, less what the
    graph has it move, on the level, in the phone's metres. ROW 5: each process's own work, by lot, of the asks where the whole match was ok (the only ones the step is asked in).
  - A row with nothing to judge does not pass. VOID: a walk that cannot be had, a walk of the graph that was not named, another graph than ln1 and lv11, the other order, two runs of different code, a walk whose answer is missing. A walk the graph did not lay with the others is passed over, and said.
  - WHAT THE PAGE WOULD SHOW (told): the same twentieths, two alike by walkref.js sameFix at 5 m walked or more, no ask without a corner before 60 m; before the first corner B asks as C does. No GPS in it.
UNLIKE THE PHONE, beside 6.93's list: with no corner but with GPS the page's whole match looks at a sixth of the turns, so there the step costs more beside it than row 5 will say. The points are the twin's, which took more looks than the page's own store did, so the bench's store may be full sooner
than the phone's was (told: at how many asks). C is asked before 200 ft walked too, as in 6.93, which the phone never does; the rows count those, and what they were is told apart.
MADE-UP YARDS (28 by 17 m, 230 m walked, asked B and C; HARD for the yards, nothing for a real walk). Right as today -> a, b; how far off at 80 in 100 of those in place:
| walk | asked | right | wrong | in |
|---|---|---|---|---|
| neither drifts nor jumps | 6 | 6 -> 6, 6 | 0 | 1.0 -> 1.5, 1.5 |
| drifts, 12 ft over the walk | 10 | 4 -> 8, 8 | 4 -> 0, 0 | 29.8 -> 7.2, 7.2 |
| jumps 4 ft at 130 m | 12 | 8 -> 10, 10 | 2 -> 0, 0 | 35.2 -> 29.0, 29.0 |
| on a slope of 15 in 100, neither | 6 | 6 -> 6, 6 | 0 | 1.3 -> 1.4, 1.4 |
| on that slope, drifts 9 ft | 8 | 6 -> 8, 8 | 2 -> 0, 0 | 31.6 -> 5.1, 5.1 |
  - Its time: 9 to 12 in 100 of the whole match's. A and b came out alike here; after a bigger jump they do not (below).
  - AFTER A JUMP, for the 60 m that hold both sides of it, it gains little and THE FACING GETS WORSE (1.1 -> 2.7 degrees at 80 in 100), and a spot moves more between two asks (1.9 -> 8.7 in; over all ten asks a kind 34.8 -> 31.1). That may cost rows 3 and 4 on real walks.
  - Where the whole walk is refused there is nothing to hold it, and it helps nothing: a drift half as large again as the one above was refused at every ask. So "no fix" stays as it is.
  - Along 62 m of bare fence, walked true, it slides a little: 0 to 2 in off by the whole walk, 4 to 8 by its last stretch (three yards, either arm).
ATTACKED BEFORE ANY REAL WALK (2026-12-30, by another than its builder; no bar, row or number moved). MENDED, each with a test that failed before (placed.mjs's words, last in the third, have none):
  - THE WALK SO FAR WAS NOT THE PHONE'S. The bench gave the matcher every look of the walk, and of a 20 cm cube the FIRST look counts; the page keeps the LATEST of each, and takes no new cube in after 40,000. Now it is held as the page holds it (last-stretch.mjs heldBy, the same to the point as app.js keepForPrev).
    The judge's last 30 m are as in 6.93. On the made-up yards it changed little (the table above by 0.2 in at the most).
  - A PIN'S ANCHOR AND THE PLACING OF ITS MOMENT DO NOT GO TOGETHER. At the walk's end a pin was put on the map from where its anchor has it NOW by the placing of THEN: a frame that had put itself right by 3 ft in between counted twice. With the step on it goes as it was dropped (locate.js pinAt); off, as always.
  - THE MAP'S UPDATE WOULD HAVE LOST PINS. things-laid.mjs finds a pin again within 4 cm by working out where the page had put it. From where on a placing stood was kept to 10 cm (a pin dropped where the phone stood when the answer came went by the one before), and only the last 59 placings were kept. Now to the
    pin's own four places, and 240, an hour. And placed.mjs, which tells a walk's slide by its fixes, reads the whole walk's own.
  - "A walk whose answer is missing is VOID" could not be seen: how many there should be was counted off the answers. Now off the walks asked. The reader of the points is in the code's sum too.
  - THE GRAPH'S WALKS that were not named were looked for only when the graph kept its solve's own numbers; else the run said "not known" and went on. Now they are read off the graph's own store, and one not named, or a store that cannot be read, is VOID.
TRIED, AND IT HELD: off is the match's very object, and the answer, the record and L.prev are as they were; the frames and the size (a phone 5% short, a reference with a place of its own); a and b that are today's own answer do not pass, by row 2; a phone that stands still a long while (48 -> 14, 52 -> 12 in).
WHAT IT IS LIKE (made-up yards, HARD for them; how far off AT THE PHONE, today -> a, b):
  - Under 60 m walked, true: 1 to 4 in -> 3 in. With a big drift (7 ft by then), at 55 m: 34 -> 39 in, the facing 0.4 -> 1.3 degrees: no gain so early, and a little worse.
  - After a jump, in the first 66 ft, little or nothing is gained, and by a not at 98 ft either: 1.8 ft: 9 to 17 -> 6 to 12 in; 3.9 ft: 33 to 42 -> 31 to 41; 7.1 and 10.6 ft: as today, 6 to 10 ft off (b at 98 ft: 2 and 4 in). Then, 148 ft after it: 3.9 ft 41 -> 3, 3 in; 7.1 ft 80 -> 10, 4; 10.6 ft 123 -> 100, 2. THERE b GIVES WHAT a CANNOT: a jump of 7 ft or more within reach of the phone.
OPEN:
  - THE JUDGE IS NEAR KIN. The graph's places were started from matches of 60 m stretches to the same shape, held as this one is, and then moved by photos. So the last stretch may agree with it better for being asked the same question. Row 2's "2 in nearer" is the weakest there; a wrong one made right (over 3 ft) is not
    so easily explained. Read which of the two a pass rests on.
  - A run of 6.91 or 6.93 made with this commit has another code sum than one made before it: the two lots' runs of either must both be before it or both after.

#### (6) THE RUNS: IT DOES NOT PASS, BY ROW 4 ON THE SECOND LOT. IT STAYS OFF (2026-12-30; ls2 52703735254, ls1 52706985536, together lsx 52711608001; one commit; HARD)
Arm a, as the second lot chose. B and C together, today and with it:
| | second lot (ln1, 5 walks) | first lot (lv11, 5 walks) | the row |
|---|---|---|---|
| right | 149, 157 of 200 | 125, 133 of 200 | 1 and 2: yes (16 more right) |
| wrong | 18, 10 | 21, 13 | 1: yes |
| off on the level, 50 / 80 in 100, of those both have in place | 7.9 / 12.3, 9.3 / 15.8 in | 10.4 / 15.0, 6.9 / 12.3 in | (nearer on the first, FARTHER on the second) |
| the facing, at 80 in 100 | 0.9, 1.3 degrees | 1.6, 1.3 | 3: yes |
| one spot between two asks, 80 in 100 | 11.0, 18.5 in | 12.1, 10.3 in | 4: NO on the second lot (2 in allowed, 7.5 more) |
| its time | 4% of the whole match's | 5% | 5: yes |
SO: it finds the place more often on both lots, and where today's place is already right on the second lot it makes it worse and it wanders. The bar was written first and is not moved.
OF (1)'s SPECULATION: in part. Of today's 39 wrong, 16 fewer are wrong by the last 60 m, with no break of the tracking before any of them, so those lay within the walk's own drift; the other 23 are not explained by it.
CORRECTED THE SAME DAY (a second reader, before 6.96 ran): the bench judges a taken stretch by its own HEIGHT, and the page uses a fix's height for nothing: it draws by the ground it tracks. So of the first lot's 8 more right, up to 4 (today's in place and wrong in height: 4, with it 0) are no gain on the phone. On the level alone: over 3 ft off 18 to 10 on the second lot, 17 to 13 on the first; in place 149 to 157 and 129 to 133.
MIND: the 16 more right rest on few walks (of the second lot's all 8 are 1796674435810's; of the first lot's, 1795807198787's and 1795898565063's), and the graph that judges is near kin to a match by shape.
TOLD, IN NO WORD: by the last 90 m instead of 60, arm a: 163 right and 4 wrong on the second lot, 134 and 12 on the first. How that shakes was not asked.

### 6.96 THE LAST STRETCH ONLY WHERE IT CLEARLY FITS BETTER THAN THE WHOLE WALK'S PLACE (2026-12-30; the rule is written before it is built or run)
#### (1) WHY
6.95 found the place more often on both lots and shook on the second, where the whole walk's place was right already: a short stretch says less, so where nothing is wrong it only adds its own noise. SPECULATION, for the run to say: that how much better the
stretch's own points lie on the shape under its own place than under the whole walk's tells the two apart.
#### (2) THE STEP (word `laststretch`, off, with a number `sure`)
As 6.95's arm a (within 1.5 m and 2 degrees). The stretch's points are also laid by the whole walk's placing as it is, height and all, and the share that lands (shapeFix's own share) is told for both. The stretch gives the phone's place only when its share is higher by
`sure` or more; else the whole walk's stands. SIX ARMS and no other number: the last 60 m or 90 m; sure 0, 5 or 10 points in 100. Nothing else of 6.95 is changed. No lidar in it, and no point of a walk is dropped or moved.
#### (3) THE RUN
As 6.95 (3): the same walks, graphs, twentieths, B and C, words.
#### (4) WHEN IT GOES LIVE
THE ARM IS CHOSEN ON THE SECOND LOT, of those that pass rows 1, 3, 4, 5 and 6 there: more right of B and C together, then fewer wrong, then the larger `sure`, then 60 m. If none passes there it is over. Then it is judged on both:
1, 3, 4, 5. As 6.95 (4), each number as it was.
2. Over both lots, B and C together, 10 more right than today. (6.95's other way in, nearer by 2 in, is left out: it is not asked of a step that mostly leaves today's place alone.)
6. NEW, for 6.95 passed row 2 while it got farther off on the second lot: of the asks both have in place, no farther off on the level than today by over 1 in, at 50 and at 80 in 100, on each lot.
Told, in no word: each arm on each lot; how often each took the stretch's place; the shaking walk by walk.
WHAT THIS CANNOT SAY: both lots' walks were read once already by 6.95 (the totals of 60 and 90 m were known when this was written, their shaking for 90 m was not), and the graph is near kin to a match by shape. A pass is worth less than one on walks not yet seen, and it is
asked again of the next walks laid.
#### (5) AS BUILT, AND ONE THING MADE STRICTER BEFORE ANY RUN (2026-12-30; scan/tools/last-sure.mjs, `bears why=last sure=yes`)
refkeep.js fixNow has `sure` (LAST_SURE null: not asked), shapeFix tells the share landed under a place already given (`asIs`). The word `laststretch` alone is still 6.95's step: 6.96's goes live by LAST_STRETCH, LAST_SURE and LAST_M together.
STRICTER: ROWS 1 AND 2 ARE TO HOLD ON THE LEVEL ALONE AS WELL, each lot, B and C: no fewer in place, no more over 3 ft off; 10 more in place over both. Why: the page puts nothing by a fix's height (6.95 (6), corrected), so a stretch right in height only is no gain on the phone. No bar is loosened; the arm is chosen as (4) says.
MADE-UP YARDS: a walk that lies right is left alone at 5 and 10; one that drifts is mended (4 right of 10 to 8). Read by a second reader: the shares counted again by hand to the third decimal, the rows and the choice written again from the text and the same on 600 made-up pairs of lots.
#### (6) THE RUNS: IT PASSES EVERY ROW. LIVE (2026-12-30; su2 52714947354, su1 52717533197, together sux 52721149131; one commit, 9458c1f4; HARD)
The second lot chose THE LAST 90 m, SURE 0: matched again, and taken when at least as much of it lands by its own place as by the whole walk's. B and C together, today and with it:
| | second lot (ln1, 5 walks) | first lot (lv11, 5 walks) | the row |
|---|---|---|---|
| right | 149, 163 of 200 | 125, 133 of 200 | 1, 2: yes, 22 more |
| wrong | 18, 4 | 21, 13 | 1: yes |
| on the level alone, in place / over 3 ft off | 149 / 18, 163 / 4 | 129 / 17, 133 / 13 | 1, 2: yes, 18 more |
| off on the level, 50 / 80 in 100, of those in place both ways | 8.2 / 13.4, 8.8 / 12.4 in | 10.4 / 15.0, 8.9 / 13.3 in | 6: yes |
| the facing, at 80 in 100 | 0.9, 0.9 degrees | 1.6, 1.3 | 3: yes |
| one spot between two asks, 80 in 100 | 11.0, 12.2 in | 12.1, 10.5 in | 4: yes |
| its time | 6% of the whole match's | 6% | 5: yes |
HARD: `sure` DID LITTLE, THE LENGTH DID MOST. At 5 or 10 it is taken 8 to 38 times of the 200 and finds fewer (4 to 10 more right on the second lot, against 12 and 14 at 0). (1)'s SPECULATION IS NOT BORNE OUT: how much better the stretch fits is about the same where its place is 6 in nearer the truth (60 m, second lot: 3.0 points in the middle) as where it is 6 in farther (3.3).
MIND: walk by walk the gain is of THREE of the ten: 1796674435810 (21 to 35 right), 1795807198787 (23 to 29), 1795898565063 (9 to 11); the other seven have the same count both ways. In single walks a spot still moves more than before (1796846156385 7 to 17 in, 1796332044737 8 to 16), in others less. The walks had been read once by 6.95, and the graph is near kin to a match by shape: IT IS TO BE ASKED AGAIN OF THE NEXT WALKS LAID.
LIVE: refkeep.js LAST_STRETCH true, LAST_M 90, LAST_SURE 0. The way back: LAST_STRETCH false, and a scan deploy. What it is for: where the earlier walks' shapes are drawn on the phone, and where a thing pinned at that moment goes. The walk's end and the maps go by the whole walk's place as before.
COST PER NEW WALK: about 6% more of the matching the phone does in the background; nothing on the servers.

### 6.97 TREE TRUNKS BY TWO WITNESSES: the photos' upright stripes and the phone's depth (written 2026-12-30 BEFORE IT IS BUILT OR RUN; one designed it, one attacked it, this is the settled text; bench task `trunks`, no live step reads it)

NOT BUILT (the core session, 2026-12-30, the same day). Its own reckoning: WORD A NOT TOLD 5 to 6 in 10 and GO 1 in 5; WORD B, that it finds trunks, under 1 in 10; and most of the known trunks have no raw depth on them (57% of the photos that could see one, 6.83). It would cost a new tool and give, at best, that the depth sorts places. The text stands frozen for when more walks are laid; what is looked into first is another witness, a picture model taught to outline trunks (6.98). All numbers here are of made-up yards or reckoned; none is of a real walk.

CAN IT BE TOLD ON THESE WALKS? HARDLY. Whether the depth sorts the stripes' places (WORD A): about even. Whether it finds trunks (WORD B): most likely not. The proof walk will probably be too small. What would make it tellable: some two more laid walks a lot (a guess), close to trees, raw depth in their pictures' frame.
AGAINST THE HOPE: 6.86 (10)'s 91 against 21% was at finds OVER the bar, half of them building or deck. At the twin's known uprights something stood in 14% of 14 askings (6.83). So the depth may add; it is never WANTED.

#### (1) THE QUESTION PUT TO THE DEPTH
Asked at every crossing place of 6.86 scoring 15 or more, by the walks that found it:
1. Photos 2 to 20 ft off, placed by 6.86's spells; only grids in their own picture's frame (tune_lag.py's mended ones); cells sure to 0.3.
2. A ray a cell (photo_ties.rays, that photo's lens, the bend left out), turned as the photo is. Range times the ray's flat part times the walk's size there = flat distance.
3. Cells in the stripes' own band (-0.21 to +0.13 about the photo's middle line). The strip leans as the find does (one lean fitted to its stripes' leans). Half its width: 0.7 of half the thickness, or half a cell and 0.2 in, whichever is more.
4. The place is the one the spell's stripes chose (up to 9 in off). The depth has no slide of its own.
5. A PHOTO, from 3 told cells: STANDS, half or more within 8 in of the front (the distance less half the thickness, 0.8 ft at most). THROUGH, half or more over 1 ft farther. Else nothing.
6. THE PLACE: NO DEPTH, under 3 photos with a word. YES, 3 or more STAND and half again as many as see THROUGH. Else NO.

#### (2) THE NULLS
  - TURNED and DEALT: 6.86's, five draws each, the depth left true: chance crossings beside things that really stand.
  - MOVED: the larger of those two by stripes alone, times how often the same candidates' places 5 ft off are told YES.
  - SHUFFLED (for A): YES and NO dealt anew, 4,000 times, fixed seed, among the places of one lot and one score step (15 to 20; 20 and over).
KNOWN WEAK: wrong finds stand ON things, chance crossings mostly do not (four yards: 1.8 foretold, 4 came). So the nulls set a bar; the walk left out judges.

#### (3) THE JUDGE
6.86 (3), untouched, BY STRIPES ALONE: each walk left out in turn, the others find with their own chance and bar; each place is asked of the walk left out (8 photos, crossing); SHOWN 6, PASSED OVER -4; moved places 5 ft off. Its depth is never read. Places within 2 ft are one vote; its word is the commonest of its askings, an even split is told apart. 6.86's names told apart (building, deck and the like) are not counted. BOTH LOTS TOGETHER.

WORD A, DOES THE DEPTH SORT THEM? All counted places from 15 up to the turn's own bar (no bar: all); no print has told of them yet:
| | GO: every line | STOP: either line of shown |
|---|---|---|
| places YES / NO | 6 / 12 | 8 / 12 |
| YES shown | 45%, and 3 times its moved places | under twice its moved places |
| YES against NO | 1.5 times as often | no more often |
| a gap as large among the SHUFFLED | 1 in 20 at most | |
NOT TOLD: too few places. Else BETWEEN. NO DEPTH is printed, in no rule.

WORD B, THE FINDER, read only if A is GO. A find: 6.86's own; OR a crossing place told YES from the lot's SECOND BAR up: the lowest of 15, 20, 25, 30 where, with all walks together, 4 or more under 6.86's bar are told YES and the largest of TURNED, DEALT and MOVED gives a tenth of them at most. None: shut. BROUGHT: YES, from the second bar to the lot's 6.86 bar with all walks (35 and 40). The turns use the lot's second bar: that one number leaks into them.
| | GO: every line | STOP |
|---|---|---|
| places, all / brought | 10 / 6 | 8 brought |
| shown, all and brought, each | 45%, and 3 times the moved | brought under twice |
| passed over, all | no more than the moved | |
NOT TOLD: too few, or both shut. Else BETWEEN. Up to 7 of these places were read in 6.86: printed apart.
VOID: under two laid walks; 6.86's finds not given again (7); grids for under 3 walks of a lot.
NO NUMBER ABOVE MOVES AFTER THIS.

#### (4) WHAT MADE-UP YARDS SAY (HARD, of made-up yards; the bench's picture library; no name read)
Eight yards, four walks each, some 1,080 photos; 4 grids in 10 taken away, near things smeared. Four were drawn after A's marks were chosen, but for one: 6 places, first 8, was set after the fresh woods gave 7.
| word A, two yards together | YES shown, places | NO shown, places | YES moved | shuffled | |
|---|---|---|---|---|---|
| woods, looked at | 63%, 9 | 11%, 37 | 13% | under 1 in 1,000 | GO |
| WOODS, FRESH | 57%, 7 | 11%, 28 | 5% | 4% | GO |
| shrubs, posts, house, no tree; looked at | 50%, 8 | 23%, 28 | 10% | 19% | BETWEEN |
| THE SAME, FRESH | 46%, 7 | 22%, 32 | 10% | 28% | BETWEEN |
  - In the woods 12 of 16 places told YES stand on a stem or post, 9 of 65 told NO, 19 of 60 with NO DEPTH: that is no "no".
  - Word B: the second bar opened in one wood of each two; brought 13 places, 12 on a stem or post, shown 62%; fresh 9, 6 on one, 67%. Of four treeless yards it opened in one: 6 places, none on a stem or post, SHOWN 50%.
  - Each photo handed another's grid: YES at 0 finds, where true grids gave 33 (three yards).
TOO KIND: places 5 ft off are told YES in 1%, where the real lots gave 21 and 24% to an easier question.

#### (5) NAMES
No single find is called a trunk: "UPRIGHT, NAMED TREE by n of m photos"; "UPRIGHT, NOT NAMED"; "CORNER OR POST" for those told apart. A labeller that loses thin things names what stands behind: up to 3 of 4 made-up posts in a wood were called tree. NOT CONFIRMED: 15 or more and through neither door, kept with its reason (no depth, looked through), counted in the log.

#### (6) WHAT MUST HOLD BEFORE A REAL RUN
6.86's self-test as it is, then trunk_two.py's own (some 45 min in all, a guess), its yards asked as in (4):
  - the two fresh woods (seed 41: 12 ft, slope .15, brush 3; 42: 15 ft, slope .1, busy): A is GO; B brings 6 places or more, half on a stem or post;
  - the two fresh treeless yards (43: 12 ft, slope .1, busy; 44: 12 ft, slope .15, brush 3): A is not GO, nothing is brought;
  - no grids: 6.86's finds and no more, A NOT TOLD; another photo's grids: YES at 1 find in 40 at most;
  - the left-out walk's grids changed: no word changes in its turn; no line calls a find a trunk;
  - each mark comes back on numbers made for it.
One fails: nothing real is read.

#### (7) THE RUNS, IN ORDER
1. The second lot (g9a, clean c2, tie tg9a, the five), then the first (ly5, its ten, five laid); one commit, nothing tuned between. FIRST each must give 6.86's finds again (st2, st1), place for place to 1 in. Else VOID.
2. The two together from their kept files: A, then B.
| A | B | leads to |
|---|---|---|
| STOP | not read | closed: this raw depth as second witness to stripes. Not closed: a replay's fuller depth, a taught outline of stems |
| BETWEEN | not read | no layer, no cure tuned on these walks |
| NOT TOLD | not read | waits, frozen, for more walks |
| GO | NOT TOLD, BETWEEN | "the depth sorts them, trunks not told": waits the same |
| GO | STOP | no layer: the depth sorts, the bar does not |
| GO | GO | the proof |
3. MORE WALKS: a new laid walk joins its lot, same numbers. A December capture joins only if its replay is placed BY PHOTOS (6.92 (4)). Placed by the video's cameras it touches no word: the twin would be helping to find. It is a SECOND READING, on snow.
4. THE PROOF, ONCE, walk 1798409126535. It stands in graph ln1, not g9a: so the five are found afresh in ln1, no number moved, and the finds KEPT before anything of it is opened. `stands=` is the phone's own reference, not the twin. Its path first, no picture opened: how many counted finds do 8 of its photos hold, crossing? Under 8: it stays shut. Else by stripes alone: 8 places, shown 45% and 3 times the moved, passed over no more than the moved. A walk can be asked of about half the finds: some 17 wanted, about 10 likely (a guess).
5. After a pass the owner looks at the drawings; then a layer may be designed, off by a switch, its own rule first.
A PASS ON THE OLD WALKS PROVES that the depth sorts places on these two lots, no more: the idea came from their counts. A STOP says more.
BY RECKONING: some 35 counted places under the bars, half with depth, 5 or 6 YES. If the depth sorts as in the woods, A is GO 4 times in 10 once told; if it says nothing, 1 in 50.

#### (8) WHAT STILL FOOLS IT
  - Posts, shrub stems, woodpiles, corners, hedges, walls: something stands there; both say yes, and the walk left out too. A GO is of UPRIGHTS. Only the name parts them, and in a wood it says little.
  - One long look (how many YES rest on one spell is printed); an error of laying that all walks share.
  - Thin trunks smeared by what is behind them read THROUGH, and stay NOT CONFIRMED.
No lidar and no twin finds, drops, moves or names anything; what the twin lacks is NOT KNOWN. Were the lidar ten years old and wrong here, nothing would be thrown away (a line for docs/LIDAR-GATES.md).

#### (9) CHOSEN AGAINST THE ATTACKER, AND WHY
Taken: YES, NO and NO DEPTH apart; 1.5 times; 45%; 4 finds to open; no "trunk"; replays by photos only; the frame named; the "brush" test dropped (it caught no hedge or shrub).
Otherwise:
  - 1.5 times rests on few places: SHUFFLED stands beside it.
  - The 4 finds are asked of the lot, not of each turn: only 9 of 32 turns had them.

#### (10) COST
Bench: 6.86's 588 and 415 s, and some 25 s of one core for the depth in all turns and nulls (1,080 made-up photos). A NEW WALK of 900 photos: 15 s for its stripes, a few seconds for its depth, one vote under two minutes; bars drawn anew, some 14 min. No card, no model; about a cent (a guess). The phone could do its own stripes and words (not timed); the vote is the nightly update's.
Public: counts, shares, inches. Private: trunktwo-<run>.json.

### 6.98 TREE TRUNKS BY A TAUGHT OUTLINE (written 2026-12-30 BEFORE IT IS BUILT OR RUN on a real walk; one designed it, one attacked it, this is the settled text; bench task `trunks`, word outline=yes; no live step reads it)

WORTH BUILDING? The first gate, yes: public photos, no walk of ours. The rest only if that passes, once. Guesses: gate one 2 in 3; then uprights GO under even; trees told on these walks 1 in 7 in all. NOT KNOWN: our own photos (snow, brush, shake).

#### (1) WHAT IS KNOWN
PUBLIC YARD PHOTOS MADE AS THE PHONE'S (HARD, on few: 58 rows, 115 trunks of 14 px and more at 1280, 88 posts; settings read off them):
| the outline of (2), photos of 288 x 640 | trunks found | false a row | posts called trunk |
|---|---|---|---|
| still | 50% | 0.05 | 0 of 88 |
| 5 px of shake | 38% | 0.09 | 0 of 88 |
6.86's stripes gave some 54 false a row.
MADE-UP WOODS, new ones, the finder as mended in (2) (so many of the seen trunks outlined; 0.2 false a photo, on the same things again and again):
| | finds / on a stem | places | shown / moved |
|---|---|---|---|
| 3 in 10, three woods | 32 / 30; 23 / 22; 27 / 25 | 31; 30; 36 | 77 / 14; 72 / 14; 74 / 15% |
| 2 in 10 | 18 / 17 | 25 | 64 / 14% |
| NO TREE, 0.2 false | 0 | 0 | NOT TOLD |
| NO TREE, 0.6 false | 10 / 0 | 13 | 49 / 13%: GO |
THE LAST LINE IS THE WARNING: posts outlined from every side pass all geometry.

#### (2) THE STEPS. No number moves after the first real run.
1. NET: SegFormer-B2 taught on GOOSE, 64 names (seg.safetensors, sha256 3efcf89f...), in the private bucket. NVIDIA's terms: research only. BENCH ONLY.
2. PHOTOS: 6.86's, laid alike, those that hold the band. Shrunk by area to 288 x 640, the camera's own pixels, painted ONCE at that size (twice the size found no more). Kept: the chance of tree_trunk, the winning name, the outlines.
3. OUTLINE: the chance turned upright by trunk_vote.band. At each of its 17 leans, columns painted over .5 in more than half of the band's rows; a run of them 0.35 to 16 degrees wide, clear of the picture's sides. Worth: its painted share, less that of its two sides (a third as wide each), less 0.2 of the lean. The best stay; one that overlaps a better by over 15% of the narrower goes. 6.86's stripes that lie in a run 1.5 times as wide and are painted to 80% stand beside it (they part trunks that touch). As runs2, nms and merged in d698/design/ps.py and ps2.py; all of d698's files named here are brought into scan/tools unchanged.
4. FINDER: d698/settle/finder.py and run2.py: two photos make a place, tracks inside a spell of 12, then crossing between spells; angle by distance is one thickness; an outline is spoken for once; chance taken off by photos, distance and thickness; 9 in of leeway; bearings cross to 5 in; two spells of two photos each; within 20 ft of a photo. Told 3 px and a share of one half. MENDED: a photo speaks only of bearings it holds.
5. THE BAR: nulls TURNED, DEALT, and each SPELL TURNED WHOLE, five draws. The lowest of 15 to 100 (6.86's) with 4 finds where the largest gives a tenth. SECOND BAR: those finds' outlines out, nulls drawn anew (five; three in the turns), a tenth again, never under 15.
6. NAMES: 6.86's building, wall, window, fence, deck, stairs, pergola: TOLD APART, never dropped. Printed: how many photos call each trunk, pole, building, fence.

#### (3) GATE ONE, NO WALK OF OURS: the exam
40 public yard photos or more, never used here, bare trees, 10 with snow; edges marked by eye BEFORE the net runs: 80 trunks of 14 px and more, 40 posts, 40 rows. Cut to the phone's width and made as the phone's (288 x 640, enlarged to 480 x 1067, JPEG 80, shrunk again), still and with 5 px of shake.
| must hold | still | shaken |
|---|---|---|
| trunks found (middle within 3 px or a quarter of the width, width within half to double) | 35% | 25% |
| false a row | 0.15 at most | 0.2 at most |
| posts called trunk | 1 in 10 at most | the same |
| an edge off, in the middle | 4 px at most | |
One fails: CLOSED for this net, nothing real read. Snow printed apart. No exam photo is ever a lesson.

#### (4) GATE TWO, BEFORE ANY FINDER: known uprights
6.86 (5)'s question, by outlines: 8 photos of a walk that cross, any thickness, 21 in of leeway, SHOWN at 6, against 5 ft beside. One vote a thing.
Made-up, known / beside: 62 / 28% with 4 in 10 outlined, 47 / 22% with 2 in 10, 8 / 11% with next to none.
A SET FAILS when 6 things or more were asked and known is under 25%, or under 1.3 times beside. STOP: the owner's taps (trunks, in their own walk) fail AND the twin's 7 fail. The twin's are "trunks or posts", and a good net is silent at posts: so they may save it, never stop it alone. Else GO ON; under 6 taps asked: go on, said so.
Taps alone stop a useless net 9 times in 10, a fair one (half shown) 1 in 10 at most.

#### (5) THE JUDGE, THEN WHAT THEY ARE
UPRIGHTS: 6.86 (3): each walk left out, SHOWN 6, PASSED OVER -4, moved 5 ft. BOTH LOTS TOGETHER, each printed.
| | GO | STOP |
|---|---|---|
| places | 10 | 8 |
| shown | 45%, and 3 times the moved | under twice the moved |
| passed over | no more than the moved | never |
Under 8 places: NOT TOLD. Else BETWEEN. A STOP is the LAYING'S by 6.86's test with 24 in. VOID: under two laid walks of a lot; over 1 photo in 20 unpainted; two runs of different code.
TREES, only after a GO. THE OWNER IS ASKED FIRST: 6.88 (18)'s yes covered one batch. Up to 20 counted finds and judged places, 10 told apart, 20 moved ones, drawn by lot, shuffled, each as TWO boxed crops from places well apart. Two look apart, a third settles: TREE OR STEM (the same one in both) / POST, CORNER OR OTHER / NOT TOLD.
| GO, TREES | STOP |
|---|---|
| 10 finds told, 8 in 10 TREE; 8 moved told, TREE at most half as often | 8 finds told, under 6 in 10 TREE |
Else NOT TOLD or BETWEEN. (If 7 in 10 truly are trees, 8 of 10 comes 38% of the time; if 9 in 10, 93%.) Without the yes it waits: "UPRIGHTS, OUTLINED AS TRUNKS", and no find is called a tree.

#### (6) WHAT MUST HOLD BEFORE A REAL PHOTO IS READ
  - trunk_woods.py's drawn photos, paint made of what is known to stand there: outlines within 3 px; blank paint, no find; each photo given another's paint, 1 find at most.
  - The finder on sim/gen.py's woods brushy:151 and busy:152, 3 in 10 outlined, 0.2 false: 15 finds, 8 in 10 on a stem, GO. On treeless bare:153 at 0.2 and 0.6: no line calls a find a tree or trunk; no bar under 15.
  - Each word of (4) and (5) comes back on numbers made for it.

#### (7) THE RUNS, IN ORDER
1. The exam. 2. The self-test. 3. The tapped walk and both lots painted (g9a, c2, tg9a, the five; ly5, the ten, five laid), one commit: gate two. 4. Finder and judge. 5. The eye.
6. THE NET THAT MAY GO LIVE (8), taught only after GO, TREES, passes the exam, gate two and the judge by the same numbers.
7. THE PROOF, once, walk 1798409126535, WITH THAT NET, all frozen. The five are found afresh in graph ln1 and the finds KEPT first. Its path next, no picture opened: 12 counted finds that 8 of its photos hold, crossing; else it stays shut (likely) and waits for more walks. Then (5) with 8 places and 8 told, all else as there.
WHAT A PASS ON THE OLD WALKS PROVES: it holds on these two lots, bare, one phone. Their counts led to the idea. Not another lot, not summer.
| outcome | leads to |
|---|---|
| exam or gate two STOP | closed: this net. Not closed: SAM 3 (Meta's terms are the owner's to accept), a net taught on our photos too |
| judge STOP | closed: crossing taught outlines in photos one a second |
| BETWEEN | no layer; one cure, own rule, for a walk not used here |
| NOT TOLD | waits, frozen, for more walks |
| eye STOP | uprights may serve as landmarks, own rule; no trees |
| all GO | 6, 7, then a layer DESIGNED, off by a switch |
What is not found is NOT KNOWN; at best half of the seen stems are found.

#### (8) COST, AND THE LICENCES
Bench: some 3,600 photos at 0.3 s of one core, 20 min; finder and judge some 15 min a lot. Free.
A NEW WALK of 900: 5 min of one core or the phone's own work, and one vote of some 15 s: under a cent.
The design's way out, the same uploader's DDRNet and Swin nets, IS NONE: their page says all began from Cityscapes weights, a set for non-commercial use only. GOOSE's own light net found 13%, shaken.
So the live net is taught by us: GOOSE's PICTURES (CC BY-SA 4.0), a backbone whose terms allow it, never this net's outlines; under $2 of the AR allotment. Must weights taught on share-alike pictures be shared alike? NOT SETTLED: the owner is told first.

#### (9) WHAT FOOLS IT
  - A post outlined from every side (only the eye stops it); an ivied pole; a limb. Clumps come out as one thick stem.
  - A PLANTED ROW 4 to 6 ft apart cannot get a GO: moved places fall on its neighbours (made-up: shown 93 to 99, moved 33 to 46%). That errs to the safe side.
  - A laying error all walks share.
No lidar and no twin finds, drops, moves or names anything; what they lack is NOT KNOWN. Were the lidar ten years old and wrong, nothing would be thrown away (a line for docs/LIDAR-GATES.md).

#### (10) CHOSEN AGAINST THE ATTACKER
TAKEN: the proof kept for the live net; photos as the phone's, the small size alone; the eye's control; 12 finds to open the proof; lessons apart from exam; the finder mended, tried anew.
OTHERWISE: gate two reads no crops. Naming the twin's uprights by eye first spends the owner's yes to save half an hour of a free runner; so they may only save the net.
Public log: counts, shares, inches. Private: trunkoutline-<run>.json, the paint, the crops.

#### (11) GATE ONE, READ 2026-12-30: PASSED (public photos only; no walk of ours was read)
69 photos never used before (25 with snow), 127 rows, 121 trunks of 14 px and more, 70 posts. Two marked by eye before the net ran, a third settled; the code, weights and marks were frozen first; one run.
| must hold | bar | still | bar, shaken | shaken |
|---|---|---|---|---|
| trunks found | 35% | 55% (66 of 121; 46 to 64) | 25% | 39% (47; 28 to 49) |
| false a row | 0.15 | 0.01 (1 in 127) | 0.2 | 0 |
| posts called trunk | 1 in 10 | 0 of 70 | 1 in 10 | 0 of 70 |
| an edge off, in the middle | 4 px | 2.5 px | | 2.2 px |
CHECKED BY ANOTHER, with a scorer of its own: the same counts. By either marker alone every line holds.
SAID A LITTLE TOO KINDLY, and turning nothing:
  - One pair of gate posts was outlined and had been marked "not sure": told hard, 2 of 72 posts and 3 false in 127.
  - "Not sure" is 22% of the rows. Every outline on it told false gives 0.23 a row still; by eye 15 at the most are, 0.12.
  - 71 of the 121 trunks stand in bare woods, not yards. Yards and houses alone: 70 and 52% found, on 50 trunks.
  - Trunks of 14 to 20 px: 37% still, 19% shaken. In a walk's photos things look smaller, so this is the weakest spot.
  - A quarter of the outlines on a trunk do not FIT one trunk (two in one, or a part): their bearings will be off.
FROZEN: scan/tools/trunk_paint.py and trunk_outline.py (the outline of (2) 1 to 3). Next by (7): the self-test, then gate two.

#### (12) GATE TWO AND THE JUDGE, READ 2026-12-30: BETWEEN. No layer goes on (runs ol2a, ol1a, ol2, ol1, olb; one code, ce3ebfbb77aa; the self-test held on the runner)
GATE TWO: GO ON. The owner's taps in their own walk: 7 of 11 could be asked, known 100%, 5 ft beside 71% (1.4 times; the bar is 1.3: a thin pass). The twin's uprights: 6 of 7, 58% against 20%.
| | second lot | first lot | bar for GO |
|---|---|---|---|
| walks laid | 5 of 5 | 5 of 10 | |
| photos outlined on | 2,102, 790 outlines, 22% of photos have one | 1,479, 472, 12% | |
| bars | 20, then 15 | none: never 4 finds with a tenth by chance | |
| finds | 14 | 0 | |
| places a left-out walk could be asked | 11 | 0 | 10 |
| shown, a left-out walk | 55% | none asked | 45% |
| moved 5 ft | 19% | none asked | shown 3 times it: 2.9. MISSED |
| passed over, places / moved | 0 / 0% | | no more than the moved |
THE WORD: BETWEEN, "shown under 3 times the moved places". It stands. By (7): no layer; one cure, with a rule of its own, for a walk not used here.
BESIDE, in no word:
  - The finds rest on 10 / 14 / 22 photos each (20/50/80%), 5 / 6 / 8 spells of 2 or 3 walks, 34 / 40 / 61% of the photos that hold the place. In 13 of 14 the net says trunk in most of the photos where it says anything at the place; one is mostly building beside trunk.
  - With 24 in of leeway, not 21: shown 82%, moved 26% (3.1 times). Seen AFTER the word: it can only be a guess for the cure, not a pass.
  - Of the five walks two were near no find of the others and were asked nothing.
  - Two walks had 45 to 55 in 100 of their photos pitched too far to hold the band (the phone aimed up at crowns and roofs).
  - The first lot is open lawn: 6 finds at the lowest bar where chance gives 2.
NOT TOLD: what the 14 are. Nobody has looked, and no crop is asked for: (5) asks the owner only after a GO.
#### (13) WHAT THE 14 FINDS ARE, BY THE TWIN (written 2026-12-30 BEFORE IT IS BUILT; bench task `trunks`, word told=ol2; a print, in no rule of the finder)
(12)'s BETWEEN stands whatever comes out. The twin JUDGES: it finds, moves and drops nothing. What it did not see is NOT KNOWN, never false. No lidar.
CORRECTED IN (12): the leeway judged by was the finder's own 9 in, not 21. The shares are right.
WHAT IS READ, all private: trunkoutline-ol2.json; c1-cloud.npz (the locked view's points, c2 stands on them); c1-trunks.npz; c2-clean.npz (ground); c2-air-locked and -second; tg9a-twin-map.json; walk-<walk>-p3.npz (where the twin has each photo). One of them gone: VOID, and no other file in its place. Walk 1798409126535 and graph ln1 are refused.
**ONE PLACE A FIND, fixed before a point of the cloud is opened.** Each photo that showed it lays it in the twin by that photo's own placing there, turn and all (tune_tie.moments, within 3 s). Where 5 photos and half of them can, and half of those agree to 8 in: their middle. Else as found, by tg9a. How many went which way is told. Its MOVED PLACES: 5 and 8 ft off, eight ways each, less those within 2 ft of another find; asked alike.
**THE TELLER.** Slices of 10 in over the twin's ground: five low (1.5 to 5.7 ft), five high (5.7 to 9.8). Points marked ground or wall are left out. Asked of all layers together and of each alone; the best counts.
A COLUMN within 12 in: 5 to 19 in thick, lean to 14 degrees. A slice holds when a third of the half round is drawn within 2 in of the ring, no more than half as many points lie inside it, at most 0.6 as many in the 2 to 10 in outside it, and 5 of 8 sides are open. Low: 3 slices of 5.
| in this order | the word |
|---|---|
| a column, and a wall mark (2 ft of it) within 3 ft | BY A WALL: told apart, in no share |
| a column, and 2 high slices on the same line | TRUNK (or pole): yes |
| a column, the 2 ft over its top seen empty | LOW (post, shrub): no |
| a column, else | its top NOT SEEN: not told |
| a wall mark, 2 ft of it, within 12 in | WALL: no |
| 40 points over 3 low slices, and no column even in 2 | MASS: no |
| nine tenths of the disc: no 8 in square column could hide a stem (3 low slices of 5 empty by Air.empty) | EMPTY: no |
| all else; or rubbed out by the owner within 12 in, in 2 slices | NOT SEEN: not told |
**IT IS TRIED BEFORE THE FINDS ARE READ, in the same run; one miss and it ends, VOID, no find read:**
  - made-up: whole stems TRUNK 85%; shrubs as lumpy shells, dense twigs, 6 ft posts, house corners TRUNK 10% at most;
  - c1's own seeds up to 19 in thick that go from under 2 ft to over 8 (8 or more, else only told): TRUNK 60%;
  - 200 places by lot within 20 ft of the walks' photos: TRUNK 15% at most; 100 places at the ends of the twin's walls: 10% at most;
  - EMPTY by the air alone at over 1 in 20 of the places where the points have a column: EMPTY is struck for the run (it is proved only on things over 12 in thick; the finds are 6 / 11 / 20).
**THE WORDS** (told = TRUNK, LOW, WALL, MASS, EMPTY):
| | WORTH IT | CLOSE IT |
|---|---|---|
| told | 8 finds | 8, and 6 without the masses |
| TRUNK | 6 finds, and 60% of the told | 40% at most, masses left out |
| over ALL finds, seen or not, beside ALL moved places | 2.5 times | no more than 20 points over |
Under 8 told: NOT TOLD. Else BETWEEN. If half of the told or more are LOW: "POSTS OR SHRUBS" is added. Each share is printed with its 95% bars (6 of 8 is 41 to 93%) and with the lot's own rate.
Chances (drawn), worth / close / not told: all on a trunk and the twin sees half, 70 / 0 / 18; 8 in 10 so, 47 / 1 / 23; half so, 12 / 8 / 31; 2 in 10 so, 1 / 26 / 39; the twin sees little, 15 / 0 / 74 at best. The guess: NOT TOLD or BETWEEN, 6 in 10.
BESIDE, in no word: reach within 8 and 24 in; the finds as found; thickness, twin's against find's; fold 3's finds counted (6.42 spent it); ol2's `held` of each asking; how many moved places that a walk SHOWED stand on a TRUNK. REACH: the teller over the ground within 20 ft of the photos, steps of 6 in: of the TRUNKS, how many 8 photos of a walk held, crossing, and how many have a find within 12 in, by thickness (under 8, 8 to 14, over).
WHAT FOOLS IT: an evergreen column 9 ft high (100%), a tall shrub of many stems (54%), a flat scrap of wall as wide as a trunk (100%). "TRUNK" is never "tree": that is the eye's.
BUILD: scan/tools/trunk_twin.py, its self-test inside; words `trunks told=ol2 graph=g9a clean=c2 seeds=c1 tie=tg9a placed=p3`. Kept private as trunktold-<run>.json. The log: counts, shares, inches. No file of trunk_find.CODE is touched (their print would change, and ol1 and ol2 be VOID beside a later run). Free, minutes. No number above moves after the first real run.

#### (14) THE ONE CURE AFTER BETWEEN (written 2026-12-30, before the walk it is for exists)
THE NUMBER: a place is asked of the new walk where 16 or more of its photos hold it (was 8), crossing as before. All else as frozen: leeway 9 in, SHOWN 6, PASSED OVER -4, moved 5 ft, net, outline, finder, bars.
NOT 24 IN: made-up, it shows more and lets the moved places in as fast (on whole walks GO of 8 places 72% at 9 in, 40% at 24). (12)'s 82 against 26% is likely luck.
SAID AGAINST IT: ol2 missed by its MOVED places (19%; made-up 4 to 9 at 8 to 30 photos, 19 on whole walks), and more looks raise those too. Fresh made-up woods, 16 photos and more: shown 48, moved 10, GO 53%, STOP 5% (8 and more: 37, 9, 34%, 10%); chance places never GO. If ol2's real 55 / 19 is the truth, a GO is a coin's toss.
THE WALK: a new one on the second lot, used for nothing else here. ONLY IF (13) SAYS WORTH IT is it asked of the owner, so: "8 minutes or more among the trees, slowly, round each group from two sides, the phone upright and level, the horizon in the middle. The rest as you like." No place is named. Else a walk that comes anyway may serve.
IN THIS ORDER:
1. The five and the new walk laid together on the bench, WITHOUT 1798409126535. VOID if under half of the new walk's photos are laid, or its kept-back photo ties stand over 8 in off in the middle.
2. The five alone find afresh in that graph; the finds are KEPT before a photo of the new walk is painted. Under 10 counted: NOT TOLD.
3. The count alone: how many finds 16 of its photos hold, crossing. Under 8: NOT TOLD, no share is printed, and it waits to be put together with the next new walk, one vote a place.
4. The word, on the new walk alone:
| | GO | STOP |
|---|---|---|
| places | 8 | 8 |
| shown | 45%, and 3 times the moved | under twice the moved |
| passed over | no more than the moved | never |
Else BETWEEN, and that is the end for this net: no second cure.
BESIDE, in no word: places held by 8 to 16; 15 and 24 in of leeway; places that beat all eight of their own moved ones; (13)'s teller on each find.
BUILT 2026-12-31, no picture and no depth of the walk read: scan/tools/trunk_cure.py, its self-test inside; `lay` with the walks and keepback=2, without start=live; then `trunks cure=count graph=<that run> new=<walk>` (1 to 3) and, only where the kept count says 8 or more, `trunks cure=ask` (4). Its stricter readings stand in its head and code; the teller is left out, by (15).
WHAT A GO PROVES: uprights found again by a walk made for it. Not trees, and not a walk as people make them.
| (13) says | then |
|---|---|
| CLOSE IT | this is not run; closed: this net's finds on these photos |
| WORTH IT | the walk is asked for; a net of our own is DESIGNED only after a GO here, its licence put to the owner first |
| BETWEEN, NOT TOLD | no walk is asked for; this may still run on one that comes; no net is taught on it alone |
(13) turns no word of this and drops no find from it.
THE PROOF IS UNTOUCHED: 1798409126535 and ln1 stay shut to trunks till a GO here, then the eye of (5) (the owner asked first), then a net that may go live. Then once, by (7) 7, with 16 photos for its 8. The new walk is spent here and proves nothing later. A STOP closes the way and leaves the proof walk free for another.
Chance of a GO from the next walk: 1 in 4 if made as asked, next to none if not (a guess: the old walks gave 0 to 5 places at 8 photos).
FOR SMALL-GAINS T21: "with 24 in of leeway" becomes "where 16 photos of the walk hold the place".
WHEN (14) WAS WRITTEN, SAID EXACTLY: the text was settled before anybody here knew of a new walk, but one had just been made (1798666624082, 15 minutes, begun 2026-12-30 21:37 UTC, asked of the owner for the buildings' WALLS, not for trees). Nothing of it had been read when this was pushed. It comes under "a walk that comes anyway may serve"; step 3 (the count alone) says whether it does.
READ BESIDE (13)'s WORD (the check's own made-up things, no number moved for them): "TRUNK" means an upright that goes on past about 6.5 ft. A post 7 to 8 ft high reads TRUNK (100%), a narrow shrub 7 ft high 63%, an evergreen 12 ft high 14 to 34%.

#### (15) THE TWIN COULD NOT BE ASKED: VOID (run tt1, 52867024485, 2026-12-31; HARD as a count, the reason is not settled)
The teller failed its own check, so no find was read. Nothing is told of the 14, and it is no CLOSE IT.
| tried on | TRUNK | bar | |
|---|---|---|---|
| made-up whole stems | 100% | 85% | held |
| made-up shrubs, twigs, posts, corners | 0% | 10% at most | held |
| 200 places by lot by the walks' path | 0 of 196 | 15% at most | held |
| 100 ends of the twin's walls | 1 of 59 | 10% at most | held |
| c1's own seeds, drawn from under 2 ft to over 8 | **5 of 12 (42%, 95% bars 19 to 68)** | 60% | **missed** |
So it hardly ever says trunk where there is none, and it misses more than half of what c1 had taken for trunks. Of the 17 such seeds 10 stand on or by a WALL mark of the twin.
TWO READINGS, not told apart (SPECULATION): the teller is too strict for a real fused stem; or many of c1's seeds are no trunks (pillars, wall ends, corners), and c1's seeds were never looked at by an eye.
SAID TOO: 106 low columns stand on 29,130 sq ft of ground near the photos.
NO BAR IS MOVED AND THE TELLER IS NOT RUN AGAIN on these finds: its numbers have now been seen. What this means for (14) is its own table's last row (NOT TOLD): no walk is asked of the owner for it; it may still run on one that comes; no net is taught on it alone. What the 14 finds are is left to the eye of (5), which the owner is asked for only after a GO.

### 6.99 THE NEW WALK 1798666624082: WHAT IT IS ASKED, IN WHAT ORDER (written before it was read)
Written 2026-12-31. Nobody here has read a picture, a depth or a point of it. One wrote the plan, one attacked it; this is the settled text. No bar below is new or softened: each is named by the place where it was written. Two things that FOLLOW a word were not written before; they are marked SET NOW.
#### (1) WHAT IS KNOWN OF IT
HARD, from the phone's own summary and the store's count: 15 minutes, 1,812 ft, begun 2026-12-30 21:37 UTC (4:37 pm Eastern); tracked 100%; three corners marked, twice each; 34 of 37 stretches matched while walking; it closed within 10 in; 44% of what its pictures were named is building; 796 pictures, of which 513 had come up by 00:18 UTC.
HARD: the phone has already put it into its own reference for the second lot, at the walk's end. The live map does not have it yet.
SNOW, the owner that evening: "There were a few patches of snow that added negligible depth" (SCAN-PLAN 217). So it counts. NOT KNOWN: whether the graph will lay it with the others: the last map update's laying was not believed, and walk 1798409126535 stands by the reference.
It was asked of the owner for the buildings' WALLS. It is for the walls first, for all else after.
#### (2) BEFORE ANY RUN
1. DONE: all of it is up (4,360 files, and the walk has said it ended, 2026-12-31 00:42 UTC).
2. DONE: the owner's word, above.
3. The hold on the hourly update that was planned here is not needed any more. The update by hand was begun at 00:46 UTC, before this text was pushed, WITHOUT study=keep (nobody here had read a line of the walk from it when this was written); a second one with study=keep follows it, for the pack alone.
4. ONE COMMIT for all of (4) and (5). `locked=` wants three runs today and is to take one to three (eave_show.py does already). No change to eave_*, edges, held_twin, eaves, photo_ties, sky_open, surfaces, walls_why or tune_* between the first run and the last.
5. THE PHOTOS. 6.89's row 7 needs an eye on up to 40 locked photos of this walk. The owner's yes of December was for one batch. A NEW YES IS ASKED, and a new certificate made. With no yes: rows 1 to 6 are read, row 7 is not told, and no GO is possible.
#### (3) THE LIVE MAP, AND THE PACK
The update by hand, the seven named, this walk first, study=keep. It is the one thing here that changes the live map, and it is what every new walk gets. Its log is read before anything else is started.
GATES: no fit, or the walk not on the reference: stop, and it is found out why. Laid by the graph, or standing by the reference: the second is enough for (4) and (5), not for (6) and (7).
TOLD, with no word on it, beside the update before (52851967767): photo ties 1,154 (607 between walks); ground 8,115 squares, 4,372 by two passes, 3,108 believed; walls against each other 0.2 ft of shift at most, 0.3 to 0.6 left; false-solid list 8,393 sq ft of solid; walls' points 36.2 in, under 10 ft 11.6, with all three cures 7.6; edges 153 ft measured, 181 carried, 13 bridged.
A plan of some twenty rows of BETTER / SAME / WORSE on that log was dropped: nobody had written those bars, and more walks move those numbers whether the map is better or not.
THE BENCH THEN HOLDS THE SAME THINGS APART FROM THE LIVE MAP: the pack; one graph lm1 of the seven; the twin tied to it by the FIVE (ties 8 in at most, 6.87 (18); over that nothing the twin judges is read); three makings: nm1, nm1t (with tops), nm1o (without this walk).
The one pair worth a judge is nm1 against nm1o, for walk 1798409126535 ADDED false solid (0.89 to 1.06, 6.90 (11)). Told only. It takes nothing out of the live map: one walk is not thrown out for a number.
#### (4) FIRST QUESTION: THE WALLS, WHERE A FACE STANDS
6.90's three runs again, with this walk in: the second lot's seven, its five, the first lot, then together. Bars: 6.90 (4)'s table as it stands. The two old runs are made again because eave_edges.py has changed since, and three codes make it VOID.
LAST TIME (6.90 (11)): faces were told at 4% of 226 sq ft of the false solid, 9 ft on 2 faces: STOP by rows 1 and 2; where told they lay 2.6 / 4.3 in off the twin (row 3: GO). Most was silent for want of a look. This walk was made to give those looks.
ROWS 1 OR 2 STOP AGAIN: it stays closed. 6.90 (5) then asks for a walk that passes each wall at 6 to 12 ft, twice; SET NOW: if this one stops there too, no further walk is asked of the owner for it. GO: a mend is written up as a section of its own, on the bench, by the words of 6.90 (6), and then asked of another walk nobody has read. This one is then used up for it.
HELD WALLS AGAINST THE TWIN (`held=twin`) go beside it. They are told, by their own rows (held_twin.py), and move nothing.
`thinwall=0.55` is asked again only if ww7 tells that the walls WERE looked at (its rows 1 and 2 not STOP). It cost walls found when last tried (6.17) and drops squares a walk saw: bench only, by 6.90 (6)'s words. It is never tried together with `wallin`.
#### (5) SECOND QUESTION: IS THE ROOF'S EDGE WHERE IT IS CARRIED TO (6.89, ITS ONE FAIR ASKING)
6.89 (6): "Asked once more by the same commit's rule of the next walk nobody has looked at." Bars: 6.89 (5), the column of ONE run (row 1: 10, STOP under 5; row 2: 5, STOP under 2; the rest as they stand; rows 3 and 7 must be told).
THE ORDER IS PART OF THE RULE: the edges carried (ecm); the 40 photos (shm), locked (lkm); the eye's heights written down and closed; ONLY THEN the pooled run (pcm). Whoever reads the photos opens no log of pcm. Afterwards the photos go everywhere, as 6.88 (18) has it.
LAST TIME, walk 1798409126535 alone: row 1 31 of 99 ft, row 2 16, row 3 0 of 52, row 4 3 of 28 (BETWEEN), row 5 12 of 30, row 6 not told (12 ft), row 7 0 of 11: STOP.
GO: the owner is shown those feet in a stroke of their own; nothing goes live by it. STOP: closed as 6.89 (6) says for the row that stops it. BETWEEN: stays where it is.
#### (6) THIRD: THE PHONE'S PLACE WHILE WALKING (6.96, LIVE)
Only if the graph laid this walk with the others. 6.96 (4)'s rows, read on the second lot with this walk in, and its own line told. 6.96 set no bar for one walk and none is made up here: one walk turns nothing back by itself. SET NOW: if a row fails on the lot, that is said to the owner with the number, and the first lot is asked again before a switch is touched.
#### (7) LAST: THE TRUNKS (6.98 (14)), FOR WHICH THIS WALK IS THEN USED UP
Last, because (14) says a walk read for it "proves nothing later". A graph of this walk and the FIVE only, NOT begun from the live places (they were laid with walk 1798409126535 in), two photos in ten kept back; then `trunks cure=count` (scan/tools/trunk_cure.py, (14) steps 1 to 3), and `cure=ask` only if it counts 8 places or more. If the laying stands down, or under 8 of its ties are kept back: once more with keepback=3, run cu2; not after any other VOID.
NEVER lm1, AND NEVER WALK 1798409126535: lm1 holds that walk; the tool refuses any graph that does.
After (15) the twin tells nothing of trunks; no walk was asked for them, and if the count is under 8 it is NOT TOLD and waits.
#### (8) WHAT IT MAY NOT DO
- The twin says where to ask and judges. No point, wall or place of this walk is moved or dropped by the twin or by the lidar. Read through for that, step by step: none found.
- 6.89's count of edges and the twin's tables of ground and shapes come last and are told only. No Modal.
- What an eye has seen of its photos in (5) is seen: for a later rule judged by eye it is no longer an unread walk.
- No bar moves after a log is open. A run that fails for a machine's reason is run again by the same commit, and said.
- docs/SMALL-GAINS.md the same day: the rows of the pooled look, the wall's face, held walls, thinwall and 6.96 each get this walk's number, whatever it is.
#### (9) SPECULATION, SO IT CAN BE CHECKED AFTER
That it helps (4) more than (5): walls were what it was asked for, 44% of its names are building, and a roof's edge needs the camera turned up from close by. That its own drift is small, by its closing within 10 in; a phone's own word on itself is weak.
COSTS: free runners only. The map update some 40 minutes, the makings some 45, the rest under 20 each, one at a time within a task.

#### (10) THE RUN LIST
All on the bench (S12), but step 1. One at a time within a task (only one more may wait).
M = 1798666624082. N = 1798409126535. FIVE = 1796674435810,1796846156385,1796506957481,1796332044737,1796247961444. SEVEN = M,N,1796846156385,1796674435810,1796506957481,1796332044737,1796247961444. L1 = the first lot's ten.
MW = mend=yes,far=25:1:never,sky=2:15:30,study=default+asked-share    B = made=nm1 graph=lm1 clean=c2 tie=tlm stands=M

| # | task | run | words | walks | pack | needs |
|---|---|---|---|---|---|---|
| 0 | - | - | `locked=` for one to three (done); the certificate | - | - | the owner: yes to photos |
| 1 | S4 | - | inputs[walks]=SEVEN, inputs[study]=keep (s4.sh sends study empty: not by it) | SEVEN | makes M | 0; all 796 pictures up |
| 2 | pack | pkm | (none) | M | M | 1 |
| 3 | live | lm1 | depth=yes | SEVEN | M | 2; must say 7 walks |
| 4 | tie | tlm | clean=c2 placed=p3 graph=lm1 | FIVE | 1796674435810 | 3; 8 in at most |
| 5 | make | mkm | graph=lm1 nm1:MW nm1t:MW+tops nm1o:MW,only=N+1796846156385+1796674435810+1796506957481+1796332044737+1796247961444 | SEVEN | M | 3; must say 7, 7, 6 walks, never "NOTHING MADE" nor "no mended grids here" |
| 6 | score | s7a | clean=c2 tie=tlm placed=p3 made=nm1o+nm1 against=nm1o now=no | (empty) | 1796674435810 | 4, 5 |
| 7 | shapes | ww7 | why=walls made=nm1t was=nm1 graph=lm1 clean=c2 tie=tlm evidence=s7a stands=M | SEVEN | M | 4, 5, 6 |
| 8 | shapes | ww5b | why=walls made=v12t was=v12 graph=g9a clean=c2 tie=tg9a evidence=s19 | FIVE | 1796674435810 | 0 (the commit) |
| 9 | shapes | ww1b | why=walls lot=first made=u11 graph=ly5 | L1 | 1796420902873 | 0 (the commit) |
| 10 | shapes | ww7t | why=walls together=ww7+ww5b+ww1b | (empty) | 1796674435810 | 7, 8, 9 |
| 11 | edges | ht7 | held=twin B | SEVEN | M | 4, 5 |
| 12 | undersides | ecm | carry=yes B | SEVEN | M | 4, nm1 of 5 (put first, so it may start before 5 ends) |
| 13 | undersides | shm | carry=yes missed=ecm show=40 B | SEVEN | M | 12; the owner's yes |
| 14 | undersides | lkm | carry=yes locked=shm | (empty) | M | 13; `locked=` mended, the certificate in the repository |
| 15 | by eye | - | the heights written into eye.json under the run key `n`, and closed | - | - | 14 |
| 16 | undersides | pcm | carry=yes missed=ecm pooled=yes B | SEVEN | M | 12, 15 (or a no from the owner); then row 7 |
| 17 | list | drm | drop=shm; the locked file off GitHub, the certificate off the branch, opened photos off the machine | - | - | 16 |
| 18 | bears | su7 | why=last sure=yes graph=lm1 | SEVEN (one left out is VOID) | M | 3; only if the graph laid M |
| 19 | lay | cu1 | keepback=2 | FIVE,M | M | 2; never N, never start=live |
| 20 | trunks | cc1 | cure=count graph=cu1 new=M; then, only if it says so, run ca1: cure=ask graph=cu1 new=M | (empty) | M | 19 |
| 21 | undersides | ccm | carry=yes missed=ecm count=yes B | SEVEN | M | 12; told only |
| 22 | ground | gn7 | clean=c2 tie=tlm placed=p3 graph=lm1 made=nm1 | FIVE | 1796674435810 | 4, 5; told only |
| 23 | shapes | sha7 | clean=c2 tie=tlm placed=p3 graph=lm1 made=nm1 evidence=s7a | FIVE | 1796674435810 | 4, 5, 6; told only |
| later | make | mkw | graph=lm1 nm1w:MW,new=thinwall=0.55 | SEVEN | M | only if ww7's rows 1 and 2 do not stop |

#### (11) THE LIVE MAP WITH THE NEW WALK IN IT (map update 52873069924, 2026-12-31; told, no word on it, as (3) says)
| | the update before (52851967767) | with the new walk |
|---|---|---|
| walks laid on one another | 5 of 6 | **7 of 7** (walk 1798409126535 too) |
| photo ties, of them between walks | 1,154, 607 | 1,494, 850 |
| the lidar's buildings and sheds with their walls placed by the walks | 3 of 9 | 4 of 9 |
| roof edges: measured, carried on, bridged | 153, 181, 13 ft | 165, 238, 11 ft |
| of them in disagreement | 2 ft | 7 ft |
| ground squares stood on, by two passes, believed | 8,115, 4,372, 3,108 | 8,375, 4,507, 3,143 |
| ground, the walks' two halves apart (50 / 80 / 95%) | 0.8 / 1.5 / 2.6 in | 0.7 / 1.4 / 2.5 in |
| solid; a roof over open air; a deck's boards | 8,393; 601; 252 sq ft | 9,551; 751; 370 sq ft |
| walls' points, all walks together; under 10 ft off | 36.2; 11.6 in | 34.4; 11.9 in |
GATE: passed. Every walk stands where the graph has it, so (4) to (7) may all run.
The new walk's ground against the others': +0.3 in in the middle, 80% within 3.2 (its parts nothing tied: -0.8, 2.2). That fits the owner's word that the snow was negligible.
TO MIND: the laying moved 34% of the walking (the parts whose own held-out ties came nearer: the new walk's part 2, 6.9 to 4.5 in; 1798409126535's part 2, 11.3 to 6.7). Over ALL held-out ties the loose solve read 4.6 in where today's map read 2.4: the live places had been fitted with many of those very ties, the solve had not seen them, so the two are not alike. The parts it left are left for that.
1,158 sq ft more of solid is not known to be right: nm1 against nm1o, by the twin, is where it is asked.

#### (12) WHAT CAME OF IT (2026-12-31; pkm 52884061167, lm1 52884206071, tlm 52884353492, mkm 52884353531, s7a 52888121459; HARD but where marked)
The seven walks tied to the twin: 5.1 in in the middle (8 at most asked).
| question | run | the word |
|---|---|---|
| (4) a wall's face by pooled depth | ww7 52888572625, ww5b, ww1b, ww7t 52888905989 | **STOP, rows 1 and 2.** Told at 13 ft of 214, 2 faces; 3% of the false solid lies there (25 asked). Where told: 2.0 in off, 3.3 at 80% (row 3 GO) |
| held walls against the twin | ht7 52888121640 | TOO FAR OUT: +9.4 in on 60 ft, 10 faces. By ARCore's planes +2.6 in, but on 12 ft, 3 faces |
| (5) the roof's edge by pooled depth | ecm 52888121463, shm 52889458586, pcm 52892416628 | **BETWEEN.** Rows 1, 2, 4 GO (37 of 118 ft could be told, 12 new ft told, 0 by another photo's distances); 3, 5, 6, 7 NOT TOLD |
| (6) the phone's place while walking | su7 52888121596 | Row 4 FAILS on this lot (below) |
| (7) trunks | cu1 52884206389, cu1m 52888265026, cc1 52890048053 | **VOID**: the walk's own kept-back ties stand 8.2 in off, 8 at most asked. No find was printed: the walk is still unread for trunks |
(4) IS CLOSED BY (4)'S OWN WORD: no further walk is asked of the owner for it. This walk's 518 laid pictures left 109 ft silent for want of 4 photos or 3 spells, and only 15 for want of any look: pictures are there, cells near the line are few.
(5): ROW 7 HAD 6 FT, 10 ASKED: 5 of them within a foot of the height read by eye (0 of 11 the last time). Two read 25 stretches apart, alike on 15; a third settled 10; the heights were closed (efa4660d4f400b57) before pcm was made. At three stretches the log's count of photos is not the index's, two of them stretches that count here (15 and 19): those 6 ft are to be believed less. The photos: on GitHub under two minutes, deleted there, here and in the private bucket; the certificate is off the branch. Nothing goes on, and nothing is closed: 6.89 (6) has a word for GO and for STOP and none for this.
(6): the last 90 m, sure 0, on the seven: right on the level 213, wrong 9, where the whole walk's place gives 204 and 18; but A SPOT BETWEEN TWO ASKS MOVES 13.0 -> 17.7 in at 80 in 100, 2 more allowed. The new walk alone: 28 right, 0 wrong both ways, 16.2 -> 19.0; walk 1798409126535 30 and 0, 14.1 -> 28.1. The first lot asked again (su1b 52890128938): as in 6.96, to the count, every row held (125 to 133 right, spots 12.1 -> 10.5). The second as it was (su2b 52890215248, graph ln1): as in 6.96 too (149 to 163, 11.0 -> 12.2). So today's code did not do it; the seven walks' graph or the two new walks did. NO SWITCH WAS TOUCHED: half as many wrong places is worth more than 5 in of jump where the shapes are drawn (the core session's judgement, told to the owner). The gentler arm (sure 5) reads 210 / 12 and 14.1 in there: SMALL-GAINS A2, for the day the jumping is seen on the screen.
(7): cu1 was no laying at all: 0 of 58,649 pairs, for the pack's grids were put right already and the tool rightly would not do them twice. A machine's reason, mended (the update's own depth frames serve; b5aed039), made again as cu1m: believed, held-out ties 14.1 -> 4.2 in, 151 of 686 kept back. (7) allows a second laying only where one stood down or kept back too few: so 8.2 in is the end of it here.
TOLD, NO WORD: nm1 against nm1o, what the new walk put of walls and decks, 1,511 cells: 42% FALSE (18 to 83) of the 43% the twin can tell; of all the walks put, 20% (0 to 55) where it was 15% (0 to 46). The light on the lawn did not change (1.0 off, both seasons).
THE THING TO CHASE, HARD: THE FALSE SOLID AT THE WALLS GROWS WITH THE WALKS. 190 sq ft along 214 ft of wall with five walks, 285 with seven (0.89 to 1.33 a foot; 1.06 with six). Of the 95 more, 72 stand under the print's "anything else" (26.7 to 98.8) and 19 under "filled" (31.6 to 50.4); the walks' own cells alone fell (47.9 to 33.5). What "anything else" is nobody has split yet: next.
THE COUNT OF WALLS WITH AN EDGE (ccm 52893585718): NO WORD. The tool knows only the stretches of December's photos and says so. Told: the held walls stand 9 in or more too far out by the depth at 104 of 304 ft.

### 6.100 THE FALSE SOLID AT THE WALLS GREW WITH EACH WALK: A PRINT THAT SAYS WHAT MADE IT (written 2026-12-31, BEFORE ANY RUN of it on a real map; scan/tools/walls_split.py, task `shapes`, word why=split; it mends nothing, and no live step reads it)

#### (1) WHAT WAS FOUND
HARD, second lot, 214 ft of the twin's walls on 20 faces, by walls_why.py (6.90), each map by its own tie and its own evidence, sq ft of solid drawn past a wall, joined to it, in air by the twin:
| by the way that made it | five walks (v12t, ww5b) | seven walks (nm1t, ww7) | |
|---|---|---|---|
| the walks' own cells alone | 47.9 | 33.5 | -14.4 |
| the lidar's shape alone | 64.8 | 69.3 | +4.5 |
| both | 10.1 | 16.6 | +6.5 |
| an ARCore wall plane | 9.1 | 16.2 | +7.1 |
| filled | 31.6 | 50.4 | +18.8 |
| "anything else" | 26.7 | 98.8 | **+72.1** |
| all | 190 (0.89 a foot) | 285 (1.33 a foot) | +95 |

HARD, by reading surfaces.py: "anything else" is not one thing we do not know. It is A CEILING (ARCore's planes that face down; a cell named roof could make one too, these maps have none) or the hot tub by its name; or, if the dump's own test of a wall is stricter than the map's anywhere, a wall of the walks' own (told as "none of these"). A ceiling makes the square A ROOF OVER OPEN AIR (7) on the page's map and SOLID (4) in structures.json, the file the fused model and the twin's judges read. Under the lidar's roof or a foot off it, one walk's ceiling is enough; anywhere else, within 12 ft of something solid, two walks' ceilings lying over each other are, HOWEVER MANY OTHER WALKS LOOKED UP THERE AND SAW NOTHING. So the more walks, the more such pairs, and nothing takes one away again.
HARD, by reading and in a made-up yard: A CEILING ALSO TAKES AWAY. Where one lies over a wall of the walks' own, that wall is no longer theirs: the square becomes the ceiling, or the lidar's shape has it, and nothing is filled from it. So the own cells' fall (47.9 to 33.5) may be only that, and a ceiling's square may be one that was solid before.
HARD, the makings' own logs (at most: the logs count a few under the lidar's own eaves too): ceilings handed on as solid, the whole lot: 102 sq ft (v12, five walks), 160 (nm1o, six), 371 (nm1, seven).
HARD, the measure: what lies within 2.5 ft before a wall that the twin saw is counted false whatever the twin's own cell there says, but for plants, even where it has something BUILT. And solid farther off is counted when no more than a foot of gap lies between. So part of the 285 may be a thing that stands there, or an eave.
NOT KNOWN, and what the print is for: how much of the 98.8 is ceilings, whether those ceilings are real roofs drawn in a wrong form or no roofs at all, which walk brought them, what else grew when they are out, and how much of it is the measure's own or the tie's.

#### (2) WHAT THE PRINT ASKS
One made map, or two on one frame of squares UNDER ONE TIE AND ONE EVIDENCE, on 6.16's lines (tune_shapes.py Walls, unchanged; every number of walls_why.py's stays as it is).
1. BY STEP: the walks' own cells; the lidar's shape past its own roof, and on it; both; a wall plane; filled; a ceiling under the lidar's roof; a ceiling elsewhere; the hot tub; none. Of each, how much more hangs on it (solid farther off that reaches the wall only through it), and how much has wall cells of the walks' own on it all the same. The ceilings are named first, so a square with a wall plane too is told as one that walls_why.py had under planes. All of it adds up to walls_why.py's total for the same map, tie and evidence: 285 for nm1t; if it does not, nothing below is read.
2. WHAT THE TWIN HAS THERE: an empty cell; built overhead (6 to 12 ft) and none below, an eave; built low, in reach of the wall's own cell, or farther off, a thing that stands; neither, so the 2.5 ft rule alone. Of the ceilings of the whole lot, under the lidar's roof and elsewhere apart: built, empty, plant, nothing said, not asked (the lock box); every square in one of them.
3. WHOSE: the walks with 3 cells or more in the square; of a ceiling, the walks whose planes lie over it, how far apart in height, how far from anything built that they saw at that height.
4. THE LOOKS, by the walks' own depth: how many ten-second spells of a walk went through the square and 1.5 ft on, how many stopped in it, 2 to 6 ft up and no higher than it is drawn. Beside it the same of the RIGHT squares, those the twin's wall runs through. Up at the ceilings, the same with the sky's name counted as through.
5. BY THE DAYS: the walks in groups over a week apart, and what has cells of the later days alone where the earlier days looked through.
6. FOR A PAIR: new, gone, changed hands, by step; new solid against solid that stood before and is only joined now; which walks brought it; the growth with the ceilings, the filling, or the walks' own cells out of both (a ceiling's square stays in where the other map has it solid without one, or the walks' own wall cells stand under it); the walls dealt again for how sure it is.
7. THE MEASURE'S OWN: the same maps by the other tie and its evidence, and the lidar's own buildings by both, which no walk moves.

#### (3) WHAT HAD TO BE ADDED
tune_tops.py's dump (study word `tops`) keeps seven things more: the ceilings' squares, whose planes, their lowest and highest, their distance from anything built at that height, whether under the lidar's roof, the hot tub, and the wall planes the map took itself. surfaces.py is not touched. In a made-up yard the made maps are the same byte for byte with the word and without, and with this dump and the one before; what the dump held before is the same too. tune_tops.py is among the files walls_why.py signs its runs with: a walls_why.py run made from now on cannot be put `together` with ww7, ww5b and ww1b (they are read already).
A map made before it (v12t, nv1t, nm1t) is read all the same, but not WHOSE CEILINGS. One made without `tops` (nm1o) gives its ceilings and its totals: a ceiling is a square that is 4 in structures.json and 7 in surfaces-map.json.

#### (4) THE WORDS, their numbers fixed here before any run
They are read in the order 4, 1, 3, 2, 5. None of them passes a cure.
WHICH RUN'S WORD COUNTS: 1, 4 and 5 by run 1 of (7). 2 and 3 by run 4, and by run 1 only while run 4 is not made. What the other runs print under these names is told, and is no word. If the words of 1 and 4 part between run 1 and run 4, that is said, and run 1's stand.
1. IS "ANYTHING ELSE" THE CEILINGS: 80% of it or more YES, under 50% NO, between PARTLY.
2. WHAT GREW, asked of a pair that parts by 20 sq ft or more: the ceilings carry 60% of the growth or more when they are taken out of both before anything is joined: CEILINGS; 30% or less: WALLS; between: BOTH; under 20 sq ft: NO GROWTH. (Their share is AT MOST what is told: a new wall a ceiling hides is not known.)
3. ARE THE CEILINGS REAL THAT LIE ELSEWHERE THAN THE LIDAR'S ROOF (where two walks are enough, and where the cure of belief would work), over the whole lot but the lock box, of those the twin finds built or empty up there (20 sq ft at least, or NOT TOLD): something built overhead and none below on 60% or more: REAL; 30% or less: PHANTOM; between: MIXED. Those under the lidar's roof have the same word by themselves ("under it"), which leads to the form alone. Plant up there and nothing built is counted in neither and told beside.
4. THE MEASURE ON WHAT IS NO CEILING: the twin itself has a thing there, or over it, out of reach of the wall's own cell, on 25% or more: MEND THE MEASURE FIRST; else it STANDS. What only the 2.5 ft rule counts is told beside, in no word.
5. CAN THE LOOKS TELL what is no ceiling: more went through than stopped on 40% of it or more, and on 20% or less of the right squares, by all looks or by those under 60 degrees off the wall: CAN. Under 20%, or over 30% of the right ones: CANNOT. Between: BETWEEN. (Why 20 and not 0: the depth reads deep through a pane. In a made-up yard drawn right, 15 to 20 in 100 right squares fail this. That is said, and is no proof of the number.)

#### (5) WHAT EACH OUTCOME LEADS TO (which cure is then DESIGNED; each still wants a rule of its own, written before its runs, and judged on the pieces of (8))
| words | what is designed |
|---|---|
| 4 = MEND THE MEASURE FIRST | the measure: a thing or an eave the twin itself has is no false solid; 6.16, 6.90 and the growth are told again by both measures. No cure of the map until then |
| 1 YES, 3 PHANTOM | A CEILING OUTSIDE THE LIDAR'S ROOF IS ASKED OF ALL WALKS THAT LOOKED: a share of the looks up at that place and height that stopped against those that went on or met the sky, in place of "two walks, however many looked". By the walks' own looks, never by the lidar. Not `roof-by-look` as it was (14 right, 78 wrong). Hoped for, no more: most of the 98.8, so 1.33 a foot back towards 0.9; a wall a ceiling hid comes back. BUT FIRST run 4's looks up: this twin's roofs are poor (the owner's word), so where it has empty air elsewhere than the lidar's roof and as many looks or more STOPPED at the ceiling on over half of the squares anybody looked up at, PHANTOM is not believed and is read as NOT TOLD |
| 1 YES, 3 REAL; or "under it" REAL, whatever 3 says, for those alone | THE FORM, not the belief: a roof seen from under is handed on with its height and thickness and open below, not as a block from the ground. It touches docs/MAPS.md and public/shade/fuse.js: the features session is asked first. No walk's look is dropped |
| 1 YES, 3 MIXED | both, the belief first |
| 1 YES, 3 NOT TOLD | runs 3 and 4, then the looks up at the ceilings are told; no cure by these walls |
| 1 PARTLY | the ceilings' part by 3's rows, the rest by the row of 1 NO |
| 2 NO GROWTH | by run 4: the growth was the laying's or the tie's, and no walk is chased for it; the ceilings are still asked by 1 and 3 |
| 4 or 5 NOT TOLD | nothing follows from that row |
| 2 CEILINGS | nothing else of the growth is chased. The 186 or so beneath it is as old as five walks and is 6.90's question |
| 2 WALLS or BOTH | the step with the most new solid when the ceilings are out is taken first. Filled: the filling asks that the walks did not look through what it fills. Own cells brought by an added walk alone: where that walk lies (its shift against the others at those faces), not the rule of the drawing. Own cells of several: 5's cure. The lidar's shape past its roof: where the walks moved it. A plane: what stands behind it |
| 5 CAN | counting looks through by square, against the neighbours (docs/SMALL-GAINS.md W35 and W36 are what it is to be compared with), first on the solid no lidar shape lies under |
| 5 CANNOT or BETWEEN | no such rule is written from these looks. That row waits for better depth or more looks |
| 1 NO | the hot tub or a way nobody has read: the squares are looked at by step before anything is designed |

#### (6) WHAT WAS CHECKED (a made-up yard proves the tool reads right, no number of the lot)
walls_split_yard.py plants each kind at the house of walls_why_yard.py and asks that the print tell it: a real eave and a phantom ceiling; a block that stood off the wall and is joined to it only by the ceiling; a wall drawn too thick; a bin that came with the last walk (the earlier ones looked through its place); a filled strip; a lidar shape moved out; a square that changed from own cells to ceiling; an outdoor unit the twin has, on a map that is right (word 4 says so); the same map by a twin laid 10 in off; a map against itself (nothing new); a map with no dump, an old dump, a dump of another map (not read). Every word on both sides of its number. A quick part of seconds before each run. selftest=whole, 2 to 3 minutes: surfaces.py's own dump of three made-up walks with ceilings in planes.json, the same walks with a long ceiling and with none, and the whole of it on files. The bench's words were run against a made-up store.
READ AGAIN BY ANOTHER, before any run (2026-12-31), and mended: the whole self-test wants pillow, which this task did not bring (run 1 would have ended there); the ceilings taken out took with them the walls they had hidden, so word 2 leaned to CEILINGS (made-up yard: 83% told, 71% now; and by surfaces.py itself, a yard with ceilings all along its front, made with and without them: of 4,034 squares solid without, 418 were lost, now none); word 3 mixed the ceilings under the lidar's roof, which are likely real, into the word that decides the cure of the others; plant overhead and the lock box were not told; no run was named whose word counts; and run 4 set seven walks against six where the question is seven against five. Held to walls_why.py on the same made-up maps, on grids that do not begin at one place: the same total and the same steps. The made maps byte for byte the same with the dump's word and without, with this code and the last, with the lidar and with none.

#### (7) THE RUNS (task shapes, free runner, one after another; SEVEN, FIVE, N, M and MW as in 6.99 (10))
| # | task | run | words | walks | pack | needs |
|---|---|---|---|---|---|---|
| 1 | shapes | sp75 | why=split made=nm1t beside=v12t graph=lm1 clean=c2 tie=tlm evidence=s7a othertie=tg9a otherevidence=s19 stands=M selftest=whole | SEVEN | M | the commit; nothing new made |
| 2 | shapes | sp76 | why=split made=nm1t beside=nm1o clean=c2 tie=tlm evidence=s7a looks=no | SEVEN | M | the same |
| 3 | make | mks | graph=lm1 nm1u:MW+tops nm1ou:MW+tops,only=N+1796846156385+1796674435810+1796506957481+1796332044737+1796247961444 nm1fu:MW+tops,only=1796846156385+1796674435810+1796506957481+1796332044737+1796247961444 | SEVEN | M | 1; not if its word 4 is MEND THE MEASURE FIRST, nor if 1 is NO and 2 NO GROWTH |
| 4 | shapes | spu | why=split made=nm1u beside=nm1fu graph=lm1 clean=c2 tie=tlm evidence=s7a stands=M | SEVEN | M | 3 |
| 5 | shapes | spf | why=split made=nm1u beside=nm1ou clean=c2 tie=tlm evidence=s7a looks=no | SEVEN | M | 3 |
4 is the question itself: five walks against seven, one laying. 5 is the newest walk's part; 1798409126535's is 4 less 5. 2 is a first look at the newest walk's part, before 3.
Times: 1 some 6 minutes, 2 and 5 a minute or two, 4 some 3 (ww7, which fetched and read the same, took 2 in all); 3 some 30 (mkm made three in 28). No Modal.
Checks before 1 and 4 are read: the total is walls_why.py's for that map (285 for nm1t by tlm and s7a; 190 for v12t by tg9a and s19, 0.89 a foot, among the lines of the other tie). nm1u is nm1 with a word that changes nothing: its total is nm1t's to the tenth, or 3 was made of something else. (By step nm1u may part a little from nm1t: its dump tells the planes the map took from those it did not, and the older dump does not.)
What 1 cannot say: v12t and nm1t part by two walks AND by the laying (g9a, lm1). 3's nm1fu, the five on lm1, is what tells the walks from the laying.

#### (8) LIMITS
These 20 faces have been asked by 6.16, 6.60, 6.61, 6.85, 6.89, 6.90 and 6.99. This is a diagnosis on them and may be; a rule made from it may not be passed by them alone. What is left to judge one: the ceilings of the whole lot away from these walls, the lock box, a wall dealt out beforehand, the first lot (no twin: its looks only), a new walk.
The twin has few of this lot's roofs, and those poorly: "empty air" overhead may be a roof its video never made. So 3 alone passes nothing.
The growth rests on few walls: the print deals them again, and says how much the first three hold.
A square is a foot, the twin's cell half a metre. "In reach of the wall's own" is not told apart from the wall.
"A thing that came between" and "a later walk that lies wrong" look alike here, and the print says so.
What a look goes through is asked of the depth, which reads deep through glass and short of nothing.

#### (9) SPECULATION, SO IT CAN BE CHECKED AFTER
Word 1 will be YES (the hot tub does not grow with the walks). Word 2 CEILINGS, with some 20 sq ft of filling left beside. Word 3: a covered deck's roof the lidar has is real; of those elsewhere fewer than half. If ceilings are most of it, the walls themselves did not get worse with two walks more, and the own cells got a little better (47.9 to 33.5), though part of that may only be squares that changed hands.

#### (10) WHAT CAME OF IT (2026-12-31; sp75 52900657777, sp76 52901187122, mks 52900658158, spu, spf; HARD but where marked)
The checks held: nm1t 284.8 sq ft and nm1u the same to the tenth; v12t 0.89 a foot by the other tie.
| | the word | by |
|---|---|---|
| 1 | YES: "anything else" is ceilings, 100% of 98.8 sq ft; no hot tub, nothing else | sp75 |
| 2 | CEILINGS: 197 to 285 sq ft with five and seven walks on ONE laying; with the ceilings out of both 174 to 196, so they carry at most 74% | spu |
| 3 | PHANTOM elsewhere than the lidar's roof: built overhead on 5 of 68 sq ft. Under it NOT TOLD (6 of 19) | spu |
| 4 | THE MEASURE STANDS: 5% on a thing the twin has | sp75 |
| 5 | CAN: more looks through than stopped on 78% of what is no ceiling and on 16% of the right squares (66 and 14 under 60 degrees) | sp75 |
PHANTOM IS BELIEVED by (5)'s own test: elsewhere than the lidar's roof, where the twin has empty air, the looks up went on over 60 sq ft, stopped on 0, nobody looked on 3. MIND: where the twin does have something overhead they also went on, on 5 sq ft, and stopped on 2: the looks up do not by themselves keep a real eave. Nobody looked up at 185 of the lot's 371.
THE GROWTH IS THE WALKS, NOT THE LAYING: 197 on lm1, 196 as v12t. The newest walk alone: 219 to 285, and with the ceilings out +6 (-14 to +25). So a walk more does not make the WALLS worse to speak of; the +22 of the two is within the deal (-1 to +43).
A SIGN NOBODY ASKED FOR: where two walks' ceilings lie over each other the planes part by OVER A FOOT IN HEIGHT on 61 of 75 sq ft (8 of 12 with five walks). The rule that wants two walks never compared their heights. The newest walk's planes lie in 60 of the 68 new.
WORD 5 IS LESS THAN IT SOUNDS (the core session's reading of the same table): of the 184 sq ft that is no ceiling some 100 lie in reach of the wall's own cell, a square and the walks' own place error, where no look can settle it.
NEXT, 6.101: ceilings of two walks that agree in height, and ceilings asked of all looks; for the walls a print only.

### 6.101 A CEILING IS ASKED OF THE WALKS THEMSELVES, AND A PRINT OF WALLS DRAWN TOO THICK (written 2026-12-31, BEFORE ANY RUN; study words `ceil-agree` and `ceil-asked`, both OFF; scan/tools/square_looks.py, walls_split.py `thick=yes`)
It follows from 6.100: its word 1 was YES, word 2 CEILINGS (74%, runs spu and spf), word 3 PHANTOM, and BELIEVED by the row of 6.100 (5): run 4's looks up are in, and elsewhere than the lidar's roof, where the twin has empty air, they went through on 60 sq ft, stopped on 0, nobody looked on 3.
TWO CURES WERE DESIGNED. A, the ceilings, is built whole, as two words. B, the walls drawn too thick, is built ONLY AS A PRINT: 100 of its 184 sq ft lie within 1.7 ft of the twin's wall, which is how far out a walk stands and a square, and no look can settle those; the rule can reach 70 at most.

#### (1) THE CAUSE, AS FAR AS IT IS KNOWN
HARD, by reading the app and surfaces.py, and from the logs:
- ARCore's plane is handed on as ONE last outline: not when it was seen, nor from where. The whole outline is painted. A floor is held to within 3 ft of boards seen; a ceiling has no such guard.
- Ceilings are far bigger than any underside: 73 of them over 4,805 sq ft on the live map (six walks: 30 over 2,494). The newest walk brings 60 of the 68 sq ft that were new.
- "Two walks" never asks whether their heights agree. Of 75 sq ft where two walks' lie over each other 61 part by more than a foot. BUT that is by ONE MIDDLE HEIGHT of each outline over the ground, and on a slope two outlines of one level soffit part by that too (made-up yard: a foot, with nothing wrong). So how much of the 61 is real is NOT KNOWN; run 1 and the makes tell it.
- The looks up do NOT guard a real eave as 6.100 counted them: where the twin HAS something built up there they went through on 5, stopped on 2, nobody on 4 (11 sq ft, few). Three faults of that count: it asks at the middle height; it does not ask the look to end HIGHER than the ceiling, so the wall under a real eave, a foot and a half farther on, counts as "gone through"; and what stops at a wall just behind counts as a stop of the ceiling. 6.100's words are not changed by it.
- MOST OF WHAT THE PLANES COVER NEVER STANDS IN THE MAP: 371 of 4,805 sq ft on the second lot. A judge asked of all of it would be passed by what no word changes, so it is asked of the 371 alone.
- THE FIRST LOT HAS NOTHING FOR ceil-agree: its logs say 0 sq ft where two walks' ceilings lie outside the lidar's roofs (one walk's alone, not taken, 727); 92 are taken in all, under the lidar's roof or a foot off it.
SPECULATION: gutters, window heads, siding and limbs above the phone are called "facing down"; an outline has no dent, so at a house's inside corner it spans open air.
NOT BUILT: a fresh reading of the raw planes (narrowness, place along the track): it would do again what twin-onref.mjs does, and no rule here would read it.

#### (2) THE TWO WORDS
Both only take away, and only what a ceiling claims: the walls it had hidden come back, the lidar's roof stays, a point named built keeps its name.
LEVELS: a plane is level, so its own height holds at every square of it. It is set in another walk's frame by the middle difference of the two walks' OWN ground, square by square within 15 ft round it (10 squares both saw; else of the whole map). Middle heights are not read.
1. `ceil-agree`: OUTSIDE THE LIDAR'S ROOF and the foot round it, two walks' ceilings count together at a square only where their levels there lie within **1 ft**. If no two do, each is one walk's ceiling, which is not taken there today either. Two that share no ground cannot be set against each other and count, as today. Under the lidar's roof, and where no lidar was read, one walk's ceiling is enough today, so the word asks nothing. It reads no look.
2. `ceil-asked`: ANYWHERE. Nine points of the square at the ceiling's level are put into every laid picture's raw depth within 16.4 ft. STOPPED: the depth ends within 1 ft of it, and not on a tree. THROUGH: it ends 1.5 ft or more past it AND 1.5 ft or more above it, or the cell is named clear sky and has no depth. Four of nine must speak; ten seconds of a walk are one word. A ceiling goes where 2 words or more went through and more than stopped, unless one walk alone has 3 or more there, half or more stopping. Several ceilings over a square: all must fail. NOBODY LOOKED, or once: it stays, and is counted.
WHERE ONE GOES the map is as if no ceiling had been drawn there, and no more: a look over a low shed at a ceiling's height says nothing of the shed, so the filling is not barred there (barred, a made-up lean-to of 100 sq ft whose inside nobody saw lost 39 of them; now 0). And where a ceiling goes in part, the walls of the walks' own under ALL of it come back, or what is left of it can cut a true wall into bits too small to keep.
| number | why |
|---|---|
| 1 ft, levels | one walk's depth wanders 6 to 10 in and two walks' grounds part by 2 to 4; it is the look's own foot. It was picked AFTER the 61 of 75 was seen; no other value was tried |
| 1 ft, 1.5 ft on, 4 cells, 16.4 ft, 10 s | walls_split.py's own (6.100) |
| 1.5 ft up | drawn eaves 2 and 3 ft deep, the plane 10 in too low: with no rise asked the wall under a real eave takes its outer foot. The design had 1 ft; 1.5 left at most 8 in 100 of any foot |
| 2, more than stopped, 3 and half | one word is one place error; a share does not loosen as walks are added; 6.90's guard for what one walk saw well |

#### (3) THE PRINT OF WALLS DRAWN TOO THICK (why=split thick=yes)
With the ceilings out, an outer solid square that is no wall of the walks' own is asked of the looks for which it is the FIRST solid thing. A look STOPPED in it (to 1 ft past), or ended BEHIND it (1 to 4 ft past, on what is solid), or neither, which counts against going. A word for each ten seconds, in two bands of height (1 to 2.5 ft; to 6.5 ft or 6 in under the top). It would go by 3 words behind, of 2 walks, over half of all, and 2 over half in the low band alone. A square on the straight line between two that stopped looks no more than 8 ft apart is a pane or a door and stays; so does a piece under 3 squares. A foot at a time, three at most. So a wall can step in and cannot vanish.
MENDED IN THE DESIGN: a pane was to be told by closing with a disc of 8 ft; the straight line between two stops does it without shutting a true step in the wall.

#### (4) HOW THE PIECES ARE DEALT
- Each walk is left out in turn: the others decide, it judges.
- The 20 walls in two halves of 10 by default_rng(6101). The print tells the FIRST half alone; the other is kept for a cure of the walls, should there ever be one.
- The ceilings over 6 ft from those walls; the twin's lock box, opened once by `lockbox=yes`; the first lot, which has no twin.
NOT FRESH: spu told the looks and the twin of these same ceilings before the rules were written. R2 and the halves can stop a rule; they prove little. The first lot's left-out walk, the lock box and the next new walk are what is fresh.

#### (5) THE PASS RULES (fixed now; no number is a word of a run, and none moves after)
Each word, and both together, against nm1u. R1 is asked only of the squares that stand in the map by a ceiling and by nothing else, over 2 ft from a wall of the walks' own (nearer, the wall stops the look with a ceiling or without).
| | asked of | passes at |
|---|---|---|
| R1 `ceil-asked` | a walk left out, each lot | of what the others let go of, 40 squares at least, it went through more than it stopped on 75% of its askings; the same on 20 squares or more with all that the greatest plane covers left out; and, where there are 40 squares they keep because looks stopped, it stopped as much or more on 60% |
| R1 `ceil-agree` | the looks of all walks, which the word does not read, each lot | more went through than stopped, at every ceiling there, on 75% of the squares it lets go of that anybody looked up at, 40 at least; the same on 20 or more without the greatest plane |
| R2 | the twin, over 6 ft from the 20 walls | of 20 sq ft or more that it finds built or empty up there, 80% empty |
| R3 | the lock box, once, when R1 and R4 hold and nothing fails | of 10 sq ft or more built or empty, 80% empty |
| R4 | nothing true lost | right wall squares lost 1 at most; squares with something built up there lost 3 at most; and of the fused model's cells emptied (score s7c, THE CHANGE, its line "empties") 4 right to 1 wrong, where the twin tells 20 |
| R5 | the walls | false solid falls by 5 sq ft or more in EACH half, and filling grows 5 sq ft at most |
Fewer than asked is NOT TOLD, never a pass and never a fail. THE WORD GOES LIVE ONLY IF R1 holds on the second lot, R4 holds, nothing fails, AND ONE PIECE THAT NOBODY HAD SEEN HOLDS: R1 on the first lot, or R3, or R1 of the next new walk left out. For ceil-agree the first lot cannot be that piece. The false solid a foot of wall is told and passes nothing. A map made with both words has R1 only if both have it.
TOLD BESIDE, IN NO RULE, so that a pass by luck can be seen: how often the looks went through where two walks' heights AGREE (as often there, and the height is no sign by itself: ceil-asked is then the word to prefer), and how often a left-out walk goes through all it looked at, let go of or not (89% or so by spu's count, so 75% alone is not hard to reach; what holds the word honest is what is kept, R4, and the unseen piece).
THE PRINT'S WORD, first half: GO at 10 sq ft of false solid or more, 4 false squares to 1 right or better, and of the RIGHT squares a look crossed 20% or fewer looked through, in all and in each step (the lidar's shape, a wall plane, filled) with 10 asked. A step over 30% is left out for good; if that leaves under 10 sq ft, CLOSED. STOP under 5 sq ft or under 2 to 1. Else BETWEEN.

#### (6) WHAT WAS CHECKED (made-up yards: they prove the code, no number of the lot)
- The words off: surfaces.py's files, its log and the dump the same as the last commit's byte for byte (but the time of making, written in one of them), two yards, with a lidar and with none, `default`, `default asked-share`, `default asked-share tops`, on Python 3.11 and 3.12: 24 of 24.
- Real eaves 1, 2, 3 ft deep, the plane 10 in low, right, 10 in high: at most 8 in 100 of any foot goes, none of the first. A ceiling where there is none, by the foot from its wall: 0, 22, 97, 100 in 100 go. Nobody looking 0 of 48; one look 0 of 48; a porch roof seen from under by one walk and from outside by another 0 of 72; a soffit over ground that climbs 3 ft 0 of 24; a plane grown past its eave: of the eave 0 of 12, of the rest 35 of 41.
- `ceil-agree`: two walks 8 in apart stay; 2 ft apart 48 of 48 go; where one walk's lies alone, under the lidar's roof, with no lidar, with no ground in common: nothing.
- READ AGAIN BY ANOTHER before any run (2026-12-31), and mended: R1 was asked of all the planes cover, not of what stands in the map; the filling was barred under what went, and a wall half hidden was cut to bits (above); R3 passed with nothing told, R5 with a tenth of a foot, R1 with one plane; and what a NOT TOLD leads to was not written. The made-up walks' files said a wrong height of their ground, so surfaces.py had never been asked with walks whose zeros part: mended, and two walks whose zeros part by 1.5 ft have one plane at one level.
- A great ceiling of one walk's alone, seen through on 180 sq ft, judges neither word. A lot turned, moved and 6% larger gives the same. 73 planes over 7,100 sq ft and 3,780 pictures: 15 s, 0.15 GB.
- Through surfaces.py, solid squares as made / ceil-agree / ceil-asked / both: a phantom at two heights 28 / 1 / 8 / 1, at one height 20 / 20 / 0 / 0, a garden wall under it 4 / 4 / 4 / 4, the house 469 each time. With no lidar ceil-agree changes nothing.
- The print: a right wall with windows and a glass door loses nothing, walks 5 or 8 in apart, or every depth 10 in too far; drawn 1 ft too thick 0 of 51 found, 2 ft 8 to 50 of 104, 3 ft 51 to 69 of 159; a bin, a thing with nothing behind it, an inside nobody saw: 0.
- The pass rules on maps with a phantom and with a real eave let go of; the bench's words refused where they are wrong; the update's Python 3.11 (all of it) and 3.12 (the quick tests: no pillow here).
WHAT THE YARDS SAY THE WORDS CANNOT DO: `ceil-agree` takes a REAL eave whole where one of two planes is 1.5 ft too low (24 of 24): its judge counts it (looks stopped there), and it is why it is judged by the looks. A bare limb is not a stop, so what is under one may go by the looks (5 of 24). The print finds next to nothing within a foot of its wall.

#### (7) THE RUNS (free runner, one after another within a task; SEVEN, M and MW as in 6.99 (10))
| # | task | run | words | walks | pack | needs |
|---|---|---|---|---|---|---|
| 1 | shapes | spt | why=split made=nm1u graph=lm1 clean=c2 tie=tlm evidence=s7a stands=M thick=yes selftest=whole | SEVEN | M | the commit; nothing made |
| 2 | make | mkc | graph=lm1 nm1a:MW+tops+ceil-agree nm1s:MW+tops+ceil-asked nm1b:MW+tops+ceil-agree+ceil-asked | SEVEN | M | the commit |
| 3 | shapes | spa | why=split made=nm1a beside=nm1u clean=c2 tie=tlm evidence=s7a looks=no | SEVEN | M | 2 |
| 4 | shapes | sps | why=split made=nm1s beside=nm1u clean=c2 tie=tlm evidence=s7a looks=no | SEVEN | M | 2 |
| 5 | shapes | spb | why=split made=nm1b beside=nm1u clean=c2 tie=tlm evidence=s7a looks=no | SEVEN | M | 2 |
| 6 | score | s7c | clean=c2 tie=tlm placed=p3 made=nm1a+nm1s+nm1b against=nm1u now=no | (empty) | 1796674435810 | 2 |
| 7 | make | mkf | graph=ly5 u11b:mend=yes,sky=2:15:30,study=default+asked-share+tops+ceil-agree+ceil-asked | (empty) | 1796420902873 | 2; R1 of ceil-asked on the first lot (ceil-agree has nothing there) |
| 8 | shapes | spl | the words of 3, 4 or 5, whichever is to go live, and lockbox=yes | SEVEN | M | 3 to 7 read: R1 and R4 HOLD, nothing fails; ONCE |
R1 stands in the log of 2 and 7 (lines with 6.101 R1), whichever words act: nm1b's tells both. 2 takes some 30 minutes, 1 some 6, 7 not timed; the others a few. No Modal.
Before 3 to 6 are read: each map's log names 371 sq ft or so of ceiling, and walls_split says 0 new squares or how many. nm1u stands as the map without only while nothing else that surfaces.py reads has changed since it was made (these words off give the same bytes); else it is made again with 2.

#### (8) WHAT EACH OUTCOME LEADS TO
| outcome | then |
|---|---|
| a word passes as (5) has it | live by the study default, with its word to turn it back (`old=ceilagree`, `old=ceilasked`) and its row in LIDAR-GATES. Both only if each passes alone and the map of both passes; if one does, that one |
| all that, but not R5 | may still go live, for the ceilings; the walls are another question |
| R1 and R4 HOLD on the second lot, nothing fails, and no unseen piece is told (the first lot and R3 both NOT TOLD) | not live; a SMALL-GAINS row; the next walk is that piece |
| R1 NOT TOLD on the second lot | nothing is said of the word; as the row above |
| R2 NOT TOLD (likely: the ceilings lie along the walls) | it neither passes nor stops; the whole lot's count is told beside, and was known before the rules |
| ceil-agree passes, but where heights agree the looks went through as often | ceil-asked by itself is preferred, if it passes; else ceil-agree is live for what it takes, and said to be no sign |
| R1 FAILS for ceil-asked | the looks do not tell them apart: closed |
| R1 FAILS for ceil-agree | two heights are no sign of a phantom: closed, and ceil-asked is judged by itself |
| R2 or R3 FAILS | not live; the twin's few roofs there are looked at by eye first |
| R4 FAILS | which feet were lost is looked at; no number is moved |
| over half of the ceilings elsewhere looked at by nobody | the floors' guard for ceilings (within 3 ft of something seen at that height), as a rule of its own |
| THE PRINT: GO | a word for the map is DESIGNED, and judged on the half not told here and the first lot; the core session's word first |
| STOP, CLOSED | closed; what is left at the walls is where the walks stand |
| BETWEEN | goes nowhere until there are more looks |

#### (9) LIMITS
The twin has few of this lot's roofs, so "empty" may be a roof its video never made: R2 alone passes nothing. An error of depth all walks share is seen by no left-out walk. The foot by a wall is never settled by a look. A ceiling the map REFUSES still hides the walls under it (LIDAR-GATES 5 (c)): that mend ADDS solid and wants a word and a run of its own. A real roof the lidar lacks is still handed on as a block from the ground: a matter of the form, for the features session to be asked. The first lot's outcome is told by counts alone. A pale soffit without depth that the labeller calls sky counts as gone through, for every walk alike: the log says what share of the pictures went through by that name alone.

#### (10) SPECULATION, SO IT CAN BE CHECKED AFTER
ceil-agree lets go of less than the 61 in 75 makes one think, for part of it is the slope. ceil-asked takes most of the 60 sq ft the looks went through and a third of what lies under the lidar's roof. The false solid falls from 1.33 a foot to about 1.0. The print: one chance in three that it says GO; BETWEEN or STOP is likelier, for too few squares.
Cost per new walk: some 15 s of one core for seven walks' worth of pictures (made up); on a real map not timed (the log tells it). No picture, no model, no card; the phone could do it.

#### (11) WHAT CAME OF IT (all seven runs read, 2026-12-31; run 8 not made: nothing earned the lock box)
HARD (spt 52918256418, mkc 52918256184, spa 52925684109, sps 52925894720, spb 52926036059, s7c 52925684270, mkf 52925683799):
| | ceil-agree | ceil-asked | both |
|---|---|---|---|
| R1, second lot | NOT TOLD: 4 squares told of 40 (4 of 4 gone through) | NOT TOLD: 15 squares of 40 (75 of 75 askings gone through) | NOT TOLD |
| R1, first lot | nothing to ask | NOT TOLD: 1 square | |
| R2 | NOT TOLD (empty 11, built 0) | NOT TOLD (7, 0) | NOT TOLD (18, 0) |
| R4, squares | **FAILS**: 4 of the 11 with something built up there lost, 3 at most | holds: 0 lost | **FAILS**: 4 |
| R4, the fused model's cells emptied | holds: 51 right, 8 false | **FAILS**: 15 right, 7 false (4 to 1 asked) | holds: 63, 8 |
| R5 | holds: 28 and 16 sq ft less | FAILS: 6 less, 4 more | holds: 34 and 21 |
| false solid a foot of wall, 1.33 before | 1.12 | 1.32 | 1.07 |
NEITHER GOES LIVE, by the rules as written. No number was moved. Both are kept, off (SMALL-GAINS W43, W44).
- The print of walls drawn too thick says STOP: nothing at all would go. Closed.
- MOST CEILINGS WERE LOOKED UP AT BY NOBODY near enough: 4,164 of the 4,805 sq ft the planes cover. So the looks can neither take nor keep them; more walks of the same kind will not change that, a walk that looks UP at the eaves from within 16 ft would.
- THE HEIGHTS DO PART, by the planes' own levels, slope taken out: 101 of 379 sq ft within a foot; 107 part by 1 to 2, 112 by 2 to 3, 59 by over 3. So (10)'s guess, that much of the 61 of 75 was slope, was WRONG.
- 63 sq ft came NEW in each of the three maps: the walks' own walls that a ceiling had hidden (`walks' own walls added` 288 to 504 sq ft), let out by the mend of (2)'s last lines. At the 20 walls 8.9 of it, 8.2 where the twin has empty air. So that mend ADDS, some of it false, and it is why ceil-asked gains nothing at the walls. The mend is not to be taken for free.
- Of the lawn's light, 0.5% moves nearer the twin's, 0.0% farther (ceil-agree).
THE BETTER QUESTION. Whether the ceiling is there was asked; not what is made of it. The map's own code already tells them apart: SOLID 9,551 sq ft, A ROOF OVER OPEN AIR 751 (371 of it ceilings). Then structures.json hands both on as ONE kind, solid to the ground. A real eave 7 ft up handed on as a wall is wrong as well, and the phantom does its harm by the block under it. With the ceilings out of the solid the false solid is 0.90 a foot (spt), better than either word. That is 6.102.

### 6.102 The roof over open air handed on as one (2026-12-31: designed, attacked and built, everything OFF; read the same day: too few to say, (12))

#### (1) THE QUESTION, AND WHAT IS KNOWN
surfaces.py tells a roof over open air (kind 7 of its own map) from a wall. structures.json does not: a ceiling the walks saw from below goes out as kind 4, and fuse.js stands kind 4 from the ground up. So a roof's edge 7 ft up is a wall, and a ceiling that is not there does its harm by the block under it.
HARD, before the build: only CEILINGS go out so, 371 sq ft on the second lot. 122 of them have no top and stand nowhere already, so 249 stand as blocks. The other 380 sq ft of roof over open air are the lidar's own eaves and go out as no claim: not touched here. `kinds` stays as it is, so the false solid at the walls (1.33 a foot) CANNOT move by this; the 0.90 of 6.101 (11) is another way of counting and no gain. MIND: away from the lidar's roof most ceilings are not real (built on 5 of 68 by the twin). Opening the air under them is right either way; the roof left standing there is probably false. So there are two arms.

#### (2) THE LAYER (surfaces.py, study word `roof-open`, OFF; not in the default)
`structures.json` gets `roofUnder`, one byte a square on the same squares: 0 not a roof over open air; 15 to 254 its underside in decimetres over the ground; 255 such a roof whose underside is not known or under 5 ft. `kinds`, `tops`, `seenTops` and every other file stay as they are to the byte.
- Which squares: a 4 for a ceiling alone, where two pictures or more saw NOTHING stand or lie: not where the map's own walls, boards or standing cells are.
- How high: the ceiling's own level less that walk's ground at the square (square_looks.py `rows_of`), the LOWEST where several lie over each other. No middle height over sloping ground.
- The log says how many sq ft have an underside, how many not, how many stay blocks and for what, the undersides at 20, 50 and 80%, how many have no top and how many a top under their underside. With `tops`, also THE LOOKS UNDER THEM: on how many squares more lines of sight go through than end between 1 ft up and a foot under the roof.

#### (3) THE FUSING (fuse.js `ROOF_OVER_AIR`, 0 as it ships)
1: a cell's share of such squares is open below the metre layer its underside lies in, and stands in that layer whole. 2: open below, and no layer put where the block did not reach (a layer it reached into, even by a little, is filled whole). The walls that share the cell stand as they did (`blockShare`). A cell on the lidar's own roof or structure is left alone. The kind stays 4: no rain comes through. The fusing's version is 13 off and 17 on. What takes "a wall's top" (the solve of 6.45, the cells as light) asks `builtTopAt`, so the roof's own layer is not thinned as plant.
A slab is a whole layer, so it may hang up to 3 ft lower than the roof does, never higher: on purpose, the file has no finer layers.

#### (4) WHERE THE DESIGN WAS WRONG AGAINST THE CODE, AND WHAT WAS DONE
- "The lawn under it counts as lawn again" is true only from 6.6 ft (2 m) up. The shade map asks a metre over the grass (`solidAtGrass`), and a roof at 5 to 6.6 ft stands in that very layer: that lawn stays dropped, as today.
- A roof with no place in the file (over its top layer) would have been opened and then lost. Such a square stays the block it was.
- A walk's own size (`asc`) was known only to the words of 6.101; without it a level is off by the walk's scale. Now this word asks for it too.
- "More lines go through than end": a line that goes through is counted once in every foot of height it crosses, one that ends only once. So the lines through are taken as the most in any ONE foot: never more than they were.
- What is left of a cell when the roofs' shares are taken from the whole was 0.0000001 by rounding, and the scorecard calls any such cell full. Under a hundred-thousandth is nothing now.
- NOT CHANGED, TOLD: "stands" is asked of a square's whole column, and a roof's own front edge, blurred by the depth over 16 in, stands by it. In the made-up yard a REAL eave 2 ft deep keeps 14 of its 16 sq ft as blocks, a porch 19 of 64, a ceiling that is not there none of 42. So the guard errs to the safe side and leaves real eaves mostly as they were. The log tells how many squares are left as blocks with nothing standing over a foot under the roof; whether the guard is to ask that instead is a question for after the runs.
- The scorecard's self-test failed at the tip before this work: it still expected the thicket that UNBUILT_BY_LOOK took away on 2026-12-25. Three expectations mended; nothing it measures was touched.

#### (5) THE PASS RULES (written before any run; no number moves after)
The scorecard's line "makes thinner" calls a cell false whenever something still stands in it, so it cannot judge this. A new print, only with the switch on: BY SHARE. For every cell whose part of wall or roof changes by 5% or more: is the new part nearer the twin's? Where the twin saw air or a plant, all that stands is too much. Where it saw something built, only TOO LITTLE is a fault, for it says how much of the cell a thing 8 in thick fills (a wall 40% of a half-metre cell at most, a level roof 20% of a metre's layer), and the map draws both by whole square feet. Not counted: what the twin did not see, what it calls built only for lying inside walls, the lidar's roofs.
| | asked of | passes at |
|---|---|---|
| R0 | the map with the word beside the same without | 0 squares new, 0 gone, 284.8 sq ft in all. Else stop |
| R1 | the score's line "empties" | 30 told at least; right 4 times false or more |
| R2 | BY SHARE, all changed cells | 60 nearer or farther at least, in 3 places (8 m wide) at least; nearer 3 times farther or more, and the same without the place that came nearer most; and under the roofs, the cells with something built that went farther at most a quarter of the empty ones that came nearer |
| R3 | the light, June and April | the lawn "farther" no more than "nearer"; a cell's error not up by 0.1 |
| R4 | FRESH: the first lot, THE LOOKS UNDER THEM | 40 squares; more through than ended on 75% |
| R5 | FRESH: the lock box, once, the passing arm alone | R1 with 10 told, and by share nearer 3 times farther |
Fewer than asked is NOT TOLD: no pass and no fail. The score prints the words of R1 to R3 (R5 with lockbox=only); the first lot's make prints R4's.
READ AGAIN BY ANOTHER before any run (2026-12-31), and mended: (a) BY SHARE held the map to the twin's number itself. So a true wall taken away whole (all of the cell to nothing, for the twin's 40%) read as NEARER, and a true roof stood up (all of the layer, for its 20%) as FARTHER: the question asked after lost walls could not have found one. (b) Told cells that came neither nearer nor farther counted toward the 60. (c) One ceiling could have passed R2 alone: in a made-up yard 63 cells of one place did for the count. Hence the 3 places, and the best one left out.
NOT FRESH: s7c's 51 to 8, the looks at these walls (6.100), the 0.90. A pass of R1 to R3 confirms and does not discover. The first lot can say that looks pass under ceilings, not that a roof is real.
Told, in no rule: the false solid a foot, both ways of counting; "makes thinner", with its fault; walls in air the twin saw empty; how much stands higher than the block did.

#### (6) THE RUNS (free runner, one after another within a task; SEVEN and M as in 6.99 (10))
| # | task | run | words | walks | pack | needs |
|---|---|---|---|---|---|---|
| 1 | make | mkr | graph=lm1 nm1r:mend=yes,far=25:1:never,sky=2:15:30,study=default+asked-share+tops+roof-open | SEVEN | M | the commit |
| 2 | make | mkq | graph=ly5 u11r:mend=yes,sky=2:15:30,study=default+asked-share+tops+roof-open | (empty) | 1796420902873 | 1 (same task) |
| 3 | shapes | spr | why=split made=nm1r beside=nm1u clean=c2 tie=tlm evidence=s7a looks=no | SEVEN | M | 1 |
| 4 | score | s7e | clean=c2 tie=tlm placed=p3 made=nm1r now=no set=roof_over_air=1,itself=1 | (empty) | 1796674435810 | 1 |
| 5 | score | s7f | the same with set=roof_over_air=2,itself=1 | (empty) | 1796674435810 | 1, 4 (same task) |
| 6 | score | s7g | the passing arm's words and lockbox=only | (empty) | 1796674435810 | 2 to 5 READ; ONCE |
`itself=1` sets the map beside itself as fuse.js ships. A newer run of a task pushes out one that waits: one at a time. No Modal.

#### (7) WHAT EACH OUTCOME LEADS TO
| outcome | then |
|---|---|
| R1 to R3 hold for arm 1, and R4 or R5 | arm 1 live, by (8) |
| arm 1 fails only by the roofs' own layer, arm 2 holds all | arm 2 |
| R1 to R3 hold, R4 and R5 NOT TOLD | off; a SMALL-GAINS row; the next walk is that piece |
| "built that went farther" fails in both | those squares are looked at; the GUARD is designed again, not the number |
| R1 or R2 NOT TOLD | off; nothing is said of it |
| R3 alone fails | off; where the lawn went darker is looked at |
| R4 or R5 FAILS | off, whatever the twin said |

#### (8) BEFORE IT GOES LIVE, IN THIS ORDER
1. The features session is told, and answers: `roofUnder` is new and `kinds` is not changed; the version goes from 13 to 17, so every kept fused file is made again; a cell of kind 4 may have air under it, so from 6.6 ft up its lawn is lawn again and a lawn's area and sums move a little; a record's `solved` that was asked under 13 is read "anew since" until that map's next update.
2. The water session is told: the kind stays 4, still a building to its wind though there may be air under it; no rain reaches the ground there; the layer is there if it is wanted.
3. `roof-open` goes into the study default (its way back: `old=roofopen`), both maps are updated, and only then the switch in fuse.js, which redeploys the scan site by itself.

#### (9) WHAT WAS CHECKED (made-up yards: they prove the code, no number of a lot)
- OFF: surfaces.py's four files and its log are the last commit's to the byte (but the time of making, written in one of them), with a lidar and without, Python 3.11 and 3.12. fuse.js: 12 made-up yards of random squares, and 25 others by the second reader, the model the last commit's to the byte, on a record with the layer and on one without; the last commit's fuse.js reads the new record as the old. The scorecard with no switch set: its print and its file the last commit's.
- ON, surfaces.py: kinds, tops, seen tops and the map the same; undersides 7.9 ft for roofs drawn at 8 and 8.5; no wall, post or low wall under a roof told open.
- ON, fuse.js (scan/test/roof-over-air.test.js, in `npm test`): an eave 8 ft up alone and in one cell with its wall; a porch and its posts; a ceiling over the lawn whose block ended under it (arm 1 stands it up there, arm 2 leaves nothing); a wall under the eave; an unknown underside; an eave under the lidar's roof (nothing changes); an old record, one that cannot be read, one too short; a plant under it, a crown over it, a slope, two undersides in one cell; the noon sun stopped and one 20 degrees up let in; the solve; the words of (5) on both sides of every number; the score whole.
Self-test of the word: `python -I scan/tools/roof_open_yard.py`, a minute.

#### (10) LIMITS
(a) A true wall that no two pictures saw, under a ceiling, loses its foot: R2 asks. (b) Arm 1 stands a roof 7 ft up where there was a block 3 ft high, and most ceilings are not real: R2 counts it, arm 2 answers it. (c) The slab may hang 3 ft low: a roof at 7 ft can leave 4 ft open. (d) Lawn under eaves joins the lawn's sums. The score does not see the columns under the lidar's roofs, about half of all cells, or whether a roof up there is real (the twin has few roofs). (e) R4 is weak and may not be told: the first lot has 92 sq ft of ceilings in all (6.101), some with no top; all lie under the lidar's roof or a foot off it, where the fusing changes nothing; and squares where two pictures saw something stand are out before the looks are asked. It checks the layer, not the fusing. R5 is the piece that counts.
Size: 249 sq ft at the most; the lawn's light moves by some 0.5% or less. Were the lidar ten years old and wrong there: docs/LIDAR-GATES.md.
COST PER NEW WALK: next to nothing (no picture is read, no model, no card; some hundreds of bytes more in the record). A part of a second on a made-up yard; on a real map the log tells it.

#### (11) SPECULATION, SO IT CAN BE CHECKED AFTER
R1 near 40 told, if the guard leaves enough of the 249 sq ft; by the made-up eave it may well leave too little, and then R1 or R2 is NOT TOLD. A ceiling that is not there gives arm 1 one false layer up there for each two or three it empties, so arm 1 passes R2 only if a good part of the ceilings is real; arm 2 passes where the blocks end under the roofs, and does as badly as arm 1 where they reach into the roof's layer. The lawn hardly moves.

#### (12) WHAT CAME OF IT (five runs read, 2026-12-31; run 6 not made, so the lock box is still shut)
HARD (mkr 52933847158, mkq 52936188659, spr 52936188702, s7e 52936188157, s7f 52936565293):
| | arm 1 | arm 2 |
|---|---|---|
| R0 | holds: 0 new, 0 gone, 285 sq ft | the same map |
| R1, cells emptied | NOT TOLD: 7 right, 0 false (30 asked) | NOT TOLD: 7, 0 |
| R2, by share | NOT TOLD: 20 nearer, 4 farther, 2 places (60 and 3 asked) | NOT TOLD: 20 nearer, **0** farther, 2 places |
| R3, light | holds: nothing on the lawn moves | the same |
| R4, first lot | NOT TOLD: 31 of 32 squares gone through (40 asked) | |
So it stays OFF, by the table of (7): too few, and nothing is said of it. What was told is all one way for arm 2, so it is kept (SMALL-GAINS W45). On the second lot the looks went under 54 of the 54 squares with lines enough, 25,652 lines through and 2,199 ended. The false solid with roofs not counted as wall: 1.21 a foot for 1.33.
WHY SO FEW: of the 371 sq ft of ceilings 166 pass the guard with a height, and 103 of those stand nowhere today for want of a top, so only 63 change anything.
THE GUARD'S GREATEST PART IS DECKS, WHICH NOBODY HAD COUNTED: **117 of the 371 sq ft have a deck's BOARDS under the ceiling**, seen by the walks. The map drops the deck there (`deck & ~roofed`) and hands on a solid block from the ground to over the ceiling. Whether the ceiling is real or not, that is wrong: a deck was seen. (CORRECTED the same day, 6.104: how these boards were seen was not known when this was written. Of the lot's boards 92% are an ARCore floor plane's outline alone, the same sort of witness as the ceiling. So "a deck was seen" is to be shown, not given.) (38 sq ft have walls under them, rightly a block; 18 other things.) That is 6.104.
(11)'s guess was right in its main part: too little left, NOT TOLD.

### 6.103 The strays away from walls: a count, and what nobody else saw drawn quietly (written 2026-12-31, BEFORE ANY RUN; two prints built, everything OFF, no map and no page changed; scan/tools/tune_dots.py --hang, scan/tools/asked.py judge_far)

#### (1) THE QUESTION, AND WHAT IS KNOWN
The owner, 2026-12-25, of the 3D view: "very busy, blobby, and imprecise... Ground and objects just don't have a clear shape that's discernable from the points." docs/SMALL-GAINS.md had one thing about it never counted: how many points hang in open air where nothing stands, and whether the share of the other looks that agree (6.71) finds them.
HARD, before the build, by the code and the logs:
- A dot the others do not bear out (a share under half) is already drawn at a third of the size and 28% of its colour (together-view.js). Taking such dots out would change almost nothing the eye sees.
- A dot NOBODY else looked at is drawn at 1.9 of 3 in size and 62% of its colour. They are 38 in 100 of the ground, 40 of built, 54 of low plants, 89 of trees (the bench's map nm1u). No asking can call them strays.
So this is a COUNT first. No weight for the map is designed here, and nothing is taken out by any outcome.

#### (2) THE COUNT (bench task `dots`, word hang=yes; second lot only, for the twin judges)
A dot HANGS where every 4 in box within the ball about it was seen EMPTY by the twin's air, and no sure matched photo point of either capture stands in that ball. (Matched points, not depth: they show the thin things the twin's depth misses.) Heights are set by the middle of the ground in the dot's 12 ft tile, or by the file's own zero where that has under 50 dots.
- HIGH: 2.5 ft up or more, a ball of 2 ft. LOW: 1.25 to 2.5 ft, a ball of 1 ft. The file keeps heights in tenths of a metre, so these lines lie within 2 in.
- Left out: the lock box (fold 3), with every dot whose ball reaches into it; dots laid along a photo's line (`used` 4), which have no depth of their own.
- FALSE CALLS: of the dots that 90% or more of the others bear out and 10 pictures or more saw, how many are called hanging, of those the twin can judge. A walk over 2% by itself (300 such dots or more) is left out of the rest and named by its number in the file; the walks left out may hold a third of such dots at most.
- TOLD: the same dots put 5 ft up and 5 ft to four sides: how many are called hanging then.
- THE READER: every box of the ball seen empty. Only if TOLD is under 30% so (HIGH), nine boxes in ten seen empty and nothing standing in any; false calls, walks left out and TOLD are then all taken again by it. Which one is used hangs on TOLD alone, never on what is found.
- ONE PLACE: H1, H2, M, Q3 and L are asked twice, the second time without the one 26 ft square that holds most of what speaks for them. A car moved, a hedge cut or one pane of glass is no word.
- LOOKED THROUGH THOUGH REAL: a share under 10%, over 2 ft from every clean wall, deck and square of ground, over 3 ft from every clean trunk (nothing is asked of trunks), yet within 4 in of something the twin saw stand.
- THE MAP'S PART, 1.25 to 8 ft up, divided by TOLD: 1 ft squares with 3 or more built dots, and 1 ft cubes with 3 or more plant dots, every one of them hanging, AND half of them or more with a share under 10%: a weight made of the share can change no other. (Told beside it: how many hang whole.)

| | rule, fixed now | asked of at least |
|---|---|---|
| H0 valid | HIGH: FALSE CALLS 2% at most and a third of such dots at most in walks left out, else VOID; TOLD 30% or more, else NOT TOLD | 5,000 judged dots |
| H1 MANY / FEW | built, low plants and the rest, HIGH: 3 in 100 or more hang, less the false calls and divided by TOLD, and twice what the false calls alone would give. MANY only with its fullest 26 ft square: ONE PLACE | 20,000 judged |
| H2 the asking finds them | of the hanging ones that were asked, half or more have a share under 10%, with and without the fullest square | 2,000; 1,000 without |
| H3 thin things | LOOKED THROUGH THOUGH REAL is 10% at most of itself and the hanging ones under 10% together | 1,000 |
| M the map | 100 squares, or 300 cubes, without the fullest 26 ft square | H0 holds |
LOW enters no rule but M, and M only where LOW passes H0's own numbers.

#### (3) THE SAME WITH NO TWIN, ON BOTH LOTS (study word `asked-far`, OFF; it prints, lines ASKED-FAR, and changes no file)
Each walk is left out in turn and its looks from under 13 ft are asked of EVERY point of the others: is something THERE, is it CLEAR (nothing stands within 2 ft of it), or NEITHER. By kind and by the share the rest gave it; what the rest's votes under 10% were (seen past, or stopped short of); each walk's size on the map, for a point's height is asked about in the walk's own metres and the cameras are in the map's: a walk over 1% off is named.
RULE L, each lot: of built, low-plant and other points with a share under 10% that are there or clear, 80% or more are clear, with and without the fullest 26 ft square; 1,000 a lot at least, 500 without; and in two thirds of the judging walks with 200 or more, of which there must be two. Glass, wires and moved things pass for strays here, so L can only allow a design, never a taking out.

#### (4) THE ONE THING THAT MIGHT CHANGE THE VIEW: QUIET (NOT BUILT; both prints work it out)
A QUIET dot: the map's own ground or built, nobody else looked at it, and 3 or more dots of its own sort that half or more bear out stand within 2 ft. It would be drawn as a weak dot is today: small and faint, never gone. A dot with none borne out near it stays as it is, so a lot with one walk changes little. Trees, low plants and the rest are not touched.
"Bold" is a share of half or more, or nobody else looked and not quiet; today's bold is a share of half or more, or nobody.
| | rule, fixed now | asked of at least |
|---|---|---|
| Q1 | off the twin (6.71's way): walls at 80 in 100 15% nearer than today's bold, ground 10%; neither farther at 50 or 95; the walls, and the 12 ft tiles, drawn anew 400 times: the bad end of the 90% range still nearer | 5,000 dots, 10 walls, 30 tiles |
| Q2 | of the twin's square feet with a bold dot of their own sort within 1 ft today, 97% still have one: walls and ground each | 200 each |
| Q3 | quiet dots within 4 in of anything the twin saw stand: 15 points in 100 fewer than dots with a share of half or more: ground and built each, with and without the 26 ft square with most quiet ones in empty air | 5,000 each |
| Q4 | the FIRST lot, by the walk left out: quiet points there 10 points in 100 fewer than those with half or more: ground and built each; and in two thirds of the judging walks with 300, two at least | 2,000 each |
Under the least is NOT TOLD, which is not a pass. A dot nobody else looked at may still have been seen well, by one pass from near. So Q3 tells, in no rule, how the quiet ones that 10 pictures or more saw fare; if they stand less than 15 points in 100 behind the borne-out ones, those are left bold in what is built. Only when Q1 to Q4 HOLD is the word `quiet-near` built: write_cloud, after one dot a cube is kept, writes 254 in place of 255 for such dots (today's page reads it as 255), and the page gets one line.

#### (5) WHERE THE DESIGN WAS WRONG AGAINST THE CODE, AND WHAT WAS DONE
- CLEAR as designed asked every cell about the point's pixel to lie 2 ft BEYOND it. In a drawn yard that called 30% of strays 2.6 to 5 ft over a lawn clear: the lawn under them, seen at a slant, is less than 2 ft farther on. Now each of 150 lines through the 2 ft ball is asked by itself: none may END in the ball, and half or more must go right through; a line that stops before the ball did not see it. 96%, and still none of a fence, a railing, a wall or what stands 6 in before one. That is the count's own meaning of hanging. THE PRICE: a twig the depth never caught is called clear too (81%, against none before). L was never to take anything out; this is one reason more.
- `aside(whole=False)` does not give the full answer's "something stands near": it stops at the first box nobody could tell. Its "hangs" is right. The count has a reader of its own, whose "hangs" is the same (tried); "stands" is said wherever something does.
- The map's own built dots are `used` 2; 3 is what the map LEFT OUT (a loosely placed walk's). M asks 2 alone; 2 and 3 together are told beside it.
- tune-make.sh lets through only the lines it knows; ASKED-FAR was added.
- Not said by the design, set now: H1 to H3 are asked of built, low plants and the rest together (a tree's twigs are missed by the twin's own depth); FALSE CALLS are shares of what the twin can judge, not of all.
- (3) works from every point, not from 240,000 drawn by lot: QUIET needs the neighbours, and a sample has too few.
MENDED AT THE SECOND READING (the same day, still before any run):
- H0's false calls could not fail: every walk over 2% was taken out first, and what was left was then asked to be under 2%. So the walks taken out may hold a third at most.
- TOLD under 30% was called VOID. It is the twin's air that is silent there, not the count that is wrong: NOT TOLD. It may well come to that: with the first clean twin's air, tree points put 15 ft wrong on purpose were called wrong 0 to 3% of the time by this very reader (6.14). Hence the second reader.
- H1 was not made up for TOLD, so a twin that finds one stray in three would have said FEW; and with 2 in 100 called falsely, 3 in 100 found would have been MANY.
- M counted squares that hang but that nobody else had looked at: no weight made of the share could change one.
- No word was safe from one thing in one place; L and Q4 could pass on the word of one walk.

#### (6) WHAT IS FRESH
Spent: fold 3 for plants and light; its one opening is 6.102's and is not touched. Q1 on walls is half foretold: 6.71 had what nobody else looked at 12.1 / 23.1 / 34.3 in off, against 6.6 / 14.2 / 23.7. So it is also told on the newest walk's dots alone, in no rule. Fresh: H0 to H3, M, L, Q2, Q3, Q4. After these runs, only the next new walk.

#### (7) THE RUNS (free runner, one after another within a task; SEVEN and M as in 6.99 (10))
| # | task | run | words | walks | pack | needs |
|---|---|---|---|---|---|---|
| 1 | dots | dh1 | made=nm1u clean=c2 tie=tlm hang=yes | SEVEN | M | the commit |
| 2 | make | mkh | graph=lm1 nm1h:mend=yes,far=25:1:never,sky=2:15:30,study=default+asked-share+tops+asked-far | SEVEN | M | 1 READ, and its last line says GOES |
| 3 | make | mkg | graph=ly5 u11h:mend=yes,sky=2:15:30,study=default+asked-share+tops+asked-far | (empty) | 1796420902873 | 2 (same task) |
GOES (the print's last line): H1 MANY and H2 HOLDS with H0 held; or Q1 to Q3 HOLD with H0 not VOID. No Modal. Before 2 is read: its map is nm1u's but for the time of making, IF nothing surfaces.py reads has changed since nm1u was made.

#### (8) WHAT EACH OUTCOME LEADS TO
| outcome | then |
|---|---|
| H0 VOID or NOT TOLD | nothing is said of strays; the SMALL-GAINS row says why |
| any other word NOT TOLD | it is neither yes nor no: what hangs on it is not done, and the SMALL-GAINS row says which and what was too little |
| FEW, or ONE PLACE | "strays away from walls: counted, few" (or "one place"); G2 leaves "Worth trying first" |
| MANY, H2 fails | the strays are what nobody else saw: no weight finds them; the remedy is another walk past them |
| M REACHED, and H2, H3 and L on both lots HOLD | a weight for the map is DESIGNED, in a section of its own: a cell looked through counts less; one walk's dots that 10 pictures or more saw count whole. Not before |
| M NOT REACHED | no weight for the map, until a walk brings a new count |
| H3 fails | a share under 10% may never take anything out: it holds real thin things |
| Q1 to Q4 hold | `quiet-near` is built, `dots` on a map made with it must say the same, then the owner looks |
| any Q fails or is NOT TOLD | not built; a SMALL-GAINS row the same day |

#### (9) WHAT WAS CHECKED (drawn yards: they prove the code, no number of a lot)
- OFF: surfaces.py's four files and its log are the last commit's to the byte (but the time of making, written in one of them), with a lidar, without, and with two walks and no lidar, on Python 3.11 and 3.12. ON: the same files, only ASKED-FAR lines more. The usual print of `dots`: the same bytes from the old tool and the new.
- `asked-far`: strays 2.6 to 5 ft over a lawn clear 95 to 97%; a fence, a railing of 1.5 in bars, a house front, what stands 6 in before it and the lawn: none; the same with a walk 8 in aside and with two walks alone. What one walk alone saw is not judged. The quarter-inch twig: clear, as said in (5).
- hang=yes: strays hang; 6 in before a wall, a post and a wire known by matched points alone never do; a wire the others looked through makes H3 FAIL, and without it H3 holds; a walk 1 ft aside keeps to 2% HIGH and not LOW, and LOW is then not counted; a walk 4 ft aside is named; all of them 4 ft aside, VOID; too few dots, NOT TOLD; every stray in one 26 ft square, ONE PLACE and M not reached; strays nobody else looked at, M not reached; one box in 30 that nobody could tell, the first reader finds nothing and the second does, and calls no post, wire or wall; one lone dot at a wall's unseen end is not quiet. 3.4 million dots take a quarter of a minute (on a small grid of air).
Self-tests: `tune_dots.py --selftest`, `asked_far_yard.py rules` (ten seconds), `asked_far_yard.py` (all of it; BESIDE=<another commit's scan/tools> sets it beside that one).

#### (10) LIMITS
(a) QUIET may take at most about a fifth off what the built dots cover on the screen (a sum on paper, not measured), and leaves trees and low plants as they are. A wall of the best dots is still 14 in off at 80 in 100: walks out of step, which no drawing mends. (b) A dot nobody else saw that lies over 2 ft from any borne out stays bold, so the far tail may stand out MORE: Q1's "not farther at 95" asks it, and a drawn yard with such a tail failed it. (c) The twin cannot tell a box behind a wall's face or under the ground, so Q3 sees the faults on one side alone. (d) L sees nothing of points that no walk but one looked at. (e) The count covers three quarters of the lot (the lock box is closed) and is not scaled up for it. (f) M is of the 3D view's dots, one a 3 in cube, not of the map's own solid squares: it says a weight is worth designing, not how many false squares it would free. (g) A thing that was moved between the video walks and the AR walks (a car, a bin) hangs here though it stood there.
No lidar is read by any of it. Never asked: whether the owner has looked at the 3D view since `asked-share` went live on 2026-12-25; the words above are from before it.
COST PER NEW WALK: nothing live. `asked-far` on the bench asks every point once more, in about four times the time of `asked-share`'s own asking, itself 2 to 4 minutes (the four is a made-up yard's, where many near pictures ask a point): 10 to 20 minutes a map (guess). `quiet-near`, if ever: one search for neighbours a map update, perhaps half a minute (guess), no paid part; the phone could do it.

#### (11) SPECULATION, SO IT CAN BE CHECKED AFTER
FEW, or MANY with H2 failing: most of what hangs is likely what nobody else looked at. H3 may well fail on a lot this full of twigs and wires. Q1 passes on walls and is close on ground; Q2 passes. If every Q fails, the points themselves are near their limit, and "a clear shape" asks for another picture: surfaces drawn from the borne-out dots, with the dots as an extra.

#### (12) WHAT CAME OF IT (run 1, dh1, S12 task dots, read 2026-12-31; runs 2 and 3 not made: DOES NOT GO)
HARD, second lot, nm1u, 3,564,461 dots:
- H0 NOT TOLD: a well-seen dot put 5 ft aside or up is called hanging 1% of the time (30 asked). The twin has seen 9% of the boxes empty, one by one, and hardly ever a whole ball of 2 ft. It cannot be the judge of open air. With it H1, H2, H3 and M are NOT TOLD: NOTHING IS SAID OF HOW MANY STRAYS THERE ARE.
- Told beside, in no rule: over 2.5 ft up 1.8% of the dots it can judge hang; dots one picture made 9.1%, two 6.9%, ten or more 0.4%; dots the others look through 4.7%, those borne out 0.7%. So the order is as one would think, and the size is not known.
- QUIET (65% of the ground's dots nobody else saw, 63% of the built's): Q1 HOLDS for walls (off the twin 9.0 / 20.1 / 30.9 in to 6.8 / 15.6 / 28.8; the newest walk alone 8.3 / 19.1 / 29.9 to 6.3 / 13.5 / 25.5). It FAILS for the ground (7.7 to 7.1 at 80 in 100, 7% of 10 asked). Q2 FAILS for walls (93.8% of the twin's wall squares keep a bold dot, 97 asked), holds for ground (97.7). Q3 FAILS: quiet dots stand 3 points in 100 less often than borne-out ones, not 15: they are no strays, only less exact.
So `quiet-near` is NOT built (SMALL-GAINS G2, G26). The haze of the 3D view, where it can be told, is dots a foot or so off their own surface, not dots in empty air (SPECULATION: that is what is left when the twin is silent of the air).

### 6.104 A deck under a ceiling (2026-12-31: designed, attacked and built, everything OFF; no run made yet)

#### (1) THE MATTER
371 sq ft of the second lot's map are ceilings: planes ARCore found facing down, most of them not real (6.100). 117 of them have a DECK'S BOARDS under them (6.102 (12)). The map drops the deck there and hands on a solid block from the ground to over the ceiling. The owner: "There's 2 types of structures really. Solid structures, and structures like decks, that water can pass through". Whether the ceiling is real or not, a block to the ground is wrong where a deck was seen.
HARD, from the code and the logs:
- Boards come three ways: by the walks' own cells by their SHAPE (flat, 1 to 6 ft up, two pictures), by their NAME (half named floor), and by an ARCore FLOOR PLANE ALONE, which one floor cell or one picture is evidence enough for. On the live update of the same seven walks: 34, 143 and 1,928 sq ft. So nearly all open decks are a plane's outline. How the 117 split is in no log: the first run says it, and "seen by the depth" is NOT established before that.
- Nothing in the code tells a stair, a raised patio, a sill, a plane laid level over a slope or a floor behind glass from a deck.
- The test today's open decks are put to (the ground seen through the boards' height) was never asked of the 117.
- None of them lie on a deck of the lidar's. Where else they lie is told by the first run.
- Of the 166 sq ft opened by 6.102, 103 have no top and stand nowhere; of the 117, 19 at most, so 98 or more stand as blocks today.
- `kinds` must not change: a 5 there would clear the lidar's whole column under a lidar roof, move the live roof edges (which read the rims of the 4s), and let rain through on the maps. Hence two layers of their own.

#### (2) WHAT IS BUILT, surfaces.py (off)
`deck-under`, after 6.102's step. The squares: solid only for a ceiling, boards under it, no wall of the walks' own under it, and not let go by the ground-seen-through test (asked apart, so the open decks and their log line stay as they were). Two layers in structures.json: `deckUnder`, the boards' height in decimetres, 0 none; `deckRoof`, the ceiling's underside, 0 where it is not known or under 5 ft over the boards. `deck-under-cells`: the same, only boards by the walks' own cells. THE CEILING IS NOT ITS OWN DECK: "boards" by their name that lie over 6 ft up and within 5 ft under the ceiling are the ceiling's own face, named a floor; there the cells under that height are asked by the same rule, and make boards at their own middle or the square stays a block. `kinds`, `tops`, `seenTops`, `roofUnder` and the ground map stay to the byte. square-tops.npz gets `deck_by` (1 cells, 2 plane alone) and `deck_walks`.
The log tells, in four lines: the split; how many walks; what the ground test let go; how many were the ceiling itself; under the lidar's roof or not; beside a wall; low things standing on the boards; heights; the ceiling's height known or not; boards lost under ceilings the map then REFUSED (a count only); and D3.

#### (3) WHAT IS BUILT, fuse.js `DECK_UNDER_ROOF` (0 as it ships)
With 1, off the lidar's roofs and structures: the square's share is out of the block; its boards lie at their own height as any deck's; the ceiling stands as a layer at its underside where the block reached it (6.102's arm 2 always), else not at all. It works with ROOF_OVER_AIR at any number. The squares are in a list of their own (`built.decks`), never among the open decks, whose half a cell takes a lidar roof away. The fused cell is 4 where a roof or a wall stands in it, else 6. Version 21, or 25 with 6.102's.

#### (4) WHERE THE DESIGN WAS WRONG AGAINST THE CODE, AND WAS MENDED
(a) A square whose ceiling has no top is in no list of the fusing, so its boards would have been lost again: they are laid, and nothing is taken from a block that never stood. (b) surfaces.py writes the lidar's height into the boards' height where the lidar has a deck: here the walks' own is kept. (c) Boards or a ceiling over the file's top layer: that square stays the block. (d) The two layers are read both or neither. (e) D1: a deck of the twin's at ANOTHER height counts against the boards, and is told apart. (f) A low thing standing on the boards (under 4 ft and alone, or seen by one picture) is told by the boards alone, as on today's open decks; the log counts it. (g) Where `deck-under-cells` is the one that goes on, D0 wants a run of its own beside it: row 3b.
READ AGAIN BY ANOTHER before any run (2026-12-31), and mended: (h) an eave the labeller calls a FLOOR gave boards 7.5 ft up, on the eave itself (on 6 of the 12 squares of such an eave over bare lawn in the made-up yard). The log of run mkr has 0 cells named a roof seen from under, so on the second lot every eave's face is named something else. Hence the rule of (2). (i) D0 compared the packed text of the layers, which another machine may pack otherwise, and a FAIL there stops everything: it now compares what is in them and says on how many squares they part. (j) D1 did not say that one deck alone could carry it, nor how much of its "yes" is a RAISED level, which a stone patio or a terrace gives as well: both are told now, and going live asks two places. (k) D2 says how many of its built squares lie within 2 ft of a wall the map keeps: a half-metre cell there holds the wall too, which goes against the boards wrongly.

#### (5) THE PASS RULES, WRITTEN BEFORE ANY RUN; NONE IS MOVED AFTER
| | asked of | passes at |
|---|---|---|
| D0 | nm1d and nm1e beside nm1r | kinds, tops, seenTops, roofUnder and the ground map the same; 117 sq ft at most. Else stop |
| D1 the boards are there | the twin's levels, lock box out: a DECK or RAISED level within 1 ft of the boards' height is yes; only GROUND, or a deck at another height, is no; no level, not told | 20 sq ft told, 60% yes, and at most 15 points under today's open decks (where 20 of those are told). Cells and plane alone each by itself |
| D2 nothing true lost | the twin's cells over the boards' layer, up to the old block's top | 20 sq ft told; built a quarter of the empty at most |
| D3 the looks | from 1 ft over the boards to 1 ft under the ceiling (6 ft over the boards where unknown) | 40 squares with 5 lines; more through than ended on 75% |
| D4 | BY SHARE, the decks' cells alone, the boards' own layer out | 20 nearer or farther, in 2 places; nearer 3 times farther; built that went farther a quarter of the empty at most |
| D5 | the light, June and April | 6.102's R3 |
| D6 FRESH | the lock box, once | D1 and D2 with 10 told each |
| D7 FRESH | the next walk, not used in the map | of 20 squares it looked down on, 75% show its own flat or floor cells within 8 in of the boards, and not lines ending on ground through them |

Fewer than asked is NOT TOLD: no pass, no fail. LIVE only if D0, D1 and D3 hold, D2, D4 and D5 do not FAIL, and D6 or D7 holds; and the squares that say yes in D1 and in D6 or D7 lie in two places (8 m wide) at least, so that one deck does not speak for all. Boards by a plane alone go on only if D1 holds for them by themselves; else `deck-under-cells`. MIND: D3 asks 40 squares and D1 only 20, so if the cells alone are left with fewer than 40, D3 is NOT TOLD and it stays off until more walks: likely, by the guess in (11). No number is made easier for it.
NOT FRESH: the 117, the 5 built of 68, the 54 of 54 looks beside them. The first lot has 9 sq ft of boards under ceilings and can only be NOT TOLD.
6.102's OWN RULES ASKED OF BOTH SWITCHES TOGETHER: yes, with no number moved and two conditions fixed now. The new cells by themselves (D4) must not FAIL, so that the 20 to 0 already seen cannot carry them; and a pass is of the PAIR, never of roof-open alone. Already seen: 7 of R1's 30, 20 of R2's 60, 2 of 3 places. So decks must bring 23, 40 and a place. R4 on the first lot stands at 41 squares at most, 32 of them read already: told, but not the fresh piece.
The judges print by themselves when the layers are there: D0, D1, D2 and D6 in walls_split.py; D3 at the making; D4, D5 and the pair in the score. D7 has no print yet: it is written when a walk is there.

#### (6) THE RUNS (free runner, one after another within a task)
W is `mend=yes,far=25:1:never,sky=2:15:30,study=default+asked-share+tops+roof-open`; SEVEN and M as in 6.99 (10); X is nm1d if D1 holds for the boards by a plane alone, else nm1e.
| # | task | run | words | walks | pack | needs |
|---|---|---|---|---|---|---|
| 1 | make | mkt | graph=lm1 nm1d:W+deck-under nm1e:W+deck-under-cells | SEVEN | M | the commit |
| 2 | make | mkv | graph=ly5 u11d:mend=yes,sky=2:15:30,study=default+asked-share+tops+roof-open+deck-under | (empty) | 1796420902873 | 1 (same task) |
| 3 | shapes | spv | why=split made=nm1d beside=nm1r clean=c2 tie=tlm evidence=s7a looks=no | SEVEN | M | 1 READ |
| 3b | shapes | spx | the same with made=nm1e; only if X is nm1e | SEVEN | M | 3 READ |
| 4 | score | s7h | clean=c2 tie=tlm placed=p3 made=X now=no set=deck_under_roof=1,itself=1 | (empty) | 1796674435810 | 3 READ |
| 5 | score | s7i | the same with set=roof_over_air=2,deck_under_roof=1,itself=1 | (empty) | 1796674435810 | 4 (same task) |
| 6 | shapes, score | spw, s7k | 3 (or 3b) with lockbox=yes; 5 (or 4) with lockbox=only | as 3, 5 | as 3, 5 | 1 to 5 READ, and earned; ONCE, one commit |

Run 1's split is read before anything else: under 20 sq ft left after the ground test, stop, a SMALL-GAINS row and no scores. The lock box then gives 6.102's R5 too; that reading stands, and the box is spent for both.

#### (7) WHAT EACH OUTCOME LEADS TO
| outcome | then |
|---|---|
| the live rule is met | live, its way back `old=deckunder` (`old=deckundercells` if that is the word that went on) and the switch at 0 |
| all but a fresh piece | off; the next walk is that piece |
| D1 FAILS for a plane alone | those stay blocks; and the rule behind the open decks' 1,928 sq ft is asked next, which is a finding about the LIVE map |
| D1 FAILS for the cells | closed |
| D2 or D4 FAILS | the squares are looked at and the guard designed again; no number is moved |
| D3 FAILS | off: something stands over the boards |
| the pair holds 6.102's R1 to R3 and R5 | both switches together |
| 16 sq ft or more under refused ceilings | a section of its own: there the square would be a plain 5, and `kinds` changes |

#### (8) BEFORE IT GOES LIVE, IN THIS ORDER
1. The features session, and its answer is waited for: two new layers, `kinds` unchanged; 21 or 25 makes every kept fused file again; some cells of kind 4 become 6; a record's `solved` reads "anew since" until its next update. 2. The water session: nothing it reads changes; the wording on rain (docs/MAPS.md). 3. The word into the study default, both maps updated, then the switch, which redeploys the scan site by itself.

#### (9) WHAT WAS CHECKED (made-up yards: they prove the code, no number of a lot)
- OFF, surfaces.py: its four files and its log the last commit's to the byte, with a lidar and without, Python 3.11 and 3.12, on this yard and on 6.102's. OFF, fuse.js: 60 made-up yards of random squares, 540 models (with the layers and without, ROOF_OVER_AIR 0, 1 and 2; the last commit's fuse.js on the new record too), all the same to the byte; by the second reader against a fresh copy of the commit again, 60 other yards, and surfaces.py with six sets of words and with each new word turned back. The scorecard, its file and the cells as light: the same on 9 cases.
- ON, surfaces.py (scan/tools/deck_under_yard.py, under two minutes): an open deck 2 ft up under a ceiling that is not there, 18 of 24 squares; a covered porch with a real roof and posts, 16 of 24, no post told; a true eave 2 ft deep, 3 of the 6 squares whose soffit is named a roof; a wall under the ceiling beside the boards, none; the lawn the same planes ran out over, none; a floor behind glass with a lidar, none of 36; an eave named a floor over bare lawn, none of 12. Heights right to a decimetre.
- ON, fuse.js (scan/test/roof-over-air.test.js, in `npm test`): the same cases, and a wall and boards in one half-metre cell; a ceiling of no known height, one with no top, a block that ended under it; a lidar roof (nothing changes); an old record, one layer alone, one unreadable, one too short; a crown, a slope, a plant on the deck; two decks in one cell; a sun 20 degrees up let in and noon stopped; the solve; the words on both sides of their numbers; the score whole. walls_split.py's self-test: D0, D1, D2 and D6 holding and failing.

#### (10) LIMITS
(a) `top_deck` takes a plane's MIDDLE height over the ground, which can be feet off on this slope, and where planes overlap the last one wins; kept, to match today's open decks. The log tells cells against plane where both are there. (b) A real roof with no height is lost over the deck: counted. (c) A deck under a true eave whose soffit the labeller calls a WALL stays a block: the cells of that square reach from the boards to the soffit and read as a wall (0 of 6 in the yard). (d) With NO LIDAR a floor seen through a glass door under its own ceiling is told as a deck (16 of 36 in the yard): nothing there says it is inside. (e) A deck under a roof the lidar has is not carried in. (f) surfaces.py was not tried on a slope, fuse.js was. (g) The score's lock box prints D4 and D5 too; they are in no rule there.
COST PER NEW WALK: next to nothing (no picture, no model, no card; some hundred bytes more in the record).

#### (11) SPECULATION, SO IT CAN BE CHECKED AFTER
Most of the 117 lie by the lidar's largest building and are boards by a plane alone; the cells carry perhaps 20 to 50 sq ft. D3 holds. D1 is told, but thinly. The pair still misses R1's 30 and R2's 60, for low blocks lie mostly in the boards' own metre. The lawn's light does not move.

#### (12) WHAT CAME OF IT (runs 1 and 3 read, 2026-12-31; 2, 4, 5 and 6 not made: nothing is left to ask them of, and the lock box stays shut)
HARD (mkt 52947267174, spv): of the 117 sq ft 78 are let go because the walks saw the GROUND through the boards' height; 39 are left, 5 by the walks' own cells, 34 by an ARCore floor plane alone.
| | all 39 | by cells, 5 | by a plane alone, 34 |
|---|---|---|---|
| D0 | holds | | |
| D1, the twin has boards there | **FAILS**: 2 of 36 | NOT TOLD: 0 of 5 | **FAILS**: 2 of 31 |
| D2 | NOT TOLD: built 3, empty 16 | NOT TOLD | NOT TOLD: 3, 15 |
| D3 | NOT TOLD: 38 of 39 gone through (40 asked) | | |
So there is hardly a deck there to be lost: a plane that is no floor lies under a plane that is no ceiling. `deck-under` stays off and is closed. It gained nothing, so it has no row in SMALL-GAINS. 6.102 (12)'s "a deck was seen" was WRONG.
THE FINDING, OF THE LIVE MAP: beside it the same question was asked of TODAY'S OPEN DECKS, those the map shows and hands on as decks. **The twin has a deck or a raised level within a foot of them on 8 of the 114 sq ft it tells, 7%** (371 sq ft in all). How much of that is a true deck told at a wrong height, a patio, a stair or nothing is not in this print. That is asked next, by (8)'s own row: 6.106.

### 6.105 One surface of the walks (2026-12-31: designed, attacked and built, Stage A, everything OFF; read the same day: NOT PASSED, (10); scan/tools/one_surface.py, tune_dots.py --surface)

#### (1) THE MATTER
The owner, 2026-12-25, of all the walks' points in 3D: "very busy, blobby, and imprecise... Ground and objects just don't have a clear shape". The 3D view keeps one EXISTING dot a 3 in cube and averages nothing: a wall looked at a thousand times keeps the spread of a thousand looks.
THE QUESTION. Where three SPELLS of walking or more (a spell is 10 s of one walk) saw the same ground or wall, does ONE surface fused from their raw depth lie nearer the truth than today's dots, and may it stand in the 3D view in place of the haze?
STAGE A, this section, is numbers only: no page, no change of any file the site reads. STAGE B, the page, is built only if A holds.
HARD, from the logs and the code: a wall is 34.4 in thick over all walks (10th to 90th in 100) and 11.8 with raw depth alone; 78% of the wall cells that float over 1 ft off are filled depth; 40% of the built dots and 38% of the ground's were looked at by no other walk or spell; 157 of 214 ft of wall had too few near looks (6.90 (11)). The asking (6.71) calls two things the same up to 11 in apart at 26 ft, so its votes do not separate dots nearer than that.
THE FIRST DESIGN WAS WRONG, and that is kept as a test: it took out the dots near a patch, which are the good ones, and left the far ones bold. On the made-up yards the view got WORSE than today's.

#### (2) WHAT IS BUILT (study word `surface`, OFF; it needs `asked-share`)
one_surface.py, called in surfaces.py `write_cloud` after the one-dot-a-cube step, inside try/except. If numba is missing, or anything fails, one line says so and the update goes on.
LOOKS: the raw depth the asking already keeps (confidence 0.3 or more, no filled depth), within 26 ft, only the cells the map itself would take (named by the phone, sure, not the labeller's sky), only where neighbouring cells give a facing.
THE FUSE: (a) a seed a 3 in cube, the nearest look, and one more for what faces the other way; (b) three rounds: the facing is the weighted mean of the facings within 10 in (no angle is snapped, no plane fitted); in a column along it, 4.5 in to the side and 12 in either way, each spell has ONE vote, its weighted middle, weight 1/s2, s = 2 cm + 2% of the distance, with 1.6 in shared by all the spells of a walk; five votes or more, their middle and then a mean that lets go of what is far off; fewer, the weighted mean; the patch moves along its facing only; (c) one patch a cube a side, the one with most votes.
STRONG: three spells or more; half or more of the looks asked of it agree, or nobody else looked; no other patch of its side 4 to 24 in off in its column with over twice the agreeing votes and one; and the map's own dot nearest to it, within 6 in, is ground or built (its name and colour are taken from that dot). Only strong patches count. Trees and low plants make none.
THE DOTS, only bold ones of ground or built: MERGED, a strong patch of its own sort within 3 in to the side and 6 in along; TURNED DOWN (small and faint, never gone), not merged, a strong patch of its sort within 6 in to the side and 24 in along, AND weak by its own walk (filled, or seen from 13 ft or more); all others AS THEY ARE. So a raw look from under 13 ft that is not merged stays bold, and what one spell or two saw is as today, with ONE exception: a weak dot (filled, or from 13 ft or more) that nobody else had looked at, and that has a strong patch in its column, is turned down like any other weak one; the log counts them.
surface.npz: the patches; where each began (the NULL: the same patches at their seeds' places, with the dot rules worked out again from there: does PLACING gain, or only CHOOSING?); a byte for every dot of mapcloud.bin, for the trial and for the null; and how far each dot would move were its height made as the patches' is (6 i).
T8's rounds, in the same run: each walk left out in turn, the others fused, and its own raw looks from under 13 ft asked how far along the facing they lie from the patch and from its seed.
NO LIDAR AND NO TWIN GOES INTO IT. MIND: the walks' places and heights, and the dots' names, are the map's own, made as they are today, and what those took from the lidar is in them. If the lidar were ten years old and wrong, this step would throw away nothing.

#### (3) THE PASS RULES, WRITTEN BEFORE ANY RUN; NONE IS MOVED AFTER
TODAY = today's bold dots. HALF = those with a share of half or more. TRIAL = strong patches and the dots as they are. NULL = the same from the seeds. One middle a wall and a 12 ft tile is taken out. SPEAKS = a square foot of the twin's wall or ground with four strong patches or more. Pieces are drawn anew 400 times: the bad end of the 90% range must still be nearer. Under the least is NOT TOLD: neither pass nor fail, and what hangs on it is not done.
| | rule | least |
|---|---|---|
| T0 reach | SPEAKS at 40% of the twin's squares that have a bold dot today; walls, ground each | 200 squares each |
| T1 walls, where it speaks | TRIAL at 80 at most 0.75 of TODAY and 0.90 of HALF; not farther than either at 50; bold things over 12 in off at most half as many as TODAY's | 3,000, 10 walls |
| T2 ground, where it speaks | at 80 at most 0.80 of TODAY and 0.90 of HALF; not farther at 50; bold things over 8 in off at most half as many | 3,000, 30 tiles |
| T3 true | the walls' own middles off the twin, at 50 and 80, at most 0.5 in farther than TODAY's; the tiles' 0.2 in; the file's own zero moved 0.3 in at most | 10 walls, 30 tiles |
| T4 placing | TRIAL 10% nearer than NULL at 80, where both speak; walls, ground each | as T1, T2 |
| T5 cover | of the twin's squares with a bold thing of their sort within 1 ft today, 97% still have one; each | 200 each |
| T6 thin things | of 4 in boxes with a sure matched point of the twin, 1.25 ft up or more, over 1 ft from clean walls, decks and ground, with a bold dot within 6 in today: 97% still | 300 |
| T8 a walk left out | patches 10% nearer its own near looks than the seeds at 80, and not 0.2 in farther at 50; ground, built each; in two thirds of the judging walks with 300 pairs (two at least) | 2,000 each |

(There is no T7: the twin can tell 1% of dots in open air, 6.103 (12).) TOLD, IN NO RULE: all of it over ALL squares; the 95th; the newest walk alone; by the nearest look, under 13 ft and over; bold things in air the twin saw empty; built dots borne out, raw, from under 8 ft, merged from 3 to 6 in off (what a downspout would lose); how many patches the newest walk moves by over 3 in; WHAT THE HEIGHTS ALONE GAIN (6 i). MIND, of the ground: T4 is the fair test of placing, for the patches and the seeds are lifted alike. If the null should pass T2, read that line first: the gain may be the heights' and not the choosing's.
T8 PASSES NOTHING ALONE: bringing walks nearer one another did not bring them nearer the truth before (G1). FRESH OR SPENT: today's numbers and T1 are half foretold (6.71, 6.103); T0 and T3 to T8 are fresh. Fold 3 stays closed. No number moves after these runs; then only the next new walk is fresh.

#### (4) THE RUNS (free runner, one after another; SEVEN and M as in 6.99 (10))
| # | task | run | words | walks | pack | needs |
|---|---|---|---|---|---|---|
| 1 | make | msf | graph=lm1 nm1p:mend=yes,far=25:1:never,sky=2:15:30,study=default+asked-share+tops+surface | SEVEN | M | the commit |
| 2 | dots | ds1 | made=nm1p clean=c2 tie=tlm surface=yes | SEVEN | M | 1 |
| 3 | make | msh | graph=ly5 u11p:mend=yes,sky=2:15:30,study=default+asked-share+tops+surface | (empty) | 1796420902873 | 2 READ, and the trial or the null goes on |

T8 is printed by 1 and 3 (lines ONE SURFACE), the rest by 2, which ends with what follows by (5). (The design had nm1s, mks, u11s and mkt: two of those names were taken.)

#### (5) WHAT EACH OUTCOME LEADS TO
| outcome | then |
|---|---|
| T0 to T6 and T8 hold on the second lot | Stage B with the trial |
| T4 or T8 fails, or is NOT TOLD, and the null itself holds T0 to T3, T5, T6 | Stage B with the null: choosing gains, placing does not; the next work is the depth |
| T0 fails, or is not told, for a kind | the walks do not look near or often enough at it; that kind is not drawn, the other may go on by the row on one kind alone; a SMALL-GAINS row with the reach by kind (settled by the core session before any run: ground is not held back for walls that are seldom looked at) |
| T3 fails | thin but wrong: shown to nobody, read by nothing; a row |
| T1 or T2 fails alone | the kind that passed may go to Stage B alone, if every other rule holds for it |
| T5 or T6 fails | the dot rules are too greedy: written anew, judged on the next walk |
| T8 fails or NOT TOLD on the first lot | live, if ever, on the second lot only |

A SMALL-GAINS row the same day for anything put away. IT IS NOT TO BE READ, whatever comes out, by surfaces-map.json, structures.json, ground-fix.mjs, reference-laid.mjs, eaves.py, the fused model, or the shade and water maps. Before it is ever a reference for the phone it gets a section of its own.
STAGE B, only then: a trial file of the 3D view with the patches as flat discs (no triangles: they bridge gaps), no larger than today's, opened by a word in the address only; the owner looks once, today's view beside it, on the old phone too.

#### (6) WHERE THE DESIGN WAS WRONG AGAINST THE CODE, OR SAID TOO LITTLE, AND WAS MENDED (before any run)
(a) A walk has a size of its own: the asking's cameras stand in the map's metres and the dots' heights in the walk's; both are taken to the map's. (b) HEIGHTS: the asking measures from one zero, the 3D file from the ground of each place; a patch is lifted by the middle of (file less asking) over the dots of each 3 ft block, bilinear between; patches made only by walks out of their place take the heights of the one such walk (each by itself: two such walks are out by different amounts, and mixed they put the bold ground up to 22 in off in a made-up yard). (c) "A walk whose ground stands over 6 in off the placed walks'": all pairs of walks at once, on 2 ft squares both have (30 at least); the zero is where most ground agrees; such a walk, or one not placed, votes only where no other does. The log says which. (d) A dot is merged or turned down only by a patch of its own sort. (e) In T5 a wall is asked where the walks have it, in T6 3 ft round clean trunks is left out too, as 6.103's own parts do. (f) (5)'s third row stood beside "a kind alone may go on" and did not say what one kind failing T0 does. Settled by the core session before any run: each kind stands on its own T0, as on its other rules. (g) A time limit of 90 min on T8's rounds; a walk not reached is said. (h) The column search and gates are compiled loops; the design's own did not compile. (i) TODAY'S GROUND AND THE PATCHES ARE NOT DRAWN AT THE SAME HEIGHTS, found on the last reading before any run: the 3D file sets a dot by its height over the walk's ground, told a metre at a time, on the ground of its own square foot. On a slope that puts it off by part of a step: on ground rising 20%, 3.2 in at 80 in 100 where the depth itself has no error at all, and the lifted patches 0.9. It is a true gain of what is drawn, but not the fusing's, and could be had with no patch. The rules stand; the judge prints beside T2, in no rule, today's dots at the patches' heights, and the patches against those. (j) T5 as it was first built counted squares won against squares lost; it now asks whether each square that has a bold thing today still has one, as the rule says. (k) If T8's rounds fail, the surface is kept and T8 is not told. (l) A line of the log over 840 characters (a lot of eleven walks) is cut in two.

#### (7) WHAT WAS CHECKED (made-up yards: they prove the code, no number of a lot)
THE TWO YARDS (one_surface_yard.py, two minutes; four walks laid some 4 to 5 in out of place, half the cells filled depth), at the design's own draw, off the truth at 50 / 80 / 95 in 100, in, WHERE IT SPEAKS, and in brackets how many bold things lie over 12 in (wall) or 8 in (ground) off:
| | today | the null | the trial | the first design (taken out near, left far) |
|---|---|---|---|---|
| yard one, wall (150 of 184 squares) | 8.3 / 15.2 / 22.0 (7,234) | 7.1 / 14.0 / 24.4 (1,507) | 2.5 / 8.1 / 16.5 (719) | 9.3 / 17.6 / 24.4 (4,699) |
| yard one, ground (458 of 927) | 3.3 / 6.3 / 10.2 (3,826) | 3.1 / 5.5 / 13.8 (927) | 1.2 / 3.3 / 11.9 (903) | 2.6 / 9.0 / 14.3 (3,396) |
| yard two, wall (146 of 188) | 9.5 / 18.9 / 27.4 (9,848) | 7.9 / 16.2 / 27.4 (1,814) | 4.3 / 10.4 / 22.9 (983) | 11.3 / 23.1 / 30.3 (5,605) |
| yard two, ground (453 of 935) | 3.9 / 7.5 / 11.8 (6,295) | 4.0 / 7.4 / 13.1 (1,562) | 2.0 / 5.9 / 11.4 (1,368) | 4.2 / 9.8 / 14.5 (4,921) |

OTHER DRAWS SAY LESS, and it is told here before any run. Twelve yards (each of the two, six draws), the trial at 80 as a share of today's: walls 0.28 to 0.76, 11 of 12 at 0.75 or under; GROUND 0.47 to 1.08, only 5 of 12 at 0.80 or under. The null: walls 0.61 to 0.93, ground 0.87 to 1.12. At 50 the trial is nearer in all (walls 0.29 to 0.68, ground 0.30 to 0.72), and the bold things far off fall to 0.03 to 0.18 and 0.22 to 0.37 of today's in number. WHY THE GROUND MISSES AT 80: the patches themselves lie 2.0 to 2.5 in off at 80, but one patch a cube takes the place of many good dots, and the raw near looks that lie over 6 in off it stay bold (7 to 8 in off in their middle; in three yards 20, 28 and 42% of all that is left); once they are more than one in five, the 80th in 100 is theirs. So T2 may FAIL on the lots though the patches are right. THE RULE STANDS AS IT WAS WRITTEN. The judge prints the patches and the dots left apart, in no rule, so that it can be seen. The self-test's two limits (0.70 and 0.80) are asked of the design's own draw only.
IT SHOWS, besides: the first design FAILS T1's and T2's numbers in both yards; a step of 5 in: 5.3 in yard one, 6.2 in yard two (its walks lie 5 in apart in height, and other walks looked at either side: the design asked 5 within 0.5, and yard two does not meet it); a panel of 1.5 in seen from both sides stays two sides; a box 8 in before the wall, a post, a corner, slats: all still have a bold thing within 6 in (the wall 99%, 100% today); what one spell saw, or two, is as today; no raw look from under 13 ft is ever turned down; the walks in another order, the same patches and the same bytes; a walk laid 20 in too high is told, votes only where no other does, and the ground still gains; T8 holds in yard one.
THE WORD THROUGH surfaces.py WHOLE (`one_surface_yard.py through`; Python 3.11 and 3.12, with a lidar and without): ON against OFF, the 5 files the same to the byte, 10 lines more in the log, surface.npz beside them, its byte a dot in the 3D file's own order; OFF against the last commit's surfaces.py, the 5 files and the log to the byte. No numba, or the points not asked: one line, nothing else changes. No lidar changes nothing in it: 13,943 patches both ways.
tune_dots.py: its usual print and 6.103's the last commit's to the byte on a made-up yard; T0 to T6, T8 and what follows, each holding, failing or not told, T0 failing for walls alone leaving the ground alone, and ground that is off by its heights alone told as such. The files 6.98 froze are unchanged. `npm test` passes.
THE STEPS THEMSELVES, tune-make.sh and tune-measure.sh whole, with a folder in the bucket's place and made-up walks on ground that falls 15%, three sizes and four zeros: the word off, the 12 files and the log the last commit's; on, the same files and surface.npz; no lidar, made too; the raw cells of the fuse are the 3D file's own dots to a fifth of an inch in every walk, whatever its size; a map without the word is refused by `surface=yes` with one line.
AT THE SIZE OF THE LOT (made up: 4,000 pictures of 72 x 128, 7 walks, 9.6 million looks, 1.66 million seeds, 3 million dots; four cores): 231 s, of them 181 the fuse; with T8's seven rounds 25 min; 3.5 GB at the most, 0.7 of it the made-up yard. The fuse was made twice as fast without moving a bit of its answer (one sorting for two).

#### (8) LIMITS
(a) What all looks share stays, and T8 cannot see it: glass, the walls' own bow of 5.7 in, the depth's 3 to 5% short reading from afar. (b) Two sheets of one side nearer than about 6 in become one: slats, trim, a downspout. Their dots are still in mapcloud.bin. (c) Dots over 24 in off any patch, and near raw ones, stay bold: the tail at 95 will not shrink as a share. (d) On most of the made-up cells the facing could not be told (65 to 83%), and those are not fused; how many on the lots, run 1 says. (e) Walks laid some inches out of place together put a patch at a place between them: thin, and as wrong as they are.
COST PER NEW WALK, were it live: about 4 min and under 3 GB of the free runner and no paid part, no model, no card; the phone could not do it today. T8's rounds are bench only.

#### (9) SPECULATION, SO IT CAN BE CHECKED AFTER
Odds that every rule holds: one in four; that choosing alone does: one in four more. T0 fails or is close for walls (too few near looks). T1 holds where it speaks if T0 does; T2 is the likeliest to fail, for the reason in (7). The looks' errors are shared (the depth, the glass), so T3 is where a thin wall is found to be a wrong wall. What no drawing gives is near looks: a walk that passes each wall twice at 6 to 12 ft.

#### (10) WHAT CAME OF IT (msf 52969740725 and ds1 52973638593 read, 2026-12-31; msh not made: nothing went on)
HARD (second lot, seven walks; inches off the clean twin at 50 / 80 / 95 in 100, each wall and 12 ft tile after its own middle is taken out):
| rule | walls | ground |
|---|---|---|
| T0 reach | 25% of 1,982 sq ft (asked 40): FAILS | 29% of 6,282: FAILS |
| T1, T2 where it speaks | today 6.9 / 16.0 / 28.8, trial 6.0 / 24.4 / 32.6: FAILS | 3.5 / 6.6 / 10.4 to 2.2 / 5.8 / 10.6, 0.87 at 80 (asked 0.80): FAILS |
| T3 middles | HOLDS | HOLDS |
| T4 the placing against the seeds alone | FAILS | HOLDS |
| T5 cover, T6 thin things | HOLDS, 97.7% of thin things kept | HOLDS |
| T8 a walk left out | HOLDS, 7 of 7 walks (10.1 to 6.6 at 80) | HOLDS, 7 of 7 (7.8 to 5.6) |
| the seeds alone (null) | T0, T1, T3 FAIL | T0, T2, T3 FAIL |

So by (5): no page is built. A SMALL-GAINS row (W46). The rules are not moved. This lot's walks and the clean twin are spent for this question; the next new walk is fresh.
IN NO RULE, and worth keeping:
- THE PATCHES THEMSELVES are the best shape of this lot any step here has made: ground 1.5 / 3.3 / 6.0 in, walls 2.6 / 7.3 / 20.6 (nearest look under 13 ft). Said with care: a patch stands once where many dots did, and only where the walks looked near and often.
- WHAT SPOILS THE MIXTURE is the dots left as they are beside them: walls 19.5 / 30.1 / 34.4, ground 6.0 / 9.5 / 13.4. They lie farther from a patch than the merge and the turning down reach. As in (7) of the made-up yards, said there before the run.
- THE FILE'S HEIGHTS ARE PART OF THE FAULT ON THIS SLOPED LOT: a dot is set on its walk's ground told A METRE AT A TIME. Bold ground dots stand 1.6 / 5.6 / 15.6 in off where the same dots lie with the ground told smoothly, and doing only that, nothing fused and nothing chosen, takes the ground from 3.5 / 6.6 / 10.4 to 2.9 / 5.8 / 9.6 where it speaks. That is as much at 80 as the whole trial gained. It is 6.108.
- 60% of the raw cells within 26 ft have no facing (their neighbours are not one surface) and were not used.
SPECULATION: reach is what a walk gives, not code: near looks (under 13 ft) from three spells of ten seconds. A walk along the walls and over the open ground at that distance would raise it.

### 6.106 Open decks that only an outline of ARCore's made (2026-12-31: designed, attacked and built, everything OFF; runs 1 and 2 read the same day, (11). Study words `deck-why`, a print, and `deck-own`; scan/tools/deck_own.py, deck_own_judge.py)

#### (1) THE MATTER
6.104 (12): the twin has a deck or a raised level within a foot of today's open decks on 8 of the 114 sq ft it tells, 7%.
HARD, from the code and the logs:
- Who may make an open deck: the walks' own cells by their SHAPE, by their NAME, an ARCore FLOOR PLANE ALONE, or a shape of the lidar's. Second lot, today's seven walks: shape 34, name 143, planes 1,928 sq ft before ceilings and walls are taken off, lidar 0; 41 of 680 floor planes kept; 371 sq ft are left open in the map. Before the seventh walk 304, and planes 733. First lot: 972 from the lidar's shapes, 6 from the walks alone.
- A plane is kept when a fifth of it has evidence, and painted 3 ft round ANY evidence. One cell named a floor, at any height, is evidence. THE PLANE'S HEIGHT IS NEVER HELD AGAINST IT.
- What a false one does: the fused model gets a slab that stops 95% of the light; over half a cell of a lidar roof it clears the column; the ground map says deck over turf or paving, and nothing is filled across it.
- Worked out, not measured: a level plane at the RIGHT height over a lawn falling 5 to 20% does not pass today's rules. One 3 to 8 in wrong passes on 2 to 24% of its places, and reads 0.6 to 0.8 ft up.
THE JUDGE IS PARTLY HARSH: boards under 1 ft that the video did not see hollow are GROUND in the twin; a patio, a terrace or a stair reads RAISED and counts as yes. And 93% of what it tells is false already, so ANY taking away looks right: hence O2, O3 and the lock box.

#### (2) WHAT IS BUILT
RISE: the plane's own level less ITS OWN walk's ground at the square; known only where that walk saw ground within 3 ft. BORNE: 3 cells or more within 6 in of that rise, from 2 pictures or more of any walk, half as many as the ground cells there; cells named a floor, or any built ones where the square lies flat by its shape. A wall's cells cross every height and bear nothing. GROUND UP: the walks' ground itself stands 8 in and half the boards' height over the yard (they took the boards for ground).
`deck-own`: a square that is boards by a plane ALONE stays only if one plane painted there lies 1 ft or more up (0.3 m, the cells' own least), or its rise is not known, AND a borne square of that plane lies within 3 ft; or if GROUND UP holds. Else no deck. Squares by shape, by name or by the lidar are never asked. Nothing turns solid. Heights stay as they are.
`deck-why`: the same asked and only told, up to seven log lines: who made what, the eight planes that make most, all planes at 20/50/80%, and the squares by plane and by cells. With `tops` each square's answers go into square-tops.npz (`why_*`).
No lidar is read by either word, so docs/LIDAR-GATES.md has no row. No twin is read. What goes is a weak look by the walks' own numbers.
THE BENCH: `shapes why=split` prints 6.106 by itself for a map made with either word and `tops`; the last line of `make` tells O0 and O3 where both maps are made in one run, and a line of each map made with a word tells O3b.

#### (3) WHERE THE DESIGN WAS WRONG AGAINST THE CODE, AND WAS MENDED
(a) square_looks.py `grounds` has a height under EVERY cell, a wall's too, so "its own ground within 3 ft" would always have been known: the ground a walk SAW is asked instead. A cell's distance to the plane still goes by `grounds`, for a cell's height is counted from it. (b) A freed square would have turned SOLID: the gap filling between the walls does not fill decks, and does fill nothing. In a made-up yard 19 squares did. They are kept out of it, and out of the hot tub, the trial fences, the names of the points and the other boards' ground test. (c) O0 said "ground kinds within 3 ft": the turf's fill reaches 6 ft, the paving's 4, and crosses gaps to 400 sq ft. It now lets ground kinds change within 10 ft or in a gap that a freed square lies in, and tells how many beyond 3 ft. (d) A freed square may read 6 (the lidar's thing is not here) where that was so already: allowed, counted. (e) Boards by cells in a piece under 16 sq ft that a plane joins are the cells', and stay. (f) The first lot's print-only map has no twin and no tool to compare it with today's: the check that `deck-why` moves nothing is the second lot's, and the yards'. The finer cover layer (`detail`) is not compared.

READ AGAIN BY ANOTHER before any run (2026-12-31), and mended: (g) O2 could hold with nothing true at stake: the word asks only boards by a plane alone, and if today's yes squares are there by their cells none can be lost. It is NOT TOLD then. (h) O3 could hardly fail, for the first lot has 6 sq ft of the walks' alone: O3b asks its real deck. (i) A square where the twin has a deck, but not at the map's height, counted as FALSE, so taking it away looked like a gain; now it counts against, in O2 and O5. (j) C2 took "borne" from one plane and "how high" from the last one painted; now one plane must have both. (k) The lock box could be passed by one plane.

#### (4) THE PASS RULES, WRITTEN BEFORE ANY RUN; NONE IS MOVED AFTER
| | asked of | holds at |
|---|---|---|
| SAME | nm1v beside nm1u | every layer the same. Else stop |
| C1 | of the false squares told (40 asked) | 80% by a plane ALONE |
| C2 | of those | 60% where no ONE plane is borne within 3 ft and also 1 ft up (or over ground not seen) |
| C3 | of those | on 3 planes and in 3 places of 8 m, or more |
| O0 | the map beside the one without | solid +0, -0; no new deck; only freed squares lose theirs, to nothing, or to 6 as in (3)(d); no other top; ground kinds as in (3)(c); none by cells or the lidar lost. Else stop |
| O1 | second lot, lock box out | false told 53 or fewer (106 today); what goes on 3 planes in 3 places; without the plane that gives most still a quarter down |
| O2 | the same | 1 of today's 8 yes squares lost at most; of the kept and told (20 asked) 15% yes; of what goes and is told, a deck's BOARDS in the twin at ANY height on 10% at most. If fewer than 4 of the 8 are by a plane alone, nothing true was at stake: NOT TOLD |
| O3 | first lot | 6 sq ft lost at most, none by cells (a check of the code: the walks alone have 6 there) |
| O3b A TRUE DECK | first lot, where the lidar's shape is the deck's and the walks bore it out | of the squares a plane ALONE tells there (40 asked) the rule lets go of 25% at most. They stay decks in the map all the same |
| O4 | the light, June and April | lawn "farther" no more than "nearer"; a cell's error not up by 0.1 |
| O5 FRESH | the lock box, once, when earned | 10 let go of and told, on 2 planes; no deck or raised level within a foot, and no deck's boards at another height, on 80%; 2 yes lost at most |

EARNED, and LIVE: O0, O1, O3 and O4 hold; O2 and O3b do not fail, and ONE of the two HOLDS; live asks O5 as well. Fewer than asked is NOT TOLD: no pass, no fail. O2 is the harder of the two on what may stay: with 8 yes kept 45 false at most, with 7, 39. NOT FRESH: the 371, 114 and 8 squares, and the first lot's.
TOLD, IN NO RULE: O1 and O2 for boards 1 ft up or more; lines seen through to the ground where squares go and stay; each maker against the twin; and WHAT THE MAP HAS WHERE THE TWIN HAS A DECK (open, solid by walls, by a lidar shape or a fill, a ceiling, ground, never looked at).

#### (5) THE RUNS (free runner, one after another within a task)
W is `mend=yes,far=25:1:never,sky=2:15:30,study=default+asked-share+tops`; F the same without `far=`. SEVEN is 1798666624082,1798409126535,1796846156385,1796674435810,1796506957481,1796332044737,1796247961444; M is 1798666624082.
| # | task | run | words | walks | pack | needs |
|---|---|---|---|---|---|---|
| 1 | make | mky | graph=lm1 nm1v:W+deck-why | SEVEN | M | the commit |
| 2 | shapes | spy | why=split made=nm1v beside=nm1u clean=c2 tie=tlm evidence=s7a looks=no | SEVEN | M | 1 |
| 3 | make | mkz | graph=lm1 nm1y:W+deck-own | SEVEN | M | 2 READ: SAME, C1 to C3 hold |
| 4 | make | mka | graph=ly5 u11v:F+deck-why u11y:F+deck-own | (empty) | 1796420902873 | 3 (same task) |
| 5 | shapes | spz | why=split made=nm1y beside=nm1v clean=c2 tie=tlm evidence=s7a looks=no | SEVEN | M | 3 |
| 6 | score | s7m | clean=c2 tie=tlm placed=p3 made=nm1y now=no | (empty) | 1796674435810 | 5 READ: O0 and O1 hold, O2 does not fail. Beside s7a |
| 7 | shapes | spq | 5 with lockbox=yes | SEVEN | M | 3 to 6 READ, and earned; ONCE |

The design's nm1w is taken in these notes: nm1y stands for it, and u11y for u11w.

#### (6) WHAT EACH OUTCOME LEADS TO
| outcome | then |
|---|---|
| live by (4) | live in the study default, way back `old=deckown`; both maps updated |
| earned, O5 NOT TOLD | off; a SMALL-GAINS row; the next walk is the fresh piece |
| O1 NOT TOLD, or O2 and O3b both | off, nothing said of true decks: the next walk over one is asked |
| O5 FAILS | closed as built |
| C1 FAILS | the word is not run; the boards by NAME and the heights are asked next |
| C2 FAILS | not run; first the judge on boards under 1 ft, and the walks' own heights |
| O2, O3 or O3b FAILS | closed as built; the squares lost are looked at |
| O4 alone FAILS | off; where the lawn moved is looked at |
| 50 sq ft or more of the twin's decks are solid in the map | a section of its own, on what is said solid over boards |

#### (7) BEFORE IT GOES LIVE
The features session is told: fewer 5s, no new layer, fuse.js as it is, and every kept fused file is made again. The water session is asked how it reads a 5. docs/MAPS.md: no change of format. COST PER NEW WALK: no picture and no depth more; the seconds are in the first log line. Whether the phone can do it was not tried.

#### (8) WHAT WAS CHECKED (made-up yards: they prove the code, no number of a lot; scan/tools/deck_own_yard.py, 70 s, Python 3.11 and 3.12 alike)
OFF, against the commit's own files: surfaces-map.json, structures.json, mapcloud.bin (its time of day apart), square-tops.npz and every log line the same to the byte, flat with a house and its lidar, and falling 12% with none; and with no study word given, as the live update runs. `deck-why`: the first three the same; the fourth has only its new arrays more. `deck-own` with no cells kept says "not asked".
| yard, open squares | as today | with deck-own |
|---|---|---|
| a deck 3 ft up, flat ground | 40 | 40 |
| the same seen by ONE walk | 40 | 40 |
| a deck 1.2 ft up | 35 | 35 |
| a deck told mostly by its plane | 40 | 30 |
| a deck level over ground falling 12%, 2 to 3 ft up | 60 | 60 |
| slats, the ground seen between | 40 | 40 |
| a stair; a raised bed | 17; 25 | 17; 25 |
| a patio 4 in up, its plane 9 in | 0 (one walk: 4) | 0 (0) |
| a heap 10 in high between two walls, a plane 2 ft over it | 21 | 0, and none solid |
| a lawn falling 12% with a plane 8 in over it | 15 | 9: the 6 by the plane go, the 9 by their name are not asked |
The house's yard gives the same numbers with no lidar. Every solid square is the same in all of them. By hand, square by square: a plane 2 ft off its cells goes; a wall through it does not bear it; one picture bears nothing; boards both walks took for ground stay; a walk whose size is 3% off changes nothing. The judge: each word on both sides of its number, the lock box shut until O0 and O1 hold and O2 does not fail. By the second reader against a fresh copy of the commit: the same to the byte again, both yards, with no study word given and with `default asked-share tops`; and with a low structure of the lidar's laid on one of the decks, which the map then takes for a deck: O3b is told (0 of 10 go), and O0 holds.
Also run: npm test; surfaces_selftest.py, walls_split.py, solids_beside.py, square_looks, roof-open and deck-under self-tests: pass. tune_tops.py --selftest FAILS here at one assertion of its own judge's, with the same numbers at the commit without this work.

#### (9) LIMITS
- A TRUE deck loses its unseen part more than 3 ft from any cell that bears it: 10 of 40 in the yard.
- One borne square speaks for 3 ft round it. With a wall 1 ft from the heap, one square of blurred wall cells kept 20 false squares of 25. A wall whose cells are all named a floor bears a plane.
- What cells make by a false NAME or shape is not asked (143 and 34 sq ft): with one walk the heap stays by its name, 30 of 30.
- A LOW DECK, under 1 ft up, that only a plane tells goes, and the twin cannot say it was one: it has such boards as ground unless it saw them hollow.
- A true deck whose plane lies over 6 in from what the depth says goes whole where no plane is borne. How often that is on a true deck is what O3b tells.
- The file of the 3D view is not compared by O0: with the word on it holds the new ground kinds, and of 83,029 points 88 were another point of the same crowd.
- O0 may say FAILS for a speck of turf over 10 ft off that joins a bigger piece through a freed square: it stops all the same, and is looked at.
- A slope's plane wrong by a foot at its low end, with a scrap as high there, stays.
- With 8 yes squares on the twin, O2 is a thin guard; one deck may be all of them (the print says in how many places they lie). O3b's deck is one deck too.

#### (10) SPECULATION
- That most of the 1,928 sq ft are false is not established: it is C1 to C3's to say, and only for what the twin tells.
- The larger fault may be the other way: true decks shown solid. The judge's second table says how much.
- Planes seem to have grown with the seventh walk because each outline's evidence is any walk's. Not measured.

#### (11) WHAT CAME OF IT (runs 1 and 2 read, 2026-12-31; 3 to 7 not made, see below)
HARD (mky 52960278950, spy 52962271809; second lot, live-like map nm1v = nm1u to the byte):
- SAME: yes. C1 HOLDS: 89 of 106 false squares told are by a plane ALONE (84%). C2 HOLDS: 86 of those (97%). C3 HOLDS: 4 planes, 4 places.
- Of the 371 sq ft open in the map 288 are by an ARCore floor plane alone, 68 by name, 15 by shape. The planes lie ON THE GROUND: -0.3 / 0.1 / 0.8 ft over their own walk's ground at 20 / 50 / 80%; borne by the walks' own cells on 0 sq ft, within 3 ft of such a place on 9. The larger ones are level where the ground under them leans 28 to 32%.
- By name: the twin has a deck or a raised level there on 15 of 18 told, but 1.4 ft higher than the map says. Few, and another matter.
- WHERE THE TWIN HAS A DECK'S BOARDS (34 sq ft outside the lock box) the map has open 5, solid 7, turf 9, paving 4, porous 2, nothing said 7. So the map hardly shows the true boards either.
THE WORD `deck-own` WOULD FAIL, AND THE PRINT ITSELF SAYS SO, square by square, by the very rule: it lets go of 16 of the 106 false (O1 asks 53) and of 6 of the 8 yes (O2 allows 1). So runs 3 to 7 were not made. Closed as built; it gained nothing worth a row by itself.
WHY SO FEW GO: 130 of the 288 are spared because "the walks' ground itself stands a deck's height over the yard" (cloud_study.ground_step). That step is a square's ground less the MEAN of the yard's within 10 ft. On a slope the yard lies to one side of a house, so plain ground uphill stands feet over that mean. THE SAME SPARING IS IN THE LIVE MAP'S OWN TEST: where the walks saw the ground through the boards' height the deck is taken off, but not where ground_step says so; and 155 of the 288 have 3 lines or more seen through to the ground and are decks all the same. That is 6.107.


### 6.107 A slope taken for a step (2026-12-31: designed, built and attacked, OFF; read the same day: NOT PASSED, (11). Study word `step-tilt`; scan/tools/step_tilt.py, step_tilt_judge.py, step_tilt_yard.py)

#### (1) THE MATTER
HARD, from 6.106 (11) and the code:
- An open deck is taken off where the walks saw the GROUND down through its boards' height (3 lines, 2 pictures). On the second lot that test takes 1,012 sq ft off. 155 of the 288 sq ft that a floor plane alone keeps open have such lines too, and stay.
- They stay for one test: "the walks' own ground stands a deck's height over the yard beside it" (cloud_study.ground_step). It is there for a walk that took a deck's BOARDS for its ground (SCAN-PLAN 148; 16 sq ft kept by it on the first lot that day). It holds a square against the plain MEAN of the yard within 10 ft.
- Beside a house the yard lies to one side, 3 ft off at the least. On a fall of 20% the yard's middle lies 8 to 13 ft away and 2 ft lower or higher: plain ground reads as a step.

#### (2) WHAT TODAY'S TEST SAYS OF MADE-UP GROUND, AND WHAT THE NEW ONE SAYS
A house, a deck's squares 12 ft deep before it, the yard beyond; five walks; bumps of 1.8 in over 3 ft, half an inch a square, each walk leaning by up to 1% or so of its own, 15% of the ground not seen, and each walk's ground in cells of 1 m at one height each, as surfaces.py gives it. Shares of ALL the squares, %: those today's test SPARES, and those of them the new one lets go. "One side": the house's whole length is deck. "Three sides": a deck 16 ft wide. A plane 0.9 ft up is asked over plain ground. (`ALL=1 python -I scan/tools/step_tilt_yard.py hand` prints it.)
| ground | one side: spared today | let go | three sides: spared today | let go |
|---|---|---|---|---|
| plain, level; rising 5% to the house | 0; 1 | 0 | 0 | 0 |
| plain, rising 12% | 75 | 49 | 49 | 43 |
| rising 20% | 99 | 63 | 96 | 81 |
| rising 30% | 100 | 31 | 99 | 77 |
| falling 12% or 30% to the house | 0 | 0 | 0 | 0 |
| falling 20% along the wall | 12 | 6 | 31 | 23 |
| rising 20%, one walk alone | 97 | 54 | 82 | 69 |
| rising 20%, twice the bumps | 97 | 30 | 93 | 52 |
| a patio 4 in up, on level ground; on 12% | 0; 91 | 0; 45 | 0; 74 | 0; 61 |
| a level pad at the top of a 30% bank | 49 | 16 | 29 | 1 |
| a bank 3 ft high over 6 ft | 70 | 0 | 43 | 0 |
| a terrace 2.5 ft up, its wall 6 ft off | 32 | 2 | 20 | 0 |
| a retaining wall 2.5 ft high, 1 ft off | 85 | 0 | 64 | 0 |
| A TRUE DECK taken for ground, 1, 2 or 3 ft up, level ground | 91 to 93 | 0 | 88 to 90 | 0 |
| the same 2 ft up: one walk; twice the bumps; its edge smeared over 4 ft; a ramp of 7 ft for an edge | 89 to 94 | 0 | 84 to 91 | 0; 0; 0; 1 |
| the same 1 or 2 ft over ground rising 5% or 12% | 95 to 97 | 0 | 92 to 96 | 0 |
| the same 1 ft over ground falling 12% to the house; along the wall | 27; 86 | 0 | 70; 72 | 0 |
| the same 1, 2 or 3 ft up on a level pad, the yard rising 12, 20 or 30% to it | 95 to 98 | 0 | 91 to 95 | 0 |
| that, 30%, 1 ft, painted 4 ft past its edge; 2 ft, its edge smeared; 1 ft, one walk | 94; 98; 96 | 3; 0; 0 | 89; 95; 92 | 0 |
| 1 or 2 ft up on level ground, the map's deck stopping 4 ft short of its edge | 55; 71 | 1; 0 | 89; 93 | 0 |
| 2 ft up at the top of a terrace | 98 | 0 | 93 | 0 |
WHY NOT A TILTED PLANE AND NO MORE: carried on under the deck, it read a yard that rises 30% to a level pad as rising still, and let go of 46, 24 and 2% of a TRUE deck 1, 2 and 3 ft up there (9% at 12% and 1 ft); and of plain ground where the yard falls 30% to a pad it said "a step" on 33% (measured on the same ground before the cells of 1 m were drawn). So:

#### (3) WHAT IS BUILT
For each square, and each walk by itself (a walk's heights are its own):
- THE YARD AS IT SLOPES: a plane through that walk's own ground on the yard's squares within 10 ft, the ones today's mean takes. Squares far off it count less. Its lean starts from level and is moved by what was seen: where the squares lie in a line, or are few, the lean across them is simply not known, and that goes into the doubt.
- FROM THE YARD'S NEAR EDGE TO THE SQUARE nobody can say from the yard how the ground runs. Two ways are asked: it leans on as the yard does; or it leans as that walk's own ground does round the square itself (within 3 ft, under the boards asked; as level, where it saw too little there or that ground lies 1.4 in or more off one sheet; and never climbing more than the yard does, for a walk that slid up onto the boards climbs too). Boards are level, a lawn that goes on is not.
- FIRST the steps of our own making go: every cell of a walk carries the middle height of its 1 m of ground, so a lawn at 30% comes in flats 3 ft wide a foot apart. Each square is the mean of the 3 by 3 about it, yard with yard and boards with boards.
- NO STEP: by BOTH ways the square stands, with the doubt added, less than half the boards' height over (8 in at the least: today's number). A STEP: by both, with the doubt taken off, that much or more. Else CANNOT TELL.
- A RAMP IS NOT A SLOPE: a true deck's edge that a walk ran out into the yard leans next to the deck and nowhere else; a lawn leans farther off as well. So the same is asked of the yard WITHOUT its 4 ft next to the structures. Where that says "a step" at the square, or on more squares within 6 ft of it than it says "no step", that walk's "no step" becomes "cannot tell". (Put in by the second reader, (8).)
- THE WALKS TOGETHER: no step where half or more of those that can be asked say none and a quarter at most a step; a step the other way round; else cannot tell.
WHAT EACH ANSWER DOES: only NO STEP does anything, and only where the ground was seen through, today's test spares, and no cells of the walks' own made the boards (a plane alone, or a shape of the lidar's): the square is no deck. A STEP and CANNOT TELL leave today's answer. So a doubt never frees and never makes a deck.
A square today's test takes off that the new one would call a step (a yard that lies uphill hides one) is COUNTED AND NOT DONE: 93% of the map's open decks are false by the twin already.
The word reads no lidar and no twin, so docs/LIDAR-GATES.md has no row; a lidar's shape is not asked how high it is but as every open deck is today.
A FREED SQUARE is nothing, not solid: the fillings between walls are made before this test, and the hot tub and the trial fences are kept off it as if the deck still stood (`let_sq`, 6.106 (3)(b)).
THE OTHER CALLERS OF ground_step KEEP TODAY'S STEP: the sight lines (surfaces.py `sight_lines`: what stands over the lidar's low shapes is read that much higher; "cannot tell" there would have to mean 0, as nan does today); the boards under a ceiling (6.104, off) and deck-own (6.106, off, closed). How many of the lidar's low shapes' squares the first reads as raised for a slope alone is told in the log, and is the next thing asked if it is many.
THE PRINT (built with the word, five lines, and a sixth where the map has a lidar): what was seen through and spared; what goes, what stays and what would be spared anew, by maker; the freed squares' numbers; the ones it cannot tell; the new test on the lot's OWN OPEN YARD, below; the sight lines' squares.
THE LOT'S OWN YARD AS A CHECK, no twin needed: up to 300 squares of open yard, and for each the yard on one side of it hidden to 3 ft past it, as a house would. (a) as it is, under a plane 0.9 ft up: how often today says a step, how often the new one lets go. (b) with MADE-UP BOARDS laid on the walks' real ground, level, 1 and 2 ft over the highest of it within 3 ft, each walk's own bumps left in: how many of those today spares the new one would let go of. Each height twice: the boards' edge sharp, 2 ft out; and past that a ramp of 3 ft more. Each square is asked by itself there, without the 6 ft round it, so the ramp's number is if anything too high.

#### (4) THE PASS RULES, WRITTEN BEFORE THE CODE, TIGHTENED ONCE BEFORE ANY RUN; NONE IS MOVED AFTER
| | asked of | holds at |
|---|---|---|
| O0 | the map beside the one without (as 6.106's) | solid +0, -0; no new deck; every freed square loses its deck and no other does, to nothing, or to 6 where the lidar's thing was seen not to be; no other top; ground kinds within 10 ft of a freed square or in a gap it lies in; none lost that the walks' own cells made. Else stop |
| O1 | second lot, lock box out: the false squares the word CAN reach (seen through, spared by today's test, no cells of their own) | 20 told or more; half or more of them go; 5 or more on each of 2 floor planes, and 5 or more in each of 2 places of 8 m |
| O2 | the same | of the yes squares that are a deck's BOARDS (3 today) 1 lost at most; of what goes and is told (10 asked) the twin has a deck's boards at ANY height on 10% at most. Yes squares that are "raised, no deck" (5 today): 2 lost at most, more is NOT TOLD until they are looked at. NOT TOLD too if the word can reach fewer than 4 of the 8 yes: nothing true was at stake |
| O3 | first lot, its 978 sq ft of open decks | 20 sq ft lost at most, and a quarter at most of those the word could take there (10 or more asked, else NOT TOLD); on 3 at most of the lost do two pictures or more have 3 built cells within 6 in of the boards' height |
| M | both lots: made-up boards on the walks' own ground | 100 squares or more that today spares, at each height; the new one lets go of 5% at most at 2 ft and 10% at 1 ft; with the ramp 10% and 20% |
| O4 | the light, June and April | as in 6.106: lawn "farther" no more than "nearer"; a cell's error not up by 0.1 |
| O5 FRESH | the lock box, once, when earned | 10 let go of and told, on 2 planes; no deck or raised level within a foot, and no deck's boards at another height, on 80%; 2 yes lost at most |

EARNED: O0, O1, M (both lots) and O4 hold; O2 and O3 do not fail, and ONE of the two HOLDS. LIVE asks O5 as well. Fewer than asked is NOT TOLD: no pass, no fail.
WHY O1, O2 AND O3 ARE NOT 6.106's: O1 asked for 53 or fewer false of 106, over all makers; this word can reach only what was seen through, at most 155 of 371 sq ft, so half of THAT is asked, and the 106 are told beside. O2's "15% yes of what is kept" went with that O1. O2 parts boards from "raised, no deck", for 5 of the 8 yes are the second, which a terrace or chance gives as well (6.106 (11)). O3 was 6 sq ft of the walks' alone; this word asks the lidar's shapes there too, and that yard is nearly level, where today's mean is right: a word that changes much there invents.
TIGHTENED BY THE SECOND READER, before any run: as first written (a) O3 could not fail: today's test spared 16 sq ft on the first lot when that was last counted (SCAN-PLAN 148), and 20 were allowed; (b) O2 could hold with nothing true at stake; (c) O1 could be met by one plane and one odd square in a second place, and O5 by one plane; (d) M had no ramp, which is where the word is weakest; its two numbers for the ramp were chosen after the drawn yards and before any real one; (e) a square "let go of" and open all the same passed O0 and counted for O1: O0 now fails.
CAN EACH BE MET: O1 is the hard one. On drawn lawns half or more goes at 12 and 20%, and a third at 30% with the yard on one side ((2)); less where a walk saw little ((9)). O2 needs four of the eight yes among the squares seen through, not known. O3 needs 10 at stake on the first lot; 16 were.
NOT FRESH: the 371, 114, 106 and 8 squares, the 155, the 978. FRESH: M on both lots (nobody has looked), the lock box, and the light.
TOLD, IN NO RULE: false told before and after; yes before and after; what stays because it cannot be told; what would be spared anew, and the twin's word on it; (a) of the yard check; the sight lines' squares.

#### (5) THE RUNS (free runner, one after another within a task)
W is `mend=yes,far=25:1:never,sky=2:15:30,study=default+asked-share+tops`; F the same without `far=`. SEVEN is 1798666624082,1798409126535,1796846156385,1796674435810,1796506957481,1796332044737,1796247961444; M is 1798666624082.
| # | task | run | words | walks | pack | needs |
|---|---|---|---|---|---|---|
| 1 | make | mkl2 | graph=lm1 nm2t:W+step-tilt | SEVEN | M | the commit |
| 2 | make | mktb | graph=ly5 u12a:F u12t:F+step-tilt | (empty) | 1796420902873 | the commit; its last line has O0 and O3 |
| 3 | shapes | sptb | why=split made=nm2t beside=nm1v clean=c2 tie=tlm evidence=s7a looks=no | SEVEN | M | 1 |
| 4 | score | s7t | clean=c2 tie=tlm placed=p3 made=nm2t now=no | (empty) | 1796674435810 | 1 to 3 READ: O0, O1, M (both) hold, O2 and O3 do not fail, one of the two holds. Beside s7a |
| 5 | shapes | sptl | 3 with lockbox=yes | SEVEN | M | 4 READ, and earned; ONCE |
`deck-why` is not put with step-tilt: 6.106's judge would then call the map "not the same", as it is not. nm1v (deck-why) is today's map to the byte.

#### (6) WHAT EACH OUTCOME LEADS TO
| outcome | then |
|---|---|
| live by (4) | live in the study default, way back `old=steptilt`; both maps updated; then the sight lines, a section of their own, if their print says 50 sq ft or more |
| earned, O5 NOT TOLD | off; a SMALL-GAINS row; the next walk is the fresh piece |
| O1 NOT TOLD (under 20) | off; a SMALL-GAINS row with the square feet that went |
| O1 FAILS, "cannot tell" on most that stay | not tuned on these squares. The question becomes another: the walks' ground UNDER such a deck, lawn or boards by its own lean alone |
| O2 or O5 FAILS | closed as built; the squares lost are looked at |
| O2 and O3 both NOT TOLD | off, nothing said of true decks: the next walk over one is asked |
| O3 FAILS | not live; the first lot's freed squares are looked at first |
| M FAILS on either lot | closed as built, whatever the twin says |
| O4 alone FAILS | off; where the lawn moved is looked at |

#### (7) BEFORE IT GOES LIVE
The features session is told: fewer 5s, no new layer. The water session is asked how it reads a 5. docs/MAPS.md: no change of format. COST PER NEW WALK: no picture and no depth more; the seconds are in the first log line. The phone could do it: planes through a few hundred numbers; not tried.

#### (8) WHAT WAS CHECKED
- OFF IS THE SAME, HARD: against the commit's own surfaces.py, on made-up yards through the whole of it: a lawn rising 20% with no lidar and with one, and a level one with one; each with no study word given, as the hourly update runs, and with `default asked-share tops`; Python 3.11 and 3.12. Every file and every line of the log the same to the byte (but the time of making and the seconds), 12 of 12. `BESIDE=<that surfaces.py>` in step_tilt_yard.py asks it again.
- ON, THE LAWN RISING 20% (a floor plane 0.9 ft up over it, the same between two garden walls 7 ft apart, a true deck beside them): of 366 sq ft of open deck 191 were seen through; today spares 89; the word lets go of 58, a step on 4, cannot tell on 26, one stays for its own cells. The true deck keeps all it had (126 of 140 squares, with and without). No square turned solid (146 and 146; with the lidar 209 and 209), between the two walls too; nothing else moved.
- ON, LEVEL: nothing let go of, all the same. O0 holds in all three. Python 3.11 and 3.12 say the same.
- O3's line said FAILS on the rising yard, as it must: 58 squares, 31 with built cells near the boards' height.
- THE JUDGE, on maps by hand: 125 false squares let go of and a true deck beside them pass O0, O1, O2 and M; one plane's squares alone let go of, true boards lost, a square gone that was not let go of, squares said to be let go of and open all the same, boards at another height, and the made-up boards' own word each fail by their own; the lock box is shut without lockbox=yes, and not opened where O0, O1, M or O2 fails.
- deck_own.py's O0 was split so that both words use it; 6.106's self-test gives what it gave. All of `npm test`, and the self-tests of surfaces, walls-split, solids-beside, deck-own and deck-under pass on 3.11.
- CHANGED AFTER THE FIRST DRAWINGS, BEFORE ANY RUN: the ground was first drawn smooth; in cells of 1 m, as it really comes, the word freed about a quarter of what it frees now on 30%, and up to 8% of a true deck a foot up. Hence the 3 by 3 mean, the "never climbing more than the yard", and the one sheet at 1.4 in (it stood at 2.4). The pass rules of (4) did not move for that.
- READ AGAIN BY ANOTHER, before any run (2026-12-31). Against a fresh copy of the commit, off is the same to the byte again, 12 of 12. Drawn besides: a house's corner, a hollow, a hill top, two slopes, a yard seen only as a strip near by or far off, a deck 24 ft deep, a stoop of 6 by 8 ft, a deck taken for ground on half its boards, the map's deck smaller than the true one, and the phone's own columns (scan/lib/locate.js: a 1 m column with under 12 points takes the LOWEST of the nine round it). A bank, a hollow, a corner or a yard seen as a strip gives "a step" or "cannot tell" and stays as today; no square becomes a deck for it. Found and mended: the ramp (3), the rules (4). With the ramp's question a deck in the map 4 ft smaller than the true one loses 0 to 5% of its squares where it lost up to 13; a lawn rising 30% to a wall gives 31% where it gave 55.

#### (9) LIMITS
- MADE-UP GROUND PROVES THE CODE AND NO NUMBER OF A LOT. How many of the 155 sq ft lie on a slope is not known; nobody has looked.
- WHERE IT CAN STILL TAKE A TRUE DECK: where every walk smeared the deck's edge into a long ramp, on made-up ground, the yard on one side; of all its squares, for a deck 1, 2 and 3 ft up. A ramp of about 7 ft: level 0, 0, 0%; the yard rising 12% 20, 0, 0%; 30% 3, 0, 0%. A ramp of about 10 ft: level 0, 6, 3%; 12% 31, 23, 12%; 30% 12, 20, 11%. With the yard on three sides 1% at most under 7 ft and 10% at most under 10. Such ground looks like a lawn that goes on. How long the real walks' ramps are is not known. By the code a walk's ground is one height for each 1 m column, so one edge smears over 3 to 7 ft and not over 10; not measured. M asks 3 ft past the sharp edge, O2 and O3 the real decks.
- A STOOP: 6 by 8 ft, 1 ft up on a pad with the yard rising 20% to it, loses 9 or 10% of its squares; 2 or 3 ft up 0 to 4%. A deck 1 ft up that the walks took for ground on half its boards, the yard rising 20%, 7 to 13%.
- WHERE A WALK SAW LITTLE it frees little: with a quarter of the 1 m columns on the lowest of the nine round them, a lawn rising 12, 20 or 30% gives 34, 18 and 7% (yard on one side), 26, 41 and 13% (three). How many of the real columns are so is not known; O1 may well fail for this alone, and the print's fifth line, the lot's own yard with no boards, says how much is to be hoped for.
- A freed square may have built cells at the boards' height (told in the print's third line; O3 asks it of the first lot). Today's test takes such squares off elsewhere all the same.
- WHERE IT DOES NOT HELP: a bank, a terrace or a retaining wall just before the house stays spared (a step in plain ground is a step); so does a third of a 20% lawn and two thirds of a 30% one with the yard on one side, "cannot tell".
- A STAIR OR A RAMP to a door, taken for ground, is not drawn here.
- "The yard" is what is neither solid nor open in the map, two squares off, as today: ground across a wall, or through a house, counts as today.
- M on a lot without 100 squares of open yard that today spares is NOT TOLD (the made-up level yard has 21).
- The word changes one made map. The deck that a later map carries over is not asked.

#### (10) SPECULATION
- Most of the 155 are plain ground on a slope (106 of the 114 open squares told outside the lock box are false, 6.106); the word would then take 30 to 100 sq ft. A guess.
- If "cannot tell" is large, the reason is the doubt of a yard seen 8 ft and more away, and the walks' lean under the deck is the better question ((6)).

#### (11) WHAT CAME OF IT (mkl2 52974260327, sptb 52976222964, mktb 52976223610 read, 2026-12-31; 4 and 5 not made)
HARD:
- O0 HOLDS on both lots: 32 sq ft let go of on the second, none on the first, nothing solid, nothing else moved. M HOLDS on both: made-up boards 1 and 2 ft up are never let go of; with a ramp 11 and 6% (second lot), 16 and 10% (first, at its limit).
- O1 FAILS: 18 of the 74 false squares it can reach go, 24% (50 asked), on one plane in one place.
- O2 FAILS: of 19 told that go the twin has a deck's boards, at some height, on 2 (one more than allowed); 1 of the 8 yes was at stake, and it went.
- O3 NOT TOLD: on the first lot today's test spares nothing.
- False told 106 to 88, yes 8 to 7: still 7% of what the twin tells.
So it stays OFF; SMALL-GAINS W47. The rules are not moved.
WHAT THE PRINT SAYS OF WHY: of the 135 sq ft today's test spares, 98 it cannot tell. There the yard is 5 to 9 ft off and leans 4 to 10%, and the ground stands 4 to 6 in over the yard AS IT SLOPES with a doubt of 4 to 8 in. So it is not the lean of 20 to 30% I had put it down to in 6.106 (11): that was read off the LARGEST planes as a whole, not off the squares left in the map. Most of these squares lie a few inches up over a gently leaning yard, which is a patio, a path, a tread, a bed, or the walks' own steps in the ground.
SO THE MATTER IS HOW HIGH, NOT WHICH WAY IT LEANS. A plane 0.1 ft over its own walk's ground (6.106 (11)) stands in the map 1.2 ft up as a deck. The ground told a metre at a time (6.108) is under every one of these heights. The boards are asked again after it, not before: a third word on top of heights that are wrong by the same few inches would be tuned to the error.

### 6.108 The ground under A WALK'S OWN POINTS: ONE SMOOTH SHEET A WALK IN PLACE OF ONE NUMBER A METRE (`ground-why` a print, `ground-under=` the change; OFF)

2026-12-31: designed, attacked and built, everything OFF. READ THE SAME DAY, (14): the walks' own ground is far nearer the truth, and the MAP made on it is NOT better: not live. Every rule below was written before any run and is not moved after; the attack on the built code changed two things of the first lot's before any run, said in (11). Line numbers in (1) and (3) are those of surfaces.py at 71ec11ca.

#### (1) THE MATTER (HARD unless said)
- surfaces.py tells every depth cell's height from ONE number a 1 m square of the walk's own frame, gmed (2057-2062), the middle of ALL the kept points' written ground there. Two faults lie in it.
  (a) A STAIRCASE. On a lawn falling 20% a metre holds 8 in of fall.
  (b) THE CROSSHAIR'S NUMBER. A point past 6 m, or of the wide look, has no floor of its own and carries the running average of what the phone last aimed at. Of the second lot's kept points 27 to 53% have their own floor (a walk each); the rest carry the average or a cast plant's ground. Over ground the walk saw near, the average is off 15 to 45 in for 20% of such points, by walk (68 to 120 in for 5%).
- plants.py had (b) mended on 2026-12-23 (ground_under 385, called 821) and has only (a) left (578-583, 704-708). surfaces.py was never mended for either.
- What reads gmed in surfaces.py: a picture's cell's height and so ground / thing (1738-1740), the camera's height over the ground (1808), CLOUD_CELLS' (h, gy) (1886), the walk's grid WALK_GROUND (2068), ARCore's planes (2100), its tracked points (2141). The kept points' own height is y - g as written (2029, 2041).
- What does NOT: the near looks and the fitted planes (1744 on; they start from the phone's labels). They alone feed ground-passes.json, so ground-fix.mjs and public/lib/walk-ground.js.
- Checked again here on made-up walks (2 walks each; inches off the true ground at 50/80/95 of a picture's ground cells; "called ground" = within 8 in; "over 1 ft" = true ground told as a thing over 1 ft up):
    yard           today              own floors only     the sheet, with names   called ground     over 1 ft
    level          0.7/1.1/1.7        0.9/1.3/1.7         0.5/1.1/1.8             89 -> 89%         0.5 -> 0.4%
    20% fall       2.5/4.9/24.1       2.1/4.1/7.7         0.4/0.7/1.2             81 -> 91%         3.0 -> 0.1%
    30% fall       3.9/7.7/32.4       3.3/6.5/13.9        0.6/0.9/1.4             71 -> 91%         6.1 -> 0.1%
    a ridge, 30% down both sides
                   4.0/8.2/16.9       3.0/5.8/10.1        0.6/1.0/1.7             71 -> 92%         6.5 -> 0.1%
    a 2.5 ft wall  1.3/3.1/29.2       1.2/2.6/16.1        0.5/1.4/2.5             79 -> 89%         7.2 -> 1.4%
  Made-up walks share the made-up camera's faults and prove no real gain.

#### (2) WHAT IS BUILT
A new file, scan/tools/own_ground.py: sheet_of(points, how) -> (x0, z0, cell, G) and at(x, z) on it. Pure, numpy and scipy, Python 3.11, self-test in it.
THE SHEET, from one walk's kept points alone (session frame; no other walk, no lidar, no twin; the written ground is not read):
  1. the points surfaces.py keeps already (`fin`, 2025), within 6.5 m of the camera and 0.4 m or more under it;
  2. 0.25 m squares; in each the LOWEST height at which its points lie 70% as thick as at their thickest, then the middle of those within 4 in;
  3. a square whose points at that height are by half or more NAMED by the phone a thing (building, structure, object, tree, vehicle, person; the phone has no name for a shrub) says nothing;
  4. what stands over 8 in above the ground on every side within 9 ft says nothing (an opening: any lean, any long step stays);
  5. each square's height: of the 49 tilted planes 1.75 m wide that hold it, those that fit about as well as the best, averaged (a step's two sides never share a plane that fits);
  6. where nothing was told: the nearest told square, leaning on as the yard does there, for 10 ft; past that its height carried flat. Counted in the log, never dropped.
SMOOTHING NEVER CROSSES A STEP BY A RULE OF ANGLE OR HEIGHT: a plane across a step simply fits badly.
THE WORDS (surfaces.py STUDY):
  ground-why           a PRINT. All four grounds made for every walk, their numbers printed, their grids added to square-tops.npz (keys gwhy_*). No other byte of the map differs.
  ground-under=sheet   the change.
  ground-under=own     the rival, the simplest cure: gmed as today, from points with a floor of their own only (plants.own_floor's test). Cures (b), not (a).
  ground-under=half    THE NULL: today's rule, the metre grid shifted half a metre both ways. As good and as bad as today; what it moves is the luck of the grid.
  -ground-under        turned back by TUNE_OLD's own way (320-327), as every word.

#### (3) THE ONE PLACE
load_walk, 2057-2062: after gmed, `under = own_ground.at` where the word is on. The readers named in (1) ask `under(x, z)`; the kept points' g_ (2024) is replaced BEFORE 2026, so 2029 and 2041-2052 follow; WALK_GROUND gets the sheet's own grid, whose cell is the tuple's third number (cloud_study.march reads it so, 447, 458). So each cell keeps h + gy = its true height, to a float's rounding.
Two consequences, both in surfaces.py:
  - THE 3D FILE'S LIFT (1151-1154, 1165, 1350) steps by the pooled ground of a 1 ft square. Under the word a cell is lifted by that square's pooled ground PLUS (its own gy less its own walk's middle gy in that square). A dot then stands at its true height, moved only by what the walk differs from the pool. With gy constant in a square it is today's to the bit.
  - register_heights (2331) fits each picture to its walk's agreed ground: it reads the cells, so it reads the new heights. Its rule is not touched.
FIRST STEP = surfaces.py WHOLE (built things, ground kinds, decks, sight lines, 3D file), NOT plants. Why not the 3D file alone: the dots are what is looked at, the map is what the shade and water maps read, and the fault makes true ground into things there. Why not plants yet: their worse fault is mended already, they carry most of the light on the lawn, and two changes at once could not be told apart. Plants are 6.108's second word, if this one goes live.

#### (4) HOW IT LIVES WITH THE REST
- walk-ground.js, the ONE home: it is not another way of fixing or fusing the ground. It says how high a walk's own cell stands over that same walk's own ground, in that walk's frame; nothing is laid on the lidar, nothing pooled, no ground is handed on. The home's input is untouched, so THE BELIEVED GROUND (3,143 squares) MUST BE THE SAME TO THE BYTE: a code check; if not, stop. On a lot with no lidar the map's plain ground is terrain_of's "cell" pooling and would change (for the better on made-up walks); neither lot has none, so that is NOT TOLD here.
- The home's near looks are held out of the sheet, so they may judge it (W2, W3). They share the phone's depth: a depth that is wrong everywhere is not found this way.
- step_tilt.py and deck_own.py stay OFF. ground_step (cloud_study 1110) stays: a deck wider than 9 ft still passes for the walk's ground, as today, and ground_step takes its height off. A deck under 9 ft that stands free now stands over the ground. One against a house, or against anything whose other side was not seen, does so only where the phone NAMES it: square feet nobody saw raise no objection to a height, so unnamed boards there become the ground (12). By shape it cannot be told from a narrow terrace, which must stay; so no rule was added, and W6 and M5 judge it.
- one_surface.py reads h + gy (450): unmoved but through register_heights.
- No lidar rule, no cut by distance from the lidar: nothing here reads it.

#### (5) FRESH AND SPENT
Spent: the seven walks and the clean twin's open folds; 6.105 already says heights alone take the dots' ground from 3.5/6.6/10.4 to 2.9/5.8/9.6, so M1 is half foretold; 114 told open-deck squares (8 yes, 106 false); the false solid at the 20 walls (285 sq ft). Fresh: every walk's ground against its near looks and against the other walks' (W2, W3), the steps (W4), under things (W6), the first lot whole, the lock box (fold 3), and the next walk. The sheet's own numbers (70%, 9 ft, 8 in, 1.75 m) were chosen on made-up yards and are frozen here.

#### (6) THE JUDGES AND THE RULES
A new file, scan/tools/own_ground_judge.py, called from walls_split.py as 6.106's and 6.107's are (576-581: a key in square-tops.npz calls it), so `why=split` prints it and neither tune-measure.sh nor scan-tune.yml changes. A line with fewer than its least is NOT TOLD, never a pass. Errors are inches, "off" at 80 of 100 unless said; one number a walk (the middle difference) is taken off first.

STEP A, the PRINT (`ground-why`; no map changes). Today, half, own, sheet, side by side:
  W1  OFF IS OFF. The map with ground-why = the kept map without it (nm1v; first lot u11), every file to the byte but square-tops.npz's new keys. Else make the map without the word at this commit and ask again before calling the code wrong.
  W2  NEAR. Each walk's ground against its OWN near looks. Pass: sheet <= 0.75 of today's; no farther at 95; not farther in more than 1 walk. Least 1,000 squares, 5 walks (just five of the second lot's seven have near looks: one walk short and it is NOT TOLD). The first lot has none: (11).
  W3  AFAR, A WALK LEFT OUT. Squares where this walk has no point within 6.5 m, against the OTHER walks' near looks. Pass: sheet <= 0.85 of today's. Told apart: within 10 ft of what it saw, and past it (past it: not farther than today's). Least 300 squares, 3 walks.
  W4  REAL STEPS. Twin squares within 2 ft of a step (6 in or more within 2 ft beyond the slope). Pass: share off by over half the step not up, and off at 80 not up. Least 100 squares, 3 places.
  W5  THE TWIN'S GROUND, all squares a walk's ground covers. Pass: sheet <= 0.80 of today's, not farther at 95.
  W6  UNDER THINGS. Twin squares with a plant or a built thing 1 ft or more over a told ground: share where the walk's ground stands over 4 in too HIGH not up by over 2 points (own floors alone failed so on made-up shrubs). Least 100.
  W7  NO LEAN ONE WAY. The middle height over the sheet of the cells called ground lies within 1 in of nought, and no farther from it than today's by over half an inch.
  THE NULL: `half` must NOT pass W2 or W5; if it does, that judge says nothing, and the word is not made.
  WHICH ARM: the sheet goes on if W2, W3, W4, W5, W6, W7 hold (W4, W6 may be NOT TOLD, said so). `own` goes on in its place if it holds them too and has 0.9 or more of the sheet's gain on W2, W3 and W5: the simpler one is preferred.

STEP B, the MAP (the arm that went on, and `half`; against nm1v = today). THE GAIN must be over twice what `half` moves the same number.
  M0  the believed ground the same to the byte (code check).
  M1  3D ground, every dot, against the twin (today 3.9/7.6/13.2): at 80 <= 0.90 of today's (6.8 or less), not farther at 50 and 95; twin squares that have a bold ground dot today and keep one >= 97%.
  M2  3D walls (8.5/19.7/31.2): at 80 up by 0.3 in at most; thin things with a bold dot 2,911 -> 2,824 or more (97%).
  M3  THE CHANGE in walls and decks (score): what it puts, right to false 2 to 1 or better; what it empties, not more right things than false ones. Each side with 40 told, else NOT TOLD. And the whole fused model (5,040 right, 691 false): false not up by over 10 unless right is up three times as much.
  M4  false solid at the 20 walls (285 sq ft) not up by over 5; right wall there down 2% at most.
  M5  open decks: of the 8 yes at most 2 lost; the 106 false not up.
  M6  light on the open lawn: cells farther from the twin's not more than nearer; the usual cell's error (1.0 June, 1.0 April) not up by 0.1; lawn off by 3 or more not up by 0.3 points.
  M7  the walks against each other ("THE GROUND'S RISE AND FALL", 80%: 10.3 to 20.4 in, by walk): lower in 5 of the 6 walks told, and none up by over 1 in.
  M8  THE FIRST LOT, no twin: W1, W7 and M0, M7 hold there, and W2, W3 as (11) asks them there; its 978 sq ft of lidar's decks lose 20 at most.
  Then THE LOCK BOX, once: M1, M3 and W5 on fold 3, same direction as outside it (not farther at 80; put right over false).

#### (7) RUNS (free runner; a map of the second lot takes about 13 minutes)
W = `mend=yes,far=25:1:never,sky=2:15:30,study=default+asked-share+tops`; F = the same with no `far=`. No name here was used before. The arm written `<arm>` is `sheet` or `own`, as run 3 says.

| # | task | run | words | walks, pack | told |
|---|---|---|---|---|---|
| 1 | make | mkg1 | `graph=lm1 nm1g:W+deck-why+ground-why` | seven, 1798666624082 | W2, W3, W7 in its log |
| 2 | make | mkg2 | `graph=ly5 u13n:F u13g:F+ground-why` | first lot's, 1796420902873 | W1 (its last line), W2, W3, W7 |
| 3 | shapes | spg1 | `why=split made=nm1g beside=nm1v graph=lm1 clean=c2 tie=tlm evidence=s7a looks=no` | seven, as 1 | W1, W4, W5, W6 and WHICH ARM GOES ON |
| - | STOP AND READ | | on only with an arm that goes on, and the first lot's W1, W7 held and its W2, W3 not farther ((11)) | | |
| 4 | make | mkg3 | `graph=lm1 nm3h:W+ground-under=half nm3g:W+ground-under=<arm>` | as 1 | M7 (its last line sets nm3g beside nm3h) |
| 5 | dots | dg1, dg2 | `made=nm1v+nm3h+nm3g clean=c2 tie=tlm`, then the same with `hang=yes` | as 1 | M1 and M2 at 80; M2's thin things |
| 6 | shapes | spg2, spg3 | as 3 with `made=nm3g beside=nm1v`, then `made=nm3h beside=nm1v` | as 1 | M0, M4, M5 |
| 7 | score | sg1 | `clean=c2 tie=tlm placed=p3 made=nm3g+nm3h against=nm1v now=no` | walks empty, 1796674435810 | M3, M6 |
| 8 | make | mkg4 | `graph=ly5 u14n:F u14g:F+ground-under=<arm>` | as 2 | M8 (M0 is its last line) |
| 9 | the lock box | spg4 | 3 again with `lockbox=yes`, once, only if all of B held; M3 there by run 7 with `lockbox=only`; M1 cannot be asked there (`dots` has no word that opens it) | as 1 | |

u13n and u14n are the first lot's map without the word, made in the same run: the kept u11 cannot be set beside another run's map there (that lot has no twin, and `why=split` wants one).
Log lines under 890 characters, each holding "built things for the fused model"; counts, inches and square feet only.

#### (8) WHAT EACH OUTCOME LEADS TO
  A fails W2, W3 or W5     no map is made; a row in docs/SMALL-GAINS.md (G) with the numbers and the words' switch.
  A fails W4 or W6 alone   the sheet swallows real steps or bushes: not made; `own` is asked the same rules and may go on alone.
  B: M1 fails, rest hold   not live. Row in SMALL-GAINS.
  B: M1 holds, M3, M4, M5 or M6 fails   the map is NOT remade on it. The 3D file alone (the lift of (3)) may be proposed as its own word, with rules of its own, not taken as passed.
  B: a rule NOT TOLD       says so in the log; it goes live only if M1, M3 or M4, M6 and M8 are told and hold.
  All hold                 `ground-under` into STUDY_DEFAULT, turned off by -ground-under; then the same sheet for plants.py (578-583, 704-708) as a second word judged first on the light.
COST PER NEW WALK: about 1 s and 400 MB for 1.5 million points (the sheet, made-up walks, measured by its maker), so a few seconds a walk on the free update; $0. It reads only what the phone has: the phone could do it.

#### (9) WHAT IT DOES NOT DO, AND SPECULATION
- It does not mend a walk's height wandering (6.105), a wrong depth, or a deck over 9 ft wide taken for ground.
- Weak on a level lawn with a bad depth: 1.3/2.8/5.0 -> 1.7/3.1/6.3 in (made up). The first lot is the flatter one and will gain least.
- SPECULATION: most of the gain in the maps will be fewer false built squares and decks on the slopes, and steadier ground kinds; the light on the open lawn will hardly move, since plants carry it. The larger light gain, if any, is the second word's.

#### (10) THE DESIGN ATTACKED, AND WHAT WAS SETTLED
 1 "The opening cuts a ridge's crest." Tried: a ridge with 30% down both sides, middle 6 ft: 9.1/12.2/15.5 today, 0.5/1.0/1.8 the sheet. A 2 ft mound 10 ft across: 2.3/8.4/13.2 -> 1.1/2.4/5.2. Settled.
 2 "The lowest heights lean the ground down, so all things grow." Tried on seven yards: the sheet stands 0.2 to 0.6 in OVER the truth in the middle, and true ground's middle height is -0.4 to -0.1 in (today -0.2 to +1.0). So things shrink by a hair, not grow. My first W7 (the middle moves 1 in at most) would have failed the cure on a ridge for mending today's +1.0; it asks nearness to nought now. The 1.4 in a kept point is off (50 of 100) is depth noise: no ground takes that away.
 3 "Real walks have fewer points." Thinned to 7%, about 30 points a square metre: at 80 it goes from 0.7 to 0.9 in on a 20% fall and 1.4 to 1.8 at a 2.5 ft wall (95: 2.5 -> 5.9; today 29.3). Settled; the wall's 95 is the weak place.
 4 "Judged by itself." The sheet and the near looks share the depth. So W3 uses other walks, W5 the twin. If only W2 held it would not go on.
 5 "gy changes, so the walks' believed ground does." It does not: 1744 on does not read gmed. M0 would find it if this reading is wrong. On a lot with no lidar it does change: open.
 6 "Every threshold after it (STAND, FLAT, DECK, halo, solid-seen, trust-table) was tuned on the stepped ground." True, and the largest risk. Nothing is retuned here; M3 to M6 are the answer, and a failure there means the 3D file alone or nothing.
 7 "Plants and walls stand on two grounds." They do today as well (surfaces.py has (b), plants.py not); the word brings them nearer. A wall and a plant of one height may differ by up to the staircase's few inches until the second word.
 8 "A drifting walk makes two layers, and the lowest is a layer, not the ground." Two laps 2 to 4 in apart: 2.7/5.4/17.1 -> 1.1/2.3/4.3. A walk apart by a foot was not tried: SPECULATION that it takes the lower lap; W3 would show it.
 9 "The names are the phone's and unknown on real walks." In the check they were right 80% of the time with 5% of ground wrongly named. Without names the sheet is still far ahead of today, and shrubs are what it loses: W6 asks just that, the more so as the phone has no name for a low shrub of its own (it says tree, or nothing).
10 "More cells called ground: turf put where a bed's rim stood." Possible: a rim under 8 in is ground today too. M3 counts it.
11 "The null is too weak." `half` moves the staircase but keeps the crosshair's average. That is why `own` is there: it tells the gain of (b) from that of (a). A made-up ground that is smooth and wrong is not a null worth a map.
12 "Two more maps only to prove bytes." Dropped: nm1v (deck-why) and u11 are kept and are what W1 sets beside. surfaces.py has changed since nm1v only by step-tilt, which is off (418d3184).
13 "A step narrower than what is told." A kerb's share off by over half its height goes 43 -> 14% and a stair's 63 -> 21%, not to none: at the edge itself (4 in either way) no rule can say. The wall's foot is kept by the lowest-dense rule; W4 judges it on real steps.
14 "h + gy the same to the byte." Not so: h is rounded to a 32-bit float, so to about a thousandth of an inch or less. No rule asks bytes of it with the word ON.
15 "The pooled lift hides a gain." If the pool (terrain_of "cell") stays rough, M1 falls short while W2, W3 and W5 hold. Then the pool, not the sheet, is next; it is not to be patched inside this word.

#### (11) WHAT THE BUILDING FOUND, SETTLED BEFORE ANY RUN (no rule of (6) moved)
- The design hooks load_walk before `ok` alone. Each kept point has a written ground of its own as well, so the arms had to be told apart there: `sheet` replaces every one; `own` keeps it where the point has a floor of its own and gives the rest the arm's number; `half` keeps them all and shifts only the metre grid, or the null would carry a second change.
- The planes ARCore found stood over their own walk's ground too, so they get the same lift as the cells in the 3D file (3).
- (3) says the lift is today's to the bit where gy is constant in a square. So it is; but under the word every cell of a square is lifted by its own gy less its walk's MIDDLE gy there, so a square with one walk's cells of two grounds shows both.
- A walk with too little near ground (200 points), or one that fails in the reading, is read as today, said in the log and kept in the map (`gund_done`). A map where any walk was not told is not to be judged, and every line says so.
- W1's first lot could not be set beside u11 (see (7)). M0 is NOT TOLD, not FAILS, where no ground is believed a square at a time at all.
- M7's numbers stood only inside a line that is cut at 890 characters; the maker now prints them in one of their own (THE WALKS' GROUNDS ON ONE ANOTHER), with ground-why as well, so today's stand beside.
- How each rule is counted where (6) left it open. W2: each near look against the ground at its own place, the middle a 1 ft square of the walk. W3: "no near point" is none in the square or beside it; one offset a pair of walks, over 30 shared squares or more; past 10 ft asked only of 100 squares or more. W5: 1,000 squares at least. W4, W5, W6: a square counts once for each walk that covers it, the leasts count squares. A walk with under 30 squares is left out. W6 is also printed, in no rule, for things that begin 1 to 6 ft up: there the sheet can stand on a bush's foot.
- THE ATTACK ON THE BUILT CODE, before any run (2026-12-31):
  THE FIRST LOT'S W2 AND W3 COULD NEVER BE TOLD: all its walks are from before the near looks, yet going on asked them to hold. Asked in their place there: each picture's own fitted ground instead of the near looks (what the home reads on such walks), and only that the arm is NOT FARTHER than today by over 0.3 in at 50 and at 80 (300 squares, 2 walks; W3 300 squares, 3 walks). No gain is asked, for that lot is flat and (9) says it gains least. On a lot with near looks the line is in no rule. This is a rule CHANGED, before any number of a lot was seen.
  M1's and M2's second halves (squares and thin things that keep a bold dot) were printed by nothing: tune_dots.py now sets every map after the first beside the first, M2's thin things under `hang=yes`. One map alone prints what it did.
  M8's decks were printed by nothing: M0's line now says how many square feet of open deck were lost, and the solid before and after.
  `deck-why` is out of run 4: with it 6.106's judge finds the map changed and says STOP. Run 1 keeps it, for nm1v was made with it.
  W1 says how many of the five files it could hold.
  "The gain must be over twice what `half` moves" is worked out by hand from the two maps' lines; no code says it.
- A real step in the twin (W4): higher or lower by 6 in or more than its own slope would have it, within 2 ft.

#### (12) WHAT WAS CHECKED (made-up yards; no lot)
- OFF, byte for byte: surfaces.py of 71ec11ca against this one, three yards (20% fall with a wall, no lidar; the same with one; level with one), with the bench words and with no study word at all: every file (4 or 5) and the log the same, on Python 3.11 and on 3.12.
- `ground-why`: every file the same but square-tops.npz's new keys (W1 on all three yards), its five log lines the only new ones (six where a walk has no near looks). TUNE_OLD="groundunder groundwhy" gives back the plain map and log.
- ON, 20% fall with a wall 2.5 ft across it: the 3D file's ground off the true one at 50/80/95, a square foot's middle: today 0.7/1.8/3.6 in, `half` 0.8/1.9/5.0, `own` 0.3/0.6/1.5, the sheet 0.4/0.7/1.5. The wall stays 2.5 ft high. Level: 0.8/1.2/2.0 to 0.4/0.8/1.5. The believed ground (ground-fix.mjs) the same to the byte with a lidar, and the passes the same in all four arms.
- The sheet alone on nine yards (level, 20%, 30%, a ridge, a wall, a kerb, a stair, a terrace, shrubs): 0.2 to 0.3 in at 80, the stair's 1.5 at 95; a number a metre 0.0 to 4.7 at 80.
- The judges on both sides of each number, and through walls_split.py on a made-up twin: a step smoothed away fails W4, a null as good stops it, ground held up by shrubs fails W6, a moved file is told by name, the lock box stays shut until the rest has held.
- THE ATTACK'S YARDS, made up, two seeds: the ground over 4 in too HIGH under the thing, today / `own` / the sheet:
    a free-standing deck, unnamed                      77/70/1%
    a deck 6 ft deep and 20 in up against a house      named 40/61/24%, UNNAMED 40/61/74% (the middle 22 in up: the boards are the ground)
    a hedge 3 ft deep against a house                  named 6/9/8%, unnamed 6/9/22%
    ferns                                              named 88/88/12%, unnamed 39%
  A narrow raised terrace beside a house is kept as a real step (-0.8/0.6/2.2 in at 10/50/90, today -30/-0.2/10); so is a 2.5 ft bank at 45 degrees (-1.2/1.0/3.5, today -25/0.7/31).
- OFF again by another's own yard and words (reach 12 and 14, `default` and eleven words more): the files and the log the same to the byte.
- One walk made to fail in the reading: read as today beside the two that are told, and the map marked not to be judged.
- `npm test`; walls_split, solids_beside, step_tilt_yard, deck_own_yard and roof_open_yard on 3.11, walls_split on 3.12 as well. NOT passed: `tune_tops.py --selftest` stops at a count of its own (the twin's cells with a walk's cell and without) in 71ec11ca just the same, and on 3.11 at tune_walls.py's f-strings; its dump, the one place touched, is read by the yards here.
- COST, measured: 1.5 million points spread over 120 by 60 m, the sheet 2.6 s and 180 MB, on one core of this machine beside other work ((8) said about 1 s and 400 MB).

#### (13) NOT PROVED
- A deck or shrubs against a house that the phone does not name: the sheet is WORSE than today there (12). How often a real walk has it is not known; W6 and M5 are to be read for it before the other numbers.
- Nothing of a lot. Whether the walks gain is runs 1 to 3's to say, and the map's change is run 4 to 8's.
- Where a walk saw no near ground beside a wall, the sheet carries the ground it did see, and it can be the wrong side's: in the made-up yard W3 at 95 is 30 in there (today 19). W3's rule asks 80 alone, so it can pass with it; the print shows the 95, and it is to be read.
- The near looks (and on the first lot the fitted ground) and the sheet share the phone's depth (W2). A depth wrong everywhere is found by neither.
- SPECULATION: `own` may do as well as the sheet on a lot (in the yard it does, but the yard's floors are truer than a phone's). If so the simpler one goes on by (6).

CONFIRMED BY THE CORE SESSION before any run (2026-12-31): the first lot's W2 and W3 ask only "not farther than today by over 0.3 in", because its walks have no kept near looks. They are a guard there, not a proof; the gain is asked of the second lot alone.

#### (14) WHAT CAME OF IT (mkg1 52987561440, mkg2 52989725568, spg1b 52993139746; then mkg3 52993413661, dg1 52998589193, dg2 52998832881, spg2 52998589803, spg3 52998833757, sg1 52998589787; read 2026-12-31. spg1 stopped on a fault of the judge's, the clean twin's places being two numbers and not one; mended, and its made-up twin now has them so)
STEP A, THE GROUND UNDER THE WALKS' POINTS: EVERY RULE HOLDS FOR THE SHEET (HARD; in, at 50 / 80 / 95 in 100):
| | today | half (null) | own floors | sheet |
|---|---|---|---|---|
| W2 own near looks, 10,652 sq ft, 5 walks | 1.5 / 3.8 / 12.8 | 1.5 / 3.7 / 12.3 | 1.5 / 3.5 / 11.6 FAILS | 0.6 / 1.7 / 9.0 HOLDS (0.44) |
| W3 other walks' near looks, 7,687, 7 walks | 32 / 67 / 103 | 29 / 65 / 107 | 9.5 / 28 / 70 | 7.4 / 23 / 51 HOLDS (0.34) |
| W5 the twin's ground, 6,211 | 4.6 / 24.3 / 59.7 | 4.6 / 24.2 / 59.5 | 3.3 / 9.6 / 28.5 | 2.5 / 7.2 / 22.5 HOLDS (0.30) |
| W4 real steps, off by over half of it | 56% | 53% | 51% | 39% HOLDS |
| W6 over 4 in too high under things | 23.3% | 23.7% | 22.1% | 16.7% HOLDS |
W1 yes on both lots; W7 holds on both. The first lot (asked for harm alone): sheet nearer on both, 4.6 to 3.1 near and 34 to 15 afar at 80; `own` FAILS there.
STEP B, THE MAP MADE ON THE SHEET (second lot): NOT PASSED.
| rule | the sheet | the null, today's grid moved half a metre |
|---|---|---|
| M0 believed ground the same | HOLDS | HOLDS |
| M1 3D ground at 80 | 8.4 to 7.9, 0.94 (0.90 asked): FAILS | 8.4 to 8.4 |
| M2 walls; thin things kept | nearer by 0.1 in; 2,555 of 2,911 (2,824 asked): FAILS | farther by 0.1; 2,650: FAILS |
| M3 put right : false; fused false (691) | 42 : 30; 737, right 5,040 to 5,035: FAILS | 50 : 34; 748, right 5,058 |
| M4 false solid at the walls 285; true 123 | 277; 119 (121 asked): FAILS | 294; 122 |
| M5 decks: 8 yes, 106 false | 7 of 8 lost, 7 yes now; 106 | 2 lost, 14 yes now; 128 |
| M6 lawn's light nearer / farther | June 0.3 / 0.5, April 0.4 / 0.5: FAILS | not better either |
| M7 the walks' grounds on each other | nearer on 10 of the 11 told, one farther (8.9 to 13.1) | as today |
| M8 the FIRST lot (mkg4 52998589657): open decks lose 20 sq ft at most; M0 there | 855 sq ft, 55 lost and 55 new; solid 6,469 to 6,429; M0 as told: FAILS on the decks (one small walk of nine, 1795742769217, saw too little ground from near and was read as today, so M0's map is NOT TOLD in full) | not made |
M8's 55 and 55, looked at the same day (docs/SCAN-PLAN.md 220): 54 and 48 of them are only the edge of a deck that both maps have. The rule failed as written; what it failed on is not a deck lost.
So it stays OFF; SMALL-GAINS G27. No rule is moved. The lock box was not opened.
THE NULL TEACHES MORE THAN THE CURE (HARD): moving the metre grid by half a metre, which is neither better nor worse as ground, changes 1,876 fused cells, makes 57 more of them false and 18 more right, loses 9% of the thin things, and takes away 136 of the 371 sq ft of open deck while drawing 126 others. So
  (a) THE MAP'S OWN CHANCE IS LARGE. A change that moves heights is not told from chance by M2, M3, M4 or M5 at these sizes. A later rule on such a change is to be written against what a shift of the grid does, and more than one shift.
  (b) OPEN DECKS BY A FLOOR PLANE ARE MOSTLY CHANCE: a third of them come and go with the grid. That is another matter than their being false (6.106), and speaks for asking more of them altogether.
  (c) SPECULATION: today's map may be a lucky draw of its grid, for every rule since December was chosen on it. Then ANY redrawing looks worse at first by about 50 false cells. Several shifts of today's grid would tell.
CORRECTED THE SAME DAY (6.109 (1)): the 691 above and in M3's row is a trial map's score (nm1a), not today's, which holds about 738 false. So the grid moved made about 10 more false and not 57, the sheet's 737 is level with today's, and (c) has no number behind it. M3 fails still, by 42 : 30 and by what it empties: 50 things the twin has, 31 it saw as air.
THE SOLID THAT WENT, 9,922 to 8,174 sq ft, is mostly no wall lost: the lidar's shapes on the walks' squares went from 7,030 to 5,371 sq ft. The likely reason, NOT MEASURED: the map's box is drawn round the walks' cells, far cells moved, and a lidar building at the box's edge is no longer inside it.
WHY THE BETTER GROUND DOES NOT REACH THE MAP: not known. Candidates, in the order to be asked: the pool (the 3D file and the map stand on the walks' grounds pooled a square at a time, which was foreseen in (10) 15); the numbers after it, chosen on stepped heights; the wall squares' own feet. It is 6.109.


### 6.109 HOW MUCH OF A MAP IS CHANCE, AND THE TRUER HEIGHTS BROUGHT TO THE 3D VIEW'S DOTS (`ground-under=at<x><z>`, `own-heights`; OFF)

2026-12-31: designed, attacked and built; nothing of a lot has been run. Every rule below was written before any run and is not moved after the chance is known. HARD = read in a log, the code or a check made here; GUESS and SPECULATION are said so. "Yard" = made-up yards; the change was thought out on them, so they are not fresh. A RULE NOT LISTED IN (4) OR (8) IS A PRINT AND CARRIES NO WORD.

#### (1) THE MATTER
- HARD. 6.108: the sheet tells the ground three times nearer the twin's, and the map made on it is no better. One other draw of today's map (`half`, the metre grid moved half a metre) moved as many squares as many past "gains": fused, all but roofs, half 5,058 right and 748 false, the sheet 5,035 and 737.
- HARD, AND A CORRECTION OF 6.108: TODAY'S OWN COUNT IS ABOUT 5,038 RIGHT AND 738 FALSE, NOT 5,040 AND 691. That pair is the score of nm1a, a TRIAL (`ceil-agree`, 6.101; score s7c), and was carried into 6.108 M3 as today's. Read back from what each map puts and empties beside today's: by the sheet's score 738 false, by half's 738, by nm1a's 737; right 5,033 to 5,043. So half made about 10 more false, not 57, and the sheet none; 6.108's sign that today is a lucky draw falls. What stands: 1,876 fused cells, a third of the open decks and 9% of the thin things (lost alone, wins not counted) moved with the grid.
- HARD. The map's rules were chosen on today's grid. So today may still be a lucky draw (SPECULATION now, with no number behind it), and "worse than today" may only mean "an ordinary draw".
- HARD (yards a, b, c). Giving the map PERFECT ground hardly changes solids or decks. What the truer ground does change is the 3D file's dots, and there it is held back because each walk is set on the others by ONE number (surfaces.py terrain_of).

#### (2) TWO QUESTIONS, IN ORDER
A. Is today's map a lucky draw, and how wide is chance on each number we judge by?
B. Do the dots stand nearer the twin's ground when each walk's slow difference from the other walks is taken off?

#### (3) A: THE DRAWS
The metre grid (in each walk's own frame) is moved by a part of a metre, the same for every walk: eight shifts, in eighths of a metre, x and z: 0 (0,0) today; 1 (1,3); 2 (2,6); 3 (3,1); 4 (4,4); 5 (5,7); 6 (6,2); 7 (7,5). They are the steps (k, 3k) of eight, a closed ring: moving all by any one of them gives the same eight back. So if today is no special draw its rank among the eight is any of 1 to 8 alike, exactly, whatever the spread. All else is today's; only the grid moves.
The word: `ground-under=at13` and so on, two figures 0 to 7. at00 is today's map to the byte.

#### (4) A: THE FORMULA (fixed for this and every later rule)
m the mean of the eight, s their spread (divide by 7). C = 2.01 x s: one more map against the mean of eight goes past it 1 time in 20 by chance (t 1.895 x root of 1 + 1/8). Drawn 200,000 times: 5.0% false alarms where the spread is bell-shaped, 5.5% with heavy tails, 6.9% where a number jumps between two values. s itself is known only to between 0.66 and 2.04 of itself. With fewer draws 2.01 is wrong: 6 draws 2.18, 4 draws 2.63.
THE ONE NUMBER FOR "LUCKY": the fused model's false share, all but roofs, false / (right + false), of `score ... now=no` (half 12.88%, the sheet 12.77%, today about 12.8%, read back and not yet scored).
  LUCKY, a leaning     today is the best of the eight (1 in 8 by chance alone; 1 in 4 if half is the worse, as it seems by a tenth of a point)
  ORDINARY             today is 2nd to 7th (or level with another)
  UNLUCKY, a leaning   today is the worst
VOID if any of the eight is wanting or its making does not say its own shift. A draw is not replaced by another shift. TWO KNOWN ANSWERS ARE ASKED FIRST: today made again (nk0) must score what nm1v does in sgk0 (13), and shift 4 (nk4) 5,058 and 748, as `half` did, for they are the same map files. If either does not, something besides the grid moved, and A is VOID until it is known what. "Proved lucky" cannot be had from eight; it takes twenty, 12 maps and about 3 h 20 min more. Not asked for: nothing we would do changes with it.
Printed for each draw with m, s, C and today's rank, no word: fused right, false, false share; false solid and true wall at the walls; open deck true and false; solid; lawn light off by 3 or more, June and April; ground and wall dots at 50 / 80 / 95; the middle a square foot; tiles; believed squares; thin things and bold squares. LOST AND WON BOTH WAYS for thin things and bold squares, all 28 pairs: until now `beside` counted only what the FIRST map had, so any second map could only lose.

#### (5) HOW LATER RULES USE IT
a. A new map is held against m, the mean of the draws, not against today's; today's number is printed beside it.
b. GAIN: better than m by more than C AND by the rule's own written least gain.
c. HARM, with a written allowance H, asked in this order: HOLDS if (new - m) + C <= H. FAILS if (new - m) > H, or (new - m) - C > 0. Else NOT TOLD. Where C alone is over H the bench cannot tell that harm: said BEFORE the run, or made in pairs.
d. A change that keeps the metre grid can be made in PAIRS at shifts 0, 2, 4, 6: d = new less old at the same shift; a gain if mean(d) is past 2.35 x s(d) / 2 (four pairs, 1 in 20). Four maps, not one, and far finer where d is steady. For when C is over the least gain asked. A change that keeps the very same dots and only writes them elsewhere (B below) is such a pair by itself: it is held to today's map of the same run, not to m, C is the least its gain must pass, and its allowances (B3, B4, B5) are asked as they stand, with no C put on them.
e. A past verdict is NOT reopened by hand. A row of docs/SMALL-GAINS.md put away for a loss under C gets the words "within chance (6.109)" and may be asked again under rules of its own.
f. THE LIMIT, beside every C: this is the chance of the METRE GRID only. On yards, moving the FOOT squares moved the map about six times as much. So C is a floor: the right null for a change of heights; for a change that moves which foot square a thing falls on it is too small, and beating it proves nothing. A shift of the foot squares is not offered: every layer, the lidar's and the twin's lie on that grid.
g. The numbers are this lot's, these seven walks' and these words'. Elsewhere: not known.
NOT TO BE DONE: a map by majority over the shifts. On the yards nine maps only steadied; they came no nearer the truth, and it costs the making that many times over (2 h for eight, of the 330 min that hold the whole hourly update).

#### (6) B: THE CHANGE, `own-heights`
WHERE. At the writing of the 3D file ONLY (surfaces.py write_cloud, just before `pos = np.stack`), after every step that keeps or drops a dot; and ARCore's outlines in the same file.
WHAT. A dot is written today at (its height over its metre's floor) + (one pooled floor). The floor taken off is its own walk's metre step, the one put back a pool of steps. Instead:
  1. its own true height h + gy (what the walk measured; the metre grid cancels out);
  2. less one number for its walk (the walks set on one another as today, most shared squares first, 30 shared at least);
  3. less its walk's SLOW difference from the middle of the walks: on 1 ft squares, the middle of its ground dots less the middle over the walks, only where two or more stand (a part of a walk that nothing tied to the others counts as a walk of its own here); smoothed over 4 ft (gaussian), four rounds; a square far off that smooth field weighs little (1 / (1 + (d / 0.15 m)^2)^2);
  4. all dots by one number, so that the ground's middle height is today's.
A part of a walk that nothing tied to the others is set by itself, as now. No lidar in it; the twin is not in it; no dot is dropped.
`own-heights=one`: steps 1, 2, 4 alone, the simpler rival. `own-heights=against`: step 3 put on, not taken off, the null.
IS IT A SECOND HOME FOR THE GROUND? Read here as no: terrain_of already pools for this view alone, and this stands in its place in the one file; it hands no ground to the shade map, the water map, the fused model or the phone. The core session's reading, and its own to change: then B stops.
WHAT IT DID ON THE YARDS (the design's trial copy; ground dots off the truth, in, 50 / 80 / 95):
| | today | own-heights | =one | =against | 6.108's sheet map |
|---|---|---|---|---|---|
| yard a | 3.4 / 6.0 / 9.0 | 2.1 / 4.0 / 6.2 | 3.1 / 6.2 / 9.6 | 4.8 / 9.8 / 16.9 | 3.0 / 5.2 / 7.3 |
| yard b | 3.6 / 6.5 / 9.6 | 2.1 / 4.1 / 6.5 | not run | not run | 3.2 / 5.7 / 8.2 |
| yard c | 3.7 / 6.8 / 10.1 | 2.1 / 4.1 / 6.5 | 3.3 / 6.5 / 10.4 | 5.2 / 10.6 / 17.3 | 3.2 / 5.7 / 8.3 |
Step 3 is the whole gain in the dots. Beside a step in the land (within 2 to 3 ft) the middle a square foot at 95 was 0.1 to 0.6 in worse where every walk covers the whole yard, 5 in better where they only overlap in strips.
The odds as guessed before the run (GUESS): the ground gains past chance 85 in 100; passes B1 as written about 55.

#### (7) THE JUDGE FOR B
The clean twin, as in tune_dots.py: ground dots off the twin's, the middle of each 12 ft tile taken out. New prints: (i) THE MIDDLE A SQUARE FOOT, each twin square foot with 5 ground dots or more, 50 / 80 / 95; (ii) lost and won both ways; (iii) TILES, how far each tile's own middle lies from the lot's, 50 / 80, the part the first number takes away; (iv) THICK, 10th to 90th of a square foot's dots, in the middle. Both files hold the same dots, so each is also told by 400 drawings of whole tiles, the same tiles for both.

#### (8) B: THE PASS RULES (today = the plain map of the same run; C from (4) for the same number)
| rule | what holds |
|---|---|
| B0 SAME | every file and field but the dots' and outlines' heights in the 3D file is the same to the byte. Else VOID |
| B1 GROUND | every ground dot at 80 is 0.90 of today's or less (6.108's own number, not softened), the gain over C, 95 in 100 of the 400 drawings on the same side; at 50 and at 95 no farther than today + 0.1 in; and at the most 1 in 100 fewer dots in the twin's reach than today (it is asked only of a dot within a metre of its ground: a map must not come nearer by pushing its worst dots out) |
| B2 SHAPE | the middle a square foot at 80 is 0.85 of today's or less, over C, 95 in 100 drawings. Asked of 3,000 squares: under that NOT TOLD, the 3,000 is not lowered, and B does not go on |
| B3 LEVEL | tiles at 80 no farther than today + 0.3 in |
| B4 WALLS | walls at 80 no farther than today + 0.3 in |
| B5 THIN | of the twin's thin things with a bold dot within 6 in in either file, lost less won is 3 in 100 of today's or less. Under 300: NOT TOLD |
| B6 NULL | =against must be FARTHER at 80 than today by more than C, and in 95 of 100 drawings. If not, the judge cannot see this change: B is VOID, not failed |
| B7 WHY | own-heights must beat =one at 80 by more than C, and in 95 of 100 drawings. If not, the simpler arm is the one judged on, by B1 to B5 as they stand |
GOES ON = B0 to B6 all HOLD. NOT TOLD in B5 alone: a trial file, not live.

#### (9) FRESH AND SPENT
Spent: the yards; the seven walks against the open part of the twin. nm1v, nm3h, nm3g and 6.105's "heights alone" (3.5 / 6.6 / 10.4 to 2.9 / 5.8 / 9.6) were read before this was written, and C on the dots is known from one pair to be about 0.01 to 0.1 in. So B1 is held on known ground; the numbers never seen there are B2 and B3. Less spent: the six new draws. Fresh: the lock box, opened ONCE and last, on the frozen file, only if B goes on (there: ground at 80 nearer than today, no size asked); and the next new walk, held alone against the rest. The first lot has no twin: B0, and the walks' ground dots against one another at 80, no farther; step 3 makes that partly true by itself, so it can only show harm.

#### (10) WHAT EACH OUTCOME LEADS TO
- A ORDINARY or UNLUCKY: a truer way that is level with m is no loss. 6.108's sheet gets its numbers again beside m and C, printed only: its rules were 6.108's.
- A LUCKY: the same, and the note that a new lot's map should be expected at m. Today's grid is NOT kept because it is lucky.
- C over 1.2 points of the false share (not likely now: the one pair lies about 0.1 apart, not 0.8; one pair says little): written at the top of this file: no single map can prove a gain under that; pairs, (5) d.
- B goes on: a trial file of the 3D view and ONE look by the owner beside today's; live by one word in the default, one word back. Then the lock box.
- B1 fails but gains past C: a row in docs/SMALL-GAINS.md with the two numbers. Not past C: closed, nothing.
- B's gain does not touch the fused map, and is not to be told as if it did.
- Next for the fused map, each its own section: pieces under 16 sq ft the walks alone hold; a deck floor told at one height for its whole run; the box round the ground that cuts lidar shapes.

#### (11) WHAT THE BUILDING FOUND (where the design was wrong against the code, and how it was mended)
1. at44 CANNOT BE `half` TO THE BYTE while at00 is today: 6.108's three words also lift each dot by its own ground's lean (own_ground.lift), today does not. A draw is today's rule with only its grid moved, so it has NO lift. at44 is `half` in every file but the 3D file's heights and what is chosen by them (its thinning reads heights). So nm3h is no clean draw for the dots: shift 4 is made again.
2. B0 CANNOT BE HELD TO nm1v by the bench: it sets a run's maps beside the FIRST map of that run. So today's map is made again first in the same run, at the same commit (nk0). Eleven maps, not nine.
3. `shapes why=split` takes one map a run, and tune-measure.sh is not to be changed now: seven short runs, not one.
4. C is made in the dots run itself: the 3D file of a draw now carries which one it is (`under` in its header, never for at00), so the judge says B's words only where all eight stand there once each, today's first, and never by a map's name.
5. OPEN DECK BOTH WAYS is had for the seven pairs with today (each making's own last line), not for all 28: the dots have no decks in them.
6. AN OUTLINE OF ARCORE'S keeps only its height over the metre floor. Its corners' own heights are kept beside it, and only written with the word on, so an outline goes with its walk's dots.
7. `asked-apply` moves dots before the writing; with it, or where no ground was told, own-heights is NOT DONE, and the log says so and the file is as without the word. If it fails in any other way the same: it never stops a making.
8. A WIDE PATCH IS BENT. A patch one walk has 18 in wrong is left alone when 6 ft wide (17 in of it stay). 14 ft wide it is drawn to the others, to 6 in, and 25 ft wide to 2; within 3 ft of its rim that walk's dots then stand 3 to 4 in off. It spoils no other walk's dots at any size. The design said such a patch is "left alone" without its size.
9. (The second reader, before any run.) C has no part in the change itself ((15), second line) and may be 0.01 in, so B6 and B7 by C alone would have held on next to nothing: they are asked by the drawings of tiles too, as B1 is. And a dot over a metre off the twin's ground is not judged at all, so B1 could have gained by dots pushed out of reach: at most 1 in 100. Both only make it harder.
10. WHO IS ASKED OF A WALL CHANGES WITH THE HEIGHTS, though no dot moves east or north: a wall dot is held to the part of the wall at its own height. On made-up dots strewn at random round one wall (2,500 of them) B4 failed by that alone. So a print beside it, no word: walls at 80 by the dots asked in both.
11. TODAY'S SCORE WAS ANOTHER MAP'S ((1), the second line). Found by the second reader in s7c.log and sg1.log. So nm1v is scored by itself before the long making: sgk0.
12. The lines 6.108 prints under a map made with a draw (M0, M4, M5 and their words) are 6.108's. For a draw they are numbers to be read, not verdicts.

#### (12) WHAT IS BUILT, AND HOW IT IS TURNED ON
- own_ground.py: `ground-under=at<x><z>`. own_heights.py (new): `own-heights`, `own-heights=one`, `own-heights=against`; B0. A word not known stops the making. Way back in TUNE_OLD: groundunder, ownheights.
- own_heights_judge.py (new): the formula; the prints and B1 to B4, B6, B7, called by tune_dots.py; B5 by `dots hang=yes`; and THE TABLE of (4), read out of the bench's own logs: `python -I scan/tools/own_heights_judge.py table <log> ...`, given the logs of THIS section's runs only (one of 6.108 with a making in it brings a second map with no shift, and all is VOID). A number that is not in the logs is said to be wanting, never filled in; other maps in the logs stand beside m as "within chance" or past it, with no word.
- own_heights_yard.py (new): the made-up yard. solids_beside.py: B0 as the last line under a map. tune-make.sh: its words, in the notes at the top; no line of it that runs is changed.
- tune-measure.sh and scan-tune.yml are NOT changed and no word needs them, but for one: THE LOCK BOX of the dots (`lockbox=yes`) must be let through by tune-measure.sh. It waits.

#### (13) THE RUNS (scan-tune.yml, the free runner; second lot). W = `mend=yes,far=25:1:never,sky=2:15:30,study=default+asked-share+tops`
| run | task | words | time |
|---|---|---|---|
| dkk0 | dots | `made=nm1v+nm3h+nm3g clean=c2 tie=tlm` | 2 min. If a map has under 3,000 squares, B2 is NOT TOLD, said before the next |
| sgk0 | score | `clean=c2 tie=tlm placed=p3 made=nm1v+nm3h against=nm1v now=no` | 5 min. Today's own right and false, never scored before; half again must give 5,058 and 748 |
| mkk1 | make | `graph=lm1`, 11 maps: `nk0:W nk1:W+ground-under=at13 nk2:W+ground-under=at26 nk3:W+ground-under=at31 nk4:W+ground-under=at44 nk5:W+ground-under=at57 nk6:W+ground-under=at62 nk7:W+ground-under=at75 nk8:W+own-heights nk9:W+own-heights=against nka:W+own-heights=one` | 11 x 16.6 = 183 min and the set-up, of 340 |
| dkk1 | dots | `made=nk0+nk1+nk2+nk3+nk4+nk5+nk6+nk7+nk8+nk9+nka clean=c2 tie=tlm` | 3 min (45 s for the judge on made-up files of the lot's size) |
| dkk2 | dots | the same and `hang=yes` | 6 min (GUESS) |
| spk1 to spk7 | shapes | `why=split made=nk1 beside=nk0 graph=lm1 clean=c2 tie=tlm evidence=s7a looks=no`, then nk2 to nk7 | 3 min each |
| sgk1 | score | `clean=c2 tie=tlm placed=p3 made=nk1+nk2+nk3+nk4+nk5+nk6+nk7+nk0 against=nk0 now=no` | 16 min |
Walks 1798666624082,1798409126535,1796846156385,1796674435810,1796506957481,1796332044737,1796247961444, pack 1798666624082; for the scores no walks and pack 1796674435810. ONE AT A TIME: a task keeps one run waiting and drops the one before it, so spk2 is started when spk1 is done, and dkk2 after dkk1. READING ORDER: mkk1's lines for B0 and the shifts; sgk1 for the two known answers of (4); then A's table from all the logs, printed and written here; only then B's words. Only if B goes on: the first lot, today and own-heights (graph=ly5, pack 1796420902873, no far=), about 35 min (GUESS); the lock box, once. About 4 h of free machine, $0. If the making dies, only the wanting names are made again, at the SAME commit, with nk0 first.

#### (14) COST PER NEW WALK
own-heights: 2.4 s on made-up walks of the lot's own size (7 walks, 3,554,346 dots, 1.1 million of them ground), some MB; $0; plain arithmetic the phone could do. Beside the 10 cents: nothing. The chance: nothing in the live update; made again only for a new lot or a changed rule. The hourly update's limit is 330 min (scan-after-walk.yml 61), the longest lately 65.

#### (15) THE DESIGN ATTACKED, AND WHAT IS NOT SETTLED
- Half was seen before, a little worse than today, so today's chance of coming out best is 1 in 4, not 1 in 8: the word is a leaning, both are printed, and nothing turns on it.
- C is a floor and will be used as if it were all: (5) f stands beside every C.
- B gains past a chance it has no part in, for h + gy has no metre in it. What can fool B1 is a few tiles or one walk: hence the drawings by tiles, and a print with each walk left out in turn.
- THE STRONGEST: step 3 bends the walks to one another; SMALL-GAINS G1 did that and came no nearer the twin. G1 moved each point; this may only move a whole walk's ground slowly, up and down. If the walks share an error step 3 keeps it. Not settled by argument: it is what the dots run is for, and B7 asks whether step 3 is what gains.
- A walk whose ground truly differs (snow, deep leaves) is bent onto the rest, in the view alone. Said, not settled.
- The dots of walls and shrubs move by a field told from the ground; far from any ground dot the nearest square's value is carried, as today's pool does. The log line says how far such dots move.
- `over`, the page's "over the ground", does not move, and is wanted so: the same dots are shown. The page's flat squares and roof bars stand on the map's own ground, off the dots by up to the move.
- The task asked for the truer ground to reach the MAP. It reaches the view. On the yards perfect ground gave the fused model nothing, so no change of the ground alone can be promised to help it.

#### (16) WHAT WAS CHECKED (2026-12-31, made-up yards and old logs alone; no run on a lot)
- OFF, with a lidar and without, with the bench's words and with no study word given, on Python 3.11 and 3.12: surfaces.py beside the commit's own (5b230733), every file and the whole log the same to the byte. Turned back by TUNE_OLD: the same.
- at00: today's map to the byte in every file but the keys in square-tops.npz that name the word. at44 beside `half`: the maps' files the same to the byte, the 3D file not ((11) 1).
- own-heights, =one and =against: B0 HOLDS on the yards, 5 of 5 files; dots, their number, order, east and north, colour, kind, use and the rest the same; =against moves by the same size as own-heights, the other way; one walk alone, a walk with no dot, one with no ground, a part nothing tied, no height written: each does what (6) says. A map set beside the wrong one is told VOID.
- THE BUILT CODE GIVES THE DESIGN'S OWN TABLE AGAIN on the two of its three yards that were made anew: a in all four columns, c today and own-heights.
- A REHEARSAL of tasks dots and dots hang=yes, whole, on eleven real files of yard a (eight draws and the three arms) and a made-up twin whose places are two numbers a row, as the clean twin's are: 14 s for both. Ground dots at 80 in the eight 5.9 to 6.4 in, C 0.32; own-heights 6.1 to 4.2, the null 9.6, the rival 6.2; B1, B3, B4, B6, B7 HOLD, B2 NOT TOLD for want of squares. Its thin things were put where today's own dots stood, so its B5 says nothing but that the line is printed.
- Each word on both sides of its number; by chance alone a map passes C 5.1 times in 100, four pairs 4.9 (40,000 drawings each).
- The table's reader on the logs of 6.108: it takes from them the numbers 6.108 (14) has (5,058 and 748; 285 and 123; 106 and 8), and says VOID, for no making there says a shift.
- THE SECOND READER'S: off, against a fresh copy of the commit's own files, by a comparison of its own on another yard (level, with ARCore outlines): with the bench's words, with none, with ground-why, and with two walks and a rule turned back, every file and the log the same to the byte; ground-under=sheet and =half the same but for the 3D file's header, which now names the word.
- Eleven 3D files of the lot's own size (3,554,346 dots each, made up) through task dots' judge: 45 s, 3.5 GB of the runner's 16; no line over 553 letters.
- The table on the REAL lines of 6.108's logs, renamed as the eight would be and with the time of day before each: every number of (4) found, for the draws and for a map beside them.
- `npm test`; the self-tests of own_ground, own_ground_judge, own_heights, own_heights_judge, solids_beside, tune_dots and walls_split on 3.11 and 3.12.

#### (17) NOT PROVED
- Nothing of a lot. Whether the dots gain there is dkk1's to say, whether today's map is lucky mkk1's and sgk1's.
- That 3,000 of the twin's squares have five ground dots in every map: dkk0 says it before the making.
- The time of eleven makings in one run, and of dots hang=yes on eleven maps (GUESS).
- That a 12 ft tile is wide enough a piece to draw by: a walk's wander may be longer, so the drawings, like C, are the least of the chance and not all of it.
- B5 on a lot. By 6.108's older count, lost alone, the null lost 9% of the thin things there; lost less won has never been counted, and dkk2 is the first to.
- The rule for the lock box: its word cannot pass yet ((12)).
