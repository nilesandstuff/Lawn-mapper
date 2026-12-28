# One map, every tool

The contract every tool builds against (owner, 2026-10-16). The core session owns this file and the code behind it (worker/src/unified.js, worker/src/routes-maps.js); a change to it is asked for, not made.

## The idea

- **Every map lives on the server**, signed in or not. The browser keeps no saves of its own, only a cookie.
- **Signed out, a visitor is a guest** with ONE map. The guest is a random token in the `lm_guest` cookie, set for the whole home domain (nilesandstuff.com), so every tool on every subdomain sees the same guest. More than one map needs an account; signing in takes the guest's map, and every tool's part of it, into the account.
- **The account cookie** (`lm_session`) is set for the whole home domain too, so one sign-in covers the dashboard, the lawn mapper, the shade map and the water map. Older host-only sign-ins are converted on the next `/api/auth/me`.
- **A map is one record** (the lawn mapper's save: address, point, county, property line, lawn shapes, square feet) plus **one part per tool**, written only by that tool. No tool can overwrite another's work, and the lawn mapper re-saving its record leaves every tool's part alone.
- **A guest unseen for 90 days is deleted with its map.** An address of somebody who never signed up is not kept for ever.
- **The training corpus is not part of this.** It belongs to the lawn mapper. Other tools may read it through its own routes, never write it.

## The dashboard

`https://nilesandstuff.com/dashboard` is the preferred way into every tool. It lists the maps, and for each one every tool with its state:

| State | Meaning |
|---|---|
| done | the tool has a part for this map, newer than what it depends on |
| needs an update | something it depends on changed after it ran |
| ready | everything it needs is done |
| locked | it needs an earlier tool first |

"New map" opens the lawn mapper. A tool with its own way in (the shade map's address search) is offered beside it. With no map yet, the dashboard opens straight onto the address entry.

**Every tool links back** to `https://nilesandstuff.com/dashboard?map=<id>` when its work on a map is done.

## The tools and their order

`GET /api/tools` on lawnmap answers the list (worker/src/unified.js `TOOLS`). `needs` lists the tools whose work a tool reads; a tool that needs nothing can run at any point.

| id | Tool | needs | Opens at |
|---|---|---|---|
| lawn | Lawn Mapper | none | `https://lawnmap.<home>/?map={id}` |
| slices | Calibrate product usage by area | lawn | `https://lawnmap.<home>/?map={id}&tool=slices` |
| sections | Lawn sections (2026-10-27) | lawn | `https://lawnmap.<home>/sections?map={id}` |
| shade | Shade analyzer | none (the map's address and property line) | `https://shade.<home>/?map={id}` (its own address since 2026-10-18; lawnmap's /shade redirects there) |
| water | Water map (everyone, since 2026-10-23) | shade | `https://water.<home>/?map={id}` |
| scan | Yard AR (2026-11-01; **admin only** while docs/SCAN-PLAN.md phase 1 is measured) | shade | `https://scan.<home>/?map={id}` |

A new tool is added to `TOOLS` by the core session, on request.

## The API

All on `https://lawnmap.<home>`. The dashboard on the home domain and the water map on its own Worker reach the same routes by forwarding `/api/maps*`, `/api/tools` and `/api/auth/*` to the lawn mapper's Worker over a **service binding**, so every call is same-origin, the cookie travels, and no cross-origin credentials are ever allowed. A tool on lawnmap itself calls them directly.

Every answer carries `signedIn`, `guest` (true when the owner is a guest) and `max` (how many maps the owner keeps: 1 or 50).

| Call | What it does |
|---|---|
| `GET /api/maps` | Every map, newest first. Each carries `tools: { shade: { updatedAt, basedOn }, ... }`, the dates only. Signed out with no guest yet: `maps: []`. |
| `GET /api/maps/one?id=` | One map with every tool's part: `map.tools.shade.data`. 404 when it is not the asker's. |
| `POST /api/maps` | The lawn mapper's record (one, or `{ maps: [...] }`). Makes the browser a guest when it is not one yet (a `Set-Cookie` comes back). |
| `POST /api/maps/new` | A map started in another tool: `{ address, lng, lat, parcel?, county?, source: 'shade' }`. Answers `{ id }`. |
| `POST /api/maps/tool?id=&tool=` | This tool's part: `{ data, basedOn }`, at most 64 KB of JSON (the yard walk's, `tool=scan`, at most 512 KB since 2026-12-02; 192 KB from 2026-11-24 until then. The owner: "I'd rather raise the file size cap than lose detail"). `basedOn` is the map's `at` the tool worked from. |
| `PUT /api/maps/model?id=&tool=` | The tool's **finished lidar model**, a binary file (public/lib/lidar-model.js), kept gzipped in R2 beside the map. Send it packed (`packModel`, the small upload) or raw (the Worker gzips it as it streams in). Up to 95 MB may come in; up to 48 MB is kept, gzipped. The shade map writes `tool=shade`. 400 for something that is not a model; 404 when the map is not the asker's; 413 over either limit; 503 when the site has no bucket. |
| `GET /api/maps/model?id=&tool=` | The kept bytes, gzipped (`application/octet-stream`, private; `X-Model-At` the write's time): read them with `unpackModel`, which also reads a raw file kept before 2026-11-05. 404 (`no-model`) until the tool has written one. |
| `PUT`/`GET`/`HEAD /api/maps/model?id=&tool=&part=N` | **An overflow part** (N = 1 to 64; the owner, 2026-11-16: "an overflow file rather than remove data outright"): what of a model does not fit in one object, each part itself a lidar-model file, checked and limited exactly like the main file and kept beside it. No `part` is the main file, as before. The main file's header lists its parts (public/lib/lidar-model.js); a part an older, bigger save left behind is not listed and is ignored. Writers PUT the parts first and the main file last. 400 for a part outside 1-64. The main file's `meta.overflow` lists its parts (`[{ part, arrays, points: [from, to]? }]`) and each part's `meta.overflowOf` is the main file's `at`, so a part from another save is refused by the reader (`loadModel` / `mergeOverflow`, public/lib/lidar-model.js). |
| `PUT`/`GET`/`HEAD /api/maps/model?id=&tool=&file=fused` (and `&part=N`) | **A second file beside the model** (since 2026-11-23): the lidar's shapes REFINED BY A WALK (the features session's public/shade/fuse.js; the owner: "don't directly modify the actual lidar files... This needs to be a seperate file that fuses the rasterized lidar shapes AND the AR shapes"). The same format, limits, checks and overflow parts as the model; kept as `<tool>-fused.bin`. A write to it never touches the lidar's own file. A reader takes the fused file when there is one (200), else the lidar's (the fused answers 404 `no-model`). Any other `file` is 400 `bad-file`. |
| `GET /api/maps/thermal?id=` and `?id=&walk=` | **DEV ONLY, admin only.** The owner's thermal camera walks of the map, for the water map (docs/SCAN-PLAN.md section 27). The first answers `{ walks: [{ walk, started, ended, records, ok, error }] }`; the second the walk: `{ walk, map, frame: { lng, lat, cellM, axes }, started, ended, emissivity, sky, air: [{ T, at, unit }], wet, sprinklers, cloud, camera, cut, records: [{ e, n, t0, t1, tm, T, sd, k, ang, dist, band }], status }`, or 404 with `error` while it is not converted. Kept in the yard AR site's private bucket and put together there (scan/src/thermal.js); this route adds the frame. |
| `GET /api/maps/photo?id=` | **The photo the map was traced on**, kept with the map (worker/src/map-photo.js; the owner, 2026-11-09: "The photo a map is traced on should be accessible indefinitely"): the saved frame at the corpus's capture scale, as the editor showed it (a county photo with the editor's line-up applied, else Mapbox). Taken when the map is saved on a photo it does not have yet (after the answer), and never fetched again while the map stays on that photo; a map saved before 2026-11-09 gets it on first ask (the corpus's copy taken at Finish when there is one). `X-Photo-Frame` (JSON: `lng`, `lat`, `zoom`, `size`, `height`; lay it down with public/lib photo.js `toPx`), `X-Photo-Source` (`county` or `mapbox`), `X-Photo-At`. 404 for a map not the asker's or saved without a frame; 502 when the photo it was saved on cannot be had (never another photo in its place). Deleting the map deletes it. |
| `DELETE /api/maps?id=` | A map and every tool's part of it, its models included. |

**The private entrypoint, for the water site's scoring with no page open** (2026-11-16, the owner said yes): the main
Worker exports `Internal` (worker/src/internal.js), reached only by the water Worker's binding `MAIN` (entrypoint
`Internal`); it has no address on the internet and asks for no cookie, and it answers for **admin saves only** (anything
else is `null`). `saveOf(id)`: the record as `GET /api/maps/one` gives it. `modelOf(id, part)`: `{ bytes, modelAt }`, the
shade model's gzipped bytes as `GET /api/maps/model?tool=shade` returns them (part 1-64: that overflow part). `thermalOf(id, walk)`: as
`GET /api/maps/thermal` (walk null: the walks; a walk: that walk with its frame), read from the yard AR site's own
private entrypoint (binding `SCAN_INTERNAL`). `adminSaves()`: `[{ id, modelAt, at }]`. And the other way, from the
one-minute timer every five minutes (worker/src/water-push.js), to the water Worker's `Internal` over binding `WATER`:
`modelChanged(id, modelAt)` when an admin save's shade model's time changes, `walkReady(id, walk)` when a walk's
converted grid lands, each sent once it is taken (an answer `{ queued: false }` is tried again), remembered in the private bucket (`water-push/state-v2.json`).

**DEV ONLY: single thermal photos** (2026-11-17; the owner: "individual thermal pics that I manually place"), over the
same `Internal`, for the water site's readings page. A photo is taken in the dev build of the Yard AR app (its start
page, or the readings page opened in the app, through `window.LawnARThermal.snap(json)`: json `{ map, coarse: { lng,
lat }, air_C, emissivity, label }`, all optional), kept in the yard AR site's private bucket under an id walks cannot
have (`snap-<ms>`), converted by the thermal session's runner in the camera's own view, and placed afterwards by the
owner. `thermalSnaps(saveId, { since, until, loose })`: `[{ id, at, map, placed, converted }]`, newest first (the save's
photos and, unless `loose: false`, those placed nowhere yet; saveId null: all). `thermalSnap(id)`: `{ id, at, map, label,
air_C, emissivity, rotation: { q: [w, x, y, z], display_rotation, accuracy_deg, samples }, place, snap, status }`, `snap`
being the converter's `{ kind, at, T, mask, ang, az, emissivity, air_used, reflected, notes }` (null until it has run).
`thermalSnapPng(id)`: `{ bytes, type }`, the converter's preview, or null. `placeThermalSnap(id, { lng, lat, heading,
saveId, note })`: where the owner stood (heading optional, degrees from north); saveId ties the photo to that save's map.
Coordinates stay in the private bucket and are never printed.

**A whole-property admin save with no press** (2026-11-17; the owner: readings taken where there is no admin save
yet "need to be pinned to an address, and then cued up to have an admin map made for them later", "Do this
automatically"), over the same `Internal`: `makeWholeSave(lng, lat)` -> `{ id, created }` or `{ error }`. An admin save
whose property line already holds the point is the answer (`created: false`, nothing new, no parcel lookup); else the
parcel there (looked up as `/api/parcel` does) saved as the Lawn Mapper's "Mark whole property as lawn and admin save"
saves it (the parcel line as the lawn, trace `{ status: 'whole', auto: 'field readings' }`, its lidar built by the
timer), owned by the first administrator. The water site's hourly sweep calls it at most once a day a lot.

**Reading the owner's maps from a session with no cookie** (2026-10-21): `GET /api/admin/saved-maps` (the administrators' maps, newest first: `id`, `address`, `at`, `county`, `provider`, `tools` as a list of tool ids, `owner`) and `GET /api/admin/saved-maps/one?id=` (exactly what `/api/maps/one` returns, plus `owner`), with `Authorization: Bearer <MAPS_READ_TOKEN>` -- a Worker secret the deploy applies from the repository secret of the same name. A missing or wrong key answers 404 like every admin route. Read-only; a signed-in administrator can call them without the key.

A guest's second map (`POST /api/maps` or `/api/maps/new`) answers **409** with `{ error: 'guest-limit', message }`: show the message and a way to sign in. Signing in keeps the map they have.

## Admin saves: test maps made in one press (2026-11-11)

For the administrator only; every other account's lists and saves are exactly what they were (tools/admin-saves.test.js checks that first). worker/src/admin-saves.js.

- **Made** on the Lawn Mapper's AI tab by "Save as admin and auto trace" (a button only an administrator is shown): `POST /api/admin/admin-saves/trace` saves the lot as set up there (address, property line, the photo picked and lined up) with `adminSave: true` in its record, under an id of its own (`admin|...`, so it can never replace an ordinary map), and starts Turf Trace on its frame.
- **The trace lands by itself.** The Worker's one-minute timer (`scheduled`, wrangler.toml `[triggers]`) asks about each press still waiting (table `admin_traces`) and writes the finished trace into the map: `shapes`, `squareFeet`, and `trace: { status: 'done' | 'pending' | 'failed' | 'kept', ... }`. The lawn is the raw trace; opened in the Lawn Mapper it is edited like any map, and stays an admin save.
- **Listed apart.** For an administrator `GET /api/maps` leaves admin saves out and `GET /api/maps?admin=1` lists only them (both forwarded by the home, scan and water Workers like every `/api/maps` call). `GET /api/maps/one?id=` opens one like any map, so every tool works on it unchanged. The page `https://lawnmap.<home>/admin-saves.html` lists them with a link into each tool; the yard AR page picks from them first.
- **An administrator keeps 500 maps**, not 50, so test maps cannot push real ones off the end.
- **For sessions:** `GET /api/admin/saved-maps` (the key route above) marks each map `adminSave` and gives its `trace`; and every change rewrites `admin-saves/index.json` in the corpus bucket (private): `id`, `address`, `lng`, `lat`, `county`, `at`, `squareFeet`, `trace`, `tools`. Addresses stay there and in the database, never in the repository or a workflow's log.
- **A tool that wants only the test maps** (the water map's measurements page) asks `GET /api/maps?admin=1`.

## What each tool keeps in its part

Only what it needs to pick up where the person left off. Derived numbers that can be recomputed from the map and the lidar do not belong there.

- **shade**: a traced property line (when the county had none), the erased tree cells, and the settings the person chose.
- **slices**: the piece size and application width.
- **sections**: `{ v: 1, sections: [{ id, name, poly }], at }`, each section's MultiPolygon in [lng, lat] to about a millimetre. They are fitted to the lawn again on opening, so a lawn redrawn since still adds up (public/lib/sections.js).
- **water**: the soak test, a gauge or controller total, the zones.
- **scan**: `{ things: [...], thingsAt }` (since 2026-11-22; scan/lib/things.js forRecord; the shape the water session asked for). The things a person placed on a yard walk, each at its PRESENT place only (its sightings stay on the scan site): `{ id, kind, lng, lat, e, n, h, grade, seen, last, gone?, pair? }`. `kind`: `sprinkler` (a head, a point only: what the head is is chosen in the water map), `gutter-top` (where a gutter leaves the roof), `gutter-out` (where it lets out), `other`. `e`, `n`: the map's own metres east and north of its point, THE LIDAR'S FRAME, which is the truth for a thing on the ground (the photo is a backdrop and is not used to move it); `lng`, `lat` made from them. `h`: metres over the ground. `grade`: what vouched for the walk's place when it was aimed at, best first: `corners3`, `earlier`, `corners2`, `unsure`. `seen`: how many sightings; `last`: the newest, ISO. `gone: true`: taken away by a later walk (kept, not deleted). `pair`: a gutter top and its outlet carry the same id (a downspout: from the top, to the outlet); an outlet with no top within 4 m has none. At most 300, the newest first. The water map OFFERS them ("N heads from your yard walk: add them?") and imports what the person takes into its own part; the scan tool never writes another tool's part. Expect a place to be good to 1-2 ft (docs/SCAN-PLAN.md 54).
  Also `plants` (since 2026-11-23; scan/tools/plants.py): ONE WALK'S PLANTS AS IT SAW THEM, at face value: `{ v: 1, cellM: 0.3048, boxes: [[i, j, lo, hi], ...], heights: 'decimetres over the ground under each', fit: { corners, worstM, scale }, walk, at, kinds }` (`kinds`: `'phone'` when the plants are the points the phone itself labelled tree, the way since 2026-11-24, the owner's choice; `'vote'` when they are the pictures' vote, for a walk with no labels kept). A box is the square foot whose south-west corner is `i * cellM` east and `j * cellM` north of the map's point (the map's own metres, as `things`' e and n), with plant seen in it from `lo` to `hi` DECIMETRES over the ground there, 3 ft up or more; a square foot may hold two boxes (a shrub and a branch over it), and 8 ft up or more the boxes come 3 ft square (the phone's depth is coarse that far). Everything the phone or the picture vote called tree or plant: shrubs, hedges, trunks, low branches; NOT the crowns over about 13 ft, which the phone hardly sees and the lidar does. Only from a walk whose three roof corners agree. It may also hold `seen` (since 2026-11-23, the features session's ask): WHERE THE WALK LOOKED AND SAW OPEN AIR, `{ cellM: 0.6096, i0, j0, w, h, capDm: 24, notSeen: 255, enc: 'zlib+base64', clearTo }`: `clearTo` is base64 of zlib-deflated bytes (in a browser or a Worker: `DecompressionStream('deflate')`), `w * h` of them, one byte for each 2 ft square, rows south to north (the square at column c, row r has its south-west corner `(i0 + c) * cellM` east and `(j0 + r) * cellM` north of the map's point): the decimetres of air seen OPEN from the ground up without a break; 0 where it was NOT seen open from the ground (something stood there, or the ground there was not seen from near: no claim either way, so nothing should be trimmed by a 0); 255 where the walk never looked. Only from sight lines of 26 ft or less, and nothing is claimed above 8 ft (`capDm`): in leaf-off months the phone sees straight through a bare crown, and that is not "nothing is there". In open lawn it usually reads about the phone's own height: the phone sees lines to surfaces, not air. Used by the fusing (`file=fused` above), which writes neither source. And `seenHigh` (since 2026-11-23, agreed with the features session): THE AIR SEEN OPEN ABOVE 8 FT, A BAND: `{ cellM: 0.6096, i0, j0, w, h, unitDm: 2, notSeen: 255, enc: 'zlib+base64', bands }`: `bands` is base64 of zlib-deflated bytes, `2 * w * h` of them, the same squares in the same order as `seen`, for each square `lo` then `hi` in units of `unitDm` (2 dm) over the ground: the LONGEST unbroken band of air seen open above 8 ft there, 2 ft of it at the least. `0 0`: no claim. `255 255`: the walk never looked. It says nothing of the season or of what it was seen through (in leaf-off months the phone sees through a bare crown to the sky; the owner, 2026-11-23: that "should not be a signal that there's no tree there"): the fusing trims by it only when the walk (`plants.walk`, its start in milliseconds) was in leaf by the shade map's calendar, or the lidar's cube is not a deciduous crown. Both grids use every sight line however long, each left unclaimed for its last 15% (the depth is off by 3-6% of the distance: docs/SCAN-PLAN.md 60). And `clearHigh` (since 2026-11-24, docs/SCAN-PLAN.md 62): THE AIR ABOVE 8 FT SEEN EMPTY IN ANY SEASON, the same shape as `seenHigh` but in decimetres (`unitDm: 1`, so the fusing's own band reader reads it unchanged), with `needM: 8`: for each square the longest band of half-metre blocks the walk's sight lines crossed for 8 m or more with NOTHING seen in them. A bare crown stops some lines through it (on the walk of 2026-11-20, 0.58 per metre in the sparsest quarter of crowns), so a block crossed that much with nothing seen is air even in leaf-off months; held against itself, the rule cleared 1.2% of the crown blocks the other half of the walk saw. Below 8 ft `seen` already speaks in any season; above about 30 ft a ground walk says next to nothing. At most 400 KB in all in the record's copy (160 KB while the scan part's limit was 192 KB, until 2026-12-02; 52 KB before that); made coarser only past that.
  And `plants.structures` (since 2026-11-27, agreed with the features session the same day; scan/tools/surfaces.py, put in by surfaces-keep.mjs): THE BUILT THINGS THE WALKS SAW, for the fused model (the owner: "add structures to the colors (and fused maps). There's 2 types of structures really. Solid structures, and structures like decks, that water can pass through"). `{ cellM, i0, j0, w, h, enc: 'zlib+base64', notSeen: 255, unitDm: 1, kinds, tops }`, its OWN cellM (0.3048 today; not the plants' record copy's), the same grid convention as `seen` (the square at column c, row r has its south-west corner `(i0 + c) * cellM` east and `(j0 + r) * cellM` north of the point the plants are measured from), rows south to north. `kinds`: one byte a square, 0 looked at and no claim, 4 SOLID STRUCTURE (walls, a house, pillars, and anything under a roof the walk saw from below: rain does not reach it), 5 OPEN STRUCTURE (a deck's boards off the ground with no roof over them: rain passes through), 6 THE LIDAR'S BUILT THING IS NOT HERE (since 2026-11-27 late, agreed with the features session: a lidar roof or structure the walks judged a tree, or an edge of one cut where a tree touches it and no wall was seen), 255 never looked. `tops`: one byte a square, decimetres over the ground: a solid square's top (the highest built thing seen over it, or its wall's ARCore plane's top), a deck's walking surface; 0 not known. From every walk of the map pooled, the owner's erasures applied; never the guessed turf or paving (the ground map's 9 and 10). SINCE THE SAME NIGHT the kinds come from the lidar's own shapes checked by the walks (scan/tools/lidar-built.mjs, surfaces.py --lidar; the owner: "checks on the lidar... 'lidar says there's a building here. Yup there is, but the shape is a bit off' or 'it's a deck, not a building'"): 4 is a lidar shape's footprint with its walls placed where the walks saw them, 5 over a lidar roof or structure says it is a deck, 6 takes a lidar built thing away. That shape-level verdict is what earns the walk the right to correct a lidar built shape (the features session, 2026-11-27): fuse.js 6 takes 6 (opaque cubes cleared, the nearest canopy's density borrowed) and 5 (opaque cubes cleared, the deck's slab added) on a lidar roof or structure cell when the squares cover half of it or more; 4 over a lidar roof changes nothing (the eaves are roof). How it is fused is fuse.js's (the features session's light rules).
  `plants.structures.seenTops` (since 2026-12-25; docs/TWIN-TUNING.md 6.68): beside `tops`, on the same squares and in the same decimetres, HOW HIGH THE WALKS THEMSELVES SAW THE BUILT THING STAND there (their own cells, or an ARCore plane's own outline): 0 where they saw none. `tops` is the taller of the lidar's and theirs, and a filled square's its neighbours'. fuse.js (13) reads it to stand a wall over a LOW lidar roof, no higher than seen; a record without it is fused as before. And kind 6 (the lidar's built thing is not here) is now said of a WHOLE lidar shape only, looked at over a quarter of it and seen through; under fuse.js 13 it leaves no plant where nobody saw any.
  And `plants.cover` (since 2026-12-02; scan/tools/surfaces.py, put in by surfaces-keep.mjs; NOT YET ASKED FOR by a tool, and not yet looked at by the owner: provisional): THE GROUND'S COVER AS THE WALKS SAW IT, for the classes the owner listed as "important for the other maps" (CLAUDE.md, "The label classes the other maps need"). `{ cellM, i0, j0, w, h, enc: 'zlib+base64', kinds, what, detail, detailKinds, detailWhat, standing, standingKinds, standingWhat, ground, groundNotSeen, groundWhat, groundFix }`, the same grid convention as `structures` (rows south to north, one byte a square, each layer base64 of zlib-deflated bytes), with ITS OWN `cellM`, `i0`, `j0`, `w`, `h`: read them from the cover, not from `structures`. `kinds`: 0 not called, 1 grass, 2 paved, 3 porous ground (bare soil, woodchips, gravel), 4 solid structure, 5 open structure (a deck's boards), 6 a pool, 7 a roof over open air, 9 grass and 10 paved GUESSED (a gap filled, not seen); `what` says the same. `detail`: an index into `detailKinds` (today `not known, turf, pavers, concrete, blacktop, gravel, mulch, bare ground, rock`), refining `kinds` only: a paved square is pavers, concrete or blacktop, a porous one gravel, mulch or bare ground, by the yard labeller's own names; 0 means read `kinds`. Read the names from `detailKinds`, not the numbers. `standing`: an index into `standingKinds` (today `not known, tree or shrub, evergreen`): what KIND of plant stands over 2 ft on the square, by the yard labeller's own names; it does not say where plants are (the boxes do), only whether the plant seen there is an evergreen. Low plants under 2 ft are already counted as the ground they stand on. A fence, a trampoline and movable things are not in it. From every walk of the map pooled. The whole plants file (GET /api/scan/plants, what the fusing on the scan page reads) always has it; THE RECORD'S COPY HAS IT A FOOT A SQUARE WHILE THAT FITS in what is left of the scan part's 512 KB after the plants and the built things (it does at the owner's lot: 147 + 12 + 24 KB); only past that on 2 ft squares, then 4 ft (a wide square's kind is the commonest of its four, its finer kind the commonest among those, its standing plant the commonest named over any of them), then not at all, so a reader of the record reads the cover's own `cellM` and takes its absence as "not known". (Under the 192 KB the scan part had until 2026-12-02 a foot a square was 3 KB too many at the owner's lot; the owner chose a larger cap over wider squares.) `detail` or `standing` may be missing (a map none of whose walks carry the yard labeller's kinds). `ground` (since 2026-12-02 evening; the owner: "are 2d map squares fixed to their true elevation? So when the water map and shade map get them, they'll be able to adjust their elevations accordingly?"): THE GROUND'S OWN HEIGHT AS THE WALKS FOUND IT, TWO bytes a square (little-endian, unlike the other layers), centimetres over the lowest square a walk stood on, `groundNotSeen` (65535) where none stood. EVERY OTHER HEIGHT in the plants file (the boxes, `structures.tops`) is over the ground under it, so a reader that stands them on its own ground already has them at the right elevation; `ground` is the walks' own SHAPE of that ground (each walk's ground set on the others' by where they overlap), not an elevation above sea level: set it on your own ground by the middle of the differences over the squares it has. It comes out in levels about 5 in apart and is NOT SCORED against anything (docs/SCAN-PLAN.md 158); it is left out of a copy made coarser. SINCE LATER THE SAME NIGHT (docs/SCAN-PLAN.md 159; the owner: "I do think you should standardize the ground fixing... So I want it to be cohesive"): `groundFix: { v, zeroM, n, within50M, within80M, within95M, lidarAt, by, believed, why }` beside it: the walks' ground set on the lidar's by THE ONE RULE, `public/lib/walk-ground.js` (walkGroundM, fixWalkGround, fuseGround; core session's; tests in tools/walk-ground.test.js). `ground / 100 + zeroM` is metres on the lidar's own datum. NO TOOL FIXES OR FUSES A WALK'S GROUND ANOTHER WAY: it imports that file (or has it copied in unchanged at build time) and calls fuseGround, which keeps the walk's shape where a walk stood and eases it into the lidar's ground at the edges. AND `believed` IS FALSE TODAY, so fuseGround returns the lidar's ground: measured on the owner's lot, eight walks in two halves do not agree on where the lidar is wrong (+0.08 to +0.13), so a walk's ground is not yet a better witness than the lidar's. When it is, that one flag changes at the map's update and every reader follows; until then the lidar's ground (ground.js) is the ground every map stands on, as before. Measured on one lot only (docs/SCAN-PLAN.md 155, 156).
  THE COVER'S GROUND, SINCE 2026-12-08 (docs/SCAN-PLAN.md 186; this replaces what the cover's `ground` meant before, which no tool read): `ground` is the walks' ground, two bytes a square, centimetres over `groundFix.zeroM` (metres in the lidar's own datum), 65535 where no walk stood; `groundTrust` is one byte a square (zlib + base64 like the rest): how many separate passes (walks, or stretches of one walk) agreed within 2 in there, 0 = NOT BELIEVED, take the lidar's ground; `groundFix` is `{ v: 2, zeroM, believed, n (believed squares), passed, twice, agreeM, bandM, within50M, within80M, within95M }`. A tool fuses it with public/lib/walk-ground.js and no other way: `fuseGround(walkGroundM(groundBytes, w, h), lidarOnTheCoverSquares, w, h, { ok: true, offsetM: groundFix.zeroM, believed: groundFix.believed }, { trust: groundTrustBytes })` -> the walks' ground on believed squares, eased out over 8 squares, the lidar's everywhere else. A map made before this has `groundFix.v` 1 and `believed: false`: nothing is fused. When the cover is halved to fit its cap the ground is left out.
  And `plants.solved` (since 2026-12-24; made by scan/tools/plants-solved.mjs from scan/tools/tune_thin.py, put in by surfaces-keep.mjs when the update ran with SOLVE_ON; read by fuse.js 11; docs/TWIN-TUNING.md 6.45, 6.46, 6.50): HOW DENSE THE WALKS' PHOTOS SHOW THE BARE PLANT TO BE. Photos that look up through bare trees say how much light comes along each line; where many lines from several places cross a block of plant, how dense it is can be solved for. `{ v: 1, cellM: 2, e0, n0, w, h, zM, layerM: 2, layers, enc: 'zlib+base64', sub: [4, 2], steps, tops: { by, to, put }, at, by, to, putAt, putCells, putMu, on, made, what }`. The block at column c, row r, layer l has its south-west foot `e0 + c * cellM` east and `n0 + r * cellM` north of the point the plants are measured from (`plants.origin` when lent), at `zM + l * layerM` metres IN THE LIDAR'S OWN HEIGHTS, not over the ground. `at`: a bit a block (a byte's lowest first; `(r * w + c) * layers + l`), first for the lidar's plant, then as many for the walks' own. `by`, `to`: a byte a bit set, in that order: how many times as dense as it was (255: gone for good, in leaf too: under a tenth and under .03 a metre left, and three in ten of 40 lines or more from 4 places see clear sky through it), and what the block stops a metre, spread over the whole of it. `putAt`, `putCells`, `putMu`: plant put where nothing stood: a bit a block, 4 bytes for which of its 4 x 4 x 2 cells (`(row from the south * 4 + column) * 2 + layer`), a byte for how dense. A byte c is `tops * 2^((c - 254) / steps)`, 0 nothing. `on`: what it was solved on. What holds is what a block stops IN ALL, however the lidar is laid; the factor is used instead where the lidar was laid by the same rule (`on.laid`, fuse.js `layingOf`: its rule, cell, layer, flight and shift onto the photo), so that a part somebody erased since is not pressed into what is left. The walks' own plant under 6.6 ft over the fused ground has no word and is left standing while solving (tune_thin.py --still 1). Absent: not solved, or no room in the record's copy; the fused model is then exactly what fusing 10 made. Only fuse.js reads it; no tool applies it another way, and a solve never begins from a record that holds it. SHADE_BUILD must be raised whenever the lidar's plant is laid by another rule, and the walked maps' update run again. Way back: SOLVE_ON no, or fuse.js SOLVED_READ 0.
  And `plants.roofEdges` (built 2026-12-28, OFF until docs/TWIN-TUNING.md 6.87 (8) says GO: EDGES_ON in the map's update; made by scan/tools/eave_carry.py `live`, put in by surfaces-keep.mjs): THE ROOF EDGES THE WALKS SAW. LINES ONLY: no roof is made of them, and what lies behind an edge is not told. They are drawn beside the lidar's outline, which stays as it is; no other map changes by them (fuse.js is not handed them, and the fused file is the same byte for byte with and without). `{ v: 1, zero, by, at, rule, lines, corners }`. A line: `{ id, walk, laid, borne, a, b, over, out, slope, ends, doubt_in, runs, earlier? }`. `a`, `b`: its two ends, `[e, n, z]`: metres east and north of the point the plants are measured from (`plants.origin` when lent), and `z` IN THE LIDAR'S OWN HEIGHTS, not over the ground. `over`: how far each end stands over the walks' own ground under it, or null. `out`: the level way from the building outward, length 1; `slope`: rise a run along the line. `laid: false`: of a walk that could not be laid with the others, so its place is that walk's own and less sure. `ends`: why it stops at `a` and at `b`: `ends` (the building does), `steps aside`, `not told`, `reach` (the search's own limit). `runs`: the line cut into whole feet from `a` (`from`, `to`), each run of ONE class: `depth` MEASURED by the phone, `carried` carried on by where the building's name ends in the photos, `between` bridged over a gap. Only `depth` may be called measured. Of a run also: how many photos and walks are for it, `past` (what most photos name past it: `sky`, `plant`, `building`, `deck`...), `wall_in` (metres in to a wall the walks hold; null: none held), `beside` (the id of another line at the same height 14 in or more off: the two disagree and both are kept), `wallOver: true` (building stands on over the line). `corners`: where two lines meet, told and read by nothing.
  `earlier` (a time): this line is of an earlier update, for its walk is not among the ten the map was made of last, or none of that walk's depth could be read that night, or the step made nothing at all; `beside` in it names a line as they were numbered then. The home of all this is `roof-edges/<map>.json` in the scan site's private bucket (the one before each update under `roof-edges/backup/`); the record's copy, the whole plants file's and `roof-edges.json` beside the map's newest walk (for the 3D page: `edgesWalk` and `edgesAt` in mapwalks.json) are made from it each time. It goes into the record last, and only into room that all the rest leaves (some half a KB a line): absent means not made, no room, or the switch off, never "no roof edge here". Way back: EDGES_ON no; the next update leaves them out, and the home stays.

## The finished lidar model: built once, in the shade map, read by every tool

The owner, 2026-11-04: "there should be one base set of files for making 3d maps from lidar... When a map goes into the shade map, the lidar gets built, aligned, points get sorted/classified, then the finished output is saved. The AR shouldn't be rebuilding lidar maps from scratch. HOWEVER, those base files should be constructed in a way that allows the AR to make post processing tweaks if needed."

So the shade map is the one place a lot's lidar is read, lined up and classified, and what it finishes is saved as **one file per map**, `PUT /api/maps/model?id=&tool=shade`, every time it builds the model and after each erasure (settled for a second, like the part). The format is `public/lib/lidar-model.js` (`encodeModel` / `decodeModel`; the header there is the contract): the shade map's 1 m grid in EPSG:3857 with the cloud's shift already applied, and per column the ground (ground.js), the kind (structures.js, after the person's erasures), the top, and the canopy's cubes (`mu`, canopy.js, after erasures: the 3D map itself), with the flight, the summer photo and the kind codes named in the header. The file is kept and sent gzipped (2026-11-05): a lot is mostly empty air, so the owner's lot, 23.1 MB raw, keeps in 1.29 MB (the features session, measured on the real file).

A tool that needs the lot in 3D reads that file and nothing else: no points, no readers, no rule of its own. It may post-process what it reads for its own purpose, and it says where: the yard AR tool's steps are listed in docs/SCAN-DIVERGENCES.md. A rule found wrong is fixed in the shade map; the next visit there rewrites the file, and every tool has the fix. A tool opened on a map whose file does not exist yet says so and sends the person to the shade map (the dashboard already orders it first: `scan` and `water` need `shade`).

## The fused model: the lidar and a yard walk, in a file of its own (2026-11-23)

The owner, 2026-11-23: the AR and the lidar are "fused in a way that's built from both parts, but is seperate from
either. So it's an entirely new 3D environment, so the original data is not modified in the process of fusing it.
It's meant to be our best possible representation of reality." "The water map will also work off [of] it." And to
the features session: "I do actually want the AR to override/correct/ refine the lidar. The lidar is coarse, messes
up the edges of canopy, and can even be off on position... AR, so far, hasn't demonstrated being good at seeing high
up from the ground, and AR won't be very good at conveying how much light gets through a canopy in that same way
that lidar brightness can... don't directly modify the actual lidar files... This needs to be a seperate file".

**The core session is in charge of it** (the owner, 2026-11-23). This section is its contract. Agreed with the
features session and seen by the water session, 2026-11-23.

**Its two sources, neither ever written by the fusing.**
- THE LIDAR: the finished lidar model above (`tool=shade`), joined with its overflow parts.
- THE WALK: what a yard walk saw, on the map: today the scan tool's `plants` (boxes) and `plants.seen` (open air),
  above under "scan". It will grow (built things, the ground, fences, more than one walk) and move to a file of its
  own beside the map; this section changes when it does, and the sessions are told first.

**What it is.** A lidar-model file (public/lib/lidar-model.js), on a grid HALF a metre square with the lidar's own
layers. What each source is trusted for: the walk for WHERE things are and how big, at every height (no limit by
height or distance since 2026-11-23: docs/SCAN-PLAN.md 60); the lidar
for HOW MUCH LIGHT a canopy passes, and for a deciduous crown's density whenever the walk was made in leaf-off months. Roofs and low structures are the lidar's alone for now.
The rules themselves are in the fusing's one home, `public/shade/fuse.js`. It stays there: the water map reads the
finished file, not the fusing (the water session, 2026-11-24, when it began reading it), so nothing outside the shade
map and the scan page imports fuse.js, and the scan page copies it in unchanged at build time.

**`meta.fused`** says what it was made from, so a reader can tell a stale one three ways:
`{ lidarAt, walk, walkAt, walkFit, version, sub, plantTrustM, refined, added, trimmed, moved, ... }`:
`lidarAt` the lidar model's `at`; `walk`/`walkAt` the walk and when its side was made; `version` the fusing's own
(fuse.js `FUSE_VERSION`: 3 since 2026-11-23: no height cap on the walk's plants; a deciduous crown keeps the lidar's
density after a walk in leaf-off months; open air above 8 ft, `plants.seenHigh`, trims only after a walk in leaf or
where the lidar's cube is not a deciduous crown; the later ones are told beside the constant; 11 since 2026-12-24:
`plants.solved`, and `meta.fused.solved` says how many blocks and cells it changed). A fused file whose three do not match the lidar model, the walk's side and the fusing in
hand is stale: fuse again, or use the lidar.

**Where it is kept.** `PUT`/`GET`/`HEAD /api/maps/model?id=&tool=shade&file=fused` (and `&part=N`), in the API table
above. A writer sends the header `X-Model-Made-From: <the lidar file's X-Model-At>|<plants.at>|<FUSE_VERSION>`
(the lidar part is the SERVER's write time of the lidar model, which a `HEAD` gives, not the `meta.at` inside it,
so a writer can know all three without downloading anything); it is kept with the file and comes back on `GET`
and `HEAD`.

**Who writes it, and when.** Any page that holds both sources, through the ONE module, on the same two inputs:
- the shade page, when the lidar's side changes (after a model save);
- the scan page, when the walk's side changes (when it opens a map whose walk's plants are new; app.js fuseForWalk);
- the server's rebuild for admin saves (the features session's rebuild.js and worker/src/shade-server-build.js, since
  2026-11-23): it fuses when the record holds a walk's plants, and the Worker writes the header from the lidar file's
  write time it has just been given.
A writer first asks `HEAD`: when the stored `X-Model-Made-From` already names the same lidar, walk and version, it
does NOT write. So two writers never undo each other, and a file is rewritten only when something it is made from
has changed.

**A walk follows the place, not the record (2026-11-24).** An account can hold several maps of one lot (an admin
save beside its own save; the owner has three of theirs), and a walk is made on one of them. So `GET /api/maps/one`,
for a signed-in account's map with no plants of its own, hands it the plants of the account's nearest other map
within 80 m (worker/src/unified.js `plantsOfPlace`), UNCHANGED but for two added fields: `plants.origin`, the
`[lng, lat]` the boxes, `seen` and `seenHigh` are measured from (that other map's point), and `plants.borrowed: true`
(with `tools.scan.borrowed: true` when the map had no scan part at all). A READER MEASURES THE WALK FROM
`plants.origin` WHEN IT IS THERE, and from the map's own point when it is not. Nothing is copied: the next walk
shows through at once, and a borrowed part posted back to `/api/maps/tool` is dropped by the server
(`dropBorrowed`), so no record keeps another map's walk as its own. Each map still has its OWN fused file, beside
its own lidar model, made by whichever page opens it. Only the plants are lent: the things placed and the
reference walk stay with the map they were made on (not yet asked for anywhere else).

**How a reader chooses.** Take the fused file when there is one and it is not stale; else the lidar model. A reader
that keeps results (a score, a reading, a saved picture) RECORDS WHICH MODEL each came from: `'lidar'` or `'fused'`,
with the fused file's `X-Model-At`. The water map keeps both scores side by side; that difference, on the thermal
walks, is the test of whether the fused model is nearer reality than the lidar alone. A person can always switch to
the lidar alone (the shade page: "Refined by your yard walk (untick for the lidar alone)").

**For the water site's server** (worker/src/water-push.js, internal.js): `adminSaves()` gives `fusedAt` beside
`modelAt`; `fusedOf(id, part)` gives `{ bytes, modelAt, file: 'fused', madeFrom }` as `modelOf` does the lidar's;
and `WATER.fusedChanged(id, fusedAt)` is pushed once when a fused file is written, as `modelChanged` is.

**Who may change what** (agreed 2026-11-23). In fuse.js, ASK THE FEATURES SESSION before changing the LIGHT rules:
that a lidar cube's mean density is kept when density moves inside it; `PLANT_MU` and `BORROW_M` (the density of
plant the lidar missed); the `SOLID_MU` cap; roofs and low structures being the lidar's alone; leaving a cube alone
when the walk says nothing about it; the light worker's sampling; the shade page's views and switches. The core
session's, telling the features session each time so it can rerun the light tests: how far a walk is trusted
(`PLANT_TRUST_M`, `SHIFT_BAND_M`, `SHIFT_MAX_M`, `SHIFT_GAIN`, `CLUMP_MIN_CELLS`), how the walk's side is read
(`plantShare`, `openFromSeen`), what a walk contributes next, and the frame.
CHANGED BY THE OWNER, 2026-12-24 ("the way light is actually calculated is the shade maps job... the shapes of trees and
buildings is best in your hands"): where plant stands in the fused model and how dense it stands bare are the core
session's to settle, telling the features session before it goes live; how light passes a cube, the leaves, the light
worker and the pages stay the features session's.

**What is not known.** It has been RUN on a real walk (2026-11-24, the owner's lot, in a workflow on the kept
files: 700 half-metre cells refined, 2,379 added, 395 trimmed, 8 trees moved) but nobody has looked at the result. The walk's side is one
walk of one yard; its heights past about 13 ft are the phone's depth at its weakest, and its open air is unchecked.

## Status, worked out on the dashboard

For each tool (home/public/dashboard.js `toolState`): done when it has a part written after every tool it needs last changed (for `lawn`, the map's own `at`, once it has a lawn); needs an update when one of them changed after it; ready when every tool it needs is done and it has no part yet; locked when one is not done. A tool marked `soon` in `TOOLS` shows as coming soon. A tool's `note` is printed on its card (the water map: "Highly experimental and early in development.", owner 2026-10-23). A tool marked `admin` is still being built: `/api/tools` lists it only for an admin account, so nobody else sees it at all (the water map was, owner 2026-10-16, until it opened to everyone on 2026-10-23; the yard AR tool is, since 2026-11-01).
