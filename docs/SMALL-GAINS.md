# Small gains: what helped a little, and is waiting its turn

COUNT, 2027-01-01: 13 ready to be tried together, 73 waiting for 20 named events. (It was 224 rows in one list that morning.)

The owner, 2026-12-30: "I've noticed a lot of things that you mentioned made some type of gain, but you switched off or discarded completely because it didn't meet a certain bar. I'd suggest writing those things down specifically in their own section somewhere so you can pick them back up if needed... Small gains could be useful, never know, and maybe those small gains could cover edge cases that are yet undiscovered." And 2026-12-31: "the small gains list is growing too quickly".

So this is a QUEUE, NOT A SHELF:
1. A row comes in the same day a thing is put away, when it gained more than the map's own chance (TT 6.109) or was never tried on a real lot. It names its switch and the ONE thing it waits for. A gain within chance stays in its own section of the notes.
2. Its switch and code are kept when that costs nothing.
3. Five rows ready, or a new walk: they are made into one map together and SHOWN to the owner beside today's (docs/SCAN-PLAN.md 220). After that look each is live or leaves; none goes back to waiting.
4. When an event in the second table comes, its rows are read (docs/SMALL-GAINS-ROWS.md has each in full) before anything new is designed.
5. The first line says the count. When it has grown since the last time, the next work is a bundle, not a new idea.

Two more files: docs/SMALL-GAINS-ROWS.md, every row still here in full, and how to read one; docs/SMALL-GAINS-LAWN.md, the lawn detector's and the video twin's, which are not for these maps.

## 1. Ready to be tried together

| Row | What | Its word | What it did |
|---|---|---|---|
| G27 | The ground under a walk's own points told as it slopes, not a metre at a time | ground-under=sheet | ground 24.3 to 7.2 in off the twin at 80; every rule of step A held; its map losses are inside what a moved grid does, but for the lidar buildings (below) |
| G28 | Each photo's depth put back in the photo's own direction, by the moment it was taken; depth that fits no moment left out | mend=new (LAG, MENDED in lay-walks.sh) | ground dots 6.5 to 5.4 in at 80, walls 21.8 to 20.9 (told again 2027-01-02 by the mended judge, TT 6.126: 6.4 to 5.3 and 21.6 to 20.5), false 623 to 590; 50 right cells lost, all thin plant 15-30 ft up, and 4 squares of wall (TT 6.117 (11)). After the bundle below has the owner's yes |
| P15 | A walk never lined up laid on the ones that are (first lot; the second has nothing to add) | `new=join` (JOIN in walk_graph.py; S4 `new: join`) | spots two walks saw 16 to 5 in apart for two walks; by the depth, six of nine walks' grounds nearer the others', two farther; walls 39 to 36 in (TT 6.117 (14)). Shown as uj9 beside uj8 with G28 |
| W47 | False open decks let go of where the yard slopes | step-tilt | 32 sq ft of false deck let go, 2 of 19 told were boards |
| W43 | Two walks' ceilings must be of one height | ceil-agree | false solid 1.33 to 1.12 a foot; 51 right, 8 false emptied; 4 of 11 squares with something overhead lost: the owner's eyes |
| W44 | A ceiling the walks saw through goes | ceil-asked | with W43 63 right, 8 false, 1.07 a foot; alone nothing at the walls |
| W45 | A roof seen from below handed on as a roof, not a block to the ground | roof-open + ROOF_OVER_AIR 2 | 20 cells nearer, 0 farther; a layer more, no other file moves |
| T1 | Far plant only where no photo sees clear sky, by the photos' deeper reading | far=25:-1:never, plantfar=33 | false 761 to 708, right 4,745 to 4,747; missed by 6 cells in 2,117 |
| O4 | A small built thing keeps its name | built-on-map-plants | made-up only, never run on a lot; 3D view only; lidar gate row 8 |
| T7 | Far tree depth kept where the picture is green | tree-green | 9% more far tree cells; nobody could say if right; the owner asked for the pines and was shown it 2026-12-09, no answer noted; 3D view only |
| W1 | Roof edge by pooled depth | pooled=yes (undersides) | by itself: lines on photos, not a map word. 35 + 12 new ft, 0 of 108 ft of bare wall; 11 of 23 within a foot of the eye. BEFORE THE OWNER since 2027-01-01: five questions on /ask.html (ask=eaves, TT 6.120); the owner's answers will say LIVE, ASKED EACH TIME, CLOSED or NOT TOLD |
| W7 | How unsure a carried edge is, in inches | doubt in eave_missed.py | NOT settled by W1's questions: it adds a quarter of an inch to their 8 in dashes. The same question of the lines the map shows is BUILT 2027-01-01 and not shown yet (ask=lines; TT 6.121): it comes after the five; the answers will say MAY BE SHOWN, BETWEEN, TOO SMALL or NOT TOLD |
| G13 | Ground's kind named out to 16 m | reach-m=16 (a study word) | by itself, first lot: 5% more ground named. NOT in the bundle: measured 2026-11-26 on the old depth, and the same number now also says how far looks are counted (surfaces.py 1854), so it would move everything |

TOGETHER IN ONE MAP (all but W1, W7 and G13): made as `nj1` beside `nj0` on the second lot and `uj1` beside `uj0` on the first; the words are in docs/SCAN-PLAN.md 220. W1 is lines on photos, for /ask.html (TT 6.120). First the map's box must hold the lidar's shapes, or the truer ground shows a building gone (TT 6.108 (14)).

## 2. Waiting for something named

| When this comes | Rows |
|---|---|
| a walk going in to the walls and eaves, 6 to 12 ft, looking up, twice | W48 Filled wall depth by a taught net from four photos at a time; W4 Roof edges from lines many photos share; W5 Photos lined up on a wall's own face; W25 A wall thinned across its own run; W26 The lidar's building drawn a little inside its walls; W28 All held wall lines moved in by one amount; W29 ARCore's flat plane preferred; W30 A wall's face by pooled depth; W46 One surface of the walks: the near looks fused into patches, 3 in a side |
| a walk along the drive's edges | G23 A drive's width by the share of paving across it |
| the two December captures replayed, or a walk really lost | P1 A walk with no usable corner found by its photos; P2 That walk may bend; P3 A learned photo matcher (XFeat); P4 A fairer count of "somewhere else"; P5 The shape bears out a walk; P6 The same witness, softer for one stretch; P7 The same witness, a near neighbour not counted; P10 Two heavier matchers |
| the first lot walked again | P16 The first lot laid afresh |
| a new lot, few or no corners | P12 Walks started with no corner at all; P13 A second look for what P12 missed; P26 The whole lot moved onto the lidar's roofs; P27 A walk placed by the sky line, the lidar's ground and the drive; A5 The whole walk placed on the lidar's ground, live; O6 Two poor corners as a weak start |
| a lot with no lidar, or lidar older than the house | P14 The walks' picture from above laid on the air photo; G16 A wall's foot not counted as open ground; W20 A roof's height from the lowest sky seen over it; W31 A wall square dropped when wholly before its own middle; O1 Far plants and ground kept where the lidar ends |
| a lot with one walk | P25 A walk's unsettled start cut; G10 A walk's heights made to agree with themselves; G12 Near ground only, then G10 on top; G21 More signs of a bad point; W2 One walk may speak for a roof edge; W3 Roof edges by names alone, two walks agreeing; T5 Far trees on ONE walk's word |
| a walk in other light or season, few photo ties | P20 A walk's stretches hold one another |
| a walk whose depth dies | G8 The phone's height from ARCore's flat ground |
| a walk on snow | G24 Snow told by the photo's colour; G25 A snowy walk's walls and trunks without its ground |
| a walk close to trees | T16 Trunks from the walk's own depth points; T17 A trunk must be followed 8 ft up; T18 Trunks by upright stripes in the photos; T19 Raw depth asked if a trunk stands at a named place; T20 T18 and T19 together; T21 Trunks outlined by a taught model |
| a walk or light readings in leaf | K2 What photos show gone, gone in summer too; T12 A crown from its outline against the sky |
| a tape at three eaves (gutters) | W15 How far a gutter stands out, against a line on the wall; W16 The composed roof; W17 A roof's slope from an eave and a sloping edge that meet; W18 A roof under a tree |
| a house with many gables or roofs of two slopes | W6 A carried edge stops at a corner; W9 A carried edge stops where the roof bends |
| a video round a house, or pictures kept closer | W21 Roofs at their own height; O11 A far thing's distance from the walk's own pictures |
| the labeller's next teaching | N1 Our labeller taught on the owner's pictures only; N3 Other labellers for the kinds they read best; N4 Pictures cut into things by a large model; W40 Fences found by shape and name |
| a deploy and a live walk | A2 The last stretch only where it fits clearly better; O8 A roof corner marked by its own crossing; O9 The phone looks again without a wrong corner |
| an app change or capture | A6 A half-size copy of our labeller; A8 Captures recorded smaller |
| the owner's word or the features session | W22 A house under trees told by touching a building; W24 A low flat top is a shed or porch; K7 The summer photo put where the lidar stands, and one that is solid cloud passed over |
| a lot that has the thing (terrace, loosely placed walk, half a walk, covered deck) | O2 Raised ground told from a deck; O3 A badly placed walk as a second witness only; O5 Half a walk kept; O7 A deck under a roof leaves the roof |

## 3. Left the list

2026-12-31, each with why; the whole row as it stood is in this file's history (commit 3f17b006).

- P8 (Not asking the GPS trail to agree): the guard stands; P5 is the safer form.
- P9 (A smaller "unsure" for a photo-placed walk): 0.4 failed on the first lot.
- P11 (Every pair of photos asked): 4 to 10% of bare spots; not the cause.
- P17 (A stretch that does not fit is not believed); P18 (Shape before the corners); P19 (A walk placed by its shape alone); P21 (One stiff place for a whole walk): the photos' laying is live and does better where there are ties; P20 is kept for where there are none.
- P22 (A stretch no photo ties and the others say no to gets no place): noise.
- P23 (A walk slid onto itself): the photos do this now.
- P24 (One tracking jump taken back): chance gives it 1 time in 12.
- P28 (Best fit overall: many small credits); P29 (Sight lines); P30 (Several walks' own lidar places averaged); P31 (A finer lidar ground (0.25 m)); P32 (The plain GPS trail): two or three walks against the lidar with the phone's distances 2 to 7% short; replaced by the photos' laying (P27 is kept for the family).
- P33 (The lawn and drive edge): the owner ruled it out.
- P34 (A walk fixed afterwards in overlapping pieces): worse, then equal, on the real walk.
- G1 (Each point moved to where the looks that agree have it): by the twin almost nothing (6.5 to 6.3 in); own-heights (6.109) asks the same more gently.
- G2 (How many other looks agree): live for the 3D view; G26 left the list on 2027-01-01: its gain is the 3D page's choice "only confirmed dots" (TT 6.115 (11)).
- G3 (The first walks' unmendable depth pictures left out); G4 (Those pictures put back by likeness): only the oldest walks; tenths of an inch, half the deck lost; the believed ground is asked square by square now.
- G5 (Trusting a depth point less at a slant): a reading, no rule.
- G6 (Pictures' ground heights tied to each other); G7 (A picture's ground from within 6.6 ft); G9 (A walk's slow wander held over 10 ft); G11 (A walk's heights pinned to the lidar): replaced by near looks and square by square belief (live.
- G14 (How high a point stands, by the walk's own lowest layer): worse on another yard.
- G15 (The lidar's ground read finer): noise.
- G17 (Low lidar points in a mowed lawn not taken as solid): the code is gone; it leaned on the lawn's trace.
- G18 ("Class 18" lidar points that are plain ground): the owner: keep dropping them.
- G19 (A point judged by its name, then by a second look); G22 (A lone near spot flagged): live in a better form.
- G20 (Weak depth dropped where a better look was had): the owner: "Indecipherable".
- W8 (A word for "under another line"): a coin toss.
- W10 (Low looks at a sloping edge): 1 of 111 ft on real walks.
- W11 (Carried edges steadied by another walk, or by the names); W12 (Two looser ways to carry an edge on): wrong too often, made-up.
- W13 ("A line by it, the wall's place not known"): a truer count, no gain on a map.
- W14 (The lowest strong line in the plain photo as the eave): a false line on 8 of 10 bare walls.
- W19 (The walks' edges put into the shade map as thin roofs): 4%, made-up.
- W23 (A roof told by one echo, not two): lost 63 columns for 4.
- W27 (A harder bar for a wall square): wall found 67 to 42%.
- W32 (Walls by near, raw depth only): a measure only.
- W33 (The walks' taller walls at full height): replaced by the live BUILT_OVER_LIDAR 2.
- W34 (Walls laid by their own height, or only where half covered): no better than thinning all walls; loses 39% of true wall.
- W35 (Counting looks that pass through a wall square): does not tell the pieces in question.
- W36 (A building gone, square by square): 21 right, 14 wrong.
- W37 (A deck where its boards were seen): 35 right, 25 wrong in all; 6.104 and 6.106 found hardly a deck there.
- W38 (A far building drawn at the lidar's roof): the owner did not want points snapped to the lidar.
- W39 (A building's edge point with a plant's depth is plant): takes 10% of built points, most of them right.
- W41 (Lesser ways to lay a roof): W21 does better.
- W42 (A house square nobody saw takes the height of the nearest wall): 21 fewer right for 14 fewer false: noise.
- T2 (The same where two walks agree); T3 (Far plant kept only high up and never clear); T4 (No plant from points past 33 ft): the same switch as T1, more right lost.
- T6 (Far trees graded by how many walks agree): live (four pictures agreeing.
- T8 (A tree point checked by other pictures): the phone is sure of 1 to 9% of them.
- T9 (Branches the walk also looked through): bought nothing.
- T10 (Trees from the photos' lines alone, high up); T11 (Tree lines placed where most photos agree): the owner: "quite a lot of misses".
- T13 (A lidar cube keeps its density where it is); T14 (Whole trees not slid; or slid, leaving unseen parts behind); T15 (Only air clear in any season trims a high crown): noise, or the photos' light says the opposite.
- T22 (Plant shapes by the photos' vote): noise; the owner liked the phone's better.
- T23 (Air called empty after 4 m of sight, not 8): 5% of true crown cleared; the open sky (live) does it better.
- K1 (Bolder holes for shaving crowns by open sky): noise, or 13% wrong.
- K3 (Each lidar point laid as a small ball); K4 (Thin columns borrow gently from neighbours): noise.
- K5 (Four times the sky lines): its lines were taken out.
- K6 (Lidar crowns cut by the walk's own sky): the owner did not like it; the open sky is live.
- K8 (The public air photo slid by its own measured amount): mended another way.
- K9 (Lidar points weighed by their brightness): 11% worse where bark is dark.
- A1 (The phone's place by its last 60 m): farther off on the second lot.
- A3 (The last stretch may move twice as far); A4 (The right first height for the whole-walk fix): noise.
- A7 (The 3D file thinned in steps): the owner: no cap.
- O10 (The traced lawn slid onto the walk's paving): no code, never run.
- N2 (Public shrubs taught as shrubs): noise, and evergreen nearly lost.
- N5 (Points named in photos that have no depth there): things ran together.
- N6 (A name only when two thirds of the looks agree): noise.
- N7 (Standing points of grass colour thrown out): one walk, judged by the lidar.

## Looked like a gain, was not

One line each, so nobody tries them again by mistake.

Where the phone is
- 0.4 of the "unsure" word as one number for all: passed on the lot it was chosen on, failed on the other (TT 6.75).
- 4,000 pairs a place "holding a walk back": 9,123 more pairs gave no tie at its bare spots (TT 6.75).
- Taking back all the tracking's jumps: places seen twice went from 6 to 20 in apart to 149 to 162 (SP 48).
- The phone's compass beside one corner: no fix came earlier (SP 58).
- An untrusted walk laid in the reference by its shape: its corners landed 71 to 310 in off (SP 71).
- Matching walks by kinds of thing as well as shape: no difference (SP 70).
- Tilting the camera in the sky-line match: the best place stayed 4 to 5 degrees turned (SP H14, H15).
- Leaving false points out of the sight-line match: better on one walk, worse on two (SP H28).
- small_gicp to lay a walk on the lidar: good on a made-up yard, stayed at its start on three real walks (SP H31).
- ARCore's anchors as a log of drift: they did not follow it, and making them froze the app (SP 45, 213).
- A doubted corner that still counts a little: swings the far end of the yard 1 to 2 ft (LG 19).
- "How much better it fits" as the sign of a good last stretch: the length did the work (TT 6.96).
- Half of the last stretch's 8 more right fixes: up to 4 were right in height only, which the page does not use (TT 6.95).
- Other stretches left out of the phone's reference, up to an inch nearer: any change moves it that much (TT 6.94).

The ground and the points
- Depth cut at 10 ft where smoothed: more false cells (1,227 for 1,181) and worse light (TT 6.26).
- A lens 2% longer: helps the photo matching (live), nothing for the maps (TT 6.26).
- The depth's size corrected by distance: 2% off the miss, nothing (TT 6.14).
- A learnt score for which ground to believe: 38 sq ft believed (TT 6.15).
- Asking more of the phone's own sureness: nearness says more (TT 6.14).
- The phone's height steadied over the walk: nothing (SP 167).
- A ramp off far ground; near looks counted for more: both worse (SP 172).
- ARCore's own tracked points as ground: about 8 in high (SP 168).
- Near looks agreeing to 0.4 in: they share a fault; stretch against stretch it is about 1 in (SP 180, 181).
- Tidying the lidar's ground picture: better on average, worse at worst (scan/lib/ground-picture.js, off).
- Each walk slid whole to thin the walls: 44.0 to 44.3 in (SP 127). OLD DEPTH.
- Each picture set onto its walk's wall: 14.7 to 3.0 in made-up, nothing real (SP 138). OLD DEPTH, so guess: worth one more run.

Walls, roofs and edges
- The sky as the way to a roof's edge: made-up 27 of 30, real 0 of 251 ft. Closed (TT 6.72, 6.80).
- A house filled inside by its walls: made-up yes, real 0 sq ft. Closed (TT 6.73, 6.80).
- Roof corners moved in by split laser pulses: those were walls and boughs, not edges (TT 6.76).
- The roof height the shade file already holds: good on the first made-up houses, worse than nothing on the next (TT 6.57).
- Edges "59 in off the lidar" on the first lot: made by the measure (TT 6.85).
- Known edges set anew on the names: 2.1 to 5.8 in off, made-up (TT 6.85).
- The name allowed to end 11 px from the line, not 8: more wrong than right on new yards (TT 6.88).
- The doubt in inches (W7) as a cut-off: would drop good feet (TT 6.88).
- Photos' own distance in 6.88: without it as much is found (TT 6.88).
- "An eave comes into focus at its own distance": so does trim that lies in the wall (TT 6.89).
- Slopes asked by pooled depth: none told in 32 askings (TT 6.89).
- Carried edges stopped at a hip: 20 wrong ft for 4 right, too few to go by (TT 6.88).
- "Held walls stand 11 in too far out": 5 to 7 is safe to say (TT 6.90).
- The made-up wall mend's 0.83 beside the real 0.87: the same number by another fault (TT 6.90).
- A roof one walk saw: 14 right, 78 wrong. Plants beside roofs: 14 to 68. Air under a lidar roof: 17 of 17 wrong (TT 6.65, 6.66).

Trees, sky and light
- All five changes to a partly open lidar cube: only two held, and those are live (TT 6.25, 6.41).
- Fair count of few laser pulses: 1 to 3 points too light (TT 6.49, 6.51).
- A square whose pulses all reached the ground borrows nothing: 1 to 4 points too light (TT 6.67).
- The last echo weighed more: better only where it was fitted (TT 6.64).
- Plant by the yard labeller's word too: 19 right, 21 wrong (TT 6.37).
- Early light figures for the walks' plants: the truth used was fifteen times too dense (TT 6.18, 6.38).
- Trunks by depth "GO, 71%": 5 of the 7 were taps on that same depth (TT 6.83).
- "10 trunks of 52" on steep ground: one lucky draw; with five draws 6 (TT 6.86).
- Sky by colour clearing 44.6% of the air: the cameras were read inside out (SP 69, 70). The idea came good later.
- A crown called empty when clean in 3 pictures: nothing on a real walk (SP 64).
- Line-placed trees wrong on only 2 to 4% of pictures: those pictures could not see the fault (SP 143, 149).

Photos and maps from above
- Stretching an air photo onto the lidar with a matching model: it matched the blanked holes (SP, runs 235 to 239).
- Stretching one photo onto another: a planted 4.9 ft move was read as 2.7 to 12 ft (SP, run 241).

The lawn detector
- Reading at 1280, not 896: best at 23 lots, clearly worse at 104 (DF H120).
- See-through by colour, or trusting every tree: 26.3 to 22.6 in one run on the old eye; worse on today's (DF H69, H81, H127).
- Every tree that is not bare called evergreen: open ground better, under trees 34.9 to 73.1% wrong (DF H69).
- The under-trees detector used only under trees: 18 / 19; on today's eye it answers the same (DF H77, H126).
- No flips or turns in lessons: 28 / 23 over three runs (DF H91).
- The lidar and air-photo inputs' first lead (25 / 6 at 32 lots): gone at 55. They are in use all the same (DF H50).
- Those inputs sharpening edges: did not come again (DF H48, H49).
- The lidar slid by Overture's outlines: mostly roof lean. Taken back (DF H102).
- The first added-up-pulse brightness numbers: a bug (DF H134).
- NAIP "sharper than Mapbox", "8 of 12 lots have sharper pictures", windows "16 points worse": void readings (DF H62, H20, H22).
- Crowns ready to tap: the counts came from our own setting (DF H18).
- Rules for "tall and big" woods: nothing on two of three (DF H36).
- The no-tree-lessons detector as the best feed for the tree step: nothing (DF H31).
- Colour alone from around a spot: better at 23 lots, worse at 31 (DF H4).
- Telling the old eye a coarser scale: worse at every step (DF H52, H116).
- The country's tree-height map by its tallest pixel: 99.3% of trees, but a fifth of the lawn too (DF H40).
- First evergreen figures of 71 to 73%: few crowns; L40 has the mended ones (DF H73).

The video twin
- MapAnything's frames agreeing far oftener (52 against 14%): it was sky (SP 197, 198).
- Cameras only 2.6 in from the matched points: a broken solve says the same (SP 197).
- One size for every frame over the whole walk: no better (SP 199).
- The app's slow path under the video's: worse, and not a fair trial; the fair one is V13 (SP 206).
- The new walk's cameras shifted onto the locked model: more frames agreed, but the poles moved 11 to 12 in (SP 212).
- A 3.1 in cut-off, and a third round of the same mend: nothing (SP 212).
- A strict rule of angle for leaning pieces: missed the piece it was made for, as the owner had warned (SP 212).
- The video's sky told by the colour beside it: about 0.4% of cells (SP 198).
