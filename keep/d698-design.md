### 6.98 TREE TRUNKS BY A TAUGHT OUTLINE (written 2026-12-30 BEFORE IT IS BUILT OR RUN on a real walk; bench task `trunks`, word outline=yes; no live step reads it)

WILL IT WORK? Worth one try: on public photos the paint takes away nearly all false stripes. My guess: past the first gate 3 in 4, a GO of uprights about even. NOT KNOWN: our own photos (snow, shake, brush).

#### (1) WHAT WAS CHECKED FOR IT (scratchpad d698/; d698/design/ is this writer's own)
PUBLIC YARD PHOTOS (HARD, on few: 58 rows, 115 trunks of 14 px+, 88 posts; settings read off them):
| | trunks of 14 px+ found | false a row | posts called trunk |
|---|---|---|---|
| 6.86's stripes, all | (61 / 67 / 77% by size) | 54 | |
| those, most of it painted trunk | (20 / 45 / 77%) | 0.09 | |
| THE OUTLINE HELD OVER THE BAND, larger chance of half and full size | 50% | 0.07 | 0 |
| the same, shaken and badly saved | 41% (full size alone 16%) | 0.03 | 0 |
| PP-LiteSeg, the light one; shaken | 27%; 13% | 0.12 | 2 |
  - Letting only painted stripes vote (trial.md) loses thin trunks. The outline itself votes; stripes only part trunks that touch (57%).
  - Holding over the band takes off the limbs: 0.24 false a row before.
MADE-UP WOODS, two fresh ones, outlines worse than sim.md's (a quarter of the edges 8 px off, touching ones run together), 0.2 false a photo on fixed things:
| share of seen trunks outlined | finds / on a stem | places | shown / moved |
|---|---|---|---|
| 40% | 31 / 30; 29 / 29 | 31; 34 | 87 / 19%; 74 / 18% |
| 30% | 28 / 25; 20 / 20 | 29; 25 | 86 / 17%; 72 / 17% |
  - A YARD WITH NO TREE told 6 false things at 0.2 (sim.md had none), none at 0.4, 9 at 0.6 with 14 places SHOWN 61 against 21%. So the judge cannot say WHAT a thing is, and the bar must not fall under 15 (it fell to 4).

#### (2) THE STEPS. No number moves after the run.
1. MODEL: SegFormer-B2 taught on GOOSE (goose-original-light_aug, 64 names; ours sha256 3efcf89f...), kept as plain numbers in the private bucket. NVIDIA's licence: research and evaluation only, so BENCH ONLY.
2. PHOTOS: 6.86's, laid the same (g9a, c2, tg9a; ly5), only those that hold the band. Painted at half and full size; the larger of the two chances of tree_trunk.
   KEPT, private: that chance at 640 tall, the winning name, the outlines; some 60 MB (a guess).
3. OUTLINE: the chance turned upright by trunk_vote.band (it follows the ground). At each of 17 leans, columns painted over .5 in more than half of the rows; a run of them 0.35 to 16 degrees wide. Of overlapping runs the one best parted from its sides stays. Inside a run 1.5 times as wide or more, 6.86's stripes painted to 80% stand beside it.
4. THE FINDER: d698/sim/finder.py as it is, told 3 px and one half. Tracks inside a spell of 12, then crossing between spells; one thickness = angle by distance; each outline spoken for once; what chance gives taken off by photos, DISTANCE AND THICKNESS; 9 in of leeway; bearings cross to 5 in; two spells with two photos each; within 20 ft of a photo.
5. NULLS: TURNED, DEALT, and each SPELL TURNED WHOLE, five draws each. THE BAR: the lowest of 6.86's (15 to 100) with 4 finds where the largest null gives a tenth. SECOND BAR: those finds' outlines taken out, nulls drawn anew on the rest, a tenth again, never under 15.
6. NAMES: 6.86's (building, wall, window, fence, deck, stairs, pergola) TOLD APART, not counted, never dropped. Beside it, how many of its photos call it trunk, pole, building or fence. No find is called a tree before (5).

#### (3) THE FIRST GATE, before any finder
Asked at KNOWN UPRIGHTS: the twin's counted ones (7, trunks or posts) and the owner's 11 taps in their own walk. The vote's own question, 6.86 (5): each walk with 8 photos that cross, any thickness, 21 in of leeway; SHOWN is 6 or more; against 5 ft beside. One vote a thing.
| made-up | known shown | beside |
|---|---|---|
| 40% outlined | 62, 63% | 24, 32% |
| 20% outlined | 44, 49% | 22, 22% |
| 5% outlined | 8% | 11% |
STOP: known under 25%, or under 1.3 times beside, with 6 things or more. ELSE GO ON. Under 6 things: go on, said so.
A PLAIN COUNT IS NOT USED: "an outline on its bearing" is there in 39% of photos at stems and 35% beside in a good wood.
Printed, in no rule: 6.86's stripes there (it had 69 / 25); outlines a photo; by distance; the live map's held wall corners asked alike (made-up 12 to 33%).

#### (4) THE JUDGE: 6.86 (3), each walk left out, SHOWN 6, PASSED OVER -4, moved 5 ft. BOTH LOTS TOGETHER, each printed.
| | GO | STOP |
|---|---|---|
| places | 10 | 8 |
| shown | 45%, and 3 times the moved | under twice the moved |
| passed over | no more than the moved | never |
NOT TOLD: under 8 places. Else BETWEEN.
VOID: under two laid walks of a lot; over 1 photo in 20 not painted; two runs of different code.
A STOP is the LAYING'S, and closes nothing, by 6.86's test with 24 in.
PLACES ENOUGH? Made-up 25 to 34 a lot. 6.86's real lots gave a third of its woods' places: so 10 to 20 together (a guess).
A GO SAYS "UPRIGHTS, OUTLINED AS TRUNKS", no more.

#### (5) WHAT THEY ARE: THE EYE, only after a GO
THE OWNER IS ASKED FIRST: the yes of 6.88 (18) covered one batch. Either they look at the drawn finds, or one batch of 60 crops is opened as then: two each of up to 20 counted places, drawn by lot, and 20 of places told apart or moved, shuffled. Two look apart, a third settles: TREE OR STEM / POST, CORNER OR OTHER / NOT TOLD. One vote a place.
| GO, TREES | STOP |
|---|---|
| 10 places told, 8 in 10 of them TREE | 8 told, under 6 in 10 |
Else NOT TOLD or BETWEEN.

#### (6) WHAT MUST HOLD FIRST, or nothing real is read
  - FRESH PUBLIC PHOTOS: 40 yards never used here, bare trees, some snow; edges marked before the model runs; 60 trunks of 14 px+ and 40 posts at least. Trunks found 35%; false 0.15 a row at most; posts 1 in 10 at most; edges 3 px in the middle.
  - THE WHOLE CHAIN on trunk_woods.py's drawn photos, paint made from what is known to stand there: outlines within 3 px; blank paint, no finds; each photo given another's paint, at most 1.
  - THE FINDER on two woods of new seeds, 35% outlined, 0.2 false: 15 finds, 8 in 10 on a stem, GO. On two treeless yards at 0.2 and 0.6: no line says tree or trunk of a find; no bar under 15.
  - Each word of (3) to (5) comes back on numbers made for it.

#### (7) THE RUNS, IN ORDER
1. (6).
2. Both lots painted, one commit; the gate.
3. The finder on the kept outlines, then the judge. 
4. The eye.
5. THE PROOF, once, walk 1798409126535, all frozen. The five are found afresh in graph ln1 and the finds KEPT before anything of it is opened. Its path first: 8 of its photos hold, crossing, 8 counted finds or more, else it stays shut. Then 8 places, shown 45% and 3 times the moved, passed over no more; and the eye on those.
WHAT A PASS ON THE OLD WALKS PROVES: that it holds on these two lots, bare, from one phone. Their counts led to the idea; no number here was read off them. Not another lot, not summer.

| outcome | leads to |
|---|---|
| gate STOP | closed: this outline on these photos. Not closed: SAM 3 (Meta's terms are the owner's to accept), a net taught on our photos too |
| judge STOP | closed: crossing taught outlines in photos one a second. Not closed: the video's frames |
| BETWEEN | no layer; one cure, own rule, for a walk not used here |
| NOT TOLD | waits, frozen, for more walks |
| eye STOP | the uprights may serve as landmarks, own rule; no trees |
| all GO | the proof; then a layer DESIGNED, off by a switch; the small net |
What is not found is NOT KNOWN; at best half of the seen stems are.

#### (8) COST, AND HOW IT GETS LIGHT
Bench: some 3,600 photos at about 1.5 s, 1.5 to 3 h of the free runner (a guess); the finder some 15 to 30 min a lot.
LIVE: this net may not go. Taught afresh on GOOSE's PICTURES (CC BY-SA 4.0) with what (6) marked, NEVER on this net's outlines: a small net with a free backbone, under $2 of the AR allotment. The same uploader has DDRNet and Swin nets of the same lessons without NVIDIA's part (not tried here). It must pass (6), (3) and (4) as the big one did; PP-LiteSeg as it is would fail (6). Half size takes 0.3 s a photo on 4 cores: 5 min for 900, under a cent, or the phone's own work. The vote: some 15 s of one core.

#### (9) WHAT FOOLS IT
  - The same post outlined from every side: all geometry passes it. Only (5) stops it.
  - Clumps come out as one thick stem.
  - A limb or ivied pole; an error of laying all walks share.
No lidar and no twin finds, drops, moves or names anything; what they lack is NOT KNOWN. Were the lidar ten years old and wrong, nothing would be thrown away (a line for docs/LIDAR-GATES.md).
Public log: counts, shares, inches. Private: trunkoutline-<run>.json, the paint, the crops.
