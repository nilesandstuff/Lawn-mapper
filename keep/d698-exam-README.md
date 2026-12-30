# Gate one's exam (6.98 (3)): the photos, the cuts, the rows

## 1. The choosing rule (written before any new photo was opened)
POOLS. Open Images (validation, test, train), by its human-checked labels only; nothing with a label of people, animals, cars, water, mountains, cities, night, close-ups, paintings, black and white. A tree label is always wanted.
| pool | labels wanted |
|---|---|
| S | snow or freezing, and a house, yard, shed, porch or fence |
| B | a bare-season or trunk word (winter, trunk, woodland, deciduous, branch, twig, autumn, birch), and a house or yard; no snow |
| F | the same word, and a fence, fence post, mailbox, street light or bird feeder; no snow |
| H | a tree and a yard, shed, porch, driveway, home, log cabin or the like; none of the above |
| W | a trunk or wood word alone |
OUT BEFORE LOOKING: every one of the 352 photos the trial downloaded, used or not; a photo under 640 px tall, or too narrow for a 9:20 cut of its full height; for B, F, H, W a photo with more than a fifth of its upper 60% plainly green (sum of colour, no model: these are in leaf).
ORDER. Each pool shuffled once, seed 698. Photos are taken in that order, the first that pass, till the pool's number is full: S 22, B and F 24 together (all of them looked at), H and W 18 together, or more of the others where one runs dry. 64 wanted.
A PHOTO PASSES when all of these are yes, by eye, on a small picture, and nothing else is asked:
  1. a real colour photo by daylight, no frame, writing, montage or heavy effect;
  2. taken standing on the ground, about level (within some 8 degrees), not from an upper window or the air;
  3. a place like a wooded house lot: a house, cabin, shed, fence, deck, yard, or the wood right beside such; not open country, not a town street of house fronts wall to wall, nothing whose nearest upright is a field away;
  4. bare deciduous trees stand in it, and the trees in it are not mostly in leaf (evergreens are allowed);
  5. the ground is seen;
  6. no person large in it; not the same place as one already taken; at most 2 of one author.
How easy or hard the trunks look is not asked.

## 1b. Changed after the first look at the small pictures, before any cut was made
By a loose count the first photos that passed had many houses and few stems: crowns over a roof, stems far apart. That would leave the trunks near 80 or under. So, for all pools alike and from the start of each order again:
  - 4 is asked more strictly: the STEM of a bare deciduous tree or more is in sight somewhere in the photo, not only a crown or a limb. (Which stem, how clear, how thick: not asked.)
  - for pool W alone, 3 is eased: a bare wood seen from standing height, such as stands behind a house on a wooded lot, passes without a house or fence.
  - 1 made plain: any writing laid over the photo (a stamp, a watermark, a credit) puts it out.
  - 2 made plain: the level line (the height of the camera, judged by doors, posts, far ground) must lie where the band of section 3 is held in the photo.
Numbers wanted now: S 26, B and F all that pass, H 24, W 10. More of W was fetched, in the same order.
  - 6 also: no author of a photo that the trial used (it could be the same yard).

## 2. What was looked at, taken, thrown out
Found by the labels, then kept to those with a record in the Open Images lists that carry an author and a licence (found / had one): S 360 / 262, B 72 / 56, F 38 / 34, H 1400 / 861, W 1717 / 892.
Out before looking (green / small / grey / turned; left): S -/23/29/1, 209 left; B 17/5/-/1, 33; F 15/-/1/-, 18; H 331/50/24/1, 455; W 465/49/5/16, 357.
By eye, first condition failed (1 real daylight photo; 2 camera level; 3 place; 4 bare trees with a stem in sight; 5 ground; 6 person, same place, author):
| pool | looked at | taken | 1 | 2 | 3 | 4 | 5 | 6 |
|---|---|---|---|---|---|---|---|---|
| S | 138 | 26 | 25 | 16 | 49 | 19 | 1 | 2 |
| B, F | 51 | 4 | 2 | 2 | 21 | 18 | 2 | 2 |
| H | 306 | 24 | 29 | 11 | 109 | 129 | 0 | 4 |
| W | 293 | 16 | 17 | 13 | 121 | 112 | 10 | 4 |
788 looked at, 70 taken, 69 left after section 6. Most were judged on small pictures, about 90 on larger ones. src/verdict.py has one figure a photo.
New against the trial (src/check.py, src/like.py): no id of the trial's 352 photos; no picture like any of its 526 (nearest 80 of 256 bits off, likeness 0.84 at most; the alarm was set at under 60 bits or over 0.9); no two of the 69 alike; no author twice; no author of a photo the trial used. Two authors (E18, E62) stand in the trial's longer list of photos it never used.

## 3. The cutting rule (written before any cut was made)
SIZE. A cut is the photo's FULL HEIGHT H (640 or more real pixels, never enlarged) and 0.45 H wide: 9:20, the phone's 288 x 640. A phone sees more (71 degrees tall; a common camera 40 to 53), so things look some 1.3 to 1.9 times bigger here than from the same spot in our walks. No cut of a public photo can mend that.
PLACE. Where the photo is 0.9 H wide or more: two cuts, one wholly in its left half, one in its right half; else one. Where in its half: by lot, seed "698" + the photo's id. Trunks are not asked about.
LEVEL LINE. One height a photo, by eye, before the lot is drawn: where the camera's own height meets the scene (sea line, far end of a level road or lake, door 6.7 ft, posts and porch of known kind). Good to some 4% of H at best.
ROW. One cut of each photo (which: by the same lot; single cuts: a coin) is asked at the level line, which is the band's middle row in trunk_vote.py on level ground. The other 45 px (at 640) lower, a slope of -0.10: the band's middle where the ground falls 1 in 8 ahead (FOLLOW 0.8). The trial's rows lay all over (0.1 to 0.8 of the height, 13 of its photos asked again at another row), and fence and deck posts end below the level line. Rows are kept in 60 to 544 of 640, so that the band (56 px above the row, 94 px below) is in the cut.
OUT, by eye, after the lot: a cut with no ground in it; a cut whose row lies from side to side on ONE wall, hedge or thing close by, with nothing upright that could be asked of. (Left in, such rows would only make "false a row" look better.) A photo with no cut left is out.

## 4. The scale
The trial's photos were 1280 px on the long side and marked there; ps.py halves them (F = 447 px on a 640 px long side) and ps2.py's `wide(D, lo=14)` counts the trunks of 14 px and more IN THE MARKS' OWN 1280 SCALE: the 115. finder.py's "14 px" in settle/ is the same 1280 scale. So:
  - the frame of reference is a cut 1280 TALL (576 x 1280): marks, columns and rows are in it;
  - "14 px at 1280" is 7 px on the phone's 288 x 640;
  - the bars "3 px or a quarter of the width" and "an edge 4 px off" are read in the same 1280 scale, as in the trial.
Column c of the 1280 frame is c x H / 1280 of the cut's own pixels; a mark (a, b) means columns a to b, the right one not included, as the trial's (0, 12).

The trial's 1280 is the long side of the PICTURE GIVEN, mostly a wide photo of some 850 to 960 px height; here the picture given is the upright cut. So a trunk of one real photo reads some 1.3 to 1.5 times wider here than the trial would have marked it. In "pixels of the picture the rule is given" the two are the same.

## 5. Changed after the cuts were first seen, before any trunk was marked
A loose count by eye on small pictures gave some 110 trunks of 14 px and more and some 50 posts in the 123 cuts of 64 photos. A careful marker leaves many aside as not sure, so 80 was not safely passed. W was carried on in its own order from 10 to 16. Nothing already taken was changed.

## 6. Cuts left out after the lot (section 3, OUT)
Made plain on seeing them: "one thing" may be open snow as well as a hedge; the test is that NOTHING upright is met by the row: no stem, post, pipe, jamb, corner or board. Added: a row that crosses a person.
E03a, E03b snowy evergreen shrubs only (photo E03 goes with them); E11a bare snow; E26a kerb-high hedge and open snow; E33a far hedge; E40b shrubs; E57a hedge; E30a a sitting person. Two of the 8 (E26a, E30a) were settled on the sheets, six on small pictures. Names, boxes and rows of the others did not move.
Left: 127 cuts of 69 photos (S 25, B and F 4, H 24, W 16); 47 cuts of 25 photos with snow; 61 rows asked 45 px lower.

## 7. The sheets
Left: the cut 1280 tall, the row a dotted red line (2 px in 8), ticks both sides, columns every 10 px, rows every 100. Right: the row's strip, 45 px each way, 3 times, columns 0 to 300 and 276 to 576, a tick every 2 px, a number every 10; then both again brightened (local contrast only, for dark places). A red dot every 10 px, and a red tick at each side, show the row in the strip. A number stands under the LEFT edge of its column. src/sheets.py makes them from cuts/ and cuts.json.
The files in cuts/ are the photos' own pixels, untouched (642 to 1024 tall), so the sheets enlarge them 1.25 to 2 times and the strips 3.75 to 6 times. An edge is as sharp as the photo: about 2 px of the 1280 frame in most, 3 to 4 in the soft or dark ones.
Hard to read, left in on purpose: E01a, E05b, E16a, E16b, E21a, E24b, E25b, E30b, E35a, E49b (dark or coarse).

## 8. A loose count by eye (no marks written, no model asked)
On the row, 14 px and wider at 1280: some 160 trunks, of which perhaps 80 to 110 a careful marker would call sure; some 70 posts, columns, poles and pipes (balusters and pickets not counted); 127 rows. About half of the trunks come from the 16 bare woods of pool W. Some of the trunks are pines or spruces (E09, E16, E63). The marker's own count is the one that holds.

## 9. Limits
- Open Images' own copies only, 1024 px on the long side: Flickr and Wikimedia turned the fetches away (too many requests). No Commons photo is in it. So a cut is 642 to 1024 px tall, over the 640 asked but not by much.
- About 50 of the 69 photos show a house, cabin, shed or yard (a rough count); the rest are woods, a park or a farm edge. B and F ran dry at 4.
- The photos are ordinary cameras' (narrower view, see 3), not a phone's.
- The level line is judged by eye; so the row is about where trunk_vote's band sits, not exactly.
- The rules were made plainer three times (1b, 5, 6), each time before any trunk was marked; the wish for more trunks was the reason for 1b and 5.
- Some photos show a house number, a street sign or a far person. Nothing of that is written down; sources.json holds the authors' own titles, so it stays in this folder.
- While reading the trial's folder one of its contact sheets (trial/look.jpg) was opened, which shows a model's paint on the OLD photos. None of the photos here is on it.
