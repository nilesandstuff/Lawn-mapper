# The check of gate one's exam (6.98 (3)), 2026-12-30

**THE VERDICT STANDS: PASS.** No fault found turns it. Four things in exam.md are said a little too kindly; they are below.

## (a) Scored again, with a scorer of my own
From the words of 6.98 (3) and trial.md, from result.json's outlines and marks.json (check/sc.py; nothing of theirs is called).
| | still | shaken |
|---|---|---|
| trunks found | 66 of 121 (55%) | 47 of 121 (39%) |
| false a row | 1 in 127 | 0 in 127 |
| posts called trunk | 0 of 70 | 0 of 70 |
| edge off, in the middle | 3.0 px (trunks of 14 px and more) | 2.2 px |
The same. Their 2.5 px takes in trunks of 8 to 14 px too, as the trial did; their own "14 px and over" says 3.0. Under 4 either way.
The words do not say how "posts called trunk" or "on a trunk" is told. The trial's way was used. With looser ways (an outline touching a post by a third; half on a trunk, not 0.3): posts still 0, false 3 (still) and 1 (shaken) in 127. Nothing turns.

PAINTED AGAIN with the trial's own net code and design/ps.py's outline, other versions of torch and cv2: 65 and 47 of 121, 1 and 0 false, 0 posts. 8 and 3 rows differ, by a few px or a sliver.
Photos drawn again 4,000 times: found 45 to 65% and 28 to 49%; under the bar in 0.05 and 1.4% of the draws. As exam.md says.

## (b) Used before?
- No: no photo id of the trial's 425 files is here, and no picture of one matches (my own way: points matched and held by one homography; the best is 8 points, chance). No two of the 69 alike either.
- GOOSE: its pictures are its makers' own, taken from an off-road vehicle in Germany; these are Flickr photos from Open Images. From where they come they cannot be the same. NOT CHECKED against GOOSE's files themselves: they are not here.
- What the net saw BEFORE GOOSE (the backbone's first teaching, on general pictures) cannot be told. It would not have given it trunk outlines.

## (c) Made as the phone's? The same 14 px?
- Shrunk by area to 288 x 640, enlarged to 480 x 1067, JPEG 80, shrunk again; shake 5 px at 640, before the JPEG. As the rule says, and the very steps of the settled table (settle/mkp.py).
- 14 px at 1280 is 7 px in the net's picture, both times. In the net's pixels the scale is the same.
- BUT THINGS ARE BIGGER HERE than in the settled table: a cut enlarges its photo 1.33 times more (1.0 to 1.6), so a trunk counted as 14 px here was some 10 px there. exam.md and README.md say so; nobody had measured what it does. So I painted the 69 whole photos at the TRIAL'S OWN scale (1280 on the long side, in slices), and counted trunks of 14 px and more there, inside the cuts:
| at the trial's scale | still | shaken |
|---|---|---|
| trunks found | 50 of 100 (50%) | 44 of 100 (44%) |
| false a row; posts | 1 in 127; 0 of 56 | 1 in 127; 0 of 56 |
| edge | 2.6 px | 2.5 px |
Every line holds there too, though the settled table gave 50 and 38%. The scale did not make the pass. (44 against 39% is not a gain to believe: another draw of the shake.) What stays open is our own photos' trunk widths: thin ones (14 to 20 px), shaken, 19% here and 9 of 27 there.

## (d) Do the marks bend it?
| marks | found still / shaken | false a row still / shaken | posts |
|---|---|---|---|
| the final ones | 55 / 39% | 0.01 / 0 | 0 of 70 |
| marker one alone | 69 of 134 (51%) / 50 (37%) | 0.01 / 0 | 0 of 77 |
| marker two alone | 64 of 116 (55%) / 47 (41%) | 0.01 / 0 | 0 of 74 |
| whatever ANY of the three called trunk or post | 66 of 130 (51%) / 48 (37%) | not asked | 0 of 81 |
| final, every "not sure" (U) taken as false | the same | **0.23 / 0.17** | the same |
| marker one / two, the same | the same | 0.22 / 0.14; 0.26 / 0.17 | the same |
| the bare woods left out | 35 of 50 (70%) / 26 (52%) | 0 / 0 | 0 of 66 |
- SHAKEN CANNOT BE TURNED by U: all 21 as false is still under 0.2.
- STILL TURNS ONLY if 19 of the 28 outlines on U are false. They are not. Cut E16a holds 12 to 13 of them, and exam.md left it as "cannot be told". Made brighter, it can be told in good part: the dark strips are stems of a planted wood; at least 7 of the 13 outlines there lie on a stem plain to see (one of them the thick trunk at the right side), some 6 lie on a dark clump, an edge or a gap. With exam.md's 8 doubtful ones and the 1 counted: 15 false at the most by my eye, 0.12 a row. Under 0.15.
- IS A PLAIN POST HIDDEN IN U? YES, ONE PAIR. E24a, columns 12 to 62: two dark gate or fence posts, side by side. Both are outlined as trunks, still and shaken, and all the markers said "not sure". Counted hard: 2 of 72 posts called trunk (3%) and 3 false in 127 still, 2 and 2 shaken. All lines hold. But exam.md's "No post, wall or fence was outlined" is NOT so, and "0 posts" is better told as "2 of 72".
- Other posts in U (E56b two, E30b one, E02a and E65b one each): no outline on any.
- Plain trunks in U are nearly all ones that the picture's side cuts (E62b, E68a, E33b, E53b, E59a). The outline may not touch a side, so by the rule they are not a fair miss; two or three were outlined all the same.
- U is 22% of the rows' length, and is most of the woods' rows. False finds can hardly be counted in a wood here: three quarters of the outlines on "not sure" (21 of 28; shaken 16 of 21) stand in the woods or in E16a.

LOOKED AT BY ME, 22 cuts (row, marks, outlines): E01a, E02a, E16a, E24a, E29b, E30b, E33b, E53b, E55a, E56a, E56b, E59a, E60b, E61a, E62a, E62b, E63a, E65b, E68a, E69a, E70a, E70b. The one false find (E69a) and 33 of the 55 missed trunks are in them. The false one is as told: an outline on a fallen log. The marks sit on the trunks' edges; I found none I would call plainly wrong, but for the gate posts. The misses are real misses: E56a and E60b are full of plain trunks with only slivers outlined, E29b and E63a have a trunk over 16 degrees or at that edge.

## (e) Is the code the frozen text?
- Files as frozen at 17:26:44: sha256 of the code, the numbers, the weights and the marks all come back. Marks were done 17:47, the first picture painted after 17:48.
- Read against 6.98 (2) 1 to 3, number by number: 288 x 640; painted once; over .5 in more than half of the rows; 17 leans; 0.35 to 16 degrees; clear of the sides; sides a third as wide each; 0.2 of the lean; 15% of the narrower; stripes painted to 80% in a run 1.5 times as wide. ALL THE SAME.
- The exam turns its flat pictures upright by the trial's own small routine, not trunk_vote.band, which needs a walk's camera; rows, leans and column are the same. Told in the code. So trunk_vote.band on a chance picture is NOT tried by this exam.
- The rule's two bounds (width, sides) were not in the settled table. Left out, the exam gives 67 and 48 of 121, 1 and 0 false: they decide nothing.
- The mend before the run (row in the cut's own pixels) is right: the pictures show the rows where the marks are.

## What is short of the words, and does not turn it
1. "Yard photos": 16 of the 69 are bare woods (71 of the 121 trunks). Yards and houses alone hold 50 trunks, under the 80 asked: alone they would be NOT TOLD, not CLOSED. The woods pull the result DOWN (44 and 30%), so they did not buy the pass.
2. "Bare trees": some (E55, E61, E62 and others) hold autumn leaves, E63 is pines. Without E61 and E63, exam.md gives 54 and 35%.
3. The choosing rule was made plainer three times to get more trunks, before any mark. Told in README.md. No sign that ease was picked for.
4. Under a harder reading than the rule's (an outline that does not FIT one trunk is false, though it lies on one) still gives 0.21 a row, shaken 0.19: many outlines are two trunks in one, or a part. 6.98 and the trial never counted so. The finder will feel it: their bearings are off.

## Not done
- I did not mark anything afresh, and I am of the same make as the markers.
- Not every one of the 28 outlines on U was sorted by me; E16a's 13 by eye, and those in the cuts named above.
- GOOSE's own files not looked through. No walk of ours read. No drawn shake is a real phone's.

My scripts and pictures: /tmp/claude-0/s/403355641628/scratchpad/d698/exam/check/ (nothing else was changed).
