# The yard walk: a review of the approach (core session, 2026-11-20)

The owner: "do a high level thinking/research exploration to see if there's any course corrections and
refinements that we should consider. Just a really thorough examination of how we can do this better."

Three kinds of statement, kept apart: MEASURED HERE (docs/SCAN-PLAN.md 30-34), FROM SOURCES (web research of
2026-11-20, four threads; a source's own claim is not our measurement), and JUDGEMENT (the core session's, untested).

## 0. The goal, and where the work stands against it (kept current; last 2026-12-02, the rows on trees, fences, and the trace and slope; the others 2026-11-22; the row on roof edges 2026-12-28; what moved since is under the table)

The goal is the owner's, word for word in CLAUDE.md ("THE GOAL OF THE YARD AR TOOL"). Each line of it, and what is
actually so (MEASURED unless marked; section numbers are docs/SCAN-PLAN.md's):

| The goal | Where it stands |
|---|---|
| First walk: a baseline fix to the lidar | Two or three roof corners place a walk. The phone reads their distances about 5% short of the map at the owner's lot and 2% elsewhere (50); with three corners the fit may scale, with two it cannot. Which side is off is not settled. |
| First walk: a shape mesh for later walks | Not a mesh yet. What is kept: the walk's standing and ground points as the map's reference (walkref.js), and for the viewer a joined cloud of 11 in cells with a kind each (dense_prep.py). A walk comes back to itself within 6-20 in across 12 minutes once its first 1.5-2 minutes are left out (48). |
| Walk 2 on: fixed by the reference's shapes | WORKS ON WALKS ALREADY MADE (54, 2026-11-22): the walk stretched by the phone's own scale kept with the reference (6.7% at the owner's lot), a clear lead over the next best place, two matches in a row alike, nothing before 200 ft walked. Two earlier walks at the owner's lot were fixed from about 250-300 ft walked with their roof corners 0.5-2.5 ft out; a short third walk's wrong match was not used; 0 of 20 fixes used were wrong. One yard, one phone. A reference takes a walk in only by corners that vouch for it (53). FIRST LIVE WALK (59, 2026-11-22, in rain): the walk itself slid 6-7 ft over 1,000 ft and never put itself right, so everything drawn shifted; whether the reference's fit added to that is not yet read. |
| Place sprinkler heads, gutters | First part built 2026-11-22 (55), not yet seen on a phone: a dropped pin can be given a kind; kept with the map as sightings, each graded by what vouched for the walk's place; drawn on later walks; shared with the map's record for the water map (58). USED ON A WALK (59): pins with kinds were placed and kept, but the same gutter pinned at the walk's start and end landed 6-7 ft apart (the walk's drift) and was kept as two things. Since then: a thing placed far from the corners in a walk that has not closed is graded unsure, and the start page lists the things with Take away / Put back. No moving, no joining two into one. |
| Fences, trees placed by themselves | Kinds are voted onto points: grass, built, paved, tree against plant by height (36, 44). Fences get almost no points (59 of 350,000 on the big walk). FENCES, A TRIAL (2026-12-02, SCAN-PLAN 158; the first walk of a lot that has them): the yard labeller, never shown a fence, finds none; a trial layer finds them by shape (thin lines of built cells 2.5 ft tall or more, nothing taller beside, off every built square) and grades them by a second labeller's "fence": about 155 ft by shape on that lot, 104 of it also named. NOT JUDGED BY ANYONE; the start page draws it for the owner's look, and the owner's fence corrections on that walk are the lessons the labeller needs. Trunks (56): found in the walk's own points and kept as slices that hold the trunk's width and lean; SCORED AGAINST THE OWNER'S OWN 11 TRUNKS on the big walk (2026-11-23): 9 found, 2 missed (too few points there), 4 of its 13 at no trunk the owner marked (not yet known whether false). One yard, one walk, and tuned on that walk. The four at none were three shrubs and a tree drawn twice (the owner). THE COURSE SINCE (the owner, 2026-11-23): plants taken at face value, not judged: anything voted tree or plant over 3 ft, on a 1 ft grid with how low and high it was seen, noise dropped (plants.py; 32 shapes, 935 sq ft, a 0.03 MB file on the big walk; 9 of the owner's 11 trunks stand in one); drawn in the 3D view. After the owner's three looks (walls and porch cleared by a vote per cubic foot; too-tall columns gone; looser up high for bare crowns, a crown kept only where broad): 34 shapes, 1,936 sq ft, 10 of the owner's 11 trunks in one. PUT ON THE MAP by the walk's three corners and kept in the scan tool's part of the map's record (`plants`, docs/MAPS.md), drawn green on the start page's map; no tool reads it yet. Bare branches get nearly no depth at all: the phone's depth does not see them. THE TOGETHER FILE'S TREES (2026-12-02, SCAN-PLAN 149-153): no tree is placed along a picture's line, neither into free air (the owner: "quite a lot of misses") nor on the lidar's crowns ("I'm not liking the reliance on the lidar"); the tree points are the phone's own depth within 13 ft, and, on trial for the owner's look, past 13 ft where 4 pictures or more put a tree in the same 2 ft block (blue in the trees-only view). The yard labeller names no cell fence on the nine walks (152). EVERGREENS AND ONE WALK (156, 2026-12-02): an evergreen is its own kind in the 3D file by the yard labeller's name (17,481 of 265,706 tree points; not yet looked at). ONE WALK ALONE under the same rules gets canopy as right as nine walks by NAIP (60-64% on, 91-93% near, against 58% / 87%) but a quarter of the area: coverage is what more walks add, not correctness. |
| Lawn trace refined, missing buildings, slope | THE GROUND AS A MAP, NOT YET A CHANGED TRACE (2026-12-02; SCAN-PLAN 152-156; one lot, nine walks). Every walk pooled into one byte a square foot: grass, paved, porous, solid, a deck's boards, a pool, a roof over open air, the gaps guessed and marked as guessed. Beside it the finer kinds by the yard labeller's own names (pavers / concrete / blacktop, gravel / mulch / bare ground) and evergreen against tree or shrub; low plants under 2 ft counted as the ground they stand on. The start page draws it under the traced lawn; THE TRACE ITSELF IS NOT MOVED by it. Buildings: the solid and open squares with their tops, and where the lidar's built thing is not there, go to the fused model (docs/MAPS.md plants.structures); a hot tub by name is built solid. The owner, 2026-12-02: "The hot tub is excellent. The deck and house are excellent in that area too." One walk alone gets the same kinds where it looked, over less area (156). The ground's cover is offered to the other maps (plants.cover, 2026-12-02); no tool reads it yet. Slope: the ground's height is kept for each square stood on; it comes out in levels about 5 in apart, a 6 ft hill read 4.5-5 ft to the owner's eye (not measured), and it is not scored against anything; since 2026-12-02 it is kept a square at a time beside the map's squares and in the cover (`ground`), and its fixing onto the lidar's ground and its fusing have ONE HOME, public/lib/walk-ground.js (the owner: "standardize the ground fixing... cohesive"). MEASURED THE SAME NIGHT AND NOT GOOD ENOUGH (SCAN-PLAN 159): the walks lie a foot from each other and the lidar, most of it each walk's drift; with the drift out they are 4 in apart at 80% and DO NOT AGREE on where the lidar is wrong (two halves of eight walks: +0.08 to +0.13). So the fix is switched off (`believed: false`) and every map still stands on the lidar's ground. Next to try: the ground from the walker's own path (the track's rise and fall), which has no depth error in it. SINCE (2026-12-03/04, SCAN-PLAN 163-172): a small plane fitted to each picture's own ground is flat to 0.6 in and tilted by about 10% either way, picture by picture; many pictures of one square average that out (one walk's halves 2.4 in apart at one look, 0.9 at eight), nearer looks are better look for look, and weighing or correcting the far ones does not help. So the app (1.31, bridge 13) now sends the ground near the feet with each new depth picture, about every 0.4 s; not yet read, no walk with it yet. |
| (the owner, 2026-12-28: "roof edges are the weakest part of aerial lidar and a strong part of the AR") Roof edges from the walks | LIVE ON BOTH LOTS SINCE 2026-12-28 (docs/TWIN-TUNING.md 6.84 to 6.87): lines from the phone's own depth, carried on by where the photos' building names end. Second lot 25 lines, 144 ft measured, 222 carried on, 17 bridged; first lot 24 lines, 153, 207 and 5. Drawn beside the lidar's edge and never over it; grey where the walk's place is not sure (10 and 60 ft); no built square, shade map or water map reads them yet. About a minute of the free runner a new walk. NOT PROVED: no tape or gutter has checked them; on the first lot 42 ft of lines disagree with one another. THE EDGES IT MISSES (6.88): of 186 ft of wall well looked at and with no edge, letting one walk speak alone gives 10; nothing of that went on. Those places are of another kind, and why is not known: their photos are to be looked at first, if the owner allows it. |
| Each walk adds to the reference; overwrites only when surely better | The merge exists (refkeep.js mergeRef, updateRef). Two refusals so far, each learnt from a walk that got in wrongly: corners that do not vouch (53), and a walk that did not come back to itself (59: a plain pin on the first corner at the walk's end is the reading; over 1 m out, not kept). "Surely better" for a walk that passes both is not yet a measured rule. |
| (added 2026-11-22) THE FUSED MODEL (the owner, 2026-11-23: "built from both parts, but is seperate from either... an entirely new 3D environment, so the original data is not modified... our best possible representation of reality"; the shade and water maps work off it; the core session is in charge of it) | BEGUN 2026-11-23. The walk's side: its plants as it saw them, and where it saw open air, gridded on the map, in the map's record (56). The fusing: the features session's first (public/shade/fuse.js: the walk says where, the lidar says how dense; saved as `file=fused` beside the lidar model, which is not written), live on the shade map since 2026-11-23; RUN on a real walk 2026-11-24 (the owner's lot: 700 cells refined, 2,379 added, 395 trimmed, 8 trees moved; SCAN-PLAN 61), not yet LOOKED at: the owner opened another record of the same lot and saw none, so a walk now follows the place (the plants lent to the account's other maps of the lot, read from the walk's own point: SCAN-PLAN 61; on the map the owner opened the lent walk lands exactly, 0.0 m). Not yet: the water map reading it, buildings and ground from a walk, more than one walk joined, the division of the work with the features session agreed. |
| (added 2026-11-22) As much processing and storage on the phone as possible | A first measure (56, 2026-11-23): the plants drawn from the phone's own labels alone are 67% the same square feet as from the kinds voted on a server from the pictures. Otherwise not started, and today's flow is the opposite: a big walk uploads about 240 MB (900 photos and their depth) and is worked on a free CI runner (classes 2.5 s a photo). What makes it possible: the shape model is tens of kilobytes and can be built on the phone as it walks; the phone already names what it sees (ARCore's own labels), which is what the server's picture model is used for. |

MOVED SINCE THOSE DATES (2026-12-31; docs/TWIN-TUNING.md by section; "live" is live on both lots unless said):
  - WALKS FIXED BY EARLIER ONES: every walk is laid with the others by its photos' matches, live (docs/TWIN-TUNING.md, its head says where); each stretch may then be moved by the shape near it, live (6.93, 6.94); while walking, the
    phone's place comes from its last 90 m where that fits at least as well, live (6.96). A walk with no usable corner found by its photos is right wherever it answers and answers too seldom: bench (6.81).
  - THE GROUND: the walks' own is believed square by square where separate passes agree (3,113 of 8,115 squares on the second lot, 1,036 of 4,747 on the first, 2026-12-28). Told as it slopes and not a
    metre at a time it lies 7.9 in off the video's at 95 of 100 squares in place of 12.8 (6.108): off, before the owner's eyes in the first bundle (docs/SCAN-PLAN.md 220).
  - FAR TREES: open sky in the photos sifts them, live (6.32, 6.35). TRUNKS: no rule yet (6.98).
  - LOTS WITH OLD OR NO LIDAR: made and judged on the bench only (6.72, 6.74, 6.75).
  - WHO JUDGES: since 2026-12-31 the owner's answers on their own photos stand over the bench where two maps part about what a thing is (docs/SCAN-PLAN.md 220).

JUDGEMENT, the order that follows from it: (1) one walk agreeing with itself, start cut and all, as a kept SHAPE
(the first row's mesh), because every later row stands on it; (2) a reference judged before it is trusted, then
walk 2 fixed by it and scored by its own corners; (3) the things a person places (sprinkler heads, gutters), which
need only (2); (4) trunks and fences from the classes; (5) trace, buildings, slope. Bare branches wait on a depth
the phone does not give (a depth model on the photos is the one lead).

## 1. Where the present approach strains

MEASURED HERE
  - A photo's raw depth has a distance under a fifth of its cells; 13% of a walk's shapes can be placed in 3D.
  - 45% of the points the owner's names reach take two different names from different photos.
  - The ground lies in levels about 5 in apart; two visits to one spot differ by 5-6 in; one visit is 4 in thick.
  - The phone's own labels agree with the owner's names where the classes are big: grass -> terrain 97%, tree 98%,
    building -> building/structure 95%. 73% of the points the owner erased by hand the phone had called sky.

FROM SOURCES
  - ARCore depth is stereo from the phone's own motion, "most accurate" from 0.5 to 5 m; plain surfaces "usually"
    get confidence zero, so a fifth of a lawn photo having depth is expected, not a fault. One independent test
    (indoors, one phone) found 23-30 cm mean error, falling as the confidence cut rose to about 0.6. Ours is 0.2.
    developers.google.com/ar/develop/depth ; developers.google.com/ar/develop/java/depth/raw-depth ; arXiv 2204.01693
  - Raw depth is not new on every frame: an unchanged timestamp is old depth put under a new pose.
  - ARCore's tracking: 0.07 m off after a 514 m outdoor loop, 3.98 m after 114 m of stairs (arXiv 2207.06780);
    height is its weak axis; it jumps when it recognises a place, rightly or wrongly (arXiv 1807.09828). 5-6 in over
    a walk is ordinary.
  - Geospatial depth draws Street View's building and terrain meshes INTO the depth pictures, raw included.
  - Under dense low plants neither photos nor lidar find the ground: they find the top of the grass (EGU2020-20468).
    Inch-level ground from photos is reported only on small plots with fixed reference marks. The airborne lidar
    is itself good to about 10 cm in height.
  - The standard shade model (SOLWEIG/UMEP) and every drainage method read a 2.5D model: a ground height grid, a
    grid of what stands on it and how high, a canopy top and bottom. None reads a free 3D cloud.
  - Robot mowers ask one question a frame, grass or not, and keep a flat map. Nobody found builds a named 3D yard.
  - No product was found that measures a yard from an Android phone without a lidar sensor, with a tested accuracy.

## 2. Course corrections, most worth doing first

A. NAME PIXELS, NOT SHAPES; VOTE INTO THE MAP. (JUDGEMENT, on sources.) The hard part of the present pipeline is
   deciding that a shape in one photo is the same thing as a shape in another. The classes that matter are few and
   coarse, and they do not need that question answered: give every pixel of every photo a class, and let each
   point or map cell take the vote of every photo that saw it, weighing near and square-on views more. This is the
   long-standing way to label a noisy map (arXiv 1609.05130, 2303.07836). It replaces the cut into shapes, the
   matching, and the namer; every pixel votes, so sparse depth costs coverage in 3D but not names; two names on
   one point become a margin instead of a conflict. Voters: the phone's own labels (already recorded, free), a
   picture model with ground classes (COCO-Stuff, ADE20K or Mapillary labels folded to the owner's key; free on
   the CPU runner or 2-4 cents on a GPU), and for what those call "other" (machinery, bins) a model asked by name.
   THE OWNER'S 799 NAMED SHAPES ARE THE TEST: every candidate can be scored against them at no cost.

B. THE LIDAR IS THE FRAME; THE WALK ADDS TO IT. (JUDGEMENT, on sources.) The finished thing is a 2.5D map on the
   lidar: per cell, what the surface is, and what stands there and how high (with its underside for canopies).
   The walk supplies what the air cannot see. The 3D view stays as the owner's window on the evidence.

C. PUT EACH STRETCH OF A WALK ON THE LIDAR'S GROUND. (JUDGEMENT; the between-visits gap is MEASURED.) Fit a height
   offset (and tilt) for each 10-20 m of the track against the lidar ground under it, using only sure, near
   ground points, and split stretches where the pose jumps. Free. Then measure the levels again: if they close,
   drift was the cause. If the passes still disagree, correct the poses themselves from matched picture features
   across passes (ALIKED + LightGlue, bundle adjustment with the phone's poses as priors; CPU, free, 10-30 min by
   estimate).

D. TIGHTER DEPTH FOR GROUND, AND TWO CHECKS OF THE RECORDING. (FROM SOURCES; to be measured here.) Ground from
   near range and higher confidence; the new uncut raw grid lets a study choose the cut. Check that depth with an
   unchanged timestamp is never fused twice, and measure a walk with Geospatial depth off against one with it on.

E. DENSE DEPTH AFTERWARDS, FOR THINGS RATHER THAN GROUND. (FROM SOURCES; costs are the researcher's estimates.)
   The owner's projection idea exists as MapAnything (Sep 2025): it takes photos, known poses and sparse depth and
   returns dense metric depth consistent between views; one checkpoint is Apache-licensed. Estimated 3-8 GPU
   minutes a walk, 4-10 cents. Per-photo filling (Prompt Depth Anything, in transformers, Apache) is 1-3 cents but
   does not agree between views. Classical dense stereo is 40 cents to $1.20 and weakest on grass. None of these
   repairs drift; C comes first.

F. HOW TO WALK. (FROM SOURCES, thin.) Slowly; some sideways movement, since walking straight along the view gives
   stereo little to work with; fences, walls and trunks in frame; one closing loop. A second pass over the same
   ground hurts until C is in place.

## 3. What is probably out of reach (JUDGEMENT, on sources)

  - Humps and hollows of an inch or two across a whole yard from a walk: grass hides the ground and drift is as
    big as the thing sought. THIS CONTRADICTS A STATED AIM of the owner ("map legitimate low and high spots") and
    is theirs to decide; C will show how thin the ground can be made first. Slope and flow can come from the
    lidar; single low spots from the owner marking them, or a deliberate close, slow look at that spot.
  - Thin things (wire fence, thin trunks) found and named by themselves.

## 4. What this means for work in hand

  - Re-cutting the photos with the big shapes kept: not worth paying for if A works. Held.
  - The naming page and the 3D view: kept; the names are now the test set, the erasing the test of each filter.
  - Paid GPU: nothing in A, C or D needs it. E is one or two trial runs, under $2 by estimate.
