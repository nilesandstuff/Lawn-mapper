# What the trunk detector must be (made-up woods only; no real photo read)

Scripts, results: sim/.

**Setting.** trunk_woods.py's geometry, rays for pictures: five walks of 600 to 700 photos, ground 1 to 2 in 10, brush, posts, house, fence, limbs; a third of the photos look up; laid 5 in and half a degree wrong, slowly. A detection is left and right edge and lean. RATE: share of plainly seen trunks outlined (14 px or wider at 1280, 70% showing). STICKY: false ones on the same post, corner, limb or bush stem again and again. Misses go together by tree and spell. Settings chosen on one wood; "fresh": two woods first looked at after.

## The quality needed (matching B, edges 3 px, 12 to 15 ft between trunks)
Right finds (within 12 in of a stem) of all told:

| rate | sticky 0.2 a photo | sticky 0.4 | sticky 0.8 to 1 | random 1 | share of seen stems found |
|---|---|---|---|---|---|
| 20% | 16/20, 19/20; fresh 25/27, 17/18 | | 13/28 | 15/17 | a third |
| 35% | 26/30, 26/31 | fresh 28/32, 23/24 | 20/31 | 20/22; fresh 29/30 | just under half |
| 50% | 28/31, 27/29; fresh 38/40, 29/30 | | 24/35, 27/34 | 25/27, 26/26 | half |
| 65% | 30/32 | fresh 42/44, 29/30 | 31/39 | 30/31 | over half |
| 80% | 32/34, 33/33 | | 31/38 | 30/32 | 6 in 10 |

- Random false ones hardly hurt: 3 a photo at 50%: 24/26.
- STICKY ONES DECIDE; no crossing removes a post. Called a trunk in 35% of its photos or more, a thing comes out as one 4 times in 10; under that, 1 in 16.
- NO TREE IN THE YARD: sticky 0.2, nothing told; random 1, nothing; half of each, 6 false. Sticky 0.9: 15 false, AND 6.86's JUDGE SAYS GO (21 places, shown 65%, moved 11%).
- Edges at 50%: 1 px 29/34, 3 px 28/31, 6 px 18/23.
- Laying 4 in and 0.4 degree worse: 29/35, 20 within 6 in (24 before).
- Place: 2 to 3.5 in off in the middle, 4 to 5 at 80%.
- At 50%, stems of 5 in and more: 25/33, 27/34, fresh 36/54, 26/29 found; thinner, 4 in 10. At 8 ft between trunks 45/48 right, but 45 of 127 found.

**ASK OF THE DETECTOR:** rate 50% (35% will do); sticky under 0.25 a photo; any one post or corner called a trunk in under 1 of its photos in 5; edges within 3 px. Then about a tenth or fewer are false, and most stems of 5 in and more are found, not the thin ones.

## 6.86's judge
Places enough (10 wanted): 23 at 20%, 28 and 37 at 35%, 33 and 33 at 50%, 32 at 80%. Shown 61 to 87%, moved 13 to 20%, passed over 0: GO each time. Right places shown 137 of 152, wrong 13 of 34. So the rule needs its own line on WHAT the places are, and a treeless yard in the self-test.

## The matching I recommend (B)
1. A detection claims a bearing band and one tie, thickness = angle x distance; never a distance alone.
2. TRACKS FIRST: in a spell, two photos whose bearings cross with one thickness give a place, asked of its own spell; the best 40 stay.
3. THEN CROSSING: tracks of several spells within 1.2 ft and one thickness step go forward; all spells score each, with 6.86's odds and 9 in leeway.
4. CHANCE TAKEN OFF BY DISTANCE AND THICKNESS, not only by how many photos hold the place. THIS MEND COUNTS MOST: done trunk_vote.py's way, the same finder's bar goes from 50 to 80 and its right finds from 25 to 16 (rate 50%), 40 to 80 and 26 to 12 (35%). trunk_vote.py has this in its code; whether it raised the real bars to 35 and 40 is NOT KNOWN, and can be tried on the kept stripes.
5. Strongest first, detections spoken for; bearings cross to 5 in, as now.
6. SECOND BAR: finds over the first keep their detections, the nulls (turned, dealt, spell turned whole) are drawn again on what is left, a tenth again: 0 to 12 more, mostly right.
7. Place by all bearings, each spell weighted by its laying: 23 within 6 in where 19 were.
8. Names: print the share of its photos that call a find a trunk; let a post or corner class vote against.

**Plain vote map, same detections:** bar 100: 19/23 (50%), 22/22 (busy wood, 50%), 11/12 (35%, random 1); at 80% no bar up to 100, so nothing. B: 28/31, 27/29, 20/22, 32/34. One vote of B is some 15 s of one core for 3,400 photos.

## What this cannot say
Real mistakes may go together more; woods and finder are by one hand; no laying error shared by all walks, no ivy or bent trunks. What is not found is NOT KNOWN.
