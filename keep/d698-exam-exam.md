# Gate one (6.98 (3)): the exam, run once, 2026-12-30

**VERDICT: PASS.** All seven lines hold. It speaks for public photos only, not for our own.

## The table
127 rows of 69 photos (25 with snow); 121 trunks of 14 px and more, 70 posts of 6 to 150 px.
| must hold | bar | got | counts | rough 90% range |
|---|---|---|---|---|
| still: trunks found | 35% at least | 55% | 66 of 121 | 46 to 64% |
| still: false a row | 0.15 at most | 0.01 | 1 in 127 | 0 to 0.02 |
| still: posts called trunk | 1 in 10 at most | 0 | 0 of 70 | see below |
| still: an edge off, in the middle | 4 px at most | 2.5 px | 9 in 10 under 8.4 | 2.5 to 3.0 |
| shaken: trunks found | 25% at least | 39% | 47 of 121 | 28 to 49% |
| shaken: false a row | 0.2 at most | 0 | 0 in 127 | see below |
| shaken: posts called trunk | 1 in 10 at most | 0 | 0 of 70 | see below |

Range: the 69 PHOTOS drawn again 4,000 times. All lines held in every draw still, in 98 of 100 shaken. Where none was seen the draws say nothing: 0 of 70 posts still allows some 4%, 0 or 1 false in 127 rows some 0.03 to 0.04 a row. 89 posts are marked; 19 are under 6 px and not asked, 33 of the 70 are under 14 px.

## Snow apart
| | rows, photos | found still | found shaken | false still, shaken | posts called | edge still, shaken |
|---|---|---|---|---|---|---|
| snow | 47, 25 | 15 of 23 (65%; 42 to 82) | 11 of 23 (48%; 22 to 68) | 0, 0 | 0 of 21 | 2.5, 2.2 px |
| no snow | 80, 44 | 51 of 98 (52%; 42 to 63) | 36 of 98 (37%; 25 to 48) | 1, 0 | 0 of 49 | 3.0, 2.2 px |
23 trunks in snow are few.

## By width, and by place
| px at 1280 | still | shaken |
|---|---|---|
| 14 to 20 | 10 of 27 (37%) | 5 of 27 (19%) |
| 20 to 60 | 40 of 71 (56%) | 31 of 71 (44%) |
| 60 and more | 16 of 23 (70%) | 11 of 23 (48%) |
| the bare woods alone (pool W) | 31 of 71 (44%) | 21 of 71 (30%) |
| the yards and houses (the rest) | 35 of 50 (70%) | 26 of 50 (52%) |
Rows at the level line 47 of 79 and 30 of 79; rows 45 px lower 19 of 42 and 17 of 42.
Of the 37 photos with a trunk, 8 had none found still, 15 shaken. Without the two richest photos (E61, E63): 53 of 98 and 34 of 98.

## The false one (looked at)
E69a, still, columns 95 to 119. It lies on a fallen log. The paint itself is right: the foot of the leaning trunk beside it, lower down, and a far stem higher up. The outline leaned over and joined the two. No post, wall or fence was outlined. Shaken: none.

## What "false" does not count: outlines on "not sure"
28 outlines still and 21 shaken lie on marks of "not sure" (22% of the rows' length). By the rule they are not counted. All 28 still ones were looked at:
- 8 stand on a stem plain to see (mostly cut by the picture's side, or crossed).
- 12 are among the far dark stems of one cut, E16a: cannot be told.
- 8 may well be false: a gap or strip beside a trunk (E01a two, E55a two), the dark thing at the side of E24a (two), a slanting stem at the side of E16b, a slanting limb in E62b.
| if these were false | still, a row (bar 0.15) | shaken (bar 0.2) |
|---|---|---|
| the 8 doubtful | 0.07 | not sorted |
| the 8 and E16a's 12 | 0.17 | not sorted |
| every one, though 8 are stems | 0.23 | 0.17 |
So "0.01 a row" is the kind reading. A fair one is 0.01 to 0.07; only taking dark E16a as all false breaks the bar. This is said beside the verdict; it does not change it: the rule was frozen first.

Also: of the 112 outlines still that lie on trunks, 84 fit one trunk's middle and width (51 of 78 shaken). The rest are parts of a trunk or two in one. They are not "false", but their bearings are off.

## Why trunks were missed
| | still, 55 | shaken, 74 |
|---|---|---|
| ragged: painted in a fifth to a half of the rows | 18 | 21 |
| blank: under a fifth | 12 | 34 |
| merged with what stands beside (over twice as wide, or over 16 degrees) | 7 | 6 |
| about the width, middle off | 6 | 5 |
| the run reaches the side of the cut | 5 | 2 |
| thin: only a part of it outlined | 4 | 5 |
| painted, still no run | 3 | 1 |
- Ragged is mostly the FOOT: in 12 of the 18 the stem ends inside the band, so its lower rows are ground or a log.
- Blank: behind snowy or leafy twigs, white bark, ivy, fog; a small curved tree before a wall.
- Merged and side: trunks that touch, and trunks near the camera.
- Shake makes blanks: it wipes the paint, it adds nothing false.

## What was done, and what broke
1. All sha256 held before: the three code files, the numbers, the weights, the marks. They hold after.
2. First try, as frozen: it stopped at the first cut, E01a, "its row is outside it", BEFORE any picture was painted. cuts.json holds each row in the 1280 frame; the code reads it in the cut's own pixels. Mended in the list alone: cuts-own.json is cuts.json with row = its own row_own. No code, number, weight, mark or cut was changed. Frozen again in frozen2.json before the run.
3. The run: 4 threads, 1 minute (run2.log). Every cut and row is in. A second painting gave the same finds, 254 of 254.
4. The exam ran with the versions named in frozen.json (Python 3.13.18, cv2 4.10.0, numpy 2.5.5, torch 2.7.1).
5. My own first sorting of the misses read the wrong columns; it was thrown out and done again (after/why.py). It touches no measure.

## Beside it, no part of the verdict
The first marker's own marks: 69 of 134 and 50 of 134; the second's: 64 of 116 and 47 of 116; 1 and 0 false, 0 posts. Every line would hold by either.

## What it does not prove
- Things look 1.3 to 1.9 times bigger in these cuts than in a walk's photos. In a walk more trunks fall in the thin class, and there, shaken, only 19% were found. This is the weakest spot.
- Markers and judge are of one make, and so is the one who looked at the outlines here. A mistake they share would not show.
- The shake is drawn, not a real phone's. No walk was read.
- The misses were sorted by a small script; about half were looked at.

Next by 6.98 (7): the self-test, then gate two.
