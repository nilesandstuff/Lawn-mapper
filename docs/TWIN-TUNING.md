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

Nothing measured yet. The plan is below; section 5 on holds the results as they come.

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
| size | to about half a per cent (five tapes) | the AR's overall size finer than that |
| place | the AR walks against each other and against the video's cameras | anything drawn from cameras carried by the app's own motion (locked2's layer 5): never a judge of place |
| the made-up pole top | nothing | everything |

Standing rules, from the owner and from what went wrong before:
  1. The reference checks the AR, never the other way round. No shape in the twin moves to fit the AR.
  2. NO DIRTY COMPARISONS. An AR walk is put on the twin by its PHOTOS, not by its shapes: a shape fit would hide the
     very error being measured. Pose error, depth error, lag and map placing are told apart, never lumped.
  3. A gap in the twin is "not seen", never "not there". Only air the video looked through is "not there".
  4. The world changed between the walks and the captures (snow, leaves, a car, bins). Where two or more AR walks agree
     with each other and not with the twin, that is "changed, or the twin is wrong": set aside and counted, not charged.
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

## 4. The plan

A. INSTRUMENTS, each proved on made-up data first and then on a case whose answer is known.
   A1. WHERE EACH AR PHOTO WAS TAKEN, IN THE TWIN. The walks' photos are matched to the captures' frames (whose cameras
       are known) and each photo's camera solved by itself (Modal, about $1-2). Proof: the same photo solved from the
       snowy capture alone and from the snow-free one alone; the photo-to-photo step against the app's own over a
       second or two; 504 frames of one walk already placed by COLMAP (tag reg1).
   A2. A TRUE DISTANCE UNDER EVERY CELL. Two witnesses, kept apart: (i) the twin drawn into the photo's own camera, only
       where it was seen well and is one surface across the cell; (ii) the depth model run on the AR's own photos with
       the captures' frames beside them, held to the twin where the twin is known. (ii) sees trees and anything that
       changed since; its floor is (i).
   A3. EMPTY AIR. For any point: how many of the captures' frames, on how many separate passes, saw through it, saw it,
       or had something in front of it.
   A4. THE CLEAN TWIN, beside locked2: walls as flat faces with their edges; the ground as one sheet with how sure each
       cell is; roofs built of the lidar's slopes on the twin's walls, marked as built; trunks as upright lines and
       crowns as outlines round them. What was seen and what was filled in are told apart in every part of it.
   A5. THE TWIN ON THE MAP: one turn, one shift, one height, from the lidar's ground, walls and trunks, no AR shape in
       it. Used only for what lives on the map (the pooled squares, the lidar); all depth questions are asked in the
       twin's own frame.
B. MEASURES, in the order in which one spoils the next:
   B1. the phone's place (tracking): wander, size, height, jumps; then the map placing (corners, reference stretches).
   B2. the lag: repaired by the track on the old walks, and proved by the twin; and whether today's app still has any
       (the raw depth picture's own age was never measured).
   B3. a depth cell's error: along its own line of sight, by distance, confidence, raw or filled, label, slant, edge,
       the phone's motion; first what a whole picture shares (one size, a lean), then what is left.
   B4. ground: which of the heights offered at a square is the right one, and which signs say "sure".
   B5. walls: how far off the face, which side, and what the squares and the 3D file make of it.
   B6. trees: how far OUTSIDE the crown (not which branch), by distance and confidence; trunks.
   B7. the lidar against the twin: walls and eaves, the outbuilding it shows badly, trunks, ground at steps and slopes,
       low things under crowns.
C. CHANGES, each only if a held-out measure is better, each behind a switch: the lag repair for the old walks; the trust
   by distance and confidence; the ground's choice and its sureness; the walls' squares; the tree rules; the lidar
   reader's fault; requests to the shade session where a rule is theirs.

What would prove a change worth making is written beside each measure before it is run (section 5 on).
