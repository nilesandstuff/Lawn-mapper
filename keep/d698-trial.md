# Trial on public photos: which model outlines tree trunks (2026-12-30)

**Pick: the outline taught on GOOSE (outdoor pictures where trunk, pole, fence and building are separate names). SegFormer-B2 on the bench first.** Word-driven detectors miss thin trunks and call posts trunks.

## It rests on few photos
- **Yards: 46 photos, 58 rows, 169 trunks (13 over 60 px), 92 posts.** Flickr photos from Open Images (CC BY 2.0). I marked edges by eye before any model ran.
- **Woods: CanaTree100**, 100 forest photos with outlines, 2,018 trunk crossings. Far trees are mostly unmarked, so its false counts mean little.
- Not our walks. Settings were read off these same photos. Crossing of bearings was not tested.

## Yards
Found = middle within 3 px (or a quarter of the width), width within half to double. Seen = 60% of the trunk covered, even if merged. Sizes 8-20 / 20-60 / over 60 px at 1280. Seconds: 4 cores, nearly quiet.

| model | rows | found % | seen % | false a row | false ones | middle off, median / 90%, px | s a photo |
|---|---|---|---|---|---|---|---|
| **SegFormer-B2, chance over .5** | 58 | 46 / 55 / 77 | 59 / 74 / 77 | 0.24 | 5 limbs, 5 unmarked, 3 posts, 1 other | 1.5 / 3.5 | 2.0 |
| same, over .7 | 58 | 23 / 56 / 69 | 23 / 64 / 69 | 0.07 | 2 posts, 2 unmarked | 1.5 / 5.2 | 2.0 |
| same, half size, over .5 | 58 | 36 / 55 / 92 | 54 / 71 / 92 | 0.09 | 4 unmarked, 1 limb | 1.5 / 6.1 | 0.3 |
| PP-LiteSeg (GOOSE), over .5 | 58 | 34 / 33 / 38 | 48 / 45 / 38 | 0.14 | 6 posts, 2 unmarked | 1.5 / 4.5 | 0.4 |
| Grounding DINO tiny + SAM 2.1 | 26 | 9 / 62 / 100 | 14 / 67 / 100 | 0.58 | 9 posts, 4 walls, 2 other | 2.0 / 6.0 | 7 |
| Grounding DINO base + SAM 2.1 | 12 | 0 / 60 / 100 | 7 / 67 / 100 | 0.67 | 5 posts, 3 walls | 1.2 / 8.1 | 8 |
| OWLv2 base + SAM 2.1 | 26 | 26 / 67 / 100 | 31 / 67 / 100 | 0.46 | 10 posts, 2 other | 2.0 / 4.5 | 6 |
| CLIPSeg | 58 | 0 / 2 / 31 | 7 / 8 / 31 | 0.09 | 3 shrubs, 2 other | 8.5 / 15.6 | not timed quiet |

The detectors' "100" is 3 trunks (1 for base). On the same 26 rows SegFormer found 63 / 46 / 100 with 2 false finds; DINO tiny had 15, OWLv2 12.

Edges: 2 px off, 6-9 at 90%.

**Woods:** SegFormer found 51 / 71 / 80, saw 82 / 92 / 88. PP-LiteSeg found 46 / 60 / 61.

## Things to know
- **Touching trunks come out as one.** About two thirds of the misses are merged or ragged outlines.
- **Limbs count as trunk.**
- **Blur hurts.** With shake, soft focus and hard JPEG, full size fell to 23 / 38 / 38. Half size held 37 / 48 / 85.
- **Tiles did not pay.** DINO tiny (9 rows): same finds, false 7 to 12, 4 times the time. SegFormer at 1.5 size: 46 / 35 / 62, slower.

## Licences
- SegFormer-B2 (roboticslaburjc-org, Hugging Face): uploader says Apache-2.0, but it grew from NVIDIA's non-commercial weights. **Bench only.** It was a pickle; read with inert stubs, saved as plain numbers.
- PP-LiteSeg: GOOSE's own file, MIT; data CC BY-SA 4.0. What it was started from is not stated: check before live.
- The others in the table: Apache-2.0.
- **SAM 3 not run:** its own page needs an approved account.

## Cost and a student
800 photos: 27 min at full size, 4 min at half, on 4 cores. PP-LiteSeg 5 min.
A phone-sized student looks feasible: half size loses little, and a 12 M net already runs at 0.4 s, though weaker. Not tried.

## How I would use it
1. Run half and full size on the walk photos.
2. Keep the 6.86 stripes for edges; a stripe votes only if most of it is painted trunk. That should part touching trunks and drop posts. **Not tested.**
3. It cannot cure chance crossings between two real trunks: in a wood nearly every stripe is a trunk. Following one trunk through neighbouring photos must do that.

Scripts: /tmp/claude-0/s/403355641628/scratchpad/d698/trial/
